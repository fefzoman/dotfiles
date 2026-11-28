# Evidence-Gated Workflow

## Phase 0: what the engine already does

The engine already answers “what changed?” and “which checks apply?” The gap is
recording what an engineer concluded from those facts and checking that those
conclusions still apply before progressing.

| Capability | Coverage before implementation | Evidence and decision |
| --- | --- | --- |
| Locate, trace and read | Supported | `Discovery` combines bounded rg, Python AST, ast-grep, the Neovim LSP helper and smart-read lexical ranges. Reuse it; aliases, dynamic dispatch and external wiring are not exhaustively covered. |
| Session, freshness, replay | Supported | `evidence_state.snapshot/session/store` track Git HEAD, index, tracked and untracked file contents; `status`, `expand --replay` and `evidence` recover ranges. Reuse private version-1 sessions; ignored files and submodule contents are outside coverage. |
| Compact retrieval, deduplication | Supported | `merge_ranges`, `evidence_version`, `project`, `fit` and evidence paging preserve references and expose omissions. Reuse evidence IDs and add only compact gate output. |
| Diagnosis, caller assessment and stopping | Partial | The shared navigation skill gives guidance; discovery reports partial coverage. Add a pre-edit record backed by session evidence. |
| Diff, scope and complexity review | Partial | `evidence_verify.changes/impact` compare the task baseline, report overlap and identify Python declarations and potential contract changes. Reuse impact; require a scope reconciliation and rationale for findings. |
| Verification and freshness | Partial | `engine.toml`, `select` and `execute` select mandatory/risk checks and preserve statuses and private logs. Existing status compares worktree and policy fingerprints. Bind gated checks to the selected plan and observable runtime inputs. |
| Lifecycle, completion and checkpoint summaries | Missing | Session state had no semantic assessments or completion decision. Add one session command with three checkpoints, not a second state store. |
| Codex and Claude Code integration | Partial | `install.sh --retrieval-only` installs the shared engine and skill for both clients. Extend those paths; no new hooks. |

Checkout `doctor --json` reported Git, rg, ast-grep, smart-read, Neovim and all
configured language servers available under Python 3.13. This checks
availability, not server correctness in every repository or live client.
Direct search and reads (`rg`, `sed`), Git diff, RTK output filtering and Python
unittest remain sufficient for small tasks. The existing suite covers ambiguous
symbols, untracked callers, stale/delta/replayed evidence, output budgets, dirty
baselines, policy selection, missing checks and empty test selection.

Implementation boundary: one gate module, small changes to engine dispatch and
verification provenance, existing installer and shared skill. Extend the
temporary-Git-repository tests and run the applicable repository policy checks.
The existing benchmark compares discovery commands on a frozen older checkout;
it cannot estimate gate or end-to-end model overhead.

## Efficiency evaluation

The gated and ungated flows use the same discovery, diff and checks. To repeat
the comparison, use the temporary Git fixture in `test_evidence_engine.py`: a
private edit to `target`, the same edit with explicit `shared_contract`
escalation, and a signature change adding an optional argument. Use separate
worktrees and state directories per attempt. In each, investigate once, add
the edit, review impact, replay evidence for shared/contract cases, and verify
once. Use dry-run and status for the ungated flow; for the gated flow record
the three checkpoints (renew pre-edit after replay for shared/contract cases)
and take the commands and policy hash from pre-verify. Time only CLI
subprocesses, sum stdout/stderr bytes, and count retrievals, executed checks
and changed paths. Compare medians across three runs.

| Fixture | CLI calls, ungated → gated | Output bytes, ungated → gated | CLI seconds, ungated → gated | Retrievals / checks in each flow |
| --- | ---: | ---: | ---: | ---: |
| Private fix | 5 → 6 | 5,609 → 6,183 | 7.80 → 7.35 | 1 / 1 |
| Shared risk | 6 → 8 | 8,898 → 9,724 | 11.19 → 12.45 | 2 / 2 |
| Signature change | 6 → 8 | 9,037 → 9,799 | 8.97 → 11.57 | 2 / 2 |

Both flows verified one changed file in each fixture. The gated flow buys a
recorded engineering decision at each checkpoint, not fewer calls than a
well-executed ungated run. Timings were collected alongside test runs and are
noisy. Output bytes exclude agent-authored input and are not model tokens.
These measurements do not establish net token, runtime, or end-to-end
quality gains. Leave the gates opt-in where direct tools suffice.

## Live-agent evaluation

The engine can reject a checkpoint or its own verification command; it
cannot decide that a diagnosis is good enough or prevent another read.
The agent supplies the judgment. The gate checks references, evidence
freshness, scope, and verification provenance, then says `implement`,
`verify`, `stop`, or which requirements are missing. The shared skill
now tells the agent to take that action without reconfirming readiness.
It recommends enrollment only when material uncertainty or risk warrants
a resumable checkpoint and policy can cover the work. Bounded fixes and
lookups still use direct tools.

Gate queries do not rerun tests. They recheck worktree fingerprints,
policy, and available runtime inputs; impact is reused at the current
snapshot. Evidence snippets are fetched on demand. Checkpoint records
cost model context, and replay still recollects source. The evaluation
removed unused duplicate relationship serialization and repeated
diagnosis and scope text from newly recorded pre-verify responses.
The contract-review blocker now says when stale evidence must be refreshed
before renewing pre-edit. These changes leave the freshness checks intact.

### Method

Run each task as a fresh Codex CLI 0.172.0 session with `gpt-6.2-sol`,
medium effort, workspace-write, approval `never`, and separate Git and
engine state directories. Rotate arm order by task. Keep each task's
source, required check, hidden assertions, and user prompt identical.
Change only the fixture instructions that assign tools to arms: A uses
deterministic tools directly; B uses the engine and navigation skill from
`ddc52bf`; C uses the gated workflow from `0d079fa`. Require one engine
investigation in B and C and all three gates in C, even for the private
task, to measure exposure to the workflow. This is not a trial of the
new selective activation guidance.

The six tasks cover a lower-bound fix, shared tag normalization, a
keyword-only change with an untracked caller, a refund defect surfaced
by receipt formatting, a JSON-registered report, and a localized status
defect amid 290 unrelated functions. Use visible fixture checks and run
the unchanged checks plus hidden assertions independently after each run.
Review changed files, including the untracked contract consumer.

For reproduction, the disposable fixture driver in this evaluation's
workspace is `tmp/eval_evidence_workflow.py`. Run it from the checkout
root, then run it with `--summarize RUN_DIRECTORY` on the directory it
prints. The script does not modify installed profiles. It uses this live
invocation (with a fixed prompt per task supplied on stdin):

```bash
codex --no-daemon -a never exec --ignore-user-config --ignore-rules --ephemeral \
  --json --color never -s workspace-write -m gpt-6.2-sol \
  -c 'model_reasoning_effort="medium"' -C "$FIXTURE" --add-dir "$STATE" -
```

Read the final `turn.completed` usage once per run, including cached input
and output. The total includes instructions read by the agent, gate
responses and agent-authored checkpoint inputs; command bytes are a
separate descriptive measure, not tokens. Count completed tool item IDs
once. Treat exact repeated read commands in the same edit interval as a
lower bound on redundant retrieval, and count checks separately before and
after edits. Do not classify a failed baseline reproduction followed by a
passing final check as a redundant verification run.

### Results

All six unmodified fixtures failed acceptance as intended. All 18 agent
runs passed the independent checks after editing. Each arm completed the
required check on the final state in all six runs.

| Metric | A: direct | B: engine | C: gated |
| --- | ---: | ---: | ---: |
| Accepted | 6/6 | 6/6 | 6/6 |
| Median model input tokens | 108,155 | 139,777 | 265,948 |
| Median uncached input tokens | 9,564 | 11,973 | 18,678 |
| Median model output tokens | 602 | 731 | 1,782 |
| Median agent-facing tool calls | 13 | 15 | 19.5 |
| Median elapsed seconds | 18.34 | 23.63 | 46.20 |
| Read commands / engine retrievals (total) | 45 / 0 | 53 / 6 | 51 / 8 |
| Successful final required checks / observed redundant checks | 6 / 0 | 6 / 0 | 6 / 0 |
| Changed files (total) | 9 | 9 | 10 |

C made 24 gate calls, sending 16,898 bytes of checkpoint records and
receiving 22,047 bytes of gate output. The shared and contract trials
each recorded a stale pre-edit retry after a contract-review blocker;
the correct recovery was targeted refresh first. All C runs stopped
calling tools after ready completion. That confirms the signal was
followed, not that the gates caused a better stopping decision than A
or B. Shared C added a regression assertion in one extra file.

There were no exact repeated source reads at the same edit interval,
but the large-module B and C trials both retrieved the target with the
engine after already reading its body directly. Mandatory benchmark
exposure caused some of that duplication; it is not a reason to add
a deduplication layer. B and C each ran an extra failing baseline
reproduction on the misleading-symptom task, not a redundant final check.

This is one run per task and arm, on synthetic repositories, with up to
three concurrent runs. It does not establish production effect sizes,
selective activation benefits, or Claude Code results. Do not default to
gates: use them selectively when a recorded decision aids a risky or
interruptible task. The corrective changes above were regression-tested,
not measured with a second live matrix.

## Skill-first follow-up

The mandatory-exposure benchmark found no acceptance advantage from adding
the engine or gates to every task. The shared navigation skill now opens
with a compact engineering loop that works without either. The existing
tools and instructions already cover all six practices:

| Practice | Direct path without workflow state |
| --- | --- |
| Evidence-based stopping | Stop when the behavior, scope and checks are understood; reopen only a material gap. |
| Root cause and caller tracing | Use bounded search and reads, targeted LSP or syntax, and trace runtime wiring and relevant untracked callers. |
| Avoid unnecessary abstractions | Follow the shared agent policy: fix the existing owner and inspect the task-relative diff. |
| Programmatic filtering | Scope paths and ranges, select structured fields, or use RTK; keep failures and exit status visible. |
| Focused, risk-based verification | Use focused regression and affected-contract checks plus all required checks on the final state. |
| Compact executive summaries | Report the cause, scoped change, actual checks, and limitations; no intermediate record is needed. |

**Direct** is the default. **Assisted** uses the existing engine when it saves
work on discovery, impact, check selection, or evidence reuse; it does not
require gate records. **Gated** uses the existing checkpoints when requested
or when a consequential decision, uncertainty or handoff makes the record
valuable and policy covers the work. This is a skill decision, not a
classifier or new execution layer.

### What must stay fresh

In the original shared-parser run, the implementation body and regression
assertions changed, but the reviewed UI/exporter callers did not. The agent
requested broader checks with `--escalate shared_contract`; the gate treated
the request as if impact had detected a contract change. In the keyword-only
run, the signature and all three consumers actually changed. Both runs
recorded a blocked pre-verify, a stale pre-edit attempt, then refreshed and
renewed the assessment. Only the first refresh was unnecessary.

The initial cause and acceptance criteria can remain historical after an
intended body-only edit. New pre-edit records retain fingerprints for the
reviewed caller files and known caller candidates, so a changed caller
still requires current review. A detected contract change still requires
renewal; explicit escalation by itself selects broader checks without
reopening unchanged caller evidence. Older records without these fingerprints
and overlapping work on broader-risk paths retain conservative handling.
Raw evidence lookup still rejects a stale snapshot, and diff review,
scope reconciliation, policy checks and final verification remain current
snapshot decisions. Known caller files are not proof of complete dynamic coverage.

### Five-arm live comparison

The follow-up kept the frozen A–C arms and the original six prompts. D
read only the compact engineering loop and used direct tools; E read the
same loop and chose its own mode, with no required engine or gate calls.
All five arms also received a keyword-only migration through dynamically
loaded aliases with staged and untracked user work, and a two-session
handoff. In the handoff, the first agent investigated and ran the old
passing check without editing. The operator then changed a runtime cap
before a fresh agent received the handoff and completed the fix. Usage
and elapsed time include both sessions. A passing check on the old cap
does not earn final verification credit.

Run the same disposable driver with no task arguments for the matrix.
`BENCH_ARMS=DE python3 tmp/eval_evidence_workflow.py private dirty_dynamic`
repeats the two new arms on a bounded fix and a dirty multi-caller change.
Use the `--summarize` step above for each output directory. Compare
acceptance and scope before token counts; keep handoff and final checks
separate. The harness adds no repository or agent runtime component.

| Metric | A: direct | B: forced engine | C: forced gates | D: skill/direct | E: adaptive |
| --- | ---: | ---: | ---: | ---: | ---: |
| Independent acceptance | 8/8 | 8/8 | 8/8 | 8/8 | 8/8 |
| Median model input tokens | 108,361 | 142,170 | 289,117 | 110,945 | 134,218 |
| Median uncached input tokens | 9,417 | 12,184 | 17,199 | 10,337 | 10,610 |
| Median output tokens | 693 | 843 | 1,770 | 764 | 739 |
| Median tool calls | 14 | 15 | 21 | 13.5 | 15 |
| Median seconds | 19.89 | 25.90 | 51.72 | 21.00 | 21.09 |
| Read commands / engine retrievals (total) | 64 / 0 | 73 / 9 | 78 / 19 | 68 / 0 | 73 / 0 |
| Tool-visible engine calls / gates (total) | 0 / 0 | 9 / 0 | 73 / 36 | 0 / 0 | 0 / 0 |
| Successful final required checks / observed redundant checks | 8 / 0 | 8 / 0 | 8 / 0 | 8 / 0 | 8 / 0 |
| Task-changed files (total) | 16 | 16 | 16 | 16 | 16 |

The independent checks reject all eight unfixed seeds. All arms preserved
the staged notes, the untracked notes, and the local
preview marker while updating its call site. All ran a new passing check
after the handoff; no old result was counted as final. The initial hidden
handoff assertion mistakenly demanded a change above the cap, outside the
prompt's equality fix. It was corrected to assert the previous above-cap
behavior, and the same five worktrees were regraded without rerunning agents.
The dirty and handoff outcomes do not establish exhaustive dynamic coverage.

No exact source read repeated within the same edit interval in the trace
classifier; it cannot identify equivalent requests phrased differently.
C emitted 32,546 bytes of gate output and supplied about 28,700 bytes of
checkpoint arguments in addition to workflow instructions. These are
descriptive byte counts, not token estimates. E chose the direct path in
every run, so the matrix does not estimate the benefits of voluntarily
selected assisted or gated execution. Nor does it show that loading the
skill by itself reduces tokens versus A. On this sample, direct execution
remains the default; the higher costs of the mandatory engine and gate
arms did not buy higher acceptance. This is a small synthetic Codex sample
with provider cache and concurrency noise, not a production or Claude
Code comparison.

Four separate D/E repeats also passed, and E again stayed direct. On the
private fix E reported 98,104 input tokens versus D's 109,814; on dirty
dynamic callers E reported 139,357 versus D's 137,965, reversing their
ordering on the first run of that task. These repeats were not pooled
into the table.

## Verification commands

```bash
python3 -m unittest discover -s ai/evidence-engine -p test_evidence_engine.py
python3 -m unittest ai.test_llm.AgentInstallationTests ai.test_llm.NavigationLspTests ai.test_llm.IdleCompactTest ai.codex.test_codex.CompactWarningTest ai.codex.test_codex.CodexIdleCompactTest
bash -n ai/install.sh
git diff --cached --check
```
