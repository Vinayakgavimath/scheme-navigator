import hashlib
import json

from .catalog import active_runtime_schemes, load_catalog
from .profile import ProfileValidationError, normalize_profile


CATALOG = load_catalog()
SCHEMES = active_runtime_schemes(CATALOG)
PROFILE_INPUTS = {item["id"]: item for item in CATALOG["profile_inputs"]}
SOURCES_BY_ID = {item["id"]: item for item in CATALOG["sources"]}
EVALUATOR_VERSION = "1.1.0"


def state(ok):
    return "Satisfied" if ok is True else "Not satisfied" if ok is False else "Unknown"


def normalize_tristate_answer(answer):
    if not isinstance(answer, str):
        raise ValueError(f"Unsupported tri-state answer: {answer!r}")
    answers = {
        "Not provided": (False, None),
        "Not sure": (True, None),
        "Yes": (True, True),
        "No": (True, False),
    }
    if answer not in answers:
        raise ValueError(f"Unsupported tri-state answer: {answer!r}")
    return answers[answer]


def profile_check(profile, field):
    if field not in profile:
        return "Unknown", "Not provided"
    value = profile[field]
    if value is None:
        return "Unknown", "Not sure"
    if type(value) is not bool:
        return "Unknown", "Unrecognized evidence"
    return state(value), None


def _verified_enum_value(profile, field, verification_field, catalog=CATALOG):
    profile_inputs = {item["id"]: item for item in catalog["profile_inputs"]}
    allowed = profile_inputs[field].get("allowed_values", [])
    if field not in profile:
        return None, "Not provided"
    value = profile[field]
    if value is None:
        return None, "Not sure"
    if value not in allowed:
        return None, "Unconfirmed or unsupported classification"

    verification, detail = profile_check(profile, verification_field)
    if verification != "Satisfied":
        if verification == "Not satisfied":
            detail = "Classification not verified"
        else:
            detail = f"Verification {detail.lower()}"
        return None, detail
    return value, None


def location_check(profile):
    if "state" not in profile:
        return "Unknown", "Not provided"
    state_name = profile["state"]
    if state_name == "Not provided":
        return "Unknown", "Not provided"
    if state_name in ("Not sure", "Unknown"):
        return "Unknown", "Not sure"
    if state_name is None or (isinstance(state_name, str) and not state_name.strip()):
        return "Unknown", "Not sure"
    if not isinstance(state_name, str):
        return "Unknown", "Unrecognized location"
    return state(state_name.strip().lower() in ("karnataka", "ka")), None


def _applies_when(profile, condition):
    field = condition["field"]
    if field not in profile or profile[field] is None:
        return None
    value = profile[field]
    expected = condition["value"]
    operators = {
        "gt": lambda left, right: left > right,
        "gte": lambda left, right: left >= right,
        "lt": lambda left, right: left < right,
        "lte": lambda left, right: left <= right,
        "eq": lambda left, right: left == right,
    }
    try:
        return operators[condition["operator"]](value, expected)
    except TypeError:
        return None


def evaluate_rule(rule, profile, catalog=CATALOG):
    condition_type = rule["condition_type"]
    field = rule["required_profile_field"]
    parameters = rule["parameters"]

    if rule["evaluation_status"] == "manual_review":
        return "Unknown", "Rule is blocked pending official review"

    if condition_type == "boolean_true":
        return profile_check(profile, field)

    if condition_type in ("verified_enum_equals", "verified_enum_in"):
        value, detail = _verified_enum_value(
            profile, field, parameters["verification_field"], catalog
        )
        if value is None:
            return "Unknown", detail
        if condition_type == "verified_enum_equals":
            return state(value == parameters["expected_value"]), None
        return state(value in parameters["accepted_values"]), None

    if condition_type == "enum_in":
        if field not in profile:
            return "Unknown", "Not provided"
        value = profile[field]
        if value is None:
            return "Unknown", "Not sure"
        if not isinstance(value, str):
            return "Unknown", "Unrecognized evidence"
        accepted = {item.casefold() for item in parameters["accepted_values"]}
        return state(value.casefold() in accepted), None

    if condition_type == "location_is_karnataka":
        return location_check(profile)

    if condition_type in ("conditional_boolean_true", "conditional_number_lte"):
        applies = _applies_when(profile, parameters["applies_when"])
        if applies is not True:
            return None, None
        if condition_type == "conditional_number_lte":
            value = profile.get(field)
            if field not in profile:
                return "Unknown", "Not provided"
            if value is None:
                return "Unknown", "Not sure"
            if type(value) not in (int, float):
                return "Unknown", "Unrecognized evidence"
            return state(value <= parameters["max_value"]), None
        return profile_check(profile, field)

    if condition_type == "boolean_true_or_stage_in":
        status, detail = profile_check(profile, field)
        if status != "Unknown":
            return status, detail
        fallback_field = parameters["fallback_field"]
        fallback_value = profile.get(fallback_field)
        if fallback_value in parameters["fallback_values"]:
            return "Not satisfied", None
        return status, detail

    if condition_type == "manual_review":
        return "Unknown", "Requires manual review"

    raise ValueError(f"Unsupported condition type in rule {rule['id']}: {condition_type}")


def result(statuses, details, reasons, next_steps, scheme):
    if "Not satisfied" in statuses.values():
        overall = "Not a match on known criteria"
    elif "Unknown" in statuses.values():
        overall = "More information needed"
    else:
        overall = "Potential match"
    return {
        "scheme": scheme,
        "status": overall,
        "checks": statuses,
        "check_details": {key: value for key, value in details.items() if value},
        "reasons": reasons,
        "next_steps": next_steps,
    }


def _evidence_issue(rule, profile, legacy_profile):
    field_ids = [rule["required_profile_field"]] + rule["additional_profile_fields"]
    if rule["condition_type"] in ("conditional_boolean_true", "conditional_number_lte"):
        condition = rule["parameters"]["applies_when"]
        applies = _applies_when(legacy_profile, condition)
        if applies is False:
            return None
        if applies is None:
            field_ids = [condition["field"]]

    evidence_by_id = {item.id: item for item in profile.evidence}
    for field_id in field_ids:
        answer = profile.answers.get(field_id)
        if answer is None:
            continue
        if answer.verification_status in ("stale", "rejected"):
            return f"{field_id} evidence is {answer.verification_status}."
        if (
            answer.assertion_kind != "self_reported"
            and answer.verification_status != "verified"
        ):
            return f"{field_id} evidence is not verified."
        for evidence_id in answer.evidence_ids:
            evidence = evidence_by_id[evidence_id]
            if evidence.verification_status != "verified":
                return f"Linked evidence for {field_id} is {evidence.verification_status}."
    return None


def _condition_trace(rule, profile, status, detail, catalog=CATALOG):
    applies = None
    if status is None and rule["condition_type"] in (
        "conditional_boolean_true",
        "conditional_number_lte",
    ):
        applies = _applies_when(profile.to_legacy_values(), rule["parameters"]["applies_when"])
    applicability = (
        "not_applicable" if status is None and applies is False
        else "unknown" if status is None
        else "applicable"
    )
    trace_status = "Unknown" if status is None and applicability == "unknown" else status

    field_ids = [rule["required_profile_field"]] + rule["additional_profile_fields"]
    input_facts = []
    linked_evidence = {}
    missing_information = []
    for field_id in field_ids:
        answer = profile.answers.get(field_id)
        if answer is None:
            answer_state = "not_provided"
            assertion_kind = None
            verification_status = None
            evidence_ids = []
        else:
            answer_state = answer.answer_state
            assertion_kind = answer.assertion_kind
            verification_status = answer.verification_status
            evidence_ids = list(answer.evidence_ids)
        input_facts.append({
            "field_id": field_id,
            "answer_state": answer_state,
            "assertion_kind": assertion_kind,
            "verification_status": verification_status,
            "evidence_ids": evidence_ids,
        })
        for evidence_id in evidence_ids:
            evidence = next(item for item in profile.evidence if item.id == evidence_id)
            linked_evidence[evidence_id] = evidence.to_dict()

        if (
            applicability != "unknown"
            and trace_status == "Unknown"
            and answer_state != "provided"
            and field_id not in missing_information
        ):
            missing_information.append(field_id)

    detail_text = (detail or "").casefold()
    if trace_status == "Unknown" and any(
        phrase in detail_text
        for phrase in (
            "not verified",
            "verification",
            "unconfirmed",
            "unsupported classification",
            "unrecognized",
            "stale",
            "rejected",
        )
    ):
        for field_id in field_ids:
            if field_id not in missing_information:
                missing_information.append(field_id)
    if applicability == "unknown":
        trigger_field = rule["parameters"]["applies_when"]["field"]
        missing_information = [trigger_field]
    if trace_status == "Unknown" and rule["evaluation_status"] == "manual_review":
        missing_information = list(dict.fromkeys(field_ids))

    source = next(
        item for item in catalog["sources"]
        if item["id"] == rule["source_id"]
    )
    source_reference = {
        "source_id": source["id"],
        "source_version_id": _source_version_id(source),
        "publisher": source["publisher"],
        "title": source["title"],
        "official_url": source["official_url"],
        "source_locator": rule["source_locator"],
        "source_verification_status": source["verification_status"],
        "claim_verification_status": rule["verification_status"],
    }

    if trace_status == "Unknown":
        if applicability == "unknown":
            reason = "The condition's applicability cannot be determined from the available profile."
        elif rule["evaluation_status"] == "manual_review":
            reason = (
                "This condition remains Unknown because the applicable scheme criteria "
                "are not currently encoded or resolved. Applicant answers do not resolve it."
            )
        else:
            reason = detail or "The available profile information does not determine this condition."
    elif trace_status == "Not satisfied":
        reason = (
            rule["failure_explanation"]
            or "The available profile information does not meet the encoded condition."
        )
    elif trace_status == "Satisfied":
        if any(
            fact["assertion_kind"] == "self_reported"
            and fact["verification_status"] != "verified"
            for fact in input_facts
        ):
            reason = (
                "The encoded condition is satisfied based on user-provided information; "
                "Scheme Navigator has not independently verified it."
            )
        else:
            reason = (
                "The encoded condition is satisfied by the available facts; "
                "their origin and verification status are reported separately."
            )
    elif applicability == "unknown":
        reason = "The condition's applicability cannot be determined from the available profile."
    else:
        reason = None

    return {
        "rule_id": rule["id"],
        "scheme_id": rule["scheme_id"],
        "label": rule["label"],
        "status": trace_status,
        "applicability": applicability,
        "reason": reason,
        "uncertainty_reason": reason if trace_status == "Unknown" else None,
        "input_facts": input_facts,
        "evidence": list(linked_evidence.values()),
        "missing_information": missing_information,
        "source_references": [source_reference],
    }


def _source_version_id(source):
    serialized = json.dumps(
        source,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    digest = hashlib.sha256(serialized).hexdigest()[:16]
    return f"{source['id']}:{digest}"


def evaluate(profile, scheme_id=None, catalog=None):
    catalog = catalog or CATALOG
    profile_inputs = {item["id"]: item for item in catalog["profile_inputs"]}
    normalized_profile = normalize_profile(profile, profile_inputs)
    legacy_profile = normalized_profile.to_legacy_values()
    results = []
    rules_by_scheme = {}
    for rule in catalog["eligibility_rules"]:
        rules_by_scheme.setdefault(rule["scheme_id"], []).append(rule)

    schemes = active_runtime_schemes(catalog)
    if scheme_id is not None:
        schemes = [scheme for scheme in schemes if scheme["id"] == scheme_id]
        if not schemes:
            raise ValueError(f"Scheme is not active or discoverable: {scheme_id}")

    for scheme in schemes:
        checks = {}
        details = {}
        reasons = list(scheme["cautions"])
        conditions = []
        for rule in rules_by_scheme.get(scheme["id"], []):
            status, detail = evaluate_rule(rule, legacy_profile, catalog)
            evidence_issue = _evidence_issue(rule, normalized_profile, legacy_profile)
            if evidence_issue:
                if status is not None:
                    status = "Unknown"
                detail = evidence_issue
            conditions.append(
                _condition_trace(rule, normalized_profile, status, detail, catalog)
            )
            if status is None:
                continue
            checks[rule["label"]] = status
            if detail:
                details[rule["label"]] = detail
            if status == "Not satisfied" and rule["failure_explanation"]:
                reasons.append(rule["failure_explanation"])
        assessment_result = result(checks, details, reasons, scheme["next_steps"], scheme)
        missing_information = []
        source_references = []
        for condition in conditions:
            for field_id in condition["missing_information"]:
                if field_id not in missing_information:
                    missing_information.append(field_id)
            source_references.extend(condition["source_references"])
        assessment_result.update({
            "scheme_id": scheme["id"],
            "outcome": assessment_result["status"],
            "conditions": conditions,
            "missing_information": missing_information,
            "source_references": source_references,
            "catalog_version": catalog["catalog_version"],
            "schema_version": catalog["schema_version"],
            "evaluator_version": EVALUATOR_VERSION,
        })
        results.append(assessment_result)
    return results


def validate_profile(profile):
    try:
        profile = normalize_profile(profile).to_legacy_values()
    except ProfileValidationError as error:
        return [str(error)]

    errors = []
    if not profile.get("activity"):
        errors.append("Describe the business activity.")
    if profile.get("enterprise_size") not in (None, "Micro", "Small", "Medium", "Not sure"):
        errors.append("Choose a valid enterprise classification.")
    if (
        "enterprise_size_verified" in profile
        and profile["enterprise_size_verified"] is not None
        and type(profile["enterprise_size_verified"]) is not bool
    ):
        errors.append("Confirm whether the enterprise classification is verified.")
    if profile.get("loan_amount_lakh") is not None and profile["loan_amount_lakh"] < 0:
        errors.append("Loan amount cannot be negative.")
    return errors
