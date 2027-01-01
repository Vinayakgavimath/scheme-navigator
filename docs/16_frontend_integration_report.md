# Scheme Navigator frontend integration implementation report

## 1. Final architecture

Scheme Navigator now has one public application origin when deployed:

- React/Vite builds the approved Figma Make frontend into `make-prototype/dist`.
- Starlette and Uvicorn serve `/api/v1/*` and, when a production build exists,
  serve the React bundle from `make-prototype/dist`.
- Vite development mode proxies `/api` to a local Uvicorn server.
- The existing Streamlit application remains available through `app.py`.
- The Python catalogue, discovery function, deterministic engine, explanation
  layer, Groq provider, assessment-record helpers, and release snapshots remain
  the backend authority.

No applicant database or authentication was introduced.

## 2. Frontend integration

The React frontend uses a typed API client in
`make-prototype/src/api.ts`. The client provides typed catalogue, discovery,
assessment, explanation, follow-up, record creation, and replay requests.

`make-prototype/src/profileAdapter.ts` converts the existing React session profile
to the Python profile contract. It preserves Not provided, Not sure, Yes, No,
unverified, and browser-only Udyam-number boundaries. It deliberately does not
infer:

- verified enterprise classification;
- income-generating activity;
- qualifying Karnataka industrial activity;
- qualifying fixed assets;
- participating-lender or facility status;
- Karnataka policy zone;
- guideline or investment timing confirmation.

The frontend scheme slugs remain presentation aliases:

- `mudra` → `IN-CENTRAL-001`
- `cgtmse` → `IN-CENTRAL-002`
- `zed` → `IN-CENTRAL-003`
- `micro` → `KA-STATE-001`
- `small` → `KA-STATE-002`

The scheme display uses API catalogue summaries and details. The frontend
assessment cache in `make-prototype/src/schemes.ts` is presentation-only and
contains no independent eligibility rule evaluator.

The following UI areas now request Python data:

- Discovery catalogue and multiple support needs;
- Preliminary eligibility conditions and overall assessment status;
- Scheme detail catalogue facts, benefits, documents, steps, and sources;
- Assessment AI explanation and follow-up;
- Assessment-record export.

Loading and API-unavailable states are displayed without replacing or silently
breaking the existing Figma layout.

## 3. Backend integration

`scheme_navigator/api.py` delegates to existing domain modules:

- `scheme_details()` and `active_runtime_schemes()` for catalogue operations;
- `discover()` for route discovery;
- `assess_selected()` for deterministic eligibility;
- `explain_assessment()` and `answer_follow_up()` for constrained explanations;
- `GroqChatCompletionProvider` for an explicitly enabled Groq request;
- `create_assessment_record()`, `serialize_assessment_record()`, and
  `replay_assessment()` for exported records and replay.

The API does not contain duplicated eligibility rules.

## 4. API endpoints

The implemented endpoints are:

- `GET /api/v1/health`
- `GET /api/v1/schemes`
- `GET /api/v1/schemes/{scheme_id}`
- `POST /api/v1/discovery`
- `POST /api/v1/assessments`
- `POST /api/v1/assessments/{scheme_id}/explanation`
- `POST /api/v1/assessments/{scheme_id}/follow-up`
- `POST /api/v1/assessment-records`
- `POST /api/v1/assessment-records/replay`

Contract details and local startup examples are documented in
`docs/15_backend_api.md`.

## 5. AI integration

Groq remains server-side and is not invoked unless the React user explicitly
confirms the optional Free-tier request. The API provider is created from
`GROQ_API_KEY` and `GROQ_MODEL` environment variables only. Invalid, unavailable,
or disabled provider state falls back to existing deterministic explanations.
Follow-up answers use the existing source and claim allowlist validators.

## 6. Assessment-record integration

Record creation recomputes the assessment on the server and uses the existing
minimized profile and immutable release fingerprints. React downloads the
serialized record as JSON. Replay is fail-closed and rejects incompatible,
tampered, mismatched, or invalid records.

## 7. Visual design preservation

The existing React source, classes, visual hierarchy, navigation, sidebar,
drawer, cards, forms, dialogs, and responsive breakpoints were preserved.
Only integration and loading/error panels were added. No actual Figma screenshot
comparison was performed in this implementation cycle, so exact visual parity
cannot be claimed.

## 8. Tests and validation

Executed:

- Full Python suite: 122 tests passed.
- New API contract suite: 17 tests passed.
- React TypeScript check: passed.
- React production build: passed.
- Python compileall: passed.
- Same-origin Uvicorn smoke test:
  `/api/v1/health` returned HTTP 200 and `/` returned the React app HTTP 200.
- Streamlit smoke test: health and root returned HTTP 200.
- `git diff --check`: passed.
- Historical release hashes: exercised by the existing assessment-record tests
  and replay tests in the full Python suite.

Not claimed:

- No physical-browser screenshot or responsive interaction suite was run.
- No external hosting account was provisioned.
- No production deployment was performed.
- No React test runner is currently declared in `package.json`.

## 9. Files changed

Modified:

- `scheme_navigator/api.py`
- `tests/test_api.py`
- `docs/15_backend_api.md`
- `make-prototype/package.json`
- `make-prototype/src/App.tsx`
- `make-prototype/src/schemes.ts`
- `make-prototype/vite.config.ts`

Created:

- `make-prototype/src/api.ts`
- `make-prototype/src/profileAdapter.ts`
- `Dockerfile`
- `.dockerignore`
- `render.yaml`
- `docs/16_frontend_integration_report.md`

The pre-existing untracked `docs/14_figma_design_audit.md` was left untouched.
No commit or merge was created.

## 10. Deployment instructions

The included Dockerfile builds React and runs Uvicorn. `render.yaml` provides a
practical Render web-service declaration. Configure server-only:

- `GROQ_API_KEY`
- `GROQ_MODEL`
- optional `GROQ_API_BASE_URL`
- optional `SCHEME_NAVIGATOR_CORS_ORIGINS`

For same-origin production, keep `VITE_API_BASE_URL` unset. Use only loopback or
a trusted reverse proxy for local development.

## 11. Remaining limitations

- React sign-in, sign-up, and reset remain honest previews.
- No applicant database or authentication is implemented.
- Browser-only profile and bookmark state remain sessionStorage-based.
- React assessment and replay import UI are not fully exposed in a dedicated
  replay form; server replay is available by API.
- No browser automation or screenshot baseline was run for desktop/mobile.
- External deployment, TLS, DNS, and secret provisioning require authorization.
