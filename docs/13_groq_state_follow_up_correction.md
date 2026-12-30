# Groq State and Follow-up Validation Correction

## Defects and fixes

1. **Stale assessment state across navigation.** Selecting another scheme could leave the prior assessment and AI results in session state. Scheme selection now invalidates all four assessment/AI state entries and closes the assessment view. Profile submissions and assessment submissions also clear them before validation. Result rendering additionally checks that the result belongs to the currently selected scheme. Rerendering the same scheme preserves current state.
2. **Incomplete follow-up source coverage.** Validation previously accepted a response that cited only some selected claims' sources. It now requires every selected verified claim's source to be returned and rejects sources that do not support any selected claim. Claim IDs remain limited to verified claims, source IDs remain catalogue-allow-listed, and numeric answer content must remain present in the selected claim text. Unsupported questions still use the fixed catalogue-not-established answer; displayed URLs continue to come from validated catalogue records.

## Regression coverage

- AppTests cover changing schemes, preserving state on same-scheme rerender, and clearing previous assessment and AI state after an invalid assessment submission. Existing profile restoration and assessment-flow tests remain passing.
- Follow-up tests cover one and multiple supported claims, omitted and unrelated sources, fabricated sources, unverified claims, and unsupported numeric content.

## Validation results

- Complete unittest discovery: **105 passed**.
- Streamlit AppTests: **10 passed**.
- Catalogue/schema and release integrity tests: **16 passed**, including historical release manifest hashes.
- Python syntax compilation: **20 project Python files passed**.
- `git diff --check`: **passed**.

No live Groq request was made. Eligibility rules, deterministic assessment behavior, catalogue records, and historical releases were not changed. No API key was emitted by the tests or added to source. Streamlit's standard bare-mode `ScriptRunContext` warnings appeared during AppTests; they did not cause test failures.

## Remaining limitations

Free-tier model availability, account quotas, and provider responses still cannot be validated without a user-configured Groq account. AppTest verifies state and mocked provider behavior, not live provider behavior.
