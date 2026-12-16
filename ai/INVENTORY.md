# AI toolchain inventory

See [optimization targets](OPTIMIZATION-TARGETS.md) for the primary metrics and
functional contracts of the ten inventory categories. This inventory remains
a dated snapshot of capabilities, not a current performance assessment.

| Component | Category | Purpose | Source | Client | Status | Activation |
|---|---|---|---|---|---|---|
| Codex CLI | Runtime | Native coding agent | [Installer](install.sh) | Codex | ACTIVE, EXTERNAL | User launches CLI; default or Orca account home |
| Claude Code CLI | Runtime | Native coding agent | [Installer](install.sh) | Claude | AVAILABLE, EXTERNAL | User launches CLI; local auth status reports signed out |
| Orca account profile | Runtime | Selects Codex home outside installer ownership | External launcher | Codex | ACTIVE, EXTERNAL | Current shell exports `CODEX_HOME` |
| Native search/read | Retrieval | Search paths/text and read source | Client tools and shell interface | Both | AVAILABLE | Model-selected; see matrix for differences |
| Native web retrieval | Retrieval | Discover and retrieve external evidence | [Client web tools](#native-web-retrieval) | Both | AVAILABLE, EXTERNAL | Model-selected when the client offers the tool; effective availability depends on profile and provider |
| ripgrep | Retrieval | Exact, regex and filename search | [macOS](../base-macos.sh), [Linux](../base-linux.sh) base setup | Both | AVAILABLE, EXTERNAL | Scoped CLI call; also underlies Claude Grep |
| sed | Retrieval | Read raw line ranges | OS | Both | AVAILABLE, EXTERNAL | Explicit bounded shell call |
| Smart Read lexical and outline | Retrieval | Behavior discovery and file structure | [Smart Read](smart-read/README.md) | Both | AVAILABLE | Explicit CLI; lexical is the default search mode |
| Smart Read dense modes | Retrieval | Local vector or hybrid search | [Model adapter](smart-read/smart_read_models.py) | Both | OPTIONAL | Explicit mode and valid local index; coverage unverified |
| Smart Read previews | Retrieval | Balanced/Quality ranking and evidence candidates | [Preview implementation](smart-read/smart_read_preview.py) | Both | EXPERIMENTAL | Explicit profile; required assets/coverage not verified |
| ast-grep | Retrieval | Syntax matching and outlines | [Structural reference](skills/navigation-retrieval/references/structural-search.md) | Both | AVAILABLE, EXTERNAL | CLI or Smart Read outline backend |
| Local LSP | Retrieval | Definitions and references at a source position | [Neovim helper](skills/navigation-retrieval/scripts/lsp.lua) | Both | AVAILABLE | Explicit headless Neovim call; servers are external |
| navigation-retrieval | Skill | Route and verify unfamiliar retrieval | [Skill](skills/navigation-retrieval/SKILL.md) | Both | AVAILABLE | Load relevant reference on demand; all inspected homes |
| html-compose | Skill | Compose and verify HTML documents, lessons, and diagrams | [Skill](skills/html-compose/SKILL.md) | Both | AVAILABLE | Installed in both default homes; use for HTML deliverables |
| ui-engineering | Skill | Library-first implementation and UI verification | [Skill](skills/ui-engineering/SKILL.md) | Both | AVAILABLE | Explicit request; all inspected homes |
| agent-feedback-analysis | Skill | Rank compact Agent Feedback leads and triage at most one incident | [Skill](skills/agent-feedback-analysis/SKILL.md) | Codex | AVAILABLE | Explicit `$agent-feedback-analysis`; shared Codex skill root |
| pick-ui-library | Skill | Select component-library candidates | [Vendored reference](skills/ui-engineering/references/pick-ui-library/SKILL.md) | Both | AVAILABLE | On-demand nested reference; separate default-home copies are unmanaged |
| adaptive-context-hierarchy | Skill | Audit and maintain scoped agent documentation | [Skill](skills/adaptive-context-hierarchy/SKILL.md) | Both | INACTIVE | Tracked; not in inspected skill roots or installer |
| brainstorming | Skill | Explore design and requirements before implementation | [Skill](skills/brainstorming/SKILL.md) | Both | INACTIVE | Tracked; not installed by this repository |
| writing-plans | Skill | Write implementation plans | [Skill](skills/writing-plans/SKILL.md) | Both | INACTIVE | Tracked; not installed by this repository |
| checkpoint | Skill | Record a manual handoff, optionally focused | [Codex](codex/checkpoint/SKILL.md), [Claude](claude/checkpoint.md) | Both | AVAILABLE | Explicit skill or slash command |
| pitstop | Skill | Resume from a private checkpoint | [Codex](codex/pitstop/SKILL.md), [Claude](claude/pitstop.md) | Both | AVAILABLE | Explicit skill or slash command |
| Unmanaged local skill copies | Skill | Design, investigation and orchestration | Local skill roots | Both | UNKNOWN, EXTERNAL | Files present; provenance and effective loading unverified |
| Shared agent policy | Policy | Retrieval, verification, authorization and authoring rules | [Canonical policy](__AGENTS.md) | Both | ACTIVE | Native global instruction discovery |
| agent-seq | Runtime | Run trusted, predetermined commands in order and stop on a failed step | [Executable](agent-seq/agent-seq), [recipes](agent-seq/examples/) | Codex, Claude Code, terminal | OPTIONAL | Explicit install to `~/.local/bin`, then explicit recipe selection; no startup injection or autonomous routing |
| Base prompts | Policy | Client-specific model guidance | [Codex](codex-model-instructions.md), [Claude](claude-system-prompt.md) | Both | ACTIVE | Codex setting; Claude Bash wrapper only |
| Project instruction mirrors | Policy | Feature parity and scoped engineering checks | [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md) | Both | AVAILABLE | Native project discovery; no root mirrors tracked |
| Idle checkpoints | Lifecycle | Save/recover context after idle gaps; warn on cache-sensitive changes | [Idle helper](idle_compact.py) | Both | ACTIVE | Registered in all inspected homes; conditional |
| Codex quota warning | Lifecycle | Context/quota advice | [Warning hook](codex/codex_compact_warning.py) | Codex | ACTIVE | Registered on prompt submit |
| Retrieval guard | Lifecycle | Automatic Git-scoped Smart Read guidance, optional persistent strict scopes; legacy observation and specialized task contracts retained | [Guard](hooks/retrieval_guard.py), [manager](hooks/install_guard.py), [activation and rollback](hooks/TASK-RETRIEVAL.md) | Both; auto/task pins: Codex 0.177.4, Claude Code 2.1.347 | ACTIVE | Native hook trust still applies. Default is advisory and does not collect telemetry. Not a sandbox. |
| Feedback collection | Lifecycle | Worktree-scoped metadata | [Hook collector](agent-feedback/src/agent_feedback/hooks.py) | Both | ACTIVE | Registered for this worktree; other worktrees opt in |
| Ponytail | Integration | Compact engineering policy and opt-in review skills | [Marketplace setup](install.sh) | Both | ACTIVE, EXTERNAL | Enabled in settings; current Codex session has full policy |
| UI MCP examples | Integration | Component registry and browser automation | [UI setup](skills/ui-engineering/references/setup.md) | Both | INACTIVE | Disabled in Codex; no matching Claude MCP in inspected configuration |
| Host `code_index` MCP | Integration | External code indexing/navigation | Codex user TOML and host tools | Codex | UNKNOWN, EXTERNAL | Enabled in both inspected homes; dependent repositories scheduled for retirement |
| Other host plugins and MCPs | Integration | Account/app and optional local services | User/client settings | Both | UNKNOWN, EXTERNAL | Mixed settings; see integrations below |
| Token-count | Diagnostics | Estimate UTF-8 text tokens | [Profiler package](token-profiler/README.md) | Both | AVAILABLE | Manual CLI |
| Token-profiler | Diagnostics | Report recorded usage and estimate attribution | [Profiler package](token-profiler/README.md) | Both | AVAILABLE | Manual CLI; no model requests |
| Agent Feedback 0.1.0 | Diagnostics | Compact screening, session coverage audit, native transcript evidence navigation, and separate metadata reporting | [Agent Feedback](agent-feedback/README.md) | Both; saved-export scan and opt-in repair are Codex only | AVAILABLE; accepted installed baseline `bb1b74d` | Manual, inference-free CLI. Repair candidates do not establish worktree or environment equivalence or causality. See the [operational closeout](OPTIMIZATION-RESEARCH.md#agent-feedback-operational-qualification-closeout). |
| Native session traces | Diagnostics | Persistent session JSONL and usage | Native clients | Both | AVAILABLE, EXTERNAL | Native persistence in ordinary sessions; private |
| Native exec/print exports | Diagnostics | Machine-readable execution stream | Native clients | Both | AVAILABLE, EXTERNAL | Explicit headless output options |
| Codex rollout capture | Diagnostics | Inspect reconstructed request payloads | [Profiler guide](token-profiler/README.md#optimization) | Codex | INACTIVE | Optional environment flag; unset in inspected shell |
| Status lines | Diagnostics | Show model, context and/or quotas | [Config helper](agent_config.py), [Claude formatter](claude/claude_compact_statusline.py) | Both | ACTIVE | Native Codex TUI; registered Claude command |
| Retrieval harness and synthetic repositories | Research | Offline replay and gated native comparisons | [Runner](hooks/benchmark.py) | Both | BENCHMARK-ONLY | Explicit invocation with isolated homes |
| Correctness and verification observers | Research | Score behavior separately from observed tests | [Oracle](hooks/benchmark_oracle.py), [fixtures](hooks/fixtures/) | Both | BENCHMARK-ONLY | Runner and offline regression fixtures |
| Native schema smoke and benchmark image | Research | Mock local transport checks and reproducible environment | [Smoke](hooks/native_smoke.py), [image](hooks/benchmark.Dockerfile) | Both; image Codex | BENCHMARK-ONLY | Explicit development use, not the install smoke |
| Research records and archives | Research | Provenance, measurements and decisions | [Research record](OPTIMIZATION-RESEARCH.md) | Both | BENCHMARK-ONLY | Read on demand; private archives not required for ordinary use |
| Installer and profile helpers | Installation | Copy, generate and verify managed files | [Setup](install.sh), [smoke](smoke-test.sh) | Both | AVAILABLE | Run manually; profile changes take effect on restart |
| Bash wrapper and `??` | Installation | Claude prompt injection and read-only Codex answers | [Shell snippet](bashrc-snippet.sh), [definitions](install.sh) | Both | AVAILABLE | Installed and sourced by configured Bash; not assumed in non-interactive shells |
| Runtime and package dependencies | Dependency | Run clients, CLI tools, parsers and diagnostics | [Base setup](../activate.sh), [Smart Read metadata](smart-read/pyproject.toml) | Both | EXTERNAL | Required, optional and research tiers below |

**Basis:** 2026-11-30, macOS ARM64, implementation revision
`322e5292de3169ede35dcc930944d5ff1519aa0c`. Checked executable resolution,
local versions and help, redacted authentication status and settings, managed
copies, and guard registration. Profiles: `~/.codex`, the Orca account home
selected by `CODEX_HOME`, and `~/.claude` (`CLAUDE_CONFIG_DIR` unset). No named
Codex TOML layers or former `~/.codex-work`/`~/.claude-work` homes were found.
This is a local snapshot, not proof of what another launcher or an existing
session loaded. Retrieval guard entries include the later
[2026-12-16 default-home refresh and activation checks](hooks/TASK-RETRIEVAL.md#ordinary-session-verification-2026-12-16).
The inventory is not an instruction input.

**Status:** ACTIVE means installed and enabled for ordinary use, not observed
dispatch; hook rows refer to registration. AVAILABLE means on demand; OPTIONAL
is supported but not required; INACTIVE is disabled, unregistered or not
installed; BENCHMARK-ONLY is evaluation infrastructure; EXPERIMENTAL is not
adopted; UNKNOWN means effective state could not be established. EXTERNAL
identifies outside ownership. Counts use the first status per register row
(compound rows count once): **49** rows — Runtime 3, Retrieval 9, Skill 12,
Policy 3, Lifecycle 4, Integration 4, Diagnostics 7, Research 4, Installation 2,
Dependency 1. By primary status: ACTIVE 10, AVAILABLE 24, OPTIONAL 1, INACTIVE 5,
BENCHMARK-ONLY 4, EXPERIMENTAL 1, EXTERNAL 1, UNKNOWN 3. Another 13 rows carry
EXTERNAL as an ownership qualifier.

## Agent runtimes

The table records the inventory baseline. In the later
[Runtime reassessment](OPTIMIZATION-RESEARCH.md#native-runtime-optimization-closeout),
`/opt/homebrew/bin/codex` resolved through the Homebrew **0.173.0** symlink.
The [recovery check](OPTIMIZATION-RESEARCH.md#remaining-optimization-recovery)
ran that binary in disposable controls and found saved Medium effort in
both Codex homes. Neither check establishes active-session settings or changes
the historical 0.172.0 benchmark pin.

| | Codex CLI 0.172.0 | Claude Code 2.1.332 |
|---|---|---|
| Executable | Observed `/opt/homebrew/bin/codex` from the Homebrew cask; the installer now uses npm `@openai/codex@latest` on macOS and Linux | `~/.local/bin/claude` links to the native versioned executable; an npm copy of the same version also exists but does not resolve here |
| Settings | `$CODEX_HOME/config.toml`, or `~/.codex/config.toml`; `--profile` layers a named file and `-c` provides invocation overrides | `${CLAUDE_CONFIG_DIR:-~/.claude}/settings.json`, plus native project/managed and CLI overrides; no environment-selected or project settings override found here |
| Model/effort | Both homes set `gpt-6.2-sol` / High. Full installer sets Medium, not a model; `??` explicitly uses `gpt-6-sol` / Medium, read-only and approval `never` | Medium, no model pinned in inspected user settings (client selection unverified). Full installer sets Medium; native `--model` and `--effort` override |
| Authentication | Native ChatGPT sign-in reported in both homes; native API-key alternative, not provisioned by ordinary setup | Native account/OAuth or provider credentials; local CLI reports first-party, signed out. No live authentication attempted |
| Permissions | Both homes set `:danger-full-access` / `danger-full-access`, approval `never`; this worktree is trusted on disk. Native narrower sandboxes exist | `dontAsk`, shell sandbox off, outside-working-directory file writes not blocked; explicit allows and bare-name denies in settings. This is not a read-only profile |
| Native modes | Interactive TUI, headless `exec`/JSONL, resume/fork/review, app-server interface | Interactive CLI, print (`-p`) text/JSON/stream-JSON, resume/fork, background and bare modes; bare mode omits normal hook and policy discovery |
| Repository wiring | Base prompt file, shared policy, skills, lifecycle hooks, feedback and local CLIs | Same local CLIs/policy; shell wrapper supplies replacement system prompt unless explicitly overridden. Direct native invocation and VS Code extension do not acquire that wrapper prompt |

Orca selects a home; the full installer does not synchronize it. See
[Operational permissions](TOOLCHAIN.md#permissions) before using these settings.
This inventory does not assert parity for desktop, IDE or hosted variants.

## Retrieval tools

| Route | Input → output and limits |
|---|---|
| `rg` | File/path/glob + literal or regex → matches, positions or filenames. Scope first; `-m` is per file. Ignore rules/binaries can hide evidence. The inspected shell resolves Codex-bundled 15.2.0 first; both Codex saved shell PATHs resolve Homebrew 16.0.0. Claude native Grep's bundled version was not checked. |
| `sed` | System BSD `/usr/bin/sed` (no standalone version verified); `-n 'START,ENDp' FILE` emits unnumbered lines. No syntax, symbol or ignore awareness. |
| Native tools | Codex CLI evidence is shell-backed bounded reads/search, not a separately established Read/Grep API. Claude offers native Read (offset/limit), Glob and Grep, as well as Bash. Client output capture and sandbox rules still apply. |
| ast-grep / `sg` 0.51.3 | Homebrew on macOS, npm on Linux. Tree-sitter patterns/rules and optional language scope → syntax matches or outlines. No import/type/runtime resolution; installed grammars and syntax support matter. |
| Local LSP | Neovim 0.12.6 observed (helper requires 0.11+), clean headless process plus one server per request. File + 1-based line/byte column → up to 20 definition/reference locations. Bash 5.8.1 and SQLLens 0.5.0 via npm; BasedPyright 1.40.2 and clangd 23.1.6 via base tooling. SQLLens is query-local; dynamic Bash sources and cross-TU C++ references can be missed. Empty/timeout is not negative proof. See [LSP contract](skills/navigation-retrieval/references/language-servers.md). |

**Smart Read 0.2.0.dev0.** Installed by `uv tool` in `~/.local/bin`; the
four installed modules match maintained source, including the
[read-only startup fix](OPTIMIZATION-RESEARCH.md#remaining-optimization-recovery).
The installed CLI passed native read-only checks on macOS arm64. Both clients
use the same CLI, not an MCP. `search`, `status` and `index` use the target
Git repository; `outline FILE` works outside it, with ast-grep or built-in
boundaries.
`gain` summarizes local usage estimates.

- **Lexical default:** BM25/FTS5, trigrams and code-aware ranking over tracked
  and non-ignored untracked text (max 512 KB/file; excludes symlinks, binaries
  and non-regular files). Incremental per-repository SQLite under
  `~/.cache/smart-read` or `SMART_READ_CACHE`; unwritable lexical cache falls
  back to in-memory. Per-cache locks can contend. `--path` filters results, not
  initial Git discovery; `--shell-scope` opts into tracked shell scripts/Bats.
  [Offline traces](OPTIMIZATION-RESEARCH.md#dependency-optimization-closeout)
  confirm that ordinary lexical execution does not load the installed
  FastEmbed, NumPy, ONNX Runtime or tokenizers packages.
- **Evidence:** five results by default, at most 40 source lines per hit;
  implicit lexical output budget 4,096 UTF-8 bytes (1,024 estimated tokens),
  including headers/notices. Explicit `--max-tokens N` caps at
  `min(4 × N, 9000)` bytes; explicit `-k` alone and dense/preview routes
  use the legacy cap. `--ranges-only` emits locations. Read full relevant
  bodies and callers separately; ranking and clipping do not establish sufficiency.
- **Dense opt-ins:** `--hybrid` combines lexical with local FastEmbed cosine
  results; missing vectors fall back to lexical. `--semantic` uses only
  valid vectors and reports missing coverage rather than switching modes.
  Default model `jinaai/jina-embeddings-v2-base-code`; requires a preprovisioned
  local snapshot and explicit foreground `index` for passage vectors.
  Ordinary search never downloads a model or builds passage vectors or a graph.
- **Previews:** Balanced adds Blink body/metadata vectors and bounded
  Python-import/dbt edges for unscoped prose queries. Quality adds Jina
  MaxSim reranking over 30 candidates. Preview caches are separate,
  worktree/content/asset validated; invalid Blink falls back to lexical,
  invalid Jina reranking to Balanced, stale graph omitted. `--evidence`
  can add one linked Python candidate; it cannot verify runtime dispatch.
  No automatic model routing. See [cache and index details](smart-read/README.md#cache-and-configuration)
  for bounds, resumable batches and recovery.

### Native web retrieval

The December 6, 2026 [read-only assessment](OPTIMIZATION-RESEARCH.md#external-evidence-retrieval-optimization-closeout)
inspected Codex CLI **0.174.0** and Claude Code **2.1.337**. This snapshot
does not replace the historical runtime table or prove what an existing
session loaded.

| Client | Native capabilities and inspected settings |
|---|---|
| Codex | The retained TUI rollouts show model-selected standalone `web.run` search, page open and in-page find. The release also supports hosted Responses web search, depending on the provider and route. Controls include `web_search`, `--search`, `[tools.web_search]` (`context_size`, `allowed_domains`), and managed `allowed_web_search_modes`. The inspected default and Orca account homes saved full access and approval `never`, with no explicit web mode, context size or domain filter. Saved preferences are not effective turn settings; see [mode resolution](TOOLCHAIN.md#native-web-retrieval). |
| Claude Code | [`WebSearch`](https://code.claude.com/docs/en/tools-reference#websearch-tool-behavior) returns discovery results and accepts per-call `allowed_domains` or `blocked_domains`; `WebFetch` reads a page and can run through the native fetch subagent when offered. The inspected user profile allowed bare `WebSearch`, used `dontAsk` and had the Bash sandbox off. No project/local override was found. Installed CLI tool-selection controls and search-count settings are available; managed policy, provider/entitlement and active offers were not verified, and no retained project JSONL was available to verify dispatch. |

Claude's `--tools`, `--allowed-tools` and `--disallowed-tools` select or
restrict native tools. `WebSearch` permission rules take a bare tool name;
[`WebFetch(domain:…)`](https://code.claude.com/docs/en/permissions#webfetch)
can scope fetch permissions. `CLAUDE_CODE_MAX_WEB_SEARCHES_PER_SESSION` and
`CLAUDE_CODE_WEB_SEARCH_REFILLS_PER_HOUR` control search counts;
`CLAUDE_CODE_WEBFETCH_CACHE_TTL_MS` controls fetch-cache freshness. None was
set in the inspected environment or user settings.

## Skills, instructions and policies

Full/docs-only setup copies the four shared skill trees into each default
client home’s `skills/`; retrieval-only copies navigation and UI into the
selected homes. Copies matched wherever present. Full/docs-only setup also
copies the Codex-only Agent Feedback analysis skill and its explicit-invocation
metadata to `~/.agents/skills/agent-feedback-analysis/`. The operating guide
stays in the dotfiles checkout. Codex handoff skills are
installed separately in `~/.agents/skills/{checkpoint,pitstop}`; Claude's
matching commands are in `~/.claude/commands/`. Both sets matched source.
Handoffs use the installed idle helper and private state, not Smart Read.
Tracked planning, brainstorming and context-hierarchy skills are reference
material here, not registered workflows.
The UI skill bundles a vendored library reference, a design template and
an optional Playwright/axe starter. Markdown-to-HTML bundles a
collection-specific Python adapter, design assets, static SVG checks and an
optional Node/browser check. Neither activates browser tooling automatically.

Codex has `skills.include_instructions=false` and a 2,000-token catalog
budget in both homes; descriptions are not an automatic catalog in this
configuration. The budget applies to catalog metadata, not explicit skill
bodies (see the [later skill audit](OPTIMIZATION-RESEARCH.md#skill-optimization-closeout)). Claude can expose descriptions/command entries subject to an
8,000-character command budget, with selected native skills off or
user-invocable-only. Descriptions are not full procedures: read the selected
skill and only its needed references. Standalone local skills
`emil-design-eng`, `investigation`, `pick-ui-library` and `orchestration`
were found outside installer ownership; their provenance, client loading and
versions were not established. Their presence does not make them maintained.

| Canonical source | Destination and loading scope | Static tokens¹ |
|---|---|---:|
| [Shared policy](__AGENTS.md) | Byte-matched `$CODEX_HOME/AGENTS.md` and `~/.claude/CLAUDE.md`; global client discovery. Full/docs-only/retrieval-only copy, not merge. | 1,000 |
| [Codex base](codex-model-instructions.md) | Byte-matched `model-instructions.md` via `model_instructions_file` in both Codex homes; full setup manages default home only. | 301 |
| [Claude base](claude-system-prompt.md) | Byte-matched `system-prompt.md`; injected by sourced Bash wrapper unless overridden. | 334 |
| [Project AGENTS](AGENTS.md) / [project CLAUDE](CLAUDE.md) | Tracked `ai/` mirrors; scoped by native project discovery, not installer output. | 73 each |
| [Navigation skill](skills/navigation-retrieval/SKILL.md) | On-demand skill body; reference pages load separately. | 856 |

¹ Local `token-count` (`o200k_base`), not provider usage or a combined prompt
measurement. Client configuration/permissions govern execution; project
instructions refine global guidance within native discovery scope. The
shared policy and navigation guidance require bounded retrieval, complete
affected contracts/callers and all required checks on the final state.
They are advisory, not enforcement. No instruction or skill auto-loads
this inventory.

## Lifecycle extensions

| Trigger and registration | Runtime behavior and boundary |
|---|---|
| **Idle:** both clients, async Stop, UserPromptSubmit, SessionEnd and post-edit (Codex `apply_patch`; Claude `Edit\|MultiEdit\|Write`). Full setup writes native hook settings; all inspected profiles register them. | Starts local Python, reads transcript tails and writes private state under `~/.local/state/idle-compact/`. Above the 45k Codex / 85k Claude context gates, Stop can wait and conditionally summarize through a native headless fork; otherwise the idle path does not fork. Manual checkpoint is separate. Prompt/edits can surface warnings; no forced `/compact`. Claude native idle compaction is off; ordinary auto-compaction is not disabled by the installer. |
| **Quota warning:** Codex UserPromptSubmit; installed hook, 2 s configured deadline. **Status:** native Codex TUI model/effort, context/tokens and quota fields; Claude command in `statusLine`. | Reads recorded quota/context or status stdin; recommends same-thread compaction when thresholds are met. Status is UI output, not an instruction. Invoking the Claude formatter adds a local Python process. |
| **Retrieval guard:** SessionStart in both default homes. Optional PreToolUse for owner-configured strict workdirs; legacy R04 and telemetry remain opt-in. | Emits Git-scoped Smart Read syntax; strict mode denies matched out-of-contract calls without granting permissions or rewriting inputs. Claude startup dispatch observed; Codex trust pending. No automatic classification, complete mediation, or protection against Codex hook timeouts. |
| **Feedback:** lifecycle, prompt, permission, tool, subagent and post-compaction native events (Claude also has PostToolUseFailure). User-level registrations were observed in both default homes and Orca; all point to the original dotfiles worktree. | When dispatched, starts the CLI before checking Git worktree scope, then stores accepted metadata in private SQLite. The default and selected Orca Codex homes declare and discover Feedback SessionEnd at 3 s. A deadline is not measured overhead. Feedback does not allow/deny, change tool results or execute recorded commands. |

Feedback registration is not confirmed running. Configured trust hashes matched native
discovery in both Codex homes. V2 verified disposable collection on 0.172.0;
the 0.173.0 no-model fixture did not dispatch. Active dispatch, Claude managed
overlays/dispatch and third-party hook behavior were not tested.
Ponytail plugin hooks may add persistent guidance; they are not guard rules.

## MCP services and external integrations

- **Ponytail** is the only plugin the installer installs/enables, from
  `DietrichGebert/ponytail`; 5.3.3 found in inspected caches. Provides
  startup policy and opt-in skills such as review, not a retrieval backend.
  Installed/enabled in both default homes and Codex override; project policy
  names the review invocation. Marketplace updates need network access;
  no separate service credential is managed here.
- **Codex local MCP:** both homes enable a shell-launched `code_index`
  entry, not owned or required by this repository. The [integration audit](OPTIMIZATION-RESEARCH.md#integration-optimization-closeout)
  observed a handshake in each home and deferred exposure in saved Codex
  traces, but did not verify dispatch, index activity or startup cost. The
  owner uses it only for repositories scheduled for retirement. It remains
  enabled and out of scope for optimization; decommissioning requires separate
  confirmation that those workloads have retired and separate authorization.
  Both disable `node_repl`, `computer-use`, `code-review-graph`,
  `shadcn` and `playwright`; a locally installed
  `code-review-graph` 2.3.8 is not evidence of activation. GitHub and
  Codex app tools plugins are enabled on disk; remote account authorization
  and exposed schemas weren't checked. Other bundled plugins, including
  browser/Sites and document tools, have disabled entries in these profiles.
  Hosted sessions can expose a different tool set.
- **Claude:** no explicit MCP servers in the inspected user/worktree
  files. Full setup leaves account connectors outside local ownership;
  if the native listing has connectors, it generates deny rules for
  all except Atlassian MCP. This does not establish Atlassian is connected.
  Tool search is enabled in user settings; cloud connectors, managed
  policies, account authentication and deferred schemas weren't probed.
- **UI examples** are opt-in configuration, not registrations shipped
  enabled. shadcn searches registries; Playwright automates a browser.
  They require Node/npm and external packages/network, and Playwright
  needs browser setup. Project or account credentials are not supplied.

Model-facing schema/description cost depends on native discovery and override
state; no connector startup or schema footprint was measured here.

## Observability and context footprint

| Signal | Processing, exposure and limits |
|---|---|
| Local estimate | `token-count FILE` (optionally `-m MODEL`) counts UTF-8 text with tiktoken; `smart-read gain` estimates from returned excerpts versus full files using a bytes/characters heuristic and local usage logs (temporary fallback in sandbox). Neither gives provider consumption; later reads not subtracted from retrieval savings. |
| Provider-reported usage | Profiler reads Codex sessions/archives (cumulative native usage, legacy counters as fallback) and Claude project/subagent JSONL (deduped assistant usage, cache read/creation separate). Reports input/output, available reasoning, calls, windows and compactions; can select another home. Reasoning is exact only where recorded. |
| Attribution | Profiler estimates visible instructions, payload, activity and cache correlations. Codex programmatic batch counts are source call sites, not executed tool counts; dynamic calls and combined output can remain unattributed. Claude has native named tool/result records but estimates use an approximate tokenizer. Request comparison fingerprints captured logical inputs; not wire fidelity or cache eligibility. |
| Native execution evidence | Codex `exec --json` and Claude print stream JSON are opt-in exports. Agent Feedback scans saved Codex exports or both transcript formats independently of collection. `locate` returns private pointers and metadata for one retained transcript result, not an immutable snapshot. Native capture is not necessarily what the model received, retained or needed. Claude transcript failures lack general shell exit codes; Codex direct shell reads lack Claude's filename accounting. |
| Hook metadata and UI | Agent Feedback stores metadata only (private SQLite, seven days/256 MiB); scan/report are manual and do not upload contents. Status lines and quota counters are UI/runtime signals; only surfaced hook advice becomes model-facing. Do not publish exports or transcript-derived reports. |

Persistent model context comes from native prompts, discovered instructions
and enabled startup policy such as Ponytail. Tool schemas and skill descriptions
may be advertised or deferred; full skill bodies, source and results enter
context only when loaded. Shell search, Smart Read, ast-grep and LSP execute
as local processes; only returned evidence is shown, not the search/index
internals. Pre/post hooks can add processes even when a tool call is otherwise
native. Idle summaries can use additional inference, unlike local diagnostics.
Benchmarks and manual token/report processing live outside ordinary model
context unless someone supplies their output. Existing reference measurements:
inactive guard p95 51.42–90.59 ms in [offline fixture timing](OPTIMIZATION-RESEARCH.md#c-experimental-decision-register);
Smart Read fresh-process warm-index measurements are in its
[evaluation](smart-read/README.md#evaluation), not universal runtime costs.

## Benchmark and research infrastructure

The runner prepares private per-arm profiles and synthetic Git fixtures with
read, alias, syntax and shared-edit cases. The oracle checks fixture state,
behavior and regression tests, separately from whether the agent's required
native checks actually completed. The observer retains recognized command
attempts, exit/test-count evidence and truncation limitations; for Codex the
runner retains private native JSONL and edit diffs, including new test files.
Claude stream observations are scored from captured stdout, not persisted by
the same Codex export branch. Codex call counts are reconciled via the profiler;
the runner also parses native cached/uncached/output accounting. Provider usage
is not inferred from source size or retrieval bytes.

Live entry requires explicit model-call opt-in, matched model/effort and
session limits (plus Claude budget); Codex preflights sandbox and isolated
ChatGPT login and checks hook trust for the guard arm. Research includes
separate fixture regressions for [guard/observer](test_retrieval_guard.py),
[Smart Read](smart-read/test_smart_read.py), [profiler](token-profiler/test_token_profiler.py),
[feedback](agent-feedback/tests/test_feedback.py) and lifecycle/configuration
([config](test_llm.py), [Codex](codex/test_codex.py),
[Claude](claude/test_claude_compact_statusline.py)). Native schema smoke
uses a mock server; the ARM64 image and pinned fixtures, seeds, revisions,
tags and archive checksums support reproduction. Historical isolation controls
and removed/rejected treatments are documented in the
[decision register](OPTIMIZATION-RESEARCH.md#c-experimental-decision-register) and
[preserved evidence](OPTIMIZATION-RESEARCH.md#preserved-evidence), not installed
capabilities.

## Installation and dependencies

[Activation](../activate.sh) runs the platform base setup and the full AI
installer. Full setup generates/merges native configuration with
[agent_config.py](agent_config.py), installs user executable packages and
copies policy, prompts, skill trees, hook scripts and shell definitions.
The profiler scripts are copied to `~/.local/bin`; Smart Read and Agent
Feedback use `uv tool` environments and exposed console entry points.
The installed Bash definitions match source; `claude` is a function and
`??` an alias, not replacement executables. Codex saved PATH is configured
separately. Docs-only refreshes shared policy/skills in default homes.
Retrieval-only honors home overrides, refreshes policy/navigation/UI and the
shell copy, adjusts Codex PATH and applies guard preferences, not a Smart
Read upgrade or effort reset.

Guard rollback is `off` plus reinstall or owned-registration removal.
Agent Feedback installs user-level handlers with per-worktree collection scope
and private config backups. Remove only matching handlers to stop those launches
without overwriting later settings. The installed installer matches the
maintained source and preserves 3 s for Codex Feedback SessionEnd on a
disposable merge.
Orca is not synchronized by full setup. See the
[maintenance procedure](TOOLCHAIN.md#codex-feedback-sessionend-maintenance). The
[install smoke](smoke-test.sh) checks CLI startup, policy/settings and
registrations without inference; `--strict` fails warnings. No installer
or registration was run for this snapshot.

| Tier | Dependencies and versions |
|---|---|
| Everyday system tooling | macOS Homebrew or Debian/Ubuntu package setup, Bash, Git (2.54.0 local), sed, rg, ast-grep, Neovim and language servers for their respective routes; curl/npm/Node (26.13.1 local) and uv (0.9.22 local) for installation. OpenAI and Anthropic provide native model services and login; lexical tools do not connect to them. |
| Python | Target 3.13 (local 3.13.18); helpers use stdlib, including TOML support from 3.11. Smart Read requires Python ≥3.11, FastEmbed ≥0.9,<0.10 and NumPy ≥2 (installed 0.9.1/2.5.5); SQLite/FTS5 and Git for lexical. Agent Feedback needs Python ≥3.12, stdlib/SQLite only. Profiler installer uses pip/tiktoken (0.14.0 local; not pinned in installer). |
| Optional retrieval/UI | ONNX Runtime 1.32.0 and tokenizers 0.23.3 installed transitively for dense search; vectors need verified local model assets. Optional SQL extras pin Tree-sitter 0.25.2 and tree-sitter-sql 0.3.13, otherwise regex; preview pins model2vec 0.10.0 and local Blink/Jina snapshots. Neither extra was found in the installed Smart Read environment. The UI/HTML skills may use project-local Playwright/browser tooling and axe; no global runtime requirement. |
| Development / benchmark | Test suites and mock native smoke; [image](hooks/benchmark.Dockerfile) pins Python 3.13.16, ARM64 Codex 0.172.0 package, ast-grep 0.51.3, Neovim 0.12.6, BasedPyright 1.40.2 and tiktoken 0.14.0. Docker client 29.1.3 is present locally; daemon/image not checked. Build inputs and private research artifacts are not runtime dependencies. |

## Cross-client capability matrix

N = native interface, E = maintained extension, M = manual/on demand,
— = no maintained support, ? = unverified. Shell access is not a dedicated tool.

| Capability | Codex | Claude Code |
|---|---|---|
| Exact text search | N shell + M rg | N Grep/Glob; M rg |
| Bounded source reading | N shell + M sed | N Read; M sed |
| Web search and page retrieval | N standalone `web.run`; hosted route provider-dependent | N `WebSearch` and `WebFetch`; dispatch in inspected profile ? |
| Behavior discovery | E/M Smart Read; external index dispatch ? | E/M Smart Read |
| Structural search | E/M ast-grep route and outline | E/M same CLI route |
| Symbol resolution | E/M local headless LSP | E/M local headless LSP; native/plugin LSP effect ? |
| Caller/dependency tracing | M scoped search, LSP and source/config/test correlation; no complete native graph | M same maintained routes; no complete native graph |
| Editing | N apply_patch/shell | N Edit/Write/shell |
| Verification | N shell execution; advisory policy, no mandatory everyday test gate | N Bash; same policy, no mandatory everyday test gate |
| Token accounting | N recorded usage; E/M profiler and local estimates | N assistant usage/cache fields; E/M profiler and local estimates |
| Session diagnostics | N rollouts/exec export; E/M feedback and profiling | N transcript/print export; E/M feedback and profiling; maintained exec-export scanner — |
| Permission enforcement | N sandbox/approval/trust; E optional strict retrieval workdirs | N tool policy/Bash sandbox; E optional strict retrieval workdirs |
| Native reasoning effort | N TOML / per-invocation override | N settings / `--effort` |
| Hooks and extensions | N hook discovery/trust; E retrieval startup, idle, quota, feedback | N hooks/status line; E retrieval startup, idle, formatter, feedback |
| Benchmark support | E/M runner, observers and retained JSONL/diffs | E/M runner and stream observer; same export retention — |

## Dependency and integration map

```mermaid
flowchart LR
    U[User] --> A[Codex CLI and Claude Code]
    P[Shared policy] --> A
    A -->|on demand| S[Skills]
    A --> R[rg, sed, Smart Read, ast-grep, local LSP]
    S --> R
    R --> W[Source repositories]
    A --> V[Native editing and verification]
    V --> W
    A --> T[Native traces and feedback metadata]
    T --> D[Local diagnostics]
    U --> D
    G[Retrieval guard] -->|SessionStart and scoped PreToolUse| A
    subgraph Research["Benchmark only"]
        B[Harness and synthetic fixtures] --> O[Correctness and verification observers]
    end
    U -. explicit evaluation .-> B
    B -. isolated native invocations .-> A
```

## Architectural boundaries

Local commands deterministically apply explicit scopes, patterns, ranking,
budgets and fixture checks. Native clients control actual permission, trust
and invocation boundaries; ordinary installed profiles are permissive.
The model still decides which tool and arguments to use, what evidence is
sufficient, and when to edit or run a test. The guard does not mediate
every route, prove complete caller discovery or enforce
final verification. Native execution output, logs, submitted context and
evidence available at the next decision are different layers.

Outside the retrieval verification above, the baseline did not verify
live tool/hook dispatch or effective managed/IDE settings,
unmanaged skills/connector entitlements, dense assets and index coverage,
browser integrations, LSP query results, and container execution. No private
session contents or credential files were examined, no benchmarks or
inference ran, and no runtime settings changed. See the
[operational guide](TOOLCHAIN.md), [optimization principles](OPTIMIZATION-PRINCIPLES.md),
[category targets](OPTIMIZATION-TARGETS.md) and
[research record](OPTIMIZATION-RESEARCH.md) for operation, adoption gates,
category-specific success criteria and historical evidence respectively.
