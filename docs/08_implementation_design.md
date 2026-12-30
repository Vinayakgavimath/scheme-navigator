# Scheme Navigator Implementation Design

**Design date:** 2026-12-29  
**Status:** Proposed; report-only.  
**Inputs:** [Phase 1 eligibility verification](./07_phase1_eligibility_verification.md) and [Phase 1A gap resolution](./07A_phase1a_gap_resolution.md).  
**Scope boundary:** This design does not modify runtime files or resolve disputed Karnataka rules. It defines a path to more detailed, evidence-aware assessments while keeping low-sensitivity scheme discovery separate.

## 1. Design goals and constraints

1. Keep eligibility evaluation deterministic, data-driven, typed, and reproducible.
2. Keep the existing per-condition outcomes: **Satisfied**, **Not satisfied**, and **Unknown**. Missing, uncertain, unverified, conflicting, stale, and not-provided information must not become positive evidence.
3. Keep scheme discovery distinct from applicant-level eligibility assessment. A discovery result is a reason to investigate a scheme, not an eligibility finding, lender decision, subsidy entitlement, or guarantee.
4. Do not encode either Karnataka classification interpretation or a positive Micro/Small service interpretation until the required official clarification is inspected and approved.
5. Do not calculate Karnataka subsidy amounts. This design concerns evidence and eligibility conditions only.
6. Collect financial and identifying information progressively, only after the user selects an assessment that needs it. Never request Aadhaar, PAN, bank-account numbers, or full lender statements during initial onboarding.
7. Treat profile evidence and government-source evidence as different evidence classes. A source supporting a rule does not prove that a particular applicant meets it.
8. Allow future AI to explain deterministic results only. AI must not create rules, resolve source conflicts, infer missing facts, change status, or provide uncited scheme claims.

## 2. Logical architecture

```text
Low-sensitivity discovery inputs
        |
        v
Deterministic Scheme Discovery
  -> relevant route / not surfaced / more information
  -> no eligibility or benefit calculation claim

User selects a route and consents to detailed assessment
        |
        v
Progressive, scheme-specific evidence intake
        |
        v
Profile normalizer + evidence resolver
        |
        v
Versioned knowledge base -> deterministic typed rule evaluator
        |                             |
        |                             +-> per-rule Satisfied / Not satisfied / Unknown
        v
Assessment composer + reproducibility record
        |
        +-> deterministic explanation and official-source citations
        +-> optional, constrained AI wording (never status authority)
```

### Component responsibilities

| Component | Responsibility | Must not do |
|---|---|---|
| Discovery service | Identify possibly relevant schemes from minimal profile signals and the approved scheme catalogue. | Declare applicant eligibility, use missing facts as failures, or show an estimated Karnataka subsidy. |
| Profile service | Store typed, purpose-limited facts with answer state and provenance; associate facts with a business, site, project, asset, lender, or facility. | Collapse `No`, `Not sure`, and `Not provided`; infer one site's facts for another. |
| Evidence resolver | Check whether a fact has the source/evidence grade required by a rule and whether that evidence is current. | Treat a scheme-level source as applicant evidence or an unverified profile value as confirmed. |
| Knowledge-base loader | Validate schema, IDs, references, source versions, effective periods, and rule operator parameters. | Load an unknown operator or execute logic stored as code in catalogue data. |
| Eligibility evaluator | Evaluate fixed, reviewed operators and combine their three-state results deterministically. | Choose between blocked/conflicting policy interpretations or silently treat an unknown rule as satisfied. |
| Assessment composer | Produce stable statuses, reason codes, missing-input lists, and source references. | Present a discovery suggestion as “eligible,” “approved,” or guaranteed. |
| AI explanation adapter (future) | Rephrase a completed engine result using approved source excerpts and result identifiers. | Change a result, add a condition, invent a fact or citation, or override the deterministic explanation. |

## 3. Discovery vs. applicant-level assessment

### 3.1 Discovery profile (initial onboarding)

Collect only what is needed to suggest which routes a user may want to investigate:

- Broad business activity description, optional.
- Broad business location (state; district may be asked where useful), without inferring a Karnataka zone.
- Optional self-reported Udyam class and whether the user has Udyam registration.
- High-level funding/support need (loan, credit guarantee, certification, or capital support).
- Optional business stage, expressed at a coarse level.

Do **not** request turnover, asset values, full addresses, Udyam registration numbers, PAN/Aadhaar, loan account details, bank statements, or uploaded financial records during discovery. Do not convert a discovery profile into confirmed rule evidence.

Discovery outcomes should use language such as **“Potential route to investigate”** or **“More details required.”** They are not the three-state eligibility assessment itself and must never be shown as “eligible.” Karnataka Micro/Small pathways with unresolved classification or activity rules may be shown only as conditional research leads, with the unresolved issue disclosed. Discovery must not assign the disputed Karnataka enterprise class.

### 3.2 Detailed assessment (opt-in, scheme-specific)

Only after a user selects a scheme and sees why each additional field is needed should the product request:

- Per-site taluk and activity details for Karnataka.
- Project milestones and asset summary for a Karnataka subsidy assessment.
- Exact lender identity and selected facility facts for CGTMSE.

Ask for the least granular value that can decide the rule. For example, use an amount band if the verified rule only compares a band; request exact amounts only where a current, approved threshold or exposure calculation requires it. Prefer recording that an official document was checked and the result it supports over uploading the document itself. Make uploads optional unless a rule or application workflow actually requires them. Use consent, retention limits, redaction guidance, and access controls for detailed financial evidence.

## 4. Proposed applicant data model

The profile is separate from the catalogue. Catalogue records define rules and official evidence; applicant records contain facts and evidence submitted or verified for one business assessment. Identifiers below are opaque application IDs and should not encode personal information.

### 4.1 Common answer and evidence contracts

Represent every applicant answer using an explicit answer state; do not rely on `null` alone:

| Field | Type | Meaning |
|---|---|---|
| `value` | typed value or `null` | The declared or verified answer. A negative answer is represented as `false` or an explicit enum value, not as missing. |
| `answer_state` | `provided`, `not_sure`, `not_provided` | Distinguishes a supplied answer, uncertainty, and absence of an answer. |
| `assertion_kind` | `self_reported`, `document_checked`, `authoritative_lookup`, `system_derived` | Identifies how the fact is known. `system_derived` requires a reproducible mapping/rule reference. |
| `evidence_ids` | list of evidence IDs | Evidence that supports this fact; empty when none is supplied. |
| `observed_at` | ISO date/time | When this fact or lookup was recorded. |
| `effective_from`, `effective_to` | ISO date or `null` | The interval during which the fact is valid, when known. |

The evaluator applies a rule's declared minimum evidence requirement. A self-report can satisfy a rule only if that rule explicitly accepts a self-declaration. A self-reported “No” is retained as a negative answer; it is not automatically treated as an officially verified failure. If evidence required by a rule is absent or insufficient, its result is Unknown.

Applicant evidence record:

| Field | Type | Definition |
|---|---|---|
| `evidence_id` | string | Stable opaque identifier. |
| `subject_type`, `subject_id` | enum + string | The business/site/project/asset/lender/facility to which this evidence applies. |
| `supports_fact_ids` | list of strings | Specific profile facts supported; never an unrestricted “proof of eligibility” flag. |
| `evidence_kind` | enum | `self_declaration`, `certificate`, `invoice`, `approval`, `official_lookup`, `professional_certificate`, `other`. |
| `issuer_or_lookup_source` | string or `null` | Issuer or exact official lookup service. |
| `document_date`, `checked_at` | ISO date or `null` | Evidence date and verification date. |
| `verification_state` | enum | `unverified`, `checked`, `expired`, `rejected`, `not_applicable`. |
| `reference` | restricted reference or `null` | Secure pointer to a user-provided file or lookup record; do not embed document contents in the profile or logs. |
| `review_note` | string | Limited rationale and any scope limitations. |

Evidence checks should record what proposition was checked, who/what checked it, and at what date. Possession of a document does not establish that it proves the relevant rule.

### 4.2 Classification and business

| Record | Proposed fields | Semantics |
|---|---|---|
| `BusinessProfile` | `business_id`, `profile_version`, `created_at`, `updated_at`, `sites[]`, `udyam_classification`, optional `projects[]`, optional `lenders[]`, `consent_scope` | One business may have multiple operating sites, projects, and facilities. Do not copy one site's facts to every other site. |
| `UdyamClassification` | `class` (`Micro`, `Small`, `Medium`, `unknown`), `registration_present` answer, `classification_verified` answer, `certificate_evidence_id`, `checked_at`, `effective_date` | Represents the current Udyam/MSMED class only. It is not a Karnataka policy incentive class. Do not collect the full Udyam number for discovery. |
| `KarnatakaPolicyClassification` | `class` nullable, `classification_model_id` nullable, `status`, `calculation_evidence_ids[]`, `rule_set_version` nullable | Derived only by an approved, currently effective rule model. Until the official conflict is resolved, status is Unknown/blocked and `class` stays null. The user must not self-select a confirmed state-policy class. |

### 4.3 Per-site activity and location

| Record | Proposed fields | Semantics |
|---|---|---|
| `Site` | `site_id`, `business_id`, `state`, `district`, `taluk`, `location_evidence_ids[]`, `location_checked_at` | Collect only enough location to identify the relevant official taluk. Street address is not required if the user can accurately establish the taluk; request more detail only to resolve ambiguity. |
| `ZoneAssignment` | `zone`, `mapping_id`, `mapping_version`, `source_id`, `source_locator`, `matched_taluk`, `checked_at`, `match_status` | A derived mapping result, never a user confirmation Boolean. Missing, ambiguous, stale, or unmatched taluk gives Unknown. |
| `SiteActivity` | `activity_id`, `site_id`, `description`, `goods_or_services[]`, `process_description`, `primary_or_secondary`, optional `classification_codes[]`, `evidence_ids[]` | Repeatable because an enterprise may perform more than one activity and the activities may differ by site. Codes are helpful identifiers, not automatic proof of eligibility. |
| `ActivityAssessment` | `site_activity_id`, `scheme_id`, `rule_set_version`, `matched_inclusion_ids[]`, `matched_exclusion_ids[]`, `qualifier_results[]`, `status`, `reason_codes[]` | Deterministic output against a versioned taxonomy. An unlisted or ambiguously classified activity remains Unknown. |

For conditional Karnataka exclusions, collect a qualifier only where it applies to the activity being evaluated (for example the relevant certification, capacity, investment qualifier, or ETP project status). Do not ask every applicant every exclusion-specific question.

### 4.4 Project, milestones, and investment assets

| Record | Proposed fields | Semantics |
|---|---|---|
| `Project` | `project_id`, `business_id`, `site_id`, `project_type` (`new`, `expansion`, `modernization`, `diversification`, `unknown`), `policy_version`, `prior_policy_status`, `evidence_ids[]` | A project is distinct from the enterprise's Udyam status and from another site/project. |
| `ProjectMilestones` | `announcement_or_policy_date`, `enabling_go_date`, `committee_approval_date`, `lease_or_sale_agreement_date`, `possession_certificate_date`, `building_plan_approval_date`, `first_loan_installment_date`, `first_machinery_purchase_order_date`, `commercial_production_date`, `subsidy_application_date` | Dates are ISO calendar dates with explicit `known`, `not_sure`, and `not_provided` states. System-defined policy dates belong to a versioned rule set; applicant-specific dates need evidence. |
| `PriorPolicyTransition` | `prior_committee_approval`, `prior_incentive_availed`, `effective_steps[]` (kind, answer, date, evidence) | Records the separate conditions used in the operative guideline's pipeline transition test. Missing any potentially decisive milestone is Unknown, not a pass/fail. |
| `AssetInvestment` | `asset_id`, `project_id`, `site_id`, `description`, `asset_category`, `status` (`planned`, `ordered`, `acquired`, `capitalized`, `in_service`), `amount` optional, `currency`, `valuation_basis`, `order_date`, `invoice_date`, `payment_date`, `capitalization_date`, `commissioning_date`, `is_new_or_additional`, `production_relationship`, `funding_type`, `evidence_ids[]` | Capture one record per relevant asset. Amounts and invoices are requested only for an opted-in assessment where a verified rule needs them. Planned spend is not treated as an acquired or qualifying asset. |
| `ExpansionCalculationInputs` | `baseline_fixed_asset_value` optional, `baseline_as_of`, `new_additional_capital` optional, `calculation_basis_id`, `evidence_ids[]`, `status` | The 25% rule is not calculated until the denominator/formula conflict is officially resolved. Preserve these inputs as evidence, not as an approved eligibility outcome. |

Keep Karnataka enterprise-classification inputs (investment in plant/machinery/equipment and possibly turnover if a State order requires it) separate from subsidy valuation inputs. VFA is a broader source-defined measure than the classification investment band. No automatic reuse of an asset total across these two calculations.

### 4.5 CGTMSE lender, facility, and borrower conditions

Only collect these fields after the user chooses the CGTMSE route. For discovery, do not request the exact facility value or account status.

| Record | Proposed fields | Semantics |
|---|---|---|
| `LenderIdentity` | `legal_name`, optional `institution_category`, `scheme` (`CGS-I`), `official_mli_match`, `mli_list_source_id`, `list_version_or_checked_at`, `match_evidence_id`, `agreement_status` | Exact institution identity and current CGS-I MLI lookup. A brand name or a generic “participating lender” answer is insufficient. If list freshness/agreement status is not established, retain Unknown. |
| `CreditFacility` | `facility_id`, `lender_id`, `status` (`prospective`, `sanctioned`, `existing`, `unknown`), `facility_type`, optional `sanctioned_amount`, `currency`, optional `outstanding_amount`, `sanction_date`, `guarantee_application_date`, `security_model`, optional `secured_amount`, optional `unsecured_amount`, `evidence_ids[]` | Amounts are requested only for the selected detailed check. Compare against the current MLI-category rule and aggregate exposure, not a single universal limit. |
| `BorrowerConditionFacts` | current MSE evidence, Udyam-number-present answer, activity classification, `account_status_at_material_date`, `npa_status`, `restructured_in_prior_year`, `sma2_in_prior_year`, `business_activity_continues`, relevant other guarantee/insurance coverage, evidence IDs | Collect only the conditions required for the selected facility assessment. Do not store PAN, Udyam registration number, bank account number, or full credit history in the profile. |
| `GuaranteeStage` | `stage` (`not_discussed`, `lender_assessing`, `application_lodged`, `accepted`, `rejected`, `unknown`), `stage_evidence_id`, `checked_at` | Separates possible route, lender lodgement, and CGTMSE acceptance. An applicant answer cannot imply a guarantee is active without lender/CGTMSE evidence. |

The available current CGTMSE scheme material contains MLI-category-specific limits and facility/account conditions. Catalogue rule data should retain the source version and exact category table used for each comparison. If that source is stale or no suitable current MLI listing is available, the MLI/facility decision is Unknown.

## 5. Proposed knowledge-base schema changes

The current JSON Schema already separates schemes, eligibility rules, benefits, activities, sources, and claim-level evidence. It validates references and fixed condition types. The proposed next version extends that structure rather than placing executable logic in JSON.

### 5.1 Version and compatibility

- Add a new `schema_version` and `catalog_version`; keep version 1 readable during migration.
- Use a versioned catalogue release with `release_id`, `created_at`, `effective_from`, `effective_to`, `review_state`, and change references.
- Keep current `verification_status` separate from a new `resolution_state`. Suggested resolution values: `active`, `blocked_conflict`, `draft`, `retired`. A claim may have source evidence but remain blocked from evaluation because official wording conflicts.
- Every rule/model/mapping points to immutable source-version IDs and precise locators. Updating a source creates a new revision; it does not overwrite what an earlier assessment used.

### 5.2 New or expanded catalogue collections

| Collection | Required contents |
|---|---|
| `classification_models` | `id`, jurisdiction/scheme, class labels, metric inputs, boundary operators, effective period, `resolution_state`, verification status, source/evidence references. Competing Karnataka models may be stored as blocked alternatives; no model wins by record order. |
| `activity_taxonomies` and `activities` | Activity-set ID/version, scheme, activity description, optional code system/code, inclusion/exclusion, explicit qualifiers/exceptions, applicable enterprise/site scope, effective period, source version/locator, verification and resolution states. |
| `location_mappings` | Mapping ID/version, jurisdiction, source table/version, effective period, canonical district/taluk identifiers, zone, aliases/spelling variants, and evidence. Never infer a missing zone from a nearby locality. |
| `pipeline_transition_models` | Policy version, milestone definitions, predicates, source locators, applicable dates, resolution state, and explicitly stated “all/any” requirements. |
| `source_versions` | Immutable publisher/title/URL, publication or update date, checked-at date, retrieved content hash or archived reference, relevant pages/sections, reviewer, status, and supersedes/superseded-by links. |
| `evidence` (claim evidence) | Add `source_version_id`, claim text, exact locator, verification result, reviewer, checked date, effective period, and explanation of scope/limitations. This remains government-source support for a catalogue claim, distinct from applicant evidence. |
| `eligibility_rules` | Add `resolution_state`, structured `conditions`, `minimum_evidence`, `applicability`, output reason codes, severity, effective dates, and references to activity/classification/location models. Keep existing unique rule IDs stable where the claim is unchanged. |

### 5.3 Typed rule format

Use a constrained rule AST validated by JSON Schema. Do not permit Python, SQL, arbitrary expressions, callbacks, or unrecognized operators in data. Initial operator families:

- `enum_equals` / `enum_in` with evidence requirements.
- `boolean_equals` with explicit handling of declared vs verified evidence.
- `numeric_range` with explicit lower/upper values and inclusivity.
- `date_before`, `date_after`, and `date_window` with explicit trigger field, boundary inclusivity, and effective period.
- `activity_membership` against a versioned inclusion/exclusion taxonomy, including qualifiers.
- `location_mapping` against a versioned taluk map.
- `evidence_present` for specific evidence types/claims.
- `all_of` / `any_of` composition with defined three-state semantics.

Every operator has a strict property schema, allowed comparisons, referenced-field validation, and source/evidence metadata. Unknown operator names fail catalogue loading. Conditional applicability is separate from the rule status: an explicitly non-applicable condition is omitted from the aggregate; unknown applicability produces Unknown.

### 5.4 Conflict representation

Represent the Karnataka classification conflict with separate candidate models, each connected to its own cited source statements and both marked `blocked_conflict`. Likewise, store the service-list wording and the absence of an MSE-specific positive list as an unresolved activity-scope record. The evaluator must not select a model by timestamp, specificity, array order, or an AI explanation. A future rule becomes active only after:

1. A relevant official clarification/order is inspected and recorded.
2. A reviewer resolves the conflict and records the rationale.
3. A product owner approves the intended user-visible treatment.
4. Tests establish effective dates and boundary behavior.

## 6. Proposed deterministic eligibility-engine architecture

### 6.1 Evaluation pipeline

1. **Load one immutable release.** Validate schema, unique IDs, all cross-references, effective periods, source-version links, and rule parameters. Fail closed on invalid catalogue data.
2. **Normalize input, not meaning.** Parse allowed enums, booleans, decimal money, and ISO dates. Preserve the difference between absent, unsure, explicit No, and malformed. Do not “clean up” a user answer into an eligibility fact.
3. **Resolve evidence.** For each fact, determine its declared/verified status, evidence age, scope, and whether it meets that rule's minimum evidence requirement. A claim-level official source is not applicant evidence.
4. **Check rule readiness.** `blocked_conflict`, unsupported, stale-without-current-version, or manual-review rules cannot return Satisfied. Return Unknown with a stable reason code and source reference.
5. **Evaluate a fixed operator.** Return a rule result with status, applicability, reason code, missing field IDs, evidence IDs, rule ID/version, and source-version IDs.
6. **Aggregate per scheme.** Preserve each check. Under current result semantics, any confirmed failing required condition makes the scheme “Not a match on known criteria”; otherwise any Unknown yields “More information needed”; only all required checks Satisfied yields “Potential match.” Clearly distinguish this preliminary assessment from government/lender approval.
7. **Compose explanations from result facts.** Use deterministic templates as the source of truth. An optional AI explanation receives only these fixed results and approved excerpts; validate that it preserves statuses and citations before display.
8. **Persist a reproducibility record.** Store profile snapshot/version, catalogue release, rule-set version, evaluator version, evaluation time, rule outputs, and evidence references. Do not overwrite prior assessments when sources update.

### 6.2 Three-state semantics

| Evidence condition | Rule outcome |
|---|---|
| Required fact is missing, Not sure, ambiguous, stale, or below the rule's minimum evidence grade | **Unknown** |
| A verified/accepted fact directly meets the source-backed condition | **Satisfied** |
| A verified/accepted fact directly contradicts the condition, or an explicit negative answer is accepted by that rule's declared evidence policy | **Not satisfied** |
| Rule/model is blocked by an unresolved official conflict or required source version is unavailable | **Unknown** |
| Conditional rule is explicitly not applicable | Excluded from aggregation and recorded as not applicable; do not manufacture a Satisfied result |
| Conditional-rule applicability cannot be determined | **Unknown** |

A positive answer without the evidence required by its rule never satisfies that rule. A self-report may count only when the rule explicitly accepts self-declaration; it cannot satisfy a rule that requires document or authoritative verification. A negative answer likewise produces Not satisfied only where the rule permits that evidence level. All other cases remain Unknown pending adequate evidence.

### 6.3 Discovery result contract

The discovery service returns a separate type, for example:

- `route_relevance`: `possible`, `not_surfaced`, or `needs_user_choice`.
- `why_suggested`: coarse signals only.
- `what_is_unresolved`: explicitly stated profile/rule gaps.
- `next_step`: inspect official information or choose detailed assessment.

It does not return the eligibility statuses, compute benefits, or reuse applicant-level “Satisfied” values from unrelated schemes. A user must explicitly begin a detailed assessment to trigger the more sensitive profile flow.

## 7. Evidence provenance and source-version management

### 7.1 Source and claim lifecycle

- Store source artifacts as immutable revisions. Record publisher, exact title, official URL, publication/update date when shown, checked-at date, effective date/period when established, document hash/archive pointer, reviewer, and precise page/section/clause.
- Record claim-level evidence separately from source records. One official source may support one part of a claim but not all conditions; each rule/activity/benefit claim needs its own locator and review note.
- Use verification statuses (`verified`, `needs_review`, `stale`, `withdrawn`) for source/claim review and `resolution_state` for whether a rule is permitted to run. These are different axes.
- On a new circular or revised document, create a new source version and rule version. Mark supersession; never rewrite the source version referenced by a previous result.
- A source URL being live is not proof that its content is current. Dynamic pages such as the CGTMSE MLI list need a checked-at date and freshness policy; if no authoritative update timestamp exists, make the lookup time explicit.
- Applicant evidence is stored separately from official scheme evidence and separately from the rule outcome. A verified source does not verify a user assertion.

### 7.2 Assessment trace

Each assessment record should be reproducible and include:

- assessment ID, time, discovery vs detailed-assessment type;
- profile snapshot ID and only the evidence needed for that assessment;
- knowledge-base/catalogue release and schema version;
- evaluator version and each rule version;
- per-rule status, applicability, reason code, missing inputs, evidence IDs, and source-version IDs;
- any explicit reviewer override, who made it, rationale, and expiry (overrides must not silently change the deterministic engine result).

## 8. Migration strategy

Migration is staged; no migration is performed by this design.

### Stage 0 — Freeze and baseline

- Preserve the current catalogue/schema as release v1 and record hashes.
- Run existing catalogue, engine, UI smoke, and regression tests before any implementation.
- Keep the suppressed IPR record suppressed and outside active discovery results.

### Stage 1 — Introduce v2 structures compatibly

- Add v2 schema definitions and a version-aware loader while continuing to read v1 records.
- Add applicant-profile adapters that can read old values but do not infer new structured records from them.
- Keep scheme discovery on its existing low-sensitivity inputs while the new assessment journey is developed separately.

### Stage 2 — Conservative profile migration

| Legacy value | Safe v2 mapping |
|---|---|
| `enterprise_size` plus `enterprise_size_verified` | Map to `udyam_classification` only when the class is an allowed Micro/Small/Medium value and the verification field is explicitly true. Otherwise preserve as an unverified legacy answer and leave verified class Unknown. Never map this value to `karnataka_policy_class`. |
| `activity` string | Preserve as a business-level discovery description. Do not infer a site, activity code, inclusion, or exclusion. |
| `industrial_activity` Boolean | Preserve the exact self-reported Yes/No/Not sure/Not provided state as a legacy answer. Do not create a matched activity record. A rule may use it only if its evidence policy explicitly accepts that declaration. |
| `zone_confirmed` | Preserve as historical user answer only. Do not derive a site, taluk, zone, or mapping version. `ZoneAssignment` remains Unknown until supported. |
| `investment_stage` | Map only to the same coarse declared stage. Do not infer asset value, investment dates, prior-policy milestones, or qualifying evidence. |
| `qualifying_new_assets` | Preserve as a self-reported legacy answer. Do not create asset schedule rows or treat Yes as evidence that specific assets qualify. |
| `guidelines_verified` | Preserve as a historical confirmation answer only. Never convert it to project dates or an evaluated timing result. |
| `participating_lender` | If Yes, map only to `lender_identified`; `official_mli_match`, agreement status, facility eligibility, and guarantee stage remain Unknown. |
| Legacy missing/null answers | Preserve Not provided vs Not sure where the original UI retained that distinction. If the stored record cannot distinguish them, record the ambiguity; do not invent one. |

Migration must be idempotent and preserve original records for audit. Do not silently overwrite legacy values with a new interpretation.

### Stage 3 — Catalogue migration and gated evaluation

- Preserve existing scheme IDs, source IDs, benefit terms, and claim evidence wherever the claim is unchanged.
- Create new immutable source revisions for the current inspected documents; do not overwrite old source metadata.
- Mark conflicting Karnataka classification/activity models blocked until official clarification and product-owner approval. Existing rules depending on Udyam `enterprise_size` cannot be reinterpreted as Karnataka incentive class.
- Add source-backed activity records only for verified facts, including exclusions and exact qualifiers. Unresolved positive activity scope remains Unknown; absence from the negative list is not an implicit inclusion.
- Replace CGTMSE's lender Boolean condition with separate MLI, facility, borrower/activity, security, and status conditions. Until each required field/evidence is available, return Unknown.
- Do not alter benefit rates, calculate subsidy values, or change historical catalogue verification statuses as part of data migration.

### Stage 4 — Shadow evaluation and rollout

- Evaluate v1 and v2 on a fixed set of synthetic and consented test profiles without changing user-visible results.
- Compare all per-rule states and explanations. Review any status change caused by changed evidence semantics.
- Enable detailed assessments by scheme only after the relevant official interpretations are resolved and domain/product review is signed off.
- Keep rollback to the last immutable catalogue release and evaluator version; retain historical assessment traces.

## 9. Test strategy

### 9.1 Unit and contract tests

| Area | Required cases |
|---|---|
| Tri-state and evidence | Satisfied only with adequate evidence; explicit accepted No -> Not satisfied; missing, Not sure, malformed, stale, or unsupported evidence -> Unknown; Not provided and Not sure remain distinguishable. |
| Classification | Udyam class cannot satisfy a Karnataka policy-class rule; no mapping exists while conflict is blocked; both candidate Karnataka models are preserved without order-dependent selection; values just below, exactly at, and just above each threshold are tested once an official rule is approved. |
| Activity | Manufacturing alone does not satisfy a Karnataka activity rule; exact verified inclusion/exclusion; unlisted activity -> Unknown; mixed activities evaluated individually; exceptions require their specific evidence; no code/text match is treated as implicit eligibility. |
| Location | Exact canonical taluk maps using the selected mapping version; missing/ambiguous taluk or expired mapping -> Unknown; city/district never implies zone; historical assessment remains stable after a new mapping version is published. |
| Milestones | Before/on/after each effective boundary; missing trigger dates; invalid date ordering; correct alternative trigger where no committee approval exists; each pipeline effective-step combination; source effective period changes. |
| Assets/expansion | Planned vs acquired/capitalized assets; new vs existing/additional; VFA and classification values remain separate; evidence missing -> Unknown; threshold boundary tests; conflicting 25% denominator models remain blocked/Unknown until clarified. |
| CGTMSE | Exact MLI identity match vs brand-only/missing/stale lookup; per-category cap boundaries; facility types; collateral-free and hybrid portions; aggregate borrower exposure; NPA and restructuring/SMA2 conditions; activity exclusions; Udyam registration requirement; prospective vs sanctioned vs lodged vs accepted state. |
| Source provenance | Rule references exact source version and locator; source supersession does not mutate prior assessments; stale/withdrawn sources cannot silently support an active current rule; every rule has claim-level evidence. |
| Schema/loader | Reject unknown rule operators, invalid numeric/date boundaries, duplicate IDs, missing field/source/mapping references, invalid effective periods, and executable expressions; accept only declared rule structures. |
| AI explanation contract | AI output cannot change status, missing-input list, or evidence references; unsupported claims/citations are rejected; generation failure returns deterministic template text and never changes the assessment. |

### 9.2 Integration and acceptance tests

- Discovery with only coarse activity/location signals surfaces conditional routes but never says eligible or requests detailed financial records.
- Selecting Karnataka opens only the required site/project questions and leaves classification/activity Unknown while the official conflict remains blocked.
- A user with multiple sites gets a separate activity and zone result per site.
- A legacy profile with verified Udyam Small remains Udyam Small but has Karnataka policy class Unknown; no activity, zone, asset, or date records are fabricated.
- A legacy `participating_lender=True` profile becomes lender identified but not verified MLI/facility eligible.
- A CGTMSE opportunity with no sanctioned facility is presented as a possible lender discussion, not as approved guarantee coverage.
- PMMY and ZED routes continue to evaluate against their own source-backed rules without inheriting Karnataka activity/classification conditions.
- Existing three-state eligibility regression tests, PMMY Tarun Plus, and suppressed IPR visibility tests continue to pass.
- A result can be replayed exactly from its profile snapshot, catalogue release, and evaluator version.

## 10. Official clarifications and approvals still required

### Official clarification before Karnataka rule activation

1. **Classification precedence:** Obtain the State enabling Government Order or Department clarification deciding how original policy Table 1 (printed p. 4), operative-guideline section 4.1 (p. 6), and section 5(o)-(p) (p. 13) interact for current Micro/Small capital-subsidy claims.
2. **Classification measurement:** Confirm the effective date, measurement basis, turnover/investment data source, class transition date, and inclusive/exclusive treatment at INR 1 crore and INR 10 crore. Do not substitute current Udyam evidence until the State confirms it controls the subsidy tier.
3. **Activity positive scope:** Clarify Micro/Small service eligibility given Annexure 4's “Except Micro and Small Enterprises” wording; clarify the positive manufacturing scope, mixed activities, and any controlling activity code/taxonomy. The 29 exclusions and their qualifiers remain separate explicit records.
4. **Expansion calculation:** Reconcile K1 Table 3's “25% of existing fixed assets” with K2 section 4.1's “25% of the fixed assets in the [expansion/diversification/modernization] program”; confirm the denominator and valuation date.
5. **Asset qualification and VFA:** Confirm eligible asset categories, exclusions, valuation treatment, prescribed certificate/form, and which evidence supports an applicant-level claim. Do not assume every asset in the broad VFA definition qualifies.
6. **Pipeline/operative dates:** Identify the relevant enabling Government Order and the exact date for the policy-period and pipeline tests; confirm how each of the five effective-step dates is evaluated in a case.

### CGTMSE source and assessment prerequisites

1. Confirm the official freshness/refresh process for the dynamic CGS-I MLI list and how an exact lender entity/current agreement is verified.
2. Recheck category-specific limits and facility rules against the latest official CGS-I document/circulars before activation; the inspected scheme document is updated 2026-04-01 and the MLI list page has no visible update date.
3. Confirm whether Scheme Navigator should stop at route discovery or support a detailed applicant/facility assessment. Guarantee lodgement and CGTMSE acceptance remain external decisions.

### Product-owner approval

- Approve the discovery language and the decision boundary between “potential route” and applicant-level assessment.
- Approve progressive collection of site, project, asset, and CGTMSE facility/account facts, with clear purpose, consent, retention, and deletion rules.
- Approve keeping unresolved Karnataka paths visible as conditional/Unknown versus suppressing them until official clarification. The engine must not resolve the conflict itself.
- Approve the source-review and two-person rule-release process, including who can activate a previously blocked rule.

## 11. Non-goals

- No implementation, profile migration, catalogue status change, source verification-status change, or application redesign is performed in this design task.
- No choice is made among the conflicting Karnataka thresholds or activity interpretations.
- No Karnataka subsidy amount or benefit estimate is calculated.
- No AI eligibility decision or autonomous source interpretation is introduced.
