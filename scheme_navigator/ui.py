"""Streamlit presentation for profile, discovery, scheme details and assessment."""

from datetime import date

import streamlit as st

from .assessment import (
    assess_selected,
    cgtmse_not_evaluated_components,
    scheme_details,
)
from .assessment_record import create_assessment_record, serialize_assessment_record
from .discovery import discover, filter_discovery_results
from .engine import normalize_tristate_answer, validate_profile
from .explanations import (
    ExplanationProviderError,
    answer_follow_up,
    explain_assessment,
)
from .groq_provider import GroqChatCompletionProvider
from .profile import normalize_profile


TRI_STATE_OPTIONS = ["Not provided", "Not sure", "Yes", "No"]
SUPPORT_NEEDS = {
    "Not sure yet": None,
    "Business loan or working capital": "loan",
    "Credit guarantee route": "credit_guarantee",
    "Certification support": "certification",
    "Capital support": "capital_support",
    "Machinery or technology support": "machinery_or_technology",
}
SUPPORT_LABELS = {
    "loan": "Business loan or working capital",
    "working_capital": "Business loan or working capital",
    "credit_guarantee": "Credit guarantee route",
    "certification": "Certification support",
    "capital_support": "Capital support",
    "machinery_or_technology": "Machinery or technology support",
}
_LATEST_ASSESSMENT_STATE_KEYS = (
    "latest_assessment",
    "latest_profile_for_assessment",
    "latest_ai_explanation",
    "latest_ai_follow_up",
)


def _clear_latest_assessment_state():
    for key in _LATEST_ASSESSMENT_STATE_KEYS:
        st.session_state.pop(key, None)


def _handle_scheme_selection_change():
    if st.session_state.get("scheme_to_review") != st.session_state.get(
        "selected_scheme_id"
    ):
        _clear_latest_assessment_state()
        st.session_state["assessment_started"] = False


def _option_index(options, value):
    try:
        return options.index(value)
    except ValueError:
        return 0


def _answer_record(value, answer_state="provided"):
    return {
        "value": value,
        "answer_state": answer_state,
        "assertion_kind": "self_reported",
        "evidence_ids": [],
        "verification_status": "unverified",
    }


def _field_answer(value, tri_state=False):
    if tri_state:
        provided, normalized = normalize_tristate_answer(value)
        if not provided:
            return _answer_record(None, "not_provided")
        if normalized is None:
            return _answer_record(None, "not_sure")
        return _answer_record(normalized)
    if value is None:
        return _answer_record(None, "not_sure")
    if value in ("Not provided", ""):
        return _answer_record(None, "not_provided")
    if value == "Not sure":
        return _answer_record(None, "not_sure")
    return _answer_record(value)


def _recorded_value(answer, default=None):
    if not isinstance(answer, dict) or answer.get("answer_state") != "provided":
        return default
    return answer.get("value", default)


def _recorded_choice(answer, options, default="Not provided"):
    value = _recorded_value(answer)
    if value is True:
        value = "Yes"
    elif value is False:
        value = "No"
    elif not isinstance(answer, dict) or answer.get("answer_state") == "not_provided":
        value = "Not provided"
    elif answer.get("answer_state") == "not_sure":
        value = "Not sure"
    return value if value in options else default


def _add_tri_state(profile, field, answer):
    provided, value = normalize_tristate_answer(answer)
    if provided:
        profile[field] = value


def _answer_to_profile(activity, state_answer, enterprise, enterprise_verified,
                       udyam, manufacturing):
    raw = {"activity": activity.strip()}
    if state_answer == "Karnataka":
        raw["state"] = "Karnataka"
    elif state_answer == "Other state":
        raw["state"] = "Other"
    elif state_answer == "Not sure":
        raw["state"] = None

    if enterprise == "Not sure":
        raw["enterprise_size"] = None
    elif enterprise != "Not provided":
        raw["enterprise_size"] = enterprise
    _add_tri_state(raw, "enterprise_size_verified", enterprise_verified)
    _add_tri_state(raw, "udyam", udyam)
    _add_tri_state(raw, "manufacturing", manufacturing)
    return normalize_profile(raw).to_dict()


def _render_scheme_details(scheme_id):
    details = scheme_details(scheme_id)
    scheme = details["scheme"]
    st.subheader("Scheme details")
    st.markdown(f"### {scheme['name']}")
    st.caption(
        f"{details['authority']['name']} · {scheme['support_type'].replace('_', ' ').title()} · "
        f"Catalogue status: {scheme['current_status']}"
    )
    st.write(scheme["summary"])
    if scheme["cautions"]:
        for caution in scheme["cautions"]:
            st.warning(caution)

    st.markdown("**Published benefits**")
    for benefit in details["benefits"]:
        if (
            benefit["verification_status"] == "verified"
            or scheme["id"] == "IN-CENTRAL-001"
        ):
            st.write(benefit["display_text"])
            if benefit["verification_status"] != "verified":
                st.warning(
                    "These are catalogue-recorded PMMY loan categories; the benefit "
                    "claim still needs exact official locator review and is not a loan offer."
                )
        else:
            st.caption(
                f"{benefit['name']}: benefit details are not shown as confirmed "
                f"(record status: {benefit['verification_status']})."
            )
        if benefit["uncertainty_note"]:
            st.caption(benefit["uncertainty_note"])

    if details["activities"]:
        st.markdown("**Activity records**")
        for activity in details["activities"]:
            if activity["verification_status"] == "verified":
                disposition = "included" if activity["inclusion"] else "excluded"
            else:
                disposition = f"not confirmed ({activity['verification_status']})"
            st.write(f"• {activity['activity_name']}: {disposition}. {activity['note']}")
    if details["documents"]:
        st.markdown("**Documents listed in the research catalogue**")
        for document in details["documents"]:
            st.write(
                f"• {document['name']} — {document['requirement_status']}: "
                f"{document['description']} (source status: "
                f"{document['verification_status']})"
            )
    if details["application_steps"]:
        st.markdown("**Recorded application steps**")
        for step in details["application_steps"]:
            st.write(
                f"• {step['order']}. {step['description']} "
                f"(source status: {step['verification_status']})"
            )
            if step["url"]:
                st.markdown(f"  [Open recorded official step]({step['url']})")
    st.markdown("**Official sources and freshness**")
    for source in details["sources"]:
        st.markdown(
            f"• [{source['title']}]({source['official_url']}) — "
            f"{source['publisher']}; checked {source['checked_at']}; "
            f"status: **{source['verification_status']}**"
        )
    return details


def _legacy_profile(profile_data):
    profile = normalize_profile(profile_data)
    return profile.to_legacy_values(), profile.to_dict()


def _render_cgtmse_form(base_profile):
    st.info(
        "CGTMSE is lender-mediated. These self-reported details do not verify MLI "
        "membership, a CGTMSE arrangement, facility eligibility, guarantee limits, "
        "lodgement, or acceptance. Confirm them with the lender."
    )
    entities = dict(base_profile.get("entities", {}))
    existing_lender = next(iter(entities.get("lenders", [])), {})
    existing_facility = next(iter(entities.get("facilities", [])), {})
    lender_facts = existing_lender.get("facts", {})
    facility_facts = existing_facility.get("facts", {})
    lender_name = st.text_input(
        "Lender's legal name (optional)",
        value=_recorded_value(lender_facts.get("legal_name"), ""),
        key="cgtmse_lender_name",
    )
    mli_check = st.selectbox(
        "Was the exact lender checked against a current official CGTMSE MLI list?",
        TRI_STATE_OPTIONS,
        index=_option_index(
            TRI_STATE_OPTIONS,
            _recorded_choice(
                lender_facts.get("official_mli_list_check"),
                TRI_STATE_OPTIONS,
            ),
        ),
        key="cgtmse_mli_check",
    )
    facility_type_options = [
        "Not provided", "Term loan", "Working capital facility", "Other", "Not sure"
    ]
    facility_type = st.selectbox(
        "Facility description",
        facility_type_options,
        index=_option_index(
            facility_type_options,
            _recorded_choice(facility_facts.get("facility_type"), facility_type_options),
        ),
        key="cgtmse_facility_type",
    )
    facility_status_options = [
        "Not provided", "Prospective", "Sanctioned", "Existing", "Not sure"
    ]
    facility_status = st.selectbox(
        "Facility stage",
        facility_status_options,
        index=_option_index(
            facility_status_options,
            _recorded_choice(facility_facts.get("status"), facility_status_options),
        ),
        key="cgtmse_facility_status",
    )
    security_options = [
        "Not provided", "None reported", "Collateral reported", "Hybrid", "Not sure"
    ]
    security_model = st.selectbox(
        "Security arrangement reported",
        security_options,
        index=_option_index(
            security_options,
            _recorded_choice(facility_facts.get("security_model"), security_options),
        ),
        key="cgtmse_security_model",
    )
    guarantee_stage_options = [
        "Not provided",
        "Not discussed",
        "Lender reviewing",
        "Application lodged",
        "Accepted by CGTMSE",
        "Rejected",
        "Not sure",
    ]
    guarantee_stage = st.selectbox(
        "Guarantee stage reported",
        guarantee_stage_options,
        index=_option_index(
            guarantee_stage_options,
            _recorded_choice(
                facility_facts.get("guarantee_stage"),
                guarantee_stage_options,
            ),
        ),
        key="cgtmse_guarantee_stage",
    )

    lenders = []
    facilities = []
    if lender_name.strip():
        lenders.append({
            "id": "lender-1",
            "facts": {
                "legal_name": _field_answer(lender_name.strip()),
                "official_mli_list_check": _field_answer(mli_check, tri_state=True),
            },
        })
    if any(value != "Not provided" for value in (facility_type, facility_status, security_model, guarantee_stage)):
        facilities.append({
            "id": "facility-1",
            "lender_id": "lender-1" if lenders else None,
            "facts": {
                "facility_type": _field_answer(facility_type),
                "status": _field_answer(facility_status),
                "security_model": _field_answer(security_model),
                "guarantee_stage": _field_answer(guarantee_stage),
            },
        })
    entities.update({
        "business_facts": dict(entities.get("business_facts", {})),
        "sites": list(entities.get("sites", [])),
        "projects": list(entities.get("projects", [])),
        "lenders": lenders,
        "facilities": facilities,
    })
    return entities, {"participating_lender": mli_check}


def _render_karnataka_form(base_profile):
    st.info(
        "Classification, eligible activity, official zone mapping, qualifying asset "
        "treatment, and policy timing remain unresolved. These records are collected "
        "for review only; they do not activate eligibility rules or calculate a subsidy."
    )
    entities = dict(base_profile.get("entities", {}))
    existing_sites = list(entities.get("sites", []))
    existing_project = next(iter(entities.get("projects", [])), {})
    existing_project_facts = existing_project.get("facts", {})
    existing_milestones = {
        milestone["id"]: milestone.get("facts", {}).get("date")
        for milestone in existing_project.get("milestones", [])
    }
    existing_assets = list(existing_project.get("assets", []))
    site_count = st.number_input(
        "Number of operating sites to describe",
        min_value=1,
        max_value=50,
        value=max(1, len(existing_sites)),
        step=1,
        key="karnataka_site_count",
    )
    asset_count = st.number_input(
        "Asset records to describe (optional)",
        min_value=0,
        max_value=100,
        value=len(existing_assets),
        step=1,
        key="karnataka_asset_count",
    )
    project_type_options = [
        "Not provided",
        "New unit",
        "Expansion",
        "Modernization",
        "Diversification",
        "Not sure",
    ]
    sites = []
    for index in range(int(site_count)):
        site_id = f"site-{index + 1}"
        existing_site = existing_sites[index] if index < len(existing_sites) else {}
        site_facts = existing_site.get("facts", {})
        existing_activity = next(iter(existing_site.get("activities", [])), {})
        activity_facts = existing_activity.get("facts", {})
        with st.expander(f"Site {index + 1}", expanded=(index == 0)):
            district = st.text_input(
                f"District for site {index + 1} (optional)",
                value=_recorded_value(site_facts.get("district"), ""),
                key=f"site_district_{index}",
            )
            taluk = st.text_input(
                f"Exact taluk for site {index + 1} (optional)",
                value=_recorded_value(site_facts.get("taluk"), ""),
                key=f"site_taluk_{index}",
            )
            activity = st.text_input(
                f"Business activity at site {index + 1}",
                value=_recorded_value(activity_facts.get("description"), ""),
                key=f"site_activity_{index}",
            )
        sites.append({
            "id": site_id,
            "facts": {
                "state": _field_answer(base_profile.get("state", "Not provided")),
                "district": _field_answer(district),
                "taluk": _field_answer(taluk),
            },
            "activities": [{
                "id": f"{site_id}-activity-1",
                "facts": {"description": _field_answer(activity)},
            }],
        })

    project_type = st.selectbox(
        "Project type",
        project_type_options,
        index=_option_index(
            project_type_options,
            _recorded_choice(
                existing_project_facts.get("project_type"),
                project_type_options,
            ),
        ),
        key="karnataka_project_type",
    )
    prior_policy_options = [
        "Not provided", "No prior incentive", "Prior incentive reported", "Not sure"
    ]
    prior_policy = st.selectbox(
        "Prior policy incentive status",
        prior_policy_options,
        index=_option_index(
            prior_policy_options,
            _recorded_choice(
                existing_project_facts.get("prior_policy_status"),
                prior_policy_options,
            ),
        ),
        key="karnataka_prior_policy",
    )
    milestone_labels = (
        ("enabling_go_date", "Enabling go-ahead date"),
        ("first_asset_order_date", "First relevant asset order date"),
        ("commercial_production_date", "Commercial production date"),
        ("application_date", "Application date, if any"),
    )
    milestones = []
    date_errors = []
    for field_id, label in milestone_labels:
        existing_date = existing_milestones.get(field_id)
        date_text = st.text_input(
            f"{label} (optional, YYYY-MM-DD)",
            value=_recorded_value(existing_date, ""),
            key=f"milestone_{field_id}",
        ).strip()
        if date_text:
            try:
                date.fromisoformat(date_text)
                milestones.append({
                    "id": f"milestone-{field_id}",
                    "facts": {"date": _field_answer(date_text)},
                })
            except ValueError:
                date_errors.append(f"{label} must use YYYY-MM-DD.")

    assets = []
    for index in range(int(asset_count)):
        existing_asset = existing_assets[index] if index < len(existing_assets) else {}
        asset_facts = existing_asset.get("facts", {})
        with st.expander(f"Asset record {index + 1}", expanded=False):
            description = st.text_input(
                f"Asset description {index + 1}",
                value=_recorded_value(asset_facts.get("description"), ""),
                key=f"asset_description_{index}",
            )
            category = st.text_input(
                f"Asset category {index + 1} (optional)",
                value=_recorded_value(asset_facts.get("category"), ""),
                key=f"asset_category_{index}",
            )
            asset_status_options = [
                "Not provided", "Planned", "Ordered", "Acquired",
                "Capitalized", "In service", "Not sure",
            ]
            asset_status = st.selectbox(
                f"Asset status {index + 1}",
                asset_status_options,
                index=_option_index(
                    asset_status_options,
                    _recorded_choice(asset_facts.get("status"), asset_status_options),
                ),
                key=f"asset_status_{index}",
            )
            new_or_additional = st.selectbox(
                f"New or additional asset? {index + 1}",
                TRI_STATE_OPTIONS,
                index=_option_index(
                    TRI_STATE_OPTIONS,
                    _recorded_choice(
                        asset_facts.get("new_or_additional"),
                        TRI_STATE_OPTIONS,
                    ),
                ),
                key=f"asset_new_{index}",
            )
        assets.append({
            "id": f"asset-{index + 1}",
            "facts": {
                "description": _field_answer(description),
                "category": _field_answer(category),
                "status": _field_answer(asset_status),
                "new_or_additional": _field_answer(new_or_additional, tri_state=True),
            },
        })
    if asset_count:
        st.caption(
            "Asset amounts are not requested because the applicable valuation and "
            "expansion calculation rules are unresolved."
        )

    project = {
        "id": "project-1",
        "site_id": sites[0]["id"] if sites else None,
        "facts": {
            "project_type": _field_answer(project_type),
            "prior_policy_status": _field_answer(prior_policy),
        },
        "milestones": milestones,
        "assets": assets,
    }
    entities.update({
        "business_facts": dict(entities.get("business_facts", {})),
        "sites": sites,
        "projects": [project],
        "lenders": list(entities.get("lenders", [])),
        "facilities": list(entities.get("facilities", [])),
    })
    return entities, date_errors


def _render_assessment_form(scheme_id, profile_data):
    base_values, normalized_profile = _legacy_profile(profile_data)
    entities = dict(normalized_profile.get("entities", {}))
    with st.form(f"assessment-{scheme_id}"):
        if scheme_id == "IN-CENTRAL-001":
            amount = st.number_input(
                "Expected loan amount (₹ lakh, optional)",
                min_value=0.0,
                value=0.0,
                step=0.5,
            )
            if amount > 10:
                prior_tarun = st.selectbox(
                    "Has an earlier Tarun loan been successfully repaid?",
                    TRI_STATE_OPTIONS,
                )
            else:
                prior_tarun = "Not provided"
        elif scheme_id == "IN-CENTRAL-003":
            st.caption(
                "Registration and certification answers are self-reported. The app "
                "does not perform an official portal lookup or certify the business."
            )
            manufacturing = st.selectbox(
                "Is the business mainly engaged in manufacturing?",
                TRI_STATE_OPTIONS,
            )
            udyam = st.selectbox(
                "Does the business report a valid Udyam registration?",
                TRI_STATE_OPTIONS,
            )
            official_check = st.selectbox(
                "Has the user checked Udyam registration on the official portal?",
                TRI_STATE_OPTIONS,
            )
            certification = st.selectbox(
                "Has ZED certification been issued?",
                TRI_STATE_OPTIONS,
            )
        elif scheme_id == "IN-CENTRAL-002":
            entities, cgtmse_answers = _render_cgtmse_form(normalized_profile)
        elif scheme_id in ("KA-STATE-001", "KA-STATE-002"):
            entities, date_errors = _render_karnataka_form(normalized_profile)
        else:
            raise ValueError(f"No detailed assessment form is available for {scheme_id}.")
        submitted = st.form_submit_button("Run preliminary assessment", type="primary")

    if not submitted:
        return

    _clear_latest_assessment_state()
    updated = dict(base_values)
    if scheme_id == "IN-CENTRAL-001":
        if amount > 0:
            updated["loan_amount_lakh"] = amount
        else:
            updated.pop("loan_amount_lakh", None)
        if amount > 10:
            _add_tri_state(updated, "prior_tarun_repaid", prior_tarun)
        else:
            updated.pop("prior_tarun_repaid", None)
    elif scheme_id == "IN-CENTRAL-003":
        _add_tri_state(updated, "manufacturing", manufacturing)
        _add_tri_state(updated, "udyam", udyam)
        business_facts = dict(entities.get("business_facts", {}))
        business_facts.update({
            "udyam_registration_official_check": _field_answer(
                official_check, tri_state=True
            ),
            "zed_certification_issued": _field_answer(certification, tri_state=True),
        })
        entities["business_facts"] = business_facts
    elif scheme_id == "IN-CENTRAL-002":
        _add_tri_state(
            updated,
            "participating_lender",
            cgtmse_answers["participating_lender"],
        )
    elif scheme_id in ("KA-STATE-001", "KA-STATE-002") and date_errors:
        for error in date_errors:
            st.error(error)
        return

    profile = normalize_profile(updated).to_dict()
    entities.setdefault("business_facts", {})
    for collection in ("sites", "projects", "lenders", "facilities"):
        entities.setdefault(collection, [])
    profile["entities"] = entities
    errors = validate_profile(profile)
    if errors:
        for error in errors:
            st.error(error)
        return
    st.session_state["saved_profile"] = profile
    try:
        result = assess_selected(profile, scheme_id)
    except (ValueError, RuntimeError) as error:
        st.error(f"Assessment could not be completed: {error}")
        return
    st.session_state["latest_assessment"] = result
    st.session_state["latest_profile_for_assessment"] = profile


def _render_assessment_result(selected_scheme_id):
    result = st.session_state.get("latest_assessment")
    profile = st.session_state.get("latest_profile_for_assessment")
    if result is None or profile is None:
        return
    if result.get("scheme_id") != selected_scheme_id:
        _clear_latest_assessment_state()
        return
    st.subheader("Preliminary assessment")
    st.warning(
        "This is deterministic preliminary guidance, not an eligibility decision, "
        "approval, guarantee, or subsidy entitlement."
    )
    st.markdown(f"**Overall result: {result['outcome']}**")
    for condition in result["conditions"]:
        with st.container(border=True):
            st.markdown(f"**{condition['label']} — {condition['status']}**")
            st.write(condition["reason"] or "No additional explanation is recorded.")
            if condition["missing_information"]:
                st.write(
                    "**Missing information:** "
                    + ", ".join(condition["missing_information"])
                )
            for source in condition["source_references"]:
                st.markdown(
                    f"[{source['title']}]({source['official_url']}) "
                    f"(source: {source['source_verification_status']}; "
                    f"claim: {source['claim_verification_status']})"
                )
    if result["reasons"]:
        st.markdown("**Important notes**")
        for reason in dict.fromkeys(result["reasons"]):
            st.write(f"• {reason}")
    if result["scheme_id"] == "IN-CENTRAL-002":
        st.markdown("**Information collected but not used to confirm eligibility**")
        st.write(
            "Lender and facility entries, including any reported MLI check or "
            "guarantee stage, are retained for context only. They do not verify "
            "eligible MLI status, an agreement with CGTMSE, facility coverage, "
            "guarantee limits, lender lodgement, or CGTMSE acceptance."
        )
        st.markdown("**CGTMSE components not evaluated by this MVP**")
        for component in cgtmse_not_evaluated_components():
            st.write(f"• {component['component']}: {component['status']}")
            st.caption(component["reason"])
    elif result["scheme_id"] in ("KA-STATE-001", "KA-STATE-002"):
        st.markdown("**Information collected but not used to confirm eligibility**")
        st.write(
            "Site, project, milestone, and asset entries are retained for context "
            "and restored if you reopen the form. They do not establish eligible "
            "industrial activity, an official policy zone, qualifying investment, "
            "or policy timing. Those unresolved rules remain Unknown; no subsidy "
            "amount is calculated."
        )
    explanation = explain_assessment(result)
    with st.expander("Plain-language explanation"):
        st.text(explanation.text)
        st.caption("Deterministic explanation; no external provider is called.")

    st.markdown("### Optional AI explanation and follow-up")
    st.caption(
        "AI is called only after you click an action below and confirm you are using "
        "Groq Free tier. The selected scheme, deterministic conditions, relevant "
        "profile facts used by those conditions, catalogue claims/sources, and any "
        "follow-up question may be sent. Unrelated profile fields and evidence "
        "descriptions are excluded. Do not include personal or confidential details."
    )
    st.caption(
        "Free-tier model availability, rate limits, and quotas vary by account and "
        "can change. Scheme Navigator never upgrades billing, retries indefinitely, "
        "or switches models or providers."
    )
    free_tier_confirmed = st.checkbox(
        "I confirm I selected a Groq Free-tier model and will not use paid billing.",
        key="groq_free_tier_confirmed",
    )

    if st.button("Generate AI explanation", key="generate_ai_explanation"):
        unavailable_reason = ""
        provider = None
        if not free_tier_confirmed:
            unavailable_reason = "Confirm Groq Free-tier use before requesting AI."
        else:
            try:
                provider = GroqChatCompletionProvider.from_environment()
            except ExplanationProviderError as error:
                unavailable_reason = str(error)
        with st.spinner("Preparing the selected scheme explanation..."):
            generated = explain_assessment(
                result,
                provider=provider,
                enabled=True,
                profile=profile,
                unavailable_reason=unavailable_reason,
            )
        st.session_state["latest_ai_explanation"] = generated

    ai_explanation = st.session_state.get("latest_ai_explanation")
    if ai_explanation is not None:
        st.markdown(
            "**AI-generated explanation**"
            if ai_explanation.mode == "ai_generated"
            else "**Deterministic fallback (AI unavailable or response rejected)**"
        )
        st.text(ai_explanation.summary or ai_explanation.text)
        if ai_explanation.why_relevant:
            st.markdown("**Why this route may be relevant**")
            st.text(ai_explanation.why_relevant)
        if ai_explanation.conditions_satisfied:
            st.markdown("**Conditions satisfied (deterministic)**")
            for condition in ai_explanation.conditions_satisfied:
                st.write(f"• {condition['label']} — Satisfied")
        if ai_explanation.conditions_not_satisfied:
            st.markdown("**Conditions not satisfied (deterministic)**")
            for condition in ai_explanation.conditions_not_satisfied:
                st.write(f"• {condition['label']} — Not satisfied")
        if ai_explanation.conditions_unknown:
            st.markdown("**Information still missing (deterministic)**")
            for condition in ai_explanation.conditions_unknown:
                st.write(
                    f"• {condition['label']} — Unknown"
                    + (
                        f"; missing: {', '.join(condition['missing_information'])}"
                        if condition["missing_information"] else ""
                    )
                )
        if ai_explanation.benefits:
            st.markdown("**Verified catalogue benefits referenced**")
            for benefit in ai_explanation.benefits:
                st.write(f"• {benefit['name']}: {benefit['text']}")
        if ai_explanation.documents:
            st.markdown("**Verified catalogue documents referenced**")
            for document in ai_explanation.documents:
                st.write(f"• {document['name']}: {document['text']}")
        if ai_explanation.application_steps:
            st.markdown("**Recorded next steps referenced**")
            for step in ai_explanation.application_steps:
                st.write(f"• {step['text']}")
        else:
            st.markdown("**Practical next steps**")
            st.write(
                "Review the cited official sources and confirm unresolved conditions "
                "with the administering authority or lender."
            )
        if ai_explanation.unverified_claims:
            st.markdown("**Catalogue items not presented as confirmed**")
            for claim in ai_explanation.unverified_claims:
                st.caption(
                    f"{claim['claim_type'].replace('_', ' ').title()}: "
                    f"{claim['name']} — {claim['verification_status']}. "
                    f"{claim['uncertainty_note']}"
                )
        if ai_explanation.source_references:
            _render_ai_source_references(ai_explanation.source_references)
        st.markdown("**Limitations**")
        for limitation in ai_explanation.limitations:
            st.caption(limitation)
        if ai_explanation.fallback_reason:
            st.caption(f"Fallback reason: {ai_explanation.fallback_reason}")

    question = st.text_input(
        "Ask a question about this selected scheme",
        max_chars=500,
        key="ai_follow_up_question",
    )
    if st.button("Ask about this scheme", key="ask_ai_follow_up"):
        unavailable_reason = ""
        provider = None
        if not free_tier_confirmed:
            unavailable_reason = "Confirm Groq Free-tier use before requesting AI."
        else:
            try:
                provider = GroqChatCompletionProvider.from_environment()
            except ExplanationProviderError as error:
                unavailable_reason = str(error)
        with st.spinner("Checking the scheme catalogue for an answer..."):
            follow_up = answer_follow_up(
                result,
                question,
                provider=provider,
                enabled=True,
                profile=profile,
                unavailable_reason=unavailable_reason,
            )
        st.session_state["latest_ai_follow_up"] = follow_up

    follow_up = st.session_state.get("latest_ai_follow_up")
    if follow_up is not None:
        st.markdown(
            "**AI follow-up answer**"
            if follow_up.mode == "ai_generated"
            else "**Deterministic follow-up fallback**"
        )
        st.text(follow_up.text)
        if follow_up.source_references:
            _render_ai_source_references(follow_up.source_references)
        if follow_up.fallback_reason:
            st.caption(f"Fallback reason: {follow_up.fallback_reason}")

    st.caption(
        f"Assessment record release: v{result['catalog_version']} "
        f"(schema {result['schema_version']}); evaluator "
        f"{result['evaluator_version']}."
    )
    st.info(
        "This optional export is offered after a completed assessment and is produced "
        "only for your explicit download action; it is not sent to an external service. "
        "It is a minimized scheme assessment record, not a full profile backup. It "
        "contains only inputs referenced by the selected scheme's rules, their linked "
        "evidence, the result, release fingerprints, source fingerprints, and evaluator "
        "version. It excludes unrelated profile answers, structured "
        "site/project/lender/facility entries not used by those rules, and browser "
        "session state."
    )
    try:
        record = create_assessment_record(profile, result)
        st.download_button(
            "Download minimized assessment record (not a profile backup)",
            data=serialize_assessment_record(record),
            file_name=f"scheme-navigator-{result['scheme_id'].lower()}-assessment-record.json",
            mime="application/json",
        )
    except (ValueError, OSError) as error:
        st.error(f"Assessment record export is unavailable: {error}")


def _render_ai_source_references(source_references):
    st.markdown("**Supporting official sources**")
    seen = set()
    for source in source_references:
        if source["source_id"] in seen:
            continue
        seen.add(source["source_id"])
        st.markdown(
            f"• [{source['title']}]({source['official_url']}) — "
            f"{source['publisher']} (source: {source['source_id']}; "
            f"status: {source['source_verification_status']}; "
            f"claim: {source['claim_verification_status'] or 'catalogue source'})"
        )
        if source["source_locator"]:
            st.caption(f"Claim locator: {source['source_locator']}")
        elif source["source_relevant_section"]:
            st.caption(f"Source section: {source['source_relevant_section']}")


def render_application():
    st.set_page_config(
        page_title="Scheme Navigator | Working MVP",
        page_icon="🧭",
        layout="wide",
    )
    st.title("Scheme Navigator")
    st.caption(
        "A source-traceable guide to potentially relevant government support routes."
    )
    st.warning(
        "Preliminary guidance only. Scheme Navigator does not determine official "
        "eligibility, approve loans, guarantee subsidies, or submit applications."
    )

    saved = st.session_state.get("saved_profile", {})
    saved_values, _ = _legacy_profile(saved) if saved else ({}, {})
    with st.form("business_profile"):
        st.subheader("Business profile and scheme discovery")
        st.caption(
            "Start with broad, low-sensitivity details. Detailed questions appear only "
            "after you select a scheme."
        )
        c1, c2 = st.columns(2)
        with c1:
            activity = st.text_input(
                "What does the business make or sell?",
                value=saved_values.get("activity", ""),
                placeholder="e.g. garments, grocery retail, software services",
            )
            state_options = ["Not provided", "Not sure", "Karnataka", "Other state"]
            state_saved = saved_values.get("state")
            state_default = (
                "Karnataka" if state_saved == "Karnataka"
                else "Other state" if state_saved == "Other"
                else "Not sure" if state_saved is None and "state" in saved_values
                else "Not provided"
            )
            state_answer = st.selectbox(
                "Where is the business located?",
                state_options,
                index=_option_index(state_options, state_default),
            )
            enterprise_options = ["Not provided", "Not sure", "Micro", "Small", "Medium"]
            enterprise = st.selectbox(
                "Current Udyam classification (optional)",
                enterprise_options,
                index=_option_index(
                    enterprise_options,
                    saved_values.get("enterprise_size", "Not provided"),
                ),
            )
            enterprise_verified = st.selectbox(
                "Is this classification verified against the current Udyam record?",
                TRI_STATE_OPTIONS,
                index=_option_index(
                    TRI_STATE_OPTIONS,
                    "Yes" if saved_values.get("enterprise_size_verified") is True
                    else "No" if saved_values.get("enterprise_size_verified") is False
                    else "Not provided",
                ),
            )
        with c2:
            need_labels = list(SUPPORT_NEEDS)
            saved_need = st.session_state.get("saved_support_need")
            saved_need_label = next(
                (
                    label for label, value in SUPPORT_NEEDS.items()
                    if value == saved_need
                ),
                "Not sure yet",
            )
            support_label = st.selectbox(
                "What kind of support are you exploring?",
                need_labels,
                index=_option_index(need_labels, saved_need_label),
            )
            udyam = st.selectbox(
                "Does the business report a Udyam registration?",
                TRI_STATE_OPTIONS,
                index=_option_index(
                    TRI_STATE_OPTIONS,
                    "Yes" if saved_values.get("udyam") is True
                    else "No" if saved_values.get("udyam") is False
                    else "Not provided",
                ),
            )
            manufacturing = st.selectbox(
                "Is the business mainly engaged in manufacturing?",
                TRI_STATE_OPTIONS,
                index=_option_index(
                    TRI_STATE_OPTIONS,
                    "Yes" if saved_values.get("manufacturing") is True
                    else "No" if saved_values.get("manufacturing") is False
                    else "Not provided",
                ),
            )
        submitted = st.form_submit_button(
            "Save profile and find relevant schemes",
            type="primary",
        )

    if submitted:
        profile_data = _answer_to_profile(
            activity,
            state_answer,
            enterprise,
            enterprise_verified,
            udyam,
            manufacturing,
        )
        errors = validate_profile(profile_data)
        st.session_state.pop("discovery_results", None)
        st.session_state["selected_scheme_id"] = None
        st.session_state["assessment_started"] = False
        _clear_latest_assessment_state()
        if errors:
            for error in errors:
                st.error(error)
        else:
            state_values = normalize_profile(profile_data).to_legacy_values()
            if SUPPORT_NEEDS[support_label] is not None:
                state_values["support_need"] = SUPPORT_NEEDS[support_label]
            st.session_state["saved_profile"] = profile_data
            st.session_state["saved_support_need"] = SUPPORT_NEEDS[support_label]
            st.session_state["discovery_results"] = discover(state_values)

    results = st.session_state.get("discovery_results", [])
    if results:
        st.subheader("Potentially relevant routes")
        st.caption(
            "Discovery is not an eligibility check. A route may be worth reviewing "
            "even when detailed conditions are unknown."
        )
        available_types = sorted({item["support_type"] for item in results})
        filters = st.multiselect(
            "Filter discovered routes",
            available_types,
            format_func=lambda value: value.replace("_", " ").title(),
        )
        filtered = filter_discovery_results(results, filters)
        for item in filtered:
            with st.container(border=True):
                st.markdown(f"### {item['scheme_name']}")
                label = (
                    "Potential route to investigate"
                    if item["route_relevance"] == "possible"
                    else "Choose this route to review its scope"
                )
                st.write(f"**{label}**")
                for reason in item["why_suggested"]:
                    st.write(f"• {reason}")
                if item["what_is_unresolved"]:
                    st.caption("Items to review: " + " ".join(item["what_is_unresolved"]))
        if filtered:
            choices = {item["scheme_id"]: item["scheme_name"] for item in filtered}
            current = st.session_state.get("selected_scheme_id")
            choice_ids = list(choices)
            st.selectbox(
                "Scheme to review",
                choice_ids,
                index=choice_ids.index(current) if current in choices else 0,
                format_func=lambda value: choices[value],
                key="scheme_to_review",
                on_change=_handle_scheme_selection_change,
            )
            if st.button("Open scheme details"):
                chosen_scheme_id = st.session_state["scheme_to_review"]
                if chosen_scheme_id != st.session_state.get("selected_scheme_id"):
                    _clear_latest_assessment_state()
                    st.session_state["selected_scheme_id"] = chosen_scheme_id
                    st.session_state["assessment_started"] = False

    selected_scheme_id = st.session_state.get("selected_scheme_id")
    if selected_scheme_id:
        _render_scheme_details(selected_scheme_id)
        if st.button("Start or update detailed assessment"):
            st.session_state["assessment_started"] = True
        if st.session_state.get("assessment_started"):
            st.subheader("Scheme-specific assessment")
            st.caption(
                "Only the selected scheme's additional questions are shown. "
                "Answers stay in this browser session and are not saved to a server database."
            )
            _render_assessment_form(
                    selected_scheme_id,
                    st.session_state["saved_profile"],
            )
            _render_assessment_result(selected_scheme_id)

    st.divider()
    st.caption(
        "Research catalogue only; source status and dates are shown with each scheme. "
        "Suppressed MSME Innovative IPR remains unavailable for live discovery."
    )
