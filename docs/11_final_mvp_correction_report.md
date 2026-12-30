# Final MVP Correction Report

## Outcome

The deterministic Scheme Navigator MVP now explains which collected CGTMSE and Karnataka details are not evaluated, gives users a precise description of the optional assessment export, and restores entered scheme-specific details when an assessment form is reopened. Catalogue validation now checks claim/source/evidence links and source-check dates for the v1.3.0 catalogue while allowing unresolved claims to remain under review.

No eligibility operators, scheme criteria, rates, benefits, or existing verification statuses were changed in this correction cycle. No AI provider, external service, database, or applicant-profile persistence was added. Existing uncommitted catalogue research was retained.

## Product and UI corrections

- CGTMSE results identify lender and facility details as contextual declarations, not proof of eligible MLI status, a CGTMSE agreement, covered facility, guarantee limits, lodgement, or acceptance. The existing list of unevaluated components remains visible.
- Karnataka results explain that site, project, milestone, and asset entries do not resolve classification, eligible activity, official zone, qualifying investment, or policy timing. Existing Unknown outcomes and the no-subsidy-calculation safeguard remain unchanged.
- CGTMSE and Karnataka forms restore their saved structured values when reopened, avoiding unnecessary re-entry.
- Discovery rejects empty or whitespace-only business-activity submissions with a visible validation message. Invalid assessment dates clear an older result so a stale result is not shown beside a failed submission.
- The export is labeled as a minimized assessment record, not a profile backup. Before download, the UI states when it is offered, the included rule inputs/evidence/result and release/source/evaluator fingerprints, and excluded unrelated answers, unused entity records, and session state. The file is generated for the explicit download action and is not sent to an external service.
- The result view displays catalogue release, schema, and evaluator versions.

## Catalogue evidence governance and release

The current catalogue adds claim-linked evidence records for 30 user-facing records already marked verified: six benefits, nine activities, three documents, and twelve application steps. These records point to the existing official source IDs and locators; they do not upgrade source-level verification. Claims already marked `needs_review` remain unresolved and retain their review or uncertainty notes.

The v1.3.0 validator:

- Requires every eligibility rule to retain its evidence record.
- Requires verified benefit, activity, document, and application-step claims to have a source locator and matching verified evidence linked to the same source.
- Checks that linked evidence and claim-level verification statuses agree, while allowing claim status to differ from the source record's overall status.
- Requires unresolved claims to have a review/uncertainty note and validates source checked dates against the catalogue as-of date.
- Applies the expanded checks only to v1.3.0 and later. Historical v1.0.0-v1.2.0 releases remain loadable without modifying their contents.
- Allows unresolved non-rule claims without a positive evidence record when their existing source reference and review note remain present.

The catalogue is versioned as 1.3.0 with source as-of date 2026-12-30. A new immutable v1.3.0 release was created; its schema is unchanged at 1.1.0. Existing release snapshots were not edited.

## Files changed or created

### Changed

- `README.md`
- `scheme_navigator/catalog.py`
- `scheme_navigator/knowledge_base/catalog.json`
- `scheme_navigator/ui.py`
- `tests/test_app.py`
- `tests/test_assessment_record.py`
- `tests/test_catalog.py`

The current `catalog.json` already contained uncommitted research changes from the preceding verification task. Those changes were preserved; this correction added claim-evidence links and the v1.3.0 version/as-of metadata.

### Created

- `docs/11_final_mvp_correction_report.md`
- `scheme_navigator/knowledge_base/releases/v1.3.0/catalog.json`
- `scheme_navigator/knowledge_base/releases/v1.3.0/schema.json`
- `scheme_navigator/knowledge_base/releases/v1.3.0/release.json`

No engine, entry-point, profile schema, or historical release file was changed.

## Scenarios and regression coverage

- **Retail shop exploring a loan/working-capital route:** discovery returns PMMY and CGTMSE; PMMY activity remains Unknown and CGTMSE remains lender-mediated with unevaluated guarantee conditions.
- **Garment manufacturer in Karnataka exploring machinery/technology support:** ZED and both Karnataka routes remain discoverable; the ZED assessment does not promote a self-report to official Udyam verification, and suppressed IPR remains absent.
- **Small manufacturer expanding production:** the Karnataka Small route remains available for review, unresolved classification/activity/zone/asset/timing conditions remain Unknown, and no subsidy amount is produced.
- All five active schemes return selected-scheme assessments; the suppressed IPR scheme remains unavailable.
- Additional UI coverage includes empty input, invalid-date handling, export disclosure, and saved site/project values. Catalogue tests cover verified claim evidence, source references, checked dates, status consistency, unresolved records, and all release hashes.

## Validation results

- Baseline before this correction: `python -m unittest discover -s tests -v` — **70 tests passed**.
- Final full suite: `.venv\Scripts\python.exe -B -m unittest discover -s tests -v` — **78 tests passed**.
- AppTest subset: `.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_app.py -v` — **6 tests passed**.
- Python syntax compilation: **19 Python files compiled successfully** without writing bytecode.
- Catalogue/release validation: **v1.0.0, v1.1.0, v1.2.0, and v1.3.0** loaded and matched their manifest hashes. The runtime catalogue equals the v1.3.0 snapshot.
- v1.3.0 catalogue SHA-256: `519c58c0398fc679559cf6dcedde8a70c1fcaca92e0607a39cac22e14381f613`.
- v1.3.0 schema SHA-256: `3eba3340c7ec58eb0055867f42341fcfdb996d5fbbcb9a0b28d160cfbeafb3df`.
- Manual application checkpoint: Streamlit returned **HTTP 200** at `http://127.0.0.1:8765`; a live Karnataka assessment completed in the browser. The desktop start screen and a 390-CSS-pixel mobile start/result layout were reviewed; mobile page width matched the viewport, with no horizontal overflow. The smoke-test server was stopped afterward.
- `git diff --check` — passed.
- Streamlit AppTest emitted its normal bare-mode `ScriptRunContext` warnings; all tests passed without uncaught application exceptions.

## Remaining limitations

- Source and claim verification remain separate. Existing source-level freshness uncertainty, PMMY activity classification, CGTMSE borrower/facility conditions, and disputed Karnataka rules remain unresolved.
- No live Udyam, ZED, CGTMSE MLI, or Karnataka zone lookup is configured. User-entered information remains self-reported.
- The export intentionally omits structured site/project/lender/facility details that are not inputs to the selected scheme's rules; it is not a full profile backup or assessment-history database.
- The browser layout check covered the current desktop viewport and a 390-pixel mobile viewport, not a full device/browser matrix.
- No commit was created.
