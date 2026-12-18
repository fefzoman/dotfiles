# Optimization principles

A cheaper command does not necessarily make a cheaper engineering session.
Optimize the complete workflow without losing the evidence needed to trust
its result. This is a decision guide for maintainers, not agent startup
policy. The [research record](OPTIMIZATION-RESEARCH.md) gives the measured scope
and limits behind the empirical observations. The [category targets](OPTIMIZATION-TARGETS.md)
define success metrics and appropriate evaluation scope for each component.

## Research policy — effective prospectively

The objective is to discover and adopt better engineering practices, not to
maximize the number of closed investigations. Maintain Configuration C and
current operational settings until a separate adoption decision. Historical
results, thresholds and verdicts are immutable. **The three gates below
supersede earlier prospective entry and reopening restrictions** in the
research record, targets and operating guide. A historical no-go is not a
ban on testing a genuinely distinct hypothesis, resolving a blocker, or
exploring a previously untested mechanism. No live test or deployment is
authorized by these documents alone.

## Principles

These are engineering defaults, not universal performance laws. The
observations about response count and reasoning use pertain to the measured
workloads; they are reasons to measure, not predictions for new workloads.

1. **Prefer deterministic mechanical optimizations over instruction-based
   behavioral optimizations.** A tool can reliably trim its own formatting;
   a prompt can only ask the agent to do less. Prefer a bounded change with
   a testable output contract when both approaches address the same waste.
   Observed noncompliance identifies a behavior to investigate, not evidence
   that adding instructions will improve it.
2. **Account for the complete lifecycle.** A cheaper stage can shift work
   downstream. For checkpoints, count generation, cache effects, recovery,
   rereads and subsequent inference through continuation. Verify the
   component independently, then measure the complete workflow before
   claiming a session saving. Budget and report preparation, controller and
   observer work, failed attempts, reconciliation and closeout even when no
   arm starts; distinguish unavailable costs from zero.
3. **Completed model-response count was a dominant contributor to cumulative
   provider input in the observed workloads.** Each recorded response can
   carry substantial input. Report both response count and average input
   per response; neither an arithmetic decomposition nor a tool count proves
   why a round occurred.
4. **Lower reasoning consumption does not guarantee lower overall context
   consumption.** Less reasoning output can coexist with higher cumulative
   input. Measure input, reasoning output and response count separately; do
   not infer effective context retention from usage counters.
5. **Preserve positive findings within their tested scope.** One favorable
   lookup or one small matched sample is not a class effect, and a result
   for a bundle does not establish an effect for any individual clause.
   Replicate within the proposed scope and test other task classes before
   changing a shared default.
6. **Keep instrumentation failures separate from engineering failures.**
   A valid data shape does not prove engineering correctness; a missing or
   misclassified observation can invalidate a verdict without proving bad
   engineering. Preserve original verdicts, independent evidence and required checks.
7. **Justify complexity and research cost.** Separate the mechanism from
   the technology implementing it. Keep qualification cost proportional to
   the plausible benefit and value of the decision. Reuse existing tools
   and fixtures; add supporting infrastructure only if the incremental
   cost is justified independently of what has already been spent.
8. **Distinguish exploratory hypotheses from established bottlenecks.**
   A plausible mechanism may be explored before its frequency or materiality
   is known. Measure those properties before claiming operational benefit.
   An expensive operation alone does not establish waste.
9. **Spend less controlling the agent than the behavior costs.** A control
   adds startup, context, runtime or maintenance overhead even when it has
   nothing to correct. Include that overhead and its actual coverage in the
   net comparison.
10. **Evaluate necessity and activation frequency before invocation cost.**
    Eliminating unnecessary calls can save more than speeding up each call.
    A per-call gain matters operationally only where the changed path runs.
    Ask whether the feature needs to run, and how often eligible workloads
    actually use it. Assess what narrowing or removing it would sacrifice,
    including freshness, coverage and recovery.
11. **Do not confuse deterministic execution with deterministic agent
    behavior.** Identical arguments can produce identical mechanical
    results without fixing the agent's next choice. Evaluate tool selection,
    execution and end-to-end workflow efficiency separately. A run that never
    activates the treatment cannot establish its performance effect. Forcing
    an invocation can establish what happens when the tool runs, not how often
    ordinary work selects it.
12. **Target a resource or operation that can actually be controlled.**
    Visibility is not authority. Name the supported control point and
    separate what it guarantees from what remains advisory or unobserved.
    Optimize the right layer: if process startup dominates, an inner-loop
    speedup has limited reach. Prefer an equivalent native capability;
    do not add a more complex runtime just to avoid startup without
    demonstrating a positive net benefit.
13. **Preserve independently verified component gains when a bundle fails.**
    Keep the evidence or isolate the component as a candidate. Do not deploy
    it automatically: downstream compatibility and net benefit still need
    their own adoption decision.
14. **Do not add architecture merely to compensate for probabilistic
    behavior.** Mediation adds failure modes as well as possible control.
    Require evidence of positive net benefit and a preserved trust boundary
    before taking on a new layer.
15. **Treat diminishing returns as a scoped conclusion.** Close a treatment
    when its evidence or cost warrants it; retain unresolved hypotheses and
    testable blockers separately. Do not infer that an unexplored mechanism
    cannot work from a previous study's inability to qualify it.
16. **Optimize each component against its primary responsibility and directly
    controllable resources.** An installer converges state; a diagnostic tool
    reconciles records; a retrieval tool supplies evidence. Choose the category's
    primary metric and functional contract before designing a treatment.
17. **Separate component success, integration eligibility and end-to-end
    improvement.** Changing a local retrieval behavior as intended, such
    as avoiding an inventory, does not establish a whole-task saving.
    Check downstream compatibility and net cost, then assess the agent
    workflow when the change can affect model-visible behavior.
18. **Evaluate reliability, correctness, resource efficiency and operational
    simplicity as distinct outcomes.** Fixing a false verification rejection
    can be valuable even when local execution becomes slightly slower. Report
    the actual outcome and its costs, not a fictitious token saving.
19. **Match evaluation scope to the change.** Use independent offline controls
    for mechanical properties that do not depend on the model. Require
    appropriate replicated native evaluations for agent-behavior or whole-task
    claims. Do not spend inference on properties already established offline.
20. **Accept smaller independently verified improvements when they have a
    positive net benefit.** A component need not independently meet the global
    token target. Its absolute saving or reliability benefit, frequency,
    integration cost and maintenance must justify adoption. Do not retroactively
    relax historical acceptance criteria or waive mandatory safety gates.
21. **Optimize total resource consumption per independently verified successful
    engineering outcome.** Charge failed and incomplete attempts to the work
    that produced them, but count only independently verified outcomes in the
    denominator. Compare resources in their own units; a gain in one does not
    erase a regression in another.

22. **Use the cheapest experiment that can change a decision.** Start with
    one falsifiable uncertainty, a bounded control and an independent check.
    Do not require production recurrence or proven payback to learn whether
    a mechanism works. Do not repeat a failed experiment without a specific
    changed factor or a prospectively justified replication.
23. **Contain blockers.** Identify the missing prerequisite and price the
    cheapest safe remedy before starting it. If it cannot fit the remaining
    allowance, including closeout, record the blocker and stop rather than
    expanding the project or budget. Judge continuation on future costs
    and benefits, not sunk cost.

These are decision rules, not claims of savings. In the
[lifecycle study](OPTIMIZATION-RESEARCH.md#lifecycle-optimization-closeout),
startup dominated the Claude formatter replay, but ordinary refresh
frequency and checkpoint cost through continuation were not established.

### Engineering practice

These are established maintainer decision rules. Apply them in ordinary work
now, without new runtime mechanisms, mandatory procedures or persistent
agent instructions:

- **Deliver information at the first stage that needs it.** When creating or
  maintaining instructions, skills or references, consider who needs the
  information and when. Keep persistent obligations in force from the outset;
  use scoped or on-demand delivery only if the information reliably arrives
  before the decision that needs it.
- **Resolve consequential ambiguity before implementation.** When specifying a
  task, settle the smallest question that could change what is built or
  verified. This does not require a clarification round or a planning artifact.
- **Treat architecture as a recurring engineering cost.** When deciding on a
  design, weigh what future changes will cost to understand, modify and verify
  against the contracts the design protects and the cost of simplifying it.
- **Let observed friction surface candidates.** Start with concrete obstacles
  from ordinary work, not a sweep for hypothetical waste. Prefer workloads
  worth doing even if the optimization yields no gain. An observed obstacle
  can inform the existing
  [screening process](OPTIMIZATION-OPERATIONS.md#from-observation-to-decision);
  it is a lead, not proof of avoidable work.

The [EP-01–EP-04 protocols](OPTIMIZATION-TARGETS.md#6-prospective-engineering-practice-protocols)
are conditional experiments for specific optimization mechanisms. Their gates
restrict experimental research and treatment implementation, not ordinary
application of these practices. Neither a decision rule nor a proposed
experiment demonstrates an efficiency improvement. Measured improvements
belong in the [research record](OPTIMIZATION-RESEARCH.md), limited to what
the evidence verified.

## Optimization opportunity gate

This heading is retained for existing links. The opportunity assessment is
now **Gate 1 — Exploration**, not the full adoption qualification. The
[operating guide](OPTIMIZATION-OPERATIONS.md) defines the two research routes,
budgets and closeout. The [targets](OPTIMIZATION-TARGETS.md) define category
metrics and validation contracts.

| Gate | Question | Evidence required to proceed | Not required yet |
|---|---|---|---|
| **1 — Exploration** | Is a plausible, strategically relevant mechanism worth a cheap test? | One falsifiable hypothesis, distinct mechanism or unresolved blocker, primary metric, plausible route to improvement, candidate workload or fixture, independent check or bounded plan to establish it, permission/isolation boundary, cost ceiling and stop rule. | Verified ordinary-work recurrence, measured avoidable cost, proven net benefit, production cohort, replicated results. |
| **2 — Experimental validation** | Does the treatment improve a defined workload? | Actual matched baseline and treatment, frozen contract and metrics, independent correctness oracle, reliable required observations, appropriate repetitions and all-attempt accounting. Use a bounded feasible scope first; measure effect and limitations. | Production-wide prevalence or established 90-day payback. A narrow or synthetic result need not generalize. |
| **3 — Operational adoption** | Is the verified change worthwhile and safe in the intended operational scope? | Reproducible applicable L1/L2/L3 evidence, compatibility, measured eligible frequency, credible positive net benefit, known trade-offs, permission and owner authorization, rollout and rollback. | A global benefit if adoption is explicitly limited to a validated task class or component. |

Gates are decision stages, while L1/L2/L3 are evaluation scopes (component,
integration, workflow). They are not interchangeable. Gate 1 can authorize
preparation or a feasibility probe only within the owner's approved research
scope; Gate 2 authorizes only the separately approved comparison. No live
inference, ordinary profile change or deployment follows automatically from
passing either gate. A failed gate closes the particular proposed next step,
not every possible variant of the mechanism.

### Gate 1 — Exploration admission

A proposal can start from an observed friction point, a prior unresolved
finding, a new mechanism or native control, a credible engineering analogy,
or a deliberate change in constraints. An owner can nominate a high-leverage
question without first finding recurring production waste. Prefer hypotheses
that could reduce whole-workflow rounds, input, rework or required engineering
work, or meet a category-specific goal. A targeted synthetic/disposable fixture
is acceptable to establish mechanism feasibility; mark it as such.

Name what changes, what work might disappear (or what reliability improves),
why existing results do not settle the question, the smallest informative
probe, and how it could falsify the hypothesis. Check existing capabilities
and guidance to avoid duplicate work. A policy treatment must either add a
distinct obligation or identify a distinct testable delivery/behavior mechanism;
a duplicate instruction alone is not a candidate. Keep unsupported controls
and architecture changes as explicit feasibility questions, not assumed powers.

Use **implementation optimization** for equivalent behavior at lower cost and
**activation optimization** for changing optional scope or frequency. State
any lost coverage and affected users; an activation probe is not permission to
remove an operational capability. A deliberately changed constraint requires
owner approval before a treatment can rely on it.

Do not demand a production denominator before admitting exploration. Estimate
an optimistic benefit bound if useful for ranking; label assumptions and
unknowns. Gate 1 stops when there is no distinct, testable mechanism, no safe
and bounded route to an informative check, or the expected information value
does not justify even the small research cost. When a prerequisite is missing,
first consider the least-cost safe resolution rather than automatically defer.
A plausible large benefit is a reason to test, not a measured saving.

### Gate 2 — Experimental validation

Before executing a scored comparison, freeze the workload, actual baseline,
version and effective settings, primary and secondary metrics, correctness and
security contract, independent oracle, authoritative observations, matching,
acceptance threshold, budget and stop rule. Validate the observer and baseline
with inexpensive positive and negative controls. Use a single factor where
possible; when testing a bundle, do not attribute its result to a clause.
Use offline checks for mechanical claims and native tests where model behavior
is the question. A forced activation can validate conditional behavior, never
ordinary activation frequency. Separate feasibility, exploratory directional
results and replicated validation. A one-pair pilot cannot establish a class
effect or support shared-default adoption.

Require the evidence needed for the **specific claim**: do not demand unrelated
cross-layer joins, a full production cohort or future payback to measure a
bounded effect. If required evidence or correctness cannot be established,
withhold the affected verdict; report a specific instrumentation, compatibility,
activation or workload blocker. A pre-approved bounded repair can restore
readiness for a new attempt; never silently replace, rescore or discard the
original. Stop when the experiment's mandatory gate is unattainable unless an
independently justified remaining question is within the approved budget.

For information-environment treatments, name the semantic relationship and
specific discovery or reconstruction operation the proposed delivery could
eliminate. Check whether existing retrieval exposes it. Use a safe representative
fixture and an independent baseline check; required source, caller, dependency
and final-state verification remain mandatory. Ordinary recurrence is needed
for operational value, not for this controlled mechanism study.

### Decision dispositions

Use a primary disposition plus separate L1/L2/L3 verdicts and blocker codes.
Historical labels remain unchanged; map them prospectively by evidence, not
by the word CLOSED or NO-GO alone.

| Disposition | Meaning |
|---|---|
| Rejected — empirical | A valid comparison missed its frozen target or demonstrated a mandatory regression in the tested scope. |
| Rejected — architectural | No supported mechanism satisfies the declared architectural/functional constraints. |
| Deferred — economic | Scoped effect or credible bounds do not justify operational cost, or payback cannot yet be established. |
| Blocked — infrastructure | Required instrumentation, environment, authorization or execution path prevented a valid test. |
| Untested — opportunity gate | No informative treatment ran; specify missing workload, oracle, activation, attribution or other prerequisite. |
| Verified — component only | Valid L1 (and possibly bounded L2) result; no demonstrated workflow gain or operational adoption. |
| Verified — scoped experiment | Valid measured result in a defined workload, not necessarily replicated or adopted. |
| Adopted — operational | Owner-approved change within the applicable verified and economic scope. |

Use additional blocker codes when needed: `EFFECT_REGRESSION`, `LOW_BENEFIT`,
`CONTRACT`, `NATIVE_CONTROL`, `OBSERVABILITY`, `PREVALENCE`, `NONACTIVATION`,
`INFRASTRUCTURE`, `WORKLOAD_ORACLE`, `BUDGET`, `AUTHORIZATION`, `OUT_OF_SCOPE`.
Record the actual test level and whether the treatment ran. Mixed outcomes may
need one disposition per scope. Audit-only findings and owner exclusions are
not experimental failures. Do not equate unknowns with zeros.

For empirical rejection, reopening requires a distinct treatment, changed
condition or independently justified replication addressing that result. For
architectural rejection, it requires a plausible supported alternative or
explicitly changed constraint. For economic deferment, test a cheaper mechanism,
more relevant scope or improved benefit/frequency evidence. For infrastructure
and untested outcomes, a bounded experiment to resolve the named blocker or
learn the missing property is sufficient for Gate 1; no new ordinary incident
is mandatory. Do not rerun an unchanged blocked protocol.

### Research cost and break-even

Separate investigation (discovery through review and closeout) from benchmark
consumption (including calibration, failed and incomplete attempts). Reconcile
each native response once against recorded totals; do not sum overlapping
cohorts, count reasoning again as output, or attribute usage to phases the
records cannot distinguish. Keep provider usage, setup, local execution,
observer overhead and measured engineering time separate. Note nested timings
before adding them. Token Profiler can reconcile supported native usage; Agent
Feedback flags possible repeats but does not establish avoidable cost.

Over a declared horizon, compare the eligible workflow count times the
credible net saving per workflow, after added runtime and recurring
verification costs, with the remaining costs of investigation, implementation,
validation, rollout and maintenance. Record past research spend separately;
it is sunk when deciding whether to adopt. Use like units or justify
conversions; subscription usage is not API billing.
Without measured prevalence or a credible bound on benefit, break-even is
unknown. See the [research infrastructure closeout](OPTIMIZATION-RESEARCH.md#research-infrastructure-closeout)
for the evidence limits in practice.

### Adoption gate

**Gate 3 — Operational adoption.** Adopt a completed candidate only when its intended improvement is
reproducible within the declared scope, and all of the following hold:

- Engineering correctness, caller tracing and dependency coverage are preserved.
- Required verification still runs and remains independently verifiable.
- Security and permission boundaries are preserved.
- Measured eligible frequency and credible net resource benefit over a declared
  horizon justify research remaining, rollout, maintenance and additional
  complexity (or an explicitly accepted reliability trade-off).
- Known regressions and limitations are explicitly accepted.

A **mechanical improvement** changes a measurable component while preserving
its contract. A **task-specific improvement** changes outcomes reproducibly
for a defined task population. A **global improvement** supports a shared
default across the intended workloads and environments. Evidence at one level
does not clear the next. A deterministic parameter change is mechanical;
its resulting agent behavior need not improve deterministically.

Use three separate evaluation verdicts, detailed in the
[category targets](OPTIMIZATION-TARGETS.md#1-strategic-objective-and-evaluation-levels):

- **L1 — Component:** measure the chosen category outcome and verify its local
  contract; preserve isolated gains even if broader validation fails.
- **L2 — Integration:** verify supported consumers, relevant runtime behavior,
  functional obligations, security and the net benefit over the intended scope.
- **L3 — Workflow:** establish replicated end-to-end effects where model-facing
  changes or workflow claims warrant live evaluation.

An external mechanical change may be adopted at L2 if its net benefit is
established and unchanged model-facing behavior and relevant runtime paths make
L3 demonstrably inapplicable. Record that rationale. Model-visible or behavioral
changes normally require L3 before adopting a shared default. An L1 gain that
breaks a consumer remains isolated. A failed L3 gate cannot be overridden by
an unrelated local saving. Keep original historical gates and verdicts intact;
no new target authorizes a deployment or another experiment.

The [retrieval mechanics closeout](OPTIMIZATION-RESEARCH.md#retrieval-mechanical-efficiency-closeout)
shows why these levels matter: faster identifier preparation did not
establish a warm-cache benefit, better latency tails or savings for a
whole task. Preserve the component evidence without treating it as
approval to adopt the patch.

## Fundamental strategies

| Strategy | Mechanism |
|---|---|
| Reduce inference cost | Minimize necessary input context and avoid redundant content |
| Reduce inference frequency | Eliminate unnecessary model-response rounds |
| Bypass inference | Execute explicitly specified mechanical operations directly |
| Control native execution parameters | Use supported model and reasoning-effort settings when justified by evidence |
| Restructure engineering execution | Change where work is divided, checked and handed off without replacing the native runtime |
| Change execution architecture | Obtain greater control over context lifecycle, operation mediation or decision boundaries |

### Reduce inference cost

Control static inputs and the payload your tools produce: scope, clipping
and serialization. The native client and model still determine which
evidence is requested, delivered or retained. This is feasible for owned
inputs and formats, not for unobservable provider request context. Require
an independently checked evidence contract and provider usage measurements
for an inference claim. Shorter output may break consumers, hide necessary
evidence or trigger another round.

Changing the client's default static prefix can forfeit provider cache
warmth that the default has from the first call. In Research 8 the
default Codex prefix arrived 80% cached in every new session, while
each trimmed variant arrived uncached, including an immediate repeat.
Weigh removed tokens at their cached rate and the new cold prefix at
its uncached rate. Content after an unchanged shared segment (owned instructions, environment
context, prompt) is a preferable candidate for avoiding this specific prefix
penalty; cache behavior still needs measurement.

### Reduce inference frequency

Control whether an explicit, known operation needs a separate decision or
whether independent work with known inputs can run together. Autonomous
response count and stopping remain model-dependent. Native batching is
available; there is no demonstrated control that forces fewer autonomous
rounds while preserving normal engineering. Require reconciled completed
responses and workflow usage, with correctness checked independently.
Grouping can obscure errors or provenance; do not group operations whose
inputs depend on earlier results.

### Bypass inference

Use a trusted caller or user-supplied operation to execute a fully specified
mechanical task directly. Determinism starts after the operation and its
arguments are known and authorized; free-form intent and evidence sufficiency
remain semantic decisions. Direct native commands are feasible for explicit
operations, not a general bypass for autonomous routing. Verify equivalence,
permissions, output and avoided work. Extra preparation is not a saving if
the agent still has to repeat it.

### Control native execution parameters

A supported invocation or profile can select a model or request an effort
level. It does not guarantee provider-effective settings, better reasoning,
fewer calls or smaller input. Verify client support and local resolution;
where provider application is unobservable, label it unknown. Require
replicated end-to-end improvements with independent quality gates. New
session settings are feasible in the native clients; changing a shared
default is not justified by the [effort pilot](OPTIMIZATION-RESEARCH.md#native-reasoning-effort).
Consider cache disruption, latency and quality as well as tokens.

### Restructure engineering execution

Use a boundary only where a verified intermediate artifact can inform the
next decision or let recovery retain valid work. Test explicit decomposition
in a continuous native context separately from moving the same phases into
fresh contexts. A new session alone does not validate the artifact, isolate
permissions, or prevent duplicate work. The [provisional Workflow scope](OPTIMIZATION-TARGETS.md#7-workflow-execution-optimization)
defines how to test this strategy; it is not a planning requirement for
ordinary work.

### Change execution architecture

A trusted runtime can in principle own context lifecycle or mediate exact
operations; semantic task interpretation and sufficiency still need a
separate decision. This requires a supported control boundary, authority for
all alternate routes, and retention of legitimate editing and verification.
Demand isolation evidence, independent correctness and measured net benefit.
Extra mediation adds startup, maintenance and failure modes. Comprehensive
operation binding was not demonstrated under the maintained native client
constraints; changing architecture is a different decision, not an
established optimization opportunity.

## Practical optimization boundary

| Under direct engineering control | Model-dependent or insufficiently observable |
|---|---|
| Retrieval algorithms and query execution after selection | Autonomous tool selection and semantic interpretation |
| Output formatting and evidence budgets in owned tools | Recognition of sufficient evidence and effective context retention |
| Static configuration and explicit supported execution parameters | Completed response-round count and autonomous stopping decisions |

**The historical research reached a practical control and optimization
plateau under its constraints, not global optimality.** It established real
regressions and bounded component gains, but also left mechanisms untested
because of the prior entry rules. Do not treat the latter as evidence of
ineffectiveness.

Continue ordinary engineering without a compulsory review cycle. In parallel,
maintain a small research question register and permit owner-directed,
prebudgeted exploration under Gate 1. Prioritize high-leverage workflow and
engineering-practice questions over low-impact component tuning. Ordinary
production evidence is valuable but is not the sole source of a research
hypothesis. Prior verdicts constrain claims and adoption; they do not bar a
new bounded test that directly addresses their uncertainty. Changing the
native-client or permission constraints remains an explicit owner decision.
See the [operating guide](OPTIMIZATION-OPERATIONS.md) for the research route.

## Match execution capability to task requirements

The cost of available capabilities can be incurred even when those capabilities are never invoked. Evaluate persistent tool definitions, discovery metadata, instructions and runtime context independently of actual tool execution.

Prefer explicit task-scoped activation over universal capability exposure. Use deterministic task selection where the required operation is already known. Do not introduce additional inference solely to select an execution environment unless its net benefit is demonstrated.

For model-facing capability changes, account for cache reuse, discovery overhead, capability escalation, response rounds and the complete affected workflow. A smaller initial context does not necessarily establish lower operational consumption.
