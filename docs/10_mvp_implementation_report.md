# Scheme Navigator MVP Implementation Report

## Outcome

The MVP implementation provides a scheme-discovery step followed by a selected-scheme assessment, structured but low-sensitivity profile inputs, reproducible assessment records, and constrained explanations. The deterministic evaluator remains the only source of eligibility outcomes. No AI service, external API, persistent applicant database, subsidy estimate, or newly invented official scheme fact was added.

The implementation was performed against the existing Phase 0 baseline and the Phase 1 work present in the workspace. Changes remain uncommitted; no new rollback commit is claimed.

## Implemented capabilities

### Discovery and assessment

- Discovery now considers the applicant's stated support needs and basic profile, then links to scheme-specific assessment.
- Assessment can be run for an explicitly selected scheme while the existing `evaluate(profile)` interface remains available.
- The result view separates scheme information from the applicant's condition-by-condition assessment.
- A selected-scheme evaluation can be exported as a minimized JSON assessment record and replayed against a validated knowledge-base release.

### Rule and evidence behavior

- The existing three outcomes—Satisfied, Not satisfied, and Unknown—remain distinct.
- Rules requiring unresolved interpretation or additional official review remain blocked as Unknown; missing information is not treated as a failed condition.
- Rule conditions and results retain their rule IDs, source IDs, source fingerprints, verification status, and missing-input explanations.
- A PMMY Tarun Plus upper-bound check is represented as a typed declarative catalogue condition. No scheme benefit or source verification status was upgraded.
- Explanations use fixed templates and condition/source identifiers from the deterministic result. Free-form content cannot alter the evaluation.

### Scheme-specific handling and limitations

- **PMMY:** The amount-band check is encoded without changing the existing scheme benefit record. Business activity classification remains unconfirmed unless the supported rule evidence resolves it; user text alone does not establish official activity eligibility.
- **ZED:** Existing manufacturing and Udyam checks remain available. Self-reported answers are not represented as government-verified lookup results, and the application does not claim that certification was granted.
- **CGTMSE:** Discovery includes the credit-guarantee support need. Lender and facility inputs are captured separately, but user declarations do not establish MLI status, guarantee coverage, or compliance with all facility and borrower conditions. Those unresolved conditions remain Unknown/not evaluated.
- **Karnataka capital subsidies:** Schemes remain discoverable and structured site, activity, project, milestone, and asset inputs can be recorded. Disputed classification/activity interpretations and unimplemented zone, timing, and asset rules remain blocked. No subsidy amount or expansion calculation is produced.
- **MSME Innovative IPR:** It remains suppressed and is not included among active schemes.

### Knowledge-base releases and replay

- The runtime catalogue remains `scheme_navigator/knowledge_base/catalog.json`; release snapshots are immutable replay inputs, not a second runtime source of truth.
- Releases `v1.0.0`, `v1.1.0`, and `v1.2.0` load and validate against their manifests. Each release loader check verified the catalogue and schema SHA-256 values.
- Assessment records include release identity, catalogue/schema hashes, source-version fingerprints, evaluator version, the selected scheme, and the relevant minimized rule inputs.
- Source records remain distinct from eligibility decisions. Passing schema validation is not factual or official-source verification.

## Files changed or created

### Changed

- `README.md`
- `app.py`
- `docs/02_solution_architecture.md`
- `docs/03_data_and_rule_spec.md`
- `docs/04_qa_and_test_strategy.md`
- `docs/09_incremental_implementation_roadmap.md`
- `scheme_navigator/catalog.py`
- `scheme_navigator/engine.py`
- `scheme_navigator/knowledge_base/catalog.json`
- `scheme_navigator/knowledge_base/schema.json`
- `tests/test_app.py`
- `tests/test_catalog.py`
- `tests/test_engine.py`

### Created

- `docs/10_mvp_implementation_report.md`
- `scheme_navigator/assessment.py`
- `scheme_navigator/assessment_record.py`
- `scheme_navigator/discovery.py`
- `scheme_navigator/explanations.py`
- `scheme_navigator/profile.py`
- `scheme_navigator/release.py`
- `scheme_navigator/ui.py`
- `scheme_navigator/knowledge_base/assessment-record.schema.json`
- `scheme_navigator/knowledge_base/profile.schema.json`
- `scheme_navigator/knowledge_base/releases/v1.1.0/catalog.json`
- `scheme_navigator/knowledge_base/releases/v1.1.0/release.json`
- `scheme_navigator/knowledge_base/releases/v1.1.0/schema.json`
- `scheme_navigator/knowledge_base/releases/v1.2.0/catalog.json`
- `scheme_navigator/knowledge_base/releases/v1.2.0/release.json`
- `scheme_navigator/knowledge_base/releases/v1.2.0/schema.json`
- `tests/test_assessment_record.py`
- `tests/test_cgtmse.py`
- `tests/test_discovery.py`
- `tests/test_explanations.py`
- `tests/test_karnataka_inputs.py`
- `tests/test_profile.py`

## Validation results

- Full suite: `python -m unittest discover -s tests -v` — **70 tests passed**.
- Streamlit AppTest subset: `python -m unittest discover -s tests -p test_app.py -v` — **4 tests passed**.
- Manual local launch: Streamlit started in headless mode and returned **HTTP 200** from `http://127.0.0.1:8765`; the test server was stopped afterward.
- Release integrity: `v1.0.0`, `v1.1.0`, and `v1.2.0` each loaded, passed catalogue/schema validation, and matched the hashes recorded in their manifests.
- `git diff --check` — clean. Git emitted line-ending conversion warnings for some existing Markdown files, but no whitespace errors remained.

The AppTest run emits Streamlit's benign missing-`ScriptRunContext` warning when run in bare mode. It did not cause test failures.

## Remaining limitations and decisions

1. Several source claims and locators remain `needs_review`; catalog/schema validity does not establish factual accuracy. Continue official-document verification before changing those statuses or relying on disputed rule interpretations.
2. No live official lookup is available for Udyam, ZED, CGTMSE MLI status, facility coverage, or Karnataka zone/activity classifications. User-provided evidence is clearly distinguished from official verification.
3. Karnataka policy classification, positive activity scope/exclusions, site-to-zone mapping, effective date windows, qualifying fixed assets, and expansion calculations remain unresolved or unimplemented. These omissions intentionally produce Unknown rather than a favorable or adverse eligibility conclusion.
4. Assessment exports are user-initiated local files. The application does not persist applicant profiles or assessment history on a server.
5. Replay is deterministic for the supplied release and captured inputs, but future evaluator changes require a deliberately versioned evaluator and compatibility policy.
6. Explanations are constrained template output, not AI-generated text. No AI eligibility decision or external model integration was implemented.

## Scope boundary

The implementation does not activate disputed Karnataka rules, calculate Karnataka subsidy amounts, infer missing evidence, change scheme benefits, or treat a verified enterprise classification alone as proof of scheme eligibility. It does not add persistent storage or external integrations. The delivered work covers the MVP capabilities described above; it does not claim that the scheme catalogue is fully verified.
