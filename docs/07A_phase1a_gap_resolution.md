# Phase 1A: Eligibility Gap Resolution

**Review date:** 2026-12-29  
**Scope:** Highest-risk eligibility gaps for Karnataka Micro/Small capital subsidy and CGTMSE. This report is based on the Phase 1 report, the official verification backlog, read-only catalogue/schema inspection, and direct inspection of the official sources below.  
**Change boundary:** Report only. No runtime catalogue, schema, profile, engine, application, or verification status was changed. The Phase 1 statuses remain analyst findings as recorded in `07_phase1_eligibility_verification.md`.

## Executive findings

1. **Karnataka classification is unresolved across the policy and operative guidelines.** The original policy's printed p. 4, Table 1, gives investment-only Micro/Small bands with Micro “Upto 1” crore and Small “>1-10” crore. Operative-guidelines p. 6 instead says Micro is “< INR 1 Crore” and Small is “between INR 1 Crore to INR 10 Crore,” irrespective of MSMED Act or future Government of India definitions. Operative-guidelines p. 13, section 5(o)-(p), then says MSME incentives use MSMED Act investment-and-turnover definitions and follow later Government of India revisions, subject to State enabling orders. Udyam's thresholds changed effective 2025-04-01. No separate State order clarifying which classification controls the Micro/Small subsidy after that change was located in the official-source searches for this report. Neither Udyam classification nor either investment-only table can safely be treated as the definitive current subsidy category without that clarification.
2. **Karnataka's activity rules are only partly express.** Section 5(d) names manufacturing and specified services in Annexure 4. The operative guideline's section 6 and the original policy's Annexure 4 say that service-list provisions apply to committee-approved projects “Except Micro and Small Enterprises.” Section 7/Annexure 5 contains 29 excluded activity classes and an ETP exception. These passages do not supply a complete Micro/Small positive activity taxonomy or tell the product how to classify a mixed or unlisted activity. Manufacturing status alone is not a case-level activity match.
3. **Karnataka assessment needs project/site/asset facts, not confirmation Booleans.** Official clauses specify a taluk-to-zone table, fixed-asset definitions, new/additional investment rules, a 25% expansion/diversification/modernization threshold, pipeline transition tests, production deadlines, and application deadlines. Current profile inputs (`zone_confirmed`, `qualifying_new_assets`, `investment_stage`, `guidelines_verified`) do not capture those facts.
4. **CGTMSE is not assessable from a `participating_lender` Boolean.** The current CGS-I scheme document and FAQ require an MLI with a CGTMSE agreement and a facility meeting lender-category caps and other conditions. The official MLI page is a useful lookup but has no visible “as of” date and listing a lender does not prove that a particular facility was or will be lodged/covered. Missing facility terms and account-status evidence must remain Unknown.

## Sources inspected

| Ref. | Official source and authority | Exact inspected locator/date | URL |
|---|---|---|---|
| K1 | **Karnataka Industrial Policy 2025-30**, Government of Karnataka, Commerce & Industries Department | Government Order No. **CI 123 SPI 2024(e)**, Bengaluru, **2025-02-08**; Karnataka Gazette No. 86, published **2025-02-11**. The order states the policy and package take effect 2025-02-08. Investment-only enterprise classification: printed p. 4, Table 1 and Table 3; Micro/Small subsidy table: printed p. 31 (section 5.7); service scope: printed p. 76 (Annexure 4). | [Official Karnataka Gazette PDF](https://industries.karnataka.gov.in/storage/pdf-files/IndustrialPolicy2025-2030Gazette.pdf) |
| K2 | **Operative Guidelines: Package of Incentives and Concessions under Industrial Policy 2025-30**, Government of Karnataka, Department of Industries and Commerce | Approved vide Government Letter CI 123 SPI 2024 dated **2026-04-10** (cover, printed p. 1). Key locators: section 4.1, pp. 6-7; section 5(a)-(k), pp. 11-12; section 6, p. 17; section 7, p. 18; section 8, pp. 19-25; section 11.1, pp. 95-96; application documents, pp. 97-98. | [Official Invest Karnataka PDF](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) |
| K3 | **Important to Know / Definition of MSMEs (Pre & post 01-04-2025)**, Udyam Registration Portal, Ministry of MSME, Government of India | “Definition of MSMEs (Pre & post 01-04-2025)” and “Important to Know.” Current thresholds stated effective **2025-04-01**; no separate page publication date visible. | [Official Udyam page](https://www.udyamregistration.gov.in/Important.aspx) |
| C1 | **Credit Guarantee Fund Scheme for Micro and Small Enterprises (CGS-I)**, Board of Trustees, CGTMSE | Current document states it is updated as on **2026-04-01** (printed p. 1). Key locators: section I, clauses 2(iv), 2(vi), 2(xii), pp. 2-3; section II, clauses 3-6, pp. 5-8. | [Official CGTMSE scheme PDF](https://www.cgtmse.in/Default/ViewFile/?id=1743176302611_CGTMSE+-+Scheme+Document+CGS+I_updated+as+on+Apr+1+2026.pdf&path=Page) |
| C2 | **Eligible Borrowers**, Credit Guarantee Fund Trust for Micro and Small Enterprises | FAQ questions 1-8; HTML page, no publication/update date visible. | [Official CGTMSE FAQ](https://www.cgtmse.in/Home/VS/95) |
| C3 | **Member Lending Institutions - Eligibility, responsibility etc.**, Credit Guarantee Fund Trust for Micro and Small Enterprises | FAQ questions 1-6; HTML page, no publication/update date visible. | [Official CGTMSE FAQ](https://www.cgtmse.in/Home/VS/94) |
| C4 | **Credit Facilities & Parameters**, Credit Guarantee Fund Trust for Micro and Small Enterprises | FAQ questions 1-8; HTML page, no publication/update date visible. | [Official CGTMSE FAQ](https://www.cgtmse.in/Home/VS/96) |
| C5 | **List of MLI**, Credit Guarantee Fund Trust for Micro and Small Enterprises | Current page table/categories and institution names, accessed **2026-12-29**. No page update/effective date is displayed. | [Official CGTMSE MLI list](https://www.cgtmse.in/Home/VS/49) |

No separate Department circular or Government Order clarifying K2 section 4.1 versus section 5(o)-(p), or resolving the Micro/Small services scope, was located in the official-source searches performed for this report. This is a bounded search finding, not proof that no such order exists. A Department clarification or the exact enabling order referenced in section 5(p) is still needed.

## Gap 1 — Karnataka Micro/Small investment thresholds vs Udyam

**Affected rules:** `KA-MICRO-R001`, `KA-SMALL-R001`.  
**Related tier records:** `BEN-KA-MICRO-ZONE-RATES`, `BEN-KA-SMALL-ZONE-RATES`.

### Established by inspected sources

- K1 section 2, printed p. 4, says the policy's incentive calculation will use its investment classification irrespective of MSMED definitions. Table 1 states Micro “Upto 1” crore, Small “>1-10” crore, and Medium “>10-50” crore, with investment in plant and machinery as the stated basis.
- K2 section 4.1, printed p. 6, first reproduces MSMED definitions and then says, for incentive calculation, to use a separate table “irrespective of” MSMED Act or future Government of India definitions:
  - Micro: plant and machinery/equipment investment **below INR 1 crore**.
  - Small: investment **between INR 1 crore to INR 10 crore**.
  - Medium: investment **between INR 10 crore to INR 50 crore**.
- K1 Table 1 and K2 section 4.1 therefore differ at least in the Micro/Small boundary wording: the policy table says Micro “Upto 1” and Small “>1,” while the operative guideline says Micro “<1” and Small “between 1 and 10.” The operative guideline's table does not expressly specify inclusive operators at all boundaries.
- K2 section 11.1, printed pp. 95-96, has separate Micro and Small capital-subsidy tables. It does not resolve the conflict in section 5(o)-(p).
- K2 section 5(o)-(p), printed p. 13, says MSMEs are classified using investment **and turnover** under the MSMED Act, and incentives reckon those definitions and stand revised to Government of India changes from the date of definition change, **subject to enabling orders issued by the State Government**.
- K3 states current Udyam ceilings effective **2025-04-01**:
  - Micro: investment up to INR 2.5 crore and turnover up to INR 10 crore.
  - Small: investment up to INR 25 crore and turnover up to INR 100 crore.
  - Medium: investment up to INR 125 crore and turnover up to INR 500 crore.

### Still unverified / interpretation boundary

- Which classification controls Micro/Small capital-subsidy eligibility: K1 Table 1, K2 section 4.1, or K2 section 5(o)-(p), for an application governed by the 2025-30 policy after 2025-04-01.
- Whether a State enabling order has been issued under section 5(p); if so, its number/date, effective date, and exact effect on the Micro/Small capital-subsidy pathways.
- Whether K1 Table 1 or K2 section 4.1 remains the relevant investment-only tier, is superseded, or applies only to a different purpose/category.
- The inclusive/exclusive interpretation of INR 1 crore and INR 10 crore boundaries in K2 section 4.1, including its difference from K1 Table 1. K1 gives an explicit “Upto 1” / “>1” split; K2 uses “<1” / “between 1 and 10” without full boundary operators.
- Under any current MSMED-based interpretation, the effective measurement date and use of the current Udyam certificate versus raw investment/turnover evidence in a subsidy application.

**Confirmed fact vs interpretation:** K1 Table 1 and K2 section 4.1 both state investment-only incentive bands, but word the INR 1 crore split differently. K2 section 5(o)-(p) also states an MSMED-based, revisable classification subject to State enabling orders. It is not established which text controls the current Micro/Small subsidy or whether the State has issued the required enabling order.

### Minimum profile/rule response

- Keep current Udyam class and evidence in separate fields from any Karnataka policy class. Do not confuse the classification input (investment in plant and machinery/equipment) with VFA, which K2 section 4.1, p. 7, defines more broadly for subsidy valuation.
- Collect, if the applicant can supply them, current Udyam certificate classification, plant/machinery/equipment investment, turnover, relevant “as of” date, and supporting evidence. Do not derive a Karnataka Micro/Small result from these until the controlling State order is established.
- Add a scheme-level effective classification policy/version and source reference only after the State order/Department clarification is inspected.
- Keep both Karnataka classification rules Unknown while the contradiction applies. Do not change the rate tables or infer a subsidy amount.

## Gap 2 — Positive activity scope, exclusions, and classification evidence

**Affected rules:** `KA-MICRO-R003`, `KA-SMALL-R003`.  
**Related source records:** `SRC-KA-OPERATIVE`, `SRC-KA-POLICY`. Both Karnataka scheme records currently have no activity records in `catalog.json`; the shared `industrial_activity` Boolean is the sole gate.

### Established by inspected sources

- K2 section 5(d), printed p. 11, says incentives are “primarily” for manufacturing enterprises/industries and specified service categories listed in Annexure 4 of the policy.
- K2 section 6, printed p. 17, and K1 Annexure 4, printed p. 76, enumerate service categories and state that the list applies to projects approved by DLSWCC/SLSWCC/SHLCC **except Micro and Small Enterprises**.
- K2 section 7, printed p. 18, enumerates 29 industrial activities/enterprises not eligible for incentives and concessions, regardless of location/activity, with an exception for eligible subsidy on new investments establishing ETPs.
- The policy therefore supports a real activity-scope gate and a real exclusion list. It does not support treating a generic manufacturing answer or “not on the exclusion list” as sufficient evidence that a specific applicant activity qualifies.

### The 29 exclusions in K2 section 7, p. 18

1. Breweries/distilleries for human-consumption alcohol; exception: wineries and ethanol plants integral to fuel manufacturing.
2. Khandasari/jaggery enterprises without FSSAI certification and with investment below INR 1 crore.
3. Photo studios, color processing, and instant photo printing.
4. Photocopy/Xerox, fax, data-entry, and data-recovery enterprises.
5. Fertilizer-mixing units.
6. Sawmills; exception: particle board and listed low-, medium-, and high-density fibreboard manufacture.
7. Beedi, cigarette, cigar, gutka, and tobacco-product manufacture.
8. Azoic/reactive dye manufacture.
9. Firecracker manufacture.
10. Ozone-depleting-substance manufacture.
11. Laundries, including power laundries.
12. Brick-making; exception: the listed hydraulic-press, cement-block, wire-cut, fly-ash, and refractory brick types.
13. Poultry, including hatcheries.
14. Popcorn manufacture.
15. Coffee roasting/grinding below 2 MT/day installed capacity.
16. Clock/watch/mobile/computer/hardware repair.
17. Audio/video cassette recording.
18. Cyanide manufacture.
19. Mining.
20. Lime kilns/burnt-lime units.
21. X-ray clinics, clinical/pathological laboratories, scanning, and MRI testing.
22. Mobile/site-oriented industries such as rigs and concrete/tar/hot-mix plants.
23. Chrysolite asbestos (white crystal) manufacture.
24. Saloons, spas, and massage centers.
25. Hotels, restaurants, resorts, and amusement parks.
26. Vermicompost.
27. Rooftop solar power generation.
28. Bottling LPG and other gases.
29. Aggregators/supply-chain businesses related to or supporting biofuel manufacturing units.

The listed qualifications are part of the rule, not generalized exceptions. An applicant activity can only be evaluated against them once the activity and relevant evidence (for example, capacity, certification, investment amount, or ETP project status for a conditional item) are known.

### Still unverified / interpretation boundary

- The service-list text expressly excludes Micro and Small projects from that list. The inspected clauses do **not** identify a separate, complete positive service list for Micro/Small or explicitly state that every service outside Annexure 4 is prohibited for those classes.
- Section 5(d)'s general manufacturing category does not define a machine-readable manufacturing taxonomy, say that every manufacturing activity qualifies, or replace the negative list and other project conditions.
- No NIC/activity-code scheme or mandatory activity-classification document for the Micro/Small subsidy was identified in the inspected sections. K2 pp. 97-98 lists application evidence, but does not establish that one code or applicant-entered description alone proves activity eligibility.
- The scope of conditional exception wording, and how an actual mixed manufacturing/service business is treated for a Micro/Small claim, needs Department clarification before a deterministic rule is encoded.

**Confirmed fact vs interpretation:** The 29 exclusions and the Annexure 4 “Except Micro and Small Enterprises” scope are explicit. Treating the service list as either a complete Micro/Small exclusion or a complete Micro/Small inclusion would go beyond the inspected text.

### Minimum profile/rule response

- Replace one Boolean with a repeatable, per-unit activity record: applicant's plain-language activity; actual goods/services and process; primary/secondary activity; relevant Udyam/NIC code(s), if available; site; evidence reference; classification status (`Satisfied`, `Not satisfied`, `Unknown`); matched policy activity/exclusion IDs; and rule/source version.
- Use a declarative, source-backed activity set: the 29 exclusions, their literal exceptions/qualifiers, the verified positive manufacturing/service scope, and effective dates. Do not mark an unlisted activity eligible by default.
- For conditional exclusions, collect only the evidence needed by the literal rule (e.g. FSSAI status, installed coffee capacity, investment amount, or whether the claimed investment is for an ETP).
- Ask the Department for a Micro/Small services clarification and the controlling positive activity taxonomy before changing rule outcomes. Until then, unresolved activities remain Unknown.
- Applicant activity evidence (activity description, Udyam/NIC codes, project report, licenses or process details) is proposed to support classification; the inspected policy does not make all of those documents universally mandatory.

## Gap 3 — Karnataka investment, site/zone, and timing inputs

**Affected rules:** `KA-MICRO-R002`, `KA-MICRO-R004`-`R006`, `KA-SMALL-R002`, `KA-SMALL-R004`-`R006`. `KA-MICRO-R003` and `KA-SMALL-R003` also depend on identifying the actual unit activity.

### Established by inspected sources

- **Location/zone:** K2 section 8, printed pp. 19-25, maps Karnataka taluks to policy zones. Section 11.1, printed pp. 95-96, limits the Micro/Small Zone 3 subsidy table to Bengaluru Rural District. A town/city name or a state-level answer is not itself the taluk-to-zone match.
- **Project timing and policy transition:** K2 section 4.1, p. 6, defines a new project in relation to investment on/after policy announcement and notes transitional projects. Section 5(a)-(c), p. 11, states policy/Government Order applicability and pipeline-project treatment. For pipeline assessment, section 5(b)(ii) identifies five “effective steps” before the relevant Government Order: premises lease/sale agreement; possession certificate; building-plan approval; first loan installment; and first plant-and-machinery purchase order. Prior-policy approvals/benefits also affect which policy applies.
- **Expansion/new investment:** K2 section 5(c), p. 11, covers new and additional investments during the policy period and says original investment is existing investment for expansion/modernization/diversification. Section 5(k), p. 12, says only additional new investments are considered for eligible fixed assets in expansion/diversification/modernization.
- **Expansion threshold:** K2 section 4.1, p. 7, defines expansion/diversification/modernization as requiring additional new capital “to the tune of at least 25% of the fixed assets in the Expansion / Diversification / Modernization program.” Do not invent the denominator or calculation basis where the applicant's case does not match the wording exactly.
- K1 Table 3, printed p. 4, states that an existing enterprise needs additional investment of at least 25% of existing fixed assets for incentive eligibility. This denominator wording differs from K2 section 4.1, p. 7, and must be reconciled before implementing the expansion test.
- **Asset valuation basis:** K2 section 4.1, p. 7, defines VFA to include investment in land, building, plant and machinery (including R&D equipment), productive assets such as tools/jigs/fixtures/dies and specified utilities/equipment directly related to production, installation/erection charges, electrical items/wiring, transport/customs/import duty, and transit insurance for imported machines. This definition does not by itself prove every claimed item is eligible for subsidy.
- **Production and claim dates:** K2 section 4.1, p. 7, defines commercial production by the first sale invoice after trial production. Section 5(h)-(i), p. 12, gives eligible MSMEs three years to commence commercial production from DLSWCC/SLSWCC approval, or from possession of land/building-plan approval if there was no such approval, and one year from commercial production to apply for sanction.
- **Application evidence:** K2 pp. 97-98 includes the prescribed application forms and relevant evidence such as first sale invoice, investment certificates from a bank/financial institution or chartered accountant, land records/conversion, building plan when claiming building investment, and Udyam registration for expansion/modernization/diversification projects. Section 5(j), p. 12, refers to a standard investment certificate format to be prescribed.

### Current profile coverage gap

The catalogue has only `state`, `zone_confirmed`, `investment_stage`, `qualifying_new_assets`, and `guidelines_verified`. Those fields cannot represent a specific operating site's taluk, the zone-table version, asset-by-asset investments, prior-policy pipeline milestones, approvals, production, or subsidy-application dates. A Boolean cannot be checked against a date window or a zone table.

### Minimum profile/rule response

- **Per establishment/site:** full unit address sufficient to identify district and taluk; separate site ID for multiple facilities; derived official taluk and zone only with a source/table version and checked date. Never derive the zone from city/district alone.
- **Per project:** project type (new / expansion / modernization / diversification); policy version; DLSWCC/SLSWCC decision/date; any earlier-policy sanction/benefit; and the five pipeline milestone dates/statuses individually. Preserve “not applicable,” “No,” “Not sure,” and “Not provided” distinctly.
- **Per asset/investment line:** asset description/category; site; order/acquisition/invoice/payment/capitalization/commissioning dates as actually evidenced; amount/value and valuation basis; new versus existing/additional; relation to production; funding type; and evidence/certificate reference. Do not treat a planned investment as an incurred qualifying asset.
- **For expansion/diversification/modernization:** collect baseline fixed-asset value and new additional investment, with the as-of date and evidence used to test the official “at least 25%” wording. Defer the decision where the prescribed calculation is not clear.
- **Timing:** collect the applicable possession/building-plan/committee-approval dates, first sale invoice/commercial-production date, and subsidy-application date; store the source-defined trigger used for each deadline.
- **Rules:** replace generic confirmation rules with declarative location mapping, numeric threshold/range, pipeline-transition, additional-investment, and date-window rules. Encode the controlling effective dates and exact source locators. Unknown inputs stay Unknown; explicitly failed conditions alone may be Not satisfied.

## Gap 4 — CGTMSE MLI status and credit-facility eligibility

**Affected rules:** `CGTMSE-R002`; related borrower/activity rule `CGTMSE-R001`. The current catalogue uses a Boolean `participating_lender`, has no CGTMSE activity records, and points `SRC-CGTMSE-SCHEME` to a 2025-01-01 scheme PDF even though the inspected current PDF is updated 2026-04-01.

### Established by inspected sources

- C1 section I, clause 2(iv), p. 2: an eligible borrower is a new or existing Micro/Small Enterprise receiving credit without collateral security and/or third-party guarantee; a hybrid/partial-collateral product covers the unsecured portion.
- C1 section II, clause 3, p. 5: a guarantee is for a facility extended by an eligible institution that has entered into the necessary CGTMSE agreement; CGTMSE reserves discretion to accept or reject a proposal.
- C1 section II, clause 4, p. 5: fund/non-fund facilities, term loans and/or working capital may be covered, subject to the MLI-category limits and other scheme terms. The current caps shown there are:
  - up to INR 10 crore for Public/Private/Foreign Banks and select Financial Institutions;
  - up to INR 200 lakh for SFBs, RRBs, State Financial Institutions and the listed Scheduled/Non-Scheduled Urban Co-operative Bank categories;
  - up to INR 50 lakh for Microfinance Institutions.
  The overall cap and outstanding-exposure calculation are subject to the same clause's detailed rules; do not treat INR 10 crore as the universal limit for every MLI.
- C1 section II, clause 4, pp. 5-6, and C4 questions 1, 4 and 5: ordinary cover is for facilities without collateral/third-party guarantee; hybrid security permits cover only for the unsecured portion. Term loan or working-capital-only facilities can qualify if other parameters are met.
- C1 section II, p. 6, and C3 question 5: MLI agreement is required; application for cover can be made during the loan tenure if the facility was not restructured or in SMA2 during the prior year. The scheme document also states account-status/business-continuance conditions at the material date.
- C4 question 7: an already-NPA facility cannot be covered. C2 question 4 says a Udyam Registration Number is mandatory to be entered for each borrower on a new guarantee application. C2 questions 1-2 state manufacturing/service MSE scope and exclude Agriculture, SHGs and JLGs; service activities are tied to the MSMED Act. C1 section II, p. 6, expressly says retail/wholesale trading has been made eligible.
- C5 exposes a CGTMSE MLI list with categories and institution names; when inspected on 2026-12-29 it displayed 342 institutions in its category summary. The page has no visible update date. It is evidence for a current lookup only to the extent of the displayed list; it does not prove that a given loan was sanctioned, meets limits/security/status rules, or has obtained a guarantee.

### Still unverified / interpretation boundary

- Whether the applicant's exact legal lending institution is a CGS-I MLI at the relevant time, has a current agreement, and is listed in the appropriate CGS-I category. A lender brand, branch, or user Boolean is not sufficient. MLI list freshness is not exposed on the page.
- Whether the borrower has a sanctioned facility and its exact facility type, limit, outstanding exposure, other CGTMSE-covered facilities, and the MLI-category cap applicable to that institution.
- Whether the facility has collateral/third-party guarantee, is structured as hybrid security, and what exact portion is unsecured.
- Whether the facility meets scheme status/application conditions (including NPA, restructuring/SMA2 history, account standard/regular at material date, continued business activity, and any relevant prior guarantee/insurance coverage).
- Whether the lender actually lodges a guarantee request and whether CGTMSE accepts it. The public sources describe lender application and CGTMSE discretion; an applicant cannot establish actual cover merely by meeting profile answers.

### Minimum profile/rule response

- Replace `participating_lender` with a lender legal name/identity and lender category; record CGS-I MLI-list match, official list URL/version or access date, and verification state. If there is no reliable current list timestamp, preserve Unknown or require lender confirmation rather than silently treating a match as current.
- Capture whether the facility is prospective, sanctioned, or existing; facility type; sanctioned amount; borrower-level outstanding/covered exposure; and sanction/application dates. Apply the MLI-specific cap, not a single universal amount.
- Capture collateral and third-party guarantee separately; for hybrid facilities, capture the secured and unsecured portions and assess only the eligible unsecured amount under the scheme terms.
- Where the app evaluates an existing facility for cover, capture facility NPA/standard status, restructuring/SMA2 status in the preceding year, business/activity continuity, and any relevant other guarantee coverage. If these facts are not supplied/verified, return Unknown.
- Keep `CGTMSE-R001` tied to current Micro/Small evidence and add the mandatory Udyam Registration Number requirement for a new application. Add source-backed activity exclusions (Agriculture, SHGs, JLGs) and explicit eligible trading/service scope only as separate rules/activity records.
- Distinguish “potential lender-mediated route” from “facility meets CGS-I conditions” and from “guarantee accepted/active.” The product must not claim CGTMSE has approved or guaranteed a loan based on profile matching.

## Proposed profile-field and rule-coverage changes

This is a proposal only; implementation requires review.

| Area | Proposed field or data shape | Rule coverage |
|---|---|---|
| Udyam vs Karnataka class | Separate verified Udyam class/certificate and source date from raw plant/equipment investment, turnover, and measurement date. Keep any `karnataka_policy_class` nullable pending the controlling order. | Do not map Udyam Micro/Small to Karnataka R001 results until the relevant State order/clarification is verified. Record classification rules with effective dates. |
| Activity | Repeatable activity records per site: description, goods/services/process, primary/secondary status, optional Udyam/NIC codes, evidence, assessment status, matched inclusion/exclusion IDs, and rule-set version. | `activity_membership` against source-backed positive scope and negative list; conditional exclusions evaluate their stated qualifiers; unclassified/mixed activity remains Unknown. |
| Location | Site address, district, official taluk, mapped zone, mapping source/version, and checked-at date. | State condition; exact taluk-to-zone mapping; zone-specific benefit applicability. No geographic inference from town/city. |
| Project / timing | Project type, prior-policy status, DLSWCC/SLSWCC approval, land/building possession and plan dates, first loan release, first machinery PO, commercial-production/first-sale-invoice date, and subsidy-application date. | Declarative pipeline, policy-window, commencement, and claim-deadline conditions with explicit date triggers and effective periods. |
| Fixed assets | Asset schedule with description/category, site, value, valuation date/basis, acquisition and commissioning dates, new/additional/existing status, production relationship, financing, and evidence reference. For expansion, baseline fixed assets and additional capital calculation inputs. | Source-backed asset/VFA inclusion, policy-period test, new/additional investment and expansion threshold. Do not calculate subsidy amounts until rules and evidence are resolved. |
| CGTMSE lender | Exact legal lender identity, institution category, CGS-I MLI-list match/evidence, lookup date, and lender-confirmation state. | Current MLI/agreement gate and lender-category-specific cap. A generic lender name or self-attested Boolean is not confirmation. |
| CGTMSE facility | Facility status/type, sanctioned and outstanding amount, borrower-level aggregate covered exposure, sanction/guarantee-application dates, security model and secured/unsecured portions. | Facility-type, MLI-specific cap, exposure, security/hybrid, and temporal checks. |
| CGTMSE account conditions | Udyam Registration Number evidence; facility account status; NPA; restructuring/SMA2 in prior year; business continuity; other relevant guarantee/insurance coverage; application/lodgement state. | Borrower exclusions, mandatory registration, scheme status conditions, and guarantee-stage distinction. Do not assert guarantee approval. |
| Knowledge-base schema/evaluator | Add explicit date and structured evidence types if needed; add constrained declarative rule operators for numeric ranges, date windows, activity-set membership, and sourced mapping tables. | Preserve three-state evaluation and separate source evidence from evaluation results. Do not put executable matching logic in catalogue data. |

## Product-owner decisions requiring approval

1. **Karnataka classification:** Until the Department confirms the controlling clause/State enabling order, should the application show both Micro and Small subsidy paths as **Unknown / clarification required**, or suppress the classification-dependent match? It should not choose either threshold interpretation autonomously.
2. **Karnataka services:** Should service-based Micro/Small applicants remain Unknown pending Department clarification, while manufacturing applicants are still checked against the activity exclusions? Do not treat Annexure 4 as an MSE positive list.
3. **Eligibility result meaning:** Is CGTMSE in Scheme Navigator a preliminary “discuss this route with a lender” recommendation, or should the product attempt an applicant/facility-level coverage assessment? The latter needs additional lender/facility/account evidence and must still distinguish lender lodgement from CGTMSE acceptance.
4. **Evidence collection scope:** Approve collecting unit/site addresses, financial/asset schedule values and supporting evidence, project milestone dates, and CGTMSE lender/facility/account details. These are materially more detailed than the current high-level intake and should be introduced with clear privacy and user-expectation copy.
5. **Threshold/asset interpretation:** Obtain official clarification of the K1 Table 1 / K2 section 4.1 / K2 section 5(o)-(p) classification conflict, INR 1 crore and INR 10 crore boundaries, required effective date/measurement basis, and the difference between the two 25% expansion-threshold wordings before implementing deterministic rules.

## Verification boundary

This report adds inspected official evidence and makes no status changes. It does not update `catalog.json`, `schema.json`, `engine.py`, or `app.py`; does not calculate subsidy amounts; and does not declare any unresolved Karnataka class or service activity eligible/ineligible. Unresolved policy interpretations remain questions for the Department and product owner.
