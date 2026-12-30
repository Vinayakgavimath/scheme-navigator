# Official Scheme Verification Backlog

## Scope and guardrails

This backlog is based on `scheme_navigator/knowledge_base/catalog.json` (catalog version 1.0.0, source snapshot dated 2026-12-29), `scheme_navigator/knowledge_base/schema.json`, and the repository's data, architecture, QA, and release documentation. It covers the five schemes marked `active`. MSME Innovative IPR remains suppressed and is only mentioned in the stale-source note below.

The statuses shown are the statuses already present in the catalogue. This report does not verify claims or change any status. JSON Schema validation establishes data shape and reference integrity; it does not establish that a government claim is true, current, or applicable.

### Priority bands

| Priority | Manual-review order |
|---|---|
| P1 | Eligibility conditions that affect matching, including Karnataka investment, location, and guideline gates |
| P2 | Enterprise classification and its official definition/evidence |
| P3 | Eligible and excluded activities |
| P4 | Benefits, rates, thresholds, caps, calculation basis, and stacking |
| P5 | Application process, intake status, timing, and application route |
| P6 | Required documents and applicant checklists |

`Not recorded` means the catalogue has no exact locator/evidence for that field; this report does not infer a page, clause, or quotation.

## Existing official source register

The exact URLs below are the existing catalogue references. All source records have `reviewer: null`; dates and section labels are transcribed as stored, not independently checked here.

| Source ID | Publisher / title | Existing source status | Publication/update; checked | Existing section / source note |
|---|---|---|---|---|
| `SRC-PMMY-DFS` | Department of Financial Services, Ministry of Finance — PMMY scheme page | `verified` | 2026-02-05; checked 2026-12-26 | Relevant section not recorded. Source note says exact rule paragraphs are not captured. [Official URL](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) |
| `SRC-PMMY-PIB` | Press Information Bureau — PMMY press release dated 14 March 2026 | `verified` | 2026-03-14; checked 2026-12-26 | Relevant section not recorded. It is listed at scheme level, not as the source on an individual PMMY claim. [Official URL](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2240159&lang=2&reg=48) |
| `SRC-CGTMSE-SCHEME` | CGTMSE — Credit Guarantee Scheme for MSEs, updated 1 January 2025 | `needs_review` | 2025-01-01; checked 2026-12-26 | No relevant section recorded; later circular applicability requires review. [Official URL](https://www.cgtmse.in/Default/ViewFile/?id=1736356443701_CGTMSE+-+Scheme+Document+CGS+I_updated+as+on+Jan+01+2025.pdf&path=Page) |
| `SRC-CGTMSE-PROCESS` | CGTMSE — Credit Guarantee Coverage Process for MSEs | `needs_review` | Publication/update date not recorded; checked 2026-12-26 | No relevant section recorded; source note says document date and exact section are not recorded. [Official URL](https://www.cgtmse.in/Default/ViewFile/?id=1749476328671_Credit+Guarantee+Coverage+Process+for+MSEs.pdf&path=Page) |
| `SRC-ZED-FAQ` | Ministry of MSME — ZED Certification FAQs | `verified` | Publication/update date not recorded; checked 2026-12-26 | Questions 4, 5, 14, 21, and 24 are cited at source level. [Official URL](https://zed.msme.gov.in/faqs) |
| `SRC-ZED-SUBSIDY` | Ministry of MSME — Subsidy on Cost of Certification | `verified` | 2026-11-05; checked 2026-12-26 | Base subsidy, Additional Subsidy, and limited-purpose joining reward. [Official URL](https://zed.msme.gov.in/subsidy-on-cost-of-certification) |
| `SRC-ZED-CERT-PROCESS` | Ministry of MSME — ZED Certification Process | **`stale`** | 2022-04-27; checked 2026-12-26 | Certification Process items a-d. The source itself records the old update date. [Official URL](https://zed.msme.gov.in/certification-process) |
| `SRC-ZED-DOCUMENTS` | Ministry of MSME — ZED Documents and Guidelines index | `verified` | 2026-11-05; checked 2026-12-29 | Guidelines and certification manuals; the catalogue says this index links a guideline book, a 2024 addendum, and later user manuals. [Official URL](https://zed.msme.gov.in/documents) |
| `SRC-KA-OPERATIVE` | Government of Karnataka, Department of Industries and Commerce — Industrial Policy 2025-30 Operative Guidelines: Package of Incentives and Concessions | `needs_review` | 2026-04-10; checked 2026-12-26 | MSME capital-subsidy chapter, annexures, and forms; exact pages are not recorded. [Official URL](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) |
| `SRC-KA-POLICY` | Government of Karnataka, Department of Industries and Commerce — Karnataka Industrial Policy 2025-30 | `needs_review` | Publication/update date not recorded; checked 2026-12-26 | Policy-level framework and rates; exact pages are not recorded. [Official URL](https://investkarnataka.co.in/wp-content/uploads/2025/02/IndustrialPolicy2025_PrintPagesSingle_.pdf) |
| `SRC-UDYAM-CLASS` | Ministry of MSME — Udyam Registration: Important to Know | `needs_review` | Publication/update date not recorded; checked 2026-12-26 | Thresholds effective 2025-04-01; no applicant-specific classification evidence is stored. [Official URL](https://www.udyamregistration.gov.in/Important.aspx) |

## PMMY — Pradhan Mantri MUDRA Yojana

### Eligibility rules

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `PMMY-R001` — Applicant activity must be eligible and income-generating. | `needs_review` | `SRC-PMMY-DFS` — [PMMY scheme page](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) | Not recorded. | Find the current official wording supporting the income-generating condition; distinguish the general condition from sector/activity eligibility. Capture the precise paragraph and any exclusions. No claim-level quotation, excerpt, or explicit exclusion list is recorded. | P1 |
| `PMMY-R002` — If the requested amount exceeds ₹10 lakh, successful repayment of an earlier Tarun loan is required for Tarun Plus. | `needs_review` | `SRC-PMMY-DFS` — [PMMY scheme page](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) | “Tarun Plus category”; detailed paragraph not recorded. Rule effective-from is recorded as 2024-10-24, but effective-window evidence is not. | Verify the threshold, prior-Tarun repayment condition, whether “successful repayment” has additional requirements, present availability, and continuing effective date. Capture the exact official paragraph and its effective-date basis. | P1 |

### Benefits and financial limits

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `BEN-PMMY-BANDS` — Shishu up to ₹50,000; Kishor above ₹50,000 through ₹5 lakh; Tarun above ₹5 lakh through ₹10 lakh; Tarun Plus above ₹10 lakh through ₹20 lakh, subject to prior Tarun repayment. Lender pricing/sanction terms are excluded. | `needs_review` | `SRC-PMMY-DFS` — [PMMY scheme page](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) | Not recorded. | Verify each band and inclusive/exclusive boundary against the current official source. Confirm whether these are loan-category limits, current policy limits, or both; do not imply a grant or standardized rate. The record has no exact locator or claim excerpt; lender-specific pricing is explicitly unknown. | P4 |

### Eligible / excluded activities

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `ACT-PMMY-MANUFACTURING` — Manufacturing included. | `needs_review` | `SRC-PMMY-DFS` — [PMMY scheme page](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) | Not recorded. | Verify the official eligible-sector/activity wording and whether any manufacturing activities are excluded. No activity code, exact source passage, or exclusion list is stored. | P3 |
| `ACT-PMMY-TRADING` — Trading included. | `needs_review` | `SRC-PMMY-DFS` — [PMMY scheme page](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) | Not recorded. | Verify which kinds of trading qualify and whether there are activity, borrower, or facility exclusions. No exact source passage, activity code, or exclusion list is stored. | P3 |
| `ACT-PMMY-SERVICES` — Services included. | `needs_review` | `SRC-PMMY-DFS` — [PMMY scheme page](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) | Not recorded. | Verify the covered service activities and exclusions; record a source-defined activity taxonomy rather than treating all services as eligible. No exact source passage or activity code is stored. | P3 |
| `ACT-PMMY-AGRI-ALLIED` — “Eligible agriculture-allied activities” included. | `needs_review` | `SRC-PMMY-DFS` — [PMMY scheme page](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) | Not recorded. | Identify the exact included agriculture-allied activities and exclusions. The current label itself says the activity set is not enumerated; no codes or claim excerpt are stored. | P3 |

### Documents

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `DOC-PMMY-LENDER` — Lender-specific KYC, business, and financial documents; no universal checklist confirmed. | `needs_review` | `SRC-PMMY-DFS` — [PMMY scheme page](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) | Not recorded. | Confirm whether official PMMY guidance defines any common minimum documents, then distinguish those from each lender’s checklist. No itemized document list or exact source passage is recorded. | P6 |

### Application steps

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `STEP-PMMY-LENDER` — Apply through a participating bank, NBFC, or MFI; confirm its current channel and terms. | `needs_review` | `SRC-PMMY-DFS` — [PMMY scheme page](https://www.financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) | Not recorded. | Verify the currently authorized application channels and whether official online application routes exist. No direct application URL, channel-specific steps, or source locator is recorded. | P5 |

### Enterprise classification — scheme-level claim

`IN-CENTRAL-001.enterprise_classification` is `target_only`, has no enumerated values, and is currently `needs_review`. The scheme-level target describes micro enterprises, but no individual classification rule is encoded. Review `SRC-PMMY-DFS` and the scheme-level `SRC-PMMY-PIB` [release](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2240159&lang=2&reg=48) to determine whether “micro” is a target description or a formal eligibility gate. The source record has no section locator for this claim. **Priority: P2.**

## CGTMSE — Credit Guarantee Scheme for Micro and Small Enterprises

### Eligibility rules

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `CGTMSE-R001` — Borrower must be a Micro or Small Enterprise. | `needs_review` | `SRC-CGTMSE-SCHEME` — [2025 scheme document](https://www.cgtmse.in/Default/ViewFile/?id=1736356443701_CGTMSE+-+Scheme+Document+CGS+I_updated+as+on+Jan+01+2025.pdf&path=Page) | “Eligible borrower definition”; exact page not recorded. | Confirm current eligible-borrower definition, classification basis, and whether current Udyam classification is sufficient. Review post-2025 circulars and capture page/paragraph, effective date, and any borrower/facility qualifications. | P1; classification work P2 |
| `CGTMSE-R002` — Credit must use a participating Member Lending Institution and an eligible credit facility; current intake field is only a proxy. | `needs_review` | `SRC-CGTMSE-PROCESS` — [Credit Guarantee Coverage Process for MSEs](https://www.cgtmse.in/Default/ViewFile/?id=1749476328671_Credit+Guarantee+Coverage+Process+for+MSEs.pdf&path=Page) | Not recorded. | Confirm the borrower/lender roles, eligible facility conditions, and current MLI verification route. Identify the exact process section and document date. The current record does not verify live MLI status or an individual facility. | P1 |

### Benefits and financial limits

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `BEN-CGTMSE-GUARANTEE` — Guarantee cover for eligible credit facilities; no universal maximum is represented. Current cap, coverage percentage, fees, and facility-specific conditions are unknown. | `needs_review` | `SRC-CGTMSE-SCHEME` — [2025 scheme document](https://www.cgtmse.in/Default/ViewFile/?id=1736356443701_CGTMSE+-+Scheme+Document+CGS+I_updated+as+on+Jan+01+2025.pdf&path=Page) | Not recorded. | Review the 2025 scheme document and all later applicable circulars for current caps, coverage rates, fees, facility categories, tenure, exclusions, and effective dates. Capture applicable clauses and distinguish guarantee cover from a grant or direct loan. | P4 |

### Eligible / excluded activities

No activity records are attached to `IN-CENTRAL-002`; `activity_scope_status` is `not_enumerated`. Do not infer either universal inclusion or exclusion from the MSE borrower label. Review the current scheme document for activity/facility exclusions and add sourced records only if the official material defines them. **Priority: P3.**

### Documents

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `DOC-CGTMSE-LENDER` — Lender-specific loan application documents; no universal borrower checklist confirmed. | `needs_review` | `SRC-CGTMSE-PROCESS` — [Credit Guarantee Coverage Process for MSEs](https://www.cgtmse.in/Default/ViewFile/?id=1749476328671_Credit+Guarantee+Coverage+Process+for+MSEs.pdf&path=Page) | Not recorded. | Establish whether CGTMSE publishes borrower-facing required documents, then separate lender underwriting documents from guarantee-submission documents. The current record has no itemized list or exact section. | P6 |

### Application steps

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `STEP-CGTMSE-BORROWER` — Applicant approaches a CGTMSE Member Lending Institution for eligible credit. | `needs_review` | `SRC-CGTMSE-PROCESS` — [Credit Guarantee Coverage Process for MSEs](https://www.cgtmse.in/Default/ViewFile/?id=1749476328671_Credit+Guarantee+Coverage+Process+for+MSEs.pdf&path=Page) | Not recorded. | Verify current borrower entry point and how to identify an MLI. No source section, checked MLI directory, or borrower application endpoint is recorded. | P5 |
| `STEP-CGTMSE-LENDER` — Lender sanctions credit and decides whether to lodge a guarantee application. | `needs_review` | `SRC-CGTMSE-PROCESS` — [Credit Guarantee Coverage Process for MSEs](https://www.cgtmse.in/Default/ViewFile/?id=1749476328671_Credit+Guarantee+Coverage+Process+for+MSEs.pdf&path=Page) | Not recorded. | Confirm the lender’s role, guarantee lodgement sequence, applicable time limits, and facility conditions from the current process document. The document date and exact section are missing. | P5 |

### Enterprise classification — scheme-level claim

`IN-CENTRAL-002.enterprise_classification` says Micro and Small are required, currently `needs_review`. Verify the official MSE definition, current thresholds, the applicable measurement basis, and any eligibility-specific treatment in the current scheme and circulars. The scheme's source list does not include `SRC-UDYAM-CLASS`; no separate Udyam classification evidence is linked to this scheme-level field. **Priority: P2.**

## MSME Sustainable (ZED) Certification

### Eligibility rules

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `ZED-R001` — Applicant is a manufacturing business. | `verified` | `SRC-ZED-FAQ` — [ZED FAQs](https://zed.msme.gov.in/faqs) | FAQ question 4: “Who can apply?” | Confirm the current guideline/manual still limits the scheme to manufacturing MSMEs and determine whether any manufacturing sub-sectors or enterprise conditions are excluded. Record the current governing document/version; the FAQ has no publication/update date in the catalogue. | P1 |
| `ZED-R002` — Valid Udyam registration is required. | `verified` | `SRC-ZED-FAQ` — [ZED FAQs](https://zed.msme.gov.in/faqs) | FAQ question 4: “Who can apply?” | Confirm present Udyam validation and any exceptions or status requirements in current guidelines. Link the relevant current guideline/manual passage and date; the FAQ publication date is not recorded. | P1; classification work P2 |

### Benefits and financial limits

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `BEN-ZED-BASE` — Certification-cost subsidy: Micro 80%, Small 60%, Medium 50%. | `verified` | `SRC-ZED-SUBSIDY` — [Subsidy on Cost of Certification](https://zed.msme.gov.in/subsidy-on-cost-of-certification) | “Subsidy on Cost of Certification; base subsidy structure.” | Confirm current rates, cost basis, certification-level costs/caps, and whether the listed percentages apply across all levels and applicant cases. Capture current manual/guideline support and any conditions not in the page summary. | P4 |
| `BEN-ZED-ADDITIONAL` — Page describes 100% support for women-owned MSMEs and additional support for specified categories, locations, and programme memberships (recorded as 10% and 5% terms). | `needs_review` | `SRC-ZED-SUBSIDY` — [Subsidy on Cost of Certification](https://zed.msme.gov.in/subsidy-on-cost-of-certification) | “Additional Subsidy” section. | Verify each category's exact eligibility and rate basis, ownership/location definitions, documentary proof, combinations/stacking with base subsidy, caps, and current applicability. Current terms do not encode these conditions. | P4 |
| `BEN-ZED-JOINING-REWARD` — One-time joining reward up to ₹10,000 for a stated limited purpose, valid for one year after taking the ZED Pledge. | `needs_review` | `SRC-ZED-SUBSIDY` — [Subsidy on Cost of Certification](https://zed.msme.gov.in/subsidy-on-cost-of-certification) | “Limited-purpose joining reward” section. | Verify the exact eligible use, application/claim timing, one-year start/end rule, supporting proof, current availability, and whether it is separate from or affects other benefits. No rule-level effective period is recorded. | P4 |

### Eligible / excluded activities

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `ACT-ZED-MANUFACTURING` — Manufacturing sector included. | `verified` | `SRC-ZED-FAQ` — [ZED FAQs](https://zed.msme.gov.in/faqs) | FAQ questions 4, 14, and 21. | Confirm the inclusion against the current guidelines and check for excluded manufacturing categories or limitations. The FAQ source record has no publication/update date. | P3 |
| `ACT-ZED-SERVICES` — Service sector excluded from the current scheme; FAQ says a service-sector model is in progress. | `verified` | `SRC-ZED-FAQ` — [ZED FAQs](https://zed.msme.gov.in/faqs) | FAQ question 21. | Reconfirm that the service-sector model has not since launched and that current scheme documents still exclude services. Check the current portal/manual and record its effective status. | P3 |

### Documents

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `DOC-ZED-UDYAM` — Udyam registration number and associated mobile number for portal validation before taking the ZED Pledge. | `verified` | `SRC-ZED-FAQ` — [ZED FAQs](https://zed.msme.gov.in/faqs) | FAQ question 5: “How to apply?” | Confirm the live portal still requires these exact details and whether other prerequisites or consent steps are required. The FAQ date is not recorded. | P6 |
| `DOC-ZED-UNDERTAKING` — MSME Undertaking required for each MSME. | `needs_review` | `SRC-ZED-CERT-PROCESS` — [ZED Certification Process](https://zed.msme.gov.in/certification-process) | Certification Process item b. | Because this source is stale, confirm the requirement and current form/version against current guidelines and the documents index. Capture the current clause and form URL. | P6 |

### Application steps

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `STEP-ZED-REGISTRATION` — Use the official portal and validate Udyam number and associated mobile. | `verified` | `SRC-ZED-FAQ` — [ZED FAQs](https://zed.msme.gov.in/faqs) | FAQ question 5: “How to apply?” Step URL recorded: [ZED portal](https://zed.msme.gov.in/). | Confirm the current live flow and whether the portal has changed authentication, registration, or prerequisites. FAQ date is not recorded. | P5 |
| `STEP-ZED-PLEDGE` — Read and take the ZED Pledge. | `verified` | `SRC-ZED-FAQ` — [ZED FAQs](https://zed.msme.gov.in/faqs) | FAQ question 5: “How to apply?” Step URL recorded: [ZED portal](https://zed.msme.gov.in/). | Confirm the current pledge screen, sequence, and any new prerequisites against the live official portal/manual. FAQ date is not recorded. | P5 |
| `STEP-ZED-CERTIFICATION` — Apply online for a certification level; assessment agencies issue the certificate based on their findings. | `needs_review` | `SRC-ZED-CERT-PROCESS` — [ZED Certification Process](https://zed.msme.gov.in/certification-process) | Certification Process items a-d. Step URL recorded: [ZED portal](https://zed.msme.gov.in/). | This source is stale. Confirm current levels, application and assessment sequence, agency role, fees, and timing against current guidelines/manuals. Capture the current governing clauses; do not rely on the 2022 process page alone. | P5 |

### Enterprise classification — scheme-level claim

`IN-CENTRAL-003.enterprise_classification` is `benefit_tier` for Micro, Small, and Medium and is currently marked `verified`. This is the catalogue's existing status, not a new verification by this review. Confirm the current classification thresholds and how the applicant's current Udyam category maps to subsidy tiers. The underlying source set is `SRC-ZED-FAQ` and `SRC-ZED-SUBSIDY`; exact classification-threshold evidence is not recorded on this scheme-level field. **Priority: P2.**

## Karnataka Industrial Policy 2025-30 — Micro Enterprise Capital Subsidy

### Eligibility rules

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `KA-MICRO-R001` — Enterprise classification must be Micro. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “MSME capital subsidy chapter”; exact page/paragraph not recorded. | Verify the policy's Micro definition, classification date/basis, Udyam evidence, and any special transition or investment/turnover rule. Link the applicable official Udyam threshold source and exact policy clause. | P1; classification work P2 |
| `KA-MICRO-R002` — Unit is located in Karnataka. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “MSME capital subsidy chapter”; exact page/paragraph not recorded. | Confirm the policy's location/jurisdiction condition and what address establishes the unit location. Capture the clause and any unit-registration requirements. | P1 |
| `KA-MICRO-R003` — Industrial activity must be eligible and not excluded. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “Activity exclusions and eligibility”; exact page/annexure not recorded. | Extract the positive eligible-activity scope and every applicable negative list/annexure. Map the policy's categories to a reviewed taxonomy without assuming that manufacturing alone qualifies. No activity catalogue is present. | P1; activity inventory P3 |
| `KA-MICRO-R004` — Exact official taluk-to-policy-zone classification must be confirmed. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “Taluk/zone classification”; exact page/table not recorded. | Locate the current official taluk/zone table, verify effective period and boundary changes, and define the unit-address evidence required. No mapping table or taluk-level source record is present. | P1 |
| `KA-MICRO-R005` — Qualifying new fixed-asset investment or eligible additional investment is required; “existing operations only” and “no investment planned” are fallback failures. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “Eligible investment and fixed assets”; exact page/form not recorded. | Verify eligible asset classes, exclusions, new-unit and expansion rules, valuation basis, evidence, and applicable dates. Determine whether the categorical fallback is supported exactly as encoded. No asset schedule, clause, or investment-date evidence is recorded. | P1 |
| `KA-MICRO-R006` — Investment timing and operative guideline conditions must be verified. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “Investment timing/operative conditions”; exact page/paragraph not recorded. | Establish the policy period, eligible commencement/production/investment windows, transition provisions, claim deadline, and subsequent amendments. The profile stores a confirmation flag, not an actual investment date; no effective dates are recorded on this rule. | P1 |

### Benefits and financial limits

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `BEN-KA-MICRO-ZONE-RATES` — Workbook-migrated rates: Zone 1 general 30% VFA, cap ₹30 lakh; Zone 2 general 25%, cap ₹25 lakh; Zone 3 general 10%, cap ₹10 lakh; Zone 1 special category 35%, cap ₹35 lakh; Zone 2 special category 30%, cap ₹30 lakh; Zone 3 special category 15%, cap ₹15 lakh. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf); scheme also lists `SRC-KA-POLICY` — [Industrial Policy 2025-30](https://investkarnataka.co.in/wp-content/uploads/2025/02/IndustrialPolicy2025_PrintPagesSingle_.pdf) | Benefit locator not recorded. | Verify every rate and cap against the operative clause and policy; define VFA precisely; confirm the special-category definition, category proof, zone mapping, eligible asset base, ceiling interactions, payment schedule, and effective period. Current values were migrated from the workbook and are not clause-mapped. Do not calculate an applicant amount until resolved. | P4 |

### Eligible / excluded activities

No `activity` records are attached to `KA-STATE-001`; scheme `activity_scope_status` is `not_enumerated`. `KA-MICRO-R003` is a general eligibility gate, not a positive activity list. Extract the exact included categories and excluded activities from the official guidelines and annexures before matching. **Priority: P3** (the general gate remains P1).

### Documents

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `DOC-KA-COMMON-FORMS` — Common application forms and supporting schedules; requirement status is `unknown`. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | Not recorded. | Extract the current official applicant checklist, required form versions, unit/asset/classification proofs, financial statements, deadlines, and any category-specific documents. No itemized checklist or form links are recorded. | P6 |

### Application steps

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `STEP-KA-DIC` — Confirm the current Department of Industries and Commerce / District Industries Centre route and checklist before applying. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | Not recorded. | Determine the current responsible office, submission portal or physical route, sequence, application window, acknowledgement, inspection, sanction, and claim process. The step has no URL or exact source section; the record deliberately does not assert a confirmed route. | P5 |

### Enterprise classification — scheme-level claim

`KA-STATE-001.enterprise_classification` requires Micro and is currently `needs_review`. The note says classification application is not fully extracted. Reconcile operative-policy classification with current Udyam thresholds and source evidence in `SRC-KA-OPERATIVE`, `SRC-KA-POLICY`, and `SRC-UDYAM-CLASS` [Udyam reference](https://www.udyamregistration.gov.in/Important.aspx). No exact clause/page or classification effective-date mapping is recorded. **Priority: P2.**

## Karnataka Industrial Policy 2025-30 — Small Enterprise Capital Subsidy

### Eligibility rules

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `KA-SMALL-R001` — Enterprise classification must be Small. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “MSME capital subsidy chapter”; exact page/paragraph not recorded. | Verify the policy's Small definition, classification date/basis, Udyam evidence, and any transition or investment/turnover rule. Link the applicable official Udyam threshold source and exact policy clause. | P1; classification work P2 |
| `KA-SMALL-R002` — Unit is located in Karnataka. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “MSME capital subsidy chapter”; exact page/paragraph not recorded. | Confirm the policy's location/jurisdiction condition and what address establishes the unit location. Capture the clause and any unit-registration requirements. | P1 |
| `KA-SMALL-R003` — Industrial activity must be eligible and not excluded. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “Activity exclusions and eligibility”; exact page/annexure not recorded. | Extract the positive eligible-activity scope and every applicable negative list/annexure. Map the policy's categories to a reviewed taxonomy without assuming that manufacturing alone qualifies. No activity catalogue is present. | P1; activity inventory P3 |
| `KA-SMALL-R004` — Exact official taluk-to-policy-zone classification must be confirmed. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “Taluk/zone classification”; exact page/table not recorded. | Locate the current official taluk/zone table, verify effective period and boundary changes, and define the unit-address evidence required. No mapping table or taluk-level source record is present. | P1 |
| `KA-SMALL-R005` — Qualifying new fixed-asset investment or eligible additional investment is required; “existing operations only” and “no investment planned” are fallback failures. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “Eligible investment and fixed assets”; exact page/form not recorded. | Verify eligible asset classes, exclusions, new-unit and expansion rules, valuation basis, evidence, and applicable dates. Determine whether the categorical fallback is supported exactly as encoded. No asset schedule, clause, or investment-date evidence is recorded. | P1 |
| `KA-SMALL-R006` — Investment timing and operative guideline conditions must be verified. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | “Investment timing/operative conditions”; exact page/paragraph not recorded. | Establish the policy period, eligible commencement/production/investment windows, transition provisions, claim deadline, and subsequent amendments. The profile stores a confirmation flag, not an actual investment date; no effective dates are recorded on this rule. | P1 |

### Benefits and financial limits

| Record / current claim | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `BEN-KA-SMALL-ZONE-RATES` — Workbook-migrated rates: Zone 1 general 25% VFA, cap ₹2 crore; Zone 2 general 20%, cap ₹1.5 crore; Zone 3 general 10%, cap ₹50 lakh; Zone 1 special category 30%, cap ₹2.25 crore; Zone 2 special category 25%, cap ₹1.75 crore; Zone 3 special category 15%, cap ₹75 lakh. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf); scheme also lists `SRC-KA-POLICY` — [Industrial Policy 2025-30](https://investkarnataka.co.in/wp-content/uploads/2025/02/IndustrialPolicy2025_PrintPagesSingle_.pdf) | Benefit locator not recorded. | Verify every rate and cap against the operative clause and policy; define VFA precisely; confirm the special-category definition, category proof, zone mapping, eligible asset base, ceiling interactions, payment schedule, and effective period. Current values were migrated from the workbook and are not clause-mapped. Do not calculate an applicant amount until resolved. | P4 |

### Eligible / excluded activities

No `activity` records are attached to `KA-STATE-002`; scheme `activity_scope_status` is `not_enumerated`. `KA-SMALL-R003` is a general eligibility gate, not a positive activity list. Extract the exact included categories and excluded activities from the official guidelines and annexures before matching. **Priority: P3** (the general gate remains P1).

### Documents

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `DOC-KA-COMMON-FORMS-SMALL` — Common application forms and supporting schedules; requirement status is `unknown`. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | Not recorded. | Extract the current official applicant checklist, required form versions, unit/asset/classification proofs, financial statements, deadlines, and any category-specific documents. No itemized checklist or form links are recorded. | P6 |

### Application steps

| Record / current information | Current status | Existing source reference and exact URL | Locator recorded | What to verify; missing evidence | Priority |
|---|---|---|---|---|---|
| `STEP-KA-DIC-SMALL` — Confirm the current Department of Industries and Commerce / District Industries Centre route and checklist before applying. | `needs_review` | `SRC-KA-OPERATIVE` — [Operative Guidelines](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) | Not recorded. | Determine the current responsible office, submission portal or physical route, sequence, application window, acknowledgement, inspection, sanction, and claim process. The step has no URL or exact source section; the record deliberately does not assert a confirmed route. | P5 |

### Enterprise classification — scheme-level claim

`KA-STATE-002.enterprise_classification` requires Small and is currently `needs_review`. The note says classification application is not fully extracted. Reconcile operative-policy classification with current Udyam thresholds and source evidence in `SRC-KA-OPERATIVE`, `SRC-KA-POLICY`, and `SRC-UDYAM-CLASS` [Udyam reference](https://www.udyamregistration.gov.in/Important.aspx). No exact clause/page or classification effective-date mapping is recorded. **Priority: P2.**

## Stale sources and dependencies

1. **`SRC-ZED-CERT-PROCESS` — stale (2022-04-27).** Its exact URL is [ZED Certification Process](https://zed.msme.gov.in/certification-process). Active records directly referencing it are `DOC-ZED-UNDERTAKING` and `STEP-ZED-CERTIFICATION`. Both remain `needs_review`; confirm them against the current guidelines/manuals and documents index before relying on them.
2. **`SRC-IPR-FAQ` — stale (described in the source note as an older, 2022-era FAQ; exact publication date is not recorded).** It is referenced by `DOC-IPR-LIKELY` for **suppressed** MSME Innovative IPR only. It is not a source dependency for any of the five active schemes and is not included in their backlog. IPR remains suppressed; this report makes no assessment or status change to it.

## Cross-cutting evidence gaps and review sequence

1. Review P1 matching rules first, especially all six Karnataka gates per pathway and the two CGTMSE conditions. Capture the exact controlling clause, page/table/annexure, effective date, and a claim-level quotation or excerpt.
2. Review enterprise-classification claims next. The ZED scheme-level field is already marked `verified`, but no new validation was done here; Karnataka Micro/Small classification remains `needs_review`, and PMMY's micro-enterprise target is not currently encoded as a classification gate.
3. Extract activity inclusions and exclusions. Karnataka has no activity records despite an eligibility gate; PMMY activity records are broad labels without codes or exclusions; ZED's manufacturing/service distinction depends on an FAQ without a recorded publication date.
4. Verify benefit terms only after rules, categories, and zones are confirmed. The Karnataka rates are workbook-migrated and have no exact benefit locator; the CGTMSE record intentionally does not state current numeric limits.
5. Confirm live application route, timing, and forms; add dates only when supported by current official documents.
6. Complete document checklists last, separating scheme-wide requirements from lender-specific or applicant-category requirements.

### Claim-level evidence coverage

The catalogue has a separate `evidence` record for each eligibility rule, but the inspected evidence collection does not contain separate claim-level evidence records for benefits, activities, documents, or application steps. Those records do carry their own `source_id`, `source_locator`, and verification status; the missing separate claim evidence means their source support is not independently captured in the evidence collection. Most source records also have no named reviewer, and several have no publication/update date. Resolve these gaps during manual review; do not treat a valid schema or an existing source URL as proof of the claim.
