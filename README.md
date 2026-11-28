# Dotfiles

Terminal setup for macOS, Debian, and Ubuntu with Bash, Alacritty,
tmux, Neovim, Python, Terraform, Kubernetes, and common CLI tools. Linux
installations support x86-64 and ARM64.

## Install

```bash
chmod +x ./activate.sh
./activate.sh
```

Run without confirmation prompts:

```bash
./activate.sh auto-approve
```

`auto-approve` makes package managers non-interactive. It cannot bypass
password authentication; privileged `sudo` or `chsh` steps are skipped with a
clear error if non-interactive administrator access is unavailable. Run
`sudo -v` immediately before activation when administrator access is required.

Run the base installer or AI setup separately when debugging:

```bash
bash ./base-macos.sh   # or ./base-linux.sh on Debian/Ubuntu
bash ./llm/ai-install.sh
```

Only `activate.sh` switches your login shell and backs up existing shell configs.

Run the read-only LLM toolchain smoke test separately:

```bash
bash ./llm/smoke-test.sh          # all required profile integrations
bash ./llm/smoke-test.sh --strict # warnings also fail the test
```

The smoke test makes no model or API requests. `llm/ai-install.sh` runs the
non-strict test automatically after installation.

`base-macos.sh` / `base-linux.sh` (sharing `base-common.sh`) own general machine tooling, while `llm/ai-install.sh` owns
Codex, Claude Code, RTK, Ponytail, the token
profiler, and AI profile shell commands. It configures every applicable tool
for personal and work Codex/Claude profiles and installs `llm/codex/__AGENTS.md`
in both Codex profiles and `llm/claude/__AGENTS.md` in both Claude profiles.
When executed it installs the tools; when sourced it only loads the AI
environment, functions, and aliases. `activate.sh` runs the base installer,
resets the shell to Bash, then installs the AI tooling.

Restart Alacritty after installation. Existing tmux shells may also need to be
restarted before they load the new Bash configuration.

The installer reads the account login shell from macOS Directory Service or
the Linux passwd database. It verifies the result after `chsh` and stops before
resetting existing shell files when the switch to Bash fails. Log out and back
in after a successful shell change; `$SHELL` is not refreshed in the current
login session. Alacritty's tmux panes use the installed Bash even if `$SHELL`
is stale.

## Installed Tools

The commands below are installed or configured by this repository. AWS CLI,
Helm, and Minikube receive shell completions when already present, but this
repository does not install them.

### Shell and Terminal

| Tool | Purpose | Common commands and examples |
|---|---|---|
| Bash | Login shell and command interpreter; macOS uses the latest Homebrew Bash | `bash --version`, `source ~/.bashrc`, `history`, `type COMMAND` |
| bash-completion | Command-aware tab completion without a shell framework | `git switch <Tab>` suggests branches |
| Alacritty | GPU-accelerated terminal that automatically attaches to tmux session `main` | `alacritty`, `alacritty --version`; aliases: `term`, `terminal`, `alac` |
| tmux | Persistent terminal sessions, windows, and panes | `tmux new -s NAME`, `tmux ls`, `tmux attach -t NAME`, `tmux kill-session -t NAME` |
| JetBrainsMono Nerd Font | Terminal text and icons used by the prompt, tmux, and Neovim | Select `JetBrainsMono Nerd Font`; Alacritty is configured automatically |

See [keybindings.md](./keybindings.md) for configured shortcuts and useful
defaults across the installed interactive tools.

### Core CLI

| Tool | Purpose | Common commands and examples |
|---|---|---|
| Git | Source control | `git status`, `git diff`, `git log --oneline`, `git add FILE`, `git commit`, `git pull --rebase`, `git push` |
| curl | HTTP requests and downloads | `curl -I URL`, `curl -fsSL URL`, `curl -o FILE URL` |
| yq (Mike Farah) | Query and edit YAML and JSON | `yq '.name' FILE.yaml`, `yq -i '.enabled = true' FILE.yaml`, `yq -o=json FILE.yaml` |
| wget | Recursive or resumable downloads; installed directly on Linux and by the shell reset where available | `wget URL`, `wget -c URL`, `wget -O FILE URL` |
| btop | Interactive CPU, memory, process, disk, and network monitor | `btop`; press `q` to quit and `?` for help |
| LazyGit | Interactive Git interface | `lazygit`; in Neovim use `Space lg` |
| ripgrep (`rg`) | Fast recursive text search that respects `.gitignore` | `rg PATTERN`, `rg PATTERN PATH`, `rg -g '*.py' PATTERN`, `rg --files` |
| ast-grep | Structural search for code patterns; Linux uses the npm CLI | `ast-grep scan --rule RULE.yml --files-with-matches PATH` |
| fd | Fast file and directory finder | `fd NAME`, `fd -e py`, `fd -t d NAME`; Linux maps `fd` to `fdfind` |
| tree | Display directory contents as a tree | `tree`, `tree -L 2`, `tree -a` |
| pstree | Display running processes as a tree; Linux installs it via psmisc | `pstree` |
| ldd (Linux, via libc-bin) | List shared library dependencies | `ldd /usr/bin/ls` |
| ranger | Terminal file manager with Vim-style navigation | `ranger`, `ranger PATH`; press `q` to quit |
| fzf | Fuzzy selection from files, history, or piped text | `fzf`, `fd -t f \| fzf`, `git branch --format='%(refname:short)' \| fzf` |
| TLDR | Short, example-oriented command documentation | `tldr tar`, `tldr kubectl`, `tldr --update` |

### Infrastructure

| Tool | Purpose | Common commands and examples |
|---|---|---|
| kubectl | Inspect and manage Kubernetes clusters | `kubectl config current-context`, `kubectl get pods -A`, `kubectl describe pod POD`, `kubectl logs -f POD`, `kubectl apply -f FILE`; alias: `k` |
| Terraform | Provision and manage infrastructure as code | `terraform fmt -recursive`, `terraform init`, `terraform validate`, `terraform plan`, `terraform apply`, `terraform output`; alias: `tf` |

### Runtimes and Build Tools

| Tool | Purpose | Common commands and examples |
|---|---|---|
| Homebrew | Package manager bootstrapped and updated on macOS | `brew update`, `brew search NAME`, `brew install FORMULA`, `brew upgrade`, `brew list` |
| Python 3.13 | Default Python runtime exposed as both `python` and `python3` | `python --version`, `python SCRIPT.py`, `python -m venv .venv`, `python -m unittest` |
| pip | Global Python package installer for the managed Python 3.13 runtime | `pip list`, `pip show PACKAGE`, `pip install PACKAGE`, `pip install -U PACKAGE` |
| uv | Python runtime and isolated tool manager used by the installer | `uv python list`, `uv python install 3.13`, `uv tool list`, `uv tool run TOOL` |
| Node.js | JavaScript runtime; Linux installs current Node 22 LTS | `node --version`, `node FILE.js`, `node -e 'console.log("hello")'` |
| npm / npx / Corepack | JavaScript packages, one-off package execution, and package-manager shims | `npm install`, `npm run SCRIPT`, `npx PACKAGE`, `corepack enable` |
| LLVM/Clang | C and C++ compiler toolchain on macOS | `clang main.c -Wall -Wextra -o app`, `clang++ main.cpp -Wall -Wextra -std=c++20 -o app` |
| build-essential | GCC, G++, Make, and standard build files on Debian/Ubuntu | `gcc main.c -Wall -Wextra -o app`, `g++ main.cpp -Wall -Wextra -std=c++20 -o app`, `make` |
| tree-sitter CLI | Parse and inspect syntax trees; also supports Neovim parser development | `tree-sitter --version`, `tree-sitter parse FILE`, `tree-sitter highlight FILE` |

Compile and run a single source file with:

```bash
clang main.c -Wall -Wextra -o main && ./main
clang++ main.cpp -Wall -Wextra -std=c++20 -o main && ./main
```

On Debian or Ubuntu, use `gcc` and `g++` in place of `clang` and `clang++`.

### Editor and Language Intelligence

| Tool | Purpose | Common commands and examples |
|---|---|---|
| Neovim | Terminal editor configured for navigation, Git, completion, syntax parsing, and LSP | `nvim FILE`, `nvim .`; alias: `v`; inside Neovim: `:checkhealth`, `:PlugUpdate`, `:TSUpdate` |
| vim-plug | Neovim plugin manager | `:PlugInstall`, `:PlugUpdate`, `:PlugClean`, `:PlugStatus` |
| BasedPyright | Python type checker and language server | `basedpyright .`, `basedpyright FILE.py`; starts automatically for Python buffers |
| clangd | C and C++ language server with background indexing and clang-tidy | `clangd --version`, `clangd --check=FILE`; starts automatically for C/C++ buffers |

#### Neovim Plugins

| Plugin | Purpose | Common command, key, or behavior |
|---|---|---|
| vim-devicons | File icons for Vim-style plugins | Enabled automatically; requires the Nerd Font |
| plenary.nvim | Shared Lua utilities required by Telescope and other plugins | Support dependency; no direct command |
| nvim-lspconfig | Connects BasedPyright and clangd to Neovim's LSP client | `:checkhealth vim.lsp`; use `gd`, `gr`, `K`, `Space rn`, `Space ca` |
| Telescope | Fuzzy file, text, buffer, and help search | `Space ff`, `Space fg`, `Space fb`, `Space fh`; command: `:Telescope` |
| lazygit.nvim | Opens LazyGit inside Neovim | `Space lg` or `:LazyGit` |
| nui.nvim | UI components required by Neo-tree | Support dependency; no direct command |
| nvim-web-devicons | File icons for Lua plugins | Enabled automatically; requires the Nerd Font |
| Neo-tree | File explorer | `Space e`, `:Neotree reveal`, `:Neotree close` |
| vim-yaml | YAML syntax and indentation support | Opens `*.yaml` and `*.yml` automatically |
| vim-kubernetes | Kubernetes resource syntax support | Opens Kubernetes YAML automatically |
| vim-helm | Helm template syntax support | Opens Helm templates automatically |
| vim-terraform | Terraform/HCL syntax, alignment, and format-on-save | `:TerraformFmt`; `*.tf`, `*.tfvars`, and `*.hcl` are detected automatically |
| mini.pairs | Inserts matching brackets and quotes | Type `(`, `[`, `{`, `"`, or `'` in insert mode |
| mini.surround | Adds, removes, and replaces surrounding characters | `sa`, `sd`, `sr`; use `:help MiniSurround` |
| nvim-treesitter | Syntax-aware parsing and highlighting for configured languages | `:TSUpdate`, `:checkhealth nvim-treesitter` |

Treesitter parsers are installed for Bash, C, C++, HCL/Terraform, Lua,
Python, Vim, Vimdoc, and YAML.

### AI Tooling

| Tool | Purpose | Common commands and examples |
|---|---|---|
| Codex | Coding agent with shell, repository, MCP, plugin, and current-environment access | `codex`, `codex-work`, `codex exec 'PROMPT'`, `codex resume`; `?? 'QUESTION'` uses `gpt-6-sol` with medium reasoning |
| Claude Code | Coding agent configured with the same optimization stack | `claude`, `claude-work`, `claude -p 'PROMPT'`, `claude --version` |
| RTK | Compacts supported shell output before it enters an agent's context | `rtk gain`, `rtk gain --history`, `rtk discover --all --since 7`, `RTK_DISABLED=1 COMMAND` |
| Ponytail | Guides agents toward the smallest correct implementation | Codex: `@ponytail`, `@ponytail-review`; Claude: `/ponytail`, `/ponytail-review` |
| token-profiler | Local usage, inner-session, context, and optimization reports for all four agent profiles | `token-profiler codex`, `token-profiler codex-work short`, `token-profiler claude current`, `token-profiler codex top --by command` |
| tiktoken | Tokenizer used by token-profiler for diagnostic attribution estimates | `python -c 'import tiktoken; print(tiktoken.get_encoding("o200k_base"))'` |
| token-count | Counts tokens in a UTF-8 file; defaults to `o200k_base`, with optional OpenAI model selection | `token-count FILE`, `token-count FILE --model gpt-4o`, `token-count --help` |
| LLM smoke test | Verifies commands, profile routing, policies, hooks, plugins, and MCPs without model calls | `bash ./llm/smoke-test.sh`, `bash ./llm/smoke-test.sh --strict` |

### Linux Support Packages

These Debian/Ubuntu packages support installation and desktop integration but
are not primary interactive tools.

| Package | Purpose | Useful command |
|---|---|---|
| ca-certificates | Validates HTTPS certificates used by download tools | `update-ca-certificates` |
| dconf-cli | Desktop configuration support | `dconf dump /`, `dconf read KEY` |
| fontconfig | Discovers and caches installed fonts | `fc-list`, `fc-cache -f` |
| unzip / xz-utils | Extracts ZIP and XZ archives used by installers | `unzip FILE.zip`, `tar -xJf FILE.tar.xz` |
| xclip | X11 clipboard provider used by the `pbcopy` compatibility alias | `printf text \| xclip -selection clipboard` |

Homebrew tap trust stays enabled; setup trusts only
`hashicorp/tap/terraform`, the one non-official formula it installs.

On macOS, Alacritty is installed from its pinned official DMG because Homebrew
disabled the unnotarized cask on September 1, 2026. The installer verifies the
release SHA-256 and signature, and refuses to remove Gatekeeper quarantine
attributes. Override both `ALACRITTY_VERSION` and `ALACRITTY_SHA256` together
to install another release.

On Debian and Ubuntu, system dependencies and Alacritty come from APT. Current
Neovim, Node 22 LTS, kubectl, yq, Terraform, LazyGit, Codex, Claude Code,
Treesitter CLI, Python 3.13, and the JetBrainsMono Nerd Font are
installed under `~/.local`, so no Linuxbrew is required.

## RTK

[RTK](https://github.com/rtk-ai/rtk) filters noisy shell-command output before
it reaches Codex. Setup disables RTK telemetry, leaves custom filters untrusted,
and installs RTK awareness instructions into both profiles:

```text
~/.codex/{AGENTS.md,RTK.md}
~/.codex-work/{AGENTS.md,RTK.md}
```

`codex` defaults to `~/.codex`; `codex-work` uses
`~/.codex-work`. Claude and Claude Work receive native RTK hooks in
`~/.claude` and `~/.claude-work`. Restart the clients after activation so they
load the instructions and hooks. Stable RTK currently integrates with Codex
through instructions rather than a programmatic command hook. Useful commands:

```bash
rtk gain                         # savings dashboard
rtk gain --history               # recent rewritten commands
rtk discover --all --since 7     # missed filtering opportunities
rtk gain --all --format json     # machine-readable savings
```

## Ponytail

[Ponytail](https://github.com/DietrichGebert/ponytail) is installed as a plugin
in all personal and work Codex/Claude profiles and enabled by default. Node.js is installed because Ponytail's hooks require it.

Codex requires review of new or changed hooks in `/hooks` in both profiles.
Claude user and enabled plugin hooks run by default; project hooks require trusting the folder.
Ponytail defaults to `full`; Codex uses `@ponytail` commands and Claude uses
`/ponytail` commands.

## Retrieval and retired-tool cleanup

The `navigation-retrieval` skill uses direct reads for known files and bounded `rg`
for text matches. Use ast-grep when syntax matters, such as finding calls or
nesting, and smart-read to find code by behavior or outline a file. For symbol
definitions and references, the skill uses [local language servers](llm/skills/navigation-retrieval/references/language-servers.md)
for Bash, Python, C/C++, and SQL. Unresolved API contracts use the pinned version,
installed source/help, then matching official documentation. No documentation MCP
or separate documentation CLI is required.

To refresh retrieval policies and skills without upgrading unrelated tools, close
Codex/Claude clients and run from this repository:

```bash
bash llm/ai-install.sh --retrieval-only
```

This refreshes policies and retrieval skills across both clients' personal
and work profiles, installs `~/.local/bin/evidence-engine`, and puts
`~/.local/bin` first in both saved Codex command PATHs without removing
other entries. It preserves model, reasoning, permissions, RTK imports,
and unrelated hooks. The old `code-retrieval` skill is moved to a
`.code-retrieval-backup.*` directory in its profile. The installer checks
nested Python, the installed skill, and engine availability locally.
Restart clients and shells afterward to load the new configuration.

To refresh only the global policies (`AGENTS.md`/`CLAUDE.md`) and the
`natural-article`/`navigation-retrieval` skills in all four profiles, keeping RTK
imports and touching nothing else:

```bash
bash llm/ai-install.sh --docs-only
```

### Engineering Evidence Engine

Keep exact search and bounded reads as the default. Use AST for code shape
and LSP when symbol identity matters. Reach for the optional
[Evidence Engine](llm/evidence-engine/) when collecting several kinds of
evidence, mapping impact, or resuming a session would save work. It does not
edit source or approve policies. Trace shared callers, including relevant
untracked files, whichever route you use. The
[navigation skill](llm/skills/navigation-retrieval/SKILL.md) is shared by
Codex and Claude Code.

#### Preflight once per environment

The engine requires Python 3.11+, Git and ripgrep. The installer checks the
saved Codex command PATHs and the inherited Python used by child processes.
The sourced launcher sets the shell PATH used by Claude Code. These are
local checks, not a test of live profile loading or a client's sandbox.
If working in a different command environment, put the supported Python
first on PATH before running checks; an absolute launcher alone does not
fix a separate shell's PATH.

```bash
export PATH="$HOME/.local/bin:$PATH"
python3 -c 'import subprocess, sys, tomllib; print(sys.executable); subprocess.run(["python3", "-c", "import sys, tomllib; print(sys.executable); assert sys.version_info >= (3, 11)"], check=True)'
evidence-engine doctor --json
evidence-engine investigate --target warning --definition-scope llm/codex --profile local --view compact
```

From a checkout without an installed launcher, substitute
`python3 llm/evidence-engine/evidence_engine.py` for `evidence-engine`.
Use `--repo PATH` to target another worktree. Missing required tools block
the command; missing optional providers limit coverage. A `partial` result
means the command ran, not that discovery is complete.

#### Discover and reuse evidence

Use `locate` for a lookup without caller discovery. `investigate` creates a
session. Its `local` preset finds direct references and tests; `shared` adds
another level of caller candidates; `integration` adds filename config
leads; `unknown` starts with direct evidence and config leads. Narrowing
`--definition-scope` leaves references worktree-wide by default. Use
`--reference-scope` only to bound them deliberately. Legacy `--path` cannot
be combined with the scope flags. When a name is ambiguous, use a narrower
scope or pass `file.py:LINE` as the target.

```bash
evidence-engine status SESSION
evidence-engine expand SESSION --target file.py:LINE --include caller,test --view compact
evidence-engine expand SESSION --replay --view compact
evidence-engine evidence SESSION EVIDENCE_ID --json
```

Read a known missing body directly; use `expand` for a missing relationship
or `evidence` for a particular range. `expand` returns new or changed
evidence; replay recollects and includes previously delivered ranges. Check
`status` before reuse and refresh stale evidence. Compact output prioritizes
source and stable IDs; full JSON retains detail; diagnostic output exposes
fingerprints and tool runs. The output budget is not a token count. Use
`evidence ... --lines START:END` when a recorded range is too large.

Private sessions live in
`${XDG_STATE_HOME:-~/.local/state}/engineering-evidence` and expire after 14
days of inactivity. Sessions belong to one worktree and store fingerprints,
ranges and provenance rather than source excerpts. Ignored files, nested
submodules and external LSP configuration are outside the fingerprint.
Check those inputs directly when relevant. Syntax and text matches are
candidates, not a complete caller graph or proof of execution.

#### Review impact and verify the final state

```bash
evidence-engine impact --session SESSION --json
evidence-engine verify --session SESSION --dry-run --json
evidence-engine verify --session SESSION --approve-policy REVIEWED_SHA256 --json
```

Impact compares the worktree with the session baseline. It flags structural
changes and can escalate verification, but cannot establish complete
coverage. The [dotfiles policy](engine.toml) maps paths and escalations to
required checks. A dry run executes nothing. Review the selected commands
and policy in the trusted worktree before approving its hash. Checks run
without shell interpolation; results are tied to the policy and worktree
fingerprints. A changed policy or worktree invalidates old results.
Required failures or blockers cannot produce `verified`.

You can run checks directly without an engine session. Reuse matching
passing baseline checks for unchanged discovery only; preflight does not
verify source, and a clean baseline does not reproduce a seeded defect.
At completion, review the task-relative diff and run all required checks
on the final relevant state. `verified` covers the selected checks, not
task correctness. To run the focused engine suite:

```bash
python3 -m unittest discover -s llm/evidence-engine -p test_evidence_engine.py
```

#### Final adoption

Implementation and planned optimization are closed. In
[isolated command comparisons](docs/evidence-benchmark.md#discovery-comparison),
one engine invocation replaced three or four manual commands but returned
more initial output. Earlier model-backed runs did not establish
engine-specific token savings. Better scope discipline and final-check
coverage followed runtime and guidance changes; that comparison does not
establish cause. Neither arm invoked the engine in the
[18-task selective pilot](docs/evidence-benchmark.md#o5-matched-results), so
it shows no engine or replay advantage. Verification reuse is implemented
as guidance; its savings are unmeasured. Historical
[phase corrections](docs/evidence-benchmark.md#c0c2-closeout) remain separate
from raw records; timing failures remain separate from workflow changes.
Fix the historical collector before relying on it again.

Reopen optimization only for a recurring problem in everyday use. Establish
a baseline and choose the smallest change that preserves correctness. No
new orchestration, persistent language servers, caches, renderer work or
benchmark campaign is planned.

## Token Profiler

`token-profiler` is installed from `llm/token-profiler/` into `~/.local/bin`.
The first subcommand selects the agent and profile explicitly:

```bash
token-profiler codex                       # ~/.codex, latest full report
token-profiler codex-work short            # ~/.codex-work, compact report
token-profiler claude                      # ~/.claude, latest full report
token-profiler claude-work current --json  # ~/.claude-work, JSON report
token-profiler codex sessions
token-profiler claude session SESSION_ID
token-profiler codex top --by command --sessions 100
```

Codex sessions come from `sessions/` and `archived_sessions/`; Claude Code
transcripts come from `projects/` inside the selected profile, including
companion subagent transcripts in the parent session totals.
Exact telemetry includes input, cache reads, cache creation when available,
output, reasoning when available, model calls, and compactions. Reports also
show exact usage for the latest inner session, where a gap greater than 30
minutes starts a new work period.

Optimization reporting keeps scopes separate: exact cache reuse, estimated RTK
project savings, historical retrieval-MCP
activity, and Ponytail activation status. The profiler does not add overlapping
savings or invent a Ponytail savings number. Exact token totals remain
authoritative.

It is local and read-only: it does not modify sessions, call OpenAI or
Anthropic APIs, upload session contents, or execute recorded commands. JSON
reports can contain local paths and command strings and should be treated as
sensitive.

## Python

The installer targets Python 3.13 and creates these commands in `~/.local/bin`:

```text
python  python3  pip  pip3
```

`pip` installs globally into the selected Python 3.13 runtime with
`break-system-packages = true`. On macOS, other pyenv Python versions and
Homebrew Python formulae are removed when safe; Homebrew versions required by
installed packages are retained. Set `FORCE_REMOVE_PYTHON=1` to force their
removal despite dependencies. A broken Homebrew Python falls back to a
uv-managed Python. Linux uses a uv-managed Python and does not
remove distribution-managed Python packages.

Each run records the top-level packages of the active non-system Python in
`~/.local/state/dotfiles/python-packages.txt` before touching Python, then
reinstalls them with `pip install --upgrade` into the target version, so
changing `PY_VERSION` carries packages over. Global npm packages live in
`~/.local` and are updated with `npm update --global` on every run.

## Generated Configuration

| Path | Purpose |
|---|---|
| `~/.bashrc` | Two-line Bash prompt, history, aliases, completions, terminal variables, and word navigation |
| `~/.config/dotfiles/ai-install.sh` | Sourced Codex/Claude profiles, Codex `??` helper, and AI telemetry settings |
| `~/.codex/AGENTS.md`, `~/.codex-work/AGENTS.md` | Global Codex policy installed from `llm/codex/__AGENTS.md` |
| `~/.codex/hooks.json`, `~/.codex-work/hooks.json` | RTK, read hints, idle checkpoints, and context-warning hooks |
| `~/.claude/CLAUDE.md`, `~/.claude-work/CLAUDE.md` | Global Claude policy installed from `llm/claude/__AGENTS.md` |
| `~/.bash_profile` | Loads `~/.bashrc` for login shells |
| `~/.config/alacritty/alacritty.toml` | Gruvbox theme, Thin output, Medium command input, narrow beam cursor, automatic tmux session |
| `~/.config/nvim/init.vim` | Plugins, keybindings, narrow insert cursor, file types, and language servers |
| `~/.tmux.conf` | Top status bar, mouse support, pane/window/session bindings |
| `~/.codex/RTK.md`, `~/.codex-work/RTK.md` | Profile-specific RTK instructions imported by Codex policies |
| `~/.claude/RTK.md`, `~/.claude-work/RTK.md` | Profile-specific RTK instructions and native command hooks for Claude |
| `~/.codex/config.toml`, `~/.codex-work/config.toml` | Codex profile settings, MCP servers, and Ponytail registration |
| `~/.claude/settings.json`, `~/.claude-work/settings.json` | Claude hooks and profile settings |
| `~/.claude/.claude.json`, `~/.claude-work/.claude.json` | Claude user-level MCP and plugin registration |

Existing Alacritty, Neovim, and tmux files receive timestamped `.bak.*` copies.
The Bash reset moves previous shell files and frameworks, including Oh My Bash,
into a backup instead of deleting them:

```text
~/.shell-reset-backup/<timestamp>.<suffix>/
```

## Shell Shortcuts

| Shortcut | Command |
|---|---|
| `k` | `kubectl` |
| `tf` | `terraform` |
| `v` | `nvim` |
| `ll`, `gst` | Detailed file listing and `git status` |
| `term`, `terminal`, `alac` | Open Alacritty |
| `codex [ARGS]` | Ponytail-enabled Codex with `~/.codex` |
| `codex-work [ARGS]` | Same with `~/.codex-work` |
| `claude [ARGS]` | Ponytail-enabled Claude with `~/.claude` |
| `claude-work [ARGS]` | Same with `~/.claude-work` |
| `?? [QUESTION]` | Answer through Codex using `gpt-6-sol` with medium reasoning |

Bash loads `bash-completion` directly. It also registers completions from
Terraform, kubectl, Helm, Minikube, uv, and AWS CLI when present and not already
registered. On Linux, `pbcopy` maps to `wl-copy`, `xclip`, or `xsel` when available.

Run `tldr <command>` for community examples

See [keybindings.md](./keybindings.md) for terminal, editor, and AI client controls.
