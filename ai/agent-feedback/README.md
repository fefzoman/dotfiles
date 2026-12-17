# Agent Feedback

Deterministic, local diagnostics for Codex and Claude Code. Agent Feedback detects suspicious operational patterns and suggests candidate treatments. Findings do not establish avoidability, task correctness, causal defects or recoverable savings.

The CLI has no external runtime dependencies and makes no network or model requests. Transcript analysis needs no hooks and persists nothing. Optional hooks retain metadata for registered worktrees.

## Quick start

**Screen → triage → investigate if needed → qualify → stop.** Use the [maintainer operating guide](../OPTIMIZATION-OPERATIONS.md) for investigation budgets, opportunity gates and reopening conditions. No qualifying opportunity is a valid result; implementation needs separate approval.

```sh
# Account-wide screening (macOS: cutoff seven calendar days ago)
agent-feedback scan --since "$(date -v-7d +%F)" --format compact
# Repository-specific findings
agent-feedback analyze --repo /path/to/repo --since 2026-11-30 --format compact
# Resolve one representative private reference
agent-feedback locate 'codex/0123456789ab/0123456789ab'
```

Run manual screening outside agent sessions for zero additional inference. Select only relevant ordinary-work evidence; stop if no decision-changing question or necessary evidence exists. Do not investigate every flag or treat associated usage as savings.

### Delegated agent analysis

If the optional `agent-feedback-analysis` skill is installed, explicitly invoke it from any directory (in Claude, use `/` instead of `$`):

```text
$agent-feedback-analysis
$agent-feedback-analysis screen-only
```

The skill reads the guide directly from `$HOME/dotfiles/ai/OPTIMIZATION-OPERATIONS.md`, then defaults to one account-wide compact scan. It ranks up to three leads and uses bounded native evidence for at most one case before applying the formal investigation gate. `screen-only` stops before native evidence inspection. This review consumes model inference, unlike manual screening; it never authorizes implementation. Keep private data within applicable access and provider-data boundaries. See [Storage and privacy](#storage-and-privacy).

## Install

From the dotfiles checkout, install or refresh only the CLI:

```sh
uv tool install --python 3.13 --reinstall ai/agent-feedback
```

The package requires Python 3.12+; the full `ai/install.sh` uses Python 3.13 and also registers hooks for this dotfiles worktree in both default agent homes. The package provides `agent-feedback` and `agent-feedback-install-hooks`. `uv tool` installs a copy; refresh it after source changes. See [Collecting with hooks](#collecting-with-hooks) for registration updates.

## CLI reference

| Task | Command |
|---|---|
| Account coverage and findings | `agent-feedback scan --since DATE` |
| Findings for one repository | `agent-feedback analyze --repo PATH --since DATE` |
| Compact screening | Add `--format compact` to transcript `scan` or `analyze` |
| Detailed machine-readable output | `--format json` |
| Private session reconciliation | `agent-feedback scan --since DATE --format json --coverage-sessions` |
| Inspect one issue | `agent-feedback show ISSUE-ID [--incidents] [--format json]` |
| Locate native evidence | `agent-feedback locate REF [--transcript PATH]` |
| More descriptive suggestions | `--details` on transcript diagnostics |
| Conditional instruction draft | `agent-feedback propose --repo PATH --since DATE --issue ID` |
| Retained hook diagnostics | `agent-feedback analyze --hooks --repo PATH` |
| Retained hook summary | `agent-feedback report --format json` |
| Saved Codex export | `agent-feedback scan --exec-trace PATH --format json` |

### Compact operational screening

Compact output groups findings by repository (short name plus identity digest), with coverage, recorded usage, separate event/turn/session counts, denominators and representative private references where existing suggestion groups support them. It omits duplicate account rollups, recommendations and bulk evidence lists. Scoped output distinguishes repository counts from account coverage and usage. It does not classify workload intent or establish recurrence of a specific operation.

`--color auto` (default) styles compact output on a color-capable terminal when `NO_COLOR` is unset or empty. Pipes, redirects and unsupported terminals get plain text. Explicit `--color never|always` overrides terminal detection and `NO_COLOR`; use `always` only with ANSI-aware destinations. Markdown (default) and JSON are never styled.

Use `show` to inspect a native finding without searching a full report.

### Inspect one issue

```sh
agent-feedback show ISSUE-ID --since DATE
agent-feedback show ISSUE-ID --repo PATH --since DATE --incidents
agent-feedback show ISSUE-ID --incidents --format json
agent-feedback show ISSUE-ID --from-report /private/scan.json --incidents
```

Copy the exact ID and reuse the original scope and cutoff. Without `--repo`, the denominator is account-wide even for a repository finding; with `--repo`, both evidence and denominator are scoped to that Git identity. Missing or ambiguous IDs fail. The default terminal output uses compact colors (`--color auto|always|never`); JSON is unstyled. A fresh inspection runs one analysis of current retained records, not an immutable historical snapshot.

`--incidents` lists every flag, ordered by provider, hashed session ID and event ID, with no limit or pagination. A long-turn finding lists the flagged calls in the affected turns; oversized-output findings list results. Native incidents include a result timestamp, tool/operation classification, length and recorded status when available, without rereading evidence. Copy a full terminal reference or the JSON `reference` object into `locate` to inspect another incident. Keep these references private.

`--from-report` accepts detailed native `scan --format json` objects and native `analyze --format json` arrays. It does not read transcripts or revalidate attribution. Existing reports have references and suggestion counts, but no per-incident metadata or compact suggestion labels; an `analyze` array also lacks its cutoff. These values remain unknown or omitted. `--from-report` cannot be combined with `--since` or `--repo`. Compact and Markdown reports, hook reports and saved Codex exports are unsupported by `show`.

### Locate one native result

```sh
agent-feedback locate REF
agent-feedback locate REF --transcript /private/transcript.jsonl
```

`REF` accepts compact `provider/session/event` prefixes, full digests or a quoted transcript evidence object from detailed JSON. Only the object includes the repository digest for checking current attribution.

Discovery checks filenames in the named provider's recognized profiles, opens at most one regular JSONL file (96 MiB maximum), and verifies native session identity. Supply a known private path for renamed/nonstandard files (including Claude subagents) or multiple filename matches. No fallback to account-wide content scanning.

Private JSON returns transcript path, native session ID, one-based lines, zero-based byte offsets, Claude block indexes where applicable, timestamps, tool metadata, parsed Unicode code-point length and recorded status. No prompts, commands, arguments or result text. Claude may record an error flag rather than an exit code; Codex shell results may have an exit code, while custom wrappers may lack outer status/operation metadata. Nested calls are not resolved.

Ambiguous identities, duplicate call/result records, malformed JSONL and files changing during lookup are rejected. Hook events, saved exports and collector gaps are not locatable. A match identifies the **current retained record**, not an immutable historical snapshot.

## Interpreting findings

### Rules

| Rule | Trigger | Classification |
|---|---|---|
| `missing_executable` | Shell exit 127 or `command not found` | Suspected cause |
| `repeated_command_failure` | Same command fails three times in one session without intervening success | Suspected waste |
| `repeated_read` | Same file range read again without an observed edit | Suspected waste |
| `oversized_output` | Result exceeds 20,000 Unicode code points (transcripts) or UTF-8 bytes (saved exports) | Suspected waste |
| `long_turn` | Identified repository-scoped turn exceeds 50 recognized terminal calls in window | Observation |
| `permission_friction` | At least three approval requests in a session (hooks only) | Observation |
| `collection_gap` | Rejected or missing collector telemetry | Outcome unverifiable |

Claude transcript missing-executable detection relies on error text, not exit codes; repeated reads are detected only for Claude. Shell-based edits may not invalidate read history. Thresholds are heuristics, not correctness tests.

### Reading counts and measurements

- **Flags:** oversized-output counts results; long-turn counts all recognized terminal calls in qualifying turns, not turns. Affected sessions and identified turns are distinct counts; missing turn IDs are reported separately, and no identified turn means unknown. Unknown-session hook buckets are not distinct sessions. Saved-export finding items have no turn identity; completed-turn totals are separate.
- **Denominators:** transcript `scan` and unscoped `analyze` use account-wide eligible calls, including for repository rows; `analyze --repo` uses that Git identity's eligible calls. Both include incomplete calls, although output and long-turn findings require terminal evidence. Saved exports use recognized completed native items; hooks have no comparable rate. Compare equivalent scopes and workload mixes only.
- **Usage:** totals sum recorded usage on deduplicated replies, including cache use where present. Findings are ranked by associated reply usage, assigned only to the first call of a batch. Sibling flags may have none. This is neither result size, downstream input cost nor recoverable savings.
- **Time:** tool steps use the next call or recorded result time, omitting the gap after a result when idle for over five minutes. This is not necessarily blocking time or engineering effort.
- **Uncertainty:** sums may be partial; unavailable measurements are `unknown` (`null` in JSON), not zero. Transcript JSON includes measured reply and timed-call counts. Every finding has `task_outcome: unknown`.
- **Overlap:** account-wide rollups repeat repository evidence; rules can overlap. Do not add rollups to repository rows or treat different rules as independent incident totals.

### Suggested fixes

Suggestions are hypotheses targeting environment, instructions or requests. They use current PATH checks for missing executables, first-error families for failures, tool groups for oversized results and file location for re-reads. Default labels use families/kinds rather than arguments; `--details` adds executable names, subcommand-like next words and file paths, never arguments.

Long-turn suggestions use activity mix: failing (at least one third failed calls), remote, exploration, edit-and-rerun or broad. These categories may suggest prerequisite repair, wrapping recurring queries, bounded retrieval, focused checks or clearer task scope. They do not establish task intent, causes or effective treatments. Independently qualify any proposed change; prefer justified mechanical controls to generic instructions.

### Conditional instruction drafts

```sh
agent-feedback propose --repo PATH --since DATE --issue ID
```

Use only when an instruction treatment has been independently justified. Repository draft eligibility requires at least three incidents of a supported rule across two independent sessions in that repository; account-wide issues return recommendations, not patches. Permission and collection-health findings never generate patches. Drafts add recovery guidance to root `AGENTS.md`; the CLI prints them and never applies them. Review against existing policy and validate separately.

## Evidence sources and coverage

Transcript `scan`, `analyze`, `show` and `propose` read supported local Claude (`~/.claude*/projects`) and Codex (`~/.codex*/sessions`, `archived_sessions`) transcripts in memory, not other users' accounts. Repository selection filters by recorded call Git identity, not profile, session or workload, and still reads recognized profiles. Hook collection is separately worktree-scoped; saved exports read explicitly named sources only.

`--since` is a lower bound, not an end date or snapshot. Dates without offsets mean local midnight; use ISO timestamps with offsets for fixed cutoffs. Cutoff-crossing turns count only in-window activity.

### Auditing transcript coverage

| Counter | Meaning |
|---|---|
| Discovered files | Match recognized profile patterns |
| Admitted files | Pass modification-time filter and are read |
| Recognized sessions | Native Claude `sessionId` or Codex `session_meta`, deduplicated by provider/session |
| Contributing sessions | At least one eligible call, deduplicated by provider/call ID and starting at or after cutoff |
| Sessions with findings | At least one linked finding event |

A recognized session can contribute no eligible calls; a contributing session can have no findings. A session can span repositories; do not sum repository session counts into account totals. Working directories resolve to current Git origins when possible, otherwise paths or unknown identities.

Transcript JSON `coverage` includes file/session/repository counts and observed gaps: file age, call cutoff, duplicates, missing timestamps/results/identities, invalid call IDs or arguments, unmatched results, normalization rejections and unlinked findings. Invalid records are decode/object-shape failures on inspected lines; unhandled records may be harmless metadata; uninspected lines have unknown content/validity. File stat/read errors fail the scan rather than silently returning partial coverage.

```sh
agent-feedback scan --since DATE --format json --coverage-sessions
```

Reconcile an independent private session roster against a matching snapshot by provider and SHA-256 native identity. Rows show eligible calls and finding presence by repository; recognized-only rows lack eligible repository attribution. Undiscovered profiles, skipped file contents and unavailable historical copies cannot be audited by this report. Missing findings prove neither success nor a coverage gap.

### JSON compatibility

`scan` returns an object; `analyze` an array. `transcripts` counts admitted files (recognized threads for saved exports). Existing `incidents` and `sessions` retain counting semantics. Interpret `incident_unit`, `affected_turns`, `evidence_without_turn`, oversized-output `output_threshold`, and transcript `rate_denominator`. Unmeasured usage/suggestion tokens can be `null`. Transcript scan `coverage` is additive; session rows are opt-in. Hook schema, saved-export input and proposal selection are unchanged.

### Saved exports

```sh
agent-feedback scan --exec-trace PATH --format json
agent-feedback scan --exec-trace PATH --repair-candidates
```

Read named saved `codex exec --json` JSONL files or immediate JSONL children of named directories, not agent profiles. Compare returned path/line/content, listings and Git output within a turn, resetting on edits or unclassified possible writes. Findings are observations, never draft-eligible. Scope, format, truncation and missing working directories can limit coverage. Reports omit source text and arguments; count visible native items, not model-program calls; report completed-turn usage only, without timestamps or per-model-call attribution. Use `token-profiler` with native rollouts for per-call usage. `--since` and `--details` are unsupported here.

`--repair-candidates` detects adjacent failed/successful `python -m unittest` commands with identical literal runner arguments and different allowlisted Python forms. Requires serial completed turns, matched starts, structured exits and a positive unittest summary for the zero-exit alternative. Fixed form labels and trace references omit arguments/output. Syntactic matches establish neither environment equivalence, cause nor recurrence; independently verify both forms before reuse. No instruction drafts.

## Collecting with hooks

Register only required worktrees with agents and config editors closed:

```sh
agent-feedback-install-hooks --repo /absolute/path/to/project
```

Both clients by default; `--agent claude|codex` selects one. The full installer registers the dotfiles worktree in both default homes; other worktrees are outside hook collection until registered, not outside transcript discovery.

The installer merges settings, preserving permissions, trust, disabled-hook settings and unrelated handlers. Requires strict JSON objects; rejects duplicate keys, symlinks and hardlinks. Checks both configs first; private `.agent-feedback-backup-*` copies and replacement are atomic per file, not across clients. Reinstallation is idempotent for a worktree. Hook deadlines: 10 s except Codex `SessionEnd` (3 s). Incoming `cwd` must resolve to the registered worktree; other events are dropped before storage opens.

After package upgrades, rerun the hook installer in opted-in profiles to update existing definitions, unless compatibility and unchanged definitions are independently verified for a package-only refresh. Reinstall registration after moving a worktree or changing its origin. Repository ID hashes `origin:` plus origin URL; without an origin, use the same `--repository 'owner:canonical-remote'` at installation, analysis and proposal. Remove only matching `agent-feedback:` handlers to stop collection; restoring backups may overwrite later settings.

### Reading collected data

```sh
agent-feedback analyze --hooks --repo PATH
agent-feedback report --format json
agent-feedback propose --hooks --repo PATH --issue ID
```

Hook analysis/proposal reads only selected repository events; transcript and hook evidence are never merged. `report` summarizes collected sessions, failures and gaps without treating unknown outcomes as failures. `ingest --provider PROVIDER --repository ID --mode metadata --source-id EXPORT` imports immutable hook JSONL from stdin, not client streams.

## Storage and privacy

Hooks retain metadata in `~/.local/state/agent-feedback` (directory `0700`, SQLite `0600`, seven days, 256 MiB database quota). Quota applies when the collector opens an existing database; no reset/migration required. Journals may need extra space. Global `--state-dir PATH` precedes the subcommand and must match installation and inspection.

Stored metadata excludes prompts, code, commands, output and transcript paths. Hashed session IDs and fingerprints are not guaranteed anonymous; state is unencrypted. Reports may reveal repository identities/workspace paths; `--details`, coverage session rows and `locate` output are private. Do not publish or commit them. Reading native records into Codex may send transcript-derived information to its model provider; local CLI execution alone does not imply that delegated analysis stays local.

Live hooks fail open with a fixed warning. Synthetic compatibility tests do not establish complete live delivery. Empty reports and missing telemetry establish neither collection health nor correctness.

## Development

```sh
cd ai/agent-feedback
PYTHONPATH=src python3 -m unittest discover -s tests
```

`scan.py`: transcript parsing; `hooks.py`: metadata normalization; `diagnosis.py`: rules; `suggest.py`: candidate treatments; `remediation.py`: proposal drafts. Historical optimization results belong in [optimization research](../OPTIMIZATION-RESEARCH.md), not this user guide.
