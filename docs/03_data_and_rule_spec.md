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

## Scheme rules encoded in the MVP
### PMMY
- Check whether the activity is an eligible income-generating activity.
- If the requested amount is above ₹10 lakh, require confirmation of successful repayment of an earlier Tarun loan for Tarun Plus.
- Do not imply that a match means sanction. Lender underwriting and terms remain external.

### CGTMSE
- Enterprise must be Micro or Small.
- Credit must be through a participating Member Lending Institution and facility must qualify.
- The MVP uses lender identification as a proxy intake check only. It does not verify the live member list or facility eligibility.

### ZED
- Manufacturing must be true.
- Udyam registration must be true.
- Do not describe certification subsidy as machinery purchase support.

### Karnataka capital subsidy
- Separate micro and small pathways.
- Require Karnataka location, enterprise class, eligible industrial activity, exact taluk/zone confirmation, qualifying new fixed assets and verified operative guideline conditions.
- No subsidy amount calculation in this MVP.
- Policy headline rates in the source workbook are not sufficient for an individual estimate.

## Data governance
The versioned `scheme_navigator/knowledge_base/catalog.json` is the runtime source of truth and is validated by `scheme_navigator/knowledge_base/schema.json`. Authorities, profile inputs, schemes, eligibility rules, benefits, activities, documents, application steps, sources and claim-level evidence are separate record collections linked by stable IDs.

Every eligibility rule has its own source and evidence record; a scheme's general source list does not establish support for each condition. Keep uncertain or missing facts explicit through verification status, effective dates, source locators, cautions and missing-information fields. Schema validation checks structure and references only, not whether a claim is current or officially supported.

The original research workbooks are retained as research inputs; they are not read by the runtime. Changes to the JSON knowledge base must be reviewed and covered by catalogue validation and eligibility regression tests.

## Refresh policy
- Recheck scheme intake status and official links at least monthly for any scheme shown as currently actionable.
- Recheck immediately when a government notification or policy amendment is published.
- Mark stale or uncertain schemes as Research only and suppress them from live matching.
- Never silently update rules. Record old and new values and rerun regression tests.
