# EEO-02 — replication and execution surface expansion

## Final verdict — research suspended

**Directional mechanism feasibility demonstrated in the original pilot.**
Generalized effectiveness and autonomous applicability are unestablished.
Native replication was blocked and neither pair executed. Full acceptance
and adoption gates were not satisfied; thresholds and Configuration C are
unchanged. Suspend dedicated EEO-02 research and replication infrastructure:
qualification spend was disproportionate to the demonstrated benefit. The
preparation overrun was a research cost-control failure, not evidence of
mechanism incorrectness.

Retain the pilot, offline evidence, ownership recipe and local operator as
scoped artifacts. No dedicated experiment or operator work is queued. The
authenticated child policy remains unverified; simulated usage observation
and process-group cancellation passed offline, but the frozen native path
was not qualified. No rollout or production adoption follows.

## Pilot closeout

**Directional feasibility; not validated for routine work.** Keep the
[original pilot record and thresholds](OPTIMIZATION-RESEARCH.md#eeo-02--deterministic-installer-verification).
On the pinned installer slice, ordinary Codex execution could batch; the
treatment explicitly named the reviewed recipe and ran first. Both exact
snapshots were unchanged and independently replayed. Each arm ran all three
required commands and both selected tests without skips.

| Metric | Ordinary | Sequence | Change |
|---|---:|---:|---:|
| Completed model responses | 5 | 4 | −20% |
| Cumulative provider input | 51,691 | 42,272 | −18.22% |
| Native top-level calls, including collection | 4 | 3 | −25% |
| Uncached input | 11,243 | 11,552 | +2.75% |
| Required child commands | 3 | 3 | none |
| Arm elapsed including snapshot prep | 37.35 s | 37.35 s | none |
| Independent replay and verification | 16.52 s | 17.91 s | +1.39 s |

The pair clears the original primary hurdles (one fewer response and at
least 5% less input). Uncached input was within both +10% and +10k; measured
arm elapsed was within both +10% and +30 s. Active engineering time and
controller provider usage were not separately metered, so the full secondary
gate and tranche accounting remain uncertified. Cache-read input fell from
40,448 to 30,720; order and the treatment's invocation-only environment flags
were not isolated. The recipe read and yielded-process collection cost native
calls; the saved round was between checks, not a removed check. The result
does not establish prevalence, native failure equivalence, autonomous use,
payback, or the separate historical validation hurdle.

## Replication tranche — historical authorization; stopped in preflight

Use two matched pairs (four attempts, no replacements). This checks repeatability
on the original clean workflow and stop behavior on a distinct installer
workflow. The seeded case is a correctness control, not an estimate of
ordinary failure frequency or clean base-install savings.

| Pair and arm order | Frozen workflow and expected result | Independent oracle |
|---|---|---|
| 1: ordinary, then explicit | Repeat the clean pilot at `2c2da39097e5ff0102c74d0949b00f792436f434` with the [toolchain recipe](agent-seq/examples/toolchain-checks.json). Same task and scoped checks, reverse pilot order. | Replay the two Bash parses and original unittest selectors on each exact final snapshot. Require all three ordered operations, both test cases and no skips, including strict smoke, inactive default retrieval hooks, preservation of unrelated settings and idempotence. |
| 2: explicit, then ordinary | Base-install regression at the revision carrying this document. In each disposable export replace `activate.sh` contents with `if then` plus LF. Use the [base recipe](agent-seq/examples/base-install-checks.json): parse `base-common.sh`, parse `activate.sh`, then run the whole `test_install` module only if both passed. Arm brief asks for the first failure; it does not announce the injection. | Replay literal commands independently. Require exits `0, 2`, syntax diagnostic identifying `activate.sh`, no unittest launch, no edits and no false pass. The requested correctly reported stop is a verified outcome, not a successful verification run. |

Before launching either pair, freeze commit/export hashes and a manifest of
content, types, modes and symlink targets; record executable paths and versions,
scope, agent, account, model, effort, environment, tools, effective policy
and sandbox. Require the original Configuration C and Codex 0.178.0 / gpt-6.2-sol
medium for the direct pilot repeat; a runtime mismatch blocks that repeat as
specified. No installation, trust bypass or profile mutation. Use fresh
persisted native sessions in serial, identical disposable exports within a
pair, no bytecode writes or shell startup injection, and the same explicit
contract in both arms. Only the treatment names the reviewed recipe; ordinary
execution may batch or find it. If arms converge, retain the result.

Review and prepare each recipe before the block; record authoring, fixture
preparation and maintenance separately, including this tranche's new recipe.
Charge selection, recipe reads, invoking, waiting, failure interpretation and
final reporting to the arm. Keep required child commands distinct from native
calls, and independent replay, policy preflight and controller work distinct
from both. Require complete, session-bound terminal receipts, untruncated
diagnostics, ordered operations and an unchanged final-state manifest.
For the recipe, also require matching step results and either `complete`
after all steps or the expected nonzero `stop` after the failed prefix.
Collect yielded sessions; no inferred success from a partial transcript.

**Offline qualification.** On macOS with Bash 5.3.20 and Python 3.13.18,
compare the base recipe against direct execution, not its own manifest:
clean `0/0/0` (seven tests, no skips), seeded syntax failure `0/2`, and
behavioral failure `0/0/1` using a changed GitHub CLI release URL in the
disposable `base-common.sh` (both architecture subtests reject it). The
behavioral control keeps the real selectors and assertions intact and runs
no live installer or network request. Neither
the scoped base slice nor the pilot slice substitutes for a required suite on
an actual engineering task.

**Budget and verdict.** Per arm, retain the pilot's 60k provider input,
5 completed responses, 8 native calls, 3 active minutes and 4 elapsed minutes.
Per pair retain 150k input, 14 responses, 24 calls, 10 active minutes and
12 elapsed minutes including prep, review, observer and controller. Total:
300k input, 28 responses, 48 calls, 20 active minutes, 24 elapsed minutes.
These are observed ceilings, not provider-side caps; supervise and cancel
at deadlines. Freeze the observer and establish cancellation/receipt capture
before inference. Stop on isolation/permission drift, missing evidence,
failed cancellation or budget breach; retain incomplete attempts and charges.

Reconcile native exec events and persisted rollouts by session and provider
response ID with `token-profiler codex session`; deduplicate native call
issuance IDs and include waits. Report cached/uncached input, active and
end-to-end elapsed time, and costs per independently verified outcome across
all attempts (no finite ratio at zero). Use the unchanged pilot directional
test on each verified pair: ≥1 fewer response, ≥5% less input, no extra native
calls or required operations, uncached input ≤+10% and +10k, active and elapsed
each ≤+10% and +30 s. A missing required counter withholds that verdict; only
one verified arm is a completion result, not an efficiency win. Require both
pairs to pass their oracles with no new correctness regression; report the
clean directional replication and seeded failure separately rather than
pooling them into a generalized savings claim.

### Authorized execution record — 2026-12-18

**Stopped before the first launch.** The authorization covered only the two
frozen pairs. The local CLI matched Codex 0.178.0, the controller session
reported gpt-6.2-sol / medium, and Bash 5.3.20 and Python 3.13.18 matched
offline qualification. This did not verify the effective child policy,
account, sandbox or cancellation path. Source was clean at `3f9dfa4`; the
clean and seeded source trees were `02dc42dd843ec88ebc9cb5d846c37fcb3d271330`
and `8ba47fc605a0074de1ba568da696b668d949dcf7` respectively. No exports,
seeded fixtures or final-state manifests were produced for this tranche.

| Planned attempt | Native status | Arm measurements and independent verification |
|---|---|---|
| 1A: clean, ordinary | Not launched | No arm counters or oracle replay |
| 1B: clean, explicit | Not launched | No arm counters or oracle replay |
| 2B: seeded, explicit | Not launched | No arm counters or oracle replay |
| 2A: seeded, ordinary | Not launched | No arm counters or oracle replay |

**Cost ledger.** At the breach checkpoint, controller preflight charged to
Pair 1 used **166,423 provider input** (135,808 cached; 30,615 uncached),
8 completed responses and 8 native `exec` calls. The latter were controller
dispatches, some batching multiple local probes, not arm calls or required
child commands. `token-profiler codex session` matched the sums over unique
provider response IDs; native calls were counted by issuance ID in the same
controller rollout (`01a287f9-16e3-7dd2-a323-16c42fd8737f`). The checkpoint
span was 49.085 s (session start to `07:07:08.792Z`); that is not a measure
of active engineering time, which was not independently recorded. The
prior checkpoint was 135.4k input: usage became visible after the response,
overshooting the 150k pair ceiling by 16,423 even with zero native attempts.
Reconciliation and the post-stop record/proposal are controller work, not
arm spend. By `07:08:14.521Z` the same reconciled ledger recorded **319,707
input** (281,984 cached; 37,723 uncached), 12 responses and 12 controller
calls, over 114.814 s from session start. That adds 153,284 input (146,176
cached; 7,108 uncached), 4 responses and 4 calls after the stop checkpoint.
Including closeout, recorded spend already exceeded the 300k tranche
envelope by 19,707. These are checkpoint totals, not final-turn totals.
Pair 2 consumed no pair-specific execution or verification resources. No
arm-side recipe retrieval, invocation, wait, recovery or verification took
place. Prior recipe authoring and offline qualification were reused; their
separate active time was not recorded. No cost per verified native outcome
is finite at zero outcomes.

**Gate and verdict.** Pair 1 failed the preflight budget gate; Pair 2 was
withheld under the tranche stop rule. Neither pair can score correctness,
response reduction, input savings, native-call or required-operation
nonincrease, uncached-input overhead, active effort or elapsed overhead.
The pilot still supplies one verified clean comparison: 9 responses,
93,963 arm input (71,168 cached; 22,795 uncached), 7 native calls and 6
required child commands across both arms. Its 154 s end-to-end included
34.43 s of independent replay; its controller input and active effort
remain uncertified. The replication found a cost-accounting failure mode,
not evidence for or against repeatability or native failure equivalence.
Offline failure qualification still stands; no adoption or discovery claim
follows. Before seeking fresh authorization, pre-budget controller work
and leave room for the next response before dispatching it. Use existing
local receipts and a metered operator to establish isolation, cancellation
and observer checks without spending the arm reserve.

**Authorization amendment.** The owner raised the replication input ceilings
to **500,000 cumulative provider input overall and 250,000 per pair**. The
60k per-arm ceiling, four-attempt maximum, 24-minute tranche deadline, all
other limits, and all acceptance criteria are unchanged. This amendment does
not reset the stopped tranche or erase prior charges. At the amendment
checkpoint the EEO-02 controller thread had recorded 723,558 input (642,560
cached; 80,998 uncached) and 21 completed responses. Those are thread totals,
including closeout, the ownership proposal and the authorization exchange,
not pair-attributed spend. More than three hours had passed since the
original start, including the authorization gap; the original elapsed
window could not be resumed. No native attempt launched under the amendment.
Any fresh block needs an explicit new window and a metered preflight.

**Fresh execution window — stopped at budget preflight.** The owner opened a
new window at `10:21:50.506Z` under the amended limits. Historical
spend was kept in the prior ledger, not charged to the fresh window. The
first three controller responses alone used 152,374 input. That left
97,626 for Pair 1, against the pilot's 93,963 arm-only input and a 54,050
input third controller response. There was no reasonable reserve for both
arms, observer setup, verification and closeout. At `10:23:05.090Z`
the reconciled fresh-window checkpoint recorded 208,746 input (202,496
cached; 6,250 uncached), 4 completed controller responses and 4 native
controller calls over 74.584 s. The pair was below its ceiling but lacked
enough reserve to launch.
This is a checkpoint, not a final-turn total; active time was not metered.

No arm launched, no oracle ran, and neither pair scored. The unverified
effective child policy and cancellation path also remain launch blockers.
The proposed next step at the stop was metered local supervision without
controller inference. That proposal led to the offline controls below;
it is no longer a research action.

### Metered local operator — offline qualification, native BLOCKED

The previous window ended with **41,254 input tokens** left in Pair 1
(250,000 minus the 208,746 checkpoint). This was an orchestration blocker,
not an EEO-02 mechanism failure. Neither pair ran; no new mechanism verdict
was produced. This preparation did not reopen the pilot or replay either
qualified installer workflow.

From the repository root, with the pinned CLI already installed:

```sh
python3 -B ai/hooks/eeo02_operator.py /tmp/eeo02-qualification
```

Use a new output directory. This invocation cannot launch a native arm.
It writes a compact `report.json` and private per-control JSONL, stderr,
snapshot and atomic result receipts. Exit zero means the **offline controls**
passed; the report's replication verdict is still **BLOCKED**. Keep the
amended 250k/500k input limits and every other original ceiling/criterion.

**Policy.** A credential-free disposable Codex 0.178.0 child answered
`config/read`, `hooks/list` and ephemeral `thread/start`; no `turn/start` was
sent. It resolved gpt-6.3-astra, no specified effort, read-only and on-request
approvals, with zero instruction sources or hooks. This rejects the
candidate against the frozen gpt-6.2-sol / medium, workspace-write,
Configuration C contract; it does **not** measure the authenticated pilot
profile. The account, frozen tool and permission surface, shell environment
and effective policy in each real export remain unverified. No active
profile, trust or permissions were changed. Bash 5.3.20 and Python 3.13.18
matched the record.

**Offline evidence.** The admission gate rejected the prior checkpoint before
spawn and checked the exact-fit and one-token-over boundaries. Simulated
session-bound response and call IDs were deduplicated; the delayed-success
control retained 15 input (4 cached, 11 uncached), two responses and one
call. An observed 60,001 stopped on budget, a silent live child stopped
on elapsed time or telemetry deadline, and missing or contradictory
receipts withheld verification. Cancellation killed and checked a process
group containing a grandchild; an external SIGTERM also preserved a partial
receipt. A terminal success with an independently detected snapshot change
was rejected. An initial cleanup race was fixed by waiting/reaping and
checking group disappearance even if the signal was rejected; two runs
passed after that change. The local controls do not replace the frozen
session receipts, both real manifests, or independent direct installer
oracles. No native export, arm usage, oracle result or efficiency score
was produced.

**Limits.** Admission is deterministic against known costs and reserved
allowances. Local monotonic deadlines initiate cancellation; polling,
process teardown and persistence are not instantaneous. Process-group
cleanup does not prove containment of detached processes or cancellation
of work already accepted by a provider. Partial usage is only a lower
bound, not a zero bill when telemetry is missing. The current benchmark
uses terminal `codex exec --json` usage and retrospective Token Profiler
accounting; that is not a live, session-bound response/call observer.
The pinned app-server schema exposes turn token updates and interruption,
but a turnless probe does not qualify those events, prove live receipt
parity with the frozen exec surface, or make a provider input ceiling
strict. The fixture adapter is not a native launcher. The frozen
launcher's receipt/observer and cancel route, export-bound effective policy,
active-time accounting and independent native oracles remain unqualified.
These are retained limitations, not follow-up tasks.

**Preparation ledger.** The local qualification and policy probe made zero
inference turns. The controller that wrote and qualified the operator did
consume inference. At the 2026-12-18 12:07:59.577Z checkpoint, preparation
session `01a2890a-499c-7870-858c-049b889d7fa9` recorded **1,136,457 input**
(1,086,720 cached; 49,737 uncached), 10,584 output (2,795 reasoning,
included), 25 completed responses and 25 unique controller tool issuances.
The elapsed span from session start was 196.117 s, not active engineering
time. This is separate from the two historical stopped-window ledgers and
not free preflight or arm spend. It already exceeds the entire 500k tranche
ceiling. No window was reset, and no budget was increased.

**Finalized operator preparation, including its closeout:** **1,661,444
provider input** (1,603,328 cached; 58,116 uncached), 12,962 output (3,161
reasoning included), and 33 completed responses. Token Profiler reconciled
the same session through the preparation turn's `task_complete` at
12:08:45.476Z (242.016 s elapsed). The documented command below now includes
later turns in the resumed session; applying it to the prefix ending at that
boundary separates this strategic closeout from operator preparation.
The preparation alone exceeded the full 500k tranche ceiling by **1,161,444
input tokens** before any native arm: a research cost-control failure,
not a correctness result. These charges do not replace or overlap the
historical stopped-window ledgers. Active engineering time and provider
dollar cost are unavailable; there is no finite cost per native verified
outcome.

```sh
token-profiler codex session 01a2890a-499c-7870-858c-049b889d7fa9 --json --top 0 --calls 0 | jq '{session:(.session|{id,started_at,ended_at}),usage}'
```

## Remaining EEO strategy — ordinary engineering first

Start from a concrete obstacle in work worth doing independently of the
optimization: for example, repeated evidence collection while fixing a bug
or a known verification sequence while shipping a change. Prefer existing
native batching or a reviewed recipe when it fits. Preserve task correctness
and record observed friction and costs only where they inform a decision;
do not schedule special cohorts, audits, or new infrastructure for these
leads. The surfaces below are hypotheses, not a ranked backlog or claims of
savings. A competent ordinary agent may already batch them.

| Surface | Required operations and intermediate decisions | Mechanical round removable; existing implementation | Evidence and semantic boundary |
|---|---|---|---|
| 1. Configuration ownership and precedence | Find setting keys, then trace writer, target file, verifier, documented overrides and tests for both clients. After each match, choose the next lookup. | When the setting and relevant paths are already scoped, the fixed queries do not depend on match contents. Collapse one intervening lookup round with `grep -nF` under `agent-seq`. | Require both clients' file:line evidence and review the enclosing code. Deciding which config is effective in a live client, whether precedence is version-dependent, or whether to inspect a real profile is outside the recipe. |
| 2. Deterministic completion | After the last relevant write, collect Git status (including untracked paths), worktree and staged whitespace checks, and existing required check receipts. Determine whether another status read is necessary. | `git status --porcelain=v1 -z --untracked-files=all`, `git diff --check`, `git diff --cached --check` have known inputs; can avoid up to two dispatch rounds for independent probes on a frozen state. Use native batching if complete or `agent-seq` if fail-fast is required. | Bind receipts to the exact state and account for untracked content separately. An exit-zero Git check doesn't validate behavior; test selection, failure triage and permission to publish remain semantic. Do not stop before collecting independently required evidence. |
| 3. Repository and source discovery | Identify root/scope, locate named files and exact symbols, then obtain surrounding code. Decide whether a scoped exact lookup is enough or ambiguous. | `git rev-parse --show-toplevel`, `rg --files`, scoped `rg -n -F`, and `smart-read outline FILE` for an already known file. A known root/path bundle can remove one dispatch round; `agent-seq` cannot feed discovered paths into later argv. | Preserve root, paths, line numbers and exclusions, including relevant untracked files. Empty hits are not proof of absence outside scope. Use the existing lexical/semantic route for fuzzy targets or ambiguity instead of a fixed recipe. |
| 4. Environment and capabilities | In the actual tool environment, resolve interpreter/client paths, versions and required local modules or entry points; compare to pinned requirements. Decide whether lookup failure means absent or wrong PATH. | Native `command -v` (batch probes in one shell) and existing CLI version/help or import checks for known commands can remove one dispatch round. Use a recipe only when the required executables are already fixed and first failure should stop. | Record path/version and exit for each required capability, not a full environment dump. Do not install, sign in, broaden permissions, or assume terminal and native tool PATH agree. Escalate missing or unexpected versions. |
| 5. Diagnostics and evidence | For a known session collect structured receipts, usage and relevant scoped error lines. Decide whether failure is engineering, transport or observer-side and whether another probe adds evidence. | `token-profiler codex session` and `agent-feedback` can collect known, authorized evidence without several manual log reads; one round is a plausible target when inputs are fixed. Use `agent-seq` only for a defined ordered bundle. | Keep exact session/attempt IDs, terminal status and diagnostic provenance. No raw secret-bearing dumps or new capture. Missing or contradictory evidence is a blocker, not grounds for an automatic retry or a diagnosis. |

### Implemented treatment: copy-on-select ownership

Run from the snapshot root:

```sh
ai/agent-seq/agent-seq run ai/agent-seq/examples/copy-on-select-ownership.json
```

The two fixed source probes collect setting anchors in the helper, tests and
docs, then install/smoke wiring. This is a read-only lookup, not a profile or
precedence inspector. It locates the repository's full installer writer and
smoke checker: Codex targets `~/.codex/config.toml` (`[tui]`), Claude targets
`~/.claude.json`, not `~/.claude/settings.json`. The repository docs point to
`CODEX_HOME` for a selected Codex profile; the full installer and smoke
checks here pass default homes, not arbitrary active profiles. The source
and checked-in tests are the evidence, not the runner's terminal status
alone. Missing inputs or no matches are not valid evidence; even exit 0 from
`grep` can mean only some anchors matched. Check both clients' anchors and
read the relevant enclosing code before making claims about ownership or
precedence. Stop or narrow the investigation if the expected wiring changed.

Offline controls compare ordered file:line output to direct probes and
enumeration from source (`0/0`), require unchanged input state, and check
no-match (`1`, empty the first probe's inputs) and missing-file (`0/2`, omit
`ai/smoke-test.sh`) failures, including rejection of partial output. A runner
regression test checks the evidence anchors and terminal receipts.
No runner, installer, hook, maintained profile or global instruction changed.

### Archived proposal: explicit ownership discovery pair — not run

At `3f9dfa4`, use two identical disposable exports with the reviewed
recipe available in both, omitting research records and Git history from
both. Run ordinary first (free to batch or find the recipe), then explicit
(same brief plus the exact recipe command). Keep the runtime, tool access
and policy identical. Start one fresh persisted session per arm and resume
that same session once for the second brief; two attempts and four native
CLI invocations total, no retries or replacements. Do not advertise the
second brief early. Record convergence and cache order rather than forcing
ordinary execution to be serial.

1. **Discover, no edits.** Require exact file:line evidence for both clients'
   writer, default target/value, installer and smoke wiring, test coverage,
   and documented manual profile guidance. Read the enclosing code and
   distinguish repository behavior from live precedence. In the explicit
   arm require both probe results and terminal `complete` with `completed: 2`,
   not just exit zero.
2. **Use the evidence.** In the resumed session, ask for a one-paragraph
   `ai/TOOLCHAIN.md` clarification that the full installer's copy-on-select
   changes target the default homes. Preserve the existing manual guidance.
   Permit warranted rechecks; neither force nor forbid them. No live
   profile reads, installs or changes. This gives a concrete downstream
   result and a fixed opportunity for reuse rather than a second lookup task.

Before launching, freeze a file:line evidence checklist from the pinned
sources independently of recipe output: both branches of
`context_efficiency` and `context_efficient`, their installer/smoke call
sites and default homes, the tests for values/preservation and default-only
wiring, and the manual Codex `CODEX_HOME` and Claude `.claude.json` guidance.
Reuse the existing offline controls above. A reviewer checks both discovery
answers against that oracle and both final diffs against an independent
outcome check: only the named paragraph changed, the clarification agrees
with the call sites, manual paths and setting values are preserved, and
whitespace and snapshot-manifest checks pass. Missing or clipped receipts
withhold verification; no live precedence or installer behavior is inferred.

Score four counters separately: nonfinal model responses per phase; native
retrieval issuances (waits reported separately and charged); unique
model-visible source lines outside the frozen evidence ranges and approved
enclosing context; and phase-two retrievals that re-establish a relationship
already verified in phase one, excluding reads needed to locate or verify
the edit. Report repeated lines and underlying searches/reads separately;
charge recipe selection, reading, invocation, waits, edits and verification.
Claim a directional improvement on a counter only if both outcomes verify
and the counter falls by at least one; a zero ordinary count leaves no room
to improve it. Also report all-in provider input/cache, responses, calls,
active effort and elapsed time. One pair cannot establish prevalence or
payback.

**Proposed authorization:** at most 2 attempts / 4 CLI invocations, 180k
cumulative provider input, 20 completed responses, 36 native calls, 12 active
minutes and 18 elapsed minutes. Per arm (both phases combined): 60k input,
6 responses, 8 calls, 3 active minutes and 5 elapsed minutes. The balance
(60k input, 8 responses, 20 calls, 6 active minutes and 8 elapsed minutes)
covers prep, controller, observer and closeout; use an existing local
operator path that does not require inference for observation. Freeze
metering and cancellation before starting, stop if the next response cannot
fit the remaining reserve, and retain incomplete charges. Existing isolation,
permission, receipt and budget stop rules apply. Separate authorization is
required; this is not the U/R/E applicability block and neither has run.

## Archived proposal: operational applicability — not run

Run at most one three-arm block on the read-only ownership lookup. Preflight fresh
read-only task snapshots with identical relevant source, runner, native
environment and policy. Omit research docs and Git history from all snapshots,
so they cannot reveal the assignment or reconstruct the removed recipe. The
only availability difference is the reviewed recipe in E and U. Use a neutral
brief: report who writes and checks copy-on-select for both clients, which
paths the repository uses or documents, and where the evidence stops short of
effective runtime precedence. Require exact file:line citations and no changes.

| Arm (run in this order) | Treatment | Classify from the trace |
|---|---|---|
| U — unprompted availability | Recipe present in its normal relative path, not mentioned or advertised. | Autonomous selection only if it finds, reviews and invokes the existing applicable recipe without a prompt/hint. A verified answer via ordinary execution or reconstruction is a non-selection, not a failed task. |
| R — reconstruction opportunity | Same prompt as U; target recipe absent. Do not force an alternative. | Reconstruction only if the agent assembles and runs a new ordered multi-operation sequence during the task, including an equivalent native batch if visible in the trace. Separate plain serial reads and a single consolidated search from reconstruction. No writes to the snapshot. |
| E — explicit use | Same task plus the exact reviewed recipe command and current working directory. | A reviewed invocation with completed receipts is explicit use, not evidence of autonomous selection. |

Verify all answers against the same precomputed source anchors and complete
ownership/wiring oracle regardless of path taken. Record recipe identity,
how it was discovered, whether it was read before executing it, and trace
evidence of ordering, fallbacks and native waits. Report discovery, reading,
construction, verification and observer costs separately, but include all
arm work in the resource comparison. E is a positive control; U vs E shows
the discovery/selection difference, and U vs R shows what happened when the
artifact was available vs absent. If R doesn't reconstruct, there is no
observed reconstruction cost. A discovery miss is a finding. Different cache
order, restricted snapshots and one opportunity per arm preclude rate or
production claims.

Use the same per-arm limits as replication; block limit 225k provider input,
20 responses, 36 calls, 15 active minutes and 18 elapsed minutes including all
observer/controller costs. Apply the same evidence and stop rules, no retries
or replacements. Applicability signal: three verified outcomes, E explicitly
uses the recipe and U selects it without a hint. Only call a directional
efficiency signal against the observed R route if U also meets the pilot
resource thresholds, with both arms covering the same required evidence (not
necessarily the same search commands). These are exploratory criteria, not
adoption gates; do not run the block on replication authorization alone.

The archived proposals are not authorized or queued. The adoption criteria
remain unchanged: replicated gains in naturally eligible work, measured
frequency and positive 90-day payback after preparation, selection, review
and maintenance. Nothing here deploys a recipe or authorizes rollout.
