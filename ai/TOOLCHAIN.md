# Coding agent toolchain

Codex and Claude Code run natively. The repository installs shared policy,
local tools and a few lifecycle integrations. It does not mediate all
agent operations or require a retrieval service.

See the [component inventory](INVENTORY.md) for installed versions, profile
differences and the cross-client capability matrix. Ponytail defaults to
full; use `@ponytail` in Codex and `/ponytail` in Claude.

For maintainer decisions, see [optimization principles](OPTIMIZATION-PRINCIPLES.md),
[category-specific targets](OPTIMIZATION-TARGETS.md) and the
[consolidated research record](OPTIMIZATION-RESEARCH.md). They are not agent
startup instructions or authorization to change the operational toolchain.

## Everyday retrieval

The maintained default homes use **Configuration C**: advisory retrieval
instructions, Smart Read installed, and no retrieval-guard hooks. The
model selects the route; each tool executes its own arguments.

| Evidence needed | Route |
|---|---|
| Named file or exact range | Bounded direct read |
| Exact text, filename or identifier | Scoped `rg` |
| Unknown implementation or behavior | `smart-read search QUERY --lexical`, scoped with `--path` |
| Unclear definition boundaries | `smart-read outline FILE` |
| Syntax relationships | [ast-grep](skills/navigation-retrieval/references/structural-search.md) |
| Ambiguous symbol identity | [Local LSP](skills/navigation-retrieval/references/language-servers.md) through headless Neovim |

A snippet is a lead, not proof of a whole implementation. Use complete
relevant bodies, callers, runtime wiring and tests before editing shared
behavior. For unresolved version-sensitive APIs, use the pinned version's
installed source/help first. When external evidence is needed and the official
version-matched URL is known, retrieve it directly. Use search to discover an
unknown source or verify freshness. No documentation MCP is required.

### Native web retrieval

Codex `web_search` selects `disabled` (no web search tool), `cached` (provider
index without external web access), `indexed` (index-gated external access),
or `live` (live retrieval). `--search` requests live search. A saved value is
not proof of the effective mode: in Codex 0.174.0 full access can promote even
an explicit `cached` preference to `live` if provider support and managed
requirements allow it. See the [turn resolver](https://raw.githubusercontent.com/openai/codex/rust-v0.174.0/codex-rs/core/src/config/mod.rs#L3159).
Search mode is separate from provider prompt caching.

Codex `tools.web_search.context_size` (`low`, `medium`, `high`) configures
search context; a standalone call's `response_length` is a separate request
about returned evidence. Neither is a cumulative provider-input budget.
Claude Code separates `WebSearch` discovery from `WebFetch` page retrieval.
Its fetch cache and search-count limits are not equivalents of Codex's
search mode or context setting. See the [native capability inventory](INVENTORY.md#native-web-retrieval).

Codex search `allowed_domains` and Claude's per-call search domain filters
scope search results, not network access by shells, connectors or MCP tools.
Claude's separate `WebFetch(domain:…)` permission rules can also affect its
Bash sandbox network policy. Treat network access as a [permissions](#permissions)
decision, not as a search-filter setting.

### Smart Read

Run in the target Git repository. Search uses BM25 and trigram retrieval
by default. Implicit lexical snippets have an estimated 1,024-token
budget; use `--ranges-only` for headers or `--max-tokens` for an explicit
budget. `outline` uses ast-grep when available, with a built-in fallback.

The per-repository SQLite cache under `~/.cache/smart-read` refreshes lexical
rows incrementally. An unwritable cache gets a per-call in-memory lexical
fallback. Overlapping queries sharing a cold cache can contend for its
lock; sequence them when needed. Ordinary search does not start embedding
workers, download a model or build a graph. Explicit hybrid and semantic
modes use local vectors; embedding indexing requires explicit authorization
and runs in the foreground. Preview evidence expansion is experimental,
not the default route.

### Retrieval guard

The guard is supported but **inactive by default**. Full and retrieval-only
setup unregister its hooks from the maintained default homes. Optional
`auto` mode can check lexical search scopes and caps, recognized
whole-worktree exact searches and excessive direct reads, but was rejected
as an ordinary-session optimization. See the [research closeout](OPTIMIZATION-RESEARCH.md#default-mixed-enforcement-closeout).
Supported native versions are Codex **0.177.4** and Claude Code **2.1.347**.
The hook never runs retrieval, rewrites a command or grants permission.
For persistent overrides, failure behavior, trust, and Configuration C rollback,
see [optional retrieval enforcement](hooks/TASK-RETRIEVAL.md#optional-mixed-enforcement).

```bash
env -u CODEX_HOME -u CLAUDE_CONFIG_DIR python ai/hooks/install_guard.py doctor --inactive
```

The manager honors `CODEX_HOME` and `CLAUDE_CONFIG_DIR`; the command above
checks registration absence in the maintained defaults. Plain `doctor`
checks an opt-in configuration, not native trust or runtime mediation.
The guard is not a sandbox: wrappers, compound or dynamic commands,
alternate installations, tools outside local hooks and unsupported schemas
can bypass coverage. Native trust, disable settings and timeouts also
matter. R04 is the only enforcing legacy numbered rule; its version and
platform checks are in
[the guard source](hooks/retrieval_guard.py).

Settings live in
`~/.config/dotfiles/retrieval-guard/retrieval-policy.json` (mode 0600).
Manage them from a user terminal, not inside an agent session. The
[guard manager](hooks/install_guard.py) applies settings with `install`,
reports local metadata with `report`, and unregisters only its own hooks
with `remove`. Restart clients after configuration changes and review native
hook discovery and trust.

For an explicitly selected lexical discovery task, use a dedicated profile and
the [task-mode setup and launch commands](hooks/TASK-RETRIEVAL.md). On Codex
**0.177.4** and Claude Code **2.1.347**, the same task policy can supply
invocation guidance through `SessionStart` alone (`task.enforce: false`) or
also deny matched out-of-contract calls through `PreToolUse` (default true).
Exact-task mode remains a separate `path`/`query` contract with `PreToolUse`
only. These options do not change ordinary profiles, grant permission, or rewrite
commands. See [the live comparison](OPTIMIZATION-RESEARCH.md#task-scoped-retrieval-enforcement-nte-01-through-nte-03r)
for the measured result and the timeout and coverage boundaries.

## Configuration and refresh

The [full installer](install.sh) manages the default `~/.codex` and
`~/.claude` homes. It installs base prompts, the shared policy and six
shared skills (navigation-retrieval, html-compose, ui-engineering,
brainstorming, writing-plans and adaptive-context-hierarchy), plus an analysis
skill in `~/.agents/skills/` for Codex and `~/.claude/skills/` for Claude. It installs Smart Read and Agent Feedback through `uv tool`,
and puts Token Profiler in `~/.local/bin`. `~/.config/dotfiles/ai-install.sh`
is sourced by Bash for the Claude wrapper and Codex `??` helper. It does not
manage the former work homes or Orca-managed account homes during full setup.
The inspected Orca profile points to the default Codex home's base prompt;
a separate account home does not imply a separate prompt file. Direct Claude
CLI and IDE launches do not inherit the sourced Bash wrapper's replacement
prompt. The wrapper omits its replacement when an argument starts with
`--system-prompt`, so `--system-prompt-snapshot off` also suppresses the
injection even though it controls prompt reuse, not replacement text.
This was verified at the argument level; practical prevalence and impact
were not established.

Close clients before applying updates, then restart them.

The full installer disables copy-on-select in both agents. To apply just this
change to existing profiles, set `copy_on_select = "never"` under `[tui]` in the
active Codex `config.toml` (under `$CODEX_HOME` when set). In Claude, turn off
**Copy on select** in fullscreen `/config`, or set `"copyOnSelect": false` in
`~/.claude.json`, not `settings.json`.

| Command from repository root | Scope |
|---|---|
| `bash ai/install.sh --docs-only` | Refresh global policy, the six shared skills and the analysis skill for both clients; no hook or runtime setting changes |
| `bash ai/install.sh --retrieval-only` | Refresh global policy, navigation and UI skills, and sourced shell integration; honors home overrides for those artifacts and saved Codex PATH, but unregisters retrieval hooks only from the maintained default homes |
| `python ai/hooks/install_guard.py install --agent codex` | Hook-only refresh of the effective Codex home; use an Orca `CODEX_HOME` only with its owner's authorization |
| `bash ai/install.sh --agent-seq-only` | Install or refresh only `~/.local/bin/agent-seq` and run its smoke check; no downloads, profile edits or hooks |
| `bash ai/smoke-test.sh --strict` | Verify the default homes and repository-owned skill paths, including the Codex analysis skill and metadata; ignore local skill additions. Warnings fail; no model or API calls |

### Run a trusted command sequence

After the opt-in install, from the repository root:

```sh
agent-seq run ai/agent-seq/examples/toolchain-checks.json
bash ai/smoke-test.sh --agent-seq-only
```

The [toolchain recipe](agent-seq/examples/toolchain-checks.json) checks the installer
and smoke script syntax, then runs the existing disposable full-install/strict
smoke and retrieval-refresh tests. The [EEE-05 example](agent-seq/examples/verify.json)
expects the repaired fixture as the working directory with its build input already
prepared. Prefer an existing project command if it covers the same checks.

The runner uses the installed `python3`, inherits the caller's working directory,
environment and permissions, and runs only synchronous noninteractive commands.
Version 1 recipes contain ordered steps with unique IDs and literal `argv` arrays.
The runner checks the whole recipe before running anything and does not invoke a
shell implicitly. Review and authorize the recipe first: this is not a sandbox.
Do not include secrets in arguments, which appear in status records.

Child diagnostics stream unchanged; `agent-seq `-prefixed JSON records on stderr
report each result. Validation and launch errors exit 125 with different records;
failed children propagate their exit code, and signal interruptions exit nonzero.
There are no retries, rollbacks, timeouts or process-tree supervision. Require a
terminal exit of 0 and observable evidence for all steps and `complete`. Collect
yielded native sessions; truncated output is not proof that verification passed.

The maintained shell PATH exposes `~/.local/bin` to terminal and Claude Code
launches that inherit it. Codex can use the default or a selected account profile
when its saved or inherited command PATH includes that directory. The opt-in
installer does not change either client's PATH; inspect the actual tool environment
if lookup fails. From an agent, explicitly select the reviewed recipe and run the
same command in the intended working directory. Nothing auto-selects recipes.

The writing guidance from `natural-article` now lives in `html-compose`.
Refresh with `--docs-only`. The installer does not delete older skill copies;
if you previously installed `natural-article`, remove or move its directory
out of each client's skill search paths once you've checked for local edits.

For the optional Codex footer with an absolute context count and split token
totals, run `codex mcp add dotfiles-statusline -- python3 -u "$HOME/.config/dotfiles/codex_statusline.py"`
after installation. Run `codex features enable tui_extensions_statusline`,
restart Codex, and select **Dotfiles status line** in `/statusline`. The input
total excludes cache reads. Choose **Default status line** to switch back.

Retrieval-only refresh preserves effort, native permissions and unrelated
hooks. It does not reinstall Smart Read; see its
[installation guide](smart-read/README.md#installation). The
[read-only startup correction](OPTIMIZATION-RESEARCH.md#dep-09-packaged-startup-verification)
is already installed and verified with the packaged CLI in the native macOS
read-only sandbox. Active `??` evidence delivery has not been rechecked.
The full installer sets Medium effort in the default profiles; that is not a
report of the current installed setting. The [installed-state inventory](INVENTORY.md#agent-runtimes)
records the distinction. `??` sets its own Medium override and read-only
sandbox. Set any different intent at session start, rather than invalidating
a warm prompt prefix through a mid-thread settings change.

Startup settings suppress Codex's automatic skills catalog. Its configured
2,000-token budget applies to the catalog, not explicit skill bodies. Claude
has an 8,000-character skill-listing budget. Discovery does not load a
procedure or run a helper. Explicit skills and deferred tools remain available.
Except for Ponytail, the installer leaves plugin selections alone and preserves
unmanaged hook commands even within a shared group.

## Permissions

Review the full-install defaults before exposing local files or credentials
to an agent. These settings are **not required by Configuration C**.

- **Codex:** full setup selects `:danger-full-access` and no approval prompts
  (`never`). Native commands can access anything the user account can access.
  Review new or changed hooks in `/hooks`; starting a new session is necessary
  for permission changes to take effect.
- **Claude:** full setup selects `dontAsk` and disables the Bash sandbox, with
  explicit allows including Bash, Read and file editing. File tools may
  write outside working directories. Bare-name deny rules in
  [the config helper](agent_config.py) remove selected built-ins from the
  prompt. Review the effective profile, managed settings and hook trust.

Neither the guard nor a retrieval budget substitutes for native permissions.
Historical benchmark profiles and isolation settings are not everyday
installation inputs.

## Context safeguards

Resume natively while the cache is warm. For handoffs or long idle gaps,
use the client checkpoint and pitstop skills. `checkpoint focus TEXT`
creates a separate focused handoff; use the ID it prints in the fresh chat.
A newer ordinary prompt can make a checkpoint stale. Checkpoints are private
local files under `~/.local/state/idle-compact/`; inspect the relevant record
rather than resuming an unrelated or stale task.

The Codex prompt hook and Claude status line recommend same-thread
compaction near quota limits on large contexts. Codex emits a UI warning,
while Claude formats the status line from stdin without opening the
transcript. Neither injects `/compact`. The installer disables Claude's native
idle compaction, not ordinary auto-compaction. When an armed idle checkpoint
reaches its deadline without intervening activity, it may use a native
headless fork, which can consume inference. If the fork fails or the host
sleeps past cache expiry, checkpointing falls back to local excerpts.
SessionEnd can save excerpts without a fork; a saved checkpoint alone is
not evidence of child inference.

## Local diagnostics

For owner-directed optimization research, use the separate
[directed exploration route](OPTIMIZATION-OPERATIONS.md#directed-exploration).
It does not require a naturally observed incident or proven payback to explore
one bounded hypothesis. It does not authorize changes to this toolchain.

When ordinary engineering surfaces a lead, start with the
[inference-free Agent Feedback screen](OPTIMIZATION-OPERATIONS.md#inference-free-screening):
one compact repository report for the shortest useful window, from a terminal
outside any agent session. This is not a scheduled review.

When you want an agent to help review a report, explicitly select
[`agent-feedback-analysis`](skills/agent-feedback-analysis/SKILL.md) (`$` in Codex, `/` in Claude). Pass
the existing report or a selected reference to avoid another scan. Fresh
screening is account-wide unless you explicitly request a repository. The skill
reads the [operating guide](OPTIMIZATION-OPERATIONS.md) at
`$HOME/dotfiles/ai/OPTIMIZATION-OPERATIONS.md` from any directory. It ranks
leads and can inspect one incident before deciding whether the investigation
gate is met. It never authorizes implementation. Manual CLI screening remains
the inference-free option.

Use `token-profiler codex` or `token-profiler claude` for saved usage
(`short` for a compact view, `sessions` to list sessions). The profiler
does not make model requests. Its programmatic call counts describe source
call sites, not proven tool executions. Treat JSON reports as private:
they can include local paths and commands.

Use `agent-feedback locate REF` to navigate one selected private transcript
reference, or `agent-feedback scan --exec-trace PATH` to inspect an already
saved native Codex export. A flag does not prove delivery, sufficiency, or
that the operation was unnecessary.

When reviewing a saved Codex `exec --json` export for a failed Python test
invocation followed by a different interpreter form, use:

```bash
agent-feedback scan --exec-trace export.jsonl --repair-candidates
```

The opt-in report pairs adjacent serial `unittest` calls with matching literal
runner arguments, structured failure then success, and a positive reported
test count. A candidate is a lead, not a verified repair: the export does not
establish either call's effective worktree or environment, or what caused the
different outcome. Before reusing it as operational knowledge, verify both
forms independently against unchanged inputs in a known worktree and
environment, and confirm the same tests ran. Check `agent-feedback scan --help`
for local support.

The installer registers this repository for
metadata-only hooks in the default homes. Additional worktrees opt in with
`agent-feedback-install-hooks`. This scopes accepted rows, not native process
launches: registered hooks may dispatch outside the opted-in worktree, and the
collector rejects those events before opening SQLite. Registration alone is not
proof of dispatch. Local scans do not depend on collection, but do not replace
hook-specific permission, failure, lifecycle and gap evidence used by
`report` and `analyze/propose --hooks`. Retained events do not show rejected
dispatches or blocking time. Keep continuous collection unless the owner
explicitly accepts reduced coverage.

### Codex Feedback SessionEnd maintenance

The default Codex home and the inspected Orca home already declare 3 s for
the owned Feedback SessionEnd handler. Codex 0.173.0 discovers both at 3 s
without a clamp warning, and the installed installer preserves 3 s. No
configuration or package repair is needed. Discovery and matching configured
trust hashes do not prove collection: the old no-model unsubscribe fixture
did not dispatch on 0.173.0. To confirm collection, check for a scoped
SessionEnd row from an ordinary session or use a supported native fixture.
See the [recovery results](OPTIMIZATION-RESEARCH.md#remaining-optimization-recovery).

If 10 s drift returns, obtain owner approval and close the affected clients
and config editors. The correction removes a warning, not measured latency.
In the selected home's `hooks.json`, identify exactly one `SessionEnd` handler
whose `agent-feedback:` marker matches the original checkout and whose command
is the Codex metadata collector for that scope. Stop if it is ambiguous or no
longer matches the verified shape. Using the maintained
[strict reader and atomic backup/write helpers](agent-feedback/src/agent_feedback/install_hooks.py),
change only that handler's `timeout` from 10 to 3 in place. Keep its key, order,
command, file mode, unrelated settings and trust state. Check the diff and native
discovery before reopening normal sessions; if the hook needs review, use native
trust review, never a bypass. Roll back by reversing only the field against the
current file after revalidating ownership. Keep the private backup; do not
restore it over intervening edits.

Do not rerun full setup for this correction. If the installed installer
reintroduces 10 s on a disposable merge, its refresh is a separate decision.
Orca changes require separate authorization; leave Claude and idle
registrations alone.

## Retrieval benchmarks

The [benchmark runner](hooks/benchmark.py), [scorer](hooks/benchmark_oracle.py)
and [regression tests](test_retrieval_guard.py) are maintained development
infrastructure, not startup hooks. They retain native verification evidence
and enforce fixture-specific correctness separately from observed test
completion. Historical launchers and rejected configurations are not
operational entry points. See the [research record](OPTIMIZATION-RESEARCH.md)
for their frozen revisions, measurements and archive references. The
[archived Codex 0.172.0 timing arm](OPTIMIZATION-RESEARCH.md#category-specific-runtime-reassessment)
applied `analytics.enabled=false` and reduced median exit time from 5.095 s
to 0.048 s with egress blocked. The maintained generic runner does not
apply it. Treat it as a fixture measurement control, not a demonstrated
production saving or authorization to change global or installed settings.
