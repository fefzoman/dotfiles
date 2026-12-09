# Production component contracts

Open the matching `#example-ID` section of [components.html](../assets/components.html)
and inspect its actual markup. The examples use `design-system.css` + `objects.css`
and `objects.js` for the stepper. No other dependency is needed. Use one unique
`data-source` per composed object (nested objects need distinct IDs). The required
root tag/class and content below are checked by `scripts/check_objects.py` where
possible. Use accessible labels, heading levels appropriate to the document, and
unique DOM IDs. Replace all example data. Do not nest cards in cards gratuitously.

| ID | Root / classes | Required child structure and behavior |
|---|---|---|
| `definitions` | `dl.obj-definitions` | `dt` / `dd` pairs; actual definitions, not unrelated prose. |
| `comparison` | `div.table-scroll.obj-table` | Named focusable region; `table > caption`, column headers `th scope=col`, body rows; use `scope=row` for row headers. |
| `cards` | `div.obj-grid` | At least two peer `.obj-panel` children, each with a heading. No arrows for independent items. |
| `callout` | `div.obj-callout` | Visible `strong` label and explanation. Do not use `role=alert` for static text. |
| `steps` | `ol.obj-steps` | Ordered `li` elements, at least two; each describes an action. |
| `checklist` | `ul.checklist` | Each `li` has a `label` containing an `input type=checkbox`. Do not precheck without evidence. Native state, no persistence implied. |
| `flow` | `figure` | `ol.obj-flow` with at least two `.obj-panel` nodes; `.obj-edge` between adjacent nodes, labelled direction/payload. `figcaption`. |
| `topology` | `figure` | `figcaption` plus inline `svg.obj-svg` with title/desc, role img, viewBox and document-unique markers, or native HTML with explicit labelled edges (`data-edge`). Named local scroll region for wide diagrams. Text alternative summarizes relationships. |
| `hierarchy` | `figure` | `ul.obj-tree` with nested `ul` showing parent/child containment; `figcaption`. |
| `timeline` | `ol.obj-timeline` | At least two ordered `li` with visible `.obj-label` or `time`; real timestamps if available. No proportional timing implied. |
| `before-after` | `div.obj-grid` | Exactly two `.obj-panel` children, labelled before/after; same dimensions and entities. Label changes explicitly. |
| `memory` | `figure` | `ol.obj-memory` containing ordered `li` slots with explicit `.obj-label` offset/index and `code` value; `figcaption` states model, units, assumptions. Equal visual slots imply equal logical cells. |
| `stepper` | `div` | Direct `.obj-step-controls` with buttons `data-action=prev/next/reset`, `data-step-status` live region; at least two direct `.obj-step[data-step]` panels in order. All visible in source; JS hides inactive steps after wiring. Each snapshot independently explains operation and resulting state. Declare `data-step-kind="visual"` for state models and include a `[data-state-view]` in every step with stable `[data-state-entity]` and `data-state-value` fields, and declare `data-encoding` (graph, ordered, spatial, or matrix). Graph edges must be rendered SVG connectors with valid entity endpoints and arrow markers; table cells cannot satisfy this contract. Matrix requires a reader-task rationale and no reference edges. Narrative-only exception: `data-step-kind="narrative"` and a specific `data-step-reason`. See visual-reasoning.md. |
| `bars` | `figure` | `ol.obj-bars` with `li` label, exact textual value, and labelled `meter min=0 max=COMMON value=VALUE`; same max/units, meaningful zero. `figcaption`. For negative or incompatible data choose a table/custom chart. |
| `code-compare` | `div.obj-grid.obj-code` | At least two labelled `.obj-panel` children each with `pre > code`; notes explain differences, preserve source code. |
| `code` | `div.obj-code` | Visible label, `pre > code` and optional note; use `tabindex=0` and accessible label on wide scrolling pre. |
| `disclosure` | `details` | `summary` first, optional content; essential explanation outside. Native keyboard behavior. |
| `evidence` | `figure` | Original `img` with meaningful alt and `figcaption`; do not replace screenshots/photos with invented diagrams. |
| `custom` | appropriate semantic root | Explicit source ID, a defined purpose and verification in the plan; use theme tokens and diagram rules. |

## Object implementation rules

- CSS classes control presentation; `data-object` only identifies the intended
  component. Never add the attribute to a generic placeholder and call it done.
- For diagrams, edge endpoints and labels encode meaning. Use token-aware SVG
  classes (`node`, `edge`, `edge-label`, `arrow`) or add scoped styles. Prefer SVG
  for branching/joins rather than CSS arrows crossing unrelated nodes. Use the
  compact 7 × 7 user-unit arrowhead convention in [diagram design](diagram-design.md);
  specify `markerUnits="userSpaceOnUse"` and a `viewBox` so stroke emphasis cannot
  inflate arrowheads.
- Code remains selectable and exactly recoverable. Escape `<`, `>` and `&` in
  displayed code; optional syntax spans must not change `textContent`.
- Stepper snapshots are pre-authored from actual operations, not generated by
  executing source code. Include enough context in each snapshot; reset returns
  to the first snapshot, previous/next have bounded behavior, status announces
  progress. In no-JS and print every snapshot remains readable. For a more complex
  simulation define a state model and pure transitions, make controls accessible,
  and test boundaries, reset, and fallback rather than merely animating cards.
- For interactions not in the gallery, implement behavior and tests explicitly;
  no decorative button, copy label, tab, filter, slider or unsupported badge.
