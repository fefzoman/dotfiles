# Visual reasoning and composition

## Model first

For each visual candidate, write a compact design note: reader question; entities and stable IDs; attributes; relationships and direction; legal states; operation and pre/post state; invariant; visual encodings; tests. Then select/combine components. Do not substitute a generic card for the model.

| Semantics | Visible encoding | Required distinction |
|---|---|---|
| Pointer/reference/alias | Separate storage nodes and directed edge from stored reference to referent | Address versus stored value; reassignment versus mutation |
| Function invocation | Caller/callee regions, copied arguments, return or mutation | Separate parameter object versus shared referent; lifetime boundaries |
| Indexed array/buffer | Ordered adjacent cells, index/offset, moving cursor | One-past boundary distinct from an allocated element |
| Queue/stack | Ordered slots, head/tail/top, enqueue/dequeue or push/pop | Contents versus position; empty/full boundary |
| Distributed flow | Named nodes, directional data edges, payload, partitions/lanes | Control versus data flow; branches/joins |
| Lifecycle/state machine | Named states and labelled transition edges; active state | Invalid/terminal transitions; preconditions |
| Quantitative model | Scale, units, labels, meaningful axes | Actual value versus illustrative assumption |

Use SVG for arbitrary edges, native HTML for aligned cells, tables for aligned dimensions, and scoped CSS for custom models. Draw semantic relationships, not decorative connector arrows. A static diagram should convey at least one relationship or distinction that is harder to infer from prose. Never invent addresses, sizes, timing or metrics as facts; label illustrative values.

## Visual stepper contract

Use `data-object="stepper" data-step-kind="visual"` with the usual direct snapshots and controls. Every snapshot includes a `.obj-state-view[data-state-view]` containing real SVG or semantic HTML geometry; at least one `[data-state-entity][data-state-value]` with a visible entity label/value. The entity ID set stays stable across states (use explicit absent/not allocated/expired state where needed). Represent reference edges explicitly, e.g. `data-state-edge="p:x"`, and draw the edge to the correct target. Mark changes in values or edges visually and in words; leave unchanged geometry stable. Include operation, resulting state and readable text equivalent. If position changes, show a moving pointer/cursor, not just a changed number. If state is truly nonvisual and a stepper is necessary, declare `data-step-kind="narrative"` and a specific `data-step-reason`; otherwise use steps/timeline.

Gallery example: `assets/components.html#example-stepper`. Complete reference implementation: `references/examples/c-pointers-enhanced.html`.

## Acceptance tests

- Operation/diagram consistency: verify each state manually from the code, including unchanged entities.
- State change: previous/next/reset changes displayed diagram state and operation together; bounds disable correctly.
- Distinction: address/value, pointer/object, caller/callee, one-past/allocated, or domain-equivalent distinctions are encoded.
- No JS: every snapshot is readable. Print includes every snapshot.
- Responsive: inspect diagrams at desktop and 390px; use local scroll with accessible labels if necessary; no page overflow.
- A static validator catches missing state hooks, not scientific accuracy, real visual quality, or correct edge geometry. Inspect the rendered page and test controls. Report unverified checks.
