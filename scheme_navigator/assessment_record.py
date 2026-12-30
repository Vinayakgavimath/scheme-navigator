"""Explicit, minimized assessment export and deterministic replay helpers."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from .catalog import load_catalog
from .engine import EVALUATOR_VERSION, evaluate
from .profile import normalize_profile
from .release import load_release


ASSESSMENT_RECORD_SCHEMA_PATH = (
    Path(__file__).parent
    / "knowledge_base"
    / "assessment-record.schema.json"
)


class AssessmentRecordError(ValueError):
    """Raised for invalid, incompatible, or non-reproducible records."""


def _canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _record_hash(record):
    without_hash = dict(record)
    without_hash.pop("record_sha256", None)
    return hashlib.sha256(_canonical_json(without_hash).encode("utf-8")).hexdigest()


def _rule_input_ids(catalog, scheme_id):
    field_ids = set()
    for rule in catalog["eligibility_rules"]:
        if rule["scheme_id"] != scheme_id:
            continue
        field_ids.add(rule["required_profile_field"])
        field_ids.update(rule["additional_profile_fields"])
        applies_when = rule["parameters"].get("applies_when")
        if applies_when:
            field_ids.add(applies_when["field"])
    return field_ids


def minimize_profile(profile, catalog, scheme_id):
    normalized = normalize_profile(
        profile,
        {item["id"]: item for item in catalog["profile_inputs"]},
    )
    serialized = normalized.to_dict()
    allowed_fields = _rule_input_ids(catalog, scheme_id)
    answers = {
        field_id: answer
        for field_id, answer in serialized["answers"].items()
        if field_id in allowed_fields
    }
    evidence_ids = {
        evidence_id
        for answer in answers.values()
        for evidence_id in answer["evidence_ids"]
    }
    return {
        "contract_version": serialized["contract_version"],
        "answers": answers,
        "evidence": [
            item for item in serialized["evidence"]
            if item["id"] in evidence_ids
        ],
    }


def _release_info(catalog, scheme_id):
    release_id = f"v{catalog['catalog_version']}"
    release = load_release(release_id)
    scheme = next(item for item in catalog["schemes"] if item["id"] == scheme_id)
    source_ids = set(scheme["source_ids"])
    source_ids.update(
        rule["source_id"]
        for rule in catalog["eligibility_rules"]
        if rule["scheme_id"] == scheme_id
    )
    return {
        "release_id": release_id,
        "catalog_version": catalog["catalog_version"],
        "schema_version": catalog["schema_version"],
        "catalog_sha256": release["catalog_sha256"],
        "schema_sha256": release["schema_sha256"],
        "source_versions": {
            source["id"]: _source_version_id(source)
            for source in catalog["sources"]
            if source["id"] in source_ids
        },
    }


def _source_version_id(source):
    contents = _canonical_json(source).encode("utf-8")
    digest = hashlib.sha256(contents).hexdigest()[:16]
    return f"{source['id']}:{digest}"


def create_assessment_record(
    profile,
    assessment,
    catalog=None,
    evaluated_at=None,
):
    catalog = catalog or load_catalog()
    if assessment["scheme_id"] not in {
        scheme["id"] for scheme in catalog["schemes"]
        if scheme["visibility"] == "active"
    }:
        raise AssessmentRecordError("Assessment does not refer to an active scheme.")
    release = _release_info(catalog, assessment["scheme_id"])
    record = {
        "record_version": "1.0",
        "evaluated_at": evaluated_at
        or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "evaluator_version": EVALUATOR_VERSION,
        "release": release,
        "scheme_id": assessment["scheme_id"],
        "profile": minimize_profile(profile, catalog, assessment["scheme_id"]),
        "assessment": assessment,
    }
    record["record_sha256"] = _record_hash(record)
    _validate_record(record)
    return record


def serialize_assessment_record(record):
    _validate_record(record)
    expected_hash = _record_hash(record)
    if record.get("record_sha256") != expected_hash:
        raise AssessmentRecordError("Assessment record hash does not match its contents.")
    return json.dumps(record, ensure_ascii=False, indent=2, sort_keys=True)


def _validate_record(record):
    try:
        schema = json.loads(ASSESSMENT_RECORD_SCHEMA_PATH.read_text(encoding="utf-8"))
    except OSError as error:
        raise AssessmentRecordError(f"Cannot read assessment-record schema: {error}") from error
    except json.JSONDecodeError as error:
        raise AssessmentRecordError(f"Invalid assessment-record schema: {error}") from error
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(record),
        key=lambda error: list(error.path),
    )
    if errors:
        error = errors[0]
        location = ".".join(str(item) for item in error.path) or "<root>"
        raise AssessmentRecordError(
            f"Invalid assessment record at {location}: {error.message}"
        )


def replay_assessment(record):
    _validate_record(record)
    if record["evaluator_version"] != EVALUATOR_VERSION:
        raise AssessmentRecordError(
            "Assessment uses a different evaluator version and cannot be replayed here."
        )
    release = load_release(record["release"]["release_id"])
    if (
        release["catalog_sha256"] != record["release"]["catalog_sha256"]
        or release["schema_sha256"] != record["release"]["schema_sha256"]
    ):
        raise AssessmentRecordError("Assessment release fingerprint does not match.")
    if record.get("record_sha256") != _record_hash(record):
        raise AssessmentRecordError("Assessment record hash does not match its contents.")

    replayed = evaluate(
        record["profile"],
        scheme_id=record["scheme_id"],
        catalog=release["catalog"],
    )
    if len(replayed) != 1:
        raise AssessmentRecordError("Replay did not produce exactly one scheme result.")
    expected_conditions = {
        item["rule_id"]: item["status"]
        for item in record["assessment"]["conditions"]
    }
    actual_conditions = {
        item["rule_id"]: item["status"]
        for item in replayed[0]["conditions"]
    }
    if (
        replayed[0]["outcome"] != record["assessment"]["outcome"]
        or actual_conditions != expected_conditions
    ):
        raise AssessmentRecordError("Replayed result differs from the exported assessment.")
    return replayed[0]
