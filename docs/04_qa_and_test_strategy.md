# QA and test strategy

## Test coverage included
The automated suite covers profile/evidence schema validation, backward-compatible engine inputs, three-state conditions, activity/classification safeguards, PMMY boundaries, ZED self-report disclosure, CGTMSE's unevaluated lender/facility conditions, Karnataka's blocked rules, discovery/detail/assessment separation, source/release fingerprints, deterministic replay, constrained explanation output, and Streamlit AppTest submissions.

Catalogue tests validate source/rule references, duplicate IDs, claim evidence, active/suppressed visibility, both preserved v1.0.0 and current v1.2.0 release hashes, and the fact that current blocked-rule changes did not rewrite benefits, documents, application steps, or existing sources. Profile tests validate nested entity links and prevent nested self-reports from being marked verified.

## Required acceptance scenarios
1. Retail / trading business with no manufacturing answer: ZED must not be presented as a match.
2. Manufacturer with unknown Udyam status: ZED result must request more information.
3. CGTMSE with unknown MLI status, incomplete facility information, or self-reported guarantee acceptance: do not infer eligible coverage.
4. Micro/Small manufacturer in Karnataka with unknown taluk: classification/activity/zone/asset/timing remain Unknown; no subsidy amount is estimated.
5. Small manufacturer with existing assets only and no new investment: do not infer Karnataka eligibility from classification or activity text.
6. PMMY request above ₹10 lakh with prior Tarun repayment unknown: Tarun Plus condition must remain unknown.
7. User enters a negative loan amount through API: reject input.
8. Scheme source is stale or intake closed: suppress recommendation and show catalogue status.
9. Source link is unavailable: show a clear unavailable-source state and do not replace with an unverified third-party link.
10. Rule engine failure: fail closed with a neutral error, not a positive eligibility result.
11. Scenario 3 has an assumed/unverified Small classification: keep classification Unknown until explicitly verified against the current Udyam record.
12. Scenario 3 has manufacturing confirmed but eligible industrial activity and qualifying asset evidence missing: keep both checks Unknown.
13. Explicit No, Not sure, and Not provided inputs remain distinct; only explicit negative evidence yields Not satisfied.
14. Retail seeking a ₹5 lakh working-capital loan: discovery suggests loan routes without eligibility labels.
15. Garment manufacturer seeking machinery support: ZED may be suggested, but certification/portal status is not inferred.
16. Small manufacturer planning expansion: Karnataka remains a conditional route; project/site/asset data do not resolve blocked policy interpretations.
17. Provider output that changes a status, selects an unverified claim, invents a source/URL, or includes malformed structured data is rejected; deterministic explanation is shown.
18. Exported assessment record contains only selected-scheme rule inputs, passes hash/schema validation, and replays to the same rule outcomes.
19. Groq calls occur only after an explicit UI action and Free-tier confirmation; missing configuration, HTTP 429, and timeout use fallback without retries.
20. A follow-up question with no verified catalogue basis is refused with the catalogue-not-established response.

## Optional AI explanation verification
- Provider interactions are mocked in all automated tests; tests never issue live API calls.
- Validate structured fields, condition-state preservation, verified benefit/document/step references, source-ID allowlists, and rejection of model-supplied URLs.
- Confirm missing API configuration and provider failures preserve the deterministic outcome and explanation.
- `tests/data/ai_explanation_scenarios.json` records synthetic Potential match, More information needed, and Not a match engine outcomes. It is a regression fixture only, not real-user validation or a factual quality benchmark.
- AI output quality beyond the enforceable structural and reference checks has not been validated with users. Users must review catalogue sources; deterministic outcomes are never delegated to the model.

## Manual review checklist
- Check every rule against the latest official source.
- Verify every amount, percentage, cap, effective date and category.
- Confirm that the exact application route is live.
- Check all user-facing copy for guarantee language.
- Verify keyboard access, labels, focus order, contrast and mobile layout during design.
- Review with a domain expert before public use.

## Current test status
Run `python -m unittest discover -s tests -v` from the project root. The Streamlit AppTest exercises an ordinary ZED path and a Karnataka site/project path, including the absence of an estimated subsidy.

The test suite validates application behavior and data integrity, not government eligibility correctness. Catalogue records retain their verification statuses; PMMY activity, detailed CGTMSE conditions, and disputed Karnataka interpretations remain unresolved until manual official-source review.
