# Scheme Navigator Figma Make design audit

**Status: Blocked — the connected Figma MCP did not expose the Make project’s design or preview content.** This report records the access attempts and repository facts that can be verified without treating the existing app as a substitute for the Figma design.

## 1. Project overview

- **Project identified from the supplied URL:** Scheme Navigator, a Figma Make project with file key `QBzmbx4oqHqwcovvxPEK05`.
- **Figma MCP session:** Created successfully for this read-only audit.
- **Make-specific context attempt:** `get_design_context` was called on the Make root node `0:1`. The returned message said the result contains source-file resource links and suggested starting with `App.tsx`, but it returned no visible file links, project metadata, design tree, or screenshot.
- **Metadata and interaction attempts:** `get_metadata` and `get_interaction_context` both returned: “This tool is not supported for Make files. Supported file type: Design.” Both advised using workspace file tools to inspect Make project files.
- **Result:** The project URL/key was accepted by the connector, but actual Make source resources and visual design content were not made available to this audit.

## 2. Complete accessible screen inventory

### Figma-verified screens

None. No pages, frames, screens, or preview states were returned by the Figma MCP. This is an access limitation, not evidence that the Make project contains no screens.

### Repository-only UI surfaces (not verified against Figma)

The current application’s single Streamlit page in [`scheme_navigator/ui.py`](../scheme_navigator/ui.py) contains these conditional sections:

1. Business profile and scheme discovery form.
2. Potentially relevant route results and support-type filter.
3. Selected scheme details, including benefits, activity records, documents, application steps, official sources, and freshness status.
4. Scheme-specific assessment form, with branches for PMMY, ZED, CGTMSE, and Karnataka routes.
5. Preliminary assessment results and per-condition explanations.
6. Optional AI explanation and follow-up, supporting official references, and user-triggered minimized assessment-record download.

These are observed in repository code only. Their names, layout, appearance, and correspondence to Figma screens are unverified.

## 3. Design system specification

No visual design data was returned. The following are **unavailable**, not inferred:

| Design property | Figma observation |
|---|---|
| Frame/screen names and dimensions | Not returned |
| Desktop, tablet, or mobile layouts | Not returned |
| Color palette or design variables | Not returned |
| Font families, type scale, or weights | Not returned |
| Spacing scale, grid, borders, or radii | Not returned |
| Component library, variants, or nested component details | Not returned |
| Images, logos, icons, or other assets | Not returned |
| Empty, loading, error, success, or conditional visual states | Not returned |

The current app configures Streamlit’s page layout as `wide`; that is an implementation setting, not evidence of a Figma desktop breakpoint or responsive specification.

## 4. Navigation and interaction map

### Figma interactions

No prototype interaction data, navigation links, conditional branches, or user journeys were accessible. No Figma interaction map can be asserted.

### Existing application flow (repository-derived only)

`Business profile and discovery → route shortlist/filter → choose a scheme → open scheme details → start a scheme-specific assessment → review deterministic results → optionally request an AI explanation/follow-up or download a minimized assessment record.`

In the current Streamlit UI, forms and `st.session_state` drive these transitions. The discovery result is route relevance, not an eligibility determination. Changing the selected scheme clears the previous assessment state.

## 5. Screen-by-screen implementation requirements

The entries below describe the current repository’s behavior as an implementation baseline. They are **not Figma specifications**; no dimensions, visual tokens, or Figma interaction details can be attached to them.

| Existing UI surface | Repository-observed behavior and implementation constraints | Figma status |
|---|---|---|
| Business profile / discovery | Captures business activity, location, optional Udyam classification and verification, Udyam registration, manufacturing status, and support need. Validates the profile before discovery. | No corresponding Figma frame verified. |
| Discovery results | Shows suggested routes, why suggested, unresolved information, route-relevance labels, and a support-type filter. Must not display an eligibility status or benefit estimate as a discovery result. | No corresponding Figma frame or visual state verified. |
| Scheme details | Shows the selected scheme’s authority, status, summary, benefits and uncertainty, activity records, documents, application steps, official sources, and source freshness. | No corresponding Figma frame verified. |
| Business classification and location | Profile inputs include enterprise size and whether it is verified against a current Udyam record, plus a coarse state response. For Karnataka routes, the code collects site/district/taluk/activity information. | No separate onboarding, classification, or location screen verified. |
| Investment, funding, and business requirements | The PMMY form conditionally asks prior Tarun repayment when the requested amount exceeds ₹10 lakh. Karnataka forms collect project, milestone, and asset context; CGTMSE forms collect lender/facility context. These extra facts do not resolve rules marked for manual review. | No separate screen, field layout, or conditional UI state verified. |
| PMMY detail and assessment | The catalog-backed detail view reports loan categories with verification caveats. The engine treats activity eligibility as Unknown pending review; prior Tarun repayment is conditional above ₹10 lakh and the encoded upper bound is ₹20 lakh. This is preliminary guidance, not approval. | No PMMY Figma frame verified. |
| Eligibility assessment / results | A user explicitly selects one active scheme before assessment. Results report an overall preliminary outcome and each rule as Satisfied, Not satisfied, or Unknown, with provenance, missing information, and source references. | No result screen, visual state, or Figma-specific conditional behavior verified. |
| AI explanation and source references | Deterministic explanation is available without an external provider. Groq explanation/follow-up requires an explicit user action and Free-tier confirmation; it cannot change deterministic statuses. Source links are catalog-backed. | No AI explanation or source-reference Figma frame verified. |
| Application steps / export | Recorded application steps link to catalog sources. Assessment-record JSON is offered only after an explicit download action and is minimized, not a full profile backup. | No Figma frame or download interaction verified. |

No missing screen should be added to the inventory solely because it appears in the requested audit checklist; the listed screen concepts remain unconfirmed in Figma.

## 6. Backend integration mapping

The repository is a **Streamlit MVP**, not a currently implemented browser frontend backed by a FastAPI/PostgreSQL service. [`README.md`](../README.md) documents the local `streamlit run app.py` entry point.

- [`scheme_navigator/discovery.py`](../scheme_navigator/discovery.py): returns possible route relevance, reasons, unresolved information, and next steps; it does not evaluate eligibility.
- [`scheme_navigator/assessment.py`](../scheme_navigator/assessment.py): resolves active scheme details and invokes a detailed assessment only for one selected active scheme.
- [`scheme_navigator/engine.py`](../scheme_navigator/engine.py): deterministic three-state rule evaluation and provenance/source traces.
- [`scheme_navigator/profile.py`](../scheme_navigator/profile.py): validates typed applicant answers, evidence provenance, and optional structured business entities.
- [`scheme_navigator/knowledge_base/catalog.json`](../scheme_navigator/knowledge_base/catalog.json) and its schemas/releases: structured runtime scheme catalogue, rule inputs, source claims, verification states, and versioned releases.
- [`scheme_navigator/explanations.py`](../scheme_navigator/explanations.py) and [`scheme_navigator/groq_provider.py`](../scheme_navigator/groq_provider.py): optional user-triggered, minimized Groq context and validated explanation/follow-up. Deterministic assessment remains authoritative.
- [`scheme_navigator/assessment_record.py`](../scheme_navigator/assessment_record.py): explicit minimized assessment-record export/replay.
- Current profile and assessment state is held in Streamlit session state; there is no server-side customer database or configured live Udyam, ZED, MLI, or Karnataka zone lookup.

[`docs/02_solution_architecture.md`](./02_solution_architecture.md) describes FastAPI and PostgreSQL as a **future production recommendation**. Do not treat those as existing endpoints or dependencies. Any frontend/API migration should preserve the current engine, catalogue validation and release semantics, assessment boundaries, and Groq privacy/authority boundary.

## 7. Missing or inaccessible design information

1. The Figma Make context call did not expose the source-file resource links it said were in its result. No `App.tsx` or other Make source file was retrievable from the response.
2. Figma’s metadata and prototype-interaction tools explicitly reject Make files; their exact error recommends workspace file tools for Make sources.
3. The available screenshot tool schema explicitly excludes `/make/` files. No screenshot was returned by the Make context call.
4. Design-file variable, component, and asset inspection tools require a supported Design file/node; they cannot establish Make-project tokens, frames, or assets here.
5. Consequently, screen count, names, dimensions, typography, colors, spacing, responsive behavior, component reuse, assets, prototype routes, and conditional visual states remain unknown.

To complete the visual audit, the Make source-resource links need to be exposed through an available workspace/resource reader, or the project owner must provide an inspectable Figma Design file/link or exported screenshots/specification. A standard Design-file export may not capture Make runtime behavior; that behavior would still need Make source/preview access.

## 8. Frontend implementation recommendations

1. Do not implement visual styling from this report: Figma-specific specifications were not available.
2. Once the approved Make screens are accessible, map each verified screen and state to the current discovery, detail, assessment, result, explanation, and export contracts before changing presentation code.
3. Preserve the deterministic Python eligibility engine, structured catalogue, verification/provenance semantics, and existing assessment behavior. Discovery must remain separate from eligibility assessment.
4. Keep optional Groq requests explicit, bounded, and user-triggered; keep AI wording separate from deterministic outcomes and catalogue-owned source links.
5. If replacing Streamlit with another frontend, introduce a deliberately designed service/API boundary rather than assuming the future FastAPI/PostgreSQL architecture already exists. Keep session/persistence behavior and privacy impacts explicit.
6. Add responsive breakpoints, tokens, component variants, loading/error/empty states, and route behavior only after they are observed in the approved design or separately agreed as product requirements.

## 9. Recommended implementation sequence

1. Unblock read access to the Make source resources and preview/screenshots; confirm which resource reader or export is supported for this file.
2. Inventory all Make source files, screens, routes, reusable UI, interactions, and state-dependent branches from those retrieved resources.
3. Capture screenshots for every distinct major screen/state and record measured dimensions, responsive variants, and visual tokens from actual project data.
4. Map verified UI behavior to the existing Streamlit/backend contracts and flag any design that implies unsupported eligibility claims or new external integrations.
5. Review and approve the screen inventory, design tokens, navigation map, and backend mapping before frontend implementation.
6. Implement in the approved sequence, preserving existing eligibility, catalogue, source, and Groq invariants; verify each screen against the actual Figma screenshots and responsive states.

**Audit completeness:** This is a partial, blocker-focused audit, not a completed design specification. No Figma screens, screenshots, components, variables, assets, or interactions were successfully inspected.
