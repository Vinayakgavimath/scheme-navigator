"""Stateless HTTP adapter for the existing Scheme Navigator domain layer."""

import json
import logging
import math
import os
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlsplit

from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.routing import Mount
from starlette.staticfiles import StaticFiles

from .assessment import assess_selected, scheme_details
from .assessment_record import (
    AssessmentRecordError,
    create_assessment_record,
    replay_assessment,
    serialize_assessment_record,
)
from .catalog import active_runtime_schemes, load_catalog
from .discovery import SCHEME_SUPPORT_NEEDS, discover
from .engine import EVALUATOR_VERSION
from .explanations import (
    ExplanationProviderError,
    answer_follow_up,
    explain_assessment,
)
from .groq_provider import GroqChatCompletionProvider
from .profile import ProfileValidationError, normalize_profile


LOGGER = logging.getLogger(__name__)
MAX_REQUEST_BYTES = 128 * 1024
CATALOG = load_catalog()
PROFILE_INPUTS = {item["id"]: item for item in CATALOG["profile_inputs"]}


class APIError(Exception):
    def __init__(self, status_code, code, message):
        self.status_code = status_code
        self.code = code
        self.message = message


def _error_response(status_code, code, message):
    return JSONResponse(
        {"error": {"code": code, "message": message}},
        status_code=status_code,
    )


def _api_error_handler(_, error):
    return _error_response(error.status_code, error.code, error.message)


def _http_error_handler(_, error):
    if error.status_code == 405:
        return _error_response(405, "method_not_allowed", "Method not allowed.")
    return _error_response(404, "not_found", "API endpoint not found.")


def _unexpected_error_handler(_, error):
    LOGGER.error("Unhandled API error (%s)", type(error).__name__)
    return _error_response(500, "internal_error", "An internal API error occurred.")


def _reject_constant(_):
    raise ValueError("Non-standard JSON constants are not supported.")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON object key.")
        result[key] = value
    return result


async def _read_json(request):
    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type != "application/json":
        raise APIError(415, "unsupported_media_type", "Send a JSON request body.")

    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_REQUEST_BYTES:
            raise APIError(413, "request_too_large", "Request body exceeds the size limit.")
        body.extend(chunk)
    if not body:
        raise APIError(400, "invalid_json", "Request body must contain a JSON object.")

    try:
        decoded = body.decode("utf-8")
        payload = json.loads(
            decoded,
            parse_constant=_reject_constant,
            object_pairs_hook=_unique_object,
        )
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        raise APIError(400, "invalid_json", "Request body must contain valid JSON.") from None
    if not isinstance(payload, dict):
        raise APIError(400, "invalid_request", "Request body must be a JSON object.")
    return payload


def _require_keys(payload, expected):
    if set(payload) != set(expected):
        raise APIError(
            422,
            "invalid_request",
            "Request body does not match the endpoint contract.",
        )


def _normalize_typed_profile(data):
    if not isinstance(data, dict) or not {
        "contract_version",
        "answers",
        "evidence",
    }.issubset(data):
        raise APIError(
            422,
            "invalid_profile",
            "Profile must use the supported typed answer and evidence contract.",
        )
    try:
        profile = normalize_profile(data, PROFILE_INPUTS)
    except (ProfileValidationError, TypeError, ValueError):
        raise APIError(
            422,
            "invalid_profile",
            "Profile does not match the supported typed answer and evidence contract.",
        ) from None

    for field_id, answer in profile.answers.items():
        if answer.answer_state != "provided":
            continue
        definition = PROFILE_INPUTS[field_id]
        value = answer.value
        if definition["data_type"] == "string" and not value.strip():
            raise APIError(
                422,
                "invalid_profile",
                "Provided string answers must not be empty.",
            )
        if definition["data_type"] == "enum":
            allowed_values = definition.get("allowed_values", [])
            if allowed_values and value not in allowed_values:
                raise APIError(
                    422,
                    "invalid_profile",
                    "Profile contains a value outside the supported catalogue options.",
                )
        if definition["data_type"] == "number":
            if not math.isfinite(value):
                raise APIError(422, "invalid_profile", "Profile contains an invalid number.")
            if field_id == "loan_amount_lakh" and value < 0:
                raise APIError(
                    422,
                    "invalid_profile",
                    "Loan amount cannot be negative.",
                )
    return profile


def _versioned(payload):
    return {
        "catalog_version": CATALOG["catalog_version"],
        "schema_version": CATALOG["schema_version"],
        **payload,
    }


async def health(_):
    return JSONResponse(
        {
            "status": "ok",
            "catalog_version": CATALOG["catalog_version"],
            "schema_version": CATALOG["schema_version"],
            "evaluator_version": EVALUATOR_VERSION,
        }
    )


async def list_schemes(_):
    return JSONResponse(
        _versioned({"schemes": active_runtime_schemes(CATALOG)})
    )


async def get_scheme(request):
    scheme_id = request.path_params["scheme_id"]
    active_ids = {
        scheme["id"] for scheme in active_runtime_schemes(CATALOG)
    }
    if scheme_id not in active_ids:
        raise APIError(404, "scheme_not_found", "Active scheme not found.")
    details = scheme_details(scheme_id, catalog=CATALOG)
    return JSONResponse(_versioned(details))


def _merge_discovery_results(result_sets):
    merged = {}
    relevance_rank = {"needs_user_choice": 0, "possible": 1}
    for results in result_sets:
        for result in results:
            scheme_id = result["scheme_id"]
            if scheme_id not in merged:
                merged[scheme_id] = dict(result)
                continue
            current = merged[scheme_id]
            if relevance_rank[result["route_relevance"]] > relevance_rank[
                current["route_relevance"]
            ]:
                current["route_relevance"] = result["route_relevance"]
            for key in ("why_suggested", "what_is_unresolved"):
                current[key] = list(dict.fromkeys(current[key] + result[key]))

    return [
        merged[scheme["id"]]
        for scheme in active_runtime_schemes(CATALOG)
        if scheme["id"] in merged
    ]


async def post_discovery(request):
    payload = await _read_json(request)
    _require_keys(payload, {"profile", "support_needs"})
    profile = _normalize_typed_profile(payload["profile"])
    support_needs = payload["support_needs"]
    if not isinstance(support_needs, list) or any(
        not isinstance(need, str) or need not in SCHEME_SUPPORT_NEEDS
        for need in support_needs
    ):
        raise APIError(
            422,
            "invalid_support_needs",
            "Support needs must be a list of supported catalogue values.",
        )

    facts = profile.to_legacy_values()
    discovery_profile = {
        field: facts[field]
        for field in ("state", "manufacturing")
        if field in facts
    }
    unique_needs = list(dict.fromkeys(support_needs))
    if unique_needs:
        result_sets = [
            discover(
                {**discovery_profile, "support_need": need},
                catalog=CATALOG,
            )
            for need in unique_needs
        ]
    else:
        result_sets = [
            discover(
                {**discovery_profile, "support_need": None},
                catalog=CATALOG,
            )
        ]
    results = _merge_discovery_results(result_sets)
    return JSONResponse(_versioned({"results": results}))


async def post_assessment(request):
    payload = await _read_json(request)
    _require_keys(payload, {"scheme_id", "profile"})
    scheme_id = payload["scheme_id"]
    if not isinstance(scheme_id, str) or not scheme_id:
        raise APIError(422, "invalid_scheme_id", "A canonical scheme ID is required.")
    profile = _normalize_typed_profile(payload["profile"])
    active_ids = {
        scheme["id"] for scheme in active_runtime_schemes(CATALOG)
    }
    if scheme_id not in active_ids:
        raise APIError(404, "scheme_not_found", "Active scheme not found.")
    result = assess_selected(profile, scheme_id, catalog=CATALOG)
    return JSONResponse(result)


def _groq_provider_for_request(free_tier_confirmed):
    if free_tier_confirmed is not True:
        return None, "AI explanations require explicit Free-tier confirmation."
    try:
        return GroqChatCompletionProvider.from_environment(), ""
    except ExplanationProviderError as error:
        return None, str(error)


def _explanation_payload(explanation):
    payload = asdict(explanation)
    payload["text"] = explanation.text
    return payload


async def post_assessment_explanation(request):
    payload = await _read_json(request)
    _require_keys(payload, {"profile", "free_tier_confirmed"})
    scheme_id = request.path_params["scheme_id"]
    if type(payload["free_tier_confirmed"]) is not bool:
        raise APIError(
            422,
            "invalid_confirmation",
            "Free-tier confirmation must be an explicit Boolean.",
        )
    profile = _normalize_typed_profile(payload["profile"])
    active_ids = {
        scheme["id"] for scheme in active_runtime_schemes(CATALOG)
    }
    if scheme_id not in active_ids:
        raise APIError(404, "scheme_not_found", "Active scheme not found.")
    assessment = assess_selected(profile, scheme_id, catalog=CATALOG)
    provider, unavailable_reason = _groq_provider_for_request(
        payload["free_tier_confirmed"]
    )
    explanation = explain_assessment(
        assessment,
        provider=provider,
        enabled=payload["free_tier_confirmed"],
        profile=profile,
        catalog=CATALOG,
        unavailable_reason=unavailable_reason,
    )
    return JSONResponse(_explanation_payload(explanation))


async def post_assessment_follow_up(request):
    payload = await _read_json(request)
    _require_keys(
        payload,
        {"profile", "question", "free_tier_confirmed"},
    )
    scheme_id = request.path_params["scheme_id"]
    if type(payload["free_tier_confirmed"]) is not bool:
        raise APIError(
            422,
            "invalid_confirmation",
            "Free-tier confirmation must be an explicit Boolean.",
        )
    if not isinstance(payload["question"], str):
        raise APIError(422, "invalid_question", "Question must be a string.")
    profile = _normalize_typed_profile(payload["profile"])
    active_ids = {
        scheme["id"] for scheme in active_runtime_schemes(CATALOG)
    }
    if scheme_id not in active_ids:
        raise APIError(404, "scheme_not_found", "Active scheme not found.")
    assessment = assess_selected(profile, scheme_id, catalog=CATALOG)
    provider, unavailable_reason = _groq_provider_for_request(
        payload["free_tier_confirmed"]
    )
    answer = answer_follow_up(
        assessment,
        payload["question"],
        provider=provider,
        enabled=payload["free_tier_confirmed"],
        profile=profile,
        catalog=CATALOG,
        unavailable_reason=unavailable_reason,
    )
    return JSONResponse(asdict(answer))


async def post_assessment_record(request):
    payload = await _read_json(request)
    _require_keys(payload, {"scheme_id", "profile"})
    scheme_id = payload["scheme_id"]
    if not isinstance(scheme_id, str) or not scheme_id:
        raise APIError(422, "invalid_scheme_id", "A canonical scheme ID is required.")
    profile = _normalize_typed_profile(payload["profile"])
    active_ids = {
        scheme["id"] for scheme in active_runtime_schemes(CATALOG)
    }
    if scheme_id not in active_ids:
        raise APIError(404, "scheme_not_found", "Active scheme not found.")
    assessment = assess_selected(profile, scheme_id, catalog=CATALOG)
    try:
        record = create_assessment_record(profile, assessment, catalog=CATALOG)
        serialized = serialize_assessment_record(record)
    except (AssessmentRecordError, ValueError):
        raise APIError(
            500,
            "record_creation_failed",
            "A safe assessment record could not be created.",
        ) from None
    return JSONResponse({
        "record": record,
        "serialized": serialized,
    })


async def post_assessment_record_replay(request):
    payload = await _read_json(request)
    _require_keys(payload, {"record"})
    record = payload["record"]
    if not isinstance(record, dict):
        raise APIError(422, "invalid_record", "Record must be a JSON object.")
    try:
        replayed = replay_assessment(record)
    except AssessmentRecordError:
        raise APIError(
            422,
            "record_rejected",
            "The assessment record is invalid, incompatible, or not reproducible.",
        ) from None
    return JSONResponse({
        "replayed": replayed,
    })


def _cors_origins():
    raw_origins = os.environ.get("SCHEME_NAVIGATOR_CORS_ORIGINS", "")
    origins = []
    for candidate in raw_origins.split(","):
        origin = candidate.strip()
        if not origin:
            continue
        parsed = urlsplit(origin)
        try:
            parsed.port
        except ValueError:
            raise RuntimeError(
                "SCHEME_NAVIGATOR_CORS_ORIGINS contains an invalid origin."
            ) from None
        if (
            origin == "*"
            or parsed.scheme not in ("http", "https")
            or not parsed.netloc
            or parsed.path
            or parsed.query
            or parsed.fragment
            or parsed.username is not None
            or parsed.password is not None
        ):
            raise RuntimeError("SCHEME_NAVIGATOR_CORS_ORIGINS contains an invalid origin.")
        origins.append(origin)
    return list(dict.fromkeys(origins))


FRONTEND_DIST = Path(__file__).resolve().parent.parent / "make-prototype" / "dist"


app_routes = [
    Route("/api/v1/health", health, methods=["GET"]),
    Route("/api/v1/schemes", list_schemes, methods=["GET"]),
    Route("/api/v1/schemes/{scheme_id:str}", get_scheme, methods=["GET"]),
    Route("/api/v1/discovery", post_discovery, methods=["POST"]),
    Route("/api/v1/assessments", post_assessment, methods=["POST"]),
    Route(
        "/api/v1/assessments/{scheme_id:str}/explanation",
        post_assessment_explanation,
        methods=["POST"],
    ),
    Route(
        "/api/v1/assessments/{scheme_id:str}/follow-up",
        post_assessment_follow_up,
        methods=["POST"],
    ),
    Route(
        "/api/v1/assessment-records",
        post_assessment_record,
        methods=["POST"],
    ),
    Route(
        "/api/v1/assessment-records/replay",
        post_assessment_record_replay,
        methods=["POST"],
    ),
]
if FRONTEND_DIST.is_dir():
    app_routes.append(
        Mount("/", app=StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")
    )

app = Starlette(
    debug=False,
    routes=app_routes,
    exception_handlers={
        APIError: _api_error_handler,
        404: _http_error_handler,
        405: _http_error_handler,
        Exception: _unexpected_error_handler,
    },
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins(),
    allow_methods=["GET", "POST"],
    allow_headers=["content-type"],
    allow_credentials=False,
)
