# Phase 1: Official Eligibility Verification

**Review date:** 2026-12-29  
**Scope:** All 18 eligibility rules for the five active schemes only. MSME Innovative IPR remains suppressed and is outside this review.  
**Change boundary:** This is a report-only update. No catalogue record, verification status, scheme rule, or engine behavior has been changed.

## Status definitions and method

- **Verified** — the inspected official source directly supports the claim as stated.
- **Partially verified** — an official source supports part of the claim, but an important qualifier, scope, effective date, or applicant-level condition remains unresolved.
- **Contradicted** — an inspected official source directly conflicts with the claim.
- **Unable to verify** — the available official material inspected does not establish the claim.

The Phase 1 status below is an analyst finding, not a change to the catalogue's `verification_status`. I inspected the official DFS PMMY page, CGTMSE's current scheme PDF and official FAQ pages, the current ZED FAQ page, the official Karnataka operative-guidelines PDF, and the official Udyam classification page. Search-result text was not used as proof. Exact locators below are page/section/question locators present in the inspected documents; no missing locator has been inferred.

## Results at a glance

| Scheme | Rule ID | Phase 1 status | Main finding |
|---|---|---|---|
| PMMY | `PMMY-R001` | **Partially verified** | Official eligible-purpose scope is described, but the literal “income-generating” predicate and the profile's yes/no test are not sufficient to encode that scope. |
| PMMY | `PMMY-R002` | **Verified** | DFS directly states Tarun Plus's loan band, prior Tarun repayment condition, and 24 October 2024 effective date. |
| CGTMSE | `CGTMSE-R001` | **Verified** | Current official document defines eligible borrowers as new or existing Micro and Small Enterprises; the source points to the MSMED Act definition as amended. |
| CGTMSE | `CGTMSE-R002` | **Partially verified** | Current sources require an eligible MLI and eligible facility; the current Boolean profile answer does not verify either. Current FAQ also states activity exclusions and Udyam requirements absent from the rules. |
| ZED | `ZED-R001` | **Verified** | Current official FAQ says manufacturing-sector MSMEs registered on Udyam may participate. |
| ZED | `ZED-R002` | **Verified** | Current official FAQ says Udyam registration is required; application procedure validates the registration number and associated mobile. |
| Karnataka Micro | `KA-MICRO-R001` | **Partially verified** | Micro is an incentive category, but the guidelines define it using a state-policy investment threshold, not the current Udyam class used by the engine. |
| Karnataka Micro | `KA-MICRO-R002` | **Verified** | The policy is for investment in Karnataka and the operative guidelines define zones by taluk. |
| Karnataka Micro | `KA-MICRO-R003` | **Partially verified** | A 29-item exclusion list and broad manufacturing/service scope exist; the positive eligible-activity scope for Micro/Small is not fully resolved or encoded. |
| Karnataka Micro | `KA-MICRO-R004` | **Verified** | Official taluk-to-zone tables are present; applicant-specific taluk/zone remains unprovided by a Boolean confirmation. |
| Karnataka Micro | `KA-MICRO-R005` | **Partially verified** | New and additional investments are supported, but project-transition, fixed-asset eligibility, and applicant-specific asset conditions are not represented by the current rule. |
| Karnataka Micro | `KA-MICRO-R006` | **Partially verified** | Policy period, production deadline, and subsidy-application deadline are stated; the profile does not collect dates needed to evaluate them. |
| Karnataka Small | `KA-SMALL-R001` | **Partially verified** | Small is an incentive category, but the guidelines' investment threshold differs from the current Udyam classification used by the engine. |
| Karnataka Small | `KA-SMALL-R002` | **Verified** | The policy is for investment in Karnataka and the operative guidelines define zones by taluk. |
| Karnataka Small | `KA-SMALL-R003` | **Partially verified** | A 29-item exclusion list and broad manufacturing/service scope exist; the positive eligible-activity scope for Micro/Small is not fully resolved or encoded. |
| Karnataka Small | `KA-SMALL-R004` | **Verified** | Official taluk-to-zone tables are present; applicant-specific taluk/zone remains unprovided by a Boolean confirmation. |
| Karnataka Small | `KA-SMALL-R005` | **Partially verified** | New and additional investments are supported, but project-transition, fixed-asset eligibility, and applicant-specific asset conditions are not represented by the current rule. |
| Karnataka Small | `KA-SMALL-R006` | **Partially verified** | Policy period, production deadline, and subsidy-application deadline are stated; the profile does not collect dates needed to evaluate them. |

No rule is marked **Contradicted** as a whole. However, the current engine's use of Udyam Micro/Small labels as Karnataka incentive categories is in conflict with the Karnataka guidelines' separate incentive-classification criteria. That implementation conflict is recorded under the product/rule changes below.

## Official documents inspected

| Ref. | Exact document/page title and issuing authority | Inspected locator and effective-date information | Exact official URL |
|---|---|---|---|
| S1 | **Pradhan Mantri MUDRA Yojana (PMMY)** — Department of Financial Services, Ministry of Finance, Government of India | HTML page, **Features** section. Tarun Plus wording states it applies from **24.10.2024**. The page content inspected does not state a separate publication date. | [https://financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy](https://financialservices.gov.in/pradhan-mantri-mudra-yojana-pmmy) |
| S2 | **Credit Guarantee Fund Scheme for Micro and Small Enterprises (CGS-I)** — Board of Trustees, CGTMSE | PDF, **updated as on 1 April 2026** (printed pp. 1-5); current document link was taken from the official CGTMSE site. | [https://www.cgtmse.in/Default/ViewFile/?id=1743176302611_CGTMSE+-+Scheme+Document+CGS+I_updated+as+on+Apr+1+2026.pdf&path=Page](https://www.cgtmse.in/Default/ViewFile/?id=1743176302611_CGTMSE+-+Scheme+Document+CGS+I_updated+as+on+Apr+1+2026.pdf&path=Page) |
| S3 | **Eligible Borrowers** — Credit Guarantee Fund Trust for Micro and Small Enterprises | Official FAQ, questions 1, 2, 4, 5, and 8; HTML, no page numbering/date shown in the inspected content. | [https://www.cgtmse.in/Home/VS/95](https://www.cgtmse.in/Home/VS/95) |
| S4 | **Member Lending Institutions - Eligibility, responsibility etc.** — Credit Guarantee Fund Trust for Micro and Small Enterprises | Official FAQ, questions 1 and 5; HTML, no page numbering/date shown in the inspected content. | [https://www.cgtmse.in/Home/VS/94](https://www.cgtmse.in/Home/VS/94) |
| S5 | **FAQs: MSME Sustainable (ZED) Certification** — Ministry of Micro, Small and Medium Enterprises, Government of India | Questions 4, 5, 14, 21, and 22; HTML, no publication date shown in the inspected content. | [https://zed.msme.gov.in/faqs](https://zed.msme.gov.in/faqs) |
| S6 | **Operative Guidelines: Package of Incentives and Concessions under Industrial Policy 2025-30** — Government of Karnataka, Department of Industries and Commerce | PDF, approved vide Government Letter **CI 123 SPI 2024, dated 10.04.2026**. Policy's stated period/effective terms appear on printed pp. 5 and 11. Relevant sections on printed pp. 6, 11-12, 17-25, and 95-98. | [https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf](https://investkarnataka.co.in/wp-content/uploads/2026/04/Karnataka.pdf) |
| S7 | **Important to Know / Definition of MSMEs (Pre & post 01-04-2025)** — Udyam Registration Portal, Ministry of MSME, Government of India | HTML, “Important to Know” and “Definition of MSMEs (Pre & post 01-04-2025)” sections. The current thresholds apply from **1 April 2025**. | [https://www.udyamregistration.gov.in/Important.aspx](https://www.udyamregistration.gov.in/Important.aspx) |

## Findings by scheme and rule

### PMMY

#### `PMMY-R001` — Income-generating eligible activity

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S1, **Features**. The DFS page says PMMY provides institutional collateral-free credit to micro enterprises and identifies the purposes as “Non-agricultural, including activities allied to agriculture such as poultry, dairy, beekeeping etc.” It also says term-loan and working-capital requirements can both be met.
- **Effective date:** No separate effective date is stated for this general purpose condition on the inspected page.
- **What is supported:** There is an official purpose/activity scope; ordinary agricultural activity is not stated as a covered purpose, while listed allied-to-agriculture examples are included.
- **What is not established:** The inspected DFS page does not use the literal “income-generating” condition and does not provide a complete activity taxonomy or exclusions. It does not establish that any activity a user labels income-generating is eligible.
- **Product/rule implication:** The current Boolean `income_generating` condition cannot by itself establish the DFS purpose test. The rule needs an explicit, source-backed activity classification (including the official non-agricultural / allied-activity boundary) or must remain Unknown where that classification is not available. Do not invent a complete positive list from the examples.

#### `PMMY-R002` — Tarun Plus prior Tarun repayment

- **Phase 1 status:** **Verified**
- **Official evidence:** S1, **Features**. DFS states Tarun Plus is above ₹10 lakh and up to ₹20 lakh “for those entrepreneurs who have availed and successfully repaid previous loans under the ‘Tarun’ Category w.e.f 24.10.2024.”
- **Effective date:** **24 October 2024**.
- **Conditions/ambiguity:** The existing rule's threshold of requested loan greater than ₹10 lakh and prior successful Tarun repayment matches the official wording. The official page does not define additional meanings of “successfully repaid”; do not add them without further official guidance.
- **Product/rule change:** None established for the condition itself. Preserve its conditional application only when the requested loan amount is above ₹10 lakh; keep loan amount and repayment evidence Unknown when missing.

### CGTMSE

#### `CGTMSE-R001` — Micro or Small enterprise

- **Phase 1 status:** **Verified**
- **Official evidence:** S2, **Section I, clause 2(iv), p. 2**, defines an eligible borrower as a new or existing Micro and Small Enterprise receiving the credit facility. **Section I, clause 2(xii), p. 3**, defines MSEs by reference to the MSMED Act definition and its amendments. S3, **question 1**, independently names new and existing Micro and Small Enterprises.
- **Classification reference:** S3, **question 4**, requires an Udyam Registration Number for every borrower to be fed into the system for a new application. S7, “Definition of MSMEs (Pre & post 01-04-2025),” states current Udyam thresholds effective 2025-04-01: Micro investment up to ₹2.5 crore and turnover up to ₹10 crore; Small investment up to ₹25 crore and turnover up to ₹100 crore.
- **Conditions/ambiguity:** The MSE borrower requirement is directly supported. CGTMSE's scheme document incorporates the statutory definition “as amended from time to time”; the exact applicant classification should therefore use the current official definition/evidence, not a stale threshold. The rule's Udyam verification gate is appropriate as evidence handling, while the guarantee remains subject to other borrower/facility conditions.
- **Product/rule change:** No change to the Micro/Small scope is indicated. Ensure the current Udyam-based classification source is linked and refreshed; add the separate Udyam-registration-number requirement from S3 Q4 to the application evidence checklist if it is not already enforced elsewhere.

#### `CGTMSE-R002` — Participating MLI and eligible credit facility

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S2, **Section II, clause 3, p. 5**, provides that an eligible institution must have entered the necessary agreement with the Trust and that CGTMSE retains discretion to accept or reject a proposal. **Section II, clause 4, p. 5**, covers eligible term-loan and/or working-capital facilities extended by Member Lending Institutions, subject to institution-specific limits and the scheme's other conditions. S4, **question 5**, says eligible institutions enter a one-time agreement to become MLIs, after which MLIs may apply for cover on eligible credit facilities. S4, **question 1**, describes eligible categories of lending institutions.
- **Conditions/exclusions:** S3, **question 1**, says eligible borrowers are new/existing MSEs in manufacturing or service activity, excluding Agriculture, SHGs, and JLGs. S3, **question 2**, says service-sector activities under the MSMED Act are eligible; S3, **question 8**, says SHG credit facilities cannot be covered. S3, **question 4**, states the Udyam number is mandatory for each borrower on new applications. The current scheme document also varies limits by MLI category.
- **What is only partially established:** The official requirement is supported, but a user-supplied Boolean that a “participating lender” exists does not prove that the lender is a current MLI, that the facility meets scheme terms, or that its amount is within that MLI's limit.
- **Product/rule changes:** Replace the self-attestation-as-confirmation interpretation with an Unknown/verified distinction for current MLI status and facility eligibility. Add activity-exclusion conditions for agriculture, SHGs, and JLGs and the Udyam registration requirement; the catalogue has no CGTMSE activity records or corresponding rules. Capture facility type/amount and MLI category where needed to determine which current cap applies. Do not imply the lender's credit sanction is guaranteed by CGTMSE.

### MSME Sustainable (ZED) Certification

#### `ZED-R001` — Manufacturing business

- **Phase 1 status:** **Verified**
- **Official evidence:** S5, **question 4**, states that all manufacturing-sector MSMEs registered with the Udyam portal are eligible to participate and avail related benefits/incentives. **Question 14** says the scheme covers MSME sectors belonging to manufacturing. **Question 21** states the scheme is currently designed for manufacturing MSMEs and that a service-sector model is in progress.
- **Effective date:** No publication/effective date is stated in the inspected FAQ text.
- **Conditions/exclusions:** The FAQ does not include service-sector enterprises in the current scheme; the future service model is described as in progress, not as launched. Eligibility to participate is not certification approval; level-specific requirements and assessment still apply.
- **Product/rule change:** No change to the high-level manufacturing condition is indicated. Preserve the distinction between participation eligibility and receiving a certification/benefit.

#### `ZED-R002` — Valid Udyam registration

- **Phase 1 status:** **Verified**
- **Official evidence:** S5, **question 4**, requires manufacturing MSMEs registered with Udyam; **question 22** says only Udyam-registered MSMEs can participate. **Question 5** describes portal validation of the Udyam registration number and associated mobile before the pledge.
- **Effective date:** No publication/effective date is stated in the inspected FAQ text.
- **Conditions/ambiguity:** “Valid Udyam registration” is supported at scheme level. The FAQ describes validation during the online process, which is stronger evidence than a self-reported yes/no answer; it does not imply a user has already completed portal validation merely by claiming registration.
- **Product/rule change:** Keep the eligibility condition. If the application needs to represent verified portal status, distinguish a self-reported Udyam answer from validated registration evidence.

### Karnataka Industrial Policy 2025-30 — Micro Enterprise Capital Subsidy

#### `KA-MICRO-R001` — Enterprise classification

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S6, **section 4.1, p. 6**, states that for calculation of MSME incentives, Micro means investment in plant and machinery/equipment **below ₹1 crore**; Small means investment **between ₹1 crore and ₹10 crore**; Medium means investment between ₹10 crore and ₹50 crore. It explicitly says these incentive-calculation definitions apply irrespective of MSMED Act or future Government of India definitions. S6, **section 11.1, p. 95**, separately provides a Micro subsidy table.
- **Official classification comparison:** S7's current Udyam thresholds effective 2025-04-01 are Micro up to ₹2.5 crore investment plus turnover up to ₹10 crore, and Small up to ₹25 crore plus turnover up to ₹100 crore. These are not the same criteria as S6's incentive calculation definitions.
- **Conflict/product implication:** The claim that there is a Micro incentive pathway is supported, but the engine currently tests the user's Udyam `enterprise_size` value as the Karnataka incentive class. S6 says the incentive calculation class uses different investment criteria. A verified Udyam “Micro” label alone does not establish Karnataka's policy-specific Micro category.
- **Unresolved:** S6 says “below ₹1 crore” for Micro and “between ₹1 crore to ₹10 crore” for Small. The exact inclusive/exclusive handling at ₹1 crore is not explicit in the inspected text. Obtain an official clarification rather than selecting a boundary convention.
- **Product/rule change:** Add a distinct Karnataka-policy incentive classification based on the official investment criterion and supporting evidence. Preserve Udyam class as a separate field. Do not silently substitute one classification for the other.

#### `KA-MICRO-R002` — Karnataka location

- **Phase 1 status:** **Verified**
- **Official evidence:** S6, **section 1, p. 5**, describes the policy incentives as applying to new investments in the State. **Section 8, pp. 19-25**, supplies taluk-based zonal classification for Karnataka.
- **Effective date:** The policy is described as effective from **08.02.2025** on p. 5; section 5(a), p. 11, says it comes into force from the enabling Government Order and is valid for five years or until a new policy is announced.
- **Conditions/ambiguity:** The state-level location condition is supported. A state answer does not determine the policy zone or the precise unit location; no zone may be inferred from city/district/taluk absent the official mapping.
- **Product/rule change:** The state check is supported. Keep separate unit-address/taluk and policy-zone evidence for the zone-dependent checks.

#### `KA-MICRO-R003` — Eligible industrial activity

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S6, **section 5(d), p. 11**, says incentives are primarily for manufacturing enterprises/industries and specified service categories. The service-enterprise list at **section 6, p. 17**, is expressly for committee-approved projects “Except Micro and Small Enterprises.” **Section 7, p. 18**, is titled “List of Industrial Activities / Enterprises Not Eligible for Incentives and Concessions” and enumerates 29 exclusions. The exclusion list also states that eligible subsidy may be extended to new investments establishing ETPs.
- **Conditions/exclusions:** The list proves that explicit activity exclusions exist, but the inspected text does not establish a complete positive activity list for Micro/Small. In particular, section 5(d)'s reference to specified services and section 6's “Except Micro and Small” scope leave the positive service-sector scope for these two pathways unresolved. Do not infer that every unlisted activity is eligible.
- **Product/rule change:** The current Boolean `industrial_activity` cannot be independently checked without a classified activity and rule-backed inclusion/exclusion data. Add the policy's official activity taxonomy and negative list as records only after reviewing the governing text; preserve Unknown where an applicant activity cannot be matched.

**Section 7 exclusions (p. 18), transcribed from the inspected document:**  
1. Breweries and distilleries for human-consumption alcohol, except wineries and ethanol plants integral to fuel manufacturing.  
2. Khandasari/jaggery enterprises without FSSAI certification and with investment below ₹1 crore.  
3. Photo studios, color processing, and instant photo printing.  
4. Photocopy/Xerox, fax, data-entry, and data-recovery enterprises.  
5. Fertilizer-mixing units.  
6. Sawmills, except particle board and listed low-, medium-, and high-density fibreboard manufacture.  
7. Beedi, cigarette, cigar, gutka, and tobacco-product manufacture.  
8. Azoic/reactive dye manufacture.  
9. Firecracker manufacture.  
10. Ozone-depleting-substance manufacture.  
11. Laundries, including power laundries.  
12. Brick-making, except the listed hydraulic-press, cement-block, wire-cut, fly-ash, and refractory brick types.  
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
24. Saloons, spas, massage centers.  
25. Hotels, restaurants, resorts, amusement parks.  
26. Vermicompost.  
27. Rooftop solar power generation.  
28. Bottling LPG and other gases.  
29. Aggregators/supply-chain businesses related to or supporting biofuel manufacturing units.

The list is policy-specific. For example, poultry appears as an allied activity in PMMY's eligible-purpose examples but is excluded by this Karnataka policy list; do not transfer activity treatment across schemes.

#### `KA-MICRO-R004` — Exact taluk and policy zone

- **Phase 1 status:** **Verified**
- **Official evidence:** S6, **section 8, pp. 19-25**, contains the official taluk-to-zone tables. The table totals 240 taluks: 199 in Zone 1, 32 in Zone 2, and 9 in Zone 3. Section 11.1, **p. 95**, further limits Zone 3 for the Micro/Small subsidy table to Bengaluru Rural District.
- **Conditions/ambiguity:** The existence of an official zone mapping is verified; the applicant's zone is not. The policy's taluk spelling/boundaries and the correct mapping version must be checked against the actual unit address. Zone 3 is not a statewide option for these rates.
- **Product/rule change:** The current `zone_confirmed` Boolean records only confirmation and cannot identify the zone or explain its source. Capture the official taluk/address mapping and mapping version as evidence; do not infer from a city name.

#### `KA-MICRO-R005` — Qualifying new fixed-asset investment

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S6, **section 4.1, p. 6**, defines a “New Project” as a unit undertaking fixed-asset investment on or after policy announcement, with an exception covering certain projects that took effective steps before announcement but did not qualify as pipeline projects under the prior policy. **Section 5(c), p. 11**, makes incentives available for new and additional investments during the policy period, including establishment of new enterprises and expansion/diversification/modernization; for expansion/modernization/diversification, only additional new investments are considered (also section 5(k), p. 12). Section 11.1, **p. 95**, calculates capital subsidy using VFA (Value of Fixed Assets).
- **Conditions/exclusions:** Prior-policy pipeline treatment in section 5(b), p. 11, can determine which policy applies. The inspected guidelines establish the new/additional investment framework but do not by themselves resolve every asset's eligibility, exclusions, valuation proof, or applicant-specific status.
- **Product/rule change:** The current true/false asset-evidence field plus investment-stage fallback cannot establish project dates, individual fixed-asset eligibility, or whether expansion spending is additional new investment. Capture those facts or retain Unknown; do not calculate subsidy amounts in this phase.

#### `KA-MICRO-R006` — Investment timing and operative guidelines

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S6, **section 1, p. 5**, describes the policy as effective from 08.02.2025 for five years or until a new policy is announced. **Section 5(a)-(c), p. 11**, states the policy comes into force from the enabling Government Order, gives pipeline-project transition rules, and limits incentives to new/additional investments during the policy period. **Section 5(h)-(i), p. 12**, requires eligible MSMEs to commence commercial production within three years of DLSWCC/SLSWCC approval (with an alternative trigger where approval was not taken) and apply for subsidy within one year after commencement. The guidelines themselves were approved by Government Letter dated **10.04.2026** (cover, p. 1).
- **Conditions/ambiguity:** The policy's date, guideline approval date, enabling-GO rule, previous-policy pipeline test, production deadline, and one-year application deadline are distinct. The profile's `guidelines_verified` flag is not an investment, approval, production, or application date and cannot evaluate these rules.
- **Product/rule change:** Collect the relevant project approval/land/building-plan dates, investment dates, commercial-production date, and subsidy-application date where the engine intends to evaluate these windows. Preserve explicit Unknown until dates and applicable transition status are supplied. Do not invent dates.

### Karnataka Industrial Policy 2025-30 — Small Enterprise Capital Subsidy

The following rules have the same official source text and evidence as the corresponding Micro rule, with Small-specific classification. They remain separate claims because the criteria and subsidy pathway differ.

#### `KA-SMALL-R001` — Enterprise classification

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S6, **section 4.1, p. 6**, defines Small for incentive calculation as investment in plant and machinery/equipment between ₹1 crore and ₹10 crore, irrespective of MSMED Act or future Government of India definitions. Section 11.1, **p. 95**, provides a separate Small subsidy table. Compare S7's current Udyam Small definition (investment up to ₹25 crore and turnover up to ₹100 crore, effective 2025-04-01).
- **Conflict/product implication:** A verified Udyam Small label alone does not establish the policy-specific Small incentive category. The engine's shared Udyam `enterprise_size` input is not the same criterion as S6's incentive calculation definition.
- **Unresolved:** “Between ₹1 crore to ₹10 crore” does not specify the exact treatment at the ₹1 crore boundary. Obtain an official interpretation.
- **Product/rule change:** Keep Udyam class and Karnataka incentive class as distinct inputs/evidence; do not reuse the Udyam label as a proxy for this pathway.

#### `KA-SMALL-R002` — Karnataka location

- **Phase 1 status:** **Verified**
- **Official evidence:** S6, **section 1, p. 5**, describes incentives for new investments in Karnataka; **section 8, pp. 19-25**, gives taluk-based zones.
- **Effective date and conditions:** Policy date/effective terms are described on p. 5 and section 5(a), p. 11; specific project timing and transition provisions are discussed in section 5(b)-(c), p. 11.
- **Product/rule change:** No change to the state-level condition is indicated. Keep unit location separate from policy-zone evidence.

#### `KA-SMALL-R003` — Eligible industrial activity

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S6, **section 5(d), p. 11**, section 6, **p. 17**, and section 7, **p. 18**, have the same scope described for `KA-MICRO-R003`: manufacturing/specifically listed service scope, an explicit “Except Micro and Small Enterprises” qualification on the service list, and a 29-item exclusion list.
- **Conditions/exclusions:** The negative list is verified as present, but complete positive activity eligibility for Small enterprises—particularly service activity—is not settled by these passages. No rule may treat absence from the negative list alone as proof of inclusion.
- **Product/rule change:** Same as `KA-MICRO-R003`: classify activity and apply only source-backed inclusions/exclusions; otherwise retain Unknown.

#### `KA-SMALL-R004` — Exact taluk and policy zone

- **Phase 1 status:** **Verified**
- **Official evidence:** S6, **section 8, pp. 19-25**, gives the official taluk zoning; **section 11.1, p. 95**, says Zone 3 in the Micro/Small table is only Bengaluru Rural District.
- **Conditions/product implication:** The mapping exists, but an applicant's actual zone is unverified until the unit address/taluk is matched. A Boolean “zone confirmed” does not store the mapped zone or source version.

#### `KA-SMALL-R005` — Qualifying new fixed-asset investment

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S6, **section 4.1, p. 6**, defines New Project; **section 5(b)-(c), p. 11**, sets pipeline treatment and new/additional investments, including expansion/diversification/modernization; **section 5(k), p. 12**, says only additional new investments are considered for those projects; **section 11.1, p. 95**, bases subsidy on VFA.
- **Conditions/product implication:** Current asset-by-asset qualification, investment evidence, transition status, and valuation remain unresolved. The current Boolean and stage do not encode them; retain Unknown where not evidenced.

#### `KA-SMALL-R006` — Investment timing and operative guidelines

- **Phase 1 status:** **Partially verified**
- **Official evidence:** S6, **section 1, p. 5**, section 5(a)-(c), **p. 11**, and section 5(h)-(i), **p. 12**, state policy period, enabling-GO and pipeline rules, three-year commercial-production deadline, and one-year subsidy-application deadline for eligible MSMEs. Guidelines approval date is 10.04.2026 (cover, p. 1).
- **Conditions/product implication:** As for Micro, actual approval/investment/production/application dates and project transition category are not collected by the current Boolean guideline-confirmation field. The relevant periods cannot be decided from that field alone.

## Claims requiring product or rule changes

1. **PMMY activity decision (`PMMY-R001`):** Replace “income-generating = Yes” as sufficient evidence with an explicit, supported activity-scope check. Keep Unknown until the exact applicant activity is classifiable under the official non-agricultural/allied-purpose rule.
2. **CGTMSE MLI/facility (`CGTMSE-R002`):** Do not treat user confirmation of a lender as proof of current MLI membership or facility eligibility. Add an authoritative MLI check and the applicable facility/MLI category facts. Preserve Unknown if live status is unavailable.
3. **CGTMSE omitted conditions:** Add source-backed handling for the official FAQ's agriculture/SHG/JLG exclusions and mandatory Udyam-registration-number requirement. The catalogue currently has no CGTMSE activity records.
4. **Karnataka classification (`KA-MICRO-R001`, `KA-SMALL-R001`):** Separate Karnataka's policy incentive category from current Udyam classification. The policy's plant/equipment investment criteria can produce a different class. The ₹1 crore boundary needs official interpretation before implementation.
5. **Karnataka activity (`KA-MICRO-R003`, `KA-SMALL-R003`):** Create typed activity/exclusion records from the current official policy and resolve the positive service-sector scope for Micro/Small. Do not use a generic “industrial activity = Yes” as if the activity taxonomy had been checked.
6. **Karnataka zone (`KA-MICRO-R004`, `KA-SMALL-R004`):** Keep the no-inference safeguard, but capture actual unit taluk, the official mapped zone, and mapping version rather than only a confirmation Boolean.
7. **Karnataka investment/timing (`KA-MICRO-R005/R006`, `KA-SMALL-R005/R006`):** To evaluate rather than defer these criteria, the product needs asset-level/investment evidence and relevant project approval, commencement, production, and subsidy-application dates. Do not synthesize any date.
8. **Current CGTMSE source reference:** The catalogue's existing `SRC-CGTMSE-SCHEME` points to a document updated 1 January 2025. The current CGTMSE site links a scheme document updated 1 April 2026. Refreshing the source record is a future data-governance change; no catalogue edit was made in this phase.
9. **ZED evidence provenance:** The ZED eligibility is directly supported by the official FAQ questions above. Keep scheme participation eligibility distinct from assessment/certification completion and from any applicant-specific subsidy calculation.

## Unresolved claims and exact evidence needed

| Claim / area | Status | Evidence needed to close |
|---|---|---|
| PMMY-R001 literal “income-generating” requirement and complete activity boundary | Partially verified | A current official scheme guideline or official circular that explicitly defines the requirement and permitted/excluded activity scope, with exact section/paragraph and effective date. The inspected DFS page establishes non-agricultural and allied-purpose wording but not a full taxonomy or the literal predicate. |
| CGTMSE-R002 actual applicant MLI/facility qualification | Partially verified | Current official MLI directory/record for the lender plus the applicable current facility rule/circular and borrower/facility-specific evidence. The FAQ and scheme PDF establish the mechanism, not the applicant's MLI or facility status. |
| Karnataka Micro/Small classification boundary | Partially verified | Official Government clarification of the incentive-specific ₹1 crore boundary, measurement date, asset scope, and how the policy class relates to or differs from current Udyam certification. |
| Karnataka positive activity scope for Micro/Small, especially services | Partially verified | The governing policy/operative-guideline clause or Department of Industries and Commerce clarification that states which Micro/Small activities qualify, how the section 6 service list's “Except Micro and Small” phrase applies, and the controlling negative list/ETP exception. |
| Karnataka individual new/additional fixed-asset qualification | Partially verified | Current Government Order/operative clause and applicable annexure specifying eligible and ineligible asset categories, valuation basis, expansion treatment, transition projects, and documentary proof. Then applicant asset invoices/certificates and investment dates would be required for a case-level result. |
| Karnataka project-specific timing and policy transition | Partially verified | The enabling Government Order and any subsequent amendments/clarifications, plus project approval, pipeline/effective-step, land/building-plan, investment, commercial-production, and claim-application dates for the applicant. |
| Karnataka applicant's exact zone | Verified | The rule/source is verified, but a case-level result requires the unit's official address/taluk and the corresponding entry in section 8's current table, preserving the table version/effective date. |

## Phase boundary

This report verifies eligibility claims only. It does not re-verify benefit rates/caps, documents, application URLs or full application procedures, and it makes no assessment of suppressed IPR. No status has been written back to `catalog.json`; implementation changes require a separate review and explicit authorization.
