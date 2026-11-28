# Evidence engine: benchmark and acceptance results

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
