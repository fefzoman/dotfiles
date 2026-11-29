# Retrieval optimization: final results

**Keep configuration C. The comprehensive 20% input-token reduction target
was not achieved.** In the repeated live study, C used 4.19% less total input
and 17.22% fewer tool calls than A. It met the 15% tool-call target in that
sample, but the benefit varied by task. E was rejected and F was inconclusive.
The research is closed: neither policy belongs in an active profile, and no
new policy or trial is planned.

## Objective and retained implementation

The goal was to reduce input tokens and unnecessary retrieval, improve
appropriate tool selection, and preserve correctness, caller investigation,
and required verification. The live acceptance bar was at least 20% less
total input and 15% fewer tool calls versus A, with no observed correctness
or verification regressions, unauthorized indexing, or active-profile
changes during the experiments. A separately proposed guard budget was
30 ms at p95, including process startup. The later suggestion of a 17%
input target was not used to rescore the study.

| Arm | Difference | Disposition |
|---|---|---|
| A | Original mandatory policy, skill and CLI, pinned at `e384ecc21cfa82babe0773d4302992799e6032f5` | Historical live baseline |
| B | Compact shared policy and optional navigation reference; original retrieval CLI | Live policy/skill comparison |
| C | B plus CLI-owned lexical defaults and bounded snippets | Recommended repository and installation default |
| D | C plus the optional R04 Bash pre-hook | Offline/native fixture evidence only; keep off by default |
| E | C with a [replacement retrieval bullet](hooks/benchmark-e-policy.txt) covering execution boundaries | Rejected; benchmark-only |
| F | C with the single sentence below | Inconclusive; archived only |

F inserted “Stop read-only discovery once evidence resolves the answer,
including material ambiguity.” after “snippets are leads.” and before the
optional reference. Nothing else changed: 1,000 → 1,014 static
`o200k_base` policy tokens. This is not a model-specific prompt delta.

Retain the compact [shared policy](__AGENTS.md) with
[navigation-retrieval](skills/navigation-retrieval/SKILL.md) as an optional
reference. Smart Read uses bounded implicit lexical search, with explicit
expansion and explicit alternative modes. Search may refresh local lexical
rows, but does not implicitly create embeddings, download models, or build
graphs. On the long offline fixture, default output fell from 8,349 to
3,827 bytes; explicit expansion produced 8,259 bytes. All four original arms
preserved the exact explicit hybrid replay on cold and warm lexical caches
without vectors. These checks establish output behavior, not model savings.
Keep the [corrected scorer](hooks/benchmark_oracle.py), optional structural
and alias ambiguity fixtures, and [container harness](hooks/benchmark.py).

## Live comparisons

The 43-session A/B/C study comprised a three-session behavior smoke test,
36 matched sessions (four tasks and three repeats per arm), and four
standalone C compliance probes. In the smoke test, A/B/C used 54,964 /
111,715 / 54,166 input tokens and 4 / 10 / 2 actions. All three answered
correctly; one overlapping B query hit the cold-cache lock and a later
retry succeeded. The following totals exclude the smoke test and
standalone probes.

| Metric | A | B | C | C vs A |
|---|---:|---:|---:|---:|
| Total input | 1,583,857 | 1,474,060 | 1,517,445 | −4.19% |
| Cached input | 1,443,072 | 1,312,640 | 1,402,112 | −2.84% |
| Uncached input | 140,785 | 161,420 | 115,333 | −18.08% |
| Output tokens | 9,037 | 7,565 | 7,318 | −19.02% |
| Model calls recorded by the profiler | 76 | 71 | 74 | −2.63% |
| Completed tool calls | 151 | 129 | 125 | −17.22% |
| Visible retrieval bytes | 89,395 | 52,302 | 48,181 | −46.10% |

A → B (policy and skill) saved 6.93% input and 14.57% of tool calls.
B → C (CLI) increased total input 2.94% while reducing tool calls 3.10%
and visible retrieval bytes 7.88%. C's input versus A rose 23.12% on
behavior and 0.79% on shared editing, and fell 22.74% on syntax and
11.22% on regression verification. Behavior illustrates why output size is
not enough: visible bytes fell from 26,501 to 8,347 while calls to the model
rose from 11 to 14. C chose lexical Smart Read for all three behavior repeats
versus one for A, but used the structural tool in only one of three syntax
repeats. Text and a runtime identity check resolved the original direct
alias; the stronger ambiguity fixtures were tested offline, not in these
live comparisons. Appropriate tool selection improved in some cases, not
overall. Broad inventories did not fall, and C still read almost the whole
worker in all six comparative edit sessions.

| Matched pilot | Measured results | Decision |
|---|---|---|
| C/E, 8 sessions: behavior and shared edit, 2 repeats per arm | Input 508,017 → 438,836 (−13.62%); responses 25 → 22; actions 46 → 38. Behavior input rose 0.77% and responses stayed at 7. Shared input fell 18.59%, but full-worker reads stayed at one per arm. | Reject the broader policy rewrite. Its targeted improvements did not repeat across tasks. The sequential cold-cache clause was not exercised by overlapping queries. |
| C/F, 10 sessions: behavior and identifier, 2 repeats per arm; shared edit, 1 per arm | Read-only input 260,510 → 243,269 (−6.62%); responses 14 → 13; actions 17 → 13; post-sufficiency discovery 9 → 7. Shared input 131,872 → 167,629; responses 6 → 8; actions 13 → 14. All tasks combined: input 392,382 → 410,898; responses 20 → 21; actions 30 → 27. | Inconclusive. One identifier pair supplied 93% of the read-only input saving and the only response reduction. The other used more input and discovery; neither behavior pair reduced responses. The shared edit was a correctness and verification guard, not a savings gate. |

D was not a live treatment. The minimal hook's offline p95 across
passing/denying Codex and Claude payloads ranged from 51.42 to 90.59 ms,
missing the 30 ms budget. Native checks covered Codex discovery and
unregistration (not trusted dispatch), and Claude loopback Bash/Read,
covered R04 denial, native permissions and removal. No command rewriting,
additional runtime, or blanket enforcement was adopted.

## Correctness and what the logs can establish

Read-only answers were correct on the sampled fixtures, including C's
standalone range, identifier and alias probes; the wiring edit also passed.
Re-scoring original saved evidence corrected false failures caused by valid
related tests and an additional focused test. All 19 A/B/C edits and four
C/E edits met correctness and completed the required suite after the final
edit. All nine historical verification tasks ran both required focused
modules together before the suite. Both C/F edits traced the callers,
provider wiring and tests, then completed the five-test suite after the
final edit. No correctness regression, required-check omission, or indexing
attempt was observed. That is not a guarantee beyond these fixtures.

`agent-feedback scan --exec-trace` reads saved Codex exports offline, gives
coverage over native completed items, and flags repeated source ranges,
whole-file expansion, overlapping search, repeated inventories and
displayed Git state. Its regression fixtures check these signals and
invalidation after writes. It found all 530 completed actions across the
51 historical A/B/C and C/E traces; the earlier step-based C/E scans
captured only 21 and 18 steps and emitted no findings. Flags describe
visible evidence, not correctness or semantic sufficiency. Some expansions
are legitimate, and compound reads without file provenance can be missed.
Use the ordered trace to judge whether the next action resolved a real gap.

The old exports have turn totals and action order, not per-response usage.
One separate calibration and all ten C/F sessions retained sanitized
per-response usage. Summing incremental usage once per response ID
reconciled with native cumulative totals and `token-profiler`; legacy
counters were not added again. The export filter was checked against two
saved fixtures. Exact tool-to-response attribution and counts of failed or
retried inference attempts remain unavailable. Action adjacency or
timestamps do not establish a join. Visible retrieval output is not a
measurement of how much entered any model context, and dropping an action
does not necessarily remove a model response.

The live comparisons used standard subscription-authenticated Codex CLI
0.172.0 in isolated unprivileged Docker workspaces with a native
workspace-write sandbox, `gpt-6.2-sol`, high effort, cold local retrieval
caches, and seeded ordering. Trial counts were small; the C/F seed did not
counterbalance arm order within each read-only task. Provider caching and
server revision were uncontrolled, so cached/uncached differences are
descriptive. Do not pool different periods as matched controls or generalize
to other repos, model settings or Claude live behavior. This is not evidence
of guaranteed semantic policy compliance or universal optimization.

## Installation boundary and archived evidence

For retrieval instructions the normal installer copies the shared C policy
and named skill sources. It does not read study reports, fixture data, or
arm overlays. Fresh guard state is off with telemetry and post-tool hooks
off; upgrades preserve explicit opt-ins. D's hook is confined to prepared
benchmark profiles unless separately enabled. E is available only through
explicit benchmark selection. F was copied into a disposable profile by the
archived pilot launcher and is not an installable arm. The benchmark requires
explicit live authorization and does not run during normal startup. Neither
F nor E was installed into either active home during the study.

At finalization, a read-only check of the default Codex and Claude profiles
found the shared C policy and navigation reference installed, Smart Read
0.2.0.dev0 exposing the lexical default and explicit expansion, and the
retrieval guard off and intentionally unregistered in both profiles.
Installed `token-profiler` matches the repository script. The installed
`agent-feedback` 0.1.0 entry point is older than the repository and does
**not** expose `scan --exec-trace`; the repository command was verified
without upgrading the installed tool. No active profiles were modified.
The read-only strict smoke passed all 50 checks. Six unittest suites ran
274 tests with three optional skips and no failures; pytest-only cases were
not run because pytest was unavailable in the pinned environment.

The private archive at `~/.local/share/dotfiles-retrieval-research/2026-11-29/`
preserves the A/B/C, C/E, offline trace analysis, calibration and C/F
reports, scorer outputs, command records, exact F diff, and available trace
evidence, with a SHA-256 manifest. Original basenames preserve cross-links;
older native exports are private, and calibration/C/F exports are sanitized.
The archive is not an install input, is not checked in, and contains no
login cache. See the [benchmark runbook](TOOLCHAIN.md#retrieval-benchmarks)
for the preserved reproduction procedure and the [original plan](../plan.md)
for historical offline and native fixture details. No rerun is needed to
close the research.
