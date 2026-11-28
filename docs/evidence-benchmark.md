# Evidence engine: benchmark and acceptance results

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
time codex exec --json --color never -s workspace-write -C "$FIXTURE" - < "$PROMPT" > "$PRIVATE/run.jsonl" 2> "$PRIVATE/run.stderr"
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

No matched model run was authorized here. Each arm has **n = 0**; model-boundary
metrics, real-agent correctness and verification coverage are unavailable
(`null`), not zero. The discovery benchmark below is a separate local check.

## Adaptive local discovery comparison

On a disposable clean clone at the frozen revision, run
`python3 llm/evidence_benchmark.py /path/to/frozen-clone` from this revision.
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

## Phase 8 decision

Keep Phase 8 deferred. The shared recipe's extra work is visible locally,
but there is no end-to-end evidence that caching or reusing language
servers would reduce time to a correct, verified edit. The next step is
the authorized B/C/D pilot above, including follow-up reads and failed
tasks. Until then, use direct lookup for simple operations, reserve shared
traversal for work that needs it, and keep existing freshness safeguards.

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
python3 llm/evidence_engine.py investigate --target warning --path llm/codex --json
python3 llm/evidence_engine.py investigate --target lifetime --path llm --json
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
