# Agent execution efficiency — retrospective trace audit

## Executive summary

The clearest waste was not repeated testing. It was retrieving evidence in a form that had to be retrieved again, or starting verification in an interpreter that could not import the code under test.

I analyzed **25 Codex engineering sessions and 0 Claude Code sessions**. The Claude project directories had no transcripts; six Claude hook events recorded session ends but no tool sequence or usage. The results below are a Codex-only lower bound, not a comparison of the clients.

- **Clipped retrieval caused two recovery reads in two sessions.** One output bundle buried a two-line search result; another clipped a long document review. The recoveries were justified once the first result was clipped. The avoidable part was the shape of the original retrieval.
- **Two later reads in two sessions redelivered 9,110 bytes of previously visible material.** Both calls also carried new evidence; narrowing the repeated segment is supported, removing either whole call is not.
- **Three Python verification attempts in two sessions failed before exercising the intended checks.** The failures consumed 1.54 recorded command-seconds and at least 9,787 delivered result bytes. Both sessions later passed with a working environment.

Start with a small trial of source-side result selection and non-overlapping read ranges. Separately, try naming the existing verification interpreter where the check is documented. Neither correction should remove a required check.

## Sources and method

| Local source | What it supplied | What it did not establish |
|---|---|---|
| [token-profiler](ai/token-profiler/README.md), version 1.4.0; worktree parser | Profile discovery, Codex modern response usage, session counters, context, models, effort and compaction events. The Claude parser can deduplicate assistant messages split across transcript records and account for cache creation and reads separately. | Its source-attribution token estimates are not provider accounting. A special-token literal caused attribution to fail on one selected rollout; the disposable run bypassed token estimation while retaining the usage parser. The installed executable is not byte-identical to the worktree copy. |
| Codex personal/work rollouts and archives | Model-facing result text, tool and command timing/status where logged, user-turn boundaries, edit/check order and assistant reports. | A tool action sent by the model is not necessarily executed; command stdout in client events is not necessarily delivered. A complete turn is not proof of user acceptance. |
| [agent-feedback](ai/agent-feedback/README.md), scanner and opt-in metadata store | Existing profile/transcript conventions, shell and exit classification, repeat/large-output/failure leads. A read-only hook-store query checked Claude coverage. | The scan is not the billing or payload authority here: its Codex path uses legacy `token_count` records, counts text characters rather than UTF-8 bytes and does not expand arbitrary programmatic batches. Its measured “step” time can include a later inference; I used recorded command durations for findings instead. |
| Claude personal/work project directories, local profile backups and hook store | No local project JSONL transcripts or backup JSONL found in the checked locations. Six Claude `session.ended` events from six identifiers on Nov 28, no Claude tool or turn events. | No defensible attribution of those six events to real engineering tasks, no usage, and no operation sequence. They are not cohort rows. The reason for missing transcripts is unknown. |
| [Global policy](ai/codex/__AGENTS.md), [Claude counterpart](ai/claude/__AGENTS.md), [navigation and verification guidance](ai/skills/navigation-retrieval/SKILL.md), [toolchain notes](ai/TOOLCHAIN.md), [RTK retrospective](ai/RTK.md) | Current requirements and known historical changes. The benchmark summaries and repository history distinguish startup/ablation, replay, and RTK experiments; standalone benchmark assets referenced in the notes are absent from the current tree. The [read-only smoke utility](ai/smoke-test.sh) checks integrations rather than historical model behavior. | Historical traces may have run under different instructions and executable paths. Benchmark results were not pooled with real-session costs, and no benchmark or model session was started. |

**Window:** Oct 29 16:08:43 through Nov 28 16:08:43 UTC, 2026. I enumerated the usual personal/work profile roots and archives, used mtime as a coarse file screen, then used the first real user-message timestamp and root session identity. This samples *threads started in the window*, not every turn of every resumed thread. I excluded child rollouts, duplicate thread IDs, instruction-only records, isolated response probes, and disposable benchmark/replay runs (including a pair of simultaneous noninteractive benchmark threads). Like a real engineering session that happens to compare models, a toolchain maintenance thread can include experimental work. Its root orchestration remains in the totals; synthetic child responses are not included and benchmark trial operations are not counted as redundant.

The sample uses the 24 most recent identifiable engineering roots, plus one older root with an unmatched turn start and failed setup/staging attempts. One recent root also contains an explicit abort followed by resumed work. This deliberately includes unsuccessful and interrupted execution without treating failed intermediate commands as failed tasks. All 25 observed roots are from the Codex personal profile; work-profile data did not add a selected independent root. Toolchain/configuration work is overrepresented. Dates below are UTC first-request dates; IDs are report-local aliases. Trace pointers use one-based **JSONL record numbers** or **outer call ordinals** within those aliases, not source line numbers.

### Accounting

- For each Codex thread, I deduplicated `token_usage_record` by response ID, compared the sum of distinct per-response deltas to the last thread total, and checked the peak against the largest request input. **All 25 reconciled exactly, with no duplicate modern response IDs observed.** I did not add the parallel legacy `token_count` records or repeated cumulative snapshots. Reasoning is included in output, not added again. Uncached input is total input less cache reads.
- Outer tool calls are distinct model-side call records. Nested commands are the observed agent shell launches, counted by client command item ID or unambiguous delivered command result when item events were missing. No multiplication of static JavaScript call sites, shell pipelines, or waits; the numbers are lower bounds. A user-shell item was excluded. Nonzero statuses include ordinary search misses and comparisons that found differences. Missing status is not failure.
- Delivered bytes are UTF-8 bytes of text in matched model-facing result blocks, including visible wrappers and excluding duplicated client-side stdout, non-text attachments, and tool arguments. Whole-result sizes are not tokens. Command-specific bytes are attributed only when the command's delivered block can be isolated. Elapsed time is the first-to-last timestamp span, including user idle and resumed work; command durations below are not session wall time.
- Repeat and retry columns are candidate counts, not waste: repeat means the same observed command in the same resolved workdir (or same reconstructed workdir bucket), successful and with identical nonempty stdout; retry means a nearby same-turn repetition after nonzero status (within 35 records in the screened command stream). The workdir can be unresolved in reconstructed older results. Verification counts are recognized test/check invocations with visible outcomes, not proof that all required checks were present. Composites count once where recognized.

## Session-level metrics

**Settings and outcome.** Models: **Sol 6.2** = `gpt-6.2-sol`, **Sol 6.1** = `gpt-6.1-sol`. Every selected Codex thread reported a context window of **475,000 tokens**; auto-compaction thresholds were not available. “Reported change” or “answer” describes the recorded endpoint, not independent acceptance. “Setup recovery” means failed attempts followed by a successful command in the trace. No reliable task-level terminal failure verdict was available.

| ID | UTC start | Codex version | Model / effort | Dominant work | Observed endpoint |
|---|---|---|---|---|---|
| C01 | Nov 28 | 0.172.0 | Sol 6.2 / high | Toolchain configuration lookup | Answer |
| C02 | Nov 27 | 0.172.0 | Sol 6.2 / high | Tooling triage | Explicit abort, then answer |
| C03 | Nov 27 | 0.172.0 | Sol 6.2 / high | Workflow/tooling inspection | Answer |
| C04 | Nov 27 | 0.172.0 | Sol 6.2 / high | Toolchain changes and verification | Changes and passing checks reported; earlier checks failed |
| C05 | Nov 27 | 0.172.0 | Sol 6.2 / high | Policy/docs changes and verification | Committed change; suite passed after environment recovery |
| C06 | Nov 27 | 0.172.0 | Sol 6.2 / high | Tool capability diagnosis | Answer |
| C07 | Nov 27 | 0.172.0 | Sol 6.2 / high | Configuration changes | Changes and checks reported |
| C08 | Nov 27 | 0.172.0 | Sol 6.2 / high | Local setup/UI troubleshooting | Result reported; end-to-end acceptance unknown |
| C09 | Nov 26 | 0.172.0 | Sol 6.2 / high | Iterative configuration changes | Changes and checks reported; earlier failures |
| C10 | Nov 26 | 0.172.0 | Sol 6.2 / high | Configuration advice | Answer |
| C11 | Nov 26 | 0.172.0 | Sol 6.2 / high | Tool integration diagnosis | Answer; broad permission-limited scan earlier |
| C12 | Nov 23 | 0.171.0 | Sol 6.2 / high | Local app troubleshooting | Answer; earlier command returned 130, acceptance unknown |
| C13 | Nov 20 | 0.171.0 | Sol 6.2 / medium | Local runtime troubleshooting | Answer; earlier command failed, acceptance unknown |
| C14 | Nov 20 | 0.171.0 | Sol 6.2 / medium | Global workflow/toolchain maintenance | Committed change; includes experimental work |
| C15 | Nov 12 | 0.167.2 | Sol 6.1 / high and xhigh | Diagnostic experiments | Answer; several probes failed |
| C16 | Nov 11 | 0.167.1 | Sol 6.1 / medium | Profiler implementation and tests | Committed change; suite passed after environment recovery |
| C17 | Nov 10 | 0.167.0 | Sol 6.1 / medium | Tool workflow/configuration | Change reported |
| C18 | Nov 10 | 0.167.0 | Sol 6.1 / medium | Tool workflow changes | Change reported |
| C19 | Nov 10 | 0.167.0 | Sol 6.1 / medium | Skill/tooling work | Change reported and passing checks observed |
| C20 | Nov 10 | 0.167.0 | Sol 6.1 / medium | Configuration guidance | Answer |
| C21 | Nov 6 | 0.166.0 | Sol 6.1 / medium | Engineering documentation | Change/commit reported; verification coverage incomplete in extraction |
| C22 | Nov 5 | 0.164.0-alpha.11.1 | Sol 6.1 / medium | Agent capability/workflow review | Answer |
| C23 | Nov 3 | 0.164.0-alpha.11.1 | Sol 6.1 / medium | Agent capability/workflow review | Answer |
| C24 | Oct 31 | 0.166.0 | Sol 6.1 / medium | Agent tool/skill maintenance | Changes reported and passing checks observed |
| C25 | Oct 30 | 0.165.0 | Sol 6.1 / medium | Project setup and verification | One start without a terminal marker; later setup and commit observed |

**Usage and operations.** `P/F/?` = pass/fail/unknown status for recognized checks. `Cmd` = lower-bound agent shell executions; `NZ` = observed nonzero status. Zero means no matching evidence in this extraction. C22–C23 in particular lack the command-item stream: their shell counts and check/exit coverage are incomplete, and C23’s three recoverable commands should not be interpreted as its entire command workload.

| ID | Input | Cached | Uncached | Output | Reasoning ⊂ output | Peak input | Inferences | Tools | Cmd | Delivered B | Repeat | P/F/? | NZ | Retry | Compactions | Span s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C01 | 35,945 | 30,592 | 5,353 | 239 | 26 | 12,141 | 3 | 2 | 2 | 506 | 0 | 0/0/0 | 0 | 0 | 0 | 12 |
| C02 | 68,184 | 50,176 | 18,008 | 822 | 173 | 17,456 | 5 | 4 | 9 | 20,749 | 0 | 0/0/0 | 3 | 0 | 0 | 66 |
| C03 | 129,833 | 111,744 | 18,089 | 1,558 | 121 | 24,381 | 7 | 6 | 23 | 44,760 | 0 | 0/0/0 | 2 | 0 | 0 | 55 |
| C04 | 9,290,299 | 9,105,536 | 184,763 | 38,092 | 16,182 | 174,452 | 93 | 85 | 163 | 457,948 | 1 | 17/3/0 | 12 | 0 | 0 | 1,700 |
| C05 | 566,285 | 527,744 | 38,541 | 5,741 | 1,571 | 43,090 | 17 | 16 | 40 | 108,543 | 0 | 3/2/1 | 4 | 0 | 0 | 196 |
| C06 | 86,145 | 63,488 | 22,657 | 844 | 44 | 18,250 | 6 | 4 | 8 | 23,904 | 0 | 0/0/0 | 2 | 0 | 0 | 60 |
| C07 | 676,944 | 627,456 | 49,488 | 3,273 | 221 | 30,017 | 30 | 25 | 45 | 44,350 | 0 | 2/0/0 | 5 | 1 | 0 | 3,732 |
| C08 | 2,520,335 | 2,426,880 | 93,455 | 9,894 | 651 | 89,033 | 50 | 45 | 43 | 224,674 | 0 | 0/0/0 | 2 | 0 | 0 | 3,145 |
| C09 | 12,828,392 | 12,637,696 | 190,696 | 64,356 | 33,135 | 148,771 | 162 | 137 | 308 | 211,301 | 20 | 24/0/0 | 25 | 2 | 0 | 5,493 |
| C10 | 89,086 | 76,672 | 12,414 | 915 | 93 | 13,995 | 7 | 5 | 9 | 4,753 | 0 | 0/0/0 | 1 | 0 | 0 | 54 |
| C11 | 424,280 | 371,328 | 52,952 | 5,037 | 1,011 | 28,171 | 21 | 17 | 48 | 37,342 | 0 | 0/0/0 | 9 | 0 | 0 | 342 |
| C12 | 227,707 | 185,856 | 41,851 | 1,630 | 160 | 29,836 | 10 | 8 | 13 | 69,785 | 0 | 0/0/0 | 4 | 0 | 0 | 180 |
| C13 | 910,543 | 838,784 | 71,759 | 5,242 | 689 | 44,116 | 39 | 29 | 26 | 65,426 | 0 | 0/0/0 | 5 | 0 | 0 | 751 |
| C14 | 7,717,977 | 7,437,312 | 280,665 | 38,641 | 8,785 | 149,382 | 91 | 86 | 186 | 374,891 | 6 | 7/1/0 | 7 | 0 | 0 | 91,193 |
| C15 | 8,591,198 | 8,476,288 | 114,910 | 64,855 | 28,982 | 161,209 | 107 | 99 | 97 | 291,101 | 0 | 0/0/0 | 9 | 0 | 0 | 5,912 |
| C16 | 2,250,115 | 2,153,728 | 96,387 | 13,409 | 3,061 | 97,080 | 46 | 41 | 49 | 272,077 | 0 | 5/1/0 | 3 | 0 | 0 | 13,988 |
| C17 | 134,269 | 117,632 | 16,637 | 2,696 | 355 | 25,842 | 8 | 7 | 6 | 52,072 | 0 | 0/0/0 | 1 | 0 | 0 | 13,342 |
| C18 | 553,143 | 497,408 | 55,735 | 4,076 | 346 | 41,345 | 19 | 15 | 16 | 93,212 | 0 | 0/0/0 | 0 | 0 | 0 | 13,114 |
| C19 | 10,500,942 | 10,312,320 | 188,622 | 86,093 | 26,900 | 265,073 | 69 | 63 | 62 | 387,856 | 0 | 2/0/0 | 12 | 0 | 0 | 6,227 |
| C20 | 125,338 | 96,512 | 28,826 | 1,408 | 90 | 22,542 | 8 | 6 | 6 | 35,807 | 0 | 0/0/0 | 0 | 0 | 0 | 70 |
| C21 | 593,909 | 530,560 | 63,349 | 8,062 | 808 | 75,188 | 14 | 13 | 14 | 232,599 | 0 | 0/0/0 | 1 | 0 | 0 | 264 |
| C22 | 1,719,706 | 1,609,344 | 110,362 | 11,817 | 911 | 118,382 | 23 | 20 | 25 | 320,231 | 0 | 0/0/0 | 2 | 1 | 0 | 603,556 |
| C23 | 1,320,824 | 1,135,104 | 185,720 | 5,495 | 658 | 87,427 | 27 | 23 | 3 | 212,019 | 0 | 0/0/0 | 0 | 0 | 0 | 753,293 |
| C24 | 12,604,218 | 12,450,432 | 153,786 | 97,629 | 42,414 | 229,254 | 116 | 105 | 145 | 355,959 | 1 | 10/0/0 | 8 | 5 | 0 | 834,402 |
| C25 | 1,433,036 | 1,340,800 | 92,236 | 3,847 | 432 | 63,501 | 27 | 25 | 41 | 91,041 | 2 | 1/1/0 | 8 | 2 | 0 | 365 |
| Total / max peak | 75,398,653 | 73,211,392 | 2,187,261 | 475,671 | 167,819 | 265,073 | 1,005 | 886 | ≥1,387 | 4,032,906 | 30 | 71/8/1 | 125 | 11 | 0 | — |

About **97.1%** of reported input was cached. That describes this sample, not the value of any individual edit or tool call. There were 40 result payloads over 20,000 bytes in 12 sessions; size alone did not make any of them wasteful.

## Recurring findings

| ID | Affected category and frequency | Operations attributable | Measured cost and confidence |
|---|---|---|---|
| **R1 — Clipped evidence recovered by a second call** | Documentation and tool maintenance: **2/25 retrieval sessions (8%)**; **2/12 (17%)** with a result over 20 KB | Two confirmed recovery commands; probably preventable with a smaller initial selection. Neither recovery was unnecessary *after* clipping. | **25,680 delivered bytes** across the two identifiable recovery results, not all redundant bytes. Both commands report sub-millisecond durations; no useful wall-time estimate. One single-purpose recovery call occupied a separate model/tool dispatch; the other shared a batch with new reads. Net extra inferences and token cost unknown. High confidence in clipping and recovery; medium in preventability. |
| **R2 — Visible material delivered again inside a useful read** | Documentation and skill/tooling work: **2/25 retrieval sessions (8%)** | Two probably overbroad later reads, zero entire calls classified as redundant. | **9,110 bytes** of matching lines in later delivered text. The two entire commands report **0.082 s** combined; no isolated time for the overlapping portions. No entire model interaction attributable. High confidence in duplicate text, medium in necessity. |
| **V1 — Verification launched in the wrong Python environment** | Policy/toolchain and profiler changes: **2/6 sessions with identifiable Python verification (33%)**, **2/25 overall (8%)** | Three probably avoidable full verification launches; all three confirmed import/setup failures, not regression checks that exercised the intended paths. | **1.54 recorded command-seconds**, **≥9,787 delivered bytes** (two identifiable failure blocks; attribution for the first mixed batch is unknown). Two failed launches occupied standalone tool dispatches; one shared a batch. Net additional model cycles and provider-token cost unknown. High confidence in failure mode, medium in avoidability. |

**R1 — The batch clipped useful evidence, not just noise.** In C21, outer call 4 put two large document ranges and a diff/search into one result. The 40,153-byte result contained a truncation marker. The next call was a standalone read of a narrower range of the same document (25,417 bytes for that command), with no edit between reads. In C24, outer call 46 batched two searches with a separate report generator. Its 40,153-byte result had truncation markers, and the two relevant search matches were absent from the delivered text even though present in the client event. Outer call 47 repeated that exact search and delivered both matches (263 bytes), beside new source reads. The same command text was **not** redundant. The supported cause is packing large results together without preserving a small, decision-critical result. The exact source of the cap and whether all initial content was needed are not established independently.

> **C24, sanitized:** `[broad search + targeted search + report generation] → clipped result; targeted matches absent → repeat targeted search + read candidate bodies → two matches delivered`.

**R2 — Preserve the useful new evidence; omit the old range.** In C19, records 600 → 613, a follow-up read included a source range already delivered by the prior read. The new listing/search and other output could still contribute; 2,821 bytes of matching lines were carried again. In C21, records 45 → 85, an initial successful slice already covered part of a later document/source read, with no intervening edit or compaction. The later call included different ranges and a diff, so only 6,289 matching line bytes were counted. These are bytes of later lines whose normalized text matched prior delivered text (ignoring line numbering and trailing whitespace), not reconstructed token counts. Current guidance already calls for bounded reads and reuse. The remaining hypothesis is that bundling an old range with new evidence is easier than tracking the last range read, especially after a clipped bundle.

> **C21, sanitized:** `read [document/range A] → visible evidence → read [overlap with A + new range] and inspect diff`.

**V1 — Changing Python versions did not establish dependency readiness.** In C05, records 97 → 111 → 116/120, the first suite could not import `tomllib`. A version lookup selected another interpreter, but the next suite failed to import a required package. A subsequent environment ran the suite to completion. In C16, records 292 → 299 → 309, the default interpreter could not import `tiktoken`; a separate runtime check found an interpreter that could import it, and verification then passed. The latter session reran verification after another edit, which was justified. The traces locate the failure in interpreter/dependency selection. They do not prove a shared live profile defect or that a working environment was documented in every repository at the time.

> **C05, sanitized:** `default Python → stdlib import fails; newer Python → package import fails; dependency-ready environment → same suite passes`.

### What the evidence did not support

- **Repeated final verification:** Most same-turn repeats with comparable scope followed actual edits (C04, C05, C16, C24). One C04 whitespace check repeated without a visible edit (records 353 → 373); intervening test/runtime probes and unlogged state leave necessity uncertain. No recurring finding for needless full suites. A focused pass did not substitute for final-state checks.
- **Broad filesystem lookup:** C11 recorded a 20.53-second home-scoped lookup with 130 permission diagnostics in 145 client-output lines after narrower lookups. This is a strong single candidate, but not a recurring finding: I could not establish that the other long lookup, in C12, had comparable scope or a demonstrated narrower substitute. C11’s client stdout was not isolated in delivered blocks.
- **Git and command failures:** C09 accounted for 20 of 30 identical-read candidates, primarily `git status` across different user turns and worktree states. C25 had failed staging before later success under different execution conditions. Neither supports suppressing fresh status or authorization checks. Exit 1 from a comparison or a no-match search is not a defective command.
- **Planning, implementation scope, and completion:** No sufficiently supported recurring finding for repeated planning, unrelated refactors, unrequested documentation, or work after acceptance. User follow-ups changed the evidence or the request in several long threads. Task-level acceptance and hidden reasoning are not reliably observable. No compaction was observed in this cohort, so it cannot explain these findings or substantiate a rediscovery pattern.

## Previously corrected findings and current applicability

- **RTK rewrites:** Historical traces include RTK wrappers; the managed hook/adapter retirement is already recorded in `4cb08c6`. The four current profile hook/settings files showed no RTK match in the read-only check. Do not reinstate global rewriting or attribute the clipping findings to a current RTK hook. The post-retirement recurrence rate is unknown.
- **Evidence workflow and startup footprint:** `82d3442` removed Evidence Engine. Existing policy now favors direct bounded lookup, adaptive navigation, and state-aware verification. Earlier startup probes already motivated deferring the skills catalog and making general procedures opt-in, documented in [toolchain notes](ai/TOOLCHAIN.md#measured-overhead-and-the-resulting-defaults). The installed personal global policies matched the repository copies on inspection. None of this audit supports another mandatory planning or evidence layer.
- **Runtime discipline:** Current policy already says to treat a wrong runtime as an environment problem rather than edit code to suit it. V1 supports making the *actual test invocation* easier to find, not adding another global instruction to use the right runtime. No selected root supplies a controlled before/after comparison under the current policy.

## Prioritized optimization candidates

1. **Make the existing bounded-retrieval example show how to keep decisive results visible.** R1 and R2 show why: two recoveries, 25,680 bytes of recovery delivery, and 9,110 measured repeated bytes in two later calls. Amend an existing navigation/output example rather than add an instruction layer: project identifiers or small search results before aggregating, then read only missing ranges; keep an exact local artifact for intrinsically large evidence. Cause: historical batch shape and output limits, with range reuse a secondary hypothesis. **Expected benefit (hypothesis):** fewer clipped recoveries and repeated bytes in documentation/tooling work. **Risk:** a projection could remove validation, error details, warnings, or lines needed for a complete review. Validate on naturally occurring tasks with the same evidence obligations; track clipped-then-retrieved operations and repeated delivered bytes, and independently check caller coverage, exact diffs and final verification. Reject if evidence is missed, follow-up calls grow, or the existing guidance already prevents recurrence under the current configuration.
2. **Document the already-supported Python verification command next to the suite.** V1 affected two of six observable Python verification sessions, with three import-failure launches. For each repo where this recurs, verify the existing supported interpreter and dependencies and replace an ambiguous verification example with that invocation. If more than one environment legitimately qualifies, use a targeted import check only after ambiguity or a failure; do not add a universal preflight, install packages, or replace the suite. Cause: interpreter selection without package-readiness evidence; documentation discoverability remains a hypothesis. **Expected benefit (hypothesis):** fewer suite launches that cannot import the subject under test, not fewer final tests. **Risk:** a stale machine-specific path or a preflight that silently selects a different test environment. Validate first-attempt suite startup and identical final suite scope on comparable future work; reject if the invocation is not portable in the stated setup, if import failures do not recur, or if the focused diagnostic replaces required verification.

## Limitations and next experiment

This is a retrospective, heterogeneous, single-client sample; cohort frequencies are not population rates. Resumed threads span idle gaps, newer and older traces expose different command data, and a parent tool can execute subprocesses not represented as separate command records. There is no complete failure or retry ledger, permission coverage, test-obligation ledger, or confirmed user-acceptance label. No operation-level provider token savings, active session time, or Claude usage is defensibly available. Sanitized excerpts summarize local event sequences; they do not include raw prompts, output text, private paths, or IDs.

**Next experiment:** Do not change the toolchain yet. Review the next naturally occurring post-retirement documentation/toolchain sessions with the same denominators, first checking whether R1 recurs on the current profile. If it does, trial only the bounded-retrieval example and repeat the review on comparable tasks. Track clipping recovery, duplicate bytes, total tool calls and required-check coverage together; a drop in bytes alone does not justify keeping the change. If Claude transcripts become available locally, sample them separately before drawing cross-client conclusions.

## Current-configuration validation — 2026-11-28

**Insufficient post-change evidence.** No locally available engineering session qualified for the current cohort. The historical findings still describe the recorded incidents; this check neither reproduces them nor shows that they stopped recurring. No optimization or managed configuration diff is justified.

### Installed baseline

The installed profiles are a mixed baseline, not a complete deployment of `4cb08c6`. The table describes the files and executables available locally, not what a running client necessarily loaded.

| Component | Installed state and relevance |
|---|---|
| Global policies | Both Codex `AGENTS.md` files match [the Codex template](ai/codex/__AGENTS.md) (SHA-256 prefix `e8a0f74edf6d`); both Claude `CLAUDE.md` files match [the Claude template](ai/claude/__AGENTS.md) (`67610610d97f`). Evidence Engine was removed from the workflow in `82d3442`; no managed executable or saved hook reference was found. The policies now call for native output selection, exact decision evidence and private capture for later recovery (R1), bounded reads and reuse (R2), and fixing the verification environment without weakening final checks (V1). |
| Shared navigation skill | All four installed `skills/navigation-retrieval/SKILL.md` files have the same digest prefix, `6b95751ad1b7` (modified 15:05:46 UTC). Unlike [the repository copy](ai/skills/navigation-retrieval/SKILL.md), they still recommend explicit RTK use. They already cover source-side filtering, captured logs, known ranges, valid-evidence reuse, and checking the final relevant state; they do not show how to keep a small decisive result visible in a clipped multi-command batch. The saved policy and skill are not equivalent to an entirely RTK-free workflow. |
| Runtime and verification | Both saved Codex command PATHs start with `~/.local/bin`. In the inspection shell, `python` and `python3` route to managed Homebrew Python **3.13.18**; `tomllib` imports and `tiktoken` **0.14.0** is installed. That interpreter does not have `pytest`; a local import probe is not a failed engineering-session verification attempt. The repo [documents the managed Python and smoke invocation](README.md); [agent-feedback documents its own unittest command](ai/agent-feedback/README.md). Those are repository-specific, not a promise about another repository's environment. |
| Telemetry | Installed `token-profiler` **1.4.0** (SHA-256 prefix `b9466e4d0d70`) is an older build than the byte-different repository copy: it handles modern Codex usage records and still has an optional `rtk gain` estimate, not provider accounting. Installed `agent-feedback` **0.1.0** runs in its uv Python 3.13 environment; its advice still mentions RTK. Its scan supplies leads, not proof of delivered-byte overlap or full coverage of programmatic batches. |
| Client integrations | Codex CLI **0.172.0** and Claude Code **2.1.332** are installed. The two saved Codex hook files and two Claude settings files contain no managed RTK rewrite; they still register read hints, idle-checkpoint hooks and dotfiles-scoped feedback metadata hooks. Saved compact prompts match the repo; Ponytail is enabled, managed Superpowers is disabled, and the automatic Codex skills catalog is off. The work settings did not show an enabled DLM entry; personal settings explicitly disable it. The sourced shell config and read-hint helper still contain old RTK-related code; the helper recognizes RTK prefixes but does not rewrite commands. |

`bash ai/smoke-test.sh --strict` reported **74 passes, 0 warnings, 11 failures** (exit 1). The failures were the sourced shell copy, the read-hint helper, navigation and UI skill drift in all four profiles, and personal Codex's Markdown-to-HTML skill drift. The RTK hook-absence and policy checks passed in all four profiles. The smoke test checks saved files and CLI availability, not live hook execution or MCP service behavior. Separately, `python -m unittest ai.test_command_output ai.test_llm` passed all **68 tests** with the managed Python; that does not clear the installed-profile drift.

### Cohort and recurrence

I used **16:06:42 UTC on Nov 28** as the earliest plausible start of the observed mixed baseline: that is the last modification time of the saved policies and hook/settings files, after the RTK retirement commit at 16:00:25 UTC and Evidence Engine removal at 15:01:06 UTC. A file timestamp does not prove that a client reloaded it. A qualifying root would need to be a naturally occurring engineering session with evidence that the relevant configuration was loaded; a resumed pre-change thread would not qualify on timestamp alone.

I used the installed profiler's session listings for both clients and profiles, including Codex archives, and `agent-feedback scan --since 2026-11-28T16:06:42+00:00` (zero transcripts). As a cross-check, the fixed Codex roots contained 397 personal active files and 2 archives, and 223 work active files and 7 archives. None was modified even as late as the retirement commit. The newest personal file was last written at 07:53:46 UTC; the newest work file was last written on Nov 12. No candidate reached the first-user-turn or configuration review, so there was no way to select 10–20 comparable roots. The historical 25 sessions were not reused as current observations. No synthetic task or model-backed replay was started.

| Finding | Historical result (unchanged) | Current eligible denominator and attributable cost |
|---|---|---|
| R1 — clipped retrieval | 2/25 retrieval sessions; 2/12 with a result over 20 KB; two necessary recovery reads delivered 25,680 bytes. The original batch shape, not the recovery, was the candidate for improvement. | **0** eligible retrieval sessions and **0** eligible clipped-batch sessions. No decision-critical omission, recovery call, delivered-byte cost or consequence could be assessed. |
| R2 — overlapping reads | 2/25 retrieval sessions; 9,110 repeated bytes within useful later reads. | **0** eligible sessions with comparable visible ranges. No redundant lines or bytes can be attributed; edits, compaction, changed questions, enclosing context and clipped earlier results were not assessable in a current trace. |
| V1 — verification environment | 2/6 Python verification sessions; three launches failed before intended tests ran, taking 1.54 recorded command-seconds and delivering at least 9,787 bytes. | **0** eligible Python verification sessions. Startup-failure count, command time, delivery bytes and first-attempt suite success are unmeasured, not zero-cost findings. The installed runtime probe and smoke results are separate from session outcomes. |

**High-consumption sessions.** The earlier six-session concentration (about 81.6% of input) has no current comparator. With no eligible turns, there is no defensible split among initial instructions, repository discovery, implementation, verification, user follow-ups, repeated delivery, retries or context retained from completed subtasks. Session input is not a waste measure, and delivered bytes cannot establish operation-level provider-token costs.

**Claude coverage is a separate gap.** Neither Claude project directory contained local JSONL transcripts. A read-only query of the existing feedback store confirmed six earlier `session.ended` records from six session identifiers, none at or after the cutoff. End records cannot supply task classification, tool sequences or usage, and the cause of the missing transcripts remains unknown.

### Decision and criteria for revisiting it

Defer both historical candidates: do not amend the navigation example or the verification documentation on this evidence. The installed drift is a baseline finding, not a recurrence or a warrant to change live configuration. There is no proposed diff and nothing to roll back.

Revisit only when naturally occurring comparable sessions are available, tracking the configuration actually loaded. If R1 or R2 recurs, review one existing navigation example that keeps independently useful batch results bounded, preserves decision-critical evidence, reads only missing ranges when sufficient, and recovers from captured output. Compare recovery calls and repeated delivered bytes without dropping caller coverage, diagnostics or final checks. If V1 recurs instead, review one repository-specific invocation already supported by that repository, then compare first-attempt startup and unchanged suite coverage. Reject or revert that one change if it drops evidence or checks, adds follow-up work, or shows no improvement on comparable tasks.
