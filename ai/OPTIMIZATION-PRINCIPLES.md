# Optimization principles

A cheaper command does not necessarily make a cheaper engineering session.
Optimize the complete workflow without losing the evidence needed to trust
its result. This is a decision guide for maintainers, not agent startup
policy. The [research record](RETRIEVAL-RESEARCH.md) gives the measured scope
and limits behind the empirical observations.

## Principles

These are engineering defaults, not universal performance laws. The
observations about response count and reasoning use pertain to the measured
workloads; they are reasons to measure, not predictions for new workloads.

1. **Prefer deterministic mechanical optimizations over instruction-based
   behavioral optimizations.** A tool can reliably trim its own formatting;
   a prompt can only ask the agent to do less. Prefer a bounded change with
   a testable output contract when both approaches address the same waste.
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
5. **Do not generalize task-specific improvements without replication.** One
   favorable lookup or one small matched sample is not a class effect.
   Replicate within the proposed scope and test other task classes before
   changing a shared default.
6. **Keep instrumentation failures separate from engineering failures.**
   A missing or misclassified observation can invalidate a benchmark
   verdict without proving bad engineering. Preserve the original verdict
   and independent evidence; do not retroactively waive required checks.
7. **Justify complexity and research cost.** Implementation, review,
   maintenance, instrumentation and experiments all consume resources.
   Compare their cost and burden against a credible workflow saving.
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
    First ask whether the optional feature needs to run at all, or in every
    situation where it runs now. Explicitly assess what narrowing or removing
    it would sacrifice, including freshness, coverage and recovery.
11. **Do not confuse deterministic execution with deterministic agent
    behavior.** Identical arguments can produce identical mechanical
    results without fixing the agent's next choice. Treat selection,
    interpretation and stopping as separate claims.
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

These are decision rules, not claims of savings. In the
[lifecycle study](RETRIEVAL-RESEARCH.md#lifecycle-optimization-closeout),
startup dominated the Claude formatter replay, but ordinary refresh
frequency and checkpoint cost through continuation were not established.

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
| Novelty | Check prior verdicts; name the new evidence, supported control or changed constraint that warrants revisiting a closed question |
| Demonstrated inefficiency | Concrete evidence of unnecessary or disproportionate resource consumption |
| Material opportunity | A meaningful potential saving relative to the complete workflow |
| Controllable mechanism | A supported mechanism capable of addressing the identified inefficiency |
| Positive expected net benefit | Credible evidence that implementation and execution overhead will not outweigh the benefit |
| Evidence availability | Confirm the baseline, matched inputs, independent oracle and required observations are available before building a treatment or requesting live execution |
| Independent verification | Reliable measurement and independent correctness criteria |
| Reproducibility | A credible evaluation design capable of distinguishing improvement from normal execution variability |

Name the actual bottleneck, its measured prevalence, the affected task
classes and the resource to optimize. Identify the available control and its
expected implementation and runtime costs. State the correctness and
security implications, evaluation methodology, and explicit acceptance and
stop criteria. Assess the design up front; **demonstrate reproducibility
before adoption**, rather than assuming it before experimentation.

Stop at preliminary assessment if the inefficiency is not both material and
controllable. An unexamined area is not a reason to start research.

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
credible net saving per workflow, after added runtime and verification cost,
with investigation, implementation, evaluation, rollout and maintenance.
Use like units or justify conversions; subscription usage is not API billing.
Without measured prevalence or a credible bound on benefit, break-even is
unknown. See the [research infrastructure closeout](RETRIEVAL-RESEARCH.md#research-infrastructure-closeout)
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

The [retrieval mechanics closeout](RETRIEVAL-RESEARCH.md#retrieval-mechanical-efficiency-closeout)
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
its uncached rate. Only content after the shared segment (owned
instructions, environment context, prompt) can shrink without this
penalty.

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
default is not justified by the [effort pilot](RETRIEVAL-RESEARCH.md#native-reasoning-effort).
Consider cache disruption, latency and quality as well as tokens.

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
the opportunity gate. Normal engineering does not require reopening research.
