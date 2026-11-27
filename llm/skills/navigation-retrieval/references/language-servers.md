# Resolve symbols with a language server

Use LSP when spelling isn't enough: an import alias, an overloaded C++ call, or a SQL name shadowed by a CTE. Find the occurrence with bounded `rg -n --column`, then query that position. Run from the narrowest trusted project root; language servers read project configuration. The helper uses Neovim's built-in client (0.11+) without loading editor configuration or plugins.

```sh
rtk nvim --headless -u NONE -i NONE -n -l "$SKILL_DIR/scripts/lsp.lua" definition src/example.py 12 9
rtk nvim --headless -u NONE -i NONE -n -l "$SKILL_DIR/scripts/lsp.lua" references src/example.py 12 9
```

Set `SKILL_DIR` to the installed directory containing this skill's `SKILL.md`. Inputs are a 1-based line and byte column, matching `rg --column`. Read only the relevant source ranges from the returned `path:line` locations. The helper caps output at 20 locations and shuts down the server after each query.

| File | Server | What to expect |
|---|---|---|
| Bash | `bash-language-server start` | Shell functions and variables. The helper skips background discovery; dynamic `source` paths may not resolve. |
| Python | `basedpyright-langserver --stdio` | Imported definitions and references, using the project's Python configuration. |
| C/C++ | `clangd` | Uses the project's `compile_commands.json` when present. The helper turns off background indexing, so references can miss other translation units. |
| SQL | `sqllens-language-server --stdio` (0.5.0+) | SQLLens resolves query-local CTEs, aliases and references. It reads dialect and optional schema settings from `.sqllens.json`; plugins are disabled, and no database connection is needed. |

Missing server, timeout, or an empty result is not proof that a symbol has no callers. Fall back to bounded `rg` and manual import/scope tracing; use focused tests for dynamic relationships. Do not install tools mid-task.

Full AI setup installs the Bash and SQL servers; the base setup installs Neovim, BasedPyright and clangd. When refreshing an existing setup with `--retrieval-only`, install any missing Bash and SQL servers separately:

```sh
rtk npm install --global --prefix "$HOME/.local" bash-language-server sqllens-language-server@0.5.0
```
