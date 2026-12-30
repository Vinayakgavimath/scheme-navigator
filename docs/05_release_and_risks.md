# Release plan, risks and controls

## Release recommendation
Treat this build as an internal prototype. Do not publish it as a public eligibility service until source refresh, rule review, privacy, security and accessibility work is complete.

## High-priority risks
| Risk | Impact | Control |
|---|---|---|
| Scheme rule changes | Incorrect guidance | Source freshness monitoring, versioned rules, suppress stale records |
| Missing applicant details | False positive / false negative | Tri-state inputs and explicit unknown states |
| Karnataka zone/activity complexity | Misleading subsidy guidance | Require exact taluk, activity and operative guideline review; no calculation in MVP |
| Loan vs grant confusion | Financial harm | Explicitly label PMMY as loan and CGTMSE as lender guarantee |
| AI hallucination | Unsupported claims | Rules-first decisioning; future LLM limited to grounded explanation |
| Personal/business data exposure | Privacy harm | Minimise collection, encrypt, restrict access, define retention and consent before production |
| Unofficial or dead links | User confusion | Official-source allowlist and automated/manual link checks |

## Before pilot
- Domain expert review of every active rule.
- Confirm current scheme intake and source freshness.
- Add privacy notice, consent, data retention and deletion process.
- Add secure API, input validation, rate limiting and audit logging.
- Create admin review workflow for catalogue changes.
- Add accessibility and responsive design.
- Establish user support and correction process.

## Launch gates
- Zero critical unsupported claims in the adversarial test set.
- 100% of live scheme records have official sources and checked dates.
- All critical rules have a named reviewer and version.
- No live scheme appears when intake status is unknown or stale.
- User testing shows that people understand the difference between potential match and approval.
