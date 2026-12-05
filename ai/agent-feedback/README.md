# agent-feedback

A coding agent can lose ten minutes retrying a command that isn't installed, or
re-read the same file five times in one turn. Usage totals show that a session
was expensive, but not why. `agent-feedback` looks at what agents actually did
(which tools they called, what failed, how much output came back) and turns
recurring patterns into findings with concrete fixes.

It works with both Claude Code and Codex. The
CLI has no dependencies and runs entirely on the local machine: analysis is
deterministic and makes no network or model requests.

The default workflow is **scan → analyze → propose**, using local transcripts
from across your user account. It needs no hook setup and stores nothing.
For events that transcripts don't record, such as approval requests, opt-in
hooks offer a separate seven-day history.

For deciding whether a finding warrants optimization work, use the
[maintainer operating guide](../OPTIMIZATION-OPERATIONS.md).

## Install

The full `ai/install.sh` installs the package with `uv tool` and Python
3.13 (the package itself requires Python 3.12 or later). It also merges
collection hooks for this dotfiles worktree into both default agent homes. To install
only the CLI:

```sh
uv tool install --python 3.13 --reinstall ai/agent-feedback
```

This provides two commands: `agent-feedback` and `agent-feedback-install-hooks`.
Reinstall after changing the source, because `uv tool` installs a copy.

## From scan to proposal

```sh
agent-feedback scan --since 2026-11-14
agent-feedback analyze --since 2026-11-14
agent-feedback propose --since 2026-11-14 --issue ISSUE-0123456789abcdef
```

`scan` reports coverage and findings. `analyze` shows the findings, including
which issues qualify for a draft. Copy an issue ID into `propose`. All three
commands read Claude (`~/.claude*/projects`) and Codex (`~/.codex*/sessions`
and `archived_sessions`) transcripts in memory. They don't scan other user
accounts. Reuse the same `--since` cutoff at each step: each command rereads the
transcripts, so new activity can change the evidence between steps.

### Compact operational screening

Use the compact view when deciding which finding, if any, to inspect:

```sh
agent-feedback analyze --repo /path/to/repo --since 2026-11-14 --format compact
agent-feedback scan --since 2026-11-14 --format compact
```

The view puts account coverage and recorded usage first, then groups findings
by repository. Short repository names are paired with identity digests. Each
finding names the signal before its issue ID; the measurements below separate
flagged events, affected turns and sessions, and recorded usage. The view does
not repeat account rollups, recommendations or evidence lists. A scoped view
separates repository call and finding counts from account transcript coverage
and recorded reply usage. The CLI still reads
the same recognized profiles once; the repository filter is not a workload
filter.

Existing suggestion groups may show one representative private reference.
For native transcript evidence, use `locate` to go directly from that reference
to the recorded call and result. These pointers do not establish intent or
recurrence. The compact view does not classify ordinary work, research, or
unknown provenance.

By default, `--color auto` styles compact output only on a color-capable
terminal when `NO_COLOR` is unset or empty. Pipes, redirects and unsupported
terminals get plain text. Explicit `--color never` or `--color always` takes
precedence over both terminal detection and `NO_COLOR`; use `always` only if
the destination understands ANSI. These options never style Markdown or JSON.

Use the same source, repository and cutoff for detailed Markdown or JSON.
A new CLI invocation reads current records, so an unchanged cutoff does not
freeze the observation window. Default Markdown and JSON are unchanged.

### Locate one native result

Run the locator in a private terminal with the representative reference from
compact screening. You do not need to rerun the findings report.

```sh
agent-feedback locate 'codex/0123456789ab/0123456789ab'
```

You can also pass the full `provider/session/event` digests or quote one
transcript evidence object from detailed JSON as `REF`. Use the object to
check the recorded repository digest against the current call's repository
attribution. A compact reference does not carry a repository digest to check.

Discovery checks only filenames in the named provider's recognized profiles.
It opens at most one file, then verifies the session in the native records.
If a transcript is renamed, has a nonstandard filename (including Claude
subagent files), or has multiple filename matches, supply the private path:

```sh
agent-feedback locate REF --transcript /private/transcript.jsonl
```

The result is private JSON: it includes the transcript path, native session
ID, one-based line numbers, zero-based byte offsets (and Claude block indexes),
timestamps, tool metadata, parsed text length in Unicode code points, and
recorded status when available. It does not print prompts, commands, arguments,
or result text. Claude may record an error flag but not a shell exit code;
Codex shell results can record an exit code, but custom wrappers may have no
outer status or structured operation metadata. Nested calls are not resolved.

The command rejects ambiguous identities, duplicate call/result records,
malformed JSONL, and files that change during lookup. It reads at most 96 MiB
from one regular JSONL file and does not fall back to scanning other transcript
contents. Hook events, saved exports, and collector gaps are not locatable.
A match locates the **current retained record**, not an immutable copy of the
record seen during screening. Keep the output local.

### Saved exports

To count completed actions from saved `codex exec --json` output, scan the
export directly. This mode reads only the named JSONL files or the immediate
JSONL children of the named directories, not the agent profiles:

```bash
agent-feedback scan --exec-trace /path/to/results/pilot --format json
```

The export scan compares returned path/line/content, file listings and Git
output across one turn, resetting on edits and unclassified possible writes.
Its findings are observations, never recommendations eligible for an
automatic draft. A full read can still be justified, and matching lines do
not prove that a task was ready to stop. Different file scopes, unrecognized
formats, truncation and missing working directories can limit coverage.
The report contains no source text or arguments. It counts visible native
items, not model-program calls, and reports completed-turn usage only;
timestamps and per-model-call attribution are unavailable from these exports.
Use `token-profiler` with a native rollout when exact per-call usage records
are needed. Export scans do not support `--since` or `--details`.

Add `--repair-candidates` to look for an adjacent failed and successful
`python -m unittest` invocation with the same literal runner arguments and
different allowlisted Python forms. This opt-in pass only uses serial,
completed Codex exec turns with matched command starts and structured exit
statuses. The zero-exit alternative also needs a positive unittest summary.
Reports contain fixed form labels and trace references, not arguments or
output. The match is syntactic: the worktree, environment and cause of the
change remain unknown. Verify both forms independently before reuse. These
observations don't qualify for instruction drafts or recurrence claims.

```bash
agent-feedback scan --exec-trace /path/to/export.jsonl --repair-candidates
```

When a rule fires in multiple repositories or workspaces, the report adds an
`account-wide` rollup of the same evidence. Don't add it to the repository rows,
or add counts across rules: an oversized result can be part of a long turn.
Proposing an account-wide issue prints a recommendation, not a patch. For a
repository issue, pass `--repo /path/to/repo` to `propose`. A patch needs at
least three incidents of a supported rule across two independent sessions in
that repository; other workspaces can't make it eligible. The tool prints the
draft for review and never applies it. Use `analyze --repo /path/to/repo` to
see only that repository's findings. This filters by the Git identity recorded
for the call, not by profile or session, and still reads the local profiles.

### Reading counts and measurements

Read the unit before comparing rates. Each oversized-output flag is one
recognized result. A long-turn finding counts **all** recognized terminal calls
in qualifying repository-scoped turns, not the number of turns. A finding also
counts distinct provider-scoped sessions and distinct identified turns;
evidence without turn identity is counted separately. If none has a turn ID,
the affected-turn count is unknown, not zero. Collection gaps may group events
in an unknown-session bucket; that bucket is not evidence of a distinct
session. Saved exports do not attach turn identity to finding items; their
completed-turn total is a separate measure.

Transcript `scan` and unscoped `analyze` use all eligible calls in the account
window as the rate denominator, even for an individual repository row.
`analyze --repo` uses eligible calls attributed to that Git identity. Both
include incomplete calls in the denominator, though output and long-turn
findings require terminal evidence. The saved-export denominator is recognized
completed native items; retained hook reports do not have a comparable rate.

Findings are ranked by associated reply usage, not by savings. Transcript totals
sum recorded usage on deduplicated replies, including cache usage where present.
Only the first call in a batch gets the reply's usage; a flag on a sibling may
have none attributed. These are not tokens in the tool result, downstream
context cost, or recoverable tokens. Tool-step time uses the next call or
recorded result time, omitting the gap after a result if idle for more than five
minutes. It isn't necessarily blocking time. Sums may be partial; no
measurement is shown as `unknown` (`null` in JSON), not zero. Transcript JSON
includes measured reply and timed-call counts. Saved-export usage is reported
at completed-turn level only.

### Rules

| Rule | Triggered when | Treated as |
|---|---|---|
| `missing_executable` | a shell call exits with 127 or prints `command not found` | suspected cause |
| `repeated_command_failure` | the same command fails three times in a session with no success in between | suspected waste |
| `repeated_read` | the same file range is read again with no edit to that file in between | suspected waste |
| `oversized_output` | one recorded result exceeds 20,000 Unicode code points of parsed text in transcripts or 20,000 UTF-8 bytes in saved exports | suspected waste |
| `long_turn` | one identified, repository-scoped turn has more than 50 recognized terminal calls in the window | observation |
| `permission_friction` | a session shows at least three approval requests (hook data only) | observation |
| `collection_gap` | the collector recorded rejected or missing telemetry | outcome unverifiable |

Two blind spots come from the transcripts themselves. Claude transcripts carry
no exit codes, so for Claude only `command not found` errors are classified as
missing executables. Codex reads files through the shell rather than a read
tool, so re-reads are detected for Claude only.

### Suggested fixes

A finding alone says something is wrong. The **Suggested fixes** section at the
top of the report says what to change, ranked by cost. Each suggestion names a
target:

- **environment**: install a tool, fix a prerequisite or a permission;
- **instructions**: add guidance to the repository's `CLAUDE.md` and `AGENTS.md`;
- **request**: change how the task is asked, for example splitting it up.

Suggestions use the evidence behind each finding, not a fixed sentence per rule.
Missing executables are checked against the current shell's `PATH`.
Repeated failures are matched to the kind of error first seen (permission,
missing file, timeout, wrong arguments, failing test). Oversized outputs are
grouped by tool, because the fix for a large `Read` (page through it) differs
from the fix for a noisy shell command (filter it).

Long turns usually cost the most, so they're split by tool mix:

| Turn type | What dominates the turn | Suggested direction |
|---|---|---|
| failing | at least a third of the calls fail | fix the failing prerequisite first |
| remote | cloud CLIs, containers and polling loops | wrap recurring queries in a script or skill |
| exploration | reads and searches | keep a codebase map, name files in the request, delegate the search |
| edit-and-rerun | edits mixed with repeated runs of a check | run the narrowest check and read the first failure |
| broad | none of the above | split the request or agree on a plan first |

Re-reads are told apart by location. A repository file that keeps being
re-read belongs in the codebase map. A saved tool output should be searched
instead of re-read. A background task's output file grows while the task runs,
so re-reading it is polling: the fix is to wait for the completion notification.

These thresholds were tuned on local transcripts. They are heuristics that
point at a likely cause, not proof of one.

### Names stay out of the report by default

Transcripts contain commands, paths and sometimes secrets. By default,
suggestions label shell commands by family (read, remote, wait, run), errors
by kind and files by location. `scan` lists repository identities and workspace
paths separately. The turn breakdown works for Codex as well, even though
Codex runs everything through the shell.

`--details` adds executable names, the next word when it looks like a
subcommand (as in `git diff`), and file paths, so a suggestion can say "`ruff` is not on PATH"
instead of "rerun with --details". It never shows arguments, and it still
stores nothing.

### Auditing transcript coverage

A discovered file matches one of the profile patterns above. An admitted file
passes the modification-time filter and is read; a file can be admitted without
supplying an eligible call. In admitted files, the scan recognizes Claude
`sessionId` and Codex `session_meta` identities, collapsing copies by provider
and session. A contributing session supplies at least one eligible call: a
parsed call not already counted under the same provider and call ID, whose start
is at or after the cutoff if one is set. A session with findings supplies at
least one linked evidence event. A quiet session can contribute calls without
having a finding. One session can contribute to several repositories; do not
sum repository session counts to obtain the account total.

JSON `coverage` reports file and session counts, repository call and session
counts, and observed gaps. The call's recorded working directory is resolved
to a current Git origin when possible, otherwise to a path or unknown identity.
Findings without a recognized session link are counted separately from sessions
with findings. File age, call cutoff, duplicate copies, missing
timestamps, results or turn/session identity, invalid call IDs or arguments,
unmatched results and normalization rejections are counted separately. Invalid
records are decode or object-shape failures among inspected lines. Unhandled
records are inspected objects outside the supported record handling; these
may be harmless metadata. Uninspected lines lack recognized markers, so their
contents and validity are unknown. A file stat or read error fails the scan
rather than reporting partial coverage as complete.

To reconcile a known private session roster against a matching snapshot:

```sh
agent-feedback scan --since 2026-11-21 --format json --coverage-sessions
```

Match each native ID locally by provider and the same SHA-256 identifier used
in finding references. Rows show eligible call counts and finding presence by
repository ID. A recognized-only row has no eligible repository attribution.
Session identifiers are private pointers, not anonymization; keep this opt-in
output local. Nothing is stored by the scan. The scan cannot audit
undiscovered profiles, skipped file contents or unavailable historical copies.
An absent finding does not establish a collection gap or task success.

`--since` is a lower bound, not a snapshot or end date. A date without an
offset means local midnight; use an ISO timestamp with an offset for a fixed
cutoff. A turn crossing it is counted only from the cutoff onward. Compare
rates only at the same denominator scope with comparable task mix. The CLI
does not determine which work was ordinary engineering.

### JSON compatibility

The scan object and analyze array keep their existing shape and keys.
`transcripts` still counts admitted transcript files (recognized threads for
saved exports); finding `incidents` and `sessions` retain their counting rules.
Use `incident_unit`, `affected_turns`, `evidence_without_turn`,
`output_threshold` on oversized-output findings, and `rate_denominator` on
scan and transcript analysis findings to interpret them. Transcript totals
and suggestion token counts can now be `null` when unmeasured. The coverage
object is additive for transcript scans; session rows are opt-in. The hook
store schema, saved-export inputs and proposal selection are unchanged.

### Before and after on fixtures

A quiet Claude fixture has one file, one eligible call, and no usage or
timing records. The old summary looked like a measured zero:

```text
Scanned 1 transcripts, 1 tool calls, 0 tokens, 0.0 h of tool steps. Findings can overlap.
```

The same fixture now distinguishes eligibility from findings:

```text
Admitted transcript files: 1 of 1 discovered. Eligible calls: 1. Reported usage unknown; tool-step time unknown.
Session coverage: 1 recognized, 1 with eligible calls, 0 with findings. See JSON for coverage gaps.
```

The [saved-export fixture](tests/fixtures/shared-exec.jsonl) still produces
the same five findings. Its old summary called 143,214 tokens simply
`tokens` and gave no rate for the unmeasured findings. The new summary labels
the usage as completed-turn usage, and a one-call finding shows:

```text
Measurements: associated usage unknown; tool-step time unknown.
Rate: 90.9 flagged calls per 1k saved-export tool calls (denominator: 11).
```

## Collecting with hooks

Hook collection records metadata while sessions run, in Git worktrees you opt
in. `install.sh` registers this dotfiles worktree in both default agent homes;
other worktrees stay unobserved until you register them with agents closed:

```sh
agent-feedback-install-hooks --repo /absolute/path/to/project
```

The installer covers both clients by default; `--agent claude` or
`--agent codex` selects one. It merges into each client's user settings without
changing permissions, trust or disabled-hook settings, and keeps unrelated
handlers. Existing files get private `.agent-feedback-backup-*` copies before
they are replaced atomically. The installer requires strict JSON objects and
refuses duplicate keys, symlinks and hardlinks. It checks both configs first,
but replacement is atomic per file, not across clients, so close config
editors during installation. Reinstalling is idempotent for that worktree.
The installer writes a 10-second deadline per collector hook, except Codex
`SessionEnd`, which has a 3-second limit. After upgrading
the package, rerun the hook installer in each opted-in profile to update
existing hook definitions.

At run time, a hook's incoming `cwd` must resolve to the registered worktree.
Events from other worktrees are dropped before storage opens.

Each repository is identified by a hash of `origin:` plus its origin URL. A
repository without an origin needs the same `--repository
'owner:canonical-remote'` at installation, analysis and proposal time.
Reinstall after moving the worktree or changing its origin. To stop
collection, remove only the matching `agent-feedback:` handlers. Restoring a
backup instead can overwrite settings changed since.

### Reading collected data

```sh
agent-feedback analyze --hooks --repo /absolute/path/to/project
agent-feedback report --format json
agent-feedback propose --hooks --repo /absolute/path/to/project --issue ISSUE-0123456789abcdef
```

With `--hooks`, `analyze` and `propose` read only the selected repository's
collected events. Hook and transcript evidence are not merged. `report`
summarizes collected sessions: events,
tool failures and known gaps. It never treats an unknown outcome as a failed
task.

Repository patches add recovery guidance to the root `AGENTS.md` and
`CLAUDE.md`. Permission and collection-health findings never produce a patch.
Review drafts against existing policy and validate the change before claiming
an improvement.

`ingest --provider PROVIDER --repository ID --mode metadata --source-id EXPORT`
imports immutable hook JSONL from stdin. It accepts hook payloads, not client
stream output.

## Storage and privacy

State lives in `~/.local/state/agent-feedback`: directory mode `0700`, SQLite
database `0600`, seven-day retention and a 256 MiB database quota. The collector
applies the new cap when it opens an existing database; no reset or migration
is needed. SQLite journals can need extra space. `--state-dir PATH` selects a
different private location. It goes before the subcommand, and must be the same
for installation and inspection.

Prompts, code, commands, output and transcript paths are never stored. Session
IDs and shell-command and file-path fingerprints are kept as hashes, which are
not guaranteed to be anonymous. State is not encrypted.

Live collection fails open: when something goes wrong, the hook prints a fixed
warning and lets the agent continue. Missing telemetry and empty reports
therefore prove neither that the hooks are healthy nor that the work was
correct.

## Limitations

- Every finding carries `task_outcome: unknown`. The tool sees tool calls, not
  whether the task succeeded, so no finding shows that an instruction caused
  waste.
- A file changed by a shell command, rather than an edit tool, still counts as
  re-read.
- Hook compatibility is covered by synthetic tests, not verified live captures.

## Development

```sh
cd ai/agent-feedback
PYTHONPATH=src python3 -m unittest discover -s tests
```

`scan.py` parses transcripts, `hooks.py` normalizes hook payloads into
metadata-only events, `diagnosis.py` holds the rules, `suggest.py` turns
evidence into fixes and `remediation.py` builds `propose` patches.
