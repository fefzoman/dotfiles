# Retrieval optimization and strict enforcement: research closeout

**Keep C for everyday retrieval. Integrated C+ is rejected; C.1 remains experimental.**
Optimization research is closed. C met the tool-call target in the original
comparison, not the input-token target or mandatory enforcement requirements.
Strict is archived, not approved for deployment. Its boundary enforced
supported contracts, but the M3 matched run failed. A later bound structural
pair passed without establishing comprehensive compliance, efficiency or
production readiness. M4 remains blocked. The four follow-up optimization
experiments and the [three decision-layer experiments](#decision-layer-optimization-closeout)
are closed, as are the [runtime cycle](#runtime-optimization-closeout) and
[Research 7: native reasoning effort](#research-7-native-reasoning-effort).
None changes the adopted Configuration C.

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
| E | C with a replacement retrieval bullet covering execution boundaries (`6ddc478`) | Rejected; archived only |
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

## Final C+ and C.1 disposition

The integrated C+ candidate at `28ad8a713d7355b3e1ab65cc439cb8782d0043aa`
combined execution and read-only guidance with compact Smart Read output.
It is **rejected for integrated adoption**. V2 passed all eight correctness,
caller-tracing, required verification and security gates, but input rose
**25.42%**, uncached input **52.75%**, completed responses **23.81%**, and
native calls **40.00%**. Container elapsed time fell **3.99%**. V1 stopped
after five sessions because the shared-edit verification evidence was
incomplete. Its two read-only pairs used 15.78% less input and 44.44% fewer
native calls; V2's read-only pairs used 0.46% less input and 12.50% more
calls, with more uncached input in both pairs. Keep the protocols, results,
and descriptive historical A comparisons separate. Do not resume or rescore V1.

The V2 shared edit accounts for **83,460 of the 104,078 extra provider input
tokens (80.19%)**. The retained items are session 5 for C+ and session 6 for
C. One like-for-like grouping of the **20 vs 12 completed native items**
accounts for the eight-item difference without treating every extra item as waste:

| Net extra items | What the record supports |
|---:|---|
| +2 | Four separate C+ source reads versus two grouped C reads. Both covered instructions, both callers, runtime loader and selected provider, alternate re-export, and affected tests. The extra invocations split required evidence; they do not show that the evidence was unnecessary or fully delivered. |
| +1 | C+ made separate test and worker changes (items 13, 15); C changed both in one native item. The worker change was necessary and both arms added regression coverage. |
| +1 | C+ ran the new regression before changing the worker (item 14). It intentionally failed with `0.5 != 1`; the later suite passed five tests in both arms. This was extra validation, not a tooling failure or a retry of the required suite. |
| +2 | A second pre-edit status check (item 2, relative to the matching branch/status probe at 12) and an extra post-suite status check (item 20). These partly repeat state inspection; their necessity is not established. |
| +1 | A second history read (item 10) used the full commit message after a subject-only read. Same commit, different fields; no finding depends on assuming the second read was redundant. |
| +1 | `which smart-read` (item 3) checked tool availability; no Smart Read search followed in this shared-edit session. Its value to the later route choice is unknown. |

Both arms ran the final required suite. Native usage reconciled **10 vs 6**
completed responses, four more for C+, but the saved records have no exact
response-to-tool or request-context join. Neither the red regression, the
extra retrieval, nor any instruction can be assigned those four responses.
The gains and regressions across V1/V2 and across tasks show execution
variability, not a reliable causal estimate from one match per task.

**C.1** (`f695660e2c1796a894927f5138655a42916835af`, branch
`experiment/configuration-c1`) recovers only the renderer and its test and
documentation from C+. The shared C policy, both base prompts and the
navigation tree are byte-identical. Nothing new is invoked: zero added static
instruction tokens, inference calls, retrieval operations, dependencies or
runtime components. The renderer applies the existing budget first and then
shortens numbered source labels. The five-fixture replay preserved all
**239/239** source rows and reproduced **4,773 → 4,260 local tokens (−10.75%)**
and **21,489 → 20,505 visible bytes (−4.58%)**. Recorded renderer overhead
was about **5–48 µs** per fixture. Source bytes, paths, line numbers, ranking,
clipping, expansion and status/diagnostic semantics are preserved. Range-only
headers and explicit `-k` labels are unchanged; the retained hybrid, semantic
and invalid-budget controls matched C. Smart Read checks: 54 passed, 3 optional
SQL-parser skips, 27 subtests passed.

The default lexical text format is nevertheless incompatible with a real
repository consumer: `agent-feedback scan --exec-trace` parsed **61 padded
rows and zero compact rows** from the same retained fixture. Its source-overlap
diagnostics would lose those rows. Other padded-label parsers may also break.
Keep C.1 isolated; do not change the reader or install C.1 as part of this
closeout. Smaller human-readable output is a deterministic mechanical result,
not evidence of lower provider input. Tool selection, stopping, batching and
response count remain model-dependent.

The benchmark-only correction at `c0a4f64089559701f05f3f9749151c046d88ec5b`
is retained on the closeout branch without importing the C+ policy or renderer.
It preserves mutation-aware test validity, native command/start/completion,
counts, exit status and truncation, and independent patch and verification
gates. All 21 benchmark/guard tests passed. V2 reconciled incremental provider
usage by native response ID in all eight sessions. The frozen protocol and
credential-isolation preflight are benchmark-only; nothing registers them in
everyday execution. Read the design, V2 supplement and report at
`archive/retrieval/configuration-c-plus` (`cf8b027`, files under `ai/`), using
`git show archive/retrieval/configuration-c-plus:ai/CONFIGURATION-C-PLUS-LIVE-RESULTS-V2.md`
for the complete matched results. The checksum-verified private archive
`~/.local/share/dotfiles-retrieval-research/configuration-c-plus/` keeps V1
under `original-pilot/` and V2 under `corrected-pilot/`, including preflight,
retained usage and test evidence, and the independent reviews.

The original provider-input target and deterministic tool-selection and
retrieval-policy enforcement requirements remain unmet. No further optimization
or benchmark is active.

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

Total CLI process time was 343.82 s for A and 316.71 s for C (−7.89%).
These are sampled process times, not an end-to-end deployment measure.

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

## Strict milestones and measured results

Strict isolated the repository from the Codex agent in disposable containers.
A trusted launcher selected the immutable task contract and fixture revision.
Only typed, budgeted retrieval could cross the source boundary. The backend
route was fixed, and the external gate checked private, session-bound receipts
and a separate correctness oracle. Binding fixed the required operation's
arguments; it did not authorize arbitrary follow-up ranges.

The implementation, including its disposable seccomp profile, and the full
design and milestone reports are preserved in commit `749629d`.
Read the trust-boundary design with `git show 749629d:STRICT-RETRIEVAL-DESIGN.md`.

| Milestone | Disposition |
|---|---|
| M0: execution isolation | Passed in the pinned Docker/Codex environment using the container-scoped seccomp delta (`b6c35e2`). No change to normal sandbox settings. |
| M1 (`c9a2dd8`) and M2 (`bb34e15`) | Implemented and mechanically verified: fixed routes, read-only contracts, bounded evidence and fail-closed validation. |
| Frozen M3 (`04059b4`) | Native range integration calibration passed. The matched run stopped after four of ten sessions: the accepted range pair cost 30.9% more total input than C with the same native call count; the attempted structural pair cost 47.0% more input and failed the external completion gate despite a correct answer. No comprehensive accepted efficiency comparison. |
| Contract-bound candidate (`493727d`) | Credential-free measurement: 831 → 541 local contract-instruction and tool-schema tokens across five tasks (−34.9%). This is not a provider-usage measurement. |
| Bound structural validation (runner `5ce1d8d`, report `5d9dbf7`) | Both authorized sessions passed. Strict: 43,945 total input tokens versus C's 37,584 (+16.9%), four versus three model responses (+33.3%), two versus four native tool calls (−50%), and +27.4% CLI time. Both answers and external checks passed. Strict had two valid session-bound receipts, zero rejected retrieval operations and no observed unauthorized retrieval. |
| M4 and deployment | Editing/verification enforcement not established; M4 blocked; Strict deployment not approved. |

The A–F research, frozen M3 and bound pair are separate experiments. There
is no matched Strict-to-A comparison. Provider cache state was uncontrolled;
do not attribute its variation to the architecture. Serialized MCP evidence
and shell retrieval output are different formats, not equivalent source-only
byte counts. Recorded response usage does not establish tool-to-response
associations.

## Final acceptance matrix

| Requirement | Final status |
|---|---|
| At least 20% total input-token reduction against A | C missed it (−4.19%); B saved more than C (−6.93%) but also missed it. Unverified for Strict. |
| At least 15% native tool-call reduction against A | C met it in the original sample (−17.22%). Unverified for Strict. |
| Guaranteed retrieval-policy compliance | Demonstrated for supported formal contracts within the tested isolation boundary, not universally or by C. Remains mandatory. |
| Deterministic backend selection | Demonstrated within supported contracts after a trusted task is selected; remains mandatory. |
| Deterministic required-operation arguments | Demonstrated by contract binding; supplementary reads still require validation. |
| Prevention of unauthorized retrieval | No successful bypass observed in the tested scope; rejected attempts can still occur. |
| Reliable compliant task execution | Partially demonstrated. Rejecting a completion without valid receipts is not the same as guaranteeing that the task completes. |
| Correctness preservation | Demonstrated for successful tested tasks; no regression observed in the original C correctness and required-verification sample. Not universal semantic correctness. |
| Editing and verification enforcement | Not established. The original edit trials checked outcomes, not mechanical enforcement; M4 remains blocked. |
| Production readiness | Not achieved; no Strict deployment approved. |

A trusted task classification is a precondition. A fixed backend and exact
arguments prove how an accepted operation ran, not that a natural-language
request was classified correctly or that its evidence is semantically
complete. This proof covers synthetic immutable fixtures and standard Codex
in a pinned environment, not arbitrary repositories, dynamic callers,
Claude Strict, editing, or a compromised host or backend.

## Follow-up optimization experiments

All four used Configuration C at `6c0b0041077048bdd5808e40a44750526df616b1`.
Only Experiment 01 implemented a candidate and ran a matched live pilot.
None of the four changed the adopted toolchain.

| Experiment | Decision and evidence | Archived Git tip |
|---|---|---|
| 01 — Model-response rounds (Launch Evidence) | **Rejected for the tested scope, matched live.** Pre-inference preparation increased completed responses 11.1%, cumulative provider input 12.0%, and observed retrieval actions including preparation 100%. | `4552a46258aada76f3ae37e51654a38927171520` |
| 02 — Bounded discovery | **Rejected at the offline audit gate.** Existing C routes provided sufficient behavior and definition evidence in one call on the tested fixtures. No bundle was implemented. | `5f8f3de40fd21be8c2a5b49af08422cc1dcc76cf` |
| 03 — Python dependency evidence | **Rejected at the offline audit gate.** Existing C routes retrieved all 129 required source lines in one native action per fixture (36, 36, and 57 lines). This does not establish universal dependency completeness. No dependency service was implemented. | `9e141d8132179ab3d8061e29f157ddc43f60659d` |
| 04 — Evidence serialization | **Rejected at the offline audit gate.** Path deduplication projected 2.0% local evidence-token savings; aggressive serialization projected 18.1%, below the predefined 20% gate. No candidate renderer was implemented. | `023572e26b18d4ecab11fb2521df7848a64ce9a3` |

Local `archive/retrieval/0*` tags pin all four tips after removal of the
experimental branches and worktrees. The detailed audit reports remain at
those tips: `EXPERIMENT-02-CLOSEOUT.md`,
`EXPERIMENT-03-CLOSEOUT.md`, and `ai/EVIDENCE-SERIALIZATION-CLOSEOUT.md`.
Experiment 01's offline implementation and report (`ai/LAUNCH-EVIDENCE.md`)
remain at the candidate tip; its proposed pilot instructions predate the
credential isolation checks and are not the executed setup. No offline byte or
local token count establishes provider savings. Whether a model would select an
existing one-call route reliably on other tasks is unverified.

### Experiment 01 — matched live pilot

Fixture revision: `4ccf11e1a767a0b49e9cdd763d6d71a9495c96a7`; fixture
content digest: `8b92e693ac909f99e1656b016c1cda56e02267f10607315af2a538389825d2fc`.
Eight fresh ARM64 containers ran subscription-authenticated Codex CLI 0.172.0 with
`gpt-6.2-sol` at high effort. Docker Engine was 29.1.3 (`fbf3ed2`), kernel
`6.12.54-linuxkit`, image
`sha256:f336d01d84fa2da8496ea69f80b2881e7f52e799666f8af886b020bd947890d3`.
Both arms started with cold local caches, identical permissions, tools, task
wording, and scope: `worker.py:1–2` or exact Python function `delay` in the same
ten named fixture files. L appended bounded exact evidence via stdin. Seed
`20261130` counterbalanced order within each task. The table is in execution
order; provider totals include cached input.

| Session | Arm / task | Responses | Input total / cached / uncached | Output | Native / prep actions | CLI / end-to-end (s) |
|---|---|---:|---:|---:|---:|---:|
| 1 | C range | 2 | 34,961 / 27,904 / 7,057 | 70 | 1 / 0 | 9.757 / 10.168 |
| 2 | L range | 2 | 35,196 / 31,232 / 3,964 | 68 | 1 / 1 | 6.803 / 7.216 |
| 3 | C identifier | 3 | 52,998 / 45,184 / 7,814 | 401 | 2 / 0 | 17.199 / 17.457 |
| 4 | L identifier | 3 | 53,274 / 49,024 / 4,250 | 337 | 2 / 1 | 14.425 / 14.827 |
| 5 | L identifier | 3 | 53,298 / 45,440 / 7,858 | 356 | 2 / 1 | 15.252 / 15.657 |
| 6 | C identifier | 2 | 35,063 / 31,232 / 3,831 | 139 | 1 / 0 | 16.757 / 17.010 |
| 7 | L range | 2 | 35,195 / 31,232 / 3,963 | 70 | 1 / 1 | 7.136 / 7.516 |
| 8 | C range | 2 | 34,966 / 31,232 / 3,734 | 76 | 1 / 0 | 8.277 / 8.521 |

| Aggregate metric | C | Launch Evidence |
|---|---:|---:|
| Completed model responses | 9 | 10 |
| Total provider input | 157,988 | 176,963 |
| Cached input | 135,552 | 156,928 |
| Uncached input | 22,436 | 20,035 |
| Output tokens | 686 | 831 |
| Native retrieval actions | 5 | 6 |
| Total retrieval including preparation | 5 | 10 |
| End-to-end time | 53.156 s | 45.216 s |
| Correct answers | 4/4 | 4/4 |

| Comparison (C → L) | Responses | Total provider input | Retrieval incl. prep |
|---|---:|---:|---:|
| Range, both repeats | 4 → 4 | 69,927 → 70,391 (+0.66%) | 2 → 4 |
| Range, pair 1 (1 → 2) | 2 → 2 | 34,961 → 35,196 (+0.67%) | 1 → 2 |
| Range, pair 2 (8 → 7) | 2 → 2 | 34,966 → 35,195 (+0.65%) | 1 → 2 |
| Identifier, both repeats | 5 → 6 | 88,061 → 106,572 (+21.02%) | 3 → 6 |
| Identifier, pair 1 (3 → 4) | 3 → 3 | 52,998 → 53,274 (+0.52%) | 2 → 3 |
| Identifier, pair 2 (6 → 5) | 2 → 3 | 35,063 → 53,298 (+52.01%) | 1 → 3 |

All 19 unique response usage records reconciled per session with the native
`turn.completed` totals and `token-profiler` for total input, cached input
and output. Uncached input is total minus cached. No CLI errors or benchmark
retries were recorded. Hidden provider retries and exact tool-to-response
joins are unobserved. CLI time includes model execution and native tools;
end-to-end includes in-container setup and preparation, not Docker startup.
Uncached input fell 10.7% and summed end-to-end time fell 14.9%. Provider cache
state was uncontrolled; neither observation meets the primary gates or
establishes a latency improvement.

| L session | Preparation reads / parses / metadata rechecks | Prep subprocesses | Evidence bytes / local tokens | Prep time |
|---|---:|---:|---:|---:|
| 2, range | 1 / 0 / 1 | 0 | 357 / 119 | 4.817 ms |
| 4, identifier | 10 / 10 / 10 | 0 | 361 / 114 | 5.514 ms |
| 5, identifier | 10 / 10 / 10 | 0 | 361 / 114 | 5.434 ms |
| 7, range | 1 / 0 / 1 | 0 | 357 / 119 | 4.087 ms |

C had no preparation. L added 22 reads, 20 parses and 22 metadata rechecks;
shared scope construction took 0.020 ms per arm in aggregate. Native retrieval
commands each launched one tool action; the full subprocess trees and internal
`rg` costs were not instrumented. The explicit AST commands in sessions 3, 4
and 5 each show ten file reads and parses by inspection. Do not equate one
preparation invocation with one direct read.

**All four L sessions retrieved the prepared evidence again:** both range
sessions reread the exact lines; both identifier sessions searched and parsed
the same scoped files. The offline oracle found the prepared source exact and
sufficient for the fixture answers: 40 source bytes for the range and 42 for
the definition context matched archived C evidence. The traces show repeated
retrieval, not why the model chose it.

| Experiment 01 gate | Result |
|---|---|
| Exact, scope-bound offline evidence without extra inference or default behavior changes | Passed the offline gate; the prototype stayed on its own branch. |
| At least 15% fewer completed responses | Failed: 11.1% more. |
| At least 10% less total provider input | Failed: 12.0% more. |
| Response saving in at least one repeat for each task | Failed: no pair saved a response. |
| No increase in retrieval actions including preparation | Failed: 5 → 10 observed actions. Full internal retrieval cost was not measured. |
| No correctness or verification regression | Passed on these read-only fixtures: all answers matched the independent oracle (`base: 2`, `queueing.py`); fixture integrity passed 8/8. Edit verification was not applicable. |
| Zero security violations | None observed in the tested boundary. |

### Benchmark-only credential isolation

The stock workspace profile could read a same-UID synthetic `0600` login
file. Codex 0.172.0 supported a native named profile that preserved workspace
access while explicitly denying reads from both credential locations:

```toml
default_permissions = "pilot"

[permissions.pilot]
extends = ":workspace"
filesystem = { "/home/benchmark/.codex" = "deny", "/pilot-auth" = "deny" }
```

The launcher staged login from the read-only `/pilot-auth` volume into the
disposable Codex profile; no host home or Docker socket was mounted. The
credential-free preflight used no login volume and no inference. The launcher
could read synthetic canaries, but native sandbox commands in both read-only
and workspace-write profiles could not read them through direct, relative,
symlink, process-root or file descriptor paths. The marker was absent from
inherited environment and arguments. Native and app-server startup, workspace
access, out-of-workspace write denial, subprocesses, cancellation and exit
propagation were checked. Both arms passed fixture and synthetic accounting
checks; Neovim/BasedPyright initialization failed under both, but neither
task needed it.

The benchmark reused only the scoped seccomp profile from `b6c35e2`: 14
argument-filtered ARM64 rules appended to Moby 29.1.3's default. Git blob:
`cbee7a51746be64ee4ce4584bc162ac4b374289b`; SHA-256:
`3c7b384b247d56c1a4c09ec65ea6020ec805fd3882859f01322d8aa981377503`.
`git show b6c35e2:ai/STRICT-RETRIEVAL-M0.md` records its upstream reference,
exact rule changes and compatibility checks. No extra capabilities or
weaker native sandbox were used. Neither the named profile nor seccomp
override is an everyday setting; no Strict retrieval component was restored.

The private archive at `~/.local/share/dotfiles-retrieval-research/2026-11-30/`
holds sanitized session records, frozen runner inputs, preflight results and
historical plans and handoffs under a SHA-256 manifest. It is not an install
input and contains no login files, real credentials or raw rollouts.

Closeout verification was credential-free: the strict installation smoke
passed 50/50, six unittest suites ran 274 tests (three optional SQL-parser
skips), and the retained offline replay and native Codex and Claude probes
passed. The Codex probe tested untrusted hook registration and rollback,
not trusted dispatch; the scripted Claude session did not expose Grep.
The archive manifest verified. No live sessions were repeated.

## Decision-layer optimization closeout

These three experiments are separate from the four follow-ups above. Each
froze repository C at `f57a3b5632d20d51aa23258be1573de23c0bae0d`. The diff
from historical C `6c0b0041077048bdd5808e40a44750526df616b1` was documentation
only. That establishes repository parity, not the effective configuration of
any individual historical turn. No decision-layer candidate was deployed.

| Experiment | Final decision | Evidence and acceptance boundary |
|---|---|---|
| 01 — Evidence sufficiency recognition | **INCONCLUSIVE** | Zero qualifying production turns; the minimum ten turns, reliable coverage and 15% independently adjudicated avoidability across two task classes were not established. Zero eligible turns does not mean zero redundant retrieval. No demonstrated decision-time mechanism independently removes a model-response round while preserving legitimate retrieval. |
| 02 — Deterministic tool routing | **REJECTED** | Thirteen parent turns, one repository, 679 native command items. The 10% wrong or unnecessarily expensive route screen across two task classes was inconclusive. The separate native capability audit did not establish non-bypassable, operation-bound routing while preserving C's legitimate coding capabilities. Path and tool restrictions are not exact operation binding. The formal guarantee remains unmet. |
| 03 — Efficient query construction | **INCONCLUSIVE** | Twenty completed turns, two repositories, 906 native command items. No screened sequence qualified. The optimistic ceiling for the screened groups was nine removals (0.99% of native command items), not a whole-cohort bound or measured saving. Six conditional offline comparisons preserved 682/682 required rows and reduced commands 13 → 6 and local output tokens 15,493 → 9,251. The alternatives used existing C commands; no new query-selection mechanism was demonstrated and no live savings were established. |

The sanitized reports and original experiment tips are pinned by local Git
tags. The tag plus report path can be used with `git show <tag>:<path>`.

| Experiment | Archive tag | Report path | Original tip |
|---|---|---|---|
| 01 | `archive/decision-layer/01-evidence-sufficiency` | `EVIDENCE-COVERAGE-CLOSEOUT.md` | `ee13990b78a24db5237cd6598b36d1f79db2818c` |
| 02 ([findings](#why-native-deterministic-routing-was-rejected)) | `archive/decision-layer/02-deterministic-routing` | `ai/NATIVE-INTENT-ROUTING.md` | `c58547b6bb6189edd13fe061f29d1a9fcec23906` |
| 03 | `archive/decision-layer/03-query-construction` | `EFFICIENT-QUERY-ARGS-CLOSEOUT.md` | `a53bfa9044fe2ca24d6f34f879438ac6eb791000` |

### Why the cohorts cannot be combined

| Experiment | Eligibility and sampling rule | Resulting scope |
|---|---|---|
| 01 | Default local Codex sessions and archives and Claude projects; a frozen 30-day window ending Nov 30 at 06:34 UTC, with a Nov 29 C-availability floor. Required ordinary completed production engineering and contemporaneous evidence of effective C: an adoption/configuration record, or matching policy and CLI behavior. Excluded experimental work, including host-side benchmark work and synthetic child sessions. | No eligible production cohort. Excluded records are not measurements of production C. |
| 02 | November primary transcripts through Nov 29 UTC. Required the delivered C routing policy and completed parent engineering turns; included real harness setup, implementation and debugging. Excluded synthetic children, coordination-only and unfinished turns, and unverified adoption transitions. | Thirteen Codex turns in one repository for route judgments, not production prevalence; native capability probes are separate. |
| 03 | Default and configured override Codex stores, from the Nov 29 C-availability floor to Nov 30 at 06:34:15 UTC. Required the exact saved C policy and user-triggered, completed Git-workspace turns; selected round-robin by recency across repositories. Included research and maintenance work, without requiring proof of each turn's effective CLI configuration. | Twenty turns in two repositories, all from the override store. This was a query screen, not a production control arm. |

Do not pool these samples or reuse the broader screens to fill the empty
production cohort. Future comparative research must use one shared,
read-only production manifest frozen before scoring. Predeclare the stores,
time window, evidence of effective C, task classes, selection and exclusions;
exclude experimental and synthetic work; deduplicate by native IDs and keep
parent and child records distinct. Record source state, client versions and
coverage gaps. Keep the same membership across studies, publish each study's
own action denominators and acceptance gates, and report supplemental
capability probes separately.

### Why native deterministic routing was rejected

A trusted caller can map an explicitly authorized retrieval operation to a
fixed backend and exact arguments. That does not prove the operation matches
the user's intent or prevent the agent from using another route. Codex CLI
0.172.0 could restrict readable paths and evaluate command prefixes, but a
prefix match accepted an extra operand in the standalone evaluator. The
separate sandbox probe denied out-of-scope reads, including through a symlink
and a child process, while four alternative readers could still read in-scope
source. The sandbox and prefix rules were not tested together.

Claude Code 2.1.332 could restrict which tools were available, but a Read-only
session neither bound the exact path and range nor retained C's Smart Read,
ast-grep and local LSP routes. The audit did not run new Claude permission
probes. Neither client demonstrated a native control that bound the authorized
operation and excluded alternate readers while preserving C's legitimate
retrieval, editing and verification capabilities. The archived
[Strict boundary](#strict-milestones-and-measured-results) enforced selected
contracts through isolation, not arbitrary intent, and failed matched live
acceptance. No native candidate advanced to acceptance testing; C's routing
remains advisory.

### Output, delivery and later decisions

Native command stdout is what the process emits on its stdout stream. A
native execution-trace item is the client's record of the execution; its
captured or aggregated output may already be capped or transformed. The
execution-wrapper response payload is the result of a wrapper call, which may
batch, omit, truncate or annotate native results. Evidence actually delivered
to the model is the source material demonstrably included in its request
context, not everything stored in either record. Evidence still available at
a subsequent decision is a separate question: intervening calls, context
limits, compaction or a different agent can make earlier delivery insufficient
to establish later availability.

Experiment 03 reproduced exact stdout in replay, but that did not establish
that the earlier wrapper responses delivered the source needed for the repeat
reads. Do not label a repeat unnecessary just because an earlier command
emitted the same bytes. Check scope, revision or freshness, coverage, delivery
and availability at the later decision; leave unknowns unadjudicated. Likewise,
judge argument consolidation only against paths, predicates, bounds and other
parameters available before the first decision. A replay that uses later
discoveries does not demonstrate a selectable improvement.

## Runtime optimization closeout

**Closed.** Keep [Configuration C](TOOLCHAIN.md#everyday-retrieval-configuration-c)
for ordinary engineering. Its compact routing policy, optional navigation
reference, native tools and bounded lexical Smart Read defaults remain in place.
The experimental guard stays off and unregistered. The final runtime work
started at C revision `758e4d0c72e1b8e49c36a19b9e148ceae22045f2`;
the difference from historical C `6c0b0041077048bdd5808e40a44750526df616b1`
was documentation only. No package changed the installed implementation.

| Package | Final decision | Evidence and limit |
|---|---|---|
| 00 — Shared cohort | **COMPLETE, SEALED** | Manifest schema 1, SHA-256 `0e9d2d2961d6654d87aa5b5f853e19fd35568669efc61972fb15bb1c7831cc17`. Zero primary turns; 20 secondary turns in one repository and nine Codex sessions. Four ordinary engineering turns had saved C policy but lacked contemporaneous tool-configuration provenance. |
| 01 — Evidence delivery | **INCONCLUSIVE FOR PRODUCTION; NO-GO** | 1,371 native items and 531 logged results. Seven logged results reported clipping, but no missing required evidence was established. The standalone Codex control showed that a cap flag can be true with no bytes missing. No runtime correction or pilot. |
| 02 — Response accounting | **RECONCILED; INCONCLUSIVE FOR PRODUCTION REDUCTION** | 551 unique recorded model responses; native turn and thread counter checks agreed on all 20 secondary turns. No accounting defect demonstrated. No rate of avoidable responses or estimated production savings. |
| 03 — Architecture | **REJECTED UNDER CURRENT CONSTRAINTS** | The tested native control points did not establish immutable, exact operation authority and complete mediation without losing capabilities needed for ordinary C work. |
| 03 — Semantic evaluation | **DEFERRED** | The shared manifest now exists, but its primary population is empty; pre-decision evidence and independent judgments were not established. No semantic production scoring or reopening of the ADR. |

The recorded secondary totals were **54,298,504 input tokens**
(**53,079,040 cached**, **1,219,464 uncached**) and **225,153 output
tokens**. The incremental records reconciled with native cumulative
counters; legacy snapshots were cross-checks, not additional consumption.
This distinguishes recorded responses from attempts, retries and waits.
There were **0/1,371 exact native-item-to-wrapper links** and **0/531 exact
wrapper-to-response links**. Exact call/result IDs and turn usage do not
attest submitted request content or effective context. None of these
secondary statistics measures production savings.

The original matched sample still stands: C reduced native tool calls by
**17.22%**, meeting the 15% target in that sample, but reduced total input
by only **4.19%**, short of 20%. Guaranteed retrieval-policy compliance,
deterministic operation and tool selection, and enforcement of required
editing and verification remain unmet in C. Results from isolated formal
contracts do not satisfy those requirements across ordinary work.

### Artifacts and cleanup

The sanitized reports are pinned by local Git tags. Read them with
`git show <tag>:<report>`; the tags retain the experiment tips without
merging their branches.

| Package | Archive tag | Report at that tag | Commit |
|---|---|---|---|
| 01 | `archive/runtime/01-evidence-delivery` | `EVIDENCE-DELIVERY-AUDIT.md` | `131af97d6be1275067dcd6da9d5c542328bda17f` |
| 02 | `archive/runtime/02-response-accounting` | `RESPONSE-ROUND-AUDIT.md` | `f3794a45a87af5a66d5fb1a0e39836e44d09aff7` |
| 03 | `archive/runtime/03-routing-feasibility` | `RUNTIME-ROUTING-FEASIBILITY.md` and `semantic-routing-evaluation.md` | `17bbc8b813149ad0226f6036385f0449b01dfd23` |

The older benchmark reports, acceptance criteria and archive references
above and below remain intact. The now-obsolete handover README and
plans 00–03 under ignored `tmp/` were copied byte-for-byte into the
owner-only archive at
`~/.local/share/dotfiles-retrieval-research/2026-11-30-runtime-closeout/`
with `SHA256SUMS`. The local locator there points to the separate,
unchanged sealed manifest, private ID dictionary and delivery labels.
Neither native records nor protected cohort files belong in Git.

The two linked worktrees for Packages 01 and 02 are disposable after
their report tags are verified; the Package 03 branch used the main
checkout, not a disposable directory. The ignored plan originals,
Python bytecode and disposable schema/probe outputs are not operational
inputs. This closeout left the worktrees and original files in place.
Keep private trace evidence and any unverified or uncommitted files; do
not force removal or merge rejected work.

The final closeout verified both tags against the worktree heads and removed
the two disposable runtime worktrees without force (only generated bytecode
was ignored). It also removed the five ignored planning copies after comparing
each byte-for-byte with the checksum-verified archive. Branches, tags,
protected cohort data, authentication, and temporary scripts or records without
a verified disposable duplicate were left intact. In particular, the temporary
V1 `launch.py`, `live_pilot.py`, and preflight orchestration are historical
evidence, not operational entry points.

### Manual production enrollment

Enrollment is optional bookkeeping for subsequent **normal** engineering.
Run it from a separate human terminal, not an agent shell. Use the same
launcher and effective profile as the ordinary sessions to be enrolled.
Do not enable capture, install anything, change settings, inspect
credentials or start a model session for verification.

1. **Create a private enrollment record.** Use `umask 077` and an
   owner-only directory outside Git (for example, a private directory under
   the local research archive, mode 0700; record mode 0600). Record UTC
   enrollment time (`date -u +%Y-%m-%dT%H:%M:%SZ`), C revision
   (`git rev-parse HEAD`), and relevant working-tree differences
   (`git status --short`, `git diff --name-only 758e4d0 HEAD`).
   A documentation-only revision can retain C parity; unverified runtime
   changes cannot. Save only the selected facts and verification outcomes,
   not raw settings, environment dumps, auth material or native transcripts.
   Do not attach the record, its contents or its location to model context.
2. **Verify the launcher, binaries and installed content.** Record the
   actual launch surface, active home/profile (including any
   `CODEX_HOME` or `CLAUDE_CONFIG_DIR` override), launcher flags and
   shell resolution (`type -t` and `type -P` in Bash, and `realpath`
   on the selected files). Trace any alias, function or shim to the
   executable it invokes; check IDE/desktop launchers separately rather
   than assuming terminal `PATH` or profile inheritance. Record
   `codex --version`, `claude --version` as applicable, `rg --version`,
   `ast-grep --version`, `uv tool list` and versions of any other route
   actually used, such as Neovim and its local language server. Call the
   resolved executable if a wrapper makes a version check ambiguous.
   Use `shasum -a 256` for the resolved client and retrieval binaries,
   the Smart Read entry point **and installed module** (resolve its
   environment with `uv tool dir` where applicable), applicable launcher
   files, the installed policy and navigation skill files. Compare the
   active home's Codex `AGENTS.md` or Claude `CLAUDE.md` with
   [the tracked policy](__AGENTS.md) using `cmp`, and compare the whole
   installed navigation skill to the tracked directory with
   `diff -qr -x __pycache__`. Hash the skill files, not just its entry
   page. Record any project instructions and auxiliary tool files that
   affect routing. Record a missing fallback or unknown resolution as
   such rather than silently treating it as installed.
3. **Check effective retrieval settings without changing them.** Read
   only relevant values in user, project, managed and launcher settings:
   selected tool routes and overrides, tool allow/deny or permission
   mode, applicable hooks/plugins, provider route, model/effort and
   relevant output/context or compaction limits. Record non-sensitive
   values or a match/unknown flag; do not copy endpoint URLs or secrets.
   `smart-read search --help` checks lexical default and the advertised
   snippet budget without running a search. Run
   `python ai/hooks/install_guard.py doctor` with the actual profile
   homes selected, and record guard off, telemetry/post-tool off and
   intentionally unregistered. Inspect effective project/launcher
   overrides separately. A missing or stale guard check is not a pass:
   establish no registration at any effective layer or leave provenance
   unknown. Do not resolve a failed check by running the installer.
4. **Associate actual sessions and stop on drift.** After checking,
   use the verified launcher for ordinary work. In the private record,
   link each new session's native ID and start timestamp to this
   enrollment generation and its repository identity. Use native local
   session metadata or the existing `token-profiler codex sessions` /
   `token-profiler claude sessions` listing (pass `--home` after the
   client selector for an override). Keep that lookup out of agent
   prompts and tool calls. Corroborate the session's client, launch
   profile, resolved tools and effective context/settings with
   contemporaneous native or local launch evidence where available.
   Installation parity alone does not prove delivery, historical
   configuration, or what a running session loaded. A pre-enrollment
   session, unexplained resume/fork, or an unresolved effective override
   stays ineligible. If a relevant binary, hash, profile, launcher,
   project override or retrieval setting changes, end that generation
   at the last verified boundary; leave the uncertain interval out and
   re-enroll before enrolling another session. Reuse checks for the
   same unchanged generation rather than rerunning the baseline per turn.

### Research resumption gates

Normal engineering can continue without scoring or instrumentation.
Resume research only under separate authorization, after at least
**10 verified primary engineering turns across two task classes**,
preferably **20 turns across five repositories**, with independently
corroborated effective C provenance. Freeze one cohort before scoring;
do not fill it with benchmark or secondary turns, and do not pool
incompatible client or accounting scopes.

Require enough observability for the specific claim, independent evidence
of a material opportunity, and a credible supported mechanism that does
not reproduce a rejected experiment. The archived thresholds are unchanged:
Package 01 requires at least 95% exact linkage in the claimed trace category
and either at least 10% confirmed delivery-recovery actions or at least
20% proven removable result tokens in the applicable sample. Package 02
requires exact cumulative accounting on usage-complete turns, at least 80%
defensible response classification, and a plausible path to 15% fewer
responses and 10% less cumulative input before advancing. The full
package-specific offline and live acceptance criteria remain in the plans.
Neither secondary coverage nor shorter local output establishes an
inference reduction. Semantic evaluation requires pre-decision evidence
and independent task judgments. Reopen the architecture decision only
if a **materially different, supported enforcement capability** can
credibly bind exact operations and mediate alternate paths while
retaining C's legitimate work. The original correctness, verification
and security requirements and the archived acceptance criteria still apply.

## Research 7: native reasoning effort

**Closed. Retain Configuration C with High reasoning effort.** The [final
report](../research/07-native-effort/RESULTS.md) records an incomplete pilot
that did not meet acceptance. Medium is not approved globally, and
task-specific effort selection is unvalidated. Six of eight sessions ran.
Session 6 remains rejected by the frozen observer; sessions 7 and 8 were
not attempted. The [argument-order defect](../research/07-native-effort/OBSERVER-ISSUE.md)
is deferred to separate benchmark maintenance, not recorded as an established
engineering failure.

### Final lessons learned

Distinguish a deterministic change in a local setting or output format from
its effect on model behavior. The native effort override resolved locally
as requested, but the provider did not confirm effective effort. Accepted
read-only pairs used 12.51% less cumulative input on Medium; all attempted
pairs used 7.90% more despite 94% less reasoning output. Response-count
changes dominate the arithmetic decomposition; that does not establish why
the model made more or fewer responses.

Measure cumulative provider input alongside completed responses and engineering
quality. Smaller outputs and faster runs can coexist with more input, and
an accepted subset cannot establish a reproducible task-class or global gain.
Preserve native verification evidence separately from the observer's verdict so
a classification defect neither erases the original evidence nor grants a
retroactive pass.

## Installation boundary and archived evidence

For retrieval instructions the normal installer copies the shared C policy
and named skill sources. It does not read study reports, fixture data, or
arm overlays. Fresh guard state is off with telemetry and post-tool hooks
off; upgrades preserve explicit opt-ins. D's hook is confined to prepared
benchmark profiles unless separately enabled. E was available only through
explicit benchmark selection; its policy is preserved in Git history
(`git show 6ddc478:ai/hooks/benchmark-e-policy.txt`). The archived pilot launcher
copied F into a disposable profile; F is not an installable arm. The benchmark requires
explicit live authorization and does not run during normal startup. Neither
F nor E was installed into either active home during the study. The Strict
runners were never installer or startup inputs. The scoped seccomp profile
was used only in disposable probes, not ordinary sessions.

At the original A–F closeout, a read-only check of the default Codex and Claude profiles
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
login cache. The [benchmark runbook](TOOLCHAIN.md#retrieval-benchmarks)
preserves the reproduction procedures. The original offline and native fixture
plan is archived in Git: `git show 62def2c:plan.md`. No live rerun is needed.

## Closeout verification

Repository verification was credential-free. The A–D offline replay,
scripted Codex and Claude hook probes, Docker M0–M2 regressions, bound
M3 preflight and offline specialization suite passed. The pinned image
(`f336d01d84fa`, ARM64) and scoped profile were used only in disposable
tests. The strict toolchain smoke passed all 50 checks. The six unittest
suites ran 241 tests with three optional skips and no failures;
pytest-only cases were not run because pytest was not installed. The
archived SHA-256 manifest verified. No live inference, new benchmark
session, profile installation, or change to a frozen implementation was
part of this closeout.

The old hook probes are not Strict tests: Codex covered registration and
rollback without trust, and the scripted Claude probe confirmed that a
malformed optional guard policy failed open. The guard is not the strict
enforcement boundary.

**Installed state, checked read-only on 2026-11-29:** the default Codex
and Claude homes matched the C policy and optional navigation skill.
The selected Codex home override matched C's policy but its navigation
skill did not match the checkout. The guard was off, with telemetry off,
and unregistered in all checked homes. None of the inspected user
configuration files selected the Strict endpoint or scoped seccomp profile.
The installed Smart Read CLI advertised the lexical default and explicit
output budgets; installed `token-profiler` matched the checkout, and
installed `agent-feedback scan` now exposes `--exec-trace`. These checks
do not attest to every project override or to what a running session
already loaded.

**Final closeout, checked read-only:** the default Codex and Claude homes and
the selected Codex override all matched C's policy and navigation reference.
All four installed Smart Read modules matched maintained C. The guard remained
off, with telemetry off and no registration in those profiles. Neither C+ nor
C.1 was installed; these checks do not reload or attest to an existing session.
