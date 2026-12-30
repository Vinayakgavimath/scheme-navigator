# Optional Groq explanation layer

## Authority and flow

`engine.evaluate` and the selected-scheme assessment remain the sole source of outcomes and condition statuses. `scheme_navigator/explanations.py` builds a minimized context for one completed assessment; `scheme_navigator/groq_provider.py` sends one JSON-mode request to the explicitly configured Groq Chat Completions endpoint. This client uses only Python's standard library.

Nothing calls Groq during import, startup, discovery, assessment evaluation, or ordinary rendering. A user must click **Generate AI explanation** or **Ask about this scheme**, and confirm Free-tier use. Each action can make at most one request. The provider does not retry, switch models/providers, invoke tools, search the web, or configure billing.

The context includes the selected scheme, deterministic outcome, each condition's result/reason/missing information, claim verification statuses, relevant catalogue benefits/activities/documents/application steps, official source IDs/locators, and profile facts referenced by the evaluated rules. It omits unrelated profile fields, applicant evidence descriptions/references, full exports, and session history. A follow-up question is sent only with its explicit submit action. Applicant/catalogue text is serialized as untrusted data and kept outside the trusted system instructions.

The model returns summary/relevance text and catalogue identifiers, not eligibility statuses or URLs. The app derives condition groups and outcome from the deterministic result, accepts benefit/document/step references only for verified records, validates source IDs against the supplied context, and rejects URLs in model text. Follow-up answers must cite verified claim IDs and associated source IDs; unsupported questions render **“The catalogue does not currently establish this answer.”** All displayed source links are built from validated catalogue records. Generated language can still be inaccurate; users must review the official sources.

## Free-tier configuration

1. Create a Groq account and API key through the [Groq Console API keys page](https://console.groq.com/keys). Store the key in a password manager and configure it as the process/user environment variable `GROQ_API_KEY`; do not commit it or place it in a profile, export, screenshot, or log.
2. Check Groq Console usage and the current [supported models list](https://console.groq.com/docs/models). Set `GROQ_MODEL` to an exact model ID currently available to the user's Free account. No model is assumed or hardcoded as free.
3. Optionally set `GROQ_API_BASE_URL`; the default is `https://api.groq.com/openai/v1`. A custom path must remain on the official `api.groq.com` HTTPS host.
4. Run `streamlit run app.py` in a new shell/session and confirm Free-tier use in the UI before an AI action.

On Windows, add `GROQ_API_KEY` and `GROQ_MODEL` as user environment variables from **Settings → System → About → Advanced system settings → Environment Variables → User variables**. Enter the key only in the environment-variable value field; do not put a real key in PowerShell commands, scripts, `.env` files, screenshots, or source files. Set `GROQ_API_BASE_URL` only if a non-default path on the official host is needed.

Free-tier model access, rate limits, and quotas vary by account/model and can change. The app cannot independently verify whether a configured account/model is free or whether paid billing is enabled. The user must verify this in Groq Console and must not enable paid billing. The app never asks for billing details or automatically upgrades.

Missing key/model configuration, invalid credentials/model access, HTTP 429 or quota exhaustion, timeout, network/provider outage, oversized/malformed output, unsupported identifiers, or validation failure all use deterministic fallback. Provider error messages are mapped to safe generic text and never include the key or raw provider response.

## Validation and synthetic evaluation

The provider is mocked in automated tests. No test makes a live Groq call. The tests cover deterministic outcomes, three-state conditions, source/claim allowlists, URLs, prompt injection, malformed responses, missing configuration, HTTP 429, and timeout/no-retry handling. AppTest checks ordinary startup, a submitted assessment, and an AI button action with no key.

`tests/data/ai_explanation_scenarios.json` captures three synthetic engine scenarios:

| Case | Expected deterministic result |
|---|---|
| ZED manufacturing/Udyam self-reports | Potential match |
| Karnataka Small expansion with unresolved policy rules | More information needed |
| ZED explicit non-manufacturing answer | Not a match on known criteria |

This is a regression fixture, not user research, a factual model-quality evaluation, or evidence that AI output is correct. No real user validation or live API test is claimed.

## Known limitations

- The application cannot determine whether a configured model is currently included in a specific user's Free plan or whether Groq's limits have changed.
- Structured checks prevent model-authored status changes, arbitrary source links, unverified claim references, and unsupported numeric claims in follow-ups; they cannot prove every generated natural-language sentence is true.
- All scheme rules, uncertain claims, and user facts remain subject to the existing catalogue and evidence limitations. AI explanations are not official decisions or financial advice.
- No new release or catalogue changes are created by this feature.
