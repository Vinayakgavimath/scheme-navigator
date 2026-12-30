# Scheme Navigator | Complete pre-design handoff

## What this is
A rules-first working MVP for discovering a limited set of Central Government and Karnataka schemes relevant to micro and small businesses. This is the complete product and engineering handoff before visual design. The interface is deliberately functional and unstyled. Do not treat it as the final visual experience.

## Run locally (Windows 11)
1. Install Python 3.10 or later.
2. Extract this folder.
3. Open PowerShell in the project folder.
4. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
5. Install dependencies and start the app:
   ```powershell
   pip install -r requirements.txt
   streamlit run app.py
   ```
6. Open the local URL printed by Streamlit, normally `http://localhost:8501`.

## Run regression tests
```powershell
python -m unittest discover -s tests -v
```

## Run the application smoke test
The automated smoke test uses Streamlit's in-process `AppTest`; it renders the form, submits an ordinary business activity, and checks that results appear without an uncaught exception.
```powershell
python -m unittest discover -s tests -p test_app.py -v
```

## Verify the catalogue snapshot
The catalogue tests also verify the recorded SHA-256 hashes and validate the immutable v1.0.0 snapshot against its schema.
```powershell
python -m unittest discover -s tests -p test_catalog.py -v
```

For a manual working-app checkpoint, start Streamlit and open the local URL it prints:
```powershell
streamlit run app.py
```

## Product boundaries
- Preliminary discovery only. No eligibility guarantee, loan approval, subsidy assurance, legal advice or financial advice.
- Rules engine is deterministic. AI is not used to decide eligibility.
- Unknown inputs remain Unknown. The engine must not convert missing data into a negative or positive result.
- PMMY is lending, not a grant. Tarun Plus requires successful repayment of a previous Tarun loan.
- CGTMSE is a guarantee route through a participating lender, not direct lending.
- ZED is certification support, not machinery funding.
- Karnataka capital subsidy requires exact taluk/zone, eligible activity, asset, timing and operative-rule checks. The MVP intentionally does not calculate an amount.
- MSME Innovative IPR is suppressed from live matching pending revalidation.

## Current limitations
- No authentication, database, document upload, audit log, admin console, scheme update pipeline or production monitoring.
- No LLM integration. This is intentional: first prove deterministic routing and safe output behaviour. Any future AI explanation layer must only paraphrase rule outputs and source excerpts.
- Scheme knowledge base is a versioned research snapshot. Check each record's verification status and source dates before public release.
- Karnataka eligibility is not fully encoded. Unknown is the correct result until all operative criteria are available and tested.

## Package contents
- `app.py`: working Streamlit intake and results experience.
- `scheme_navigator/engine.py`: deterministic evaluation logic.
- `scheme_navigator/knowledge_base/catalog.json`: versioned scheme, rule, benefit, activity, document, application-step, source and evidence records.
- `scheme_navigator/knowledge_base/schema.json`: structural schema for the knowledge base.
- `tests/`: eligibility and catalogue validation tests.
- `docs/`: product, architecture, data, QA, release and design handoff documents.
- `research_inputs/`: copies of the existing PRD, scheme master and synthetic test pack.
