# Engineering Evidence Engine: tool inventory

The engine should remove the handoffs between discovery commands, not replace
the tools that resolve symbols or run checks. This inventory was measured at
dotfiles revision `1f9c004` before engine changes.

## Adapter contracts

| Tool | Observed contract | Integration decision |
|---|---|---|
| Git 2.56.1 | `rev-parse --show-toplevel` resolves the worktree; `status --porcelain=v1 -z` is empty on a clean tree; `ls-files -co --exclude-standard -z` is used by smart-read. | Use Git for worktree membership and staged/unstaged changes. Fingerprint working content separately. |
| ripgrep 15.2.0 | Exact-word search returns line matches, or exit 1 with no output; an error is distinct. `--no-config` avoids user defaults. | Use current-tree exact matches first; mentions alone do not establish callers. |
| smart-read on PATH (0.1.0) | Help for `search` exposes `--lexical`, `--path`, `-k`, but no budget, ranges-only, or JSON. Its refresh uses mtime and size and follows file links. `outline` prints text ranges. | Do not use this release for engine search. Report degraded capability rather than relying on its cache or reading through links. |
| smart-read checkout (0.2.0.dev0) | `search --lexical --ranges-only --diagnostics` reported `requested=lexical effective=lexical` and `[1] llm/idle_compact.py:100-130`. A miss prints `No matches.` with exit 0. Search incrementally refreshes supported files by signature (device, inode, mtime, ctime, size); it does not create embeddings. Neither search nor outline offers JSON. | Use the documented, bounded CLI for ranked discovery, not as a source of truth for definitions/references. Reread actual source. No engine call to `index`; do not inspect SQLite internals at runtime. |
| ast-grep 0.51.3 | `outline --json=compact` returned `items[].name` and zero-based ranges; `warning` starts at line 62, ends at line 71 with a nonzero end column. `run --json=stream` returned a JSON object per call shape; a miss with compact output was `[]`, exit 1. | Reuse for structure where supported. Syntax does not resolve aliasing or runtime dispatch. |
| Neovim 0.12.6 LSP helper | Takes a 1-based line and byte column; emits `absolute-path:line` without declaration, up to 20 locations plus an omission notice. Empty results are explicit, and failures exit nonzero. Python returned lines 610, 736, and 809 for `lifetime`. | Reuse the helper where it works; preserve its limits and keep lexical fallback. It starts a server for each request and reads trusted project config. |
| code-review-graph 2.3.8; Serena | Graph query help exposes `callers_of`, `callees_of`, and `tests_for`, but `status --json` exited 1: no graph database for this checkout. No Serena CLI on PATH. | Do not build a graph or require a connected service. |
| RTK 0.49.0; token-count | Codex's RTK adapter test passed. RTK is for agent-facing output, not machine parsing. The local tokenizer can initialize data on first use. | Parse native tool output; count wire bytes without downloading tokenizer data. Model tokens are not measured here. |

BasedPyright 1.40.2 and clangd 23.1.6 are present. Python LSP reference
resolution and a local C definition passed the existing tests. Bash and SQL
servers are absent from PATH; those subtests skipped. Bash discovery disables
background scanning; clangd can miss other translation units without project
compilation information or background indexing; SQLLens is query-local.
Other languages fall back to structural ranges and textual occurrences.
None of these methods proves that dynamic callers are absent.

## Repository conventions

The Python tools live under [`llm/`](../llm/AGENTS.md) and must work in both
Codex and Claude. The installer copies the shared retrieval skill and helper
and installs existing Python CLIs through uv. Ponytail is enabled and
Superpowers is disabled in the inspected personal configs. Navigation uses
bounded direct reads, ast-grep for syntax, LSP for symbol identity and
model-free smart-read for behavior. No tracked CI workflow or repository-wide
test runner was found. Python checks use `unittest discover`; the broader
machine smoke test inspects installed profiles and hooks. Local tools use
`~/.cache/smart-read` (overridable with `SMART_READ_CACHE`) and
`${XDG_STATE_HOME:-~/.local/state}` for persistent hook state.

## Repeatable discovery baseline

Run from the repository root. The numbers are from one run: raw subprocess
stdout plus stderr, excluding the shell/tool envelope, and elapsed subprocess
time. Each row represents one low-level action an agent would otherwise
sequence; this is not measured model call or token telemetry.

| Scenario and command | Exit | Bytes | Seconds |
|---|---:|---:|---:|
| Local: `rg --no-config -n -w warning llm/codex -g '*.py'` | 0 | 913 | .022 |
| `sed -n '63,98p' llm/codex/codex_compact_warning.py` | 0 | 1469 | .017 |
| `sed -n '27,46p' llm/codex/test_codex_compact_warning.py` | 0 | 1075 | .017 |
| Negative control: `rg --no-config -n -w no_such_evidence_symbol llm/codex -g '*.py'` | 1 | 0 | .017 |
| Shared: `rg --no-config -n -w lifetime llm -g '*.py'` | 0 | 835 | .019 |
| `sed -n '108,112p;602,616p;733,741p;804,813p' llm/idle_compact.py` | 0 | 1995 | .015 |
| `sed -n '115,125p' llm/test_idle_compact.py` | 0 | 628 | .016 |
| `nvim --headless -u NONE -i NONE -n -l llm/skills/navigation-retrieval/scripts/lsp.lua references llm/idle_compact.py 108 5` | 0 | 150 | .753 |

The localized case finds `warning`, its caller `main`, and three assertions
in the direct test. Its entry point is in `llm/codex/codex-hooks.json`.
The shared case finds `lifetime`, calls in `arm`, `switched`, and `guard`,
and tests of the Claude cache lifetime; the Codex idle-compaction suite covers
hook behavior. LSP returned the three production sites, not the test sites
found by text. Totals excluding the negative control: **3 actions / 3457 B /
.056 s** localized and **4 actions / 3608 B / .803 s** shared. The negative
control establishes a scoped tool miss, not proof of global absence.

Focused `unittest discover` passed for `test_codex_compact_warning.py`
(3 tests), `llm/test_idle_compact.py` (53), and
`llm/codex/test_idle_compact.py` (21). The RTK hook test also passed.

## First implementation scope

Add a locally runnable Python module under `llm/` and focused temporary-Git
fixtures. Start with path/exact-name resolution, complete source ranges,
reference candidates, explicit gaps, and one composite response. Keep the
adapter code small; postpone session state, policy execution and installation
changes until the discovery checkpoint. Do not add a dependency or duplicate
the search, language-server, or test-runner implementations.
