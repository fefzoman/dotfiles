# Architecture documents: complementary views

An architecture document helps a reader make or verify system decisions. A static
view is often sufficient. Do not impose tutorial walkthroughs, quizzes, a diagram
quota, or an architecture template on other document types.

For an architecture request, choose views according to the questions and scope.
Maintain a compact view plan: question, system boundary, entities, typed edges,
important invariant, selected component, and omitted details. The plan is working
material, not a mandatory appendix. One view can cover multiple questions only if
those relationships are genuinely visible at a useful scale.

| Reader question | Preferred view when applicable | Required visible semantics |
|---|---|---|
| What is connected to what? | System/context topology | Actors, services, system boundaries, direction and meaning of edges |
| What changes as data moves? | Data lineage or layered flow | Sources, distinct stores/outputs, transforms, write/read boundaries, relevant order |
| What triggers or blocks work? | Workflow/DAG or decision graph | Dependencies, gates, success/failure paths, independent services |
| What survives a failure? | Failure timeline, state comparison or small experiment | Durability, checkpoint/commit boundaries, replay and assumptions |
| Who can access what? | Trust/access topology or policy matrix | Principal, resource, enforcement point, allowed/denied paths |
| Which option should be chosen? | Decision matrix, prose or quantitative chart | Alternatives, benefits, costs, conditions and decision status |

## Composition and review

- Start with a readable system overview; split out distinct views for dense
  concerns rather than drawing one diagram containing every edge. Keep names
  consistent across views. Do not imply data flow merely by proximity.
- Distinguish data lineage from control requests, access/authorization, and
  dependency edges. State the legend and use the correct direction; labels must
  identify the operation. A data-read request and the returning data flow point
  in opposite directions. Prefer separate views if one convention is ambiguous.
- Preserve independently committed stores, independently scheduled jobs, and
  trust boundaries when these are central to the design. Do not draw a serial
  pipeline when writes are siblings from one input; do not imply cross-table
  atomicity from shared storage.
- For orchestration distinguish an illustrative logical DAG from deployed task
  IDs. Represent only failure branches and dependencies justified by the source.
- For access diagrams avoid implying an authorization service proxies data unless
  it does. Do not fabricate permissions, network paths or enforcement points.
- Apply the [semantic opportunity gate](semantic-acceptance.md). Use a scenario
  selector when alternative inputs expose meaningful operational consequences central
  to the reader's question and the model is defensible; otherwise justify a static view. State the model assumptions, test each outcome, and retain a
  static reference without JavaScript. Do not invent measured metrics or SLAs.
- Keep decision matrices when direct comparison is the goal; do not replace
  useful prose, runbooks, or tables just to increase component count.
- Review each requested concern against the rendered views, not merely the
  number of objects. Check graph labels, direction, crossings, semantic grouping,
  and consistency of node names and boundaries across views. Record any meaningful
  concern deliberately left in prose and why. The general static validators
  cannot determine whether a view is adequate or technically correct.

## Worked reference

[Enhanced lakehouse architecture](examples/near-real-time-lakehouse-enhanced.html)
retains the overview, layer contracts and trade-off matrix, then adds focused
lineage, Gold orchestration and access views. Its failure-boundary experiment
uses [a pure replay model](examples/lakehouse-replay-model.js), tested in
`tests/test_lakehouse_replay.cjs`. This is an illustrative architecture, not a
prescribed AWS deployment. Reuse its visual patterns, not the design decisions.
