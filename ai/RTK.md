# RTK safety audit and adoption

The old hook could turn a final binary diff into something that was no longer a
patch. It could also make Codex return an `allow` decision that the RTK processor
hadn't made. The safer default is to leave the command alone. Use native output
options when the task permits; keep RTK for explicit human-facing summaries and
use its recovery hints without re-executing the operation.

## F0 · Installed capabilities

Audited repository baseline `82d3442` with RTK **0.49.0** (Homebrew), Codex
**0.172.0**, Claude Code **2.1.332**, and Python **3.13.18** on macOS. The
personal and work profiles used the same
legacy hooks: the repository's Claude-to-Codex adapter in `hooks.json` and
`rtk hook claude` in Claude's `settings.json`. RTK's effective settings had
empty rewrite exclusions, SQLite recovery, local tracking on and remote
telemetry off. Probes used disposable homes and recovery databases, and
synthetic data. The [0.49.0 source](https://github.com/rtk-ai/rtk/tree/v0.49.0)
was checked against the installed CLI, not used as a substitute for running it.

| Capability | Installed behavior and probe | Gap and action |
|---|---|---|
| Native filters and size guards | Plain Git status compressed; NUL porcelain was unchanged in the fixture. `rtk pipe -f find` left 4- and 21-byte probes unchanged. Native guards apply on selected paths. | Binary diff grew and changed bytes. A 2,280-byte find stream shrank to 229 bytes in pipe mode without a recall hint. Neither benefit nor recovery is universal. |
| Declarative filters and trust | Schema 1 TOML `match_command` and `strip_lines_matching` worked on a local fixture. Output was raw before `rtk trust`, filtered after trust, raw again after a content edit. `rtk verify` reported 154 built-in tests passing and warned about the untrusted file. | Trust is not a semantic guarantee. No new TOML filters or trust grants. |
| Shell rewrite and bypass | Native hook skipped the tested pipeline, redirect, substitution, raw override and explicit RTK. It rewrote simple assignments and a semicolon chain, as well as source reads, Git binary diff, `rg --json` and structured kubectl. | No verified argument/context safety boundary in that route. Retire both managed rewrite hooks; no shell parser. |
| Clients and authorization | Bare `git status` returned a Claude rewrite without an approval decision; the old adapter added `allow`. An exact Claude deny rule suppressed the native rewrite in isolation. | [Codex requires `allow` with `updatedInput`](https://learn.chatgpt.com/docs/hooks#pretooluse); [Claude evaluates permissions against the updated input](https://code.claude.com/docs/en/hooks#pretooluse-decision-control). Neither is proof of original authorization equivalence. No automatic rewrite or new approval rule. Live enforcement wasn't exercised. |
| Exit/status and recovery | Terraform fixture kept exit 2 and ran once; full recall was byte-exact without another run. A native find listing recalled normalized paths, not original bytes. An unknown-format pytest stub kept status 2 and its text. | Not a generic byte-preserving or stream-preserving contract. Keep required evidence raw. |
| Retention and storage failure | The test SQLite file was `0600`. Defaults in 0.49.0: 10 MiB/entry, 200 entries, 30 days (eviction on writes); a cap probe returned partial evidence with a truncation warning. Missing hash returned 1; an unavailable store fell back to the Terraform text plus a newline. Four distinct parallel runs recalled their own fixture. | A hint is not a durable artifact. Don't store secrets with RTK; no new storage, retention policy or telemetry. |
| Telemetry | `gain` estimates output savings and `gain --recalls` reports local elision/recovery counters. The hook audit is opt-in. | Neither counter measures provider usage. Keep raw logs private; use token-profiler's provider records for the pilot. |

The read-only RTK history tally for this worktree contained 6,503 tracked rows:
964 Git diff/status entries and 132 Python-runner entries (prefix counts; raw
untracked operations and retries are not represented reliably). That puts two
families in scope: **Git** for frequent, high-value exact evidence and **Python
tests** for repetitive success records with material failure diagnostics.
Terraform and dbt had no matching tracked rows. The Terraform plan below is
a safety fixture, not a third optimization target. No real infrastructure was used.

## F1–F3 · Operational contract

- **Plain shell commands stay plain.** Both managed client hooks are removed,
  not replaced. Source, diffs, binary/structured output, pipelines, redirects,
  shell constructs, denied commands and unsupported formats are never routed
  through a new filter. No sandbox or approval profile changed for this task.
- **Ask for less only when it answers the question.** For Python unittest, omit
  `-v` when successful test IDs aren't required. This is a choice of native
  reporting, not a rewrite: default output keeps the run totals, warnings,
  unsuccessful IDs and tracebacks; the verbose list won't have been generated.
  Keep `-v` for per-test verification. Don't add quiet flags to arbitrary runners.
- **Recover rather than retry.** For an explicit RTK summary, use the emitted
  `rtk recall HASH`, or add `--full` if you need the complete stored record.
  Use `--grep`, `--from` or `--lines` to narrow recovery. When storage, exact
  stream fidelity or retention matters, capture required evidence in an
  appropriately private artifact on the first invocation. RTK isn't redaction.

To adopt, back up the affected profile files, close both clients and run
`bash ai/install.sh --retrieval-only`. It refreshes guidance and removes only
the managed Bash hook entries in the four profiles. It leaves old `RTK.md`
files on disk, without importing them, and leaves unrelated hooks and
permissions intact. Restart the clients and run `bash ai/smoke-test.sh`.
The docs-only refresh does not remove hooks. User-, plugin- or project-managed
rewrite hooks are outside this migration and should be reviewed separately.
For rollback, restore the backed-up profile files; doing so can re-enable the
known unsafe route. No live migration or rollback was performed here.

## F4A · Deterministic comparison

A = direct raw; B = legacy native RTK rewrite and execution (no rewrite for
unittest); C = migrated routing. “C explicit” separately measures choosing
unittest's native default instead of `-v`. Bytes include stdout, stderr and
any notice. The timed Python and Terraform rows used seven isolated
invocations per treatment with a per-run execution marker. Timing includes
process launch, excludes the hook probe, and is not a production latency claim.

| Sanitized fixture | A bytes | B bytes | C bytes | Status, evidence, and B → C |
|---|---:|---:|---:|---|
| unittest, 121 successful tests and warning | 4,996 | 4,996 | 4,996; **390** explicit | 0; same count and warning; **92.2% less** with the explicit choice |
| unittest, 123 tests including two unsuccessful IDs and a chained cause | 6,400 | 6,400 | 6,400; **1,707** explicit | 1; both IDs, locations and causes retained; **73.3% less** with the explicit choice |
| Git status / NUL porcelain | 448 / 71 | 84 / 71 | 448 / 71 | 0; trades away automatic human-status compression; keeps the exact stream |
| Git binary diff | 958 | 1,061 | 958 | 0; **9.7% less**, and the original patch bytes are intact |
| Synthetic Terraform plan, 100 destroys and warning | 9,268 | 3,874 | 9,268 | 2; B omitted the tail including the totals and warning. B + full recall = 13,142 bytes; C uses **29.5% less** when full evidence is required. |

Median command milliseconds [range], A/B/C:

| Fixture | A | B | C | C explicit |
|---|---:|---:|---:|---:|
| Passing unittest | 101.6 [100.2–107.7] | 134.4 [102.0–318.1] | 104.3 [100.8–215.5] | 100.4 [99.6–100.8] |
| Failing unittest | 103.1 [101.5–104.8] | 102.0 [101.1–102.7] | 101.2 [99.0–102.3] | 104.7 [100.7–114.7] |
| Terraform | 80.2 [75.3–274.0] | 102.6 [101.0–122.2] | 70.5 [65.6–80.4] | — |

The legacy native hook itself took 74.0 ms median [68.2–76.6], excluding the
Codex adapter process; C runs no RTK hook. Full plan recall took 34.9 ms in one
uncapped probe (9,268 bytes); it made zero original executions. No controlled
cold/warm split was measured. Short digest of the passing/failing unittest
fixtures: `23d29cf3527d` / `0f1a3f83c2247`; plan: `fce55cc26ff6`.
Reproduce the test-runner assertions with `python -m unittest ai.test_rtk` and
the four-profile migration with
`python -m unittest ai.test_llm.AgentInstallationTests`.

| Design acceptance | Deterministic evidence and limits |
|---|---|
| A01–A06 | Legacy Git status had one filter owner; C keeps plain status raw and leaves explicit RTK alone. Compact input stayed compact in the tested pipe routes. The unittest fixtures kept counts, two failure IDs, warnings and the cause chain; no-tests exited 5 and a direct interrupt was reported as SIGINT. |
| A07–A08 | Unknown-format pytest stub preserved both lines and exit 2. C has no output parser to throw; an RTK internal parser exception wasn't injected. |
| A09–A15, A23–A24 | Raw JSON, JSONL, CSV, NUL, binary, patch and source probes; direct pipeline, pipefail, redirect, assignments, substitution, quoting, compound and heredoc probes. A PTY stayed a PTY and direct process groups exited on SIGINT/SIGTERM. Client-level deadline/cancellation and host output caps weren't exercised. No Evidence Engine implementation is present in this checkout. |
| A16–A20 | One marker per Python/plan invocation, zero additional markers on full or targeted recall; exact complete plan and four concurrent captures. Missing and oversized records were disclosed; a deliberately aged disposable record expired on the next store write. Storage failure was non-exact by a trailing newline in B; C doesn't use the store. |
| A21–A22, A25 | Disposable trust and deny probes; installer refresh removed the configured entries for both clients and preserved unrelated hooks, command PATH, child Python and permissions. Backed-up hook settings restored byte-for-byte in disposable profiles. Actual live prompts and full deployment/rollback weren't exercised. |
| A26 | C retained all destructive fixture output. B required recall for exact review. Neither arm contacted Terraform infrastructure. |

The final isolated client/installer unittest run passed 100 tests after an
intermittent idle-checkpoint failure on an earlier run. The token-profiler,
agent-feedback and smart-read suites also passed (27, 54 and 44 run
respectively, with 3 smart-read skips). The live smoke test reported 71 passes
and 18 failures for undeployed hooks, policies, skills and shell config,
including a stale personal Codex md-to-html skill. No live profiles were
changed to make smoke pass.

## F4B · Model-boundary pilot (not run)

If separately approved, run a matched Codex B/C pilot: three tasks (diagnose
a chained test failure, verify a noisy passing suite with a warning, review a
large exact Git patch) plus one compact config-edit control. Use two repetitions
per arm (16 fresh sessions). Freeze isolated fixture trees, prompts, model,
effort, runtime, skills, and permissions; rotate arm order and log cache
conditions. Use only disposable inputs and existing authentication. Preflight
effective hooks and child runtime without changing approvals. If one arm can't
run under the same controls, report it blocked rather than changing them.

After each run, read `token-profiler codex session SESSION_ID --json` from the
pilot's local sessions. Record provider total/cached/uncached input, output,
reported reasoning (not added again), model calls, and peak request context
where available. Match tool use/results by ID in the same private transcript
for invocation counts, recall requests, repeated original commands and
delivered bytes; record elapsed wall time separately. Count unique incremental
usage or final cumulative usage, never both. Mark unavailable fields null with a
reason. An independent checker, with answers outside agent context, scores the
required diagnostics, patch or fix, scope and final-state verification. Publish
only sanitized per-task and overall medians/ranges, with all-attempt and
completed-only counts. Review correctness first; proposed efficiency gate is
15% lower median input on noisy tasks, with no verification loss or more than
10% median latency increase, and no additional work on the control. Local byte
counts and RTK estimates are not provider tokens.

**Adoption:** retire the managed automatic rewrites when ready to deploy.
Use the native unittest output choice where appropriate; do not add custom
filters or enable automatic routes based on these results. F0–F4A completed
locally with the limits above; F4B is prepared and requires approval. No
model-efficiency claim is made.
