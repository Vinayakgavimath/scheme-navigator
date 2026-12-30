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
4. **Results and export:** review each deterministic condition as Satisfied, Not satisfied, or Unknown, its evidence provenance, missing information, and source references. CGTMSE and Karnataka results distinguish information collected for context from information actually used to evaluate a rule. The optional JSON download is a minimized assessment record, not a full profile backup; the UI names its included and excluded data and displays its release and evaluator versions.

Karnataka site, activity, project, milestone, and asset records are captured for future review but do not activate disputed rules. The app does not infer a zone, assign Karnataka policy classification, calculate expansion ratios, or estimate a Karnataka subsidy. CGTMSE's MLI, facility, limits, security, borrower/account, lodgement, and acceptance components remain visibly unevaluated until current official evidence and reviewed operators are available.

## Scheme boundaries

- **PMMY:** a lender-decided loan, not a grant. Recorded Shishu/Kishor/Tarun/Tarun Plus bands are shown with their catalogue verification status. Tarun Plus is above ₹10 lakh and up to ₹20 lakh and requires successful repayment of an earlier Tarun loan when applicable. Activity eligibility remains Unknown because the current catalogue has no sufficiently reviewed activity classifier.
- **CGTMSE:** a lender-mediated credit guarantee, not direct lending. A lender name or self-reported MLI check does not establish facility eligibility or coverage.
- **ZED:** manufacturing MSME participation and Udyam answers remain distinct from an official portal lookup or completed certification. The app performs no live registration check.
- **Karnataka Micro and Small capital-subsidy routes:** discoverable, but disputed classification, activity, zone, qualifying-asset, and timing conditions remain Unknown. No subsidy amount is calculated.
- **MSME Innovative IPR:** remains suppressed from discovery and matching.

The knowledge-base source dates and verification statuses are research metadata, not proof that every claim is current or officially established. Check each record and its linked official source before relying on it.

## Deterministic results and optional AI explanations

The rules engine remains the sole authority for scheme outcomes and condition statuses. Missing, stale, unresolved, or insufficient evidence remains Unknown; a self-reported answer is not represented as platform-verified. The deterministic explanation is always available.

An optional Groq Chat Completions explanation and selected-scheme follow-up are available only after the user clicks the corresponding action and confirms Free-tier use. AI output cannot change the displayed result or condition states. The app validates its structured response, limits cited benefits/documents/steps to verified catalogue records, rejects unknown source IDs and model-generated URLs, and renders source links from the catalogue. Unverified catalogue records remain explicitly marked and are not presented as confirmed. Invalid output, unavailable keys/models, quota/rate limits, timeouts, or provider outages fall back to deterministic text; there is one request per user action, with no retry loop, paid fallback, model switching, web search, or tools.

### Configure Groq Free tier (optional)

No API key or model is required to run the application or its tests. The Groq client uses Python's standard library; no SDK or extra dependency is installed.

1. Create a Groq account and API key in the [Groq Console](https://console.groq.com/keys). Keep the key in a password manager and configure it as the `GROQ_API_KEY` environment variable through your operating system's user environment settings. Do not put it in source, a committed `.env`, Streamlit session state, logs, screenshots, or exports. The app reads it only when an AI action is clicked.
2. Check the current model list and your account's usage/limits in the [Groq supported models documentation](https://console.groq.com/docs/models) and Groq Console. Set `GROQ_MODEL` to the exact model ID that is currently available to your Free account. Scheme Navigator intentionally has no default model and does not determine whether an account/model is free; verify this yourself and do not enable paid billing.
3. Optionally set `GROQ_API_BASE_URL`. It defaults to `https://api.groq.com/openai/v1`; custom paths must remain on the official `api.groq.com` HTTPS host.
4. Start a new PowerShell session after setting the user environment variables, then run:

```powershell
streamlit run app.py
```

In the app, confirm that you selected a Free-tier model before generating an explanation or asking a follow-up. Free-tier model availability, rate limits, and quotas are account/model-specific and can change. Scheme Navigator never configures billing or automatic upgrades. Without a key, the ordinary application remains fully usable and AI actions show deterministic fallback.

The explicit AI action sends only the selected scheme's assessment outcome and conditions, rule-used profile facts, relevant catalogue records and source metadata, plus the follow-up question if one was submitted. It excludes unrelated profile fields, applicant evidence descriptions/references, full profile exports, and session history. No request is made during startup, discovery, assessment evaluation, or ordinary rendering. Do not include personal or confidential details in a follow-up.

## Privacy and data handling

- No authentication, server-side customer database, or automatic profile retention.
- The structured profile is held in Streamlit session state.
- The MVP does not request PAN, Aadhaar, bank-account numbers, statements, document uploads, or exact asset amounts for unresolved Karnataka calculations.
- Assessment export is user-initiated and is not a full profile backup. It includes only answers referenced by the selected scheme's rules and their linked evidence, the result, catalogue/schema release hashes, evaluator version, and referenced source fingerprints. It excludes unrelated profile answers, structured site/project/lender/facility entries not used by those rules, and browser session state.

## Knowledge base and versions

- `scheme_navigator/knowledge_base/catalog.json` is the current runtime catalogue.
- `scheme_navigator/knowledge_base/schema.json` validates typed scheme records and fixed declarative operators.
- `scheme_navigator/knowledge_base/profile.schema.json` validates profile answers, provenance, and structured business entities.
- Immutable catalogue releases are stored under `scheme_navigator/knowledge_base/releases/`. The original `v1.0.0`, `v1.1.0`, and `v1.2.0` snapshots are preserved; current `v1.3.0` is a separately hash-checked release.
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

Automated coverage includes PMMY amount boundaries and conditional Tarun Plus repayment, ZED self-report disclosure, CGTMSE limitations and Unknown states, Karnataka disputed-rule boundaries, structured profile validation, suppressed IPR, assessment replay, source/evidence coverage across user-facing catalogue claims, mocked Groq structured output/fallback/security cases, and Streamlit scenario, empty-input, validation-error, export, and result-rendering paths. No automated test makes a live provider request. `tests/data/ai_explanation_scenarios.json` contains synthetic Potential match, More information needed, and Not a match cases; it is an engineering regression dataset, not real-user validation.

## Project structure

- `app.py`: Streamlit entry point.
- `scheme_navigator/profile.py`: typed in-memory answer/evidence contract and compatibility adapter.
- `scheme_navigator/discovery.py`: low-sensitivity route discovery without eligibility outcomes.
- `scheme_navigator/assessment.py`: selected-scheme details and assessment orchestration.
- `scheme_navigator/engine.py`: deterministic three-state eligibility evaluation.
- `scheme_navigator/assessment_record.py`, `release.py`: explicit minimized export, release hashes, and replay.
- `scheme_navigator/explanations.py`: minimized grounded context, deterministic explanation, structured response validation, source validation, and follow-up refusal/fallback behavior.
- `scheme_navigator/groq_provider.py`: optional one-request Groq client using `urllib`; it requires explicit API-key and model configuration and has no model or provider fallback.
- `scheme_navigator/ui.py`: Streamlit profile, discovery, details, and assessment components.
- `scheme_navigator/knowledge_base/`: catalogue, schemas, and immutable releases.
- `tests/`: catalogue, rules, profile, discovery, assessment, explanation, and UI tests.
- `docs/`: product, architecture, data/rules, QA, research, and implementation report.

## Known limitations

No live Udyam, ZED, CGTMSE MLI, or Karnataka zone lookup is configured. Claim-level verification remains separate from the source record's overall freshness/verification status; structural validation does not upgrade either status. PMMY activity classification, detailed CGTMSE facility/borrower criteria, and disputed Karnataka policy interpretations require further official-source review. AI can still produce inaccurate language despite structured validation; deterministic results and catalogue records remain authoritative, and users must inspect official sources. The app cannot verify Groq plan/billing status or guarantee current Free-tier availability. No live API request has been validated as part of this implementation.
