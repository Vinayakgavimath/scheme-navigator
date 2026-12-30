"""Grounded, optional explanations that cannot alter deterministic assessments."""

import math
import re
from dataclasses import dataclass, replace
from typing import Mapping

from .catalog import load_catalog, validate_catalog
from .profile import normalize_profile


_STATUSES = frozenset({"Satisfied", "Not satisfied", "Unknown"})
_URL_PATTERN = re.compile(
    r"(?:\b(?:https?|ftp)://|\bwww\.|"
    r"\b(?:[a-z0-9-]+\.)+[a-z]{2,}\b|"
    r"\[[^\]]+\]\([^)]+\))",
    re.IGNORECASE,
)
_NUMBER_PATTERN = re.compile(
    r"(?:[$€£₹]|\b(?:INR|USD|EUR|GBP)\b|\b\d+(?:[.,]\d+)*\s*%?)",
    re.IGNORECASE,
)
_UNSUPPORTED_OUTCOME_PATTERN = re.compile(
    r"\b(?:eligible|eligibility|qualif(?:y|ies|ied)|approval|approved|"
    r"guarantee|guaranteed|sanction(?:ed)?|entitled|submitted|will receive|"
    r"satisfied|unknown|potential match|more information needed|not a match|"
    r"failure|failed|passed|match)\b",
    re.IGNORECASE,
)
_UNSUPPORTED_FACT_PATTERN = re.compile(
    r"\b(?:amount|rate|subsidy|benefit|grant|loan|fee|reward|deadline|timeline|"
    r"document|checklist|application|apply|must|required|requirement|"
    r"condition|criteria|activity|manufacturing|udyam|registration|"
    r"classification|zone|taluk|investment|coverage|percentage|certificate|"
    r"certification|financial support)\b",
    re.IGNORECASE,
)
_LIMITATIONS = (
    "This explanation does not change the deterministic assessment.",
    "A preliminary result is not an official eligibility decision, approval, "
    "loan sanction, guarantee, subsidy entitlement, or application submission.",
    "Confirm current conditions and decisions with the administering authority "
    "or lender using the cited official sources.",
)
_UNESTABLISHED_ANSWER = "The catalogue does not currently establish this answer."


class ExplanationProviderError(RuntimeError):
    """Raised when an optional explanation provider cannot return a safe response."""


@dataclass(frozen=True)
class Explanation:
    text: str
    source_ids: tuple
    mode: str
    fallback_reason: str = ""
    summary: str = ""
    why_relevant: str = ""
    conditions_satisfied: tuple = ()
    conditions_not_satisfied: tuple = ()
    conditions_unknown: tuple = ()
    missing_information: tuple = ()
    benefits: tuple = ()
    documents: tuple = ()
    application_steps: tuple = ()
    unverified_claims: tuple = ()
    source_references: tuple = ()
    limitations: tuple = _LIMITATIONS
    scheme_id: str = ""
    scheme_name: str = ""
    assessment_outcome: str = ""


@dataclass(frozen=True)
class FollowUpAnswer:
    text: str
    source_ids: tuple = ()
    source_references: tuple = ()
    mode: str = "deterministic_fallback"
    fallback_reason: str = ""


class ExplanationProvider:
    """Provider interface; implementations receive only allow-listed context."""

    def explain(self, context):
        raise NotImplementedError

    def answer_follow_up(self, context, question):
        raise NotImplementedError


def _bounded_text(value, limit=1200):
    if not isinstance(value, str):
        return ""
    return value.strip()[:limit]


def _source_context(source, locator=None, claim_status=None):
    return {
        "source_id": source["id"],
        "title": _bounded_text(source["title"], 240),
        "publisher": _bounded_text(source["publisher"], 240),
        "official_url": source["official_url"],
        "source_locator": _bounded_text(locator or "", 500),
        "source_relevant_section": _bounded_text(
            source["relevant_section"] or "", 500
        ),
        "source_verification_status": source["verification_status"],
        "claim_verification_status": claim_status,
        "checked_at": source["checked_at"],
        "publication_or_update_date": source["publication_or_update_date"],
    }


def _linked_claim(record, source_by_id, claim_type):
    source = source_by_id[record["source_id"]]
    return {
        "id": record["id"],
        "claim_type": claim_type,
        "name": _bounded_text(
            record.get("name")
            or record.get("activity_name")
            or record.get("description")
            or record.get("label")
            or "",
            240,
        ),
        "text": _bounded_text(
            record.get("display_text")
            or record.get("description")
            or record.get("note")
            or record.get("activity_name")
            or "",
            1200,
        ),
        "verification_status": record["verification_status"],
        "source": _source_context(
            source,
            record.get("source_locator"),
            record["verification_status"],
        ),
        "uncertainty_note": _bounded_text(
            record.get("uncertainty_note", record.get("note", "")), 600
        ),
        "requirement_status": record.get("requirement_status"),
        "inclusion": record.get("inclusion"),
    }


def explanation_context(assessment, profile=None, catalog=None):
    """Build compact scheme context without unrelated profile or evidence data."""
    catalog = load_catalog() if catalog is None else validate_catalog(catalog)
    scheme_id = assessment["scheme_id"]
    scheme = next(
        (
            item for item in catalog["schemes"]
            if item["id"] == scheme_id and item["visibility"] == "active"
        ),
        None,
    )
    if scheme is None:
        raise ExplanationProviderError("The selected scheme is not in the active catalogue.")

    source_by_id = {item["id"]: item for item in catalog["sources"]}
    authority_by_id = {item["id"]: item for item in catalog["authorities"]}
    collections = {
        name: {item["id"]: item for item in catalog[name]}
        for name in (
            "benefits",
            "activities",
            "documents",
            "application_steps",
            "eligibility_rules",
        )
    }
    benefits = [
        _linked_claim(collections["benefits"][record_id], source_by_id, "benefit")
        for record_id in scheme["benefit_ids"]
    ]
    activities = [
        _linked_claim(collections["activities"][record_id], source_by_id, "activity")
        for record_id in scheme["activity_ids"]
    ]
    documents = [
        _linked_claim(collections["documents"][record_id], source_by_id, "document")
        for record_id in scheme["document_ids"]
    ]
    steps = [
        _linked_claim(
            collections["application_steps"][record_id],
            source_by_id,
            "application_step",
        )
        for record_id in scheme["application_step_ids"]
    ]
    normalized = normalize_profile(profile) if profile is not None else None
    condition_context = []
    used_profile_facts = []
    rule_source_ids = set()
    for condition in assessment["conditions"]:
        status = condition["status"]
        if status not in _STATUSES:
            status = "Not applicable"
        fact_context = []
        for fact in condition["input_facts"]:
            profile_answer = (
                normalized.answers.get(fact["field_id"]) if normalized else None
            )
            value = None
            answer_state = fact["answer_state"]
            if profile_answer is not None:
                answer_state = profile_answer.answer_state
                if answer_state == "provided":
                    value = profile_answer.value
                    if isinstance(value, str):
                        value = _bounded_text(value, 240)
                    elif isinstance(value, float) and not math.isfinite(value):
                        value = None
                    elif not isinstance(value, (bool, int, float)):
                        value = None
            fact_item = {
                "field_id": fact["field_id"],
                "answer_state": answer_state,
                "value": value,
                "assertion_kind": fact["assertion_kind"],
                "verification_status": fact["verification_status"],
                "evidence_ids": list(fact["evidence_ids"]),
            }
            fact_context.append(fact_item)
            if not any(item["field_id"] == fact["field_id"] for item in used_profile_facts):
                used_profile_facts.append(fact_item)

        condition_sources = []
        for reference in condition["source_references"]:
            source_id = reference["source_id"]
            rule_source_ids.add(source_id)
            source = source_by_id[source_id]
            condition_sources.append(
                _source_context(
                    source,
                    reference.get("source_locator"),
                    reference.get("claim_verification_status"),
                )
            )
        condition_evidence = [
            {
                "evidence_id": item["id"],
                "origin": item["origin"],
                "verification_status": item["verification_status"],
                "evidence_type": item["evidence_type"],
            }
            for item in condition["evidence"]
        ]
        rule = collections["eligibility_rules"].get(condition["rule_id"])
        condition_context.append({
            "rule_id": condition["rule_id"],
            "label": _bounded_text(condition["label"], 240),
            "status": status,
            "applicability": condition.get("applicability"),
            "reason": _bounded_text(condition.get("reason") or "", 700),
            "missing_information": list(condition["missing_information"]),
            "input_facts": fact_context,
            "evidence": condition_evidence,
            "rule_verification_status": (
                rule["verification_status"] if rule else "unknown"
            ),
            "source_references": condition_sources,
            "source_ids": [
                reference["source_id"] for reference in condition_sources
            ],
        })

    scheme_source_ids = set(scheme["source_ids"])
    source_ids = scheme_source_ids | rule_source_ids
    source_ids.update(item["source"]["source_id"] for item in benefits + activities + documents + steps)
    sources = [
        _source_context(source_by_id[source_id])
        for source_id in sorted(source_ids)
    ]

    verified_claims = []
    for collection in ("eligibility_rules", "benefits", "activities", "documents", "application_steps"):
        for item in catalog[collection]:
            if (
                item["scheme_id"] == scheme_id
                and item["verification_status"] == "verified"
            ):
                claim_text = (
                    item.get("display_text")
                    or item.get("failure_explanation")
                    or item.get("description")
                    or item.get("note")
                    or item.get("activity_name")
                    or item.get("label")
                    or ""
                )
                verified_claims.append({
                    "claim_id": item["id"],
                    "claim_type": collection,
                    "text": _bounded_text(claim_text, 1200),
                    "source_id": item["source_id"],
                })

    result = {
        "scheme": {
            "scheme_id": scheme_id,
            "name": _bounded_text(scheme["name"], 240),
            "purpose": _bounded_text(scheme["summary"], 1200),
            "support_type": scheme["support_type"],
            "target_beneficiaries": _bounded_text(scheme["target_beneficiaries"], 600),
            "catalogue_status": _bounded_text(scheme["current_status"], 600),
            "authority": _bounded_text(
                authority_by_id[scheme["authority_id"]]["name"], 240
            ),
            "enterprise_classification": {
                "verification_status": scheme["enterprise_classification"][
                    "verification_status"
                ],
                "note": _bounded_text(
                    scheme["enterprise_classification"]["note"], 500
                ),
            },
            "activity_scope_status": scheme["activity_scope_status"],
            "cautions": [
                _bounded_text(item, 600) for item in scheme["cautions"][:10]
            ],
            "missing_information": [
                _bounded_text(item, 600)
                for item in scheme["missing_information"][:10]
            ],
        },
        "assessment": {
            "outcome": assessment["outcome"],
            "conditions": condition_context,
            "missing_information": list(assessment["missing_information"]),
        },
        "business_needs_and_profile_facts_used": {
            "selected_support_type": scheme["support_type"],
            "facts": used_profile_facts,
        },
        "benefits": benefits,
        "activities": activities,
        "documents": documents,
        "application_steps": steps,
        "official_sources": sources,
        "verified_claims_for_follow_up": verified_claims,
        "catalogue": {
            "catalog_version": catalog["catalog_version"],
            "source_as_of_date": catalog["source_as_of_date"],
        },
    }
    result.update({
        "scheme_id": scheme_id,
        "scheme_name": result["scheme"]["name"],
        "outcome": assessment["outcome"],
        "conditions": condition_context,
    })
    return result


def _condition_groups(assessment):
    conditions = [
        condition for condition in assessment["conditions"]
        if condition["status"] in _STATUSES
    ]
    return (
        tuple(item for item in conditions if item["status"] == "Satisfied"),
        tuple(item for item in conditions if item["status"] == "Not satisfied"),
        tuple(item for item in conditions if item["status"] == "Unknown"),
    )


def _outcome_summary(assessment):
    status_text = {
        "Potential match": (
            "The encoded checks do not show a known failure. This is not an "
            "approval or guarantee."
        ),
        "More information needed": (
            "Some required information is missing or unresolved. This is not "
            "a finding of eligibility."
        ),
        "Not a match on known criteria": (
            "At least one encoded condition is not satisfied based on the "
            "available information."
        ),
    }
    return (
        f"Overall result: {assessment['outcome']}. "
        + status_text.get(
            assessment["outcome"],
            "This is a preliminary result, not an official decision.",
        )
    )


def deterministic_explanation(assessment):
    lines = [_outcome_summary(assessment)]
    source_ids = []
    satisfied, not_satisfied, unknown = _condition_groups(assessment)
    for condition in assessment["conditions"]:
        if condition["status"] == "Unknown":
            missing = ", ".join(condition["missing_information"])
            suffix = f" Missing information: {missing}." if missing else ""
            reason = condition["uncertainty_reason"] or "The condition remains unresolved."
            lines.append(f"{condition['label']}: Unknown. {reason}{suffix}")
        elif condition["status"] == "Not satisfied":
            lines.append(
                f"{condition['label']}: Not satisfied. "
                f"{condition['reason'] or 'The encoded condition was not met.'}"
            )
        elif condition["status"] == "Satisfied":
            lines.append(
                f"{condition['label']}: Satisfied. "
                f"{condition['reason'] or ''}".strip()
            )
        source_ids.extend(
            source["source_id"] for source in condition["source_references"]
        )
    return Explanation(
        text="\n".join(lines),
        source_ids=tuple(dict.fromkeys(source_ids)),
        mode="deterministic",
        summary=_outcome_summary(assessment),
        conditions_satisfied=satisfied,
        conditions_not_satisfied=not_satisfied,
        conditions_unknown=unknown,
        missing_information=tuple(assessment["missing_information"]),
        limitations=_LIMITATIONS,
        scheme_id=assessment["scheme_id"],
        scheme_name=assessment["scheme"]["name"],
        assessment_outcome=assessment["outcome"],
    )


def _validate_id_list(value, field, allowed, required=False, maximum=20):
    if (
        not isinstance(value, list)
        or len(value) > maximum
        or any(not isinstance(item, str) or not item or len(item) > 160 for item in value)
        or len(value) != len(set(value))
        or not set(value).issubset(allowed)
        or (required and not value)
    ):
        raise ExplanationProviderError(
            f"Provider returned invalid or unsupported {field}."
        )
    return tuple(value)


def _validate_generated_text(
    value,
    field,
    allow_numbers=False,
    allow_catalogue_terms=False,
):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 600:
        raise ExplanationProviderError(f"Provider returned invalid {field}.")
    text = value.strip()
    if (
        _URL_PATTERN.search(text)
        or (not allow_numbers and _NUMBER_PATTERN.search(text))
        or _UNSUPPORTED_OUTCOME_PATTERN.search(text)
        or (
            not allow_catalogue_terms
            and _UNSUPPORTED_FACT_PATTERN.search(text)
        )
    ):
        raise ExplanationProviderError(
            f"Provider returned unsupported content in {field}."
        )
    return text


def _source_map(context):
    return {
        item["source_id"]: item for item in context["official_sources"]
    }


def validate_provider_response(response, context, assessment=None):
    """Validate structured model output and derive all outcomes from assessment."""
    if not isinstance(response, Mapping):
        raise ExplanationProviderError("Provider response must be an object.")
    if set(response) == {"segments"}:
        return _validate_legacy_segments(response, context)

    required_keys = {
        "summary",
        "why_relevant",
        "benefit_ids",
        "document_ids",
        "application_step_ids",
        "source_ids",
    }
    if set(response) != required_keys:
        raise ExplanationProviderError("Provider response has an invalid shape.")

    summary = _validate_generated_text(response["summary"], "summary")
    relevance = _validate_generated_text(response["why_relevant"], "relevance")
    verified_benefit_ids = {
        item["id"] for item in context["benefits"]
        if item["verification_status"] == "verified"
    }
    verified_document_ids = {
        item["id"] for item in context["documents"]
        if item["verification_status"] == "verified"
        and item.get("requirement_status") == "required"
    }
    verified_step_ids = {
        item["id"] for item in context["application_steps"]
        if item["verification_status"] == "verified"
    }
    benefit_ids = _validate_id_list(
        response["benefit_ids"], "benefit references", verified_benefit_ids
    )
    document_ids = _validate_id_list(
        response["document_ids"], "document references", verified_document_ids
    )
    step_ids = _validate_id_list(
        response["application_step_ids"], "application steps", verified_step_ids
    )
    source_ids = _validate_id_list(
        response["source_ids"],
        "source references",
        set(_source_map(context)),
        required=bool(context["official_sources"]),
    )
    cited_source_ids = set(source_ids)
    claim_records = (
        [item for item in context["benefits"] if item["id"] in benefit_ids]
        + [item for item in context["documents"] if item["id"] in document_ids]
        + [item for item in context["application_steps"] if item["id"] in step_ids]
    )
    for claim in claim_records:
        if claim["source"]["source_id"] not in cited_source_ids:
            raise ExplanationProviderError(
                "Provider omitted a source for a selected catalogue claim."
            )

    source_map = _source_map(context)
    satisfied, not_satisfied, unknown = (
        _condition_groups(assessment) if assessment is not None else ((), (), ())
    )
    missing_information = (
        tuple(assessment["missing_information"]) if assessment is not None else ()
    )
    benefits_by_id = {item["id"]: item for item in context["benefits"]}
    documents_by_id = {item["id"]: item for item in context["documents"]}
    steps_by_id = {item["id"]: item for item in context["application_steps"]}
    selected_benefits = tuple(benefits_by_id[item] for item in benefit_ids)
    selected_documents = tuple(documents_by_id[item] for item in document_ids)
    selected_steps = tuple(steps_by_id[item] for item in step_ids)
    unverified_claims = tuple(
        claim
        for collection in (context["benefits"], context["activities"],
                           context["documents"], context["application_steps"])
        for claim in collection
        if claim["verification_status"] != "verified"
    )
    source_references = tuple(source_map[item] for item in source_ids)
    lines = [
        f"Deterministic result: {context['assessment']['outcome']}.",
        summary,
        f"Why this route may be relevant: {relevance}",
    ]
    if satisfied:
        lines.append("Conditions satisfied: " + "; ".join(item["label"] for item in satisfied))
    if not_satisfied:
        lines.append(
            "Conditions not satisfied: "
            + "; ".join(item["label"] for item in not_satisfied)
        )
    if unknown:
        lines.append("Information still missing: " + "; ".join(
            item["label"] for item in unknown
        ))
    if selected_steps:
        lines.append("Practical next steps: " + "; ".join(item["text"] for item in selected_steps))

    return Explanation(
        text="\n".join(lines),
        source_ids=source_ids,
        mode="ai_generated",
        summary=summary,
        why_relevant=relevance,
        conditions_satisfied=satisfied,
        conditions_not_satisfied=not_satisfied,
        conditions_unknown=unknown,
        missing_information=missing_information,
        benefits=selected_benefits,
        documents=selected_documents,
        application_steps=selected_steps,
        unverified_claims=unverified_claims,
        source_references=source_references,
        limitations=_LIMITATIONS,
        scheme_id=context["scheme"]["scheme_id"],
        scheme_name=context["scheme"]["name"],
        assessment_outcome=(
            assessment["outcome"] if assessment is not None
            else context["assessment"]["outcome"]
        ),
    )


def _validate_legacy_segments(response, context):
    if not isinstance(response.get("segments"), list):
        raise ExplanationProviderError("Provider segments must be a list.")
    expected = {item["rule_id"]: item for item in context["assessment"]["conditions"]}
    received = {}
    for segment in response["segments"]:
        if not isinstance(segment, Mapping) or set(segment) != {
            "rule_id",
            "status",
            "template_id",
            "source_ids",
        }:
            raise ExplanationProviderError("Provider segment has an invalid shape.")
        rule_id = segment["rule_id"]
        source_ids = segment["source_ids"]
        if (
            not isinstance(rule_id, str)
            or rule_id not in expected
            or rule_id in received
            or segment["status"] != expected[rule_id]["status"]
            or segment["template_id"] not in ("plain", "concise")
            or not isinstance(source_ids, list)
            or any(not isinstance(item, str) for item in source_ids)
            or not set(source_ids).issubset({
                item["source_id"] for item in expected[rule_id]["source_references"]
            })
        ):
            raise ExplanationProviderError(
                "Provider response changed assessment status or used an unsupported reference."
            )
        received[rule_id] = segment
    if set(received) != set(expected):
        raise ExplanationProviderError("Provider response omitted assessment conditions.")
    templates = {
        "plain": {
            "Satisfied": "The encoded check is satisfied based on the recorded information.",
            "Not satisfied": "The recorded information does not meet this encoded check.",
            "Unknown": "This check remains unresolved; review the missing or unverified information.",
        },
        "concise": {
            "Satisfied": "Satisfied as encoded; confirm evidence with the listed source.",
            "Not satisfied": "Not satisfied on the information recorded.",
            "Unknown": "Unknown; more verified information or rule review is needed.",
        },
    }
    lines = [
        f"Overall result: {context['assessment']['outcome']}. "
        "This explanation does not change the deterministic assessment."
    ]
    for segment in response["segments"]:
        condition = expected[segment["rule_id"]]
        if condition["status"] not in _STATUSES:
            continue
        lines.append(
            f"{condition['label']}: "
            f"{templates[segment['template_id']][condition['status']]}"
        )
    source_ids = tuple(dict.fromkeys(
        source_id
        for segment in response["segments"]
        for source_id in segment["source_ids"]
    ))
    return Explanation(
        text="\n".join(lines),
        source_ids=source_ids,
        mode="constrained_provider",
    )


def validate_follow_up_response(response, context):
    if not isinstance(response, Mapping) or set(response) != {
        "answerable",
        "answer",
        "claim_ids",
        "source_ids",
    }:
        raise ExplanationProviderError("Provider follow-up response has an invalid shape.")
    if type(response["answerable"]) is not bool:
        raise ExplanationProviderError("Provider follow-up answerability must be Boolean.")
    claim_ids = response["claim_ids"]
    source_ids = response["source_ids"]
    verified_claims = {
        item["claim_id"]: item
        for item in context["verified_claims_for_follow_up"]
    }
    allowed_sources = set(_source_map(context))
    if not response["answerable"]:
        if response["answer"] != "" or claim_ids != [] or source_ids != []:
            raise ExplanationProviderError(
                "Unsupported follow-up answers must not include generated claims."
            )
        return FollowUpAnswer(_UNESTABLISHED_ANSWER, mode="ai_generated")

    answer = _validate_generated_text(
        response["answer"],
        "follow-up answer",
        allow_numbers=True,
        allow_catalogue_terms=True,
    )
    claim_ids = _validate_id_list(
        claim_ids, "follow-up claims", set(verified_claims), required=True
    )
    source_ids = _validate_id_list(
        source_ids, "follow-up sources", allowed_sources, required=True
    )
    claims = [verified_claims[claim_id] for claim_id in claim_ids]
    claim_source_ids = {item["source_id"] for item in claims}
    returned_source_ids = set(source_ids)
    if not claim_source_ids.issubset(returned_source_ids):
        raise ExplanationProviderError(
            "Provider omitted a source for a selected verified claim."
        )
    if not returned_source_ids.issubset(claim_source_ids):
        raise ExplanationProviderError(
            "Provider cited a source that does not support a selected verified claim."
        )
    answer_numbers = set(_NUMBER_PATTERN.findall(answer))
    allowed_numbers = set()
    for claim in claims:
        allowed_numbers.update(_NUMBER_PATTERN.findall(claim["text"]))
    if not answer_numbers.issubset(allowed_numbers):
        raise ExplanationProviderError(
            "Provider follow-up included figures not present in the cited verified claims."
        )
    source_map = _source_map(context)
    return FollowUpAnswer(
        answer,
        source_ids,
        tuple(source_map[item] for item in source_ids),
        mode="ai_generated",
    )


def _fallback_explanation(deterministic, reason):
    return replace(
        deterministic,
        mode="deterministic_fallback",
        fallback_reason=reason,
    )


def explain_assessment(
    assessment,
    provider=None,
    enabled=False,
    profile=None,
    catalog=None,
    unavailable_reason="",
):
    deterministic = deterministic_explanation(assessment)
    if not enabled:
        return deterministic
    if provider is None:
        return _fallback_explanation(
            deterministic,
            unavailable_reason or "AI explanation is not configured.",
        )
    try:
        context = explanation_context(assessment, profile, catalog)
        response = provider.explain(context)
        return validate_provider_response(response, context, assessment)
    except (
        ExplanationProviderError,
        TimeoutError,
        TypeError,
        ValueError,
    ) as error:
        return _fallback_explanation(deterministic, str(error))


def answer_follow_up(
    assessment,
    question,
    provider=None,
    enabled=False,
    profile=None,
    catalog=None,
    unavailable_reason="",
):
    if not isinstance(question, str) or not question.strip():
        return FollowUpAnswer(
            _UNESTABLISHED_ANSWER,
            mode="deterministic_fallback",
            fallback_reason="Enter a question about this selected scheme.",
        )
    if not enabled or provider is None:
        return FollowUpAnswer(
            _UNESTABLISHED_ANSWER,
            mode="deterministic_fallback",
            fallback_reason=unavailable_reason or "AI follow-up is not configured.",
        )
    try:
        context = explanation_context(assessment, profile, catalog)
        response = provider.answer_follow_up(context, question.strip()[:500])
        return validate_follow_up_response(response, context)
    except (
        ExplanationProviderError,
        TimeoutError,
        TypeError,
        ValueError,
    ) as error:
        return FollowUpAnswer(
            _UNESTABLISHED_ANSWER,
            mode="deterministic_fallback",
            fallback_reason=str(error),
        )
