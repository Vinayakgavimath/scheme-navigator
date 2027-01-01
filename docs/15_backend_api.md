# Scheme Navigator local HTTP API

The API is a stateless adapter around the existing Python catalogue, discovery
and deterministic assessment functions. It does not persist applicant profiles,
call Groq, or accept client-computed eligibility results.

## Requirements and local startup

The API uses Starlette and Uvicorn. The workspace Python environment was verified
with Python 3.15.3; its installed Starlette and Uvicorn versions support Python
3.11 and newer. Install the project requirements into the selected environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Run the API on loopback only:

```powershell
.\.venv\Scripts\python.exe -m uvicorn scheme_navigator.api:app --host 127.0.0.1 --port 8000
```

By default, CORS is disabled. For local direct browser requests from the Vite
development server, set an explicit local origin before starting the API:

```powershell
$env:SCHEME_NAVIGATOR_CORS_ORIGINS = "http://localhost:8443,http://127.0.0.1:8443"
.\.venv\Scripts\python.exe -m uvicorn scheme_navigator.api:app --host 127.0.0.1 --port 8000
```

Production should use a same-origin reverse proxy where possible. If cross-origin
access is required, configure only the exact trusted origins. CORS is not
authentication; do not expose this unauthenticated API to an untrusted network.

Run all Python tests, including the ASGI API contract tests, with:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## Contracts

All responses are JSON. Errors have the shape:

```json
{
  "error": {
    "code": "invalid_profile",
    "message": "Profile does not match the supported typed answer and evidence contract."
  }
}
```

The API accepts the existing typed profile contract (version 1.0 or 1.1) only.
Unknown input IDs, malformed types, unsupported enum values, negative loan
amounts, and unsupported frontend-specific fields are rejected. The adapter
does not infer verified classification, eligible industrial activity, qualifying
assets, lender participation, or Karnataka policy confirmation. Such answers
remain governed by the existing evaluator and its manual-review rules.

### `GET /api/v1/health`

Returns service and evaluator version information:

```json
{
  "status": "ok",
  "catalog_version": "1.3.0",
  "schema_version": "1.1.0",
  "evaluator_version": "1.1.0"
}
```

### `GET /api/v1/schemes`

Returns active runtime schemes only, with the current catalogue and schema
versions. Suppressed catalogue records are not exposed.

```json
{
  "catalog_version": "1.3.0",
  "schema_version": "1.1.0",
  "schemes": [
    {
      "id": "IN-CENTRAL-001",
      "name": "Pradhan Mantri MUDRA Yojana (PMMY)",
      "support_type": "loan"
    }
  ]
}
```

The example omits other catalogue fields for brevity.

### `GET /api/v1/schemes/{scheme_id}`

Accepts a canonical active backend ID, for example
`GET /api/v1/schemes/IN-CENTRAL-003`. Returns `scheme`, `authority`, `benefits`,
`activities`, `documents`, `application_steps`, `sources`, and catalogue/schema
versions. Unknown or suppressed IDs return a structured 404.

### `POST /api/v1/discovery`

`support_needs` is a list of existing discovery values. The API calls the
existing discovery function once per unique need, merges by canonical scheme ID
in catalogue order, deduplicates reasons/unresolved items, and preserves the
highest route relevance returned by discovery. An empty list requests broad
discovery from the provided state/manufacturing signals. No eligibility status
is produced.

```json
{
  "profile": {
    "contract_version": "1.1",
    "answers": {
      "state": {
        "value": "Karnataka",
        "answer_state": "provided",
        "assertion_kind": "self_reported",
        "evidence_ids": [],
        "verification_status": "unverified"
      }
    },
    "evidence": []
  },
  "support_needs": ["loan", "capital_support"]
}
```

Response shape:

```json
{
  "catalog_version": "1.3.0",
  "schema_version": "1.1.0",
  "results": [
    {
      "scheme_id": "IN-CENTRAL-001",
      "scheme_name": "Pradhan Mantri MUDRA Yojana (PMMY)",
      "support_type": "loan",
      "route_relevance": "possible",
      "why_suggested": ["The route is associated with the support type you selected."],
      "what_is_unresolved": [],
      "next_step": "Open the scheme details and choose whether to start a preliminary assessment."
    }
  ]
}
```

The example omits actual unresolved catalogue entries for brevity.

### `POST /api/v1/assessments`

Accepts exactly `scheme_id` and `profile`. The scheme ID must be the canonical
active backend ID. The response is the existing selected assessment result
unchanged, including outcome, checks, condition traces, missing information,
source references, and catalogue/schema/evaluator versions.

```json
{
  "scheme_id": "IN-CENTRAL-003",
  "profile": {
    "contract_version": "1.0",
    "answers": {
      "manufacturing": {
        "value": true,
        "answer_state": "provided",
        "assertion_kind": "self_reported",
        "evidence_ids": [],
        "verification_status": "unverified"
      },
      "udyam": {
        "value": null,
        "answer_state": "not_sure",
        "assertion_kind": "self_reported",
        "evidence_ids": [],
        "verification_status": "unverified"
      }
    },
    "evidence": []
  }
}
```

The API does not accept a client-supplied outcome or condition list. Assessment
records, release snapshots, deterministic replay, and the Groq provider remain
in their existing Python modules and are not exposed as HTTP endpoints in this
stage.

### `POST /api/v1/assessments/{scheme_id}/explanation`

Accepts `profile` and `free_tier_confirmed`. The route scheme ID is the
canonical backend ID. The endpoint recomputes the assessment server-side and
calls the existing explanation layer only when confirmation is explicitly true.
When Groq is disabled or unavailable, it returns the deterministic explanation
with `mode: "deterministic"` or `"deterministic_fallback"`.

### `POST /api/v1/assessments/{scheme_id}/follow-up`

Accepts `profile`, `question`, and `free_tier_confirmed`. Questions are bounded
to 500 characters. The existing provider and follow-up validator remain the only
source of AI answers and source citations.

### `POST /api/v1/assessment-records`

Accepts `scheme_id` and `profile`, recomputes the assessment, creates the
existing minimized and hash-signed record, and returns both the JSON record and
its serialized export. It does not persist the record or applicant profile.

### `POST /api/v1/assessment-records/replay`

Accepts `{ "record": ... }`. It uses the existing immutable release and evaluator
compatibility checks. Invalid, tampered, mismatched, or incompatible records
receive a structured 422 and are not replayed.

## React development and production

For same-origin development, run the API on port 8000 and Vite on port 8443:

```powershell
.\.venv\Scripts\python.exe -m uvicorn scheme_navigator.api:app --host 127.0.0.1 --port 8000
corepack pnpm --dir make-prototype dev
```

Vite proxies `/api` to `http://127.0.0.1:8000`. Set
`VITE_API_PROXY_TARGET` to replace that development target. Set
`VITE_API_BASE_URL` only when the frontend must call a different origin.
Production builds use relative `/api/v1` requests by default.

The Docker build compiles React and starts Uvicorn for both API and
`make-prototype/dist`. `render.yaml` provides a practical Render web-service
configuration, but no external account or infrastructure is provisioned here.
Set `GROQ_API_KEY` and `GROQ_MODEL` only as server-side environment secrets.
