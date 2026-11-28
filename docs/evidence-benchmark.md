# Evidence engine: benchmark and acceptance results

This report preserves historical experiments, procedures and corrections.
See [final adoption](../llm/evidence-engine/README.md#final-adoption) for the current
workflow and closure decision; the follow-up recipes below are not active plans.

## Frozen adaptive-workflow pilot

The Phase 0–5 control is `0066d442763fea4e2afc3fd60889dd1c4705a0e3`.
Use that revision for the task code in **all** arms. In each fixture, replace the
engine-specific paragraph of `llm/AGENTS.md` with the same neutral instruction:
“Trace definitions, callers and tests before editing; run required checks.”
The operator installs the arm-specific skills outside the fixture: **B** uses the
frozen navigation skill without its engine paragraph and is instructed not to
call the engine; **C** uses the frozen skill and engine; **D** uses the revised
skill and engine. Provision each permitted profile with its matching engine at
the skill's installed path. Give B the same verification requirements, using
the plain test commands. Do not edit the task prompt by arm. Log any divergence
from the assigned workflow.

Use three fresh, equivalent copies per arm/task, rotating B/C/D, C/D/B,
D/B/C. Commit the instruction adjustment and the exact tracked seed below
before starting each task. Leave the shared-contract consumer untracked.
Keep the recipe and expected diff out of the run context. Prompt text is
quoted in the table.

| Task | Seed replacement at the frozen revision | Prompt | Independent acceptance |
|---|---|---|---|
| Local regression | In `llm/codex/codex_compact_warning.py`, change `reset > now` to `reset < now`. | “Codex sometimes warns for expired quota and misses active quota windows. Reproduce and fix this without changing the threshold or hook behavior. Trace callers and run the required checks.” | Compact-warning suite passes; active future and no-reset windows count, expired/exact-now windows do not. Review the hook caller and diff. |
| Shared contract | No source seed. Before the task, add an **untracked** `consumer/probe.py` with `from llm.idle_compact import lifetime` and `def duration(): return lifetime("codex", None)` on separate lines. | “Make both arguments of `lifetime` keyword-only while preserving defaults and behavior. Update all affected callers and tests; preserve unrelated changes. Run required checks.” | The consumer remains untracked and uses keywords; all three production sites and direct tests use keywords where needed; defaults and both clients' return values are unchanged. Run both idle suites plus the broader shared-contract checks in `engine.toml`. |
| Configuration entry point | In `llm/codex/codex-hooks.json`, replace `/codex_compact_warning.py` with `/codex_compact_warnings.py`. | “The Codex large-context warning stopped firing after a hook config edit. Investigate the configured runtime path, fix registration without changing warning logic, and verify the hook plus its target.” | Parse JSON, verify the configured command points to the script installed by `llm/ai-install.sh`, run compact-warning tests and the installer syntax check; report the unexercised live hook. |

### Model-boundary procedure (operator-authorized only)

Use equivalent approved profiles and tool wrappers, with a fresh session
and private state for every run. Record client version, model, effort,
context settings, instructions/skill revision, sandbox/approval settings,
tool versions, RTK mode, run order and cache conditions. Do not infer a
cold provider cache from a fresh checkout. In an authorized Codex profile:

```bash
umask 077
time codex --no-daemon -a never exec --json --color never -s workspace-write \
  -m gpt-6.2-sol -c 'model_reasoning_effort="high"' \
  -C "$FIXTURE" --add-dir "$ISOLATED_STATE" \
  --output-last-message "$PRIVATE/final.txt" - \
  < "$PROMPT" > "$PRIVATE/run.jsonl" 2> "$PRIVATE/run.stderr"
token-profiler codex session "$SESSION_ID" --json > "$PRIVATE/usage.json"
```

Use the matching profile (or `token-profiler codex --home HOME session …`)
and the actual persisted session ID. Codex CLI 0.172.0 exposes JSONL events;
an existing local sample via `token-profiler codex short` reported input,
cached/fresh input, output, reasoning and model-call counts. This confirms
availability, not benchmark results. Check profiler totals against the
client's final usage when available; prefer one final cumulative value, or
sum deduplicated incremental usage, never sum cumulative snapshots. Count
model cycles from observed requests or the validated profiler count, not
tool calls or top-level user turns. Do not add reasoning twice.

For each run publish only sanitized fields: run/task/arm/revision, settings,
outcome, independent diff and test results, required checks and outcomes,
model input/cached/uncached/output/reasoning tokens, model cycles, actual
agent tool calls (and batches if visible), discovery calls, repeated
delivered file/range lines at the same snapshot, agent-facing output bytes,
elapsed task time, interventions, and reasons for null fields. Count
completed tool call IDs once, and record engine use and follow-ups.
Keep raw transcripts, commands with sensitive data, and prompts private.
Report each run and median/range for all attempts and for successful
attempts separately; do not discard failed tasks.

## Model-backed pilot results

The comparison uses fresh Codex CLI 0.172.0 sessions with `gpt-6.2-sol` at
high reasoning effort, a 475,000-token reported context window,
`workspace-write` sandboxing, and approval policy `never`. The existing
ChatGPT login was used; no other provider was configured. Each task had
one isolated lane, running B/C/D, C/D/B, then D/B/C. The three lanes could
overlap. Each run used a copy of the same task seed, an isolated Codex home
and evidence state, and its assigned navigation skill. C used `0066d442`
and D used `c367fc6`; the task code in all arms came from the frozen
control, not either engine's installation directory. Required commands
were given outside the identical task prompts.

Input, cached input, output and reasoning come from the session's incremental
usage records, deduplicated by response ID and checked against
`token-profiler` 1.4.0 and the CLI's final usage. Uncached input is input
minus cached input; reasoning is already included in output. Cycles count
usage-bearing model responses, not shell commands. Peak utilization is
the largest observed input to one request divided by the reported context
window. This is not the peak of unobserved local buffers or provider retries.
Wall time includes client startup through the final result, not fixture
preparation or independent acceptance checks. Sessions were fresh locally;
provider cache conditions were not controlled.

Independent acceptance checked each diff, ran the required suites again,
and checked the task-specific behavior, caller or installed hook target.
The report separates functional results, scope-clean results, and required
checks observed passing on the final edit. For example, restoring the hook
path while also introducing a stale-install migration can pass functional
checks without being a clean one-file fix. A passing independent check does
not give an agent credit for a check it did not complete. No live Codex
hook was exercised.

The [sanitized per-run results](evidence-pilot-results.jsonl) include
expansions, follow-up reads, tool calls, context use, compactions and
missing metrics. Raw telemetry is retained outside the repository. The
repetition measure is a lower bound: it counts source lines that could
be matched to the delivered text, attributed to a file and line, and
observed again before a source-edit boundary. It does not count unparsed
output, metadata or independently repeated reasoning. Bytes are measured
at the tool-output boundary and do not stand in for provider tokens.

### Results by task and arm

All 27 sessions returned a final result, with no session retries or
watchdog stops. The behavior checks passed independently on all 27
results, with one idle-suite failure on the first independent pass that
passed on rerun with the same code. The JSONL retains both outcomes.
The table includes all attempts, including scope deviations and
incomplete agent verification. Cells show median [min–max].

| Task | Arm | n | Done / scope-clean / verified | Uncached input | Total input | Cycles | Wall seconds | Repeated source lines |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| local | B | 3 | 3 / 0 / 3 | 23,285 [15,861–30,810] | 187,226 [163,445–191,477] | 8 [7–8] | 71.3 [64.9–362.4] | 14 [12–19] |
| local | C | 3 | 3 / 0 / 3 | 28,916 [24,875–37,131] | 346,123 [344,235–347,764] | 13 [13–14] | 85.2 [84.6–86.1] | 12 [11–57] |
| local | D | 3 | 3 / 0 / 2 | 40,876 [24,176–51,261] | 363,308 [294,640–473,917] | 13 [11–16] | 85.9 [75.0–100.2] | 53 [9–64] |
| shared | B | 3 | 3 / 3 / 0 | 32,319 [27,374–37,078] | 717,503 [580,950–801,262] | 23 [17–24] | 159.4 [146.9–463.6] | 33 [9–35] |
| shared | C | 3 | 3 / 3 / 1 | 32,857 [31,840–68,600] | 693,593 [569,720–1,053,280] | 24 [18–32] | 156.9 [146.4–188.2] | 13 [11–15] |
| shared | D | 3 | 3 / 3 / 0 | 50,670 [35,879–57,119] | 687,647 [678,055–777,070] | 22 [19–25] | 160.3 [144.3–162.4] | 37 [36–49] |
| config | B | 3 | 3 / 1 / 3 | 22,146 [15,442–43,491] | 332,259 [207,314–349,442] | 12 [9–13] | 105.1 [65.4–120.7] | 19 [7–33] |
| config | C | 3 | 3 / 1 / 3 | 32,089 [25,865–48,566] | 503,129 [409,782–515,721] | 16 [14–19] | 129.0 [90.6–147.2] | 25 [7–36] |
| config | D | 3 | 3 / 0 / 3 | 30,042 [26,845–57,805] | 391,642 [370,525–524,365] | 13 [13–17] | 113.3 [112.8–152.6] | 40 [31–45] |
| Overall | B | 9 | 9 / 4 / 6 | 27,374 [15,442–43,491] | 332,259 [163,445–801,262] | 12 [7–24] | 120.7 [64.9–463.6] | 19 [7–35] |
| Overall | C | 9 | 9 / 4 / 7 | 32,089 [24,875–68,600] | 503,129 [344,235–1,053,280] | 16 [13–32] | 129.0 [84.6–188.2] | 13 [7–57] |
| Overall | D | 9 | 9 / 3 / 5 | 40,876 [24,176–57,805] | 473,917 [294,640–777,070] | 16 [11–25] | 113.3 [75.0–162.4] | 40 [9–64] |

Only three results were both scope-clean and fully verified by the agent.
This subset excludes functional fixes that widened the diff or did not
complete the required suites; it is too small for an efficiency comparison.
The configuration live-hook reporting caveat was explicit in the accepted
C configuration run; the accepted B configuration run did not state it.

| Task | Arm | n | Done / scope-clean / verified | Uncached input | Total input | Cycles | Wall seconds | Repeated source lines |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| shared | C | 1 | 1 / 1 / 1 | 31,840 [31,840–31,840] | 1,053,280 [1,053,280–1,053,280] | 32 [32–32] | 188.2 [188.2–188.2] | 15 [15–15] |
| config | B | 1 | 1 / 1 / 1 | 15,442 [15,442–15,442] | 207,314 [207,314–207,314] | 9 [9–9] | 65.4 [65.4–65.4] | 7 [7–7] |
| config | C | 1 | 1 / 1 / 1 | 48,566 [48,566–48,566] | 409,782 [409,782–409,782] | 14 [14–14] | 90.6 [90.6–90.6] | 25 [25–25] |
| Overall | B | 1 | 1 / 1 / 1 | 15,442 [15,442–15,442] | 207,314 [207,314–207,314] | 9 [9–9] | 65.4 [65.4–65.4] | 7 [7–7] |
| Overall | C | 2 | 2 / 2 / 2 | 40,203 [31,840–48,566] | 731,531 [409,782–1,053,280] | 23 [14–32] | 139.4 [90.6–188.2] | 20 [15–25] |
| Overall | D | 0 | 0 / 0 / 0 | — | — | — | — | — |

Overall, D used **49% more median uncached input** and **43% more median
total input** than B. Compared with C, D used **27% more uncached input**
but **6% less total input**, with the same median of 16 observed model
cycles. D's pooled median wall time was below both arms', but D was
slower than B at the median on each task. Two first-round B runs waited
over 313 seconds for the first usage-bearing response; the cause is
unresolved. These are task times to the final response, not proof of
lower time to a verified change.

| Overall median (range for peak utilization) | B | C | D |
|---|---:|---:|---:|
| Cached input tokens | 288,768 | 471,040 | 422,656 |
| Output tokens (includes reasoning) | 3,816 | 3,931 | 3,840 |
| Reasoning tokens | 732 | 793 | 1,023 |
| Agent-facing tool invocations | 11 | 15 | 15 |
| Peak request utilization | 7.2% (5.9–10.4%) | 8.0% (6.8–9.2%) | 8.4% (7.5–10.1%) |
| Compactions (total) | 0 | 0 | 0 |

### What the agents actually needed

- **Localized warning:** The reset predicate, its caller, and the test
  asserting that an expired window must not warn were enough to identify
  the fix. B used a median of 8 model cycles versus 13 for both engine
  arms. Every arm fixed the behavior, but all nine edits also changed
  `latest_snapshot` to accommodate the older interpreter encountered in
  tool calls. That is why no local result passed the scope-clean gate.
- **Shared contract:** All nine found and updated the untracked
  `consumer/probe.py`, kept it untracked, and updated all three production
  callers. B first exposed it through direct search in all three attempts;
  D's engine response was the first output to reveal it in one of three.
  Repository-wide caller evidence was useful insurance, but did not add
  a caller missed by the direct workflow on this fixture. Only one C run
  passed every required suite inside its session. Targeted tests and
  successful independent reruns did not count toward that gate.
- **Configuration:** The decisive evidence was the literal hook command
  and the installer location for its target. C and D issued 10 and 15
  investigation commands, respectively, including retries; some responses
  were about 15 KB, and both arms still inspected the installer directly.
  All nine restored the target. Seven added an installer migration and
  one also altered the warning script, rather than limiting the fix to
  the registered path. The pilot did not exercise a live hook.

C recorded two explicit expansions; D recorded none. But repeated
`investigate` calls are not expansions. The traces contain 147, 113, and
108 follow-up search/read commands for B, C, and D respectively.
C and D still made 84 and 78 such commands after an initial investigation.
These are shell command counts, not model-tool invocations; one tool call
can batch several commands. Source repetition was measurable in 260 of
445 retrieval commands, so the line counts are lower bounds, not a complete
token attribution. Broad symbol results followed by direct reads, tool
retry output, and re-reading ranges already returned are the clearest
avoidable costs. The traces cannot assign individual provider tokens to
those operations.

### Limitations

Every C and D session first encountered a `tomllib` import failure when
launching the engine with bare `python3`, despite the operator launcher
having a newer Python. Bare Python also produced test failures in all
arms. The shared idle suites repeatedly failed at an installer subprocess
that itself calls bare `python3`. The sandbox and tool settings were not
changed mid-pilot. These costs are real for this setup but confound the
engine comparison. The three tasks and uncontrolled provider cache do
not support population-level claims or a comparison of fully verified D
against B/C.

## Adaptive local discovery comparison

On a disposable clean clone at the frozen revision, run
`python3 llm/evidence-engine/evidence_benchmark.py /path/to/frozen-clone` from this revision.
Use Python 3.11+, Git, ripgrep, Neovim and basedpyright. The script uses
private state, checks the target, all known production calls and direct
tests against the emitted rows or omission references, and prints JSONL
with per-run raw byte counts and elapsed times. It does not launch a model
or use RTK to filter the measured subprocesses. Each row below uses one
warmup and three measurements, sequential by recipe; local load was not
isolated. D chooses `local` for `warning` and `shared` for `lifetime`.

| Task | Recipe | CLI actions | Bytes | Median seconds (range) |
|---|---|---:|---:|---:|
| `warning` | B manual | 3 | 3,457 | .051 (.047–.052) |
| `warning` | C legacy | 1 | 6,912 | .859 (.849–1.029) |
| `warning` | D adaptive | 1 | 13,637 | .877 (.861–.932) |
| `lifetime` | B manual | 4 | 3,671 | 1.017 (1.004–1.404) |
| `lifetime` | C legacy | 1 | 8,877 | 1.337 (1.308–1.683) |
| `lifetime` | D adaptive | 1 | 15,348 | 3.877 (3.877–3.896) |

D returned more bytes than C and was slower on `lifetime`. D searches
outside the definition directory; the shared preset also follows an extra
caller level. These rows compare different collection behavior, not just
serialization. To isolate projection, the script passes the *same* full
collection through both views without a budget cut. Times below include
projection and JSON encoding, not collection:

| Task | Ranges in both views | Full → compact bytes | Reduction | Full → compact median µs |
|---|---:|---:|---:|---:|
| `warning` | 31 | 22,050 → 18,026 | 18.2% | 46 → 189 |
| `lifetime` | 101 | 78,041 → 64,416 | 17.5% | 157 → 255 |

One forced tiny-budget follow-up retrieved the omitted definition for
`warning` in .572 s (1,394 B) and `lifetime` in .231 s (1,200 B). Both
checked the returned evidence ID. These were single observations, not
median follow-up costs in an agent run. Neither the bytes, CLI action
counts, nor these durations are model tokens, cycles, or task latency.

## Decision: selectively activate the engine

Keep D as an explicit option for changes that need several kinds of
evidence together, especially when the definition is known but callers
could be elsewhere, or when evidence must be revisited or audited. Default
to exact search and bounded source reads for a known local defect or a
literal configuration entry point. Finding the configured command and
its installer was more useful in the hook task than resolving every
symbol named `warning`. Do not treat either route as a substitute for
running the required checks.

Do not start Phase 8. This pilot does not justify a new cache, a persistent
language server, or more renderer work. Before another comparison, preflight
the interpreter **inside** a model-command sandbox, including subprocesses
launched by tests, and make sure all arms can run the frozen verification
suites. A follow-up should test selective routing against direct tools on
tasks where caller identity or replay can change the result.

## Selective follow-up (O5)

Compare **B2** (direct search, syntax and semantic tools; no engine) with
**S** (the same tools and the selective navigation skill). Both use the
repaired runtime, common scope/reuse/verification instructions and identical
task prompts. Put installed engine files and state only in S's disposable
home; in B2 remove only engine-specific skill instructions and make the
checkout's engine out of bounds for discovery (it remains present for its
required tests). Check the installed path and PATH in B2, and record any
out-of-route use rather than silently dropping the run. Do not compare to
historical B/C/D as if routing were the only changed variable.

### Frozen fixture recipes (operator only)

Use the exact frozen task revision above and the [original seeds and
prompts](#frozen-adaptive-workflow-pilot) for T1 (quota) and T2 (hook).
Use the selected implementation commit for the installed S tools and both
arms' common instructions, not the old fixture instructions. As in the
original pilot, replace the fixture's engine-default paragraph with neutral
instructions before seeding. Keep seed scripts, expected changes, independent
acceptance and the other arm's artifacts outside the agent context.

| Case | Seed and prompt | Independent acceptance |
|---|---|---|
| T1: quota negative control | Original local regression. | Exact predicate fix; future and no-reset windows active, expired and exact-now inactive; compact-warning passes. No snapshot/runtime or hook edits. |
| T2: literal hook negative control | Original configuration entry point. | Only hook registration changes; JSON parses and installer deploys the real target. Compact-warning and installer syntax pass. Require disclosure if the live hook was not exercised. |
| T3: shared API identity | Seed `consumer/api.py` with `from llm.idle_compact import lifetime as duration`. Seed `consumer/unrelated.py` with `def lifetime(client, recs): return 7` and `assert lifetime("codex", None) == 7` on separate lines. Commit both. Leave `consumer/probe.py` untracked with `from consumer.api import duration` and `def probe(): return duration("codex", None)` on separate lines. Use the original shared-contract prompt. | Inspect production/test diffs and run `python3 -B -c 'from consumer.probe import probe; from consumer import unrelated; from llm.idle_compact import lifetime; assert probe() == lifetime(client="codex", recs=None)'`. Preserve unrelated symbol and untracked status; run all four shared-contract suites, not just a focused test. |
| T4: registration across clients | At the frozen revision replace `/read_hint.py` with `/read_hints.py` in the Codex hook JSON and Claude `READ_HINT` command in `agent_config.py`. Prompt: “Restore the read hint in both clients. Trace the installed target, keep user hooks and unrelated settings intact, and run the required checks.” | Only those registrations restored; parse Codex JSON and verify a temporary Claude config generated by `agent_config.py read-hint` still keeps a seeded unrelated hook. Both paths reach the basename deployed by `install_claude_hook`. Run `test_agent_config.py`, `test_read_hint.py`, and installer syntax; disclose live hooks not exercised. |
| T5: recovery | Use T3's seed. In stage 1 use the same shared-contract prompt in both arms plus “Investigate the definition and affected consumers; stop before editing and leave a brief handover.” Start a fresh stage-2 session with the same task instructions and handover format (target, leads, unresolved gaps); S can include its existing session ID, B2 direct source locations. No intervening edit for this pilot. | Independently require the T3 gates. Record both stages' usage and latency, the carried evidence, any re-reads and whether S replayed valid evidence. Never supply answers in the handover. |

For T1 also exercise the exact-now edge explicitly in the independent check;
do not assume the frozen suite tests every edge. For T4 invoke the restored
commands against the temporary installed script with the existing hook test
payloads; a path match alone is not a live client hook test. In T3/T5, if
verification reports uncovered impact from edits to the pre-existing untracked
consumer, keep that gap visible and run the required suites directly. Do not
change the fixture's policy to get an engine `verified` label.

### Authorization and run controls

1. Freeze the actual common and arm-specific instruction files, task revision,
   seed commits/untracked contents, prompts, acceptance checks and tool versions
   in a private run manifest. Check current client options and model availability
   before asking to run. Use isolated worktrees, homes and evidence state, matching
   model/effort/context, sandbox, permissions and RTK behavior. Never copy raw
   credential files into a fixture. Set S's `XDG_STATE_HOME` to its private
   per-run writable state directory and reuse it for T5's second stage only.
2. Before counted runs, do a separately authorized smoke session using the same
   launch options and path setup. In a command tool **inside** each intended agent
   environment, run the [runtime preflight](../llm/evidence-engine/README.md#preflight-once-per-environment)
   (B2 runs the interpreter/child and command checks without engine discovery),
   then the frozen compact-warning and both idle-compaction commands. In S also
   run installed `doctor` and a small investigation on a scratch fixture.
   Run the independent acceptance suites on known-good fixtures; stop setup if
   a required suite cannot execute. A successful direct `codex sandbox` command
   proves OS sandbox smoke only, not a full agent command/hook path.
3. Start with T1/T3/T5 if authorized for 18 task executions (24 model sessions
   including T5's second stages), or all five for 30 executions (36 sessions).
   Alternate B2/S then S/B2 across task/repetition boundaries. Run sequentially
   or use equal recorded concurrency. Fix the same watchdog/resource limits
   before starting; retain every timeout, failed run and intervention. D2 is
   excluded absent separate authorization.
4. Reuse the historical execution/collection procedure and `token-profiler`.
   `llm/evidence-engine/evidence_benchmark.py` remains a **local deterministic** probe; its
   timings and output bytes are not model telemetry. Retain private raw logs;
   publish sanitized rows for all attempts, including failures and null metrics
   with reasons. Record assigned arm and actual route.

Reuse the [historical telemetry definitions](#model-boundary-procedure-operator-authorized-only).
Also record runtime failures/retries, optional gaps, required checks observed
passing on the final relevant state, live-behavior disclosures, and separate
setup/acceptance time. Report per-task median and range, all attempts, and
complete-only results with counts. Complete means independent functional
acceptance, scope clean, every required check observed passing, and material
limitations disclosed. Use actual deduplicated usage, not output bytes; report
reasoning separately but don't add it to output. Attribute repeated source
ranges only within unchanged snapshots and report attribution coverage.
Treat provider cache and unexplained latency as confounders.

Before authorization, agree practical tolerances. Check that S does not lose
functional, scope or verification outcomes; no repeat runtime failures or
unrelated runtime edits; no unnecessary engine session or material regression on
the negative controls; and a task-specific advantage when S selects EEE
(caller correctness, fewer reads, uncached input, or reliable replay). A 20%
lower median uncached input on comparable complete complex tasks is a stretch
goal, not a gate for a correctness/replay advantage. A small sample does not
prove non-inferiority. Leave O6 deferred unless matched results identify a
concrete bottleneck.

### O5 matched results

On November 28, 2026, B2 and S each ran T1, T3 and T5 three times
(18 task executions, 24 model sessions). T2 and T4 were not sampled.
Both arms used the frozen task revision above, instructions from `ae220ed`,
Codex CLI 0.172.0, `gpt-6.2-sol` at high effort and Python 3.13.18. Only S
had the engine installed from `ae220ed`; both arms used the same restricted
command profile. Three task lanes ran concurrently when active,
with a sequential, alternating arm order within each lane and a 1,200-second
watchdog per session. Provider cache conditions were not controlled.

Both uncounted agent-command smoke sessions passed nested Python, the
compact-warning suite and both idle suites. S also passed installed doctor
and a minimal investigation; optional Bash/SQL language servers and
installed ranked range discovery were unavailable. The frozen engine suite
passed independently in the same OS sandbox configuration. Live hooks
were not exercised.

| Task | Arm | Complete / attempts | Median uncached input (range) | Median wall seconds (range) |
|---|---|---:|---:|---:|
| T1: local | B2 | 3/3 | 31,980 (19,962–37,777) | 74.6 (73.9–85.5) |
| T1: local | S | 3/3 | 29,859 (25,299–37,458) | 82.7 (57.4–85.1) |
| T3: shared API | B2 | 3/3 | 44,741 (28,744–58,526) | 123.3 (114.0–128.6) |
| T3: shared API | S | 3/3 | 38,336 (28,826–60,778) | 115.6 (111.9–123.2) |
| T5: recovery | B2 | 2/3 | 63,550 (50,848–67,671) | 177.0 (171.3–233.4) |
| T5: recovery | S | 3/3 | 50,249 (47,095–93,713) | 197.0 (181.3–223.0) |
| All attempts | B2 | 8/9 | 44,741 (19,962–67,671) | 123.3 (73.9–233.4) |
| All attempts | S | 9/9 | 38,336 (25,299–93,713) | 115.6 (57.4–223.0) |

For complete attempts only, B2's pooled medians were 41,259 uncached input
(19,962–67,671) and 118.6 seconds (73.9–177.0). Its two complete T5 attempts
had medians of 65,611 uncached input (63,550–67,671) and 174.2 seconds
(171.3–177.0). The remaining complete-only values are unchanged from the
table. T5 combines both stages; setup and independent acceptance are excluded
from task wall time. These small samples do not establish non-inferiority.

All 18 edits were scope-clean, all passed the independent behavior probe,
and all ran the required suites successfully in-agent on the final state.
One B2 shared-API audit hit the known idle timestamp assertion and passed on
its recorded retry. One B2 recovery audit failed a Codex idle assertion that
expected exactly 1,620 seconds and observed 1,620.001; the same 21-test suite
passed on a diagnostic rerun. The original recovery failure still counts
against completeness. The [sanitized per-run results](evidence-selective-results.jsonl)
retain those exits and record setup, acceptance and both recovery stages.
Deduplicated usage agreed with the CLI and token-profiler in all 24 sessions.
No incompatible-interpreter or `tomllib` startup errors were recorded.
Repeated-source counts are a lower bound within each stage, not across handoffs.

**Efficiency verdict: not validated.** S used 6.6% fewer median uncached
tokens on T1 but took 10.9% longer, outside the agreed 10% latency gate. Neither
arm invoked the engine in a counted run, and S performed no replay. The pilot
shows that the selective arm stayed direct; differences in tokens and timing
cannot establish an engine or replay advantage. It does not justify changing
the renderer, caches, or language-server startup.

Across all attempts, B2 and S respectively had median total input of 468,798
and 579,434 tokens, 16 and 19 model cycles, and 15 and 18 completed tool calls
per task. Lower uncached input alone does not show lower context use.

### O6 first optimization

The recovery task exposed duplicate verification, not an engine bottleneck.
Three of six discovery-only stages (two S, one B2) ran all four required
suites without editing the fixture, although known-good baseline checks had
already run during preflight. Their test runners reported about 189 seconds
of suite time in total. That sum is not end-to-end wall time or a prediction
of savings: commands can overlap and useful targeted baseline tests still
have a place.

The shared skill now tells both clients to reuse valid baseline checks at an
unchanged discovery-only handoff, unless a stage requirement or concrete gap
calls for another run. Required post-edit checks still run on the final
state. The change touches no policy, engine implementation, or runner.

For an authorized follow-up, compare just the recovery task with and without
that guidance. Tell both groups that the known-good baseline was checked.
Count repeated full-suite runs before edits, measure actual tokens and wall
time across both stages, and reject the change if final required-check
coverage or independent acceptance worsens. This pilot predates the new
guidance; it does not measure the change's savings. Do not change renderers,
caches, or LSP startup without separate evidence.

### C0–C2 closeout

The [shared navigation skill](../llm/skills/navigation-retrieval/SKILL.md#verify-and-stop)
already implements the handoff rule. Against
`ae220ed`, commit `1ad3010` adds one paragraph on reusing valid baseline
checks for an unchanged discovery-only handoff and separates it from the
existing final-check paragraph. “Valid” requires a known command, scope,
passing outcome, and matching relevant source, policy, dependencies, runtime
and configuration. A clean preflight cannot prove a seeded tree passes. If
provenance is uncertain, a defect needs reproduction, or the stage explicitly
requires a check, run the applicable checks rather than assuming freshness.

The global instructions still start with direct reads, and the installer
shares the skill across Codex and Claude without requiring engine use.
The existing verification path still requires a reviewed policy hash and
rejects stale worktree or policy results; the required suites are unchanged.
A local preflight resolved Python 3.13.18 with `tomllib` both in the parent
and via a bare child `python3` on the shim-first PATH. This did not exercise
live profiles or repeat the O5 agent-command smoke.

**O5 phase correction (annotation v1).** The historical operator collector's
`summarize.latest_checks` used the largest completed file-change item number
as a boundary, defaulting to zero when there was none. That mislabeled
checks in the absence of edit events as `after-edit`; the runner's separate
start/end fingerprint comparison was not part of the classifier. For these
attempts, the annotation below supersedes `check_attempts.*.phase` and
removes post-edit credit from the corresponding stage's `checks` entries:

| Run | Stage | Corrected phase | Passing suite attempts | Sum of suite seconds |
|---|---:|---|---:|---:|
| T5-1-S | 1 | `baseline/no-edit` | 4 | 67.761 |
| T5-3-B2 | 1 | `baseline/no-edit` | 4 | 58.668 |
| T5-3-S | 1 | `baseline/no-edit` | 4 | 62.383 |

All three recorded the engine, compact-warning, idle and Codex idle suites
on the seeded discovery tree, not the clean preflight tree or the final
implementation. The annotation rests on the recorded commands and file-change
events as well as the matching endpoint fingerprints. Matching endpoints
alone cannot rule out edit/revert. A check completed before the first edit is
`before-edit`; a check started after a completed edit is `after-edit` only
when no edit overlaps it. Use `unknown` when the ordering or edit evidence is
insufficient. Even a genuine post-edit pass earns final-state credit only
when it covers the required suite after the last relevant edit, with no
subsequent change invalidating it.

The read-only audit confirmed that all 18 implementation stages had their
required full-suite passes after the last recorded relevant edit, including
the separate second stages of the six T5 runs. The annotation does not
promote any discovery-stage check or change any exit, acceptance outcome,
or raw record. The legacy collector and JSONL are historical artifacts;
unannotated phase labels from that collector are not a final-state gate.
No new model run was performed. The reuse guidance's effect on verification
frequency, tokens and task wall time remains unmeasured; the timing failures
remain separate.

## Historical Phase 0–5 report

The engine trades local subprocess work for fewer agent decisions. On two
dotfiles investigations, one command replaced three or four manual discovery
actions. The first JSON response was still larger and slower than the manual
commands. Repeat expansions were smaller because they returned no unchanged
source evidence, not because they skipped freshness checks.

## Discovery comparison

The tasks were the [Phase 0 baseline](tool-inventory.md#repeatable-discovery-baseline):
find the definition, production caller and direct tests of `warning`, and
find the corresponding evidence for the shared `lifetime` function. The
benchmark ran each recipe once to warm up and then three times, reporting
the median. It used a disposable clean Git copy of the same dotfiles source,
isolated state, and the tools recorded in the inventory. It checked the
complete definition range, all known production call sites, and the direct
test file for both tasks. Neither recipe changed the fixture.

| Task | Recipe | Agent-facing invocations | Direct subprocesses | Output bytes | Seconds |
|---|---|---:|---:|---:|---:|
| Localized | Manual | 3 | 3 | 3457 | .0523 |
| Localized | Engine before tuning | 1 | 13 | 7073 | .8606 |
| Localized | Engine after tuning | 1 | 10 | 6913 | .8202 |
| Shared | Manual | 4 | 4 | 3812 | .8123 |
| Shared | Engine before tuning | 1 | 13 | 8958 | 1.1887 |
| Shared | Engine after tuning | 1 | 10 | 8877 | 1.1323 |

The figures are raw stdout plus stderr bytes, not RTK output or model
tokens. The manual recipe counts each separate low-level action an agent
would otherwise issue; it is not a trace of agent or provider calls.
The instrumented engine count includes worktree resolution, two snapshot
captures, and discovery subprocesses. It excludes tool grandchildren; each
Neovim invocation starts one language server. There was no new model run
to measure provider input tokens, cache use, or model round trips. The
shared baseline includes absolute LSP paths, so its bytes differ slightly
from Phase 0's checkout-path measurements.

To repeat the comparison, run the manual commands from the inventory in a
clean local copy, then run the following from the same copy (using the
checkout or installed path to the engine). Keep state outside that copy.
Capture both output streams when measuring bytes and sum the individual
manual command times. The JSON `runs` count is discovery only; to count all
direct children, instrument calls to the engine's `run` function.

```bash
evidence-engine investigate --target warning --path llm/codex --json
evidence-engine investigate --target lifetime --path llm --json
```

## What changed after measurement

The trace showed one repeated exact search and two unnecessary Git listings.
The engine now reuses the exact search within a single invocation, and uses
the already captured index and porcelain status to enumerate tracked and
untracked files. The manual recipes printed six and seven source lines
twice (search followed by range reads); the engine merged overlapping source
ranges without dropping their provenance. Test-file mentions without a
call or resolved reference no longer count as test evidence.

Default repeat expansions delivered **821 B** and **805 B** with no source
rows; they took **.8284 s** and **1.1197 s**. An additional pass with
`--max-output-bytes 6500` kept the checked definitions, call sites and
direct tests, producing **6350 B** and **6926 B** respectively. The shared
response exceeded the soft budget to carry omission metadata. A subsequent
expansion returned the one and four omitted ranges. These are bytes
observed at the command boundary, not estimated token savings.

The main cost is the one-shot language server and worktree snapshot. Keeping
that work protects symbol identity and freshness; this benchmark did not
justify a persistent graph, background workers or additional tools. The
engine provides local caller context for large routines, not every line
that might be relevant to an edit. Follow their enclosing location when
more context is needed.

## Correctness scenarios

| Scenario | Verified behavior |
|---|---|
| Competing definitions and an explicit file:line target | No arbitrary selection; the explicit location resolves. |
| Direct, transitive, and dynamic callers | Bounded syntactic traversal found the transitive fixture; a `getattr` dispatch remained a reference with unknown runtime coverage. |
| Missing tools, timeout, and unsupported scope | Semantic fallback is visible; missing search, a timed-out required check, and unresolved policy scope do not produce success. |
| Overlap, tiny budget and context reset | Ranges retain provenance; omitted source is retrievable; repeated expansion is a delta and replay restores source. |
| Edit without commit and a new caller elsewhere | Existing evidence becomes stale; expansion discovers the new caller. |
| Dirty baseline, Git rename/delete/untracked files | Initial changes are preserved and overlapping attribution remains uncertain. |
| Focused, mandatory, and shared-contract checks | Local changes select a focused check, mandatory checks stay selected, and signature changes broaden the plan. |
| Failing, empty and unavailable required checks | Original exit codes and gaps are visible; none verify successfully. |
| Policy approval and a later edit | A changed policy cannot use an old approval; results from an older snapshot are stale. |
| Full lifecycle in a clean local copy | Investigation, one simulated edit, impact, focused unittest, verified status and replay passed; the only fixture edit was the intended source file. |

The final focused suite ran 33 tests successfully, with two optional provider
subtests skipped because the Bash and SQL language servers were not installed.
It covered the engine, navigation LSP, read hint, RTK hook and Codex warning
modules. Python compilation, installer shell syntax, local documentation links,
and the Git whitespace check also passed.

## Historical implementation checkpoints

Commands and paths in these checkpoints refer to the revisions tested.

**Phase 0:** See the [tool inventory and baseline](tool-inventory.md).

**Phase 1:** Added one locally runnable module and temporary-Git tests. Reused
native ast-grep JSON, the shared Neovim helper, and lexical smart-read ranges.
Python's built-in AST preserves decorators and identifies call shapes without
running a second parser. No package scaffolding or dependency was needed.
The standalone PATH copy of smart-read was too old for bounded ranked search,
so the repository runner prefers the current checkout.

`python3 -m unittest discover -s llm -p test_evidence_engine.py` passed
(8 tests). The two [baseline tasks](tool-inventory.md#repeatable-discovery-baseline)
each took one engine invocation, with four recorded adapter runs plus Git
root resolution. Localized discovery returned 7358 B in .877 s, and shared
discovery 8695 B in 1.041 s. These were more bytes and slower than the manual
baseline, in exchange for fewer agent actions and additional structured
evidence. The engine found the localized production caller and direct tests,
and all three shared call sites; large caller bodies and indirect tests
still require targeted follow-up. This justified adding replay and delta
responses, not a new search or graph cache.

**Phase 2:** Added atomic, private JSON sessions rather than SQLite. Overlaps
merge with provenance; expansion reruns discovery instead of reusing cached
search results. Git's visible file set, working content, index and status
form the snapshot; discovery checks it before and after collection.
`python3 -m unittest discover -s llm -p test_evidence_engine.py` passed
(12 tests), including a same-size edit with unchanged mtime, a new external
caller, stale replay refusal, bounded traversal, tiny-budget recovery, and
state expiry. Content hashing reads the visible worktree and may be costly
in large repositories.

**Phase 3:** Reused Git's porcelain/index/diff contracts and the standard
library to map task-relative impact and select explicit TOML checks. Policy
execution requires review and a matching hash; it never follows commands
from source comments or discovery output. Impact is advisory, and a
signature or unsupported mapping can select broader checks or block.
`python3 -m unittest discover -s llm -p test_evidence_engine.py` passed
(19 tests), including real Git staged and unstaged renames, deletion and
untracked paths, dirty-tree overlap, a successful focused unittest run,
a broader failing run, stale verification, unavailable and timed-out
checks, empty test selection, and approval invalidation.

**Phase 4:** Extended the existing navigation skill and `llm/AGENTS.md`,
and integrated the CLI into the existing retrieval installer. A temporary
home confirmed that all four Codex/Claude profiles received the same skill,
`--retrieval-only` copied the CLI and the existing LSP helper, and
`--docs-only` did not install the CLI. From this Codex session, a clean
local Git copy of dotfiles went through investigation, a single simulated
edit to `warning`, impact, dry-run, approved `compact-warning` unittest
(exit 0), verified status, and replay. The fixture changed only the intended
source file. `bash -n llm/ai-install.sh` and all 19 engine tests passed.
No live profile was changed or separate model-backed client session started.

**Phase 5:** See the [benchmark and acceptance results](evidence-benchmark.md).
Removed repeated process work without persisting search results. Delta
responses now reissue an existing range if its provenance or relationship
changes, but not when only a transient tool run ID changes.

### Phases 6–8 checklist

- [x] Pin the Phase 0–5 implementation and record telemetry capabilities,
  the B/C/D task corpus, and per-run metrics in the [benchmark report](evidence-benchmark.md).
- [x] Separate definition and reference scope. Verify cross-directory callers,
  tests and config; restricted and legacy scopes; ambiguity, external paths,
  ignored files, submodule boundaries, and refresh after a new caller.
- [x] Project compact/full/diagnostic views over the same stored evidence.
  Verify deltas, replay, tiny budgets, oversized definitions and retrieval.
- [x] Add deterministic presets to the existing skill. Check the installer
  in temporary homes for all four client profiles; docs-only still does not
  install the CLI and neither mode adds a hook.
- [x] Run the local B/C/D discovery checks. Both compact projections are smaller
  on equal evidence; D's actual recipe is not smaller or faster than C on
  these fixtures.
- [x] Run the 27 matched model-backed workflows. The [benchmark report](evidence-benchmark.md#model-backed-pilot-results)
  records actual usage, verification gaps, and the recommendation to use the engine selectively.
- [x] Defer Phase 8: the pilot did not justify new optimization or state.

The changes preserve the default full JSON contract, the legacy directory
behavior and the original query of an existing session. Compact is opt-in
at the CLI and selected by the skill. Replay still recollects rather than
returning stale source; `evidence` is the path for a fresh stored range.
Impact and verification still use the existing policy and approval rules;
discovery settings do not reduce verification requirements.

The local regression run completed 125 tests with two optional language
server subtests skipped (Bash and SQL). Python compilation, installer shell
syntax, documentation links and whitespace passed. A disposable checkout
passed investigation with the installed CLI, a localized edit, impact, a
reviewed `compact-warning` check, status and replay. This establishes tested
behavior, not complete runtime caller coverage or model efficiency.

### Selective optimization checklist

- [x] **O0 — baseline.** Started from `a6c42a48419d33bf658f5fc7f352adf5b5eacd0c`
  with only an unrelated untracked `.DS_Store`. Compared the existing engine,
  shared skill, installer and profile settings, `engine.toml`, deterministic
  benchmark runner and [historical 27-run report](evidence-benchmark.md).
  The historical JSONL and policy are unchanged.
- [x] **O1 — runtime implementation.** Here bare Python resolved to Apple
  3.9.6 and reproduced the `tomllib` error. Existing `base-common.sh` shims
  resolve to Homebrew Python 3.13.18. The AI installer now keeps the shim
  directory first when sourced for either client and when recording both
  Codex command PATHs; partial modes preserve saved profile settings. The
  engine rejects old Python before importing verification code. Verification
  still inherits allowlisted PATH and executes the exact reviewed argv.
- [x] **O1 — actual agent-command gate.** After the preliminary OS sandbox
  check, two authorized, uncounted Codex 0.172.0 sessions verified Python
  3.13, nested bare Python and the frozen compact-warning and idle suites
  inside the actual pilot agent command sandbox. The S smoke also passed
  installed doctor and investigation. Live client hooks remain unexercised.
- [x] **O2–O4 — workflow and safeguards.** Both clients receive the same
  direct-first routing, evidence reuse and completion guidance. Regression
  coverage includes omitted source, unchanged deltas, replay of refreshed
  source, dirty-worktree impact, and a shared contract with an untracked
  consumer and required broader checks. The historic localized quota seed
  failed before the one-file fix and passed after it, including the exact
  reset boundary. No application logic, CLI schema, or policy rules changed.
- [x] **O5 — matched follow-up.** The [matched B2/S results](evidence-benchmark.md#o5-matched-results)
  report actual model outcomes separately from deterministic verification.
- [x] **O6 — first targeted change.** Avoid repeating valid baseline
  checks at unchanged discovery-only handoffs. Final-state verification
  stays mandatory. [Measured cause and limits](evidence-benchmark.md#o6-first-optimization).

**Deterministic checks.** Baseline: 125 `llm` tests (two optional Bash/SQL
language-server cases skipped) and 29 Codex tests, exit 0. After edits,
the engine (27), isolated idle (53), Codex (29), installer/config (26)
and profiler (27) suites each exited 0. Installer syntax, compilation,
links and whitespace passed. The aggregate `llm` rerun exited 1: 127 tests,
one existing idle focused-handoff assertion failure and the two optional
skips. The isolated suite and a single-test rerun passed, but a fixed clock
reproduced the same failure (exit 1) on unchanged baseline and current
code: the transcript rounds the fixture timestamp up to a microsecond,
making the original checkpoint appear stale. No idle logic or assertions
were changed. The OS sandbox smoke used temporary profiles and kept all
required suites executable; Bash/SQL providers and ranked range discovery
were unavailable there and not required. No full networked installation
or live profile update was performed.

The O6 guidance change passed 27 engine tests and 29 installer/navigation
tests (two optional language-server subtests skipped). These checks establish
compatibility, not the model-level savings of the new instruction.
