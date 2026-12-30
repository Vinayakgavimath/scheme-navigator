"""Low-sensitivity scheme-route discovery, separate from eligibility assessment."""

from dataclasses import dataclass
from typing import Any, Mapping, Optional

from .catalog import active_runtime_schemes, load_catalog
from .profile import Profile


SCHEME_SUPPORT_NEEDS = {
    "loan": {"IN-CENTRAL-001", "IN-CENTRAL-002"},
    "working_capital": {"IN-CENTRAL-001", "IN-CENTRAL-002"},
    "credit_guarantee": {"IN-CENTRAL-002"},
    "certification": {"IN-CENTRAL-003"},
    "capital_support": {"KA-STATE-001", "KA-STATE-002"},
    "machinery_or_technology": {
        "IN-CENTRAL-001",
        "IN-CENTRAL-003",
        "KA-STATE-001",
        "KA-STATE-002",
    },
}


@dataclass(frozen=True)
class DiscoveryResult:
    scheme_id: str
    scheme_name: str
    support_type: str
    route_relevance: str
    why_suggested: tuple
    what_is_unresolved: tuple
    next_step: str

    def to_dict(self):
        return {
            "scheme_id": self.scheme_id,
            "scheme_name": self.scheme_name,
            "support_type": self.support_type,
            "route_relevance": self.route_relevance,
            "why_suggested": list(self.why_suggested),
            "what_is_unresolved": list(self.what_is_unresolved),
            "next_step": self.next_step,
        }


def _values(profile):
    if isinstance(profile, Profile):
        return profile.to_legacy_values()
    if not isinstance(profile, Mapping):
        raise TypeError("Discovery profile must be a mapping or Profile.")
    return profile


def discover(profile, catalog: Optional[Mapping[str, Any]] = None):
    """Return possible routes from broad signals; never evaluates eligibility."""
    values = _values(profile)
    catalog = catalog or load_catalog()
    schemes = active_runtime_schemes(catalog)
    need = values.get("support_need")
    state = values.get("state")
    manufacturing = values.get("manufacturing")

    candidates = set(SCHEME_SUPPORT_NEEDS.get(need, ()))
    has_specific_signal = need in SCHEME_SUPPORT_NEEDS
    reasons_by_scheme = {}
    if need in SCHEME_SUPPORT_NEEDS:
        for scheme_id in candidates:
            reasons_by_scheme.setdefault(scheme_id, []).append(
                "The route is associated with the support type you selected."
            )
    elif need in (None, "not_sure", "any"):
        if manufacturing is True:
            candidates.add("IN-CENTRAL-003")
            has_specific_signal = True
            reasons_by_scheme.setdefault("IN-CENTRAL-003", []).append(
                "You described the business as mainly engaged in manufacturing."
            )
        if state and str(state).strip().casefold() in ("karnataka", "ka"):
            candidates.update({"KA-STATE-001", "KA-STATE-002"})
            has_specific_signal = True
            for scheme_id in ("KA-STATE-001", "KA-STATE-002"):
                reasons_by_scheme.setdefault(scheme_id, []).append(
                    "The business location is reported as Karnataka; policy-specific "
                    "classification, activity, zone, investment and timing remain unresolved."
                )
        if not candidates:
            candidates = {scheme["id"] for scheme in schemes}
            for scheme_id in candidates:
                reasons_by_scheme.setdefault(scheme_id, []).append(
                    "Choose this route to review its published scope and requirements."
                )

    if state and str(state).strip().casefold() in ("karnataka", "ka"):
        if need in ("capital_support", "machinery_or_technology"):
            candidates.update({"KA-STATE-001", "KA-STATE-002"})
            has_specific_signal = True
            for scheme_id in ("KA-STATE-001", "KA-STATE-002"):
                reasons_by_scheme.setdefault(scheme_id, []).append(
                    "Karnataka capital-subsidy routes are discoverable, but disputed "
                    "conditions are not resolved by this discovery result."
                )

    results = []
    for scheme in schemes:
        if scheme["id"] not in candidates:
            continue
        is_conditional = scheme["id"] in {"KA-STATE-001", "KA-STATE-002"}
        results.append(
            DiscoveryResult(
                scheme_id=scheme["id"],
                scheme_name=scheme["name"],
                support_type=scheme["support_type"],
                route_relevance=(
                    "possible"
                    if has_specific_signal and scheme["id"] in candidates
                    else "needs_user_choice"
                ),
                why_suggested=tuple(dict.fromkeys(reasons_by_scheme.get(scheme["id"], []))),
                what_is_unresolved=tuple(scheme["missing_information"]),
                next_step=(
                    "Review the official policy and collect site/project details; "
                    "the unresolved criteria remain Unknown."
                    if is_conditional
                    else "Open the scheme details and choose whether to start a preliminary assessment."
                ),
            ).to_dict()
        )
    return results


def filter_discovery_results(results, support_types=()):
    selected = set(support_types)
    if not selected:
        return list(results)
    return [result for result in results if result["support_type"] in selected]
