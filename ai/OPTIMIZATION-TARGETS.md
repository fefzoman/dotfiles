# Optimization targets by category

This document defines prospective engineering targets for the ten categories in
[INVENTORY.md](INVENTORY.md) and a [provisional cross-category Workflow scope](#7-workflow-execution-optimization).
It complements the [optimization principles](OPTIMIZATION-PRINCIPLES.md), the operational
[toolchain guide](TOOLCHAIN.md) and the historical
[optimization research record](OPTIMIZATION-RESEARCH.md). It is a maintainer
reference, not agent startup policy, a backlog or authorization to run research.

## 1. Strategic objective and evaluation levels

The original workflow objective remains lower cumulative provider input, fewer
unnecessary response rounds and tool calls, and less total engineering work,
without sacrificing correctness, caller/dependency tracing, final-state
verification, security or legitimate capabilities. The historical targets were
20% less cumulative input and 15% fewer native tool calls versus A. Only the
call target was met in the original sample; deterministic selection and policy
compliance remain unmet. Do not change these historical verdicts.

Category targets measure what a component actually controls. They are not
predictions of whole-task savings and must not be added together.

| Level | Question | Required evidence |
|---|---|---|
| L1 — Component | Is its own responsibility fulfilled more efficiently or reliably? | Matched mechanical measurements or independent correctness controls, within declared scope. |
| L2 — Integration | Is the change safe and worthwhile in the supported toolchain? | Contract and downstream compatibility, permissions, lifecycle costs, regressions and break-even. |
| L3 — Workflow | Does the change improve agent execution? | Replicated matched native sessions with independent engineering gates when a workflow claim or model-facing change warrants them. |

A verified L1 gain is worth recording even if L2 or L3 fails. A purely external
mechanical change may be eligible for adoption at L2 without a live model
benchmark if effective model inputs, tool behavior and relevant runtime paths
are demonstrably unchanged. Record why L3 is not applicable; do not assume it.
Changes to model-visible evidence, policy, skills, exposed capabilities, effort
or context lifecycle normally require appropriate live evidence before becoming
shared defaults. No component is automatically adopted on its local result.

## 2. Target register

The thresholds below are proposed default **prospective screening and acceptance
references**, not estimates of available savings, mandatory improvement quotas or
retroactive gates for closed experiments. Choose one primary improvement metric
(or a deliberately defined combination) and its relevant denominator before
implementation. Alternatives separated by “or” are not simultaneous requirements.
Where both relative and absolute thresholds are specified, both apply. Freeze
any justified workload-specific adjustment before measuring a candidate.

| Category | Primary responsibility | Example material primary improvement |
|---|---|---|
| Runtime | Equivalent native execution and session continuity | Startup −20% and ≥100 ms saved; or meaningful cache-aware context reduction (initial footprint screen ≥10%). |
| Retrieval | Acquire necessary evidence efficiently | Evidence tokens −10%; or median retrieval latency −15% and ≥50 ms saved; or material component CPU −20%. |
| Skill | Reusable workflow execution | On-demand content −15% and ≥100 local tokens; or mechanical helper/workflow −20% and ≥100 ms for timed helpers. |
| Policy | Sufficient instructions with minimal footprint | Persistent owned instructions −10% and ≥200 local tokens, or correction of proven incorrect composition. |
| Lifecycle | Necessary automatic work and recovery | ≥0.5 s blocking time saved per affected task; or ≥20% of material automatic overhead; or eliminate demonstrated redundant inference. |
| Integration | Required capabilities with minimal exposure | Model-facing footprint −10% or ≥500 tokens, with material net benefit; or startup −10% and ≥100 ms saved; or material idle-resource reduction. |
| Diagnostics | Accurate observability at low cost | Manual processing −20% and ≥100 ms saved; or automatic blocking ≥0.5 s saved per affected task; or independently verified accounting/coverage improvement. |
| Research | Reliable conclusions at justified cost | Correct a demonstrated observation defect; or lower cost per valid matched pair/evaluation with unchanged validity. |
| Installation | Correct, idempotent configuration convergence | Eliminate unnecessary managed-payload writes or package operations; or material installation latency −20%; or fix a demonstrated verification defect. |
| Dependency | Minimal required software and process resources | Material footprint or peak RSS −20%; or process startup −20% and ≥50 ms saved. |

Meeting a numerical screen alone does not establish materiality. Use measured
frequency, absolute cost, tail latency, affected workloads, compatibility and
maintenance burden. For reliability improvements, quantify defect/coverage
changes and acceptable resource budgets instead of inventing token savings.

## 3. Category contracts and measurement

### Runtime

**Control:** native settings, explicitly selected modes, initialization and
supported continuation controls. Measure startup to readiness, fixed context,
cache-read and uncached input, response count, recovery latency and repeated
work. Preserve authentication, permissions, required native capabilities,
session persistence and recovery where needed. Compare exact versions, effective
profiles, mode, model and effort, with cold/warm state and cache limitations
reported. No inference claim from local startup or prompt assembly alone.

**Target state:** zero proven redundant process launches; all evaluated sessions
linked to verified local settings; equivalent recovery; no unexplained material
cache or latency-tail regression. A smaller prefix that loses provider cache
warmth is not automatically cheaper. Use a native matched workflow evaluation
for changes affecting inference or session continuity.

### Retrieval

**Control:** query execution after selection, indexing, freshness checks, output
budgets and rendering. Measure median/p95 latency, CPU, logical reads, I/O, local
evidence bytes/tokens and cache-state-specific costs. Scope comparisons to the
same operation, source snapshot, ranking contract and cache state.

**Target state:** preserve 100% independently required evidence and compatible
source locations, ordering, errors and explicit expansion; zero avoidable source
rereads for identical valid inputs; zero source-content reads on an unchanged
warm cache where freshness can be preserved (metadata validation may remain).
Preserve tracked/untracked and ignore semantics, permissions and all supported
consumers. Do not infer zero need for further retrieval from native stdout.
No material p95 regression without a separately justified trade-off. For
model-visible changes, test downstream parsing before considering live behavior.

### Skill

**Control:** registration, discovery, catalog exposure, on-demand procedures,
reference structure and deterministic helper execution. Measure rendered catalog
and loaded content separately, not installed file size as provider usage. Measure
cost per successful skill workflow, not only SKILL.md length. Compare needed
references, repeated loads with delivery evidence, helper latency and outcomes.

**Target state:** zero automatically rendered catalog where discovery is not
required; zero demonstrated unnecessary reloads; preserve explicit invocation,
reference availability and required workflow outcomes. Retain distinct reusable
procedures even when they cost tokens. Offline helper parity can establish L1/L2
for a non-model-facing implementation; changes to loading or instructions need
appropriate behavioral evaluation.

### Policy

**Control:** owned instruction composition, scope, precedence and local text
footprint. Measure persistent and conditional content separately, including
plugin additions when observable. Check actual composition, not simply the sum
of files. Distinguish duplicate wording from duplicate obligations or authority.

**Target state:** zero accidental duplicate injection or unresolved conflicting
requirements; all independently enumerated engineering obligations retained;
correct global, project and override composition. Compare local payloads first;
validate cache effects and agent quality before adopting model-facing changes.
Do not claim semantic equivalence from a text diff or token count alone.

### Lifecycle

**Control:** hook registration, scope, trigger conditions, deterministic local
processing and supported checkpoint/recovery mechanisms. Measure actual
frequency, blocking versus asynchronous cost, CPU, logical I/O, storage writes,
child inference and recovery/rereads through continuation. Do not equate retained
metadata rows, synthetic direct timings or configured deadlines with actual
native dispatch or critical-path cost.

**Target state:** zero proven redundant automatic dispatches or summary launches;
no unnecessary processing of unchanged state where freshness is preserved;
correct warning timing, cancellation, recovery, retention and permissions. An
implementation improvement must preserve required behavior. Narrowing or
removing an optional feature is a separate explicit activation decision naming
lost coverage and affected users. Count child usage once and include continuation
cost; validate native behavior when the lifecycle changes.

### Integration

**Control:** supported plugin/server configuration, eager versus deferred tool
exposure, explicit activation and initialization. Measure actual offers and
schemas where observable, deferred maps separately, initialization readiness,
process/network work and idle CPU/RSS. Establish actual use before classifying a
capability as unnecessary.

**Target state:** no proven redundant eagerly exposed schemas, duplicate callable
capabilities or unnecessary initialized services; preserve required discovery,
explicit use, approvals, denials, cancellation and fallback. Local namespace-map
projections do not prove provider savings. Account entitlements and managed
settings must not be inferred from disk. Preserve the host code_index retirement
scope decision; no early disabling or optimization is authorized.

### Diagnostics

**Control:** local accounting, trace parsing, metadata collection, reports and
status processing. Measure exact reconciled response IDs, missing fields,
processing median/p95, peak RSS, storage and real dispatch cost when applicable.
For material large-trace bottlenecks, a ≥20% peak-RSS reduction is an alternative
primary target. Separate manual from automatic work; distinguish retained
records, native capture, model delivery and causal attribution.

**Target state:** 100% reconciliation for supported complete records; zero double
counting; explicit unknowns for incomplete or unsupported records; zero additional
inference for mechanical accounting; storage within retention limits; no false
causal claims. Preserve error behavior and all supported formats. Offline fixtures
and large-trace controls suffice for local parser claims; actual native overhead
requires native observations. Do not invent missing cross-layer links.

### Research

**Control:** opportunity screening, frozen protocol, preparation, independent
oracles, observer and artifact preservation. Measure investigation and benchmark
consumption separately, including failed/incomplete attempts, preparation,
manual review, observer and rollout costs. Compare cost per valid matched pair
or equivalent validated conclusion, with fixed quality and statistical scope.

**Target state:** every implementation passes the opportunity gate; zero known
missing prerequisites at live launch; zero false passes/rejections across
established oracle controls; complete required evidence and exact accounting
where supported; no unjustified repetition; material findings recoverable;
research within a predefined budget. Use credential-free controls for mechanical
verification first. Preserve original verdicts on historical incomplete runs.
A well-supported no-go is a valid result; do not optimize an experiment success
rate or reduce sample size at the expense of validity.

### Installation

**Control:** owned file convergence, package resolution, registration,
configuration generation and verification. Measure touched files (not assumed
write syscall counts), package operations, wall/CPU time and managed-state
correctness in unchanged refresh and partial repair fixtures.

**Target state:** zero redundant managed-payload writes on unchanged refresh;
repair only incorrect/missing state and required dependent metadata; zero
unnecessary repeated package operations when state is already satisfied; 100%
managed convergence and preservation of unmanaged state; zero false pass/fail
on supported smoke controls. Preserve permissions, file types, ownership,
symlink safety, upgrade semantics and intended profile differences. Test with
private disposable profiles and negative controls. No live inference needed if
the effective installed state is identical. Idempotency does not waive materiality
or authorize skipping required version/security updates.

### Dependency

**Control:** required/optional/development/benchmark dependency boundaries,
package resolution, imports and initialization. Measure installed bytes,
resolution/install time, startup, import paths, CPU and peak RSS for equivalent
capabilities. Count dependencies as an inventory signal, not a success metric in
isolation.

**Target state:** zero proven unused required dependencies; no optional imports
on unrelated routes where avoidable; reproducible supported environments;
explicit optional capability installation and activation preserved; no unnecessary
services. Verify functionality, platform support, security updates, failure/fallback
semantics and any added first-use costs. Smaller installations do not prove lower
provider usage. Ordinary lexical execution already avoids dense/preview imports
in the measured audit; do not reopen that claim without new evidence.

## 4. Common evaluation and adoption rules

For each proposal, record:

| Field | Required content |
|---|---|
| Category and component | One primary owner; cross-category impacts named, not counted twice. |
| Objective and change type | Efficiency, reliability, correctness or simplicity; implementation versus activation. |
| Baseline and prevalence | Exact revision, versions, effective settings, workload, measured units/frequency and unknowns. |
| Primary target | Predeclared metric, absolute/relative threshold, denominator and evaluation level. |
| Contract | Required behavior, evidence/quality/security, downstream consumers and supported environments. |
| Secondary limits | Acceptable tails, resource trade-offs, compatibility and maintenance budgets. |
| Method | Independent oracle, matched inputs, repetitions as appropriate, observer limitations. |
| L3 requirement | Why live evaluation is needed or why the change cannot affect model behavior in the stated scope. |
| Net benefit | Expected eligible frequency and break-even in like units; research and integration costs. |
| Stop/adoption rules | Stop on missing evidence, mandatory regression or no material controllable gain. Record L1/L2/L3 separately. |

The [opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate)
and [adoption gate](OPTIMIZATION-PRINCIPLES.md#adoption-gate) remain mandatory.
Use matched comparisons and representative workloads; report absolute as well as
relative differences, distributions and relevant tail effects. For model behavior,
replicate within the claimed task class. Treat instrumentation failure separately
from engineering failure. No historical thresholds or verdicts are changed.

A component that clears L1 but fails L2 remains an isolated finding. A model-facing
candidate that clears L1/L2 but fails L3 does not become the default merely because
one metric improved. A verified external component improvement may be adopted at
L2 when L3 is explicitly inapplicable and the net benefit justifies the change.
Preserve all mandatory correctness, verification, permission and security gates.
Do not trade away the original deterministic enforcement requirement or claim that
component reliability proves it. No new experiment or deployment is authorized here.

## 5. Example: installation repair

The historical docs-only repair fixture touched 72 payloads when only two needed
repair. An installation-specific target is to modify only those two payloads (and
any required metadata), not to lower model input by 20%. A matched disposable
fixture must prove exact convergence, unmanaged-state preservation and correct
negative controls, and measure the cost of comparison versus copying. A reduction
in touched files alone may still have insufficient economic benefit. This example
illustrates target selection; the original installer remains unchanged and the
historical investigation remains closed.

For measured achievements, compatibility blockers and final research decisions,
see the [category-level findings](OPTIMIZATION-RESEARCH.md#category-level-findings-and-adoption-status).

## 6. Prospective engineering-practice protocols

These are independent applications of the common gates, not a sequence or
authorization. Keep Configuration C, Ponytail full, installed profiles,
permissions and existing collection as the baseline. None of the candidates
below currently qualifies. Check a naturally surfaced lead within the existing
[case budget](OPTIMIZATION-OPERATIONS.md#investigation-entry-gate), without
starting a research session. Before any separately approved comparison, freeze
the workload and matching, oracle, minimum absolute benefit, secondary limits,
break-even horizon, and numeric time, provider-input, response and call ceilings
as applicable. Include setup, independent review and failed or incomplete
attempts in the budget. Stop before the next step cannot be bounded or if the
oracle, isolation, mandatory contract or plausible payback fails.

Where native L3 is required, change one factor in matched disposable workloads
with the same effective settings. Counterbalance order and account for cache
conditions and all attempts; report correctness and completion separately
from metrics per correct task. At most two initial matched pairs across
independent tasks check feasibility, not adoption. Any confirmation requires
a fresh, separately approved, replicated cohort sized before execution.

### EP-01 — Stage-specific context delivery

- **Evidence and entry.** Existing scoped policy, skill references and
  on-demand retrieval show available routes, not a placement gain. The
  [startup](OPTIMIZATION-RESEARCH.md#startup-instructions),
  [Policy](OPTIMIZATION-RESEARCH.md#policy-footprint-optimization-closeout)
  and [Skill](OPTIMIZATION-RESEARCH.md#skill-optimization-closeout) closeouts
  did not establish a safe generic reduction. Wait for independently verified,
  recurring waste from the placement of one named information item in ordinary
  work: show when it was delivered, first needed or not needed, and what cost
  or rework the placement caused. Require measured prevalence and a supported
  route that delivers equivalent information in time. If it is a
  [KNO-03](OPTIMIZATION-RESEARCH.md#remaining-optimization-roadmap-closeout)
  candidate, also require an independently validated, owner-approved fact with
  observed reuse and at least two applicable ordinary tasks missing it through
  delivery or discovery, not error or disregard.
- **Hypothesis and comparison.** Delivery at the first stage that needs the
  item reduces cumulative provider input without delaying required evidence.
  Compare the actual delivery mechanism against one equivalent existing scoped
  or on-demand route on the same tasks; change placement only. Keep authority,
  precedence, freshness and persistent obligations intact. Compare existing
  references, skill loading and native scope where supported; no new injection.
- **Measures and controls.** **Integration:** cumulative provider input per
  independently correct eligible workflow, through final verification and
  continuation if affected. Reconcile fresh/cache-creation input and cache
  reads, warm/cold conditions, output, responses, calls, retrieval work and
  end-to-end latency. A smaller local payload is not a provider saving. An
  independent evidence-and-stage map and final-state checks must catch late,
  missing or stale facts and lost obligations. Include tasks needing the item
  at startup, tasks never needing it, and lookup failure or wrong-scope cases.
- **Levels and decision.** L1 checks composition, scope and evidence parity;
  L2 checks timely native delivery, fallback, permissions and prevalence.
  L3 requires replicated native results with at least 10% median paired input
  reduction, the predeclared absolute floor, no missed required evidence or
  correctness loss, and no aggregate regression in uncached input, responses,
  calls or end-to-end latency. Charge added retrieval, cache effects and
  review/rollout/upkeep against eligible workflow savings over the frozen
  horizon. Stop if the route is unreliable or extra rounds erase credible
  payback. Adopt only the tested scope after all three levels pass. Reopen only
  with a new verified placement case or a supported control that resolves the
  specific blocker, and all applicable historical gates. This does not reopen
  generic policy compression or skill catalog suppression.

### EP-02 — Consequential ambiguity resolution

- **Evidence and entry.** This extends
  [ENG-01](OPTIMIZATION-RESEARCH.md#remaining-optimization-roadmap-closeout),
  still deferred. The shared-retry fixture qualified a boundary and oracle,
  not an ordinary cohort or a workflow effect. Start with a real upcoming
  edit with a materially unclear acceptance boundary and an independent
  correctness check. Retain the original request and exact clarification;
  use available gross edit history after required final-state checks. Propose
  a separately authorized comparison across two independent task families
  only after two comparable baseline tasks each show at least 20 avoidable lines.
- **Hypothesis and comparison.** A minimal clarification of a consequential
  invariant or exclusion before implementation reduces avoidable edits. Compare
  the original ordinary request to that same request plus the exact
  clarification. Keep the required behavior, hidden oracle, settings and
  verification identical. No new features, implementation hints, template,
  mandatory planning round or persistent content. Count any real exchange
  needed to establish the clarification as specification cost.
- **Measures and controls.** **Policy** (task-local, not footprint):
  independently adjudicated unnecessary gross production/test lines per correct
  eligible task. Use a reviewer blind to arm where feasible, independent
  acceptance and regression checks, and ordered edit records. Distinguish
  necessary work, unrelated edits, discarded or replaced work and opaque edits
  (unknown); don't double-count discarded lines or use net diff as a proxy.
  Count owner specification/review time, added prompt and provider input,
  responses, calls and final correctness. Controls include a clear request
  where clarification is unwarranted and a smaller patch that omits required
  code or tests; neither is a clarification gain.
- **Levels and decision.** L1 qualifies the boundary, oracle and scoring; L2
  verifies task-local fit, unchanged obligations and credible net value after
  specification and review costs. L3 requires replicated native comparison:
  at least 20% fewer unnecessary gross lines and a meaningful absolute
  reduction, no new unnecessary abstractions or dependencies, all required
  behavior and tests, and no aggregate increase in input, responses or calls
  without an explicitly accepted net trade-off. Zero baseline waste cannot
  support a percentage claim. Stop if the clarification changes the task,
  discarded work cannot be scored, or authoring and evaluation cost outweigh
  plausible recurring savings. Adopt only selective use on supported task
  families after these gates pass. Reopen on the real task and oracle above;
  do not activate the comparison before the original two-task screen passes.

### EP-03 — Architectural complexity optimization

- **Evidence and entry.** Existing principles account for complexity and
  mediation costs; they do not measure recurring application maintenance.
  The current evidence does not pair verified recurrence with a specific
  simplification.
  Require at least two independently corroborated ordinary maintenance cases
  where the same architectural mechanism imposed material tracing, coordinated
  edits or verification cost beyond what the functional contract requires.
  Name one simplification, affected callers and invariants, an equivalent
  control, eligible frequency and credible payback. Layer counts or a single
  difficult edit do not qualify.
- **Hypothesis and comparison.** The named simplification lowers recurring
  maintenance effort for the same future work. On matched current and
  simplified snapshots, execute the same preselected future maintenance tasks;
  hold contract, task mix, verification and relevant environment constant.
  Don't use the initial refactoring or the tasks that motivated it as evidence
  of future savings. Include its implementation and verification as costs.
- **Measures and controls.** **Research** owns this cross-cutting evaluation;
  attribute any toolchain change to its existing category, not a new inventory
  category. Primary: active engineering minutes (including tracing, review and
  verification) per independently correct eligible maintenance task. Also
  record rework, provider use where applicable, one-time refactoring/migration
  and recurring upkeep. Use independent functional and compatibility checks
  and final-state review, including a task not crossing the boundary and cases
  exercising failure, security or compatibility behavior the old boundary protects.
- **Levels and decision.** L1 proves the simplified implementation's contract;
  L2 verifies callers, migration, regression and rollback behavior and matched
  maintenance cost. Require at least 20% less active engineering time and the
  frozen absolute floor, without displaced verification, correctness loss or
  unaccepted regressions. L3 requires replicated matched native tasks for
  agent-assisted maintenance claims or adoption affecting model-facing work;
  an evidence-backed maintainer-only scope may stop at L2 with an explicit
  L3-inapplicability rationale. Adopt only after the applicable levels pass and
  conservative recurrence repays refactoring, verification, rollout and upkeep
  within the horizon. Stop if parity or scoped isolation fails, friction shifts
  to another owner, or conservative payback fails. Reopen only with new
  recurring, attributable friction and a contract-preserving simplification
  with a credible cost case. Revisit the inventory only if current ownership
  cannot represent a demonstrated need.

### EP-04 — Friction-driven optimization

- **Evidence and entry.** [AF-Q01](OPTIMIZATION-RESEARCH.md#agent-feedback-operational-qualification-closeout)
  demonstrated bounded screening through an inconclusive stop, not comparative
  accuracy or savings. No discovery gap or scoreable cohort is established.
  Require a naturally available semantic observation from ordinary engineering
  that could change a missed, misranked or wrongly escalated decision, with
  independently verifiable evidence of the baseline gap. Require enough
  already available eligible cases and controls for a matched comparison. No
  new capture or broad historical search to fill gaps.
- **Hypothesis and comparison.** Considering an already available semantic
  clue at lead selection lowers cost per valid decision without reducing
  screening accuracy. Compare the current
  [procedure](OPTIMIZATION-OPERATIONS.md#from-observation-to-decision) with the
  same procedure plus that clue at selection only, on identical cases and
  budgets. Don't remove evidence the current procedure already considers.
  Hold all downstream gates constant; use independent reviewers or
  counterbalanced assignment to limit carryover. Reuse Agent Feedback, selected
  native records, supported Token Profiler accounting and independent checks.
- **Measures and controls.** **Research:** total active screening and triage
  minutes, including unsuccessful attempts, per independently validated decision
  on the fixed cohort. An independent reviewer adjudicates which leads warrant
  selection or escalation using task requirements, native evidence and final
  checks, not flags or the clue alone. Score misses and false escalations as well
  as justified stops and unknowns. Controls include necessary expensive work,
  plausible but misleading clues, missing evidence and closed cases without new
  evidence. Keep the case mix fixed so extra easy stops cannot improve the score.
- **Levels and decision.** L1 checks agreement with independent case labels and
  controls; L2 compares both procedures in one fixed, prebudgeted tranche of
  already available cases under the existing per-case limits. Require at least
  20% less time per valid decision and the frozen absolute floor, no loss of
  screening precision or recall, and no false escalations on negative controls.
  Include time to find and verify clues; require savings to repay evaluation and
  any recurring maintenance at measured review frequency. L3 is inapplicable
  to the manual-only comparison with unchanged model inputs and execution; no
  workflow savings claim. Stop if attribution, accuracy or payback cannot be
  established within that tranche. Adopt only optional use in the tested
  manual scope after L1/L2 pass, with no mandatory reports, automatic logging,
  added model responses, scheduled reviews or instrumentation. Reopen only on
  a new independently checkable gap with an existing clue and a scoreable
  cohort that can change the decision within budget.

## 7. Workflow Execution Optimization

**Provisional cross-category scope.** Evaluate how an engineering task is
divided, verified and continued, not the efficiency of its individual tools.
Keep existing component targets and historical verdicts. The [Workflow
closeout](OPTIMIZATION-RESEARCH.md#workflow-execution-optimization-closeout)
records the deferred research and the unrun A/B/C comparison.

**Primary measure:** cumulative recorded provider input across all attempts
in an arm, divided by independently verified successful requested outcomes.
Charge task preparation, human advancement, handoff, initialization, rereads,
recovery, verification, integration and failed or incomplete attempts to the
workflow. Count a recovered request as one success. Zero successes gives no
finite cost per success. Reconcile native usage once, separate cached and
uncached input (including cache creation where applicable), and keep human,
local execution and research-only observer costs distinct. Use task, phase,
attempt, session and artifact identities for supported joins; do not infer
missing per-phase usage from wrapper calls or timestamps. If a required
counter is unknown, report a defensible bound or withhold the affected verdict.

**Prospective screening reference:** at least **10% and 20,000 fewer input
tokens per verified outcome** against the immediate control. Compare secondary
costs on the same all-attempt denominator; report raw counts and absolute and
relative changes. These limits screen an exploratory result, not calibration
or adoption:

| Secondary measure | Maximum increase over control |
|---|---|
| Completed model responses | None |
| Native top-level tool calls | None |
| Uncached provider input | Both ≤10% and ≤10,000 tokens |
| Active engineering time, including gates and handoffs | Both ≤10% and ≤5 minutes |
| End-to-end wall time | Both ≤10% and ≤10 minutes |

**Matched blocks:** if both arms verify, compare paired resource costs. If
only one verifies, score a completion win only, not an efficiency win. If
neither verifies, score two non-successes and no direction. Charge both arms
in every case. Retain observer failures in the ledger, distinct from
engineering failures; do not replace runs or silently shrink the denominator.
The proposed four-block screen requires an input advantage in at least three
scheduled blocks, the aggregate hurdle and secondary limits, and no loss of
verified completions. A feasibility block cannot establish that result.

**Independent verification:** preserve task requirements, caller and dependency
coverage (including relevant untracked inputs), runtime wiring, security and
permissions. Independently check the intermediate artifact and final behavior
against frozen expectations. Require evidence that mandatory checks ran after
the last relevant write, and independently verify that exact final state. A
phase gate never substitutes for final verification.

**Evaluation levels:** L1 checks artifact, gate and accounting mechanics with
offline controls; L2 checks native parity, isolation, permissions, handoff and
recovery compatibility and full transition cost; L3 requires a separately
authorized, replicated matched native evaluation. Adoption additionally needs
measured eligible volume and credible 90-day net benefit at the confirmed
scope. Neither exploratory qualification nor a historical replay establishes
prevalence or adoption eligibility.
