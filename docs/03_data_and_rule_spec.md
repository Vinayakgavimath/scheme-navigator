# Data and rule specification

## Business profile fields
| Field | Type | Allowed values / notes |
|---|---|---|
| activity | string | User-described business activity; later map to NIC/activity taxonomy |
| enterprise_size | enum | Micro, Small, Medium, Unknown; only an exact classification verified against the current Udyam record is confirmed |
| enterprise_size_verified | tri-state | Whether the selected classification was verified against the current Udyam record |
| udyam | tri-state | true, false, null |
| manufacturing | tri-state | true, false, null |
| income_generating | tri-state | true, false, null |
| state | string | State name; exact district/taluk required for Karnataka rules |
| loan_amount_lakh | number | Optional; must be non-negative |
| prior_tarun_repaid | tri-state | Required to evaluate Tarun Plus when loan exceeds ₹10 lakh |
| participating_lender | tri-state | Lender participation and facility still require external confirmation |
| industrial_activity | tri-state | Must be checked against operative policy and exclusions; manufacturing status alone is not evidence |
| investment_stage | enum | New, expansion/modernisation, existing only, none, unknown; does not establish asset eligibility |
| qualifying_new_assets | tri-state | Missing asset evidence is Unknown; asset eligibility requires rule-level verification |
| zone_confirmed | tri-state | Exact taluk-to-zone mapping must be official; never infer a zone from location text |
| guidelines_verified | tri-state | Current operative guidelines and timing checked; no investment date is inferred |

For tri-state answers, `true` and `false` represent explicit Yes and No; `null` represents Not sure; an omitted field represents Not provided. Both unknown forms remain visible as Unknown, with their input provenance shown separately.

## Common answer and evidence contract
The validated applicant profile in `scheme_navigator/knowledge_base/profile.schema.json` has a `contract_version`, an `answers` mapping, and an `evidence` collection. The evaluator checks provided values against the active catalogue's `profile_inputs` data types. Each answer records:

- `value`: a typed scalar or `null`.
- `answer_state`: `provided`, `not_sure`, or `not_provided`; a negative Boolean is an explicit `false`.
- `assertion_kind`: `self_reported`, `document_checked`, `authoritative_lookup`, or `system_derived`.
- `verification_status`: `unverified`, `verified`, `stale`, or `rejected`.
- `evidence_ids`, with optional observation/effective dates and a rule/mapping reference for derived answers.

Evidence records identify their origin (`user_provided`, `official_lookup`, or `system_derived`), verification status, evidence type, and an optional traceable reference. Self-reported values cannot be marked verified. Authoritative-lookup and checked-document answers require linked evidence of the matching origin and verification status. Only a verified record can support those assertion kinds as verified; stale, rejected, or otherwise unverified evidence remains representable and evaluates as Unknown. These records do not alter any scheme rule's existing acceptance of legacy self-reported inputs.

The evaluator retains its `evaluate(profile)` interface for legacy flat mappings and also accepts this contract. Its result keeps the existing scheme status, check labels, and details, and adds rule-ID-based condition records containing three-state status, applicability, input provenance, linked applicant evidence, missing information, and the rule's source ID/URL/locator. Catalogue source evidence and applicant evidence remain separate. No profile is persisted by the current application.

Contract version 1.1 adds optional `entities` collections for business facts, sites and activities, projects and milestones/assets, lenders, and credit facilities. Each entity fact uses the same answer-state and provenance structure. Entity IDs and parent references are validated. These structured records are informational in the current evaluator; they do not activate unreviewed rules or create system-derived eligibility evidence.

## Current rule behavior
### PMMY
- Tarun Plus prior repayment is conditional on a requested loan above ₹10 lakh.
- The typed Tarun Plus upper-bound check is ₹20 lakh inclusive; an amount above it is Not satisfied on that encoded limit. The record remains `needs_review` because its exact source locator is not recorded.
- PMMY activity eligibility is `manual_review` and therefore Unknown. A free-text description or self-reported “income-generating” Boolean cannot establish the official purpose boundary.
- Do not imply that a match means sanction. Lender underwriting and terms remain external.

### CGTMSE
- Enterprise must be Micro or Small.
- The verified Udyam classification check remains distinct from Karnataka policy classification.
- The combined MLI/facility rule is `manual_review`; a lender name or self-reported MLI-list check does not satisfy it.
- MLI identity/category/current arrangement, facility eligibility, guarantee limits/exposure, security treatment, borrower/account conditions, lodgement and acceptance are explicitly shown as not evaluated. No MLI API or current-list lookup is configured.

### ZED
- Manufacturing must be true.
- Udyam registration must be true.
- The conditions may be satisfied from a user declaration, but the result records the input as self-reported and unverified by Scheme Navigator. The UI separately records a reported official-portal check and certification stage; it performs no lookup and does not infer certification completion.
- Do not describe certification subsidy as machinery purchase support.

### Karnataka capital subsidy
- Keep separate Micro and Small routes discoverable.
- Karnataka state location is checked from the reported state. Policy classification, eligible activity, taluk/zone mapping, qualifying investment/assets, and timing are `manual_review` and remain Unknown regardless of Udyam classification, manufacturing, user confirmation or structured site/project records.
- Site activities, location, project type, dates and asset status are collected only after the user selects a Karnataka route. They are not matched against an invented activity map or zone table.
- Asset amounts and disputed expansion calculations are not collected/calculated in the current form.
- No subsidy amount calculation in this MVP.
- Policy benefit amounts/rates with unresolved catalogue status are not displayed as confirmed estimates.

## Discovery, details, and assessment boundaries
`scheme_navigator/discovery.py` uses broad support-need signals to shortlist routes. Its output contains only route relevance, why it was suggested, unresolved information, and a next step. It has no eligibility status and does not expose a benefit estimate. `scheme_navigator/assessment.py` requires an explicitly selected active scheme before the existing evaluator is called.

The UI shows claim/source verification status for benefits, activity records, documents, application steps, and official sources. Unverified benefit details are identified as research records or withheld; discovery does not display benefit amounts. Suppressed IPR is excluded from discovery, details, and assessment.

## Release and assessment record semantics
The runtime catalogue remains `scheme_navigator/knowledge_base/catalog.json`. Immutable releases are stored separately and hash-checked; `v1.0.0` is preserved, `v1.1.0` records the first conservative blocked-rule set, and `v1.2.0` adds the PMMY upper-bound operator and rule. Source records and claim verification statuses were not upgraded as part of these structural/rule-gating changes.

`scheme_navigator/assessment_record.py` exports only profile fields referenced by the selected scheme's rules and their linked evidence. It records release and schema hashes, evaluator version, source fingerprints, condition outcomes and a record hash. The user must explicitly download the record. Replay fails closed when the release, evaluator, or record fingerprint is incompatible. There is no background/server persistence.

## Data governance
The versioned `scheme_navigator/knowledge_base/catalog.json` is the runtime source of truth and is validated by `scheme_navigator/knowledge_base/schema.json`. Authorities, profile inputs, schemes, eligibility rules, benefits, activities, documents, application steps, sources and claim-level evidence are separate record collections linked by stable IDs. The independent profile and assessment-record schemas validate applicant facts and exported traces.

Every eligibility rule has its own source and evidence record; a scheme's general source list does not establish support for each condition. Keep uncertain or missing facts explicit through verification status, effective dates, source locators, cautions and missing-information fields. Schema validation checks structure and references only, not whether a claim is current or officially supported.

The original research workbooks are retained as research inputs; they are not read by the runtime. Changes to the JSON knowledge base must be reviewed, emitted as a new immutable release rather than overwriting an earlier snapshot, and covered by catalogue validation and eligibility regression tests.

## Refresh policy
- Recheck scheme intake status and official links at least monthly for any scheme shown as currently actionable.
- Recheck immediately when a government notification or policy amendment is published.
- Mark stale or uncertain schemes as Research only and suppress them from live matching.
- Never silently update rules. Record old and new values and rerun regression tests.
