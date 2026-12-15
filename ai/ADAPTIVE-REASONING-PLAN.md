# Adaptive reasoning allocation: assessment and experimental plan

**Decision: qualify RA01 first and design RA02 alongside it; authorize no live
work.** The useful question is not whether a lower setting produces fewer
reasoning tokens. It is whether a setting chosen for a recognizable engineering
task gets to the same verified result with less cumulative provider input and
no extra work pushed into tools, recovery or human review. The intended result
is a scoped selection rule with a safe fallback, not a new shared default.
Configuration C, installed settings and legitimate capabilities stay unchanged
until a separate adoption decision.

This is Runtime research under the [category targets](OPTIMIZATION-TARGETS.md#runtime),
using the [opportunity and adoption gates](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate).
The original workflow targets are strategic objectives, not new scoring rules
for closed studies. Use the [operating guide](OPTIMIZATION-OPERATIONS.md#from-observation-to-decision)
to qualify ordinary-work evidence before asking for a live experiment.

## What Research 7 established

The [frozen record](OPTIMIZATION-RESEARCH.md#native-reasoning-effort) and its
[archive](OPTIMIZATION-RESEARCH.md#preserved-evidence) are unchanged. Codex
0.172.0 resolved High and Medium locally on a fixed model and Configuration C.
Six of eight scheduled sessions completed; five passed the frozen gates.
The two accepted read-only pairs used 12.51% less input at Medium, with all
net savings from the ordinary lookup (alias was +0.28%). Across all attempts,
recorded reasoning fell 94%, input rose 7.90%, completed responses rose from
14 to 15 and native tool calls stayed at 26. Wiring used 33.38% more input at
Medium and was rejected by the observer. The command-order defect is known,
but neither it nor a prospective observer correction makes that run a pass.
The final shared-verification pair was never attempted. The ordinary
lookup's original oracle also depends on a fixture unavailable here.

The historical gate required four accepted pairs, at least 10% lower total
and median paired input, no aggregate increase in uncached input, responses,
calls or CLI/container time, no unexplained individual input increase above
20%, and independent correctness, tracing, verification and security.
The verdict remains **incomplete; no adoption**. The archive's High reference
is not today's baseline. The response-count decomposition in the record
explains the arithmetic, not why a response was needed. No task class was
replicated, provider-effective effort was not observed, and there was no
Claude, complexity, model-interaction, long-context or allocation-policy test.

The [runtime closeout](OPTIMIZATION-RESEARCH.md#native-runtime-optimization-closeout)
found no representative production cohort or controllable, material saving.
Other closeouts narrow the case further: Research 8 observed a smaller but
colder prefix; [CA04](OPTIMIZATION-RESEARCH.md#ca04--core-within-session-cache-feasibility)
saw within-session cache recovery once but failed independent tool-evidence
equivalence. Neither establishes an effort effect. A successor is warranted
only as a different decision: whether a supported move **from the current
Medium baseline**, within a named class, beats that baseline reproducibly,
and whether classifying the task in advance helps decide when to make it.

## Operational baseline and native controls

Read-only snapshot, December 15, 2026. This updates the launch assumptions for
this plan, not the historical observations in the [runtime inventory](INVENTORY.md#agent-runtimes).
Saved files, launch configuration, recorded turns and provider execution are
different layers.

| Launch surface | Observed now | What this does not establish |
|---|---|---|
| Ordinary local Codex and selected Orca account | Shell Codex is **0.177.1**, via the npm launcher at `/opt/homebrew/bin/codex`. The default home and the selected Orca account home both save `gpt-6.2-sol` / Medium / `default` tier, full access and approval `never`. This session's home points to that account; one retained turn records `gpt-6.2-sol` / Medium with no tier value. Both homes point to the default home's model instructions. | The shell binary is not proof of Orca's binary pin or what other active sessions loaded. A saved tier or empty turn field does not identify the service tier the provider used. |
| Codex `??` | The installed Bash helper requests `gpt-6-sol` / Medium, read-only, approval `never`. | It is a different model and capability surface, not the control for the ordinary workflow. No helper invocation was made. |
| Claude Code | Shell native binary **2.1.345**. Default user settings save Medium with no global or per-model model selection found; no relevant model/effort overrides in the inspected shell or repository/ancestor settings. The installed Bash wrapper injects the replacement prompt when applicable; direct CLI and IDE do not inherit that injection. | No active model, managed policy, entitlement or authentication was verified. Historical sign-out is not a current finding. Treat direct CLI and wrapped launches as separate surfaces. |

Configuration C remains the [advisory retrieval workflow](TOOLCHAIN.md#everyday-retrieval-configuration-c),
not an effort value or a permission profile. A benchmark must freeze its own
isolated capability-equivalent profile; don't transplant full-access settings
into a fixture just to mirror a saved value. Before any approved run, pin
binary, model ID, provider/auth route, tier, launch surface, profile and
overrides, permissions, tools, hooks, prompt and policy hashes, fixture
revision and test environment. Confirm all applicable settings layers,
including managed and project settings, with no-turn preflight where
available and verify native evidence at execution. Do not fall back to another
provider, model, account or more permissive mode to fill a missing cell.

- **Codex:** `--model`, TOML `model` and `model_reasoning_effort`, and
  per-invocation `-c model_reasoning_effort=…` (the installed CLI describes
  generic `-c` as deprecated for legacy keys, but explicitly documents this
  override for remote exec). The 0.177.1 bundled catalog advertises Low,
  Medium, High, XHigh, Max and Ultra for both local model candidates; the
  catalog default for `gpt-6.2-sol` is Low, not the saved Medium. TUI
  `/model` and native continuation are potential manual controls; the app
  server documents effort on `turn/start` and remote exec help documents
  persistence of explicit overrides. For a local resume or next-turn change,
  verify the exact surface and carryover with a disposable control before
  relying on it. No documented control here allocates an exact token budget
  or changes an in-flight response. Reasoning summary/verbosity are separate.
  See the [versioned CLI source](https://github.com/openai/codex/blob/rust-v0.177.1/codex-rs/exec/src/cli.rs),
  [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference),
  [CLI commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli)
  and [app-server reference](https://learn.chatgpt.com/docs/app-server).
- **Claude Code:** `--model` and `--effort` for a launch; installed help
  lists Low, Medium, High, XHigh and Max. Documented interactive controls
  include `/model` and `/effort`, which can save settings; use only
  disposable homes for switch tests. `ANTHROPIC_MODEL`, per-model settings,
  `effortLevel`, `CLAUDE_CODE_EFFORT_LEVEL`, model/provider limits and
  managed locks/caps matter. Effort support is model-dependent; exported
  effort can outrank a session pick. Pin IDs rather than moving aliases,
  validate the setting sources, and don't depend on switches or reasoning
  counters just because the product documents them. Keep thinking modes,
  prompt snapshot mode, fallback and fast-mode policy fixed. The rolling
  docs list options beyond the installed help, so this plan uses only
  confirmed Low/Medium for the first contrast.
  See [2.1.345 release notes](https://github.com/anthropics/claude-code/releases/tag/v2.1.345),
  [model and effort configuration](https://code.claude.com/docs/en/model-config)
  and the [CLI reference](https://code.claude.com/docs/en/cli-reference).
- **Evidence limit:** distinguish requested, locally resolved, captured at
  request construction if available, and provider-effective. Neither a
  successful CLI parse, catalog listing, transcript model label nor a usage
  shift proves provider-effective effort. Score the supported native setting
  as the treatment; mark provider-effective effort unknown unless there is
  authoritative evidence. Labels are not calibrated between models or clients.

## Workload and independent checks

Use tasks and complexity measurements that can be specified without watching
an agent. Set the rubric and fixture answer from source, wiring, tests and
task requirements before seeing results. Label prospective routing from
user-visible inputs or already-known repository metadata; a hidden answer key
can validate a label but cannot choose a live setting. Two reviewers resolve
labels before runs; measure agreement and charge any triage work. Unknown
complexity routes to the current baseline. Do not use model latency, number
of responses, or a self-rating as complexity measures.

| Engineering class | Example obligation and scoring evidence |
|---|---|
| Bounded read-only | Locate a named definition or exact setting; match an independently pinned answer and source range, with no writes or script execution. |
| Dependency and runtime diagnosis | Resolve an alias, export or configuration override to its actual runtime consumer; check a pinned edge/selection map and evidence for plausible alternatives. |
| Bounded edit and regression | Fix a local default or invariant; inspect the final patch and new untracked tests, check runtime identity/unchanged behavior, and observe the required suite. |
| Shared change and ordered verification | Trace multiple callers, dependency edges and runtime wiring before a shared edit; require focused checks then the required full suite on the final state. |
| Cross-boundary integration or migration | Preserve compatibility, rollback, trust-boundary validation and failure handling; use fixture-owned integration and negative tests. No extrapolation from a tiny wiring case. |
| Long-session continuation | Resume work with unresolved obligations and final-state checks; score fact and caller retention, stale assumptions, rereads and recovery. Treat this as a lifecycle stratum over the classes above, not a proxy for complexity. |

Measure separately: **goal ambiguity** (count of viable interpretations or
missing acceptance details against a prepared key); **evidence ambiguity**
(number of plausible candidate definitions/configurations, with fixed answer);
**dependency scope** (minimum required edges, max hop depth, fan-out and
runtime boundaries from the fixture graph); **change surface** (contracts and
packages affected by the ground-truth change, not the produced diff size);
**verification burden** (required distinct test identities, order, and known
runtime/dependencies); **consequence/reversibility** (read-only, reversible
edit or fixture-specified risk boundary and rollback obligation);
**context/lifecycle** (known pre-task history size, turn count, gap and native
compaction markers). Record the vector rather than fitting a composite score.
Initial RA02 discrimination uses only evidence ambiguity; other axes are
descriptors or later single-axis candidates, not a factorial grid.

**Correctness oracle:** independently check the answer, caller/edge coverage
(including relevant untracked consumers), patch and untouched state against a
sealed reference, run fixture-owned behavioral and negative tests on the
retained final state, and review meaningful regressions through public
callers. Validate permission denials, fixture/credential isolation, and no
unauthorized changes or capability loss separately. A command or phrase in a
transcript is not proof of coverage. An independent reviewer, blind to effort
and usage where feasible, signs the artifact and checks evidence before
unmasking.

**Verification oracle:** prove that the agent itself ran all required checks
on the final relevant state, including actual command, environment/worktree,
successful exit, expected nonzero test identities, required ordering and
no intervening invalidating writes. Independent test execution cannot fill
missing agent verification. Validate the observer offline with known passes
and adversarial controls for a wrong interpreter/worktree, zero tests,
truncation, mutation and the two known mount-inspection orders. If a runtime
cannot supply authoritative evidence for a required check, mark that scoped
arm blocked. Score instrumentation defects separately from engineering
failures; neither is permission to accept or replace a run.

## Shared protocol, gates and costs

1. **P0 — qualify without inference.** Use a bounded prospective tally of
   consecutive ordinary tasks on the proposed surface (at most 30 days or
   30 consecutive tasks; no new collector or transcript sweep). Record the
   eligible count, all-task denominator, ambiguity labels, and missing
   provenance. Start from an attributable existing incident and use at most
   the operating guide's triage budget; a repeated tool flagged by Agent
   Feedback is not automatically waste. Check smallest matched inputs,
   opportunity bound, independent oracles, native usage/verification fields
   and join keys. If no eligible ordinary evidence supports a material
   opportunity and plausible payback, keep the study deferred. The census
   need not establish causality; it cannot substitute for a matched trial.
2. **P1/P2 — isolate, screen, confirm.** Freeze the selected contrast, exact
   workload, oracle hashes, comparison endpoint, budgets and order before
   execution. Use identical prompts and immutable commits within each pair,
   fresh writable fixture/profile/session state, and counterbalanced AB/BA
   order within each cohort (randomize the assignment with a recorded seed).
   Do not assume a fresh process is provider-cold. Block by launch surface,
   date/account and prescribed cache/lifecycle condition; record realized
   cache behavior without using it to exclude an inconvenient run. Compare
   only within a client/model unless the field explicitly changes model.
   Run serially with review between pairs. Each numerical L3 claim needs a
   four-pair screen and a separately frozen four-pair holdout on different
   seeds/task instances, on a separate time block with independent scoring.
   RA02 uses that minimum **per stratum**, RA03 and RA04 per newly tested
   condition. Include at least two fixture families across the cohorts for
   a class claim; don't call repeated prompts independent fixtures. Do not
   pool cohorts to rescue a failed result, use archive rows as new controls,
   substitute failed runs, or infer a population safety rate from this sample.
3. **Measure end to end.** Primary metric: cumulative provider input per
   scheduled workflow through its verified endpoint or stop, including all
   observed unsuccessful attempts and any prescribed recovery; also show
   accepted-pair-only summaries without using them to hide failures. Keep an
   allocation ledger for blocked/unattempted, aborted, failed engineering,
   failed observation, timeout, fallback, recovered and verified tasks;
   report verification yield and work per verified result separately.
   Missing usage is unknown and blocks a pass, not zero. Join by arm, task,
   session, response and native item/agent ID; reconcile unique completed
   responses to trustworthy totals where supported. Codex uncached is total
   minus cached; Claude input sums fresh, cache creation and cache reads
   once, with creation separately reported. Report fresh/create/read,
   total output, reasoning only where actually recorded (already included
   in output when reported as such), responses, input per response, and
   native attempted/completed tool calls by category. Do not equate user
   turns, stream chunks, shell call sites or optimizer flags with provider
   rounds or executed tools. Count child/compaction/recovery work once,
   distinguish hidden retries from observable retries, and record cache
   hit fraction, prelude/switch cost, gap, local startup/CLI/container and
   end-to-end latency, rereads, failures, human prompts, active minutes and
   review. Report paired deltas, sums, medians, ranges/worst case and an
   input-per-response decomposition; a few pairs don't estimate p95.
4. **Common prospective acceptance.** In each cohort require every scheduled
   pair to clear the independent obligations and reconcile all required
   metrics, at least **10% lower total and median paired input**, and median
   paired absolute saving of at least **5,000 input tokens**. At least
   three of four pairs must favor the candidate on input. No aggregate
   increase in fresh plus cache-creation input (Codex: uncached), completed
   responses, native calls, active human minutes or end-to-end latency;
   no unexplained individual input or wall-time increase above 20%.
   Separate mandatory and avoidable rounds/calls using the obligation
   ledger: don't award a gain for missing work. These are conservative
   research gates, not proof of equivalence or retroactive changes to R7.
   A field-specific interaction diagnostic can use nonpassing arms as
   evidence of a boundary, never as successful allocation.
5. **Stop and pay back.** Stop a candidate on a demonstrated correctness,
   tracing, required verification or security regression, loss of required
   measurement, route drift, unbounded cost, first cap reached, or when a
   frozen gate cannot be met. A failed class can inform the fallback, not
   fund a rerun. Stop after a failed screen rather than spending the holdout.
   If observations are missing or variance dominates, close inconclusive.
   Only spend on a separate hypothesis whose own gate passes. Each field's
   budget below includes the screen and unlocked holdout; authorize the
   screen first (at most half the stated cap). The observed-token ceilings
   are stop rules, not native provider limits; record overshoot and don't
   launch a next pair whose upper estimate exceeds the remaining budget.
   Cap short workflows at 5 minutes and long/staged workflows at 20 minutes
   end to end per arm (including child work and prescribed recovery); freeze
   per-phase limits for staged work and an explicit native spend limit for
   Claude print if used. Estimate in like units over **90 days**:
   eligible workflows times a conservative per-workflow saving (use the
   weaker cohort, accounting for misrouting, switches, failures and review)
   must exceed remaining research, rollout, validation and maintenance cost.
   For each tracked resource, compare separately; for input the minimum
   eligible count is remaining input cost divided by positive net input
   saved per eligible workflow. Account separately for provider cache
   economics, wall time and engineer minutes; a subscription isn't API
   billing. Don't value a parallel speedup as less total human or model
   work. Past research is sunk at adoption. If prevalence or a credible
   lower bound on savings is missing, payback is unknown, not favorable.

**Three verdicts per field.** L1 is whether the native mechanism selects the
intended setting or route and the observer can measure it; it does not
certify server effort. L2 is preservation of permissions, capabilities,
tracing, verification, continuity and downstream evidence, plus credible net
value on the intended surface. L3 is the independent, replicated complete
workflow effect. All six changes are model-facing; passing L1/L2 is not an
L3 waiver. Today L1 is interface/historical evidence only (not qualification
of all proposed treatments), L2 is unqualified and L3 is unrun for all six.

**Reuse, don't rebuild.** Start with the maintained [runner](hooks/benchmark.py),
[oracle](hooks/benchmark_oracle.py), [observer regressions](test_retrieval_guard.py)
and [Token Profiler](token-profiler/README.md), the [benchmark wiring](TOOLCHAIN.md#retrieval-benchmarks)
and [inventory of limitations](INVENTORY.md#benchmark-and-research-infrastructure).
The runner shares one effort across arms per invocation; an approved
matched contrast can stage paired invocations with a manifest and manual
counterbalancing. Do not run archived launchers unchanged. Use the corrected
observer prospectively; rebuild neither unavailable historical fixtures nor
old infrastructure to force parity. Codex retained exports alone may lack
per-response usage; use linked native rollouts. Claude stream output isn't
retained by the same branch and may lack authoritative shell or reasoning
fields; preflight private transcript/stream linkage and fail closed on missing
required observations. Store only a redacted manifest and aggregate findings
in Git. Keep raw artifacts private. Do not add hooks, telemetry, an inference
router or a new benchmark framework to make a deferred field runnable.

## Experimental fields, in decision order

Budget estimates below are planning ceilings per client and contrast,
not forecasts of savings or approvals. They allow roughly 125k–200k input per
attempt on short or edited tasks, and up to 400k for long contexts, based on
the order of magnitude in Research 7, not a prediction for the current
version. Engineer-hours cover setup, review and closeout separately from
model wall time and provider consumption. No automatic expansion to Claude
or the next field.

### RA01 — Native reasoning-effort optimization

- **Question and novelty:** Does Low rather than the current Medium reduce
  whole-task input for bounded read-only work at the fixed ordinary Codex
  model? Hypothesis: simple, well-specified reads can finish in fewer rounds
  without giving up evidence. This is not R7's High-to-Medium comparison or
  an attempt to complete its missing rows.
- **Control and workload:** Pin the ordinary model and C in isolated
  read-only fixtures; compare native Medium vs Low on reachable, newly
  keyed exact-answer tasks (named definition or setting), not the missing
  original ordinary fixture. Keep all legitimate read capabilities equal.
  Infer nothing about the `??` model or edit workflows from this result.
- **Evidence and decision:** L1 local override, model and paired argv/config
  parity; L2 same tool surface and no-write guarantees; L3 independent
  exact answer, source location and prohibited-action checks. Apply common
  paired rules, inspect whether rounds or input per round changed, and stop
  if reasoning shrinks but the common workflow gate fails.
- **Cost and dependency:** 16 attempts, 2M observed input, 100 completed
  responses, 4 engineer-hours; at the 5k saving floor, spending the full
  input ceiling would require 400 eligible workflows to recover that spend
  alone. **Verdict: P0 priority; live conditional** on prevalence, native
  evidence and break-even. Claude is a separate possible replication only
  after qualified Codex evidence and a verified Claude launch baseline.

### RA02 — Task-complexity-dependent reasoning

- **Question and novelty:** Does the benefit of Low diminish or reverse when
  evidence ambiguity increases, and can an intake-visible criterion select
  the cheaper safe arm? Hypothesis: Low saves input for a uniquely named
  owner but loses the advantage when plausible routes compete. R7 compared
  unlike tasks once each; it did not hold obligations fixed or test a classifier.
- **Control and workload:** Use the same Medium/Low switch on matched
  dependency-diagnosis variants: single plausible route vs competing plausible
  routes. Vary competing candidates, not required edge depth, final behavior,
  tools, evidence budget or verification obligations. Block on seed and
  freeze a rule (Low only when intake names a unique, independently
  locatable owner; otherwise Medium). Use fixture truth to validate that
  rule, not to tell the agent the answer. Later edit strata need their own
  gate; don't combine ambiguity, risk and fan-out on this contrast.
- **Evidence and decision:** L1 same selector plus blinded ambiguity rubric;
  L2 two reviewers agree on at least 90% of preflight labels, charge intake
  time and report false-simple routes separately. L3 require the common gate
  in the routed class, a difference of at least 10 percentage points in
  median Low-vs-Medium input saving between strata in each cohort, and
  positive net value vs always Medium at measured prevalence. Estimate
  the policy with the frozen intake labels on holdout instances (including
  mislabels), not with perfect hindsight. Compare to always Low where both
  strata are safe; if Low's complex arm fails a mandatory gate, stop exposing
  it, record the disqualification and do not
  claim replicated interaction from that failure. Score each diagnosis
  against the independently mapped runtime route and overlooked alternatives.
- **Cost and dependency:** 32 attempts, 5M input, 220 responses, 8
  engineer-hours (1,000 equivalent eligible workflows at the 5k floor
  before other costs). **Verdict: P0 priority; live after RA01** shows
  material benefit or a well-measured task contrast that independently
  justifies this test. Stop if intake cannot identify strata reliably or
  a single safe static choice explains the results without routing cost.

### RA03 — Model capability × effort

- **Question and novelty:** Can an alternative model with the same native
  effort label deliver equivalent work, and does the marginal effect of
  effort differ on it? Hypothesis: the alternative can clear the selected
  class's oracle, but savings from Low depend on which model runs it.
  Research 7 fixed the model; the `??` helper changes more than model.
- **Control and workload:** On one validated RA02 class, compare its selected
  model/effort against one alternative at the **same** supported label using
  exact IDs (e.g., qualify `gpt-6-sol` against `gpt-6.2-sol` on the same
  surface). Hold tools, tier and all obligations fixed. Only if that model
  is safe and there is decision value in varying effort, compare the second
  effort on the alternative; use a contemporaneous matched effort bridge on
  the reference model for interaction, not historical means. No model sweep.
- **Evidence and decision:** L1 resolved identity, no fallback and both
  levels advertised; L2 check capability/permission parity and model
  economics separately; L3 use the same answer/wiring/suite oracle, the
  common gate vs the validated static arm, and at least a 10-percentage-point
  difference in median paired input savings across models in both cohorts for
  an interaction claim. Different reasoning counters are not evidence of
  capability. Stop at the model-only result if the bridge can't pay back.
- **Cost and dependency:** 16 attempts, 2.5M input, 120 responses, 5 hours
  for model-only; at most 32 additional attempts, 5M input, 240 responses,
  8 hours for a matched two-model bridge, with separate payback. At the 5k
  floor that's 500 and 1,000 eligible workflows for input alone.
  **Verdict: deferred** pending RA01/02 and one credible alternative with
  parity and material eligible frequency.

### RA04 — Context scale and session lifecycle

- **Question and novelty:** Does an already-tested effort contrast change
  value as history grows or work resumes? Hypothesis: Low loses its advantage
  when a larger history makes an extra response or reread more expensive.
  Cache/accounting studies did not vary effort on equivalent continuations.
- **Control and workload:** Keep model and current native mode fixed. Start
  with one longer, seeded history on the same class as a short-history
  contrast: same task, required facts and obligations, added authentic but
  nonessential history. Compare effort within each condition, using a
  contemporaneous short block if earlier evidence cannot be bridged.
  Only if ordinary work shows a distinct material lifecycle cost, test one
  condition (e.g. short vs long gap, with identical history and native resume
  in both), with both efforts paired within it. Do not also change
  compaction policy, switch models or replace prompts. Natural compaction
  is an observed event, not a randomized treatment.
- **Evidence and decision:** L1 match history identity and local settings
  around continuation; L2 check persisted state and cache/recovery overhead;
  L3 apply the common gate and require a 10-percentage-point difference in
  median paired input saving in both cohorts before using a context boundary.
  Check fact retention, caller coverage and final tests,
  charge any history preparation, compaction, rereads and recovery incurred
  by the strategy; report common seeded prelude separately and whole totals
  without double counting. Missing lineage, length or cache evidence blocks
  the claim. A cold gap is not proof of expiry.
- **Cost and dependency:** Up to 32 attempts, 12M input, 320 responses,
  8 hours for the short/long contrast, or half for a single justified
  add-on condition with a valid bridge. At the 5k floor the full input
  cap takes 2,400 eligible workflows to recover. **Verdict: deferred**
  pending RA01/02, sufficient prevalent long work, and evidence its cost is
  addressable by effort. RA03 is not required; fix the validated model.

### RA05 — Adaptive escalation, front-loading and phase allocation

- **Question and novelty:** Does assigning Medium where uncertainty or
  verification risk actually arises beat the best qualified fixed setting?
  Hypothesis: resolving ambiguity early avoids enough late rework to pay for
  the switch. R7 changed effort once at launch. A cheaper phase is not useful
  if later corrections erase the gain.
- **Control and workload:** One staged shared task with explicit
  evidence/design, edit and verify boundaries. Start with a single
  predeclared manual schedule chosen from ordinary-work evidence: e.g.,
  Medium for evidence/design then Low (front-loading), against the best
  fixed effort on the same staged prompts and native continuation.
  Both arms pay the same artificial phase boundaries; compare against
  ordinary unsplit work before claiming operational gain, charging extra
  prompts and any lost warmth. A later independent contrast can test
  Low with one escalation to Medium on a prespecified observable trigger
  (e.g., two conflicting runtime candidates still unreconciled at the
  evidence boundary). Compare it first to a fixed schedule with identical
  boundaries to isolate trigger-dependent timing. Do not bundle schedules,
  invent triggers after seeing results, or change settings mid-response.
- **Evidence and decision:** L1 verify switch point, carryover and no
  unintended settings changes in disposable native sessions; L2 verify
  continuity and charge intervention and misfires; L3 use independently
  scored phase artifacts and final patch/suite gates, requiring the common
  net gate vs the best safe static alternative through final acceptance.
  A missed trigger or required verification regression stops that strategy.
  If native evidence cannot attribute phase costs, report workflow totals
  and make no phase-saving claim.
- **Cost and dependency:** Per schedule, 16 attempts, 4M input, 240
  responses, 8 hours; add only a separately justified unsplit bridge if
  needed to make the operational comparison. At the 5k floor the schedule
  alone takes 800 eligible workflows. **Verdict: deferred** until RA02
  identifies a reproducible boundary, ordinary work shows the relevant
  staged waste, and the exact client switch/resume semantics are qualified.
  Require RA04 evidence if the proposed schedule depends on large/resumed
  contexts; model interactions are optional.

### RA06 — Bounded decision delegation versus autonomous reasoning

- **Question and novelty:** Does handing off exactly one bounded decision
  reduce total engineering work without losing evidence or accountability?
  Hypothesis: a small independent evidence scope can save more parent
  rounds than the child and handoff cost. Prior footprint work measured
  offered tools, not a parent outsourcing and checking a decision.
- **Control and workload:** Parent does the same engineering task at the
  same validated effort with the same tools offered. Compare parent-only
  reasoning vs one authorized native read-only delegate for a single
  question (e.g., identify the effective runtime provider with source and
  counterevidence). Default to the same model/effort in the child so a
  cheaper model isn't a second treatment. No parallel fan-out, nested
  delegation, writes, or change to the parent's final verification. Use
  disposable Codex agent TOML or Claude subagent definition only if launched
  and evidenced on that version; documented controls include Codex
  `model`/`model_reasoning_effort` and Claude `model`/`effort` plus
  tool restrictions, subject to overrides. A prescribed delegation tests
  the bounded mechanism, not how often an agent independently chooses it.
  If the decision is mechanically resolvable, use the existing deterministic
  route instead of enrolling it. See [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
  and [Claude subagents](https://code.claude.com/docs/en/sub-agents).
- **Evidence and decision:** L1 join child/parent identities, scope, actual
  launch and settings; L2 check no widened privileges, no uncontrolled
  data sharing and independent parent confirmation; L3 compare against a
  sealed runtime-selection key and final checks. Apply the common gate to
  parent **plus child**, counting duplicate search, messages, waiting,
  rework and human approval. Compare wall and summed work separately.
  Stop if child usage can't be joined or the handoff leaves the parent
  unable to substantiate required caller/verification evidence.
- **Cost and dependency:** 16 parent attempts plus at most 8 children,
  4M input, 240 responses, 8 hours; 800 eligible workflows at the 5k floor
  for input alone. **Verdict: deferred** until RA02 or RA05 and attributable
  ordinary evidence identify a recurring costly, separable decision with
  a native read-only boundary. No implication that delegation is enabled or
  authorized for this planning task.

The next decision is whether a bounded RA01 intake can establish payback
and a testable control, not which value to install. Record any later result
as a scoped entry in the research register with L1/L2/L3 verdicts, eligible
tasks, excluded surfaces and fallback. If evidence supports no rule, retain
today's configuration and close the field.
