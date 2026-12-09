# Semantic opportunity acceptance gate

This is the human-facing quality gate, not a new component API or a diagram quota.
The agent performs it against the actual deliverable before reporting completion.
Use it alongside the structural validators. The user need not explicitly ask for
particular widgets when requesting a composed HTML document.

## 1. Identify opportunities before writing HTML

Review the source or prompt, all major sections, and the intended reader's tasks.
For each important mechanism or decision, ask what the reader must understand,
inspect, predict, calculate, compare or do. Include important relations implicit
in the source. Do not create an opportunity for every paragraph. A coherent model
may cover multiple questions. Use one working-plan row per significant opportunity:

| Reader question / source | Trigger | Candidate representation | Expected observable result |
|---|---|---|---|
| What happens when a consumer restarts with uncommitted progress? | Alternative failure boundaries | Scenario selector + state view | Durable output, restart position, replay outcome change together |

## 2. Select based on usefulness and feasibility

| Trigger | Required behavior when central and feasible | When a simpler representation is sufficient |
|---|---|---|
| References, ownership, topology or dependencies | Draw distinct visible entities, meaningful connectors and boundaries | A genuinely textual definition or small explicit comparison answers the question without a graph |
| Changing relationships, ordered positions or resources | Show actual state and deltas; use a visual stepper for one execution trace, or exploration for meaningful alternatives | A fixed before/after comparison conveys the complete change and reader has no useful alternative to explore |
| Variable formulas, rates, limits, budgets or capacity | Implement a parameterized model when the reader needs to evaluate alternatives; render outputs and constraints from the model | A fixed historical result, constant conversion or exact lookup needs no scenario calculation |
| Operational diagnosis or branching choice | Provide navigable branches: conditions, next diagnostic actions, destination procedures and verification | A genuinely linear procedure has no material branch |
| Multiple facets of one mechanism | Compose complementary views with consistent entities, values and operation meanings | One existing view already makes all relevant facets perceptible |
| Fixed qualitative comparison, glossary, reference | Keep accurate semantic tables, prose, code and definitions | This is usually sufficient; do not add interactivity merely for novelty |

If a significant opportunity meets its trigger and a faithful implementation is
feasible, implement it. The decision is not based on available examples, the amount
of markup, a widget quota, or whether the user named a component. Prefer a native
HTML or SVG object with minimal JS; use `data-object="custom"` when no existing
contract fits. Follow existing accessibility, fallback and theme contracts.

### Quantitative and interaction requirements

- Distinguish documented, measured, illustrative, user-entered, derived and unknown
  values at the point of use. Never invent vendor measurements or scores.
- If a valid formula is known but inputs are unknown, expose blank fields with units
  or clearly labeled illustrative defaults. Show unavailable outputs as unknown.
- A missing model or unsupported relationship can be a blocker; missing benchmark
  inputs alone are not a blocker when a parameterized model is defensible.
- Compute output, chart marks and status from the same pure model. Test boundaries,
  missing/invalid input, alternative outcomes and invariants. Exercise the actual
  controls in a browser when available. A static chart with inert controls fails.
- A valid model may have limited scope. State its assumptions and do not represent
  scenario outcomes as measured behavior or an established service guarantee.

## 3. Review the actual deliverable

Resolve each planned opportunity against the actual HTML (not metadata alone).
Also inspect the complete document for newly apparent opportunities that the plan
missed. Use these four dispositions and the following evidence:

| Final disposition | Evidence required |
|---|---|
| Implemented | Actual section anchor, data-source or other precise locator; what is visibly represented or computed; relevant checks and any unverified behavior |
| Static representation sufficient | Actual locator and a specific reason why the static object fully answers the reader question; explain why exploration would not add useful information |
| Not applicable | Concrete scope or semantic reason the trigger does not apply, including explicit user constraints |
| Blocked | Specific unavailable prerequisite, retained fallback, effect on reader task, and disclosure in final response |

A generic claim such as "static is sufficient", "not requested", "not needed",
"the validator passed", or "no benchmark data" does not satisfy the gate. A
Blocked row remains unresolved; do not report it as implemented or accepted.
If an opportunity is feasible and useful but not addressed, revise the output,
then repeat the review and relevant checks. Do not solve a missing representation
by adding metadata to otherwise unchanged markup. Do not inflate the count of
objects to compensate for omissions. Keep the record in the working plan (a brief
review summary in the delivery response); do not append review logs to the reader's
HTML or create extra deliverables unless requested.

## 4. Contrastive evaluation cases

These cases are for evaluating selection, not for copying domain examples into
unrelated documents. Test the skill with the original prompt alone. Evaluate the
actual output against these expectations; structural passing is not sufficient.

| Case | Unacceptable shortcut | Adequate representation |
|---|---|---|
| Kafka capacity planning: variable arrival rate, consumer capacity and outage | Fixed backlog chart only, even if formula is present | Calculator with independently editable assumptions, backlog and drain time; no finite recovery when backlog is positive and capacity is at or below arrival; consistent chart and units |
| Iceberg metadata: snapshot references and expiry | Table of snapshot IDs only; arrows in text | Visible shared reference graph; if reader must explore time travel/expiry alternatives, selection highlights reachable objects and explains retention constraints; no implication that expiration instantly removes all files |
| Spark execution: shuffle and skew | Prose or static box sequence that hides redistribution | Graph and/or ordered partition contents demonstrating shuffle; if comparing partition counts or skew outcomes, use a small parameterized model with visible task loads |
| Airflow queued tasks runbook | Disconnected symptom list and commands | Navigable branching diagnosis with evidence-dependent next steps, safe remediation and verification; no simulated production commands |
| Git command reference | Arbitrary stepper for each command, or ambiguous reset semantics | Lookup matrix and/or state-area diagram showing which areas are affected; interactive controls optional when lookup is sufficient |
| Benchmark-free decision report | Invented scores or omitted decision-critical formula | Evidence-qualified matrix and scenario calculator with missing rates left blank; no measured claims |
| Simple glossary or explicit faithful conversion | Unrequested diagrams, calculations or changes to content | Native definitions/prose or faithful source markup; record scope reason if relevant |

For examples of implemented experiments, see [Kafka delivery semantics](examples/kafka-consumer-groups-enhanced.html), [lakehouse recovery](examples/near-real-time-lakehouse-enhanced.html), and [latency/cost decision report](examples/iceberg-five-minute-decision-enhanced.html).
