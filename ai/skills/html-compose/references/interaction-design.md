# Interaction design: walkthrough vs experiment

Visual encoding is independent of interaction. Choose the appropriate encoding
using visual-reasoning.md, then choose what the reader can do.

| Reader task | Interaction | Acceptance condition |
|---|---|---|
| Follow one known causal sequence | Visual stepper | Stable entities, visible transitions, previous/next/reset |
| Compare alternative policies or parameters | Scenario selector / experiment | Inputs change the computed outcome, not merely its label |
| Explore legal operations | State-machine playground | Actions have preconditions; invalid actions are disabled or explained |
| Predict a consequence | Prediction + reveal | Answer and explanation follow the same model |
| Compare fixed values | Static table/diagram | No interaction needed |

Apply the mandatory [semantic opportunity gate](semantic-acceptance.md). A good fixed
walkthrough is sufficient for one known sequence, not for a central question about
alternative outcomes. Implement a functional experiment when alternative inputs
materially change an outcome the reader needs to understand and the model is
defensible. Do not replace a good fixed walkthrough merely because an experiment is
possible; a complementary experiment can answer a different question.
For an experiment, define input domains, state, transition or outcome function,
invariants, and a finite set of expected outcomes. Keep pure model logic separate
from rendering and test the boundaries and invalid inputs. Use one source of truth
for the model and visible values; no hardcoded unrelated counters. Keep assumptions
and the essential explanation readable without JS. Label illustrative models.
Use `data-object="custom"` for an experimental lab until a reusable pattern
emerges. This is not a relaxation of the graph stepper contract.

## Worked example: Kafka delivery semantics

The independent v4 Kafka lesson correctly uses a graph for partition ownership
and ordered log cells for local and committed offsets. Its fixed trace illustrates
at-least-once replay. An additional experiment compares commit-before-write,
write-before-commit, and atomic Kafka transactions at three crash boundaries.
The result shows durable output count, committed offset, replay and final outcome.
No external service is simulated as part of the Kafka transaction.

See [complete enhanced example](examples/kafka-consumer-groups-enhanced.html),
[pure model](examples/failure-window-model.js), and
`tests/test_failure_window.cjs` (run with Node.js). These tests exercise model
logic only; run browser tests separately for actual controls and responsive layout.
