# Solution architecture

## Architecture decision
Use a deterministic rules engine as the decision authority. The UI collects structured facts. The engine evaluates explicit conditions and returns Satisfied, Not satisfied or Unknown. A future language model may explain these results, but it must not add conditions, infer missing facts or change a status.

## Logical components
1. **Discovery UI**: collects broad activity, state, optional self-reported Udyam information, manufacturing status and support need.
2. **Profile normaliser**: maps user-facing answers to the validated profile contract, preserving answer state, assertion origin, verification status, and evidence references. The current legacy flat-profile interface remains supported.
3. **Discovery service**: returns potential route relevance and unresolved catalogue items without eligibility outcomes or benefit calculations.
4. **Scheme detail and assessment UI**: renders one selected route's details, then asks only that scheme's additional questions.
5. **Scheme knowledge base**: versioned JSON records validated against a JSON Schema, with scheme, authority, profile input, eligibility rule, benefit, activity, document, application-step, source and claim-evidence collections.
6. **Rules engine**: deterministic, scheme-specific predicates; unsupported or manually blocked rules return Unknown.
7. **Assessment composer**: returns per-rule provenance, missing inputs, sources, and the overall Potential match / Not a match on known criteria / More information needed label.
8. **Release and record layer**: fingerprints immutable catalogue/schema releases and supports explicit minimized export/replay without a server-side database.
9. **Explanation adapter**: deterministic text by default; optional provider interface can select only approved templates and source IDs and cannot write arbitrary text.

## Request flow
```text
Business owner
    -> Low-sensitivity profile
    -> Deterministic route discovery (no eligibility statuses)
    -> Selected scheme details and sources
    -> Scheme-specific assessment questions
    -> Normalised profile/evidence contract
    -> Deterministic rule engine <-> Versioned scheme catalogue
    -> Per-rule checks + provenance + missing inputs + source versions
    -> Result and optional user-initiated minimized export
```

## Decision contract
- `Satisfied`: evidence in the profile meets the encoded condition.
- `Not satisfied`: evidence in the profile contradicts the encoded condition.
- `Unknown`: missing, ambiguous or not yet encoded information.
- A rule result is distinct from evidence verification. A result based on a user-provided answer remains marked as self-reported and unverified; the engine does not claim that Scheme Navigator checked it with an authority.
- `Potential match`: no known disqualifier, but not every required condition is confirmed.
- `Not a match on known criteria`: at least one required condition is known to fail.
- `More information needed`: no known disqualifier, but one or more critical checks remain unknown.

The current implementation is conservative: any known failed condition produces Not a match on known criteria. For a mature release, distinguish hard disqualifiers from non-blocking unknowns in each rule definition and add explicit rule severity.

## AI boundary
No LLM or network provider is connected in this MVP. `scheme_navigator/explanations.py` exposes an injectable provider contract for local tests, but provider output is constrained to selecting among fixed status-specific wording templates and source IDs already present in the deterministic result. The application uses deterministic templates and does not send profile data externally.

A future language model must remain disabled by default, receive only the minimum approved assessment context, and be unable to return arbitrary free text, add a citation, infer a fact, or alter a status. Invalid provider output or a provider failure must fall back to deterministic wording without changing the engine result.

## Production architecture recommended after design
- Front end: React / Next.js or equivalent accessible web client.
- API: Python FastAPI service exposing profile validation and evaluation endpoints.
- Data: PostgreSQL for scheme catalogue, rules, source versions and audit events.
- Retrieval: controlled retrieval over approved official source snapshots, with source URL and effective date metadata.
- Admin: authenticated scheme/rule editor with two-person review for changes.
- Observability: structured logs, evaluation traces, source freshness alerts and error monitoring.

Streamlit is used only to deliver the fastest working proof of the product logic before visual design.

## Knowledge-base implementation
- `scheme_navigator/knowledge_base/catalog.json` is the runtime source of scheme data; `schema.json` defines the record shapes and allowed typed condition operators.
- `scheme_navigator/catalog.py` validates records, unique IDs, references and eligibility-rule evidence before the engine loads them. Scheme-level source links do not substitute for evidence attached to individual claims.
- Only schemes marked `active` are projected into runtime results. Suppressed research records remain in the knowledge base but are not exposed by the engine.
- Add schemes, sources and rules as data when their conditions fit an existing typed operator. A genuinely new condition requires an explicit, reviewed engine change; executable code is never stored in scheme data.
- Schema validity establishes data shape and reference integrity, not the truth or current applicability of a government-scheme claim. Verification status, source dates and review notes remain visible for ongoing research.

## Current MVP implementation
- `scheme_navigator/discovery.py` handles broad support-need matching separately from `engine.evaluate`; discovery results have route-relevance labels and no eligibility status.
- `scheme_navigator/assessment.py` permits a detailed assessment only for one active, selected scheme and exposes its catalogue details.
- `scheme_navigator/profile.py` validates optional site/activity, project/milestone/asset, lender and facility records in addition to the Phase 1 answer/evidence contract. These records remain session-local and do not become eligibility facts by themselves.
- PMMY activity, the CGTMSE MLI/facility gate, and disputed Karnataka classification/activity/zone/asset/timing rules are explicitly set to manual review in catalogue release `v1.2.0`. Karnataka location can still be checked from the reported state; no zone or subsidy amount is inferred.
- Tarun Plus includes a typed maximum amount check of ₹20 lakh, with the claim verification state and missing source locator left unchanged.
- Assessment exports include the selected scheme's minimized rule inputs, condition results, catalogue/schema hashes, evaluator version and source fingerprints. They are never automatically written to server storage.
