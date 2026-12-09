# Analytical reports and decision support

Select the representation based on the decision and the evidence, not a quota of charts.
Use a decision matrix for qualitative capabilities and trade-offs. Never convert a qualitative assessment into a numeric score without explicit criteria, weights and evidence. Unknown is not zero. Avoid radar charts or comparative performance bars when benchmarks are missing.

Before markup, inventory quantitative facts and distinguish **measured**, **documented**, **illustrative**, **user-entered**, and **derived** values. Keep these labels next to the visual or result, not just in an introduction. Retain provenance, units, measurement conditions and uncertainty. Do not fabricate rates, distributions, benchmarks or confidence intervals. If measurements are unavailable, provide a measurement plan and use only defensible scenario inputs or symbolic formulas.

| Decision question | Preferred representation | Acceptance condition |
|---|---|---|
| Which alternative has a documented capability? | Semantic matrix | Consistent criteria; unknowns and caveats visible |
| How is a fixed budget consumed? | Proportional stacked bar, budget chart | Segment size represents value on a common scale; show target, reserve and overrun |
| How does the outcome change with inputs? | Calculator / sensitivity explorer | Validated inputs; derived results; reset and static default; assumptions and units visible |
| How do measurements compare? | Appropriate quantitative chart | Same metric, units and workload conditions; source and sample size available |
| What would change the recommendation? | Conditional decision rules or decision tree | Explicit preconditions; no unsupported rankings; identify unresolved measurements |

When a report includes a numeric budget, capacity constraint or explicit formula, apply the mandatory [semantic opportunity gate](semantic-acceptance.md). If its quantity is central to the reader's decision, encode magnitude proportionally rather than with equally sized cards. If user-controlled inputs can expose meaningful trade-offs and a defensible model exists, implement a calculator; do not default to a single fixed example. Record why a static representation is sufficient if no exploration is useful. If the model requires missing inputs, leave those inputs blank, display unknown outputs rather than zero, and allow the reader to supply them. Do not require interaction when a static chart or table is enough. Preserve a readable non-JS default.

For costs specify billing units, time window, minimums, fixed vs variable allocations, idle time and exclusions. Treat each separately billed resource with different duration or rate separately; do not imply a simplified compute comparison is a full vendor quote. For latency distinguish processing time from end-to-end freshness, serial scenario budgets from measured percentiles, and target from observed attainment. Do not sum percentiles as though they were a joint percentile.

For calculators use `data-object="custom"` until a reusable contract exists. Use one pure calculation model and derive all results and visual marks from it. Test exact thresholds, overrun, zero, missing rates, invalid inputs and any billing minimums. Make invalid input clear; if retaining the previous valid display, say so explicitly. Check that controls update the actual chart/results, not only labels. For proportional charts use a shared baseline and scale; if the scale changes, show it and keep the threshold anchored to its actual value.

## Worked reference

[Enhanced Iceberg decision report](examples/iceberg-five-minute-decision-enhanced.html) preserves the evidence-qualified matrix and adds a proportional, editable latency budget and a compute-only scenario calculator. [Pure model](examples/decision-model.js); `node tests/test_decision_model.cjs` verifies calculation outcomes and invalid inputs. The default durations are illustrative and the prices are deliberately blank. The static validators alone cannot assess quantitative accuracy or whether the decision can be justified.
