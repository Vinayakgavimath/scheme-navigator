# Solution architecture

## Architecture decision
Use a deterministic rules engine as the decision authority. The UI collects structured facts. The engine evaluates explicit conditions and returns Satisfied, Not satisfied or Unknown. A future language model may explain these results, but it must not add conditions, infer missing facts or change a status.

## Logical components
1. **Intake UI**: collects business activity, enterprise class, Udyam, manufacturing status, location, loan and investment context.
2. **Profile normaliser**: maps user-facing answers to typed values and preserves unknowns.
3. **Scheme knowledge base**: versioned JSON records validated against a JSON Schema, with scheme, authority, profile input, eligibility rule, benefit, activity, document, application-step, source and claim-evidence collections.
4. **Rules engine**: deterministic, scheme-specific predicates.
5. **Result composer**: converts rule outcomes into Potential match, Not a match on known criteria or More information needed.
6. **Source layer**: displays official scheme links and provenance.
7. **Quality and governance**: tests, source review, rule versioning and change log.

## Request flow
```text
Business owner
    -> Intake UI
    -> Normalised business profile
    -> Deterministic rule engine <-> Versioned scheme catalogue
    -> Per-scheme checks + reason codes + missing inputs
    -> Result composer
    -> Result cards with official source links and next steps
```

## Decision contract
- `Satisfied`: evidence in the profile meets the encoded condition.
- `Not satisfied`: evidence in the profile contradicts the encoded condition.
- `Unknown`: missing, ambiguous or not yet encoded information.
- `Potential match`: no known disqualifier, but not every required condition is confirmed.
- `Not a match on known criteria`: at least one required condition is known to fail.
- `More information needed`: no known disqualifier, but one or more critical checks remain unknown.

The current implementation is conservative: any known failed condition produces Not a match on known criteria. For a mature release, distinguish hard disqualifiers from non-blocking unknowns in each rule definition and add explicit rule severity.

## AI boundary
No LLM is connected in this MVP. If added later:
- Inputs: structured profile, engine output, approved source excerpts and source metadata.
- Permitted: simplify language, explain why a check is unknown, summarise verified next steps.
- Prohibited: create eligibility rules, infer facts, fabricate documents/deadlines/benefits, rank lenders, or change the engine status.
- Output must include citations/source identifiers and a fallback template if generation fails.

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
