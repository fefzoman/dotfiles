## v4.8 — Execution optimization only

- Keep the v4.7 component library, assets, calculator engine, structural validators, browser verifier and examples unchanged. Preserve semantic acceptance, compact arrowheads and material analytical coverage.
- Consolidate routine execution into initialization/contracts, bounded evidence retrieval if needed, authoring, unified verification, and delivery. Target one evidence batch plus one focused follow-up; request compact evidence (about 1,500 tokens per batch where controllable), expand for material accuracy or requested research depth. This is an instruction-level budget, not a hard tool output cap.
- `snippet.py --calculator` includes the calculator/case quickstart alongside selected contracts, omitting the maintenance example. No new mandatory references.
- `build.py --verify --cases cases.json` runs existing structural checks and then the unchanged browser runner in one command; `--cases` implies `--verify`. Structural failure stops before browser execution. Exit status distinguishes failure from incomplete browser verification; a built file is preserved when browser verification is incomplete. Existing build-only usage remains supported.
- Add 11 orchestration tests. All 40 Python tests and 61 existing Node model checks pass. The mechanically rebuilt Kafka example is byte-identical to v4.7 (54,411 bytes); four semantic objects and one SVG pass structural checks. Combined build/verify correctly returned exit 2 when Chromium refused to start as root with sandbox enabled. Browser runtime checks were not rerun successfully here; the v4.7 verifier is unchanged. No sandbox bypass. Actual Codex latency and token reductions require independent retesting.

## v4.7 — Trace-driven deterministic execution

- Preserve v4.6 assembly, selection and semantic acceptance rules; bound documentation retrieval, clarify registered identifiers and generated navigation numbering.
- Add restricted declarative numeric calculators (`scripts/calculator.py`, `assets/calculator.js`, `assets/calculator.css`), repeatable `build.py --calculator` slots, and a compact quickstart. Default and live outputs use the same interpreter; no arbitrary expression execution. Node is needed only when compiling calculators or running browser verification.
- Add reusable local Chromium runner `scripts/verify.mjs` with bounded waits, concise results, desktop/mobile, theme/navigation, local refs, label/diagram/fallback smoke checks and JSON cases. Existing `check.mjs` retained for legacy collection checks, not routine generation. Browser runner syntax checked; actual browser execution was blocked by Chromium's root/sandbox startup restriction in the test environment. Do not disable sandbox or retry around restrictions.
- Add compact Kafka fragment, calculator spec, CSS and browser cases; rebuild with 15 inputs, 12 outputs and dynamic bars, preserving original v4.5 prose and topology. See calculator quickstart for reproduction.
- 29 Python tests passed; 61 Node checks across existing models and new engine passed. Rebuilt report passed both static validators. No independent Codex generation, performance measurement or browser interaction validation in this revision.

## v4.6 — Lean execution

- Consolidate the required workflow into SKILL.md; use one semantic inventory and acceptance review. Retain all v4.5 references, components and compact markers, but load detailed references only to resolve specific questions.
- Add scripts/snippet.py for selective contract and gallery markup retrieval.
- Add scripts/build.py to assemble a main fragment, generate navigation, inline shared assets (or copy them for local bundles), and run structural validators with concise output.
- Keep full worked examples and package regressions for maintenance, not routine generation.
- Preserve the v4.4 acceptance gate, source fidelity and functional model/browser checks. Add seven helper regression tests.
- Verified by mechanically rebuilding the existing Kafka capacity report and exercising controls in Chromium; no new Codex generation or token/latency measurement.

# v4.5 — Compact arrows and legacy cleanup

- Remove the archived component snippets, original mapping index, and Linux-specific Markdown staging converter and adapter guide.
- Retain current native SVG, Mermaid fidelity and figure validation guidance in `references/diagram-design.md`.
- Normalize directional SVG markers in current gallery and examples to a 7 × 7 user-unit viewport with explicit viewBox and stroke-independent sizing. Preserve IDs, arrow paths and connector directions.
- Keep v4.4 semantic acceptance gate, shared runtime assets and existing validators.

# v4.4 — Semantic opportunity acceptance gate

- Replace permissive selection guidance with a mandatory plan-and-review gate.
- Require an implemented or specifically justified disposition for each significant reader question; unresolved blockers are disclosed, not passed.
- Strengthen variable-formula, alternative-state, branching-diagnosis and complementary-view rules without component quotas.
- Preserve faithful conversion and targeted-edit scope; retain static representations when they fully answer the reader task.
- Add contrastive evaluation cases in `references/semantic-acceptance.md`; align analytical, interaction and architecture references.
- No component, runtime, validator or example changes. Existing test suites validate regression compatibility, not future agent compliance. Independent generation retests are required.

# v4.1 — Exploratory interaction (additive)

- Keep v4 visual encoding contracts unchanged.
- Add interaction selection guide, Kafka worked example and nine-case failure-window model tests.
- Fixed walkthroughs remain appropriate; experiments are optional when alternatives matter.

# v4 — Visual encoding and section coverage

- Separate semantic state, visual encoding and interaction; require an explicit encoding for visual steppers.
- Reject table-only graph state and metadata-only reference edges. Validate endpoints and SVG connector geometry/markers; retain matrix for independent fields with rationale.
- Require whole-document representation planning, not component quotas.
- Add Linux process lifecycle as a positive worked example and original table-only output as a negative regression fixture. Update existing examples to graph encoding.
- Static checks cannot prove correct geometry, semantic selection, or future agent behavior. Browser verification remains a separate gate.

# v3 — HTML-native composition

- Renamed skill to `html-compose`; accepts topics without a Markdown source.
- Added visual reasoning guide, mandatory visual stepper state model and explicit narrative exception.
- Updated gallery, CSS, checker, regression tests and complete C pointer lesson example.
- Install the `html-compose` directory and invoke `$html-compose`. Disable the old skill to avoid overlap.

## Previous release

# Revision 2 — semantic composition

## Changes
- The description and invocation policy now allow implicit selection for explicit HTML deliverable requests. Removed the explicit-only frontmatter switch; kept the existing skill name.
- Mandatory source-to-object plan and semantic composition pass. Faithful conversion and targeted redesign remain separate modes.
- Decision guide, component contracts and worked mappings replace the figure-first routing; original detailed mapping and reference examples retained as optional inspiration.
- Added 19 component contracts (18 named types plus custom), a production gallery, neutral starter, token-based shared object styles and progressive stepper behavior.
- Added static object checker and eight regression tests. Legacy converter and diagram checker remain unchanged.
- Cleaned archive metadata and bytecode; kept original reference HTML, CSS and license.

## Local verification
`python3 -m unittest discover -s tests -v` passed all eight tests.
`python3 scripts/check_objects.py --require-objects assets/components.html` passed (19 objects).
`python3 scripts/check_diagrams.py assets/components.html assets/starter.html assets/design-system.html` passed.
`node --check assets/objects.js` passed.
Browser launch with sandbox enabled succeeded, but local HTML navigation was blocked by an administrator policy (`ERR_BLOCKED_BY_ADMINISTRATOR`). No visual/interaction/print or screen-reader validation is claimed. No actual Codex invocation or model-output evaluation was performed. Review the gallery and try the skill on a representative document locally.

## Local usage
Install the `md-to-html` directory in the same skills location as the old version, backing up the old version first. Start with an explicit `$md-to-html` request if you want to guarantee selection. Open `assets/components.html` locally to inspect the production objects. Use `assets/starter.html` for new documents; copy the shared assets as described in SKILL.md. The old reference library is deliberately retained but is not a production component API.
