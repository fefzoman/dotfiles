# Optimization principles

A cheaper command does not necessarily make a cheaper engineering session.
Optimize the complete workflow without losing the evidence needed to trust
its result. This is a decision guide for maintainers, not agent startup
policy. The [research record](OPTIMIZATION-RESEARCH.md) gives the measured scope
and limits behind the empirical observations. The [category targets](OPTIMIZATION-TARGETS.md)
define success metrics and appropriate evaluation scope for each component.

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
   claiming a session saving.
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
   the technology implementing it. Prefer the simplest equivalent option;
   weigh its full engineering, instrumentation and research costs against its benefit.
8. **Optimize demonstrated bottlenecks, not hypothetical inefficiencies.**
   Measure frequency, cost and affected tasks. Distinguish the intrinsic
   cost of required functionality from work an equivalent alternative
   can avoid. An expensive operation alone does not establish waste.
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
15. **Treat diminishing returns as a legitimate conclusion.** Closing a
    research cycle can be better than pursuing smaller, less controllable
    gains. Record what's unmet and what new evidence would justify reopening.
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
  from ordinary work, not a sweep for hypothetical waste. A naturally observed
  detail about what made the work harder can inform the existing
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

Apply this preliminary assessment before implementing a candidate.

- Is the functionality necessary, and is its current activation frequency
  justified?
- Is the measured cost intrinsic to required behavior or mechanically avoidable?
- Can an existing native capability replace it with equivalent required behavior?
- Does the change eliminate cost, or transfer it elsewhere in the lifecycle?

Use **implementation optimization** to preserve equivalent functionality
while lowering execution cost. Use **activation optimization** to reduce the
frequency or scope of optional functionality through an explicit operational
decision. For the latter, name the coverage or capability that would be lost
and who is affected. An implementation no-go does not authorize narrowing
or removing the functionality.

| Gate | Required evidence |
|---|---|
| Category and evaluation scope | Declare the primary responsibility, metric, contract, baseline, acceptance threshold and evaluation level from [category targets](OPTIMIZATION-TARGETS.md) |
| Novelty | Name the new evidence, supported control or changed constraint that warrants revisiting a prior verdict. Before testing a policy addition, show which material obligation it adds beyond the existing instructions. |
| Demonstrated inefficiency | Concrete evidence of unnecessary or disproportionate resource consumption |
| Material opportunity | A meaningful gain against the declared category target, with measured prevalence and credible net value over the complete affected lifecycle |
| Controllable mechanism | A supported mechanism capable of addressing the identified inefficiency |
| Positive expected net benefit | Credible evidence that implementation and execution overhead will not outweigh the benefit |
| Evidence availability | Confirm the baseline, matched inputs, independent oracle, required authoritative observations and any necessary join keys are available before treatment or live execution. Distinguish missing evidence from evidence that exists but is poorly represented or not yet linked. |
| Independent verification | Reliable measurement and independent correctness criteria |
| Reproducibility | A credible evaluation design capable of distinguishing improvement from normal execution variability |

Name the actual bottleneck, its measured prevalence, the affected task
classes and the resource to optimize. Identify the available control and its
expected implementation and runtime costs. State the correctness and
security implications, evaluation methodology, and explicit acceptance and
stop criteria. Assess the design up front; **demonstrate reproducibility
before adoption**, rather than assuming it before experimentation.

Use the category targets to select the primary outcome, its denominator and
both absolute and relative materiality where relevant. Specify implementation
versus activation, downstream consumers, secondary limits, and why a live
workflow evaluation is or is not necessary. Freeze thresholds and stop rules
before treatment. Stop once a mandatory adoption gate is
unattainable unless the remaining measurements answer a separate question
whose value independently justifies their cost. The original workflow
targets remain strategic objectives, not mandatory primary metrics for
every independent component.

Stop at preliminary assessment if the inefficiency is not both material and
controllable. Reopen a closed decision only when materially new evidence, a
changed operational requirement or a new native capability alters its basis.
An unexamined area or an unmet target alone is not a reason to start research.

For repository information, distinguish a factual gap from a demonstrated
inefficiency. Before proposing more documentation, check whether existing
retrieval already exposes the relationship and identify the specific discovery
or reconstruction operation the change could eliminate. Required source,
caller, dependency, and final-state verification still count as necessary work.
Run an inexpensive independent correctness check on the baseline before
investing in experimental preparation. These are prospective qualification
rules, not measured performance effects; see the
[IEO-01 closeout](OPTIMIZATION-RESEARCH.md#ieo-01-information-environment-optimization-closeout).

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

Adopt a completed candidate only when its intended improvement is
reproducible within the declared scope, and all of the following hold:

- Engineering correctness, caller tracing and dependency coverage are preserved.
- Required verification still runs and remains independently verifiable.
- Security and permission boundaries are preserved.
- Net resource consumption justifies the additional complexity.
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

**The research has reached a practical control and optimization plateau under
its existing constraints. This is not proof of a mathematical efficiency
limit or global optimality.**

Further research needs at least one of: a newly demonstrated recurring
production inefficiency; a materially different supported client capability;
a deterministic mechanism that eliminates measurable work; or a deliberate
change to the architectural constraints. Every new proposal must still pass
the opportunity gate for its claimed scope. The [Workflow closeout](OPTIMIZATION-RESEARCH.md#workflow-execution-optimization-closeout)
distinguishes bounded exploratory qualification from an operational opportunity;
neither authorizes live execution. Normal engineering does not require
reopening research.
Use [optimization operations](OPTIMIZATION-OPERATIONS.md) to review new
evidence from ordinary work without restarting a research cycle.

## Match execution capability to task requirements

The cost of available capabilities can be incurred even when those capabilities are never invoked. Evaluate persistent tool definitions, discovery metadata, instructions and runtime context independently of actual tool execution.

Prefer explicit task-scoped activation over universal capability exposure. Use deterministic task selection where the required operation is already known. Do not introduce additional inference solely to select an execution environment unless its net benefit is demonstrated.

For model-facing capability changes, account for cache reuse, discovery overhead, capability escalation, response rounds and the complete affected workflow. A smaller initial context does not necessarily establish lower operational consumption.
