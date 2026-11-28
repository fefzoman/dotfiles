# RTK safety audit and adoption

> Historical record. The recommendations and rollout checks below describe
> the earlier pilot. For the current decision and retirement steps, see
> [Native command output](TOOLCHAIN.md#6-native-command-output).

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
  Use `--grep`, `--from` or `--lines` to narrow recovery. Even `--full` can
  return normalized or truncated data, and expired records are unavailable.
  When you need exact evidence, capture it in a private artifact on the first
  invocation. RTK isn't redaction.

## Adoption runbook (operator authorization required)

The affected homes are `~/.codex`, `~/.codex-work`, `~/.claude` and
`~/.claude-work`. Each still has one managed rewrite and an old RTK import.
The two saved Codex command PATHs resolve RTK, Git, ripgrep and the expected
child Python. No other RTK-named hook was found in these settings; this isn't
a check of hooks from plugins, managed policy or every worktree.

1. Close all four clients and their IDE sessions. In Bash, review the target
   paths and any local edits before continuing; stop if a target, its contents
   or an ancestor is a symlink. Take a private snapshot (it can contain secrets).
   Only listed paths are included; a missing copy means the path was absent.

   ```bash
   (
     set -e
     umask 077
     backup=$(mktemp -d "$HOME/.rtk-rollout.XXXXXX")
     printf 'Backup: %s\n' "$backup"
     printf '%s\n' .{codex,codex-work}/{AGENTS.md,config.toml,hooks.json} \
       .{claude,claude-work}/{CLAUDE.md,settings.json} \
       .{codex,codex-work,claude,claude-work}/skills/{navigation-retrieval,ui-engineering,code-retrieval} \
       .config/dotfiles/ai-install.sh > "$backup/paths"
     while IFS= read -r path; do
       [[ -e "$HOME/$path" ]] || continue
       mkdir -p "$backup/before/${path%/*}"
       cp -pRP "$HOME/$path" "$backup/before/$path"
     done < "$backup/paths"
     touch "$backup/complete"
   )
   ```

2. After the snapshot succeeds, run `bash ai/install.sh --retrieval-only` from
   the repo root. Stop on a nonzero exit; don't proceed with a partial refresh.
   This is the narrow install mode: it removes only the managed rewrite
   entries, refreshes shared guidance, preserves unrelated hooks and permissions,
   and puts `~/.local/bin` first in the saved Codex command PATHs without
   dropping entries. Old `RTK.md` files are kept but not imported. Don't use
   the full installer (which also sets permissions) or `--docs-only` (which
   doesn't retire hooks) for this rollout.
3. Open a new shell, run `bash ai/smoke-test.sh` from the repo root, and
   confirm the four RTK hook-absence checks, policies, refreshed skills and
   shell config pass. Treat any remaining failure separately. Start fresh
   client sessions (`codex`, `codex-work`, `claude`, `claude-work`); don't
   resume sessions with previously loaded settings. Review effective hooks for
   project or plugin rewrites. A shell check of `git status` versus
   `rtk git status` in a disposable repo checks CLI availability and distinct
   output, not the live agent tool. With separate authorization for live agent
   calls, run the same pair in each client/profile and check the tool's
   executed command and output: plain Git is raw, explicit RTK runs once.

If rollback is necessary, close the clients again. Set `backup` to the exact
printed snapshot path. This moves the current copies aside rather than deleting
them, restores the saved files (including local edits), and leaves originally
absent paths absent. It doesn't remove the installer's separate legacy-skill
backups or empty parent directories. Restart and check again. Rollback can
restore the unsafe automatic routing; don't use it to run the benchmark.

```bash
(
  set -eu
  umask 077
  backup="$HOME/.rtk-rollout.REPLACE_WITH_PRINTED_SUFFIX"
  test -f "$backup/complete"
  after=$(mktemp -d "$backup/after.XXXXXX")
  while IFS= read -r path; do
    if [[ -e "$HOME/$path" ]]; then
      mkdir -p "$after/${path%/*}"
      mv "$HOME/$path" "$after/$path"
    fi
    if [[ -e "$backup/before/$path" ]]; then
      mkdir -p "$HOME/${path%/*}"
      cp -pRP "$backup/before/$path" "$HOME/$path"
    fi
  done < "$backup/paths"
)
```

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
and 18 failures, reproduced during closeout:

| Classification | Count | Finding |
|---|---:|---|
| RTK migration pending | 17 | Four legacy hooks, four old policies with RTK imports, four old navigation-retrieval copies, four old UI-engineering setup pages referring to the import, and one old installed shell script. All changed files match the pre-migration copies. The narrow installer addresses these. |
| Unrelated local artifact | 1 | Personal Codex md-to-html has an extra `scripts/__pycache__/convert.cpython-313.pyc`; its source files match. Left untouched. |
| Runtime/environment or intermittent smoke failure | 0 | Startup, PATH and runtime checks passed. The earlier intermittent idle-checkpoint failure was in unittest, not live smoke. |

The documented backup, install and restore procedure passed in four disposable
homes: all 17 relevant smoke assertions passed after installation, and rollback
restored the 23 tracked paths, including paths that originally didn't exist.
No live profile was changed; the 17 migration checks are pending rollout.

## F4B · Model-boundary pilot

All three arms use plain commands by default; automatic rewriting stays off.
Only the output guidance changes:

| Arm | Guidance |
|---|---|
| A | Ordinary raw command-output selection. Don't require verbose flags or prohibit normal bounded navigation. |
| B | A plus explicit guidance to choose native concise output or field selection when it preserves the required evidence. |
| C | B plus optional explicit RTK summaries for non-sensitive, human-facing output. Use recall if omitted evidence is needed; never run the operation again just to recover it. |

If separately authorized, run two repetitions per arm (24 fresh sessions):
diagnose a chained test failure, verify a noisy passing suite with a warning,
triage Git status and review an exact patch, and make a compact config edit
(negative control). The exact patch stays raw in every arm. Use identical
task prompts and acceptance checks, fresh disposable copies of the same
fixtures, and the same runtime, model, effort, permissions and navigation
behavior. In the disposable profiles, put the arm-specific text in one place
and remove overlapping output guidance from the shared baseline so A doesn't
inherit B or C. Rotate arm order and record cache conditions. Preflight
effective hooks and child runtime with existing authentication. If an arm
can't run under the same controls, record it as blocked rather than changing them.

After each run, read `token-profiler codex session SESSION_ID --json` from the
pilot's local sessions. Record provider total/cached/uncached input, output,
reported reasoning (not added again), model calls, and peak request context
where available. Match tool use/results by ID in the same private transcript
for invocation counts, recall requests, repeated original commands and bytes
delivered at the tool boundary; record elapsed wall time separately. Count unique incremental
usage or final cumulative usage, never both. Mark unavailable fields null with a
reason. An independent checker, with answers outside agent context, scores the
required diagnostics, patch or fix, scope and final-state verification. Publish
only sanitized per-task and overall medians/ranges, with all-attempt and
completed-only counts. Compare B against A for the native guidance effect and
C against B for incremental RTK benefit; C against A alone can't separate
them. Count recall output in delivered bytes and don't force a recall or rerun
just to exercise a metric. Review correctness first: the proposed efficiency
gate for each step is 15% lower median input on noisy tasks, without
verification loss, more than 10% median latency increase, or added work on
the control. Local byte counts and RTK estimates are not provider tokens.

### Results

All 24 scheduled trials completed: two per task and arm. Codex CLI 0.172.0
used GPT-6.2 Sol at medium effort, Python 3.13.18 and RTK 0.49.0. Trials used
disposable Git fixtures and a common disposable Codex home with no rewrite
hooks. The tool sandbox was workspace-write with tool networking off and
approval policy `never`. The first scheduled trial ran alone to check the
controls; then up to three trials overlapped, with arm order rotated. Fresh
sessions did not imply cold provider caches.

All 24 passed functional and final-state verification. Both test tasks kept
the required counts, diagnostics and exits. All Git reviews read the exact raw
patch; the config controls changed only the requested value and ran the
verification after editing. Final scope was correct in every trial. The shared
policy still called for commits, and each config control attempted an
unnecessary Git stage or commit. The sandbox blocked all six attempts; their
cost is included below. Two C controls each repeated the verification once;
neither repetition was for evidence recovery.

Provider usage came from token-profiler's `token_usage_record` accounting.
Input, cached input and output matched the CLI turn totals in all 24 sessions.
Output includes any reported reasoning; do not add it again. Delivered bytes
count UTF-8 tool-result text linked to tool calls in the rollout, not estimated
tokens or transport envelope bytes. All-attempt and completed-only cohorts
are identical (8/8 per arm); both include the config controls.

| Overall metric | A: median [range] | B: median [range] | C: median [range] |
|---|---:|---:|---:|
| Provider input | 69,938.5 [31,281–113,609] | 70,598 [31,344–110,389] | 70,380 [31,418–111,394] |
| Provider uncached input | 7,683.5 [4,487–16,382] | 12,990.5 [4,881–32,437] | 16,672.5 [4,350–33,167] |
| Provider cached input | 62,784 [26,368–104,576] | 57,728 [14,976–91,136] | 51,648 [14,976–89,856] |
| Provider output | 432.5 [194–534] | 461.5 [188–508] | 402.5 [196–608] |
| Reported reasoning output | 0 [0–0] | 0 [0–0] | 0 [0–39] |
| Peak request input | 16,244 [15,721–17,299] | 16,280 [15,627–17,495] | 16,313 [15,525–17,325] |
| Model cycles | 4.5 [2–7] | 4.5 [2–7] | 4.5 [2–7] |
| Model tool invocations | 3.5 [1–6] | 3.5 [1–6] | 3.5 [1–6] |
| Nested shell commands | 6.5 [2–11] | 7 [2–12] | 5.5 [2–13] |
| Delivered tool bytes | 2,852.5 [1,444–6,394] | 3,121.5 [1,253–7,201] | 3,009 [961–6,831] |
| End-to-end seconds | 20.08 [11.39–27.05] | 22.70 [10.51–26.60] | 19.95 [10.21–28.42] |
| Repeated task operations | 0 [0–0] | 0 [0–0] | 0 [0–1] |
| Explicit RTK / recall requests | 0 / 0 | 0 / 0 | 0 / 0 |

| Task | Arm | Provider input, median [range] | Uncached input, median [range] | Delivered bytes, median [range] | Seconds, median [range] |
|---|---|---:|---:|---:|---:|
| Chained failure | A | 95,880 [78,151–113,609] | 11,016 [9,671–12,361] | 4,666 [2,938–6,394] | 24.20 [21.34–27.05] |
| Chained failure | B | 88,399 [78,971–97,827] | 13,775 [6,691–20,859] | 5,330 [3,459–7,201] | 24.45 [23.04–25.85] |
| Chained failure | C | 80,211.5 [78,595–81,828] | 11,795.5 [6,692–16,899] | 4,905 [2,979–6,831] | 21.29 [20.23–22.35] |
| Passing suite with warning | A | 61,650.5 [61,575–61,726] | 10,258.5 [4,487–16,030] | 1,516 [1,444–1,588] | 18.69 [18.56–18.82] |
| Passing suite with warning | B | 61,828 [61,431–62,225] | 6,660 [4,881–8,439] | 1,494 [1,253–1,735] | 19.45 [16.55–22.35] |
| Passing suite with warning | C | 54,057.5 [45,950–62,165] | 12,457.5 [4,350–20,565] | 1,334 [961–1,707] | 16.75 [13.81–19.68] |
| Git review | A | 39,319.5 [31,281–47,358] | 10,647.5 [4,913–16,382] | 4,041 [4,035–4,047] | 11.53 [11.39–11.67] |
| Git review | B | 39,358.5 [31,344–47,373] | 12,990.5 [9,613–16,368] | 3,881.5 [3,716–4,047] | 11.50 [10.51–12.49] |
| Git review | C | 31,420 [31,418–31,422] | 13,436 [10,426–16,446] | 4,049 [4,049–4,049] | 10.68 [10.21–11.14] |
| Config control | A | 102,292 [94,312–110,272] | 5,588 [5,480–5,696] | 2,727.5 [2,688–2,767] | 26.44 [26.28–26.59] |
| Config control | B | 102,475.5 [94,562–110,389] | 24,651.5 [16,866–32,437] | 2,674.5 [2,565–2,784] | 25.50 [24.40–26.60] |
| Config control | C | 111,000.5 [110,607–111,394] | 27,352.5 [21,538–33,167] | 2,852.5 [2,666–3,039] | 27.44 [26.45–28.42] |

Across the six noisy trials per arm, B used **0.3% more** median total input
than A (61,828 vs. 61,650.5), with **18.1% less** median uncached input.
All arms already used concise unittest output, so the pilot did not reproduce
the deliberate verbose-to-concise contrast from F4A. C used **12.6% less**
median total input than B (54,057.5 vs. 61,828) but **48.9% more** median
uncached input. No trial invoked RTK, so the C difference cannot be attributed
to the filter. C also added work on the compact control: **8.3% more** median
total input than B and one repeated verification per C control. Neither
comparison met the proposed gate. With two trials per task/arm, unequal
provider cache use and overlapping runs, this is not a causal latency or
token-savings result for explicit RTK.

**Adoption:** retire the managed automatic rewrites for safety, independently
of these efficiency results. Keep native output options and explicit RTK for
eligible tasks, but don't expand RTK usage or add custom filters on the basis of
this pilot. No live profile was migrated, and no live client-command smoke
test was run.
