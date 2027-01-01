import asyncio
import json
import unittest
from unittest.mock import patch

from scheme_navigator.api import app
from scheme_navigator.assessment import assess_selected
from scheme_navigator.catalog import load_catalog
from scheme_navigator.profile import Profile


def answer(value, answer_state="provided"):
    return {
        "value": value,
        "answer_state": answer_state,
        "assertion_kind": "self_reported",
        "evidence_ids": [],
        "verification_status": "unverified",
    }


def typed_profile(**values):
    answers = {
        field_id: answer(value)
        for field_id, value in values.items()
    }
    return {
        "contract_version": "1.1",
        "answers": answers,
        "evidence": [],
    }


def asgi_request(method, path, payload=None, headers=None):
    request_body = b"" if payload is None else json.dumps(payload).encode("utf-8")
    request_headers = [(b"host", b"testserver")]
    if payload is not None:
        request_headers.append((b"content-type", b"application/json"))
    if headers:
        request_headers.extend(
            (key.lower().encode("latin-1"), value.encode("latin-1"))
            for key, value in headers.items()
        )
    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": b"",
        "root_path": "",
        "headers": request_headers,
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
    }
    messages = [
        {
            "type": "http.request",
            "body": request_body,
            "more_body": False,
        }
    ]
    sent = []

    async def receive():
        if messages:
            return messages.pop(0)
        return {"type": "http.disconnect"}

    async def send(message):
        sent.append(message)

    async def run():
        try:
            await app(scope, receive, send)
        except Exception:
            if not any(message["type"] == "http.response.start" for message in sent):
                raise

    asyncio.run(run())
    response_start = next(message for message in sent if message["type"] == "http.response.start")
    response_body = b"".join(
        message.get("body", b"")
        for message in sent
        if message["type"] == "http.response.body"
    )
    response_headers = {
        key.decode("latin-1").lower(): value.decode("latin-1")
        for key, value in response_start["headers"]
    }
    decoded_body = json.loads(response_body) if response_body else None
    return response_start["status"], response_headers, decoded_body


class APIContractTests(unittest.TestCase):
    def test_health_reports_versions(self):
        status, _, body = asgi_request("GET", "/api/v1/health")

        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "ok")
        self.assertIn("catalog_version", body)
        self.assertIn("schema_version", body)
        self.assertIn("evaluator_version", body)

    def test_scheme_list_contains_only_active_runtime_schemes(self):
        status, _, body = asgi_request("GET", "/api/v1/schemes")

        self.assertEqual(status, 200)
        catalog = load_catalog()
        active_ids = {
            scheme["id"]
            for scheme in catalog["schemes"]
            if scheme["visibility"] == "active"
        }
        returned_ids = {scheme["id"] for scheme in body["schemes"]}
        self.assertEqual(returned_ids, active_ids)
        self.assertNotIn("IN-CENTRAL-004", returned_ids)

    def test_scheme_details_returns_catalog_links_and_rejects_suppressed_scheme(self):
        status, _, body = asgi_request(
            "GET",
            "/api/v1/schemes/IN-CENTRAL-003",
        )
        missing_status, _, missing_body = asgi_request(
            "GET",
            "/api/v1/schemes/IN-CENTRAL-004",
        )

        self.assertEqual(status, 200)
        self.assertTrue(body["sources"])
        self.assertTrue(body["application_steps"])
        self.assertEqual(missing_status, 404)
        self.assertEqual(missing_body["error"]["code"], "scheme_not_found")

    def test_multiple_needs_merge_deterministically_without_eligibility(self):
        payload = {
            "profile": typed_profile(
                state="Karnataka",
                manufacturing=True,
            ),
            "support_needs": [
                "loan",
                "working_capital",
                "capital_support",
                "machinery_or_technology",
            ],
        }
        first_status, _, first_body = asgi_request(
            "POST",
            "/api/v1/discovery",
            payload,
        )
        second_status, _, second_body = asgi_request(
            "POST",
            "/api/v1/discovery",
            payload,
        )
        results = first_body["results"]

        self.assertEqual(first_status, 200)
        self.assertEqual(second_status, 200)
        self.assertEqual(first_body, second_body)
        scheme_ids = [item["scheme_id"] for item in results]
        self.assertEqual(len(scheme_ids), len(set(scheme_ids)))
        self.assertIn("IN-CENTRAL-003", scheme_ids)
        self.assertIn("KA-STATE-001", scheme_ids)
        for result in results:
            self.assertIn("route_relevance", result)
            self.assertTrue(result["what_is_unresolved"])
            self.assertNotIn("status", result)
            self.assertNotIn("outcome", result)

    def test_each_unique_need_is_discovered_and_merge_preserves_route_details(self):
        suggested = {
            "scheme_id": "IN-CENTRAL-001",
            "scheme_name": "PMMY",
            "support_type": "loan",
            "route_relevance": "needs_user_choice",
            "why_suggested": ["first reason"],
            "what_is_unresolved": ["first unresolved item"],
            "next_step": "review",
        }
        additional = {
            **suggested,
            "route_relevance": "possible",
            "why_suggested": ["second reason"],
            "what_is_unresolved": ["second unresolved item"],
        }
        payload = {
            "profile": typed_profile(),
            "support_needs": ["loan", "working_capital", "loan"],
        }
        with patch(
            "scheme_navigator.api.discover",
            side_effect=[[suggested], [additional]],
        ) as discover_mock:
            status, _, body = asgi_request(
                "POST",
                "/api/v1/discovery",
                payload,
            )

        self.assertEqual(status, 200)
        self.assertEqual(discover_mock.call_count, 2)
        result = body["results"][0]
        self.assertEqual(result["route_relevance"], "possible")
        self.assertEqual(result["why_suggested"], ["first reason", "second reason"])
        self.assertEqual(
            result["what_is_unresolved"],
            ["first unresolved item", "second unresolved item"],
        )

    def test_invalid_support_need_is_rejected(self):
        status, _, body = asgi_request(
            "POST",
            "/api/v1/discovery",
            {
                "profile": typed_profile(),
                "support_needs": ["invented_need"],
            },
        )

        self.assertEqual(status, 422)
        self.assertEqual(body["error"]["code"], "invalid_support_needs")

    def test_frontend_flat_profile_and_unknown_fields_are_rejected(self):
        flat_status, _, flat_body = asgi_request(
            "POST",
            "/api/v1/assessments",
            {
                "scheme_id": "IN-CENTRAL-003",
                "profile": {"business_size": "Micro", "manufacturing": True},
            },
        )
        unknown_status, _, unknown_body = asgi_request(
            "POST",
            "/api/v1/assessments",
            {
                "scheme_id": "IN-CENTRAL-003",
                "profile": typed_profile(
                    manufacturing=True,
                    frontend_eligibility_status="Potential match",
                ),
            },
        )

        self.assertEqual(flat_status, 422)
        self.assertEqual(flat_body["error"]["code"], "invalid_profile")
        self.assertEqual(unknown_status, 422)
        self.assertEqual(unknown_body["error"]["code"], "invalid_profile")

    def test_malformed_enum_and_negative_loan_amount_are_rejected(self):
        invalid_enum_status, _, _ = asgi_request(
            "POST",
            "/api/v1/assessments",
            {
                "scheme_id": "IN-CENTRAL-002",
                "profile": typed_profile(enterprise_size="Micro (assumed)"),
            },
        )
        negative_amount_status, _, _ = asgi_request(
            "POST",
            "/api/v1/assessments",
            {
                "scheme_id": "IN-CENTRAL-001",
                "profile": typed_profile(loan_amount_lakh=-1),
            },
        )

        self.assertEqual(invalid_enum_status, 422)
        self.assertEqual(negative_amount_status, 422)

    def test_assessment_is_exact_backend_result_and_cannot_accept_frontend_override(self):
        profile_data = typed_profile(manufacturing=False, udyam=True)
        status, _, body = asgi_request(
            "POST",
            "/api/v1/assessments",
            {
                "scheme_id": "IN-CENTRAL-003",
                "profile": profile_data,
            },
        )
        expected = assess_selected(
            Profile.from_dict(profile_data),
            "IN-CENTRAL-003",
        )
        override_status, _, override_body = asgi_request(
            "POST",
            "/api/v1/assessments",
            {
                "scheme_id": "IN-CENTRAL-003",
                "profile": profile_data,
                "outcome": "Potential match",
                "conditions": [],
            },
        )

        self.assertEqual(status, 200)
        self.assertEqual(body, expected)
        self.assertEqual(body["outcome"], "Not a match on known criteria")
        self.assertTrue(body["conditions"])
        self.assertIn("missing_information", body)
        self.assertIn("source_references", body)
        self.assertEqual(body["evaluator_version"], "1.1.0")
        self.assertEqual(override_status, 422)
        self.assertEqual(override_body["error"]["code"], "invalid_request")

    def test_client_claims_do_not_resolve_manual_review_rules(self):
        profile_data = typed_profile(
            enterprise_size="Micro",
            enterprise_size_verified=True,
            state="Karnataka",
            industrial_activity=True,
            qualifying_new_assets=True,
            zone_confirmed=True,
            guidelines_verified=True,
        )
        status, _, body = asgi_request(
            "POST",
            "/api/v1/assessments",
            {
                "scheme_id": "KA-STATE-001",
                "profile": profile_data,
            },
        )

        self.assertEqual(status, 200)
        activity_condition = next(
            item
            for item in body["conditions"]
            if item["label"] == "Eligible industrial activity"
        )
        classification_condition = next(
            item
            for item in body["conditions"]
            if item["label"] == "Enterprise classification"
        )
        self.assertEqual(activity_condition["status"], "Unknown")
        self.assertEqual(classification_condition["status"], "Unknown")

    def test_unknown_routes_and_methods_return_structured_errors(self):
        missing_status, _, missing_body = asgi_request("GET", "/api/v1/missing")
        method_status, _, method_body = asgi_request("PATCH", "/api/v1/health")

        self.assertEqual(missing_status, 404)
        self.assertEqual(missing_body["error"]["code"], "not_found")
        self.assertEqual(method_status, 405)
        self.assertEqual(method_body["error"]["code"], "method_not_allowed")

    def test_unexpected_error_does_not_expose_exception_details(self):
        with patch(
            "scheme_navigator.api.assess_selected",
            side_effect=RuntimeError("GROQ_API_KEY=secret C:\\private\\path"),
        ):
            status, _, body = asgi_request(
                "POST",
                "/api/v1/assessments",
                {
                    "scheme_id": "IN-CENTRAL-003",
                    "profile": typed_profile(manufacturing=True),
                },
            )

        self.assertEqual(status, 500)
        self.assertEqual(body["error"]["code"], "internal_error")
        serialized = json.dumps(body)
        self.assertNotIn("secret", serialized)
        self.assertNotIn("private", serialized)

    def test_cors_is_not_open_by_default(self):
        status, headers, _ = asgi_request(
            "GET",
            "/api/v1/health",
            headers={"origin": "https://untrusted.example"},
        )

        self.assertEqual(status, 200)
        self.assertNotIn("access-control-allow-origin", headers)

    def test_explanation_requires_explicit_confirmation_and_returns_deterministic_fallback(self):
        status, _, body = asgi_request(
            "POST",
            "/api/v1/assessments/IN-CENTRAL-003/explanation",
            {
                "profile": typed_profile(manufacturing=True, udyam=True),
                "free_tier_confirmed": False,
            },
        )

        self.assertEqual(status, 200)
        self.assertEqual(body["mode"], "deterministic")
        self.assertIn("scheme_id", body)
        self.assertIn("assessment_outcome", body)
        self.assertIn("conditions_unknown", body)

    def test_follow_up_disabled_returns_safe_deterministic_fallback(self):
        status, _, body = asgi_request(
            "POST",
            "/api/v1/assessments/IN-CENTRAL-003/follow-up",
            {
                "profile": typed_profile(manufacturing=True, udyam=True),
                "question": "What documents are listed?",
                "free_tier_confirmed": False,
            },
        )

        self.assertEqual(status, 200)
        self.assertEqual(body["mode"], "deterministic_fallback")
        self.assertEqual(body["text"], "The catalogue does not currently establish this answer.")
        self.assertEqual(body["source_ids"], [])
        self.assertIn("Free-tier", body["fallback_reason"])

    def test_assessment_record_export_recomputes_and_serializes_server_result(self):
        status, _, body = asgi_request(
            "POST",
            "/api/v1/assessment-records",
            {
                "scheme_id": "IN-CENTRAL-003",
                "profile": typed_profile(manufacturing=True, udyam=True),
            },
        )

        self.assertEqual(status, 200)
        self.assertEqual(body["record"]["scheme_id"], "IN-CENTRAL-003")
        self.assertIn("record_sha256", body["record"])
        self.assertIn('"record_sha256"', body["serialized"])
        self.assertNotIn("activity", body["record"]["profile"]["answers"])

    def test_assessment_record_replay_rejects_tampering_and_accepts_valid_record(self):
        create_status, _, created = asgi_request(
            "POST",
            "/api/v1/assessment-records",
            {
                "scheme_id": "IN-CENTRAL-003",
                "profile": typed_profile(manufacturing=True, udyam=True),
            },
        )
        self.assertEqual(create_status, 200)

        replay_status, _, replayed = asgi_request(
            "POST",
            "/api/v1/assessment-records/replay",
            {"record": created["record"]},
        )
        tampered = json.loads(json.dumps(created["record"]))
        tampered["assessment"]["outcome"] = "More information needed"

        tampered_status, _, tampered_body = asgi_request(
            "POST",
            "/api/v1/assessment-records/replay",
            {"record": tampered},
        )

        self.assertEqual(replay_status, 200)
        self.assertEqual(replayed["replayed"]["scheme_id"], "IN-CENTRAL-003")
        self.assertEqual(tampered_status, 422)
        self.assertEqual(tampered_body["error"]["code"], "record_rejected")


if __name__ == "__main__":
    unittest.main()
