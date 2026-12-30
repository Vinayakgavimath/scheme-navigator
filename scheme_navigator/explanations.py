"""Constrained explanation interface with deterministic default output."""

from dataclasses import dataclass
from typing import Mapping


class ExplanationProviderError(RuntimeError):
    """Raised when an optional explanation provider cannot return a response."""


@dataclass(frozen=True)
class Explanation:
    text: str
    source_ids: tuple
    mode: str
    fallback_reason: str = ""


class ExplanationProvider:
    """Provider interface; implementations receive only allow-listed result context."""

    def explain(self, context):
        raise NotImplementedError


def explanation_context(assessment):
    return {
        "scheme_id": assessment["scheme_id"],
        "scheme_name": assessment["scheme"]["name"],
        "outcome": assessment["outcome"],
        "conditions": [
            {
                "rule_id": condition["rule_id"],
                "label": condition["label"],
                "status": condition["status"],
                "reason": condition["reason"],
                "missing_information": list(condition["missing_information"]),
                "source_ids": [
                    source["source_id"]
                    for source in condition["source_references"]
                ],
            }
            for condition in assessment["conditions"]
        ],
    }


def deterministic_explanation(assessment):
    status_text = {
        "Potential match": "The encoded checks do not show a known failure. This is not an approval or guarantee.",
        "More information needed": "Some required information is missing or unresolved. This is not a finding of eligibility.",
        "Not a match on known criteria": "At least one encoded condition is not satisfied based on the available information.",
    }
    outcome_text = status_text.get(
        assessment["outcome"],
        "This is a preliminary result, not an official decision.",
    )
    lines = [f"Overall result: {assessment['outcome']}. {outcome_text}"]
    source_ids = []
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
        else:
            lines.append(
                f"{condition['label']}: Satisfied. {condition['reason'] or ''}".strip()
            )
        source_ids.extend(
            source["source_id"] for source in condition["source_references"]
        )
    return Explanation(
        text="\n".join(lines),
        source_ids=tuple(dict.fromkeys(source_ids)),
        mode="deterministic",
    )


def validate_provider_response(response, context):
    if not isinstance(response, Mapping) or set(response) != {"segments"}:
        raise ExplanationProviderError("Provider response has an invalid shape.")
    if not isinstance(response["segments"], list):
        raise ExplanationProviderError("Provider segments must be a list.")
    expected = {item["rule_id"]: item for item in context["conditions"]}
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
            rule_id not in expected
            or rule_id in received
            or segment["status"] != expected[rule_id]["status"]
            or segment["template_id"] not in ("plain", "concise")
            or not isinstance(source_ids, list)
            or not set(source_ids).issubset(set(expected[rule_id]["source_ids"]))
        ):
            raise ExplanationProviderError(
                "Provider response changed assessment status or used an unsupported reference."
            )
        received[rule_id] = segment
    if set(received) != set(expected):
        raise ExplanationProviderError("Provider response omitted assessment conditions.")
    source_ids = tuple(dict.fromkeys(
        source_id
        for segment in response["segments"]
        for source_id in segment["source_ids"]
    ))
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
        f"Overall result: {context['outcome']}. "
        "This explanation does not change the deterministic assessment."
    ]
    for segment in response["segments"]:
        condition = expected[segment["rule_id"]]
        lines.append(
            f"{condition['label']}: "
            f"{templates[segment['template_id']][segment['status']]}"
        )
    return Explanation(
        text="\n".join(lines),
        source_ids=source_ids,
        mode="constrained_provider",
    )


def explain_assessment(assessment, provider=None, enabled=False):
    deterministic = deterministic_explanation(assessment)
    if not enabled or provider is None:
        return deterministic
    context = explanation_context(assessment)
    try:
        response = provider.explain(context)
        return validate_provider_response(response, context)
    except (ExplanationProviderError, TimeoutError, ValueError) as error:
        return Explanation(
            text=deterministic.text,
            source_ids=deterministic.source_ids,
            mode="deterministic_fallback",
            fallback_reason=str(error),
        )
