import json
from copy import deepcopy
from datetime import date
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


KNOWLEDGE_BASE_DIR = Path(__file__).parent / "knowledge_base"
DEFAULT_CATALOG_PATH = KNOWLEDGE_BASE_DIR / "catalog.json"
DEFAULT_SCHEMA_PATH = KNOWLEDGE_BASE_DIR / "schema.json"


class CatalogValidationError(ValueError):
    pass


def _unique_records(records, collection_name):
    ids = [record["id"] for record in records]
    duplicates = sorted({record_id for record_id in ids if ids.count(record_id) > 1})
    if duplicates:
        raise CatalogValidationError(
            f"Duplicate {collection_name} IDs: {', '.join(duplicates)}"
        )
    return {record["id"]: record for record in records}


def _catalog_version_tuple(version):
    try:
        parts = tuple(int(part) for part in version.split("."))
    except (AttributeError, ValueError) as error:
        raise CatalogValidationError(
            f"Invalid catalogue version: {version!r}"
        ) from error
    if len(parts) != 3:
        raise CatalogValidationError(f"Invalid catalogue version: {version!r}")
    return parts


def validate_catalog(data, schema=None):
    if schema is None:
        schema = json.loads(DEFAULT_SCHEMA_PATH.read_text(encoding="utf-8"))

    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda error: list(error.path))
    if errors:
        error = errors[0]
        path = ".".join(str(part) for part in error.path) or "<root>"
        raise CatalogValidationError(f"Invalid catalogue at {path}: {error.message}")

    collections = {
        name: _unique_records(data[name], name)
        for name in (
            "authorities",
            "profile_inputs",
            "schemes",
            "eligibility_rules",
            "benefits",
            "activities",
            "documents",
            "application_steps",
            "sources",
            "evidence",
        )
    }
    schemes = collections["schemes"]
    profile_inputs = collections["profile_inputs"]
    sources = collections["sources"]
    extended_evidence_governance = (
        _catalog_version_tuple(data["catalog_version"]) >= (1, 3, 0)
    )
    if extended_evidence_governance:
        source_as_of_date = date.fromisoformat(data["source_as_of_date"])
        for source in data["sources"]:
            checked_at = date.fromisoformat(source["checked_at"])
            if checked_at > source_as_of_date:
                raise CatalogValidationError(
                    f"Source {source['id']} was checked after the catalogue as-of date"
                )

    for scheme in data["schemes"]:
        if scheme["authority_id"] not in collections["authorities"]:
            raise CatalogValidationError(
                f"Scheme {scheme['id']} references missing authority {scheme['authority_id']}"
            )
        for source_id in scheme["source_ids"]:
            if source_id not in sources:
                raise CatalogValidationError(
                    f"Scheme {scheme['id']} references missing source {source_id}"
                )
        for field in ("benefit_ids", "activity_ids", "document_ids", "application_step_ids"):
            collection_name = {
                "benefit_ids": "benefits",
                "activity_ids": "activities",
                "document_ids": "documents",
                "application_step_ids": "application_steps",
            }[field]
            for record_id in scheme[field]:
                record = collections[collection_name].get(record_id)
                if record is None or record["scheme_id"] != scheme["id"]:
                    raise CatalogValidationError(
                        f"Scheme {scheme['id']} has invalid {field} reference {record_id}"
                    )

    claims = {}
    for claim_type in ("eligibility_rule", "benefit", "activity", "document", "application_step"):
        collection_name = {
            "eligibility_rule": "eligibility_rules",
            "benefit": "benefits",
            "activity": "activities",
            "document": "documents",
            "application_step": "application_steps",
        }[claim_type]
        for record in data[collection_name]:
            if record["scheme_id"] not in schemes:
                raise CatalogValidationError(
                    f"{claim_type} {record['id']} references missing scheme {record['scheme_id']}"
                )
            if record["source_id"] not in sources:
                raise CatalogValidationError(
                    f"{claim_type} {record['id']} references missing source {record['source_id']}"
                )
            claims[(claim_type, record["id"])] = record

    parameter_requirements = {
        "verified_enum_equals": ("expected_value", "verification_field"),
        "verified_enum_in": ("accepted_values", "verification_field"),
        "enum_in": ("accepted_values",),
        "conditional_boolean_true": ("applies_when",),
        "conditional_number_lte": ("applies_when", "max_value"),
        "boolean_true_or_stage_in": ("fallback_field", "fallback_values"),
    }
    for rule in data["eligibility_rules"]:
        if rule["required_profile_field"] not in profile_inputs:
            raise CatalogValidationError(
                f"Rule {rule['id']} references missing profile input {rule['required_profile_field']}"
            )
        for field in rule["additional_profile_fields"]:
            if field not in profile_inputs:
                raise CatalogValidationError(
                    f"Rule {rule['id']} references missing profile input {field}"
                )
        parameters = rule["parameters"]
        for field in (
            parameters.get("verification_field"),
            parameters.get("fallback_field"),
            parameters.get("applies_when", {}).get("field"),
        ):
            if field and field not in profile_inputs:
                raise CatalogValidationError(
                    f"Rule {rule['id']} references missing profile input {field}"
                )
        missing_parameters = [
            name for name in parameter_requirements.get(rule["condition_type"], ())
            if name not in parameters
        ]
        if missing_parameters:
            raise CatalogValidationError(
                f"Rule {rule['id']} is missing parameters: {', '.join(missing_parameters)}"
            )
        if rule["effective_from"] and rule["effective_to"]:
            if rule["effective_to"] < rule["effective_from"]:
                raise CatalogValidationError(
                    f"Rule {rule['id']} ends before it becomes effective"
                )

    evidence_by_claim = {}
    for evidence in data["evidence"]:
        key = (evidence["claim_type"], evidence["claim_id"])
        claim = claims.get(key)
        if claim is None:
            raise CatalogValidationError(
                f"Evidence {evidence['id']} references missing claim {key[0]}:{key[1]}"
            )
        if evidence["source_id"] not in sources:
            raise CatalogValidationError(
                f"Evidence {evidence['id']} references missing source {evidence['source_id']}"
            )
        if evidence["source_id"] != claim["source_id"]:
            raise CatalogValidationError(
                f"Evidence {evidence['id']} source does not match claim {evidence['claim_id']}"
            )
        evidence_by_claim.setdefault(key, []).append(evidence)

    required_evidence = {
        ("eligibility_rule", rule["id"])
        for rule in data["eligibility_rules"]
    }
    missing_rule_evidence = sorted(required_evidence - set(evidence_by_claim))
    if missing_rule_evidence:
        claim_type, claim_id = missing_rule_evidence[0]
        raise CatalogValidationError(f"Missing eligibility evidence for rule {claim_id}")

    if extended_evidence_governance:
        review_note_fields = {
            "benefit": "uncertainty_note",
            "activity": "note",
            "document": "description",
            "application_step": "description",
        }
        for key, claim in claims.items():
            claim_type, claim_id = key
            linked_evidence = evidence_by_claim.get(key, [])
            if claim_type == "eligibility_rule":
                review_notes = [
                    evidence["review_note"].strip()
                    for evidence in linked_evidence
                    if evidence["review_note"].strip()
                ]
                review_note = " ".join(review_notes)
            else:
                review_note = claim[review_note_fields[claim_type]].strip()

            if claim["verification_status"] != "verified" and not review_note:
                raise CatalogValidationError(
                    f"Unresolved {claim_type} {claim_id} requires a review or uncertainty note"
                )

            if claim["verification_status"] == "verified":
                if not claim["source_locator"]:
                    raise CatalogValidationError(
                        f"Verified {claim_type} {claim_id} requires a source locator"
                    )
                matching_evidence = [
                    evidence for evidence in linked_evidence
                    if evidence["verification_status"] == "verified"
                    and evidence["source_id"] == claim["source_id"]
                    and evidence["source_locator"]
                ]
                if not matching_evidence:
                    raise CatalogValidationError(
                        f"Missing verified evidence for {claim_type} {claim_id}"
                    )

            for evidence in linked_evidence:
                if evidence["verification_status"] != claim["verification_status"]:
                    raise CatalogValidationError(
                        f"Evidence {evidence['id']} verification status does not match "
                        f"{claim_type} {claim_id}"
                    )

    return data


def load_catalog(catalog_path=None, schema_path=None):
    catalog_path = Path(catalog_path) if catalog_path else DEFAULT_CATALOG_PATH
    schema_path = Path(schema_path) if schema_path else DEFAULT_SCHEMA_PATH
    try:
        data = json.loads(catalog_path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except OSError as error:
        raise CatalogValidationError(f"Cannot read knowledge base: {error}") from error
    except json.JSONDecodeError as error:
        raise CatalogValidationError(f"Invalid JSON in knowledge base: {error}") from error
    return validate_catalog(data, schema)


def active_runtime_schemes(catalog):
    benefits = {}
    for benefit in catalog["benefits"]:
        benefits.setdefault(benefit["scheme_id"], []).append(benefit["display_text"])

    steps = {}
    for step in catalog["application_steps"]:
        steps.setdefault(step["scheme_id"], []).append(step)

    runtime_schemes = []
    for source_scheme in catalog["schemes"]:
        if source_scheme["visibility"] != "active":
            continue
        scheme = deepcopy(source_scheme)
        scheme["kind"] = scheme["support_type"]
        scheme["url"] = scheme["official_scheme_url"]
        scheme["benefit"] = " ".join(benefits.get(scheme["id"], []))
        scheme["next_steps"] = [
            step["description"]
            for step in sorted(steps.get(scheme["id"], []), key=lambda item: item["order"])
        ]
        runtime_schemes.append(scheme)
    return runtime_schemes
