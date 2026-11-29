# Retrieval optimization and strict enforcement: research closeout

**Keep C for everyday retrieval. Strict is archived, not approved for deployment.** C met the
tool-call target in the original comparison, not the input-token target or
the mandatory enforcement requirements. The strict boundary enforced
supported contracts, but the M3 matched run failed. A later bound structural
pair passed without establishing comprehensive compliance, efficiency or
production readiness. M4 remains blocked. This research iteration is closed.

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

## Deferred work: reduce cumulative input

The principal observed cost is input accumulated across completed model
responses, not just retrieval call count or individual payload size. The
bound pair halved tool calls yet completed one more model response and used
more total input. A credible future investigation should prioritize:

1. Deterministic evidence consolidation.
2. Fewer unnecessary model-response rounds.
3. One contract-authorized operation for a structural match and its enclosing context.
4. Eliminating invalid supplementary range combinations.
5. Compact MCP serialization that preserves exact source and locations.

The most concrete candidate is returning the structural match and its
authorized enclosing function together. Before any new live work, a trusted
contract would need to authorize the combined scope, define deterministic
selection, enforce output budgets, preserve source isolation and issue valid
private receipts. Independent correctness checks and offline evidence would
need to show that it avoids an otherwise necessary retrieval call. That would
not prove it removes a model response. No design or implementation was
started; do not resume without separate authorization and evidence of a
mechanism that preserves the mandatory guarantees.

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
