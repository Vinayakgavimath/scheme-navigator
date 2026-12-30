"""Typed, in-memory applicant answer and evidence contract."""

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Optional, Tuple

from jsonschema import Draft202012Validator, FormatChecker


PROFILE_SCHEMA_PATH = Path(__file__).parent / "knowledge_base" / "profile.schema.json"
CONTRACT_VERSION = "1.1"
ANSWER_STATES = frozenset({"provided", "not_sure", "not_provided"})
ASSERTION_KINDS = frozenset(
    {"self_reported", "document_checked", "authoritative_lookup", "system_derived"}
)
VERIFICATION_STATUSES = frozenset({"unverified", "verified", "stale", "rejected"})
EVIDENCE_ORIGINS = frozenset({"user_provided", "official_lookup", "system_derived"})


class ProfileValidationError(ValueError):
    """Raised when an applicant profile violates the common answer contract."""


@dataclass(frozen=True)
class ProfileAnswer:
    value: Any
    answer_state: str
    assertion_kind: str = "self_reported"
    evidence_ids: Tuple[str, ...] = ()
    verification_status: str = "unverified"
    observed_at: Optional[str] = None
    effective_from: Optional[str] = None
    effective_to: Optional[str] = None
    derivation: Optional[Mapping[str, str]] = None

    def to_dict(self):
        answer = {
            "value": self.value,
            "answer_state": self.answer_state,
            "assertion_kind": self.assertion_kind,
            "evidence_ids": list(self.evidence_ids),
            "verification_status": self.verification_status,
        }
        if self.observed_at is not None:
            answer["observed_at"] = self.observed_at
        if self.effective_from is not None:
            answer["effective_from"] = self.effective_from
        if self.effective_to is not None:
            answer["effective_to"] = self.effective_to
        if self.derivation is not None:
            answer["derivation"] = dict(self.derivation)
        return answer


@dataclass(frozen=True)
class ApplicantEvidence:
    id: str
    origin: str
    verification_status: str
    evidence_type: str
    description: str
    reference: Optional[Mapping[str, Optional[str]]] = None

    def to_dict(self):
        record = {
            "id": self.id,
            "origin": self.origin,
            "verification_status": self.verification_status,
            "evidence_type": self.evidence_type,
            "description": self.description,
            "reference": dict(self.reference) if self.reference is not None else None,
        }
        return record


@dataclass(frozen=True)
class Profile:
    answers: Mapping[str, ProfileAnswer] = field(default_factory=dict)
    evidence: Tuple[ApplicantEvidence, ...] = ()
    entities: Mapping[str, Tuple[Mapping[str, Any], ...]] = field(default_factory=dict)
    contract_version: str = CONTRACT_VERSION

    @classmethod
    def from_dict(cls, data, profile_inputs=None):
        _validate_profile_dict(data)
        answers = {
            field_id: ProfileAnswer(
                value=item["value"],
                answer_state=item["answer_state"],
                assertion_kind=item["assertion_kind"],
                evidence_ids=tuple(item["evidence_ids"]),
                verification_status=item["verification_status"],
                observed_at=item.get("observed_at"),
                effective_from=item.get("effective_from"),
                effective_to=item.get("effective_to"),
                derivation=item.get("derivation"),
            )
            for field_id, item in data["answers"].items()
        }
        evidence = tuple(
            ApplicantEvidence(
                id=item["id"],
                origin=item["origin"],
                verification_status=item["verification_status"],
                evidence_type=item["evidence_type"],
                description=item["description"],
                reference=item.get("reference"),
            )
            for item in data["evidence"]
        )
        entities = {
            collection: tuple(records) if isinstance(records, list) else records
            for collection, records in data.get("entities", {}).items()
        }
        profile = cls(
            answers=answers,
            evidence=evidence,
            entities=entities,
            contract_version=data["contract_version"],
        )
        if profile_inputs is not None:
            _validate_profile_inputs(profile, profile_inputs)
        return profile

    @classmethod
    def from_legacy(cls, profile):
        if not isinstance(profile, Mapping):
            raise ProfileValidationError("Legacy profile must be a mapping.")

        answers = {}
        for field_id, raw_value in profile.items():
            if field_id in ("Not provided", "Not sure"):
                continue
            if raw_value == "Not provided":
                answer_state, value = "not_provided", None
            elif raw_value == "Not sure":
                answer_state, value = "not_sure", None
            elif raw_value is None:
                if field_id == "loan_amount_lakh":
                    answer_state, value = "not_provided", None
                else:
                    answer_state, value = "not_sure", None
            else:
                answer_state, value = "provided", raw_value
            answers[field_id] = ProfileAnswer(
                value=value,
                answer_state=answer_state,
                assertion_kind="self_reported",
                verification_status="unverified",
            )
        return cls(answers=answers)

    def to_dict(self):
        result = {
            "contract_version": self.contract_version,
            "answers": {
                field_id: answer.to_dict()
                for field_id, answer in self.answers.items()
            },
            "evidence": [item.to_dict() for item in self.evidence],
        }
        if self.entities:
            result["entities"] = {
                collection: list(records) if isinstance(records, tuple) else dict(records)
                for collection, records in self.entities.items()
            }
        return result

    def to_legacy_values(self):
        values = {}
        for field_id, answer in self.answers.items():
            if answer.answer_state == "not_provided":
                continue
            if answer.answer_state == "not_sure":
                values[field_id] = None
            else:
                values[field_id] = answer.value
        return values


def _validate_profile_dict(data):
    try:
        schema = json.loads(PROFILE_SCHEMA_PATH.read_text(encoding="utf-8"))
    except OSError as error:
        raise ProfileValidationError(f"Cannot read profile schema: {error}") from error
    except json.JSONDecodeError as error:
        raise ProfileValidationError(f"Invalid JSON in profile schema: {error}") from error

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda error: list(error.path))
    if errors:
        error = errors[0]
        path = ".".join(str(part) for part in error.path) or "<root>"
        raise ProfileValidationError(f"Invalid profile at {path}: {error.message}")
    if data.get("entities") and data["contract_version"] != "1.1":
        raise ProfileValidationError(
            "Structured business entities require profile contract version 1.1."
        )

    evidence_by_id = {}
    for record in data["evidence"]:
        if record["id"] in evidence_by_id:
            raise ProfileValidationError(f"Duplicate evidence ID: {record['id']}")
        evidence_by_id[record["id"]] = record

    answer_items = list(data["answers"].items())
    answer_items.extend(
        _nested_answer_items(data.get("entities", {}), "entities")
    )
    referenced_evidence = {
        evidence_id
        for _, answer in answer_items
        for evidence_id in answer["evidence_ids"]
    }
    missing_evidence = sorted(referenced_evidence - set(evidence_by_id))
    if missing_evidence:
        raise ProfileValidationError(
            f"Profile answer references missing evidence: {', '.join(missing_evidence)}"
        )

    for field_id, answer in answer_items:
        if answer["assertion_kind"] == "self_reported":
            if answer["verification_status"] == "verified":
                raise ProfileValidationError(
                    f"Self-reported answer {field_id} cannot be marked verified."
                )
        elif answer["assertion_kind"] == "authoritative_lookup":
            if not any(
                evidence_by_id[evidence_id]["origin"] == "official_lookup"
                and evidence_by_id[evidence_id]["verification_status"]
                == answer["verification_status"]
                and evidence_by_id[evidence_id]["reference"] is not None
                for evidence_id in answer["evidence_ids"]
            ):
                raise ProfileValidationError(
                    f"Authoritative lookup answer {field_id} requires matching official lookup evidence."
                )
        elif answer["assertion_kind"] == "document_checked":
            if not any(
                evidence_by_id[evidence_id]["origin"] == "user_provided"
                and evidence_by_id[evidence_id]["verification_status"]
                == answer["verification_status"]
                for evidence_id in answer["evidence_ids"]
            ):
                raise ProfileValidationError(
                    f"Document-checked answer {field_id} requires matching user-provided evidence."
                )
        elif answer["assertion_kind"] == "system_derived":
            if answer.get("derivation") is None:
                raise ProfileValidationError(
                    f"System-derived answer {field_id} requires a rule or mapping reference."
                )

    entity_ids = {}
    for collection, records in data.get("entities", {}).items():
        if not isinstance(records, list):
            continue
        ids = [record["id"] for record in records]
        if len(ids) != len(set(ids)):
            raise ProfileValidationError(f"Duplicate {collection} record ID.")
        entity_ids[collection] = set(ids)

    for project in data.get("entities", {}).get("projects", []):
        site_id = project.get("site_id")
        if site_id is not None and site_id not in entity_ids.get("sites", set()):
            raise ProfileValidationError(
                f"Project {project['id']} references missing site {site_id}."
            )
    for facility in data.get("entities", {}).get("facilities", []):
        lender_id = facility.get("lender_id")
        if lender_id is not None and lender_id not in entity_ids.get("lenders", set()):
            raise ProfileValidationError(
                f"Facility {facility['id']} references missing lender {lender_id}."
            )
    for site in data.get("entities", {}).get("sites", []):
        activity_ids = [activity["id"] for activity in site["activities"]]
        if len(activity_ids) != len(set(activity_ids)):
            raise ProfileValidationError(
                f"Site {site['id']} contains duplicate activity IDs."
            )
    for project in data.get("entities", {}).get("projects", []):
        for collection in ("milestones", "assets"):
            record_ids = [record["id"] for record in project[collection]]
            if len(record_ids) != len(set(record_ids)):
                raise ProfileValidationError(
                    f"Project {project['id']} contains duplicate {collection} IDs."
                )


def _nested_answer_items(value, path):
    if isinstance(value, Mapping):
        if "answer_state" in value and "evidence_ids" in value:
            yield path, value
            return
        for key, nested in value.items():
            yield from _nested_answer_items(nested, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, nested in enumerate(value):
            yield from _nested_answer_items(nested, f"{path}.{index}")


def _validate_profile_inputs(profile, profile_inputs):
    for field_id, answer in profile.answers.items():
        definition = profile_inputs.get(field_id)
        if definition is None:
            raise ProfileValidationError(f"Unsupported profile input: {field_id}")
        if answer.answer_state != "provided":
            continue

        value = answer.value
        data_type = definition["data_type"]
        if data_type in ("string", "enum"):
            valid = isinstance(value, str)
        elif data_type == "boolean_tristate":
            valid = type(value) is bool
        elif data_type == "number":
            valid = (
                isinstance(value, (int, float))
                and type(value) is not bool
                and math.isfinite(value)
            )
        else:
            valid = False
        if not valid:
            raise ProfileValidationError(
                f"Profile input {field_id} must have value type {data_type}."
            )


def normalize_profile(profile, profile_inputs=None):
    """Validate a contract profile or adapt a legacy flat mapping without inference."""
    if isinstance(profile, Profile):
        return Profile.from_dict(profile.to_dict(), profile_inputs)
    if isinstance(profile, Mapping) and (
        "contract_version" in profile or "answers" in profile or "evidence" in profile
    ):
        return Profile.from_dict(profile, profile_inputs)
    return Profile.from_legacy(profile)
