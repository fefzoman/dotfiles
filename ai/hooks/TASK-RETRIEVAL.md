# Retrieval guard

## Ordinary sessions

The maintained default homes use hook-inactive Configuration C. Setup and
`--retrieval-only` remove only managed retrieval hooks from `~/.codex`
and `~/.claude`. They leave Smart Read and the advisory retrieval policy
in place. To apply and verify just that part of the refresh, close the
clients, run these from the checkout, then restart:

```sh
env -u CODEX_HOME -u CLAUDE_CONFIG_DIR python ai/hooks/install_guard.py remove
env -u CODEX_HOME -u CLAUDE_CONFIG_DIR python ai/hooks/install_guard.py doctor --inactive
```

Removal leaves the shared private policy unchanged: another profile may
still reference it. The managed refresh does not touch Orca registration,
native trust, credentials, model, effort, or permissions.

## Optional mixed enforcement

The hook-only manager honors `CODEX_HOME` and `CLAUDE_CONFIG_DIR`.
Fresh policy files start at `mode: "off"`. To opt in, set `mode: "auto"`
in the private policy and run `python ai/hooks/install_guard.py install`
for the intended homes only. Check for other profiles that already share
that policy before editing it. Explicit install replaces owned
`dotfiles-retrieval-guard` definitions with `retrieval-guard`,
deduplicates entries and preserves unrelated hooks and policies. The next
maintained default-home refresh will unregister them again. Close old
processes and restart. Review and trust the specific new or changed
definitions in Codex `/hooks`; Claude uses its normal hook and workspace
controls. Neither registration nor `doctor` grants trust.

When enabled, on startup and supported native resume/reset events, a hook
recomputes the Git worktree from the native cwd and supplies the absolute
Smart Read commands, repo-relative path syntax and enforced restrictions.
It sends no task query and runs no retrieval. In non-Git directories it
reports no worktree. A missing/replaced executable disables guidance until
refresh; install/doctor check CLI capability with `search --help` (Smart
Read does not expose a version flag). Unsupported agent versions are not
registered. Doctor reports those separately from native trust.

In a Git worktree, opt-in mixed enforcement checks:

| Operation | What the hook checks |
|---|---|
| Smart Read search | Recognized standalone calls must use `--lexical --path PATH -k 5 --max-tokens 1024 -- 'QUERY'` (factory caps; lower positive values accepted). Use an existing supported source file or subdirectory ending in `/`, relative to the Git root. No root, globs, traversal or symlinks in the filter. The hook denies recognized agent indexing; it does not run Smart Read. |
| Exact search | Recognized `rg` and native Grep/Glob calls may not target the entire worktree or a parent. Select a file or subdirectory; an implicit path uses the native cwd. |
| Direct inspection | Recognized unrestricted `cat`, `nl`, `sed -n …p`, native Read, and the `rg -n '^' FILE` whole-file equivalent are denied over 4,096 bytes of in-tree source/docs. Simple numeric `sed -n FIRST,LASTp FILE` and native Read limits may request at most 100 lines. A shell denial shows a bounded command for the file, including `tail -n 100 FILE` when evidence is at the end. |
| Structure, editing and verification | Outline, structural navigation, editing and test execution remain native. |

The model still selects the evidence route. Use lexical discovery for
unknown implementation, not as a mandatory first step or sole source of
evidence. The hook checks operation arguments, not intent. It does not
track a session-wide budget or count lines or read source to decide.

The owner can add entries to `repositories` in the existing private
`~/.config/dotfiles/retrieval-guard/retrieval-policy.json` (0600). For example:

```json
"repositories": {
  "/absolute/canonical/worktree": {
    "path_prefix": "src/lookup/",
    "search_results": 3,
    "snippet_budget": 512,
    "read_max_lines": 12,
    "enforce": true
  }
}
```

Keys name actual Git working-tree roots, not Git remotes. Omitting
`path_prefix` selects the entire worktree. Search limits inherit the
top-level policy. `enforce: true` selects the pre-existing strict
restriction, not the ordinary mixed checks; otherwise `path_prefix`
is a scope suggestion. A strict component is deliberately
retrieval-only: start or execute inside that working directory to use it.
Matched edit, exact-search, verification and other commands there are
denied; place only dedicated retrieval workspaces or components under
strict policy. The strict grammar
is the parameterized grammar below, with repo-relative search filters
and an absolute filename for the optional bounded `/usr/bin/sed` read.
Run `install` after changing policy to update hook registration, then restart.

PreToolUse uses the native event cwd and rechecks the current Git root;
it does not reuse startup scope or infer intent from the prompt. A nested
worktree does not inherit its parent's contract. A stale or symlinked
component is not reused. Existing conversation history can retain prior
guidance: it applies only to the stated worktree, and the latest startup
description takes precedence. Switching workdirs within a running session
does not push new guidance; the next native start/resume recomputes it.
Native permissions still decide all calls that the guard does not deny.
Codex can fail open on a hook timeout. One authenticated `nl -ba activate.sh`
ran despite active registration; the original run did not retain the hook
completion needed to attribute the miss. Captured native replays blocked both
the implicit and explicit workdir forms. Automatic mode also does not turn
unexpected hook failure into a profile-wide Claude denial. Neither mode
mediates unhooked tools, command internals, or existing shell processes.
Compound commands, dynamic words, wrappers, unrecognized option forms
and alternate executables can fall outside the recognizer. Source checks
are metadata-only, so aliases, symlinks, unlisted file extensions and
long individual lines can escape read limits. Smart Read can read files
outside its result filter while refreshing its cache.

Use the removal command above for the defaults, or select an authorized
external home and pass `remove --agent codex` or `remove --agent claude`.
See the [research closeout](../OPTIMIZATION-RESEARCH.md#default-mixed-enforcement-closeout)
for why default activation was rejected.

### Advisory baseline verification (commit `74f79da`)

- Default Codex and Claude homes were refreshed with the hook-only manager;
  a second install made no changes. That revision's installed policy was advisory with
  no strict scopes. Orca was not deployed.
- Claude Code 2.1.347 emitted one successful native `SessionStart:startup`
  response with `/Users/odobrynin/dotfiles`, the installed absolute Smart Read
  path, and `--lexical --path PATH -k 5 --max-tokens 1024`. The hook response
  was logged 504 ms after native hook-start dispatch, with other startup hooks
  running concurrently. The subsequent model request stopped at the existing
  `no_credential` authentication error.
- Codex 0.177.4's ordinary TUI listed `dotfiles-retrieval-guard` as new and
  awaiting review. No trust was granted during verification. An authenticated
  `codex exec` without hook trust completed lexical search, scoped exact
  search, and a bounded source read, but did not receive the startup description.
  A separate disposable-repo run edited a Python file and passed its assertion;
  the native workspace-write sandbox rejected an out-of-workspace write.
  The emitted Smart Read syntax was also run directly and returned only scoped
  hits.
- The exact registered startup commands, replayed locally five times per
  profile, each emitted one 234-byte description (66 tokens via
  `token-count`). Median elapsed process time including Python and Git was
  87 ms for both profiles (83–157 ms overall, rounded). This is not a
  before/after estimate of full client startup latency.
- Disposable-profile checks exercised install, refresh, rollback, strict
  workdir and nested-repo boundaries, stale scope and executable handling,
  and unchanged permissions. Live strict dispatch and authenticated Claude
  tool calls were not verified in these profiles.

## Opt-in retrieval task

Use a fresh private home and fresh native profiles for **one read-only discovery
task**. Do not install this mode in ordinary profiles. The tested versions are
Codex **0.177.4** and Claude Code **2.1.347** on macOS; these pins do not change
the legacy static-index and telemetry version checks.

An owner selects one canonical Git working-tree root, a result cap and an
estimated snippet budget. A parameterized task lets the agent choose queries and
paths within a selected source directory. Exact tasks instead select one file
and one query. Neither form executes or rewrites commands, or returns an allow
decision. Native permissions, including prompts and denials, still apply.

| Configuration | Policy in the selected profile | Task hooks |
|---|---|---|
| Configuration C (rollback) | `mode: "off"` | None |
| Description only | `mode: "task"`, `path_prefix`, `enforce: false` | `SessionStart` |
| Parameterized enforcement | `mode: "task"`, `path_prefix`, `enforce: true` (default) | `SessionStart`, `PreToolUse` |
| Exact-task enforcement | `mode: "task"`, `path` and `query` | `PreToolUse` |

## Configure and start

Set `GUARD` to the checked-out manager (the example assumes the dotfiles
checkout is in `~/dotfiles`). Run from the repository you want to investigate.
Use a trusted Smart Read installation; do not copy active configuration or
credentials into this home.

```sh
GUARD="$HOME/dotfiles/ai/hooks/install_guard.py"
TASK_ROOT=$(git rev-parse --show-toplevel)
TASK_HOME=$(mktemp -d "$HOME/.retrieval-task.XXXXXXXX")
TASK_DIR=$TASK_HOME/.config/dotfiles/retrieval-guard
mkdir -p -m 700 "$TASK_DIR"
```

### Choose description only or parameterized enforcement

Set `ENFORCE=false` for description only or `ENFORCE=true` for enforcement.
Set the directory prefix and limits before writing the policy. The script below
writes data only; it runs neither retrieval nor a model.

```sh
ENFORCE=true
TASK_SCOPE=ai/hooks/
TASK_RESULTS=3
TASK_TOKENS=1024
TASK_READ_LINES=12
python3 - "$TASK_DIR/retrieval-policy.json" "$TASK_ROOT" "$TASK_SCOPE" \
  "$(command -v smart-read)" "$ENFORCE" "$TASK_RESULTS" "$TASK_TOKENS" "$TASK_READ_LINES" <<'PY'
import json
import os
import sys

file, root, scope, executable, enforce, results, tokens, lines = sys.argv[1:]
task = {"root": root, "path_prefix": scope, "smart_read": executable,
        "enforce": {"true": True, "false": False}[enforce], "read_max_lines": int(lines)}
policy = {"schema": 1, "mode": "task", "rules": [], "search_results": int(results),
          "snippet_budget": int(tokens), "large_read_bytes": 12000,
          "telemetry": False, "post_tool_use": False, "task": task}
with os.fdopen(os.open(file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as stream:
    json.dump(policy, stream, indent=2)
    stream.write("\n")
PY
```

Both settings deliver the same syntax and limits via the native `SessionStart`
hook. Only the enforcing setting checks matched calls. Give the agent the
engineering task, not a query or command. The description covers:

- Use the configured absolute Smart Read executable and its `search` operation.
  Supply one nonblank query, explicit `--lexical`, `--path`, `-k`, and
  `--max-tokens`. Only `--diagnostics` is optionally accepted. Result and token
  caps are positive and must not exceed the policy values. Use `--` before a
  query that starts with a dash.
- A path must start with the configured directory prefix, including its final
  slash. Select an existing directory with a trailing slash, or a regular
  supported source file. Smart Read uses **literal prefix matching** even for
  a file-shaped filter; it can return other in-scope paths with that prefix.
  Absolute paths, globs, symlinks in the selected path, `.`, `..`, and repeated
  slashes are rejected. The native workdir must equal `root`.
- If the owner sets `read_max_lines`, a supporting read may use
  `/usr/bin/sed -n FIRST,LASTp RELATIVE_FILE` for one regular in-scope source
  file. The inclusive range may be no larger than the configured limit (at most
  50). Zero or omission disables the read.
- Use one static command, quoting a whole argument when needed. Shell
  composition, expansions, environment assignments, and duplicate options are
  not accepted. Pass `--path value` or a single `--path=value` word, not a
  concatenation of quoted and unquoted fragments.

This fits discovery of an unknown implementation in a known component, such as
how the retrieval hooks handle telemetry file protection. It does **not** fit
the historical VSCodium activation question: at `6d6f3c7`, bounded direct reads
and scoped exact search covered the wiring and manual steps; the tested lexical
routes did not. Leave that task in Configuration C.

### Existing exact policy

For a preselected exact operation, replace `path_prefix`, `read_max_lines`, and
`enforce` in the policy with `"path": "ai/hooks/retrieval_guard.py"` and an
explicit `query` string.
Optionally add `"read_lines": [216, 222]` for an exact citation check on baseline
`6d6f3c7`. Do not mix exact and parameterized fields.

### Register and run

Preserve your native permissions or choose stricter ones. For the dedicated
Codex profile (`$TASK_HOME/.codex/config.toml`), use a read-only sandbox and no
login shell. The `never` approval policy below disallows escalation; it does not
grant extra permissions. Leave MCP servers and plugins unconfigured.

```toml
sandbox_mode = "read-only"
approval_policy = "never"
allow_login_shell = false
web_search = "disabled"
```

For the dedicated Claude profile (`$TASK_HOME/.claude/settings.json`), enable its
native sandbox without automatic approvals, and deny writes to the task root:

```json
{
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "autoAllowBashIfSandboxed": false,
    "filesystem": {"denyWrite": ["/absolute/path/to/selected/repository"]}
  }
}
```

Create only the profile settings files you need, then register and inspect the
hooks. `doctor` prints the task mode, scope, limits, and startup text (or the
literal exact-task command). It cannot verify native trust.

```sh
chmod 600 "$TASK_DIR/retrieval-policy.json"
env HOME="$TASK_HOME" CODEX_HOME="$TASK_HOME/.codex" CLAUDE_CONFIG_DIR="$TASK_HOME/.claude" python3 "$GUARD" install
env HOME="$TASK_HOME" CODEX_HOME="$TASK_HOME/.codex" CLAUDE_CONFIG_DIR="$TASK_HOME/.claude" python3 "$GUARD" doctor
```

Authenticate the dedicated profile only if needed; use the relevant pair:

```sh
env HOME="$TASK_HOME" CODEX_HOME="$TASK_HOME/.codex" codex login
env HOME="$TASK_HOME" CODEX_HOME="$TASK_HOME/.codex" codex login status
env HOME="$TASK_HOME" CLAUDE_CONFIG_DIR="$TASK_HOME/.claude" claude auth login
env HOME="$TASK_HOME" CLAUDE_CONFIG_DIR="$TASK_HOME/.claude" claude auth status
```

Launch from the canonical `TASK_ROOT`. In Codex review and trust the registered
hooks via `/hooks`; in Claude review the hooks and trust the repository.
Start a fresh session after trust or policy changes. Only in exact mode give
the agent the literal command printed by `doctor`. Do not add background
execution or a custom timeout to matched Bash calls. The Claude command below
separately narrows the native tool inventory; this is not a guard permission
grant.

```sh
env HOME="$TASK_HOME" CODEX_HOME="$TASK_HOME/.codex" codex -C "$TASK_ROOT"
cd -- "$TASK_ROOT"
env HOME="$TASK_HOME" CLAUDE_CONFIG_DIR="$TASK_HOME/.claude" claude --tools Bash --strict-mcp-config
```

To return to ordinary operation, close the task session and launch normally from
your original shell without the per-command environment overrides:

```sh
codex -C "$TASK_ROOT"
cd -- "$TASK_ROOT"
claude
```

To also unregister the task hooks from the dedicated profiles, run:

```sh
env HOME="$TASK_HOME" CODEX_HOME="$TASK_HOME/.codex" CLAUDE_CONFIG_DIR="$TASK_HOME/.claude" python3 "$GUARD" remove
```

Removal keeps the policy and login. To change modes in a dedicated profile,
close its sessions, edit `task.enforce`, then run `install` and `doctor` again.

## Coverage and failure behavior

- In enforcement mode, a live hook denies other invocations of matched tools, including
  unsupported commands and different spellings. This is intentional denial, not
  semantic equivalence or redirection. Codex matches `Bash` and `apply_patch`;
  Claude matches `Bash`, `Read`, `Grep`, `Glob`, `Edit`, `Write`, and
  `NotebookEdit` when exposed. Native controls verified Bash on both, a Claude
  `Read`, and nested Codex Bash including a changed execution directory.
- The guard cannot make a model issue the selected call, or require a retry.
  An out-of-contract attempt can cost an extra tool call and response round.
- The path filter limits **emitted lexical paths**, not every internal file
  Smart Read touches while refreshing its repository cache. The task does not
  pin a Git revision, cap repeat calls, or freeze the working tree. Use a
  trusted, stable snapshot and native filesystem restrictions for inaccessible
  data. The guard does not audit descendant aliases, Git environment overrides,
  the backend cache, or filesystem changes between validation and execution.
- Policy/schema errors handled by the guard block with exit 2. Claude also
  blocks hook crashes and timeouts with `onFailure: "block"`. A crashed,
  missing, or timed-out Codex hook can let a normally permitted call proceed.
  Don't rely on this mode where that failure behavior is unacceptable.
- This is not complete mediation. It cannot control unhooked tools, inherited
  external capabilities, shell subprocess internals, or existing command
  sessions. No claim is made for Claude's interactive Code Mode. Keep the
  task's tool inventory and native sandbox narrow independently of the hook.
