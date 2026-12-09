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

## Encoding decision gate (v4)

A component is a container; an encoding is the visual language inside it. Ask what
comparison or inference the reader needs to make without reading every cell.

| Reader task | Primary encoding | Reject |
|---|---|---|
| Follow a reference, shared resource, dependency, or route | Graph: distinct nodes and visible directed connectors | Tables with `→ A`, metadata edges, unconnected cards |
| Locate an element or move a cursor | Ordered cells with explicit positions and cursor | List of index numbers or paragraph snapshots |
| Understand containment, layout or memory boundaries | Spatial regions with meaningful boundaries | Cards whose location is incidental |
| Compare independent fields across alternatives or time | Matrix with aligned headers and highlighted changes | Unnecessary network graphs |
| Understand operation order or lifecycle branches | Labelled flow / state machine, active state if useful | Timeline that hides branches or terminal states |

When more than one encoding is relevant, compose them. For example, process creation
uses graph nodes for parent/child and kernel resources; a separate spatial diagram
explains virtual mappings; a lifecycle flow explains exit versus reaping. A matrix
can be a secondary exact-value view, not a substitute for graph relationships.

**Negative example:** seven resource tables with `data-state-edge="child-fd3:file-A"`
on a `td` cell. It stores the right data, but the reader must mentally reconstruct
which entities share an open file description. See `tests/linux-processes-table-only.html`.
**Positive example:** `references/examples/linux-processes-enhanced.html` uses stable
process nodes, physical frames, open file descriptions, and connectors that change
with operations; exact resource tables remain available as secondary detail.

## Visual stepper contract

Use `data-object="stepper" data-step-kind="visual"` with the usual direct snapshots and controls. Declare `data-encoding="graph|ordered|spatial|matrix"` (one value). Graph snapshots
must contain `svg.obj-svg` with entities inside the SVG and directed paths/lines/
polylines annotated `data-state-edge="source:target"` and arrow markers. Endpoints
must be valid stable entity IDs. A graph must contain at least one actual edge over
its trace; absent edges in individual snapshots are legitimate. A matrix is only
allowed for non-relational comparative state and needs `data-encoding-reason` naming
the reader task. Ordered/spatial snapshots require actual geometric layout (SVG,
`.obj-memory`, or a custom `[data-spatial-layout]` region). Do not use a different
encoding merely to bypass validation. Every snapshot includes a `.obj-state-view[data-state-view]` containing real SVG or semantic HTML geometry (or an appropriate non-relational matrix); at least one `[data-state-entity][data-state-value]` with a visible entity label/value. The entity ID set stays stable across states (use explicit absent/not allocated/expired state where needed). Represent reference edges explicitly, e.g. `data-state-edge="p:x"`, and draw the edge to the correct target. Mark changes in values or edges visually and in words; leave unchanged geometry stable. Include operation, resulting state and readable text equivalent. If position changes, show a moving pointer/cursor, not just a changed number. If state is truly nonvisual and a stepper is necessary, declare `data-step-kind="narrative"` and a specific `data-step-reason`; otherwise use steps/timeline.

Gallery example: `assets/components.html#example-stepper`. Complete reference implementation: `references/examples/c-pointers-enhanced.html`.

## Acceptance tests

- Operation/diagram consistency: verify each state manually from the code, including unchanged entities.
- State change: previous/next/reset changes displayed diagram state and operation together; bounds disable correctly.
- Distinction: address/value, pointer/object, caller/callee, one-past/allocated, or domain-equivalent distinctions are encoded.
- No JS: every snapshot is readable. Print includes every snapshot.
- Responsive: inspect diagrams at desktop and 390px; use local scroll with accessible labels if necessary; no page overflow.
- A static validator catches missing state hooks, table-only graph substitutions and some invalid edge declarations, not scientific accuracy, real visual quality, or correct edge geometry. Inspect the rendered page and test controls. Report unverified checks.
