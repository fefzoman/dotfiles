# Research 8, Phase C2: Claude request capture

## How the requests were captured

No model inference was run and no credentials were used. The data is in
[claude-prefix-inventory.json](claude-prefix-inventory.json), from
[claude_capture.py](scripts/claude_capture.py), [recorder.py](scripts/recorder.py)
(new Messages mode) and [inventory.py](scripts/inventory.py). Raw bodies stay
private in `research-8/claude/captures/20261130T201136Z/`.

| Setup | Value (`config`) |
|---|---|
| Client | Official Claude Code 2.1.332 `linux-arm64`, SHA-256 `50c305fc…`, matching the release manifest |
| Isolation | Phase 2's container: `--network none`, Research 7 seccomp, uid 1000, verified fixture `4ccf11e` |
| Profile | Rebuilt from `ai/agent_config.py` constants (18 denied tools, the context-trim environment, skill overrides, the 8,000-character budget, Medium effort) plus the repository `CLAUDE.md`, `system-prompt.md` and four shared skills. `~/.claude` was not copied |
| Plugin | The installed public Ponytail 5.3.3, loaded with `--plugin-dir` |
| Invocation | The production wrapper's `--system-prompt-file`, plus `-p --model claude-opus-5-5 --output-format json` and the same neutral prompt as Phase 2 |
| Endpoint | `ANTHROPIC_BASE_URL` set to the loopback recorder, with a dummy `ANTHROPIC_API_KEY` |
| Traffic | `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC`, `CLAUDE_CODE_DISABLE_TERMINAL_TITLE`, `DISABLE_AUTOUPDATER` and `CLAUDE_CODE_SKIP_PROMPT_HISTORY` set |

Name sources:

- **Flags:** pinned `claude --help`. `--system-prompt-file` is named in its
  `--bare` text and is what the production wrapper uses.
- **Environment variables:** `code.claude.com/docs/en/env-vars.md`.
- **Pinned-version check:** every name, plus `skillOverrides` and
  `enabledPlugins`, appears in the pinned binary.

### Which request was used

In `capture` mode, Claude follows the 400 reply with retries and then a
fallback: three requests with deferred tools (`ToolSearch`), then three with
all tools loaded upfront. The docs describe that fallback for gateways that
reject tool search.

The inventory uses the **first** request, which is the production shape
against Anthropic. In `complete` mode the client sent exactly one request
and exited 0.

## Baseline components (`local-estimate`, tiktoken 0.14.0 `o200k_base`)

The first request totals **7,013** tokens. The repeat was identical.
Anthropic's tokenizer differs from o200k, so these are relative sizes only.

| Component | Tokens |
|---|---:|
| `role: system` message (deferred-tool list, skills and agents listings, context) | 1,715 |
| `Agent` tool | 1,176 |
| First user message `<system-reminder>` (`CLAUDE.md` policy, fixture `CLAUDE.md`) | 1,101 |
| `Bash` / `Read` / `Skill` / `ToolSearch` / `Edit` / `Write` tools | 937 / 472 / 410 / 343 / 217 / 142 |
| System blocks (custom system prompt 334, two headers 41) | 375 |
| Request parameters, placeholder tool, prompt | 125 |

## Control deltas against baseline (`local-estimate`)

| Arm | Δ tokens | Removed or changed |
|---|---:|---|
| `--permission-mode plan` (read-only candidate) | **+1,514** | plan-mode instructions and parameters added |
| `--disallowedTools Agent` | −1,508 | `Agent` tool and agents listing |
| `--disallowedTools WebSearch WebFetch` | −6 | already deferred behind tool search |
| `--disallowedTools Edit Write` | −359 | both tool schemas |
| `--strict-mcp-config` | 0 | the baseline had no MCP servers |
| No Ponytail plugin | −451 | Ponytail skill listing |
| `--disable-slash-commands` | −1,503 | `Skill` tool and the whole skills listing |
| `SLASH_COMMAND_TOOL_CHAR_BUDGET=2000` | 0 | the listing already fits |
| All (with plan mode) | −1,818 | plan mode offsets part of the savings |

## Phase C2 rule

The rule passes when components unused in read-only scope and removable by
documented config total ≥ 2,000 `local-estimate` tokens.

**Unused in read-only scope and removable:** `Agent` (1,508), `Edit`/`Write`
(359) and the web tools (6), **1,873 tokens in total. That is below the
threshold, so CL1 closes at C2 under the predeclared rule.**

Not counted:

- **Skills (1,503).** `navigation-retrieval` is retrieval guidance that
  read-only work uses, and `--disable-slash-commands` removes all skills
  at once. Turning off individual unused skills through `skillOverrides`
  was not measured.
- **Ponytail (451).** It is a deliberate production choice.
- **Plan mode (+1,514).** As a read-only surface it would *add* context.

## Production context not reproduced here (observation, not a finding)

Production's measured fixed context (C1, under ~19.9k `provider`) is far
above this capture's 7,013 local tokens. Tokenizer differences alone are
unlikely to explain that. Content that only an authenticated production
session carries was absent here:

- MCP server instructions and deferred tool names for claude.ai connectors
  (present in production sessions, not in this capture);
- Ponytail's Node.js `SessionStart` context (mode banner and codebase map);
  the capture image has no Node;
- auto-memory and registered hooks;
- three private skills.

None of these were measured, and closing CL1 doesn't cover them. Sizing
them needs either an authenticated capture or provider counts with an
isolated login, which is a C3-style approval decision.

## Limitations

- Local counts are not Anthropic tokens.
- The first request is a client-side production shape, inferred from the
  fallback the docs describe.
- Production uses OAuth, not an API key, and runs on macOS rather than
  Ubuntu.
- One capture per arm, plus an identical repeat.
