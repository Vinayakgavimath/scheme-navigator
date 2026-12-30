"""Scheme-specific orchestration around the deterministic eligibility engine."""

from typing import Any, Mapping, Optional

from .catalog import active_runtime_schemes, load_catalog
from .engine import evaluate


CGTMSE_NOT_EVALUATED_COMPONENTS = (
    "Exact Member Lending Institution identity, category, and current arrangement",
    "Credit facility type and current eligibility conditions",
    "Applicable guarantee limits and aggregate exposure",
    "Collateral-free and hybrid security treatment",
    "Borrower and account-status conditions",
    "Lender lodgement and CGTMSE acceptance",
)


def assess_selected(profile, scheme_id, catalog: Optional[Mapping[str, Any]] = None):
    """Assess one explicitly selected active scheme."""
    catalog = catalog or load_catalog()
    active_ids = {
        scheme["id"] for scheme in active_runtime_schemes(catalog)
    }
    if scheme_id not in active_ids:
        raise ValueError(f"Scheme is not active or discoverable: {scheme_id}")
    results = evaluate(profile, scheme_id=scheme_id, catalog=catalog)
    if len(results) != 1:
        raise RuntimeError(f"Expected one assessment result for {scheme_id}.")
    return results[0]


def cgtmse_not_evaluated_components():
    return [
        {
            "component": component,
            "status": "Not evaluated",
            "reason": (
                "The current catalogue does not encode a reviewed source-backed "
                "condition or authoritative verification for this component."
            ),
        }
        for component in CGTMSE_NOT_EVALUATED_COMPONENTS
    ]


def scheme_details(scheme_id, catalog: Optional[Mapping[str, Any]] = None):
    catalog = catalog or load_catalog()
    scheme = next(
        (
            item for item in catalog["schemes"]
            if item["id"] == scheme_id and item["visibility"] == "active"
        ),
        None,
    )
    if scheme is None:
        raise ValueError(f"Scheme is not active or discoverable: {scheme_id}")

    def linked(collection, ids):
        by_id = {item["id"]: item for item in catalog[collection]}
        return [by_id[record_id] for record_id in ids]

    sources_by_id = {item["id"]: item for item in catalog["sources"]}
    authority = next(
        item for item in catalog["authorities"]
        if item["id"] == scheme["authority_id"]
    )
    benefits = linked("benefits", scheme["benefit_ids"])
    activities = linked("activities", scheme["activity_ids"])
    documents = linked("documents", scheme["document_ids"])
    steps = sorted(
        linked("application_steps", scheme["application_step_ids"]),
        key=lambda item: item["order"],
    )
    sources = [sources_by_id[source_id] for source_id in scheme["source_ids"]]
    return {
        "scheme": scheme,
        "authority": authority,
        "benefits": benefits,
        "activities": activities,
        "documents": documents,
        "application_steps": steps,
        "sources": sources,
    }
