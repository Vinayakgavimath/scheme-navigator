# Scheme Navigator

Scheme Navigator is a rules-first Streamlit MVP for discovering government support routes and reviewing preliminary, source-traceable scheme conditions for Indian micro and small businesses. Discovery is not an eligibility decision, lender approval, guarantee, or subsidy entitlement.

## Run locally

Requires Python 3.10 or later.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`.

## Product flow

1. **Business profile and discovery:** enter broad activity, state, optional self-reported Udyam information, manufacturing status, and a support need.
2. **Route review:** inspect a shortlist of possible routes, filter by support type, and view recorded benefits, activities, documents, steps, sources, and their verification status.
3. **Scheme-specific assessment:** opt into the selected route's additional questions. Answers and structured site/project/lender/facility facts remain in Streamlit session memory.
4. **Results and export:** review each deterministic condition as Satisfied, Not satisfied, or Unknown, its evidence provenance, missing information, and source references. An explicit download exports a minimized assessment record with release fingerprints; there is no server-side profile database.

Karnataka site, activity, project, milestone, and asset records are captured for future review but do not activate disputed rules. The app does not infer a zone, assign Karnataka policy classification, calculate expansion ratios, or estimate a Karnataka subsidy. CGTMSE's MLI, facility, limits, security, borrower/account, lodgement, and acceptance components remain visibly unevaluated until current official evidence and reviewed operators are available.

## Scheme boundaries

- **PMMY:** a lender-decided loan, not a grant. Recorded Shishu/Kishor/Tarun/Tarun Plus bands are shown with their catalogue verification status. Tarun Plus is above ₹10 lakh and up to ₹20 lakh and requires successful repayment of an earlier Tarun loan when applicable. Activity eligibility remains Unknown because the current catalogue has no sufficiently reviewed activity classifier.
- **CGTMSE:** a lender-mediated credit guarantee, not direct lending. A lender name or self-reported MLI check does not establish facility eligibility or coverage.
- **ZED:** manufacturing MSME participation and Udyam answers remain distinct from an official portal lookup or completed certification. The app performs no live registration check.
- **Karnataka Micro and Small capital-subsidy routes:** discoverable, but disputed classification, activity, zone, qualifying-asset, and timing conditions remain Unknown. No subsidy amount is calculated.
- **MSME Innovative IPR:** remains suppressed from discovery and matching.

The knowledge-base source dates and verification statuses are research metadata, not proof that every claim is current or officially established. Check each record and its linked official source before relying on it.

## Deterministic results and explanations

The rules engine is the sole authority for condition statuses. Missing, stale, unresolved, or insufficient evidence remains Unknown; a self-reported answer is not represented as a platform-verified fact. The optional explanation interface is disabled by default and has no live model/provider configured. The UI uses deterministic templates. A future provider can only select approved status-specific templates and source IDs; it cannot return arbitrary prose, change statuses, or add citations.

## Privacy and data handling

- No authentication, server-side customer database, or automatic profile retention.
- The structured profile is held in Streamlit session state.
- The MVP does not request PAN, Aadhaar, bank-account numbers, statements, document uploads, or exact asset amounts for unresolved Karnataka calculations.
- Assessment export is user-initiated and includes only rule inputs needed to replay that scheme's result, assessment conditions, catalogue/schema release hashes, evaluator version, and referenced source fingerprints.

## Knowledge base and versions

- `scheme_navigator/knowledge_base/catalog.json` is the current runtime catalogue.
- `scheme_navigator/knowledge_base/schema.json` validates typed scheme records and fixed declarative operators.
- `scheme_navigator/knowledge_base/profile.schema.json` validates profile answers, provenance, and structured business entities.
- Immutable catalogue releases are stored under `scheme_navigator/knowledge_base/releases/`. The original `v1.0.0` snapshot is preserved; `v1.1.0` and current `v1.2.0` are separately hash-checked releases.
- `scheme_navigator/release.py` verifies release manifests. Assessment records carry exact catalogue/schema hashes and fingerprints of the sources referenced by the selected scheme. No release snapshot replaces the active runtime catalogue.

## Tests and checks

Run the complete unit, schema, release, scenario, and Streamlit AppTest suite:

```powershell
python -m unittest discover -s tests -v
```

Run only the Streamlit interaction smoke tests:

```powershell
python -m unittest discover -s tests -p test_app.py -v
```

Start the application for a manual checkpoint:

```powershell
streamlit run app.py
```

Automated coverage includes PMMY amount boundaries and conditional Tarun Plus repayment, ZED self-report disclosure, CGTMSE limits and Unknown states, Karnataka disputed-rule boundaries, structured profile validation, suppressed IPR, assessment replay, constrained explanation output, and ordinary Streamlit submissions.

## Project structure

- `app.py`: Streamlit entry point.
- `scheme_navigator/profile.py`: typed in-memory answer/evidence contract and compatibility adapter.
- `scheme_navigator/discovery.py`: low-sensitivity route discovery without eligibility outcomes.
- `scheme_navigator/assessment.py`: selected-scheme details and assessment orchestration.
- `scheme_navigator/engine.py`: deterministic three-state eligibility evaluation.
- `scheme_navigator/assessment_record.py`, `release.py`: explicit minimized export, release hashes, and replay.
- `scheme_navigator/explanations.py`: deterministic explanation and constrained, disabled-by-default provider interface.
- `scheme_navigator/ui.py`: Streamlit profile, discovery, details, and assessment components.
- `scheme_navigator/knowledge_base/`: catalogue, schemas, and immutable releases.
- `tests/`: catalogue, rules, profile, discovery, assessment, explanation, and UI tests.
- `docs/`: product, architecture, data/rules, QA, research, and implementation report.

## Known limitations

No live Udyam, CGTMSE MLI, or Karnataka zone lookup is configured. Current catalogue facts retain their original verification states; structural validation does not upgrade them. PMMY activity classification, detailed CGTMSE facility/borrower criteria, and disputed Karnataka policy interpretations require further official-source review. No live AI provider is connected.
