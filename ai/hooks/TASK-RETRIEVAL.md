# Opt-in retrieval task

Use a fresh private home and fresh native profiles for **one read-only discovery
task**. Do not install this mode in ordinary profiles. The tested versions are
Codex **0.177.4** and Claude Code **2.1.347** on macOS; these pins do not change
the ordinary guard's version checks.

An owner selects one canonical Git working-tree root, a result cap and an
estimated snippet budget. A parameterized task lets the agent choose queries and
paths within a selected source directory. Exact tasks instead select one file
and one query. Neither form executes or rewrites commands, or returns an allow
decision. Native permissions, including prompts and denials, still apply.

| Configuration | Policy in the selected profile | Task hooks |
|---|---|---|
| Ordinary Configuration C | Default, no task policy | None |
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

To return to Configuration C, close the task session and launch normally from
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
