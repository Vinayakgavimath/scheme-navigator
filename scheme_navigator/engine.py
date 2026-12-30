from .catalog import active_runtime_schemes, load_catalog


CATALOG = load_catalog()
SCHEMES = active_runtime_schemes(CATALOG)
PROFILE_INPUTS = {item["id"]: item for item in CATALOG["profile_inputs"]}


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


def _verified_enum_value(profile, field, verification_field):
    allowed = PROFILE_INPUTS[field].get("allowed_values", [])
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


def evaluate_rule(rule, profile):
    condition_type = rule["condition_type"]
    field = rule["required_profile_field"]
    parameters = rule["parameters"]

    if rule["evaluation_status"] == "manual_review":
        return "Unknown", "Requires manual review"

    if condition_type == "boolean_true":
        return profile_check(profile, field)

    if condition_type in ("verified_enum_equals", "verified_enum_in"):
        value, detail = _verified_enum_value(
            profile, field, parameters["verification_field"]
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

    if condition_type == "conditional_boolean_true":
        applies = _applies_when(profile, parameters["applies_when"])
        if applies is not True:
            return None, None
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


def evaluate(profile):
    results = []
    rules_by_scheme = {}
    for rule in CATALOG["eligibility_rules"]:
        rules_by_scheme.setdefault(rule["scheme_id"], []).append(rule)

    for scheme in SCHEMES:
        checks = {}
        details = {}
        reasons = list(scheme["cautions"])
        for rule in rules_by_scheme.get(scheme["id"], []):
            status, detail = evaluate_rule(rule, profile)
            if status is None:
                continue
            checks[rule["label"]] = status
            if detail:
                details[rule["label"]] = detail
            if status == "Not satisfied" and rule["failure_explanation"]:
                reasons.append(rule["failure_explanation"])
        results.append(result(checks, details, reasons, scheme["next_steps"], scheme))
    return results


def validate_profile(profile):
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
