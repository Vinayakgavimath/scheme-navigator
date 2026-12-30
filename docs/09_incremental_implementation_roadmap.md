# Scheme Navigator Incremental Implementation Roadmap

**Status:** Implementation reference. The current MVP delivery and deviations are recorded in [10_mvp_implementation_report.md](./10_mvp_implementation_report.md).
**Scope:** The roadmap remains the delivery reference; implementation status, intentional rule gates, and deviations are documented in the implementation report.

## 1. Delivery principles and current baseline

Deliver one independently testable vertical slice at a time. Every phase ends with both automated regression coverage and a runnable Streamlit checkpoint. Keep the existing deterministic engine as the sole eligibility authority throughout.

Current implementation facts:

- [app.py](../app.py) delegates to [ui.py](../scheme_navigator/ui.py), which separates broad discovery, selected scheme details, and scheme-specific assessment in the user journey.
- [discovery.py](../scheme_navigator/discovery.py) returns route relevance only. [engine.py](../scheme_navigator/engine.py) remains the deterministic status authority and supports legacy profiles plus selected-scheme and release-aware evaluation.
- [profile.py](../scheme_navigator/profile.py) validates common answers/evidence and optional site/activity/project/asset/lender/facility records. These structured records do not become eligibility facts by themselves.
- [catalog.py](../scheme_navigator/catalog.py), [catalog.json](../scheme_navigator/knowledge_base/catalog.json), and [schema.json](../scheme_navigator/knowledge_base/schema.json) validate catalogue release `1.2.0`. Five schemes are active; IPR remains suppressed.
- Immutable releases `v1.0.0`, `v1.1.0`, and `v1.2.0` are retained. The v1.2 release adds the PMMY Tarun Plus upper-bound operator and keeps unsupported PMMY activity, CGTMSE MLI/facility, and disputed Karnataka rules blocked.
- PMMY and ZED remain supported. PMMY activity eligibility is Unknown pending a supported classifier; ZED self-reported participation answers are explicitly distinguished from portal verification/certification.
- CGTMSE identity, facility, limit/exposure, security, borrower/account, lodgement, and acceptance components are not evaluated without current reviewed evidence.
- Karnataka classification, activity, zone, asset, and timing remain Unknown. Site/project/asset inputs are captured without choosing the disputed rules or calculating subsidy amounts.
- Git is initialized on `master`; the protected Phase 0 baseline is `06fc83b`. Existing Phase 1 uncommitted work was backed up before this implementation; see the implementation report for validation and remaining limitations.

### Cross-phase release gates

1. Run the complete unittest suite after each phase, including tests for every previously shipped phase.
2. Run an automated Streamlit startup/results smoke check and launch the application as a working checkpoint. The checkpoint must exercise an ordinary path without an uncaught exception.
3. Keep a phase-specific rollback point: source snapshot/version-control commit, catalogue release, and profile migration version as applicable.
4. Do not silently change a scheme status, rule meaning, benefit, rate, policy interpretation, or verification status as part of structural work.
5. If new evidence or a product decision is needed, keep the affected rule blocked/Unknown and record the missing decision rather than inferring an answer.

## 2. Phase sequence and dependencies

```text
Phase 0 Baseline
    -> Phase 1 Answer/evidence contract
        -> Phase 2 Discovery vs detailed assessment
            -> Phase 3 PMMY and ZED evidence improvements
            -> Phase 4 CGTMSE assessment
            -> Phase 5 Karnataka evidence foundations (disputed rules blocked)
                -> Phase 6 Source versions and replayable assessment records
                    -> Phase 7 Optional constrained explanations
```

Phases 3, 4, and 5 may be developed as separate releases after Phase 2; they are not prerequisites for one another. The roadmap orders them by the requested priority and risk: preserve existing Central scheme journeys, then address CGTMSE, then introduce the larger Karnataka evidence model without enabling unresolved rules. Phase 6 depends on stable answer, assessment, and catalogue identifiers. Phase 7 is last and is not required for the deterministic product to be complete.

## 3. Phase 0 — Baseline and regression protection

### Product outcome

Capture the currently working behavior before restructuring it. Make it possible to detect regressions in PMMY, ZED, CGTMSE's current limited discovery behavior, Karnataka's conservative three-state results, catalogue validation, and suppressed IPR visibility.

### Expected files

- Update `tests/test_engine.py` with named baseline scenarios and expected per-rule outputs.
- Update `tests/test_catalog.py` with active/suppressed scheme and catalogue-version assertions.
- Add `tests/test_app.py` for Streamlit startup and one representative form-submission/results smoke path.
- Add immutable, non-runtime release snapshots:
  - `scheme_navigator/knowledge_base/releases/v1.0.0/catalog.json`
  - `scheme_navigator/knowledge_base/releases/v1.0.0/schema.json`
  - `scheme_navigator/knowledge_base/releases/v1.0.0/release.json` (snapshot identity and hashes)
- Update `README.md` with the automated test and application-smoke commands.

No eligibility engine or active catalogue semantics should change in this phase.

### Data-model and schema changes

None to the active v1 records. The release snapshot is a rollback artifact, not a second runtime source of truth.

### Engine and UI changes

No product behavior changes. Add only the smallest test seams needed for reliable, repeatable app smoke coverage; do not refactor the intake yet.

### Tests and acceptance criteria

- Existing full suite passes unchanged in meaning.
- New tests lock down representative PMMY Tarun Plus boundaries, ZED manufacturing/Udyam checks, current CGTMSE limitations, verified/unverified classification behavior, missing evidence as Unknown, explicit negative evidence, and suppressed IPR.
- Catalogue validation rejects the existing invalid-record, missing-reference, missing-evidence, and duplicate-ID cases.
- App smoke test confirms the form renders, accepts an ordinary submission, and displays results without an uncaught exception.
- Manually launch the app using the documented command and verify the same checkpoint.

### Migration and rollback

No profile migration. Preserve the active catalogue/schema bytes as the v1 release snapshot and verify hashes after copying. If test instrumentation changes the app path, revert only those instrumentation changes and retain the baseline tests/snapshot. Do not proceed until version control or a verified external backup makes that rollback real.

### Dependencies and unresolved decisions

None beyond a working Python environment and an agreed rollback mechanism. Decide whether the project will gain Git/version control before the first implementation change; the current workspace is not a Git repository.

### Definition of done

The full suite, app smoke test, manual launch checkpoint, and release-snapshot integrity check pass; all expected baseline behaviors are captured; a usable rollback point is verified.

## 4. Phase 1 — Common answer and evidence contract

### Product outcome

Represent answers without collapsing explicit `No`, `Not sure`, and `Not provided`. Make evidence quality and scope explicit so a self-report, checked document, and authoritative lookup cannot be confused. Keep a compatibility adapter for existing flat profiles.

### Expected files

- Add `scheme_navigator/profile.py` for typed answer/evidence records, validation, and legacy-profile adaptation.
- Add `scheme_navigator/knowledge_base/profile.schema.json` for the applicant answer contract.
- Update `scheme_navigator/engine.py` to consume normalized facts and preserve its existing public `evaluate(profile)` entry point during transition.
- Update `app.py` answer mapping to preserve the three answer states.
- Update `tests/test_engine.py`; add `tests/test_profile.py`; update `tests/test_app.py`.
- Update `README.md` with the answer-state contract and compatibility period.

### Data-model and schema changes

Introduce the design's common fields: typed `value`, `answer_state` (`provided`, `not_sure`, `not_provided`), `assertion_kind` (`self_reported`, `document_checked`, `authoritative_lookup`, `system_derived`), evidence IDs, observed time, and optional effective period. A negative is an explicit value, not null. A system-derived fact must reference its mapping/rule version.

The profile schema is separate from the scheme catalogue schema. Do not yet add applicant financial, identity, asset, or facility fields that are not needed by the current flows. For old profiles, preserve all recoverable distinctions; where the old representation cannot distinguish absence from uncertainty, mark the state ambiguous/Unknown rather than fabricate it.

### Engine and UI changes

Normalize user selections at the boundary, before rule evaluation. Each rule continues to decide which assertion/evidence kinds it accepts. Missing or insufficient evidence returns `Unknown`; an explicit negative returns `Not satisfied` only where that rule's evidence policy accepts it. Maintain current result wording and PMMY/ZED behavior for accepted legacy evidence.

The UI may continue to use a single form in this phase, but each answer must map to the common contract. Do not request new sensitive facts.

### Tests and acceptance criteria

- Contract tests distinguish `No`, `Not sure`, and `Not provided` through normalization, engine checks, and displayed details.
- Test accepted vs insufficient evidence, malformed values, stale evidence, and scope mismatch.
- Legacy flat-profile tests prove behavior is preserved where semantics are known and Unknown where they are not.
- Existing PMMY, ZED, Karnataka and catalogue regressions pass.
- App smoke checkpoint renders/submits the existing experience with the new contract.

### Migration and rollback

Use an idempotent, non-destructive adapter; do not rewrite stored profile data (there is no profile database today). Keep `evaluate(profile)` and a v1 profile adapter until downstream callers have migrated. Roll back by routing the UI through the previous adapter while retaining the additive contract module and tests.

### Dependencies and unresolved decisions

Phase 0 must be complete. Product must approve the labels and explanatory copy for answer/evidence states. Per-rule minimum evidence remains a source/review decision; do not infer evidence acceptance merely to preserve a positive result.

### Definition of done

All current flows pass through the common answer contract; missing, explicit negative, and unverified evidence remain distinguishable; compatibility tests and the working app checkpoint pass.

## 5. Phase 2 — Separate discovery from detailed assessment

### Product outcome

Let users discover relevant routes with low-sensitivity inputs, then opt into a separate scheme-specific assessment. Discovery suggests a route; it never declares eligibility or asks for detailed financial, identity, asset, or account information.

### Expected files

- Add `scheme_navigator/discovery.py` with a distinct discovery result type.
- Add `scheme_navigator/assessment.py` as the detailed-assessment orchestration boundary, reusing the deterministic engine.
- Update `app.py` with separate discovery and selected-scheme assessment steps.
- Update `scheme_navigator/catalog.py`, `scheme_navigator/knowledge_base/schema.json`, and `scheme_navigator/knowledge_base/catalog.json` only if a validated, declarative discovery metadata field/collection is needed to describe route relevance.
- Add `tests/test_discovery.py`; update `tests/test_engine.py`, `tests/test_catalog.py`, and `tests/test_app.py`.
- Update `README.md` to explain discovery vs. assessment and its decision boundary.

### Data-model and schema changes

Discovery receives only broad activity description, broad location/state, optional self-reported Udyam class/registration, high-level support need, and coarse business stage. Its result has `route_relevance`, `why_suggested`, `what_is_unresolved`, and `next_step`; it does not contain eligibility statuses or benefit calculations.

Assessment is explicitly selected and carries only the selected scheme's required facts under Phase 1's answer/evidence contract. Add catalogue discovery metadata only when it is factual and independently validated; do not place executable predicates in catalogue data.

### Engine and UI changes

Render conditional Karnataka schemes as discoverable research leads while classification and activity remain Unknown. Do not expose one scheme's assessment answers as evidence for another scheme. Keep PMMY and ZED discovery paths recognizable. Show detailed questions only after the user selects the route and is told why they are needed.

### Tests and acceptance criteria

- Discovery with coarse inputs never produces “eligible,” “approved,” or a subsidy estimate and does not return applicant-level `Satisfied` statuses.
- Initial discovery does not ask for turnover, exact investment values, full address, Udyam number, PAN/Aadhaar, bank details, statements, or uploads.
- Selecting a route requests only that assessment's fields.
- Karnataka appears as a conditional lead and stays Unknown for unresolved classification/activity.
- PMMY/ZED outputs remain recognizable; IPR remains absent.
- Test app navigation, selection, results, and back/empty states; complete suite and working app checkpoint pass.

### Migration and rollback

Retain the existing form/evaluation route as a temporary compatibility path until the new discovery-to-assessment flow passes acceptance. Do not migrate or persist user data. Roll back the UI routing without changing catalogue rule IDs or historical results.

### Dependencies and unresolved decisions

Phase 1. Product must approve discovery wording and route relevance criteria. Do not encode ambiguous scheme interest as an eligibility rule.

### Definition of done

Discovery and detailed assessment are separate contracts and screens; initial intake remains low-sensitivity; all five active schemes remain visible according to approved discovery behavior; automated tests and app checkpoint pass.

## 6. Phase 3 — Improve PMMY and ZED rule/evidence handling

### Product outcome

Keep PMMY and ZED useful while tightening the difference between scheme-level participation criteria, applicant facts, and evidence. Avoid changing either scheme into a broader eligibility claim than official sources support.

### Expected files

- Update `scheme_navigator/knowledge_base/catalog.json` and `scheme_navigator/knowledge_base/schema.json` for only the rule metadata/evidence requirements supported by reviewed official claims.
- Update `scheme_navigator/engine.py` only if an already-reviewed, fixed operator is required; do not add a taxonomy that has not been officially established.
- Update `scheme_navigator/catalog.py` only for corresponding schema/reference validation.
- Update `scheme_navigator/assessment.py` and `app.py` for scheme-specific PMMY/ZED evidence questions and explanatory Unknown states.
- Update `tests/test_engine.py`, `tests/test_catalog.py`, and `tests/test_app.py`; add focused `tests/test_scheme_evidence.py` if shared across pathways.
- Update `README.md` and `docs/03_data_and_rule_spec.md` to reflect shipped evidence semantics.

### Data-model and schema changes

Use claim-level source/evidence references and minimum evidence requirements; do not treat an official source as proof of the applicant's fact. Keep PMMY's Tarun Plus loan band and prior successful Tarun repayment condition conditional on the applicable amount. For PMMY-R001, retain Unknown where the official non-agricultural/allied-purpose boundary cannot classify the applicant's activity; do not substitute a generic “income-generating” assertion with a newly invented activity list.

For ZED, distinguish participation eligibility (manufacturing-sector MSME and Udyam registration) from portal validation, assessment, certification, and any benefit claim. Preserve current scheme-level facts and mark applicant evidence according to what the product can actually establish.

### Engine and UI changes

Ask only the necessary PMMY/ZED-specific clarifying questions after route selection. Explain which evidence is self-reported and what remains to be validated through the official portal/lender. Keep discovery coarse and avoid collecting Udyam registration numbers at initial onboarding.

### Tests and acceptance criteria

- Existing PMMY amount boundaries and prior-Tarun behavior remain correct, including conditional non-applicability.
- PMMY activity remains Unknown when evidence cannot establish the official purpose boundary; no invented positive list.
- ZED manufacturing/Udyam route continues to work; self-report is not represented as portal validation or completed certification.
- Missing, explicit No, and not-sure evidence retain correct semantics.
- Catalogue tests require source references for every changed claim.
- Existing CGTMSE/Karnataka safeguards, IPR suppression, full suite, and app checkpoint pass.

### Migration and rollback

Preserve scheme/rule IDs when claims are unchanged; add a new rule/version instead of silently repurposing a claim. Keep the v1 catalogue snapshot and a compatible loader. Revert the affected catalogue release or disable only the new assessment questions if a regression changes current PMMY/ZED results.

### Dependencies and unresolved decisions

Phase 2 and approved claim-level evidence review. PMMY's complete activity boundary remains unresolved until an inspected official guideline/circular directly supports it. ZED FAQ publication/effective date may be unavailable; do not invent one.

### Definition of done

PMMY and ZED journeys are regression-equivalent for established supported cases, unsupported claims remain Unknown, all changed claims have inspected official support, and automated tests plus working app checkpoint pass.

## 7. Phase 4 — Improve CGTMSE independently

### Product outcome

Replace the misleading single `participating_lender` gate with a staged, lender-mediated CGTMSE assessment. Distinguish a possible route, lender/MLI status, facility-condition results, lender lodgement, and CGTMSE acceptance. Do not imply guarantee approval.

### Expected files

- Update `scheme_navigator/knowledge_base/catalog.json` and `scheme_navigator/knowledge_base/schema.json` with source-backed CGTMSE rules and fields.
- Update `scheme_navigator/catalog.py` for references and validation of the new typed rule parameters.
- Update `scheme_navigator/engine.py` with only fixed reviewed operators required for MLI identity/status, facility type/limit, exposure/security, dates, and borrower/account conditions.
- Update `scheme_navigator/profile.py` and `scheme_navigator/knowledge_base/profile.schema.json` for opt-in lender/facility facts.
- Update `scheme_navigator/assessment.py` and `app.py` for a scheme-specific CGTMSE assessment.
- Update `tests/test_engine.py`, `tests/test_catalog.py`, and `tests/test_app.py`; add `tests/test_cgtmse.py`.
- Update `README.md` and `docs/03_data_and_rule_spec.md`.

### Data-model and schema changes

Add separate exact lender identity/category, CGS-I MLI match and lookup time/source, agreement status when evidenced, facility status/type, applicable amount/exposure and dates, security model/secured and unsecured portions, required Udyam-registration evidence, and only the borrower/account conditions required by the current reviewed scheme text. Represent a dynamic MLI lookup's checked-at time and freshness explicitly; if current status cannot be established, return Unknown.

Refresh the stale catalogue source only after inspecting the actual current official document and recording title, issuing authority, URL, checked date, effective date as stated, and exact locators. Encode only values and exclusions supported by the inspected current source. Avoid storing PAN, Udyam number, bank account number, or full credit history. Never assume a CGTMSE API or live lookup exists.

### Engine and UI changes

Keep initial discovery free of facility/account details. The opt-in assessment can identify a lender and prospective facility first, then request facility/account facts only if needed. Results must separately label route relevance, known condition outcomes, lender lodgement, and guarantee acceptance; missing data remains Unknown.

### Tests and acceptance criteria

- Exact MLI match vs. brand-only, missing, and stale lookup cases.
- Current MLI-category limits at boundary values, but only after source review approves exact numeric terms.
- Facility types, aggregate exposure, security/hybrid portions, dates, NPA/restructuring/SMA2 and activity/Udyam conditions where applicable.
- Prospective facility is not presented as sanctioned, lodged, accepted, or covered.
- `participating_lender=True` from a legacy profile does not become verified MLI/facility eligibility.
- PMMY/ZED and Karnataka Unknown regressions, full suite, and app checkpoint pass.

### Migration and rollback

Map a legacy positive lender answer only to “lender identified,” with MLI membership, agreement, facility eligibility, and guarantee stage Unknown. Retain the old catalogue release and legacy adapter during shadow comparison. Roll back the CGTMSE assessment route independently without affecting PMMY, ZED, or Karnataka discovery.

### Dependencies and unresolved decisions

Phases 1 and 2; official review of the current CGS-I source and MLI evidence freshness; product approval of how far applicant/facility assessment should go. MLI listing alone does not establish that a specific facility is covered. Lender lodgement and CGTMSE acceptance remain external states requiring evidence.

### Definition of done

CGTMSE outputs accurately distinguish potential lender discussion from facility checks and actual guarantee state; all new fields are opt-in and necessary; source-backed tests, full regressions, and app checkpoint pass.

## 8. Phase 5 — Karnataka site, activity, location, project, and asset foundations

### Product outcome

Collect structured facts needed for future Karnataka assessment without resolving disputed rules. Keep both Micro and Small subsidy routes discoverable; do not use Udyam as Karnataka policy classification, infer activity eligibility, or calculate subsidy amounts.

### Expected files

- Update `scheme_navigator/knowledge_base/schema.json` with typed site/activity/mapping/project/milestone/asset references and a `resolution_state`.
- Update `scheme_navigator/knowledge_base/catalog.json` with only the verified taluk-zone source mapping and explicit exclusions/qualifiers that have been transcribed and reviewed. Keep unresolved positive activity scope and competing classification models `blocked_conflict`.
- Update `scheme_navigator/catalog.py` for mapping/model version and cross-reference validation.
- Update `scheme_navigator/profile.py` and `scheme_navigator/knowledge_base/profile.schema.json` with repeatable site, activity, project, milestone, and asset facts.
- Update `scheme_navigator/engine.py` only for reviewed, fixed operators that can safely evaluate existing non-disputed conditions. Blocked classification/activity rules always yield Unknown.
- Update `scheme_navigator/assessment.py` and `app.py` for a selected Karnataka assessment flow.
- Update `tests/test_catalog.py`, `tests/test_engine.py`, and `tests/test_app.py`; add `tests/test_karnataka_inputs.py`.
- Update `README.md` and `docs/03_data_and_rule_spec.md`.

### Data-model and schema changes

Separate current Udyam classification from a nullable Karnataka policy classification. Add per-site location and activities; taluk-to-zone assignment must carry source/mapping version. Add project type, prior-policy status, transition milestones, and per-asset category/status/value/date/evidence fields, progressively requested only when needed.

Keep classification candidate models distinct and `blocked_conflict` until an official State order/Department clarification resolves the conflict between policy Table 1, operative-guideline section 4.1, and section 5(o)-(p). Keep Micro/Small positive activity scope blocked, including service interpretations. Store the verified negative-list wording and exceptions as structured claims only after exact transcription/review; an absent exclusion is not an inclusion. Keep VFA and classification investment as distinct measures. Preserve the competing 25% expansion denominator statements as unresolved; do not calculate the threshold or subsidy.

Do not require upload of sensitive source documents for initial discovery. For detailed assessment, prefer a minimal user-entered fact and evidence reference over collecting full documents.

### Engine and UI changes

Allow exact taluk lookup against a versioned official map; no city/district/taluk guesswork. A missing, ambiguous, stale, or unmatched mapping stays Unknown. Record activity classification and matched positive/negative rule IDs; unlisted/mixed or disputed activities stay Unknown. Collect milestones and asset facts without converting them into eligibility outcomes when the governing rule is blocked.

### Tests and acceptance criteria

- Udyam class never populates Karnataka policy classification.
- Both Karnataka classification pathways remain Unknown while the conflict is blocked, regardless of record ordering.
- Manufacturing alone, unlisted activity, and disputed service activity remain Unknown; an explicit source-backed exclusion only produces Not satisfied when its qualifiers/evidence are met.
- Exact taluk uses the selected map version; city-only, ambiguous taluk, stale map, or unmatched location remains Unknown.
- Missing project dates/assets stay Unknown; planned spend is not treated as an acquired qualifying asset.
- 25% calculation and subsidy amount are not produced.
- Existing PMMY, ZED, CGTMSE behavior, full suite, and app checkpoint pass.

### Migration and rollback

Map legacy activity text to a discovery description only; legacy Booleans remain self-reported answers and do not create site/activity matches. Map `zone_confirmed` to a historical answer only, not a zone assignment. Preserve coarse investment stage, but create no dates/assets. Idempotently add new nullable structures while keeping v1 data readable. Roll back by disabling the detailed Karnataka form and restoring the prior catalogue release; continue to show Karnataka discovery leads with Unknown.

### Dependencies and unresolved decisions

Phases 1 and 2. Official clarification is still required for classification precedence/boundaries, Micro/Small positive activity scope, conditional exclusions where wording needs interpretation, qualifying asset rules, the expansion denominator, pipeline triggers, and date application. Do not activate any disputed model without official evidence and product approval.

### Definition of done

Structured site/project/asset evidence can be captured safely and produces only supported, deterministic outcomes; every disputed Karnataka condition remains visibly Unknown; no subsidy amount is calculated; tests and app checkpoint pass.

## 9. Phase 6 — Source versioning and reproducible assessment records

### Product outcome

Make every detailed result traceable to the exact catalogue release, source revisions, rule versions, normalized profile facts, and evaluator version used at assessment time. Later source updates must not rewrite earlier results.

### Expected files

- Update `scheme_navigator/knowledge_base/schema.json` and `scheme_navigator/knowledge_base/catalog.json` with immutable release/source-version metadata, supersession links, and rule versions.
- Update `scheme_navigator/catalog.py` to load a selected immutable release, validate dates/references, and fail closed for invalid releases.
- Update `scheme_navigator/engine.py` and `scheme_navigator/assessment.py` to emit a deterministic trace with per-rule status, applicability, reason code, missing inputs, evidence IDs, source-version IDs, and evaluator/release versions.
- Add `scheme_navigator/assessment_record.py` and `scheme_navigator/knowledge_base/assessment-record.schema.json` for record validation and deterministic serialization/replay.
- Update `app.py` with an explicit, privacy-conscious way to review or export a minimized assessment record; do not silently persist detailed profiles.
- Add `tests/test_assessment_record.py`; update `tests/test_catalog.py`, `tests/test_engine.py`, and `tests/test_app.py`.
- Update `README.md` and `docs/04_qa_and_test_strategy.md` with release and replay procedures.

### Data-model and schema changes

Store immutable `source_versions` separately from source claims, including official publisher/title/URL, checked-at and publication/update dates when available, exact locator, reviewer/status, and supersession. Distinguish source verification status from rule `resolution_state`. Store an assessment trace with a minimized profile snapshot/reference, catalogue/schema release, evaluator version, evaluated time, rule outputs, and provenance IDs.

Because the current MVP has no database, do not add a database or server-side profile retention in this phase. Assessment-record persistence should be explicit user-initiated export or in-session replay unless a separately approved retention design authorizes more. Exclude unnecessary identity and financial details from exported records.

### Engine and UI changes

Evaluation must accept an explicit immutable catalogue release; a new release cannot mutate prior trace content. Add deterministic replay/compare tooling for tests and reviewer use. User-facing results link to the source version used and state when it is stale or needs review; a live URL alone is not freshness evidence.

### Tests and acceptance criteria

- A saved test assessment replays to identical per-rule statuses and reason codes with the same profile, release, and evaluator version.
- Publishing a new source revision or mapping does not alter an old trace.
- Stale/withdrawn source versions cannot silently support an active current rule.
- Invalid/missing version references fail catalogue validation.
- Export contains only approved minimized assessment facts; no hidden persistence occurs.
- Complete regression suite and working app checkpoint pass.

### Migration and rollback

Retain v1 as a readable immutable release and migrate catalogue data by creating a new release; never overwrite v1 files. Assessments without historical trace remain marked non-reproducible rather than having metadata invented. Roll back by selecting the preceding immutable release and evaluator version; retain exported records as user-controlled artifacts.

### Dependencies and unresolved decisions

Phases 1-5 and stable profile/rule IDs. Product/privacy approval is required for exported record fields, retention, deletion, and any future server-side persistence. Source freshness policies for dynamic sources such as the CGTMSE MLI directory remain explicit review decisions.

### Definition of done

Results can be reproduced from identified inputs and versions; catalogue updates are append-only; trace export is minimized and user-controlled; tests and app checkpoint pass.

## 10. Phase 7 — Future constrained AI explanations

### Product outcome

Optionally improve explanation readability without introducing AI eligibility decisions. The deterministic engine remains the only source of statuses, missing-input lists, and eligibility conclusions. This phase is deferred and requires separate product, privacy, and security approval.

### Expected files

- Add `scheme_navigator/explanations.py` as a strict adapter around deterministic explanations.
- Add a provider adapter only after provider, data handling, and privacy review; keep provider-specific code isolated from the engine and catalogue loader.
- Update `app.py` only to expose an optional explanation view with deterministic text available as the default/fallback.
- Add `tests/test_explanations.py`; update `tests/test_app.py`.
- Update `README.md` and `docs/02_solution_architecture.md` to document enabled state, data sent, and fallback behavior.

### Data-model and schema changes

No eligibility-rule, profile, catalogue, benefit, or source-claim changes. The explanation request may reference only the already-produced assessment trace and approved source excerpts. Do not send identity, account details, document contents, or unnecessary financial facts to an external model.

### Engine and UI changes

AI may only paraphrase fixed statuses and source-backed explanations. It cannot evaluate conditions, suggest evidence as if it were already provided, resolve conflicts, calculate benefits, change statuses, or add citations. Validate output against the deterministic result IDs/statuses/citations; reject invalid output and show the deterministic explanation. Disable by default until the approved deployment is configured.

### Tests and acceptance criteria

- Use a fake local provider; tests make no network calls.
- Test that changed status, missing-input list, rule ID, source citation, unsupported claim, or invented benefit is rejected.
- Provider failure, timeout, malformed output, or disabled configuration returns deterministic text without changing assessment state.
- No applicant data is sent beyond the approved minimal payload.
- Full suite and working app checkpoint pass with AI disabled and enabled in a test-only fake-provider configuration.

### Migration and rollback

No profile/catalogue migration. Ship disabled by default; remove/disable the adapter or switch to deterministic text without touching assessment records or engine logic. Preserve AI output only if a separate retention decision explicitly permits it.

### Dependencies and unresolved decisions

Phase 6; separate product approval of whether AI explanation is valuable, which approved excerpts may be used, provider/data residency and retention, user disclosure, cost, latency, accessibility, and incident handling. This phase is not a prerequisite for any eligibility capability.

### Definition of done

AI is either not shipped or is optional, constrained, validated, privacy-approved, and unable to affect any eligibility result; deterministic fallback works; contract tests and the app checkpoint pass.

## 11. Cross-phase risks and controls

| Risk | Control / release gate |
|---|---|
| Regression in PMMY or ZED while refactoring common profile behavior | Phase 0 golden cases; keep scheme-specific rule boundaries; run existing regression scenarios in every later phase. |
| Self-reported answer is displayed as verified eligibility evidence | Common answer/evidence contract; each rule declares accepted evidence; app labels self-report and Unknown explicitly. |
| CGTMSE lender identification is mistaken for guarantee coverage | Separate MLI, facility, lodgement, and acceptance states; no success-shaped fallback when lookup freshness is unknown. |
| Karnataka dispute is accidentally resolved by code order, Udyam class, manufacturing status, or missing exclusion | Store conflict as blocked; exact three-state tests; no benefit calculation; product/official-source gate before activation. |
| Detailed assessment becomes invasive by default | Route selection and purpose copy first; ask only minimum scheme-specific fields; no unnecessary identifiers/uploads; privacy review before persistence. |
| Source/catalogue updates make historical results irreproducible | Immutable release/source versions and assessment trace; never overwrite old snapshots. |
| Schema or data changes make the app unusable during a phase | Version-aware loader, additive migration, complete suite, automated app smoke, and manual runnable checkpoint before release. |
| Rollback is assumed despite no source control | Establish and verify version control or immutable backup in Phase 0 before implementation. |
| AI creates unsupported eligibility interpretations | Last phase only; disabled by default; deterministic engine remains authoritative; fake-provider contract tests and strict fallback. |

## 12. Important product decisions still open

1. Approve the exact discovery language and relevance signals for conditional Karnataka leads.
2. Confirm per-rule evidence grades for self-reported versus document-checked versus authoritative facts, without weakening verified rules.
3. For CGTMSE, approve whether the product stops at a lender discussion route or attempts detailed facility-condition assessment; neither path may imply acceptance.
4. Obtain Department clarification before activating Karnataka classification or positive Micro/Small activity rules. Also resolve the expansion denominator and applicable asset/timing interpretations.
5. Approve privacy, consent, retention, export, and deletion rules before introducing persistent detailed assessments or external AI.
6. Decide separately whether constrained AI explanation is worth shipping; the deterministic experience must remain complete without it.

## 13. Overall roadmap definition of done

The roadmap is complete only when each approved phase has its own passing automated regression suite and working application checkpoint; PMMY and ZED remain supported; CGTMSE states are evidence-qualified; Karnataka remains discoverable while disputed checks remain Unknown; no subsidy amount or AI eligibility decision is produced; and every released assessment can be traced to its declared evidence and knowledge-base version.
