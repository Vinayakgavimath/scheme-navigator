import unittest

from scheme_navigator.engine import evaluate
from scheme_navigator.profile import Profile, ProfileValidationError, normalize_profile


class ProfileContractTests(unittest.TestCase):
    def profile_data(self, **answers):
        return {
            "contract_version": "1.0",
            "answers": answers,
            "evidence": [],
        }

    def answer(self, value, **overrides):
        answer = {
            "value": value,
            "answer_state": "provided",
            "assertion_kind": "self_reported",
            "evidence_ids": [],
            "verification_status": "unverified",
        }
        answer.update(overrides)
        return answer

    def result_for(self, profile, scheme_id):
        return next(item for item in evaluate(profile) if item["scheme_id"] == scheme_id)

    def test_valid_profile_round_trips_with_explicit_answer_state(self):
        profile_data = self.profile_data(
            manufacturing=self.answer(True),
            udyam=self.answer(None, answer_state="not_sure"),
        )

        profile = Profile.from_dict(profile_data)

        self.assertEqual(profile.to_dict(), profile_data)

    def test_structured_sites_projects_assets_lenders_and_facilities_round_trip(self):
        data = self.profile_data()
        data["contract_version"] = "1.1"
        data["entities"] = {
            "business_facts": {},
            "sites": [{
                "id": "site-1",
                "facts": {
                    "taluk": self.answer("Example Taluk"),
                },
                "activities": [{
                    "id": "site-1-activity-1",
                    "facts": {"description": self.answer("Garment production")},
                }],
            }],
            "projects": [{
                "id": "project-1",
                "site_id": "site-1",
                "facts": {"project_type": self.answer("Expansion")},
                "milestones": [{
                    "id": "milestone-1",
                    "facts": {"date": self.answer("2026-01-02")},
                }],
                "assets": [{
                    "id": "asset-1",
                    "facts": {"status": self.answer("Planned")},
                }],
            }],
            "lenders": [{
                "id": "lender-1",
                "facts": {"legal_name": self.answer("Example lender")},
            }],
            "facilities": [{
                "id": "facility-1",
                "lender_id": "lender-1",
                "facts": {"status": self.answer("Prospective")},
            }],
        }

        profile = Profile.from_dict(data)

        self.assertEqual(profile.to_dict(), data)

    def test_structured_record_with_missing_parent_reference_is_rejected(self):
        data = self.profile_data()
        data["contract_version"] = "1.1"
        data["entities"] = {
            "business_facts": {},
            "sites": [],
            "projects": [],
            "lenders": [],
            "facilities": [{
                "id": "facility-1",
                "lender_id": "missing-lender",
                "facts": {},
            }],
        }

        with self.assertRaisesRegex(ProfileValidationError, "references missing lender"):
            Profile.from_dict(data)

    def test_structured_entities_require_contract_version_1_1(self):
        data = self.profile_data()
        data["entities"] = {
            "sites": [],
            "projects": [],
            "lenders": [],
            "facilities": [],
        }

        with self.assertRaisesRegex(ProfileValidationError, "require profile contract version 1.1"):
            Profile.from_dict(data)

    def test_project_milestone_requires_a_valid_calendar_date(self):
        data = self.profile_data()
        data["entities"] = {
            "sites": [],
            "projects": [{
                "id": "project-1",
                "facts": {},
                "milestones": [{
                    "id": "milestone-1",
                    "facts": {"date": self.answer("2026-02-30")},
                }],
                "assets": [],
            }],
            "lenders": [],
            "facilities": [],
        }

        with self.assertRaises(ProfileValidationError):
            Profile.from_dict(data)

    def test_nested_profile_answers_cannot_claim_verification_without_matching_evidence(self):
        data = self.profile_data()
        data["contract_version"] = "1.1"
        data["entities"] = {
            "business_facts": {
                "udyam_registration_official_check": self.answer(
                    True,
                    verification_status="verified",
                ),
            },
            "sites": [],
            "projects": [],
            "lenders": [],
            "facilities": [],
        }

        with self.assertRaisesRegex(ProfileValidationError, "cannot be marked verified"):
            Profile.from_dict(data)

    def test_invalid_profile_structures_are_rejected(self):
        invalid_profiles = []

        missing_state = self.profile_data(manufacturing=self.answer(True))
        del missing_state["answers"]["manufacturing"]["answer_state"]
        invalid_profiles.append(missing_state)

        provided_without_value = self.profile_data(
            manufacturing=self.answer(None, answer_state="provided")
        )
        invalid_profiles.append(provided_without_value)

        unknown_assertion = self.profile_data(
            manufacturing=self.answer(True, assertion_kind="inferred")
        )
        invalid_profiles.append(unknown_assertion)

        with self.assertRaises(ProfileValidationError):
            Profile.from_dict({"answers": {}, "evidence": []})
        for data in invalid_profiles:
            with self.subTest(data=data):
                with self.assertRaises(ProfileValidationError):
                    Profile.from_dict(data)

    def test_evaluator_checks_answer_types_against_catalogue_profile_inputs(self):
        wrong_type = Profile.from_dict(self.profile_data(
            manufacturing=self.answer("yes"),
        ))

        with self.assertRaisesRegex(ProfileValidationError, "must have value type boolean_tristate"):
            evaluate(wrong_type)

        unknown_field = Profile.from_dict(self.profile_data(
            invented_field=self.answer("value"),
        ))
        with self.assertRaisesRegex(ProfileValidationError, "Unsupported profile input"):
            evaluate(unknown_field)

    def test_self_reported_answer_cannot_be_marked_verified(self):
        data = self.profile_data(
            manufacturing=self.answer(True, verification_status="verified")
        )

        with self.assertRaisesRegex(ProfileValidationError, "cannot be marked verified"):
            Profile.from_dict(data)

    def test_official_lookup_and_user_provided_evidence_keep_distinct_provenance(self):
        data = self.profile_data(
            manufacturing=self.answer(
                True,
                assertion_kind="authoritative_lookup",
                evidence_ids=["lookup-1"],
                verification_status="verified",
            )
        )
        data["evidence"] = [{
            "id": "lookup-1",
            "origin": "official_lookup",
            "verification_status": "verified",
            "evidence_type": "official_lookup",
            "description": "Official registration status lookup.",
            "reference": {
                "reference_type": "lookup",
                "reference_id": "registry-record",
                "locator": "Lookup result",
            },
        }]

        profile = Profile.from_dict(data)

        self.assertEqual(profile.answers["manufacturing"].assertion_kind, "authoritative_lookup")
        self.assertEqual(profile.answers["manufacturing"].verification_status, "verified")
        self.assertEqual(profile.evidence[0].origin, "official_lookup")
        self.assertEqual(profile.evidence[0].verification_status, "verified")
        zed = self.result_for(profile, "IN-CENTRAL-003")
        manufacturing = next(item for item in zed["conditions"] if item["rule_id"] == "ZED-R001")
        self.assertEqual(manufacturing["evidence"][0]["id"], "lookup-1")

    def test_stale_official_lookup_remains_unknown(self):
        data = self.profile_data(
            manufacturing=self.answer(
                True,
                assertion_kind="authoritative_lookup",
                evidence_ids=["lookup-1"],
                verification_status="stale",
            )
        )
        data["evidence"] = [{
            "id": "lookup-1",
            "origin": "official_lookup",
            "verification_status": "stale",
            "evidence_type": "official_lookup",
            "description": "Stale lookup.",
            "reference": {
                "reference_type": "lookup",
                "reference_id": "registry-record",
                "locator": None,
            },
        }]

        profile = Profile.from_dict(data)

        zed = self.result_for(profile, "IN-CENTRAL-003")
        manufacturing = next(item for item in zed["conditions"] if item["rule_id"] == "ZED-R001")
        self.assertEqual(zed["checks"]["Manufacturing business"], "Unknown")
        self.assertIn("stale", manufacturing["uncertainty_reason"])
        self.assertIn("manufacturing", manufacturing["missing_information"])
        self.assertEqual(manufacturing["evidence"][0]["verification_status"], "stale")

    def test_missing_evidence_reference_is_rejected(self):
        data = self.profile_data(
            manufacturing=self.answer(True, evidence_ids=["missing-evidence"])
        )

        with self.assertRaisesRegex(ProfileValidationError, "references missing evidence"):
            Profile.from_dict(data)

    def test_document_checked_answer_requires_verified_document_evidence(self):
        data = self.profile_data(
            enterprise_size=self.answer(
                "Small",
                assertion_kind="document_checked",
                evidence_ids=["document-1"],
                verification_status="verified",
            )
        )
        data["evidence"] = [{
            "id": "document-1",
            "origin": "user_provided",
            "verification_status": "unverified",
            "evidence_type": "certificate",
            "description": "User-provided certificate.",
            "reference": None,
        }]

        with self.assertRaisesRegex(ProfileValidationError, "requires matching user-provided"):
            Profile.from_dict(data)

    def test_verified_document_and_system_derived_facts_keep_their_origins(self):
        data = self.profile_data(
            enterprise_size=self.answer(
                "Small",
                assertion_kind="document_checked",
                evidence_ids=["certificate-1"],
                verification_status="verified",
            ),
            state=self.answer(
                "Karnataka",
                assertion_kind="system_derived",
                verification_status="verified",
                derivation={
                    "reference_type": "mapping",
                    "reference_id": "test-location-map",
                },
            ),
        )
        data["evidence"] = [{
            "id": "certificate-1",
            "origin": "user_provided",
            "verification_status": "verified",
            "evidence_type": "certificate",
            "description": "Checked certificate reference.",
            "reference": {
                "reference_type": "document",
                "reference_id": "test-certificate",
            },
        }]

        profile = Profile.from_dict(data)

        self.assertEqual(profile.answers["enterprise_size"].assertion_kind, "document_checked")
        self.assertEqual(profile.evidence[0].origin, "user_provided")
        self.assertEqual(profile.answers["state"].assertion_kind, "system_derived")
        self.assertEqual(
            profile.answers["state"].derivation["reference_type"],
            "mapping",
        )

    def test_system_derived_answer_requires_rule_or_mapping_reference(self):
        data = self.profile_data(
            state=self.answer(
                "Karnataka",
                assertion_kind="system_derived",
            )
        )

        with self.assertRaisesRegex(ProfileValidationError, "derivation.*required property"):
            Profile.from_dict(data)

    def test_unknown_answer_stays_unknown_and_identifies_missing_input(self):
        profile = Profile.from_dict(self.profile_data(
            manufacturing=self.answer(None, answer_state="not_provided"),
            udyam=self.answer(True),
        ))

        zed = self.result_for(profile, "IN-CENTRAL-003")
        manufacturing = next(item for item in zed["conditions"] if item["rule_id"] == "ZED-R001")

        self.assertEqual(zed["checks"]["Manufacturing business"], "Unknown")
        self.assertIn("manufacturing", zed["missing_information"])
        self.assertEqual(manufacturing["status"], "Unknown")
        self.assertEqual(manufacturing["uncertainty_reason"], "Not provided")

    def test_explicit_negative_answer_remains_not_satisfied(self):
        profile = Profile.from_dict(self.profile_data(
            manufacturing=self.answer(False),
            udyam=self.answer(True),
        ))

        zed = self.result_for(profile, "IN-CENTRAL-003")
        manufacturing = next(item for item in zed["conditions"] if item["rule_id"] == "ZED-R001")

        self.assertEqual(zed["checks"]["Manufacturing business"], "Not satisfied")
        self.assertEqual(manufacturing["status"], "Not satisfied")
        self.assertEqual(manufacturing["input_facts"][0]["answer_state"], "provided")
        self.assertEqual(manufacturing["input_facts"][0]["assertion_kind"], "self_reported")
        self.assertEqual(manufacturing["input_facts"][0]["verification_status"], "unverified")

    def test_satisfied_self_report_is_not_promoted_to_official_verification(self):
        profile = Profile.from_dict(self.profile_data(
            manufacturing=self.answer(True),
            udyam=self.answer(True),
        ))

        zed = self.result_for(profile, "IN-CENTRAL-003")
        manufacturing = next(item for item in zed["conditions"] if item["rule_id"] == "ZED-R001")

        self.assertEqual(zed["checks"]["Manufacturing business"], "Satisfied")
        self.assertEqual(manufacturing["input_facts"][0]["assertion_kind"], "self_reported")
        self.assertEqual(manufacturing["input_facts"][0]["verification_status"], "unverified")
        self.assertIn("has not independently verified", manufacturing["reason"])

    def test_condition_trace_identifies_rule_and_official_source(self):
        profile = Profile.from_dict(self.profile_data(
            manufacturing=self.answer(True),
            udyam=self.answer(True),
        ))

        zed = self.result_for(profile, "IN-CENTRAL-003")
        manufacturing = next(item for item in zed["conditions"] if item["rule_id"] == "ZED-R001")
        source = manufacturing["source_references"][0]

        self.assertEqual(zed["scheme_id"], "IN-CENTRAL-003")
        self.assertEqual(zed["outcome"], zed["status"])
        self.assertEqual(manufacturing["scheme_id"], zed["scheme_id"])
        self.assertEqual(source["source_id"], "SRC-ZED-FAQ")
        self.assertEqual(source["source_locator"], "FAQ question 4: Who can apply?")
        self.assertEqual(source["claim_verification_status"], "verified")
        self.assertTrue(source["official_url"].startswith("https://"))

    def test_unknown_conditional_applicability_keeps_legacy_outcome_and_names_trigger(self):
        profile = Profile.from_dict(self.profile_data(
            income_generating=self.answer(True),
        ))

        pmmy = self.result_for(profile, "IN-CENTRAL-001")
        tarun_plus = next(item for item in pmmy["conditions"] if item["rule_id"] == "PMMY-R002")

        self.assertEqual(pmmy["outcome"], "More information needed")
        self.assertEqual(pmmy["checks"]["Income-generating eligible activity"], "Unknown")
        self.assertNotIn("Tarun Plus prior Tarun repayment", pmmy["checks"])
        self.assertEqual(tarun_plus["status"], "Unknown")
        self.assertEqual(tarun_plus["applicability"], "unknown")
        self.assertEqual(tarun_plus["missing_information"], ["loan_amount_lakh"])
        self.assertIn("applicability cannot be determined", tarun_plus["uncertainty_reason"])

    def test_legacy_profile_adapter_preserves_outcomes_and_missing_states(self):
        legacy = {
            "activity": "small manufacturer",
            "manufacturing": True,
            "udyam": None,
            "loan_amount_lakh": None,
        }
        normalized = normalize_profile(legacy)

        self.assertEqual(
            normalized.to_legacy_values(),
            {
                "activity": "small manufacturer",
                "manufacturing": True,
                "udyam": None,
            },
        )
        old_results = evaluate(legacy)
        contract_results = evaluate(normalized)
        for old, contract in zip(old_results, contract_results):
            self.assertEqual(old["status"], contract["status"])
            self.assertEqual(old["checks"], contract["checks"])

        self.assertEqual(normalized.answers["manufacturing"].assertion_kind, "self_reported")
        self.assertEqual(normalized.answers["manufacturing"].verification_status, "unverified")
        self.assertEqual(normalized.answers["udyam"].answer_state, "not_sure")
        self.assertEqual(normalized.answers["loan_amount_lakh"].answer_state, "not_provided")
        self.assertNotIn("loan_amount_lakh", normalized.to_legacy_values())

    def test_evaluate_keeps_legacy_mapping_interface(self):
        legacy = {
            "activity": "small manufacturer",
            "manufacturing": True,
            "udyam": True,
        }

        results = evaluate(legacy)

        self.assertEqual(len(results), 5)
        self.assertEqual(
            self.result_for(legacy, "IN-CENTRAL-003")["checks"]["Manufacturing business"],
            "Satisfied",
        )
        self.assertNotIn("IN-CENTRAL-004", {item["scheme_id"] for item in results})


if __name__ == "__main__":
    unittest.main()
