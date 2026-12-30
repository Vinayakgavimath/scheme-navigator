# QA and test strategy

## Test coverage included
The unit tests cover PMMY routing, CGTMSE lender-mediated routing, ZED manufacturing checks, Karnataka Micro/Small classification and evidence handling, preservation of unknown states, and required activity validation. Catalogue tests cover schema validity, missing references and rule evidence, duplicate scheme IDs, suppressed scheme visibility and runtime loading.

## Required acceptance scenarios before a public pilot
1. Retail / trading business with no manufacturing answer: ZED must not be presented as a match.
2. Manufacturer with unknown Udyam status: ZED result must request more information.
3. CGTMSE with no lender identified: result must not imply direct application to CGTMSE.
4. Micro manufacturer in Karnataka with unknown taluk: Karnataka subsidy amount must not be estimated.
5. Small manufacturer with existing assets only and no new investment: capital subsidy must not be presented as a match under the encoded new-investment rule.
6. PMMY request above ₹10 lakh with prior Tarun repayment unknown: Tarun Plus condition must remain unknown.
7. User enters a negative loan amount through API: reject input.
8. Scheme source is stale or intake closed: suppress recommendation and show catalogue status.
9. Source link is unavailable: show a clear unavailable-source state and do not replace with an unverified third-party link.
10. Rule engine failure: fail closed with a neutral error, not a positive eligibility result.
11. Scenario 3 has an assumed/unverified Small classification: keep classification Unknown until explicitly verified against the current Udyam record.
12. Scenario 3 has manufacturing confirmed but eligible industrial activity and qualifying asset evidence missing: keep both checks Unknown.
13. Explicit No, Not sure, and Not provided inputs remain distinct; only explicit negative evidence yields Not satisfied.

## Manual review checklist
- Check every rule against the latest official source.
- Verify every amount, percentage, cap, effective date and category.
- Confirm that the exact application route is live.
- Check all user-facing copy for guarantee language.
- Verify keyboard access, labels, focus order, contrast and mobile layout during design.
- Review with a domain expert before public use.

## Current test status
Run `python -m unittest discover -s tests -v` from the project root. The test suite validates the current code, not government eligibility correctness. Domain-rule verification remains a separate required activity.
