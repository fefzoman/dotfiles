# Dotfiles

A terminal and coding setup for macOS, Debian and Ubuntu (Linux x86-64 and
ARM64). It configures Bash, Alacritty, tmux and Neovim, installs common
development tools, and supplies a shared local toolchain for Codex and
Claude Code.

## Install

Review [the AI profile permissions](ai/TOOLCHAIN.md#permissions) before a
full install. Close running coding agents before changing their profiles.

```bash
chmod +x ./activate.sh
./activate.sh
```

Use `./activate.sh auto-approve` for non-interactive package installation.
It does not bypass passwords: privileged steps are skipped with an error if
non-interactive administrator access is unavailable. Run `sudo -v` first if
those steps are needed.

Only activation switches the login shell to Bash and backs up old shell
files. It verifies the switch before resetting shell configuration.
Backups are under `~/.shell-reset-backup/`; existing Alacritty, Neovim and
tmux configurations get timestamped backups. Restart Alacritty and any
affected tmux shells; log out and back in after a login-shell change.

The base installer targets Python 3.13, updates user-level CLI packages,
and migrates top-level Python packages to the selected runtime. On macOS
it may remove unused older Python versions; review the base installer
before running it on a machine with other Python workflows.

For a targeted install, run `bash ./base-macos.sh` or `bash ./base-linux.sh`
for system tooling, or `bash ./ai/install.sh` for the default AI profiles.
The AI installer runs a read-only smoke check; run
`bash ./ai/smoke-test.sh --strict` separately to make warnings fail. It does
not make model or API requests.

## Installed tools

`./activate.sh` runs the platform's base installer and then installs the AI
tooling. This list covers tools and support packages the scripts select
directly, not everything the package managers pull in as dependencies.

| Base setup | Tools |
|---|---|
| Shell and terminal | Bash, Bash completion, Alacritty, tmux, BlexMono and JetBrainsMono Nerd Fonts |
| Files, search and help | `fd`, `fzf`, `ripgrep` (`rg`), `tree`, `ranger`, `ast-grep`, Glow (`glow`) and `tldr` |
| Git, downloads and monitoring | Git, LazyGit, `curl`, `btop` (best effort on Debian/Ubuntu) |
| Editor and language tooling | Neovim with vim-plug, [configured plugins](config/nvim/init.vim) and Tree-sitter parsers; `tree-sitter-cli`, `clangd` and `basedpyright` |
| Runtimes and infrastructure | Python 3.13 with `pip`, Node.js with `npm` and `npx` (Node.js 22 on Debian/Ubuntu, with `corepack` linked if present), `kubectl`, Terraform and `yq` |

On macOS, the base installer bootstraps Homebrew if needed, installs LLVM
and `pstree`, and uses `uv` if Homebrew's Python fails its runtime check.
On Debian/Ubuntu, it uses `uv` for Python and also installs
`build-essential`, `ca-certificates`, `dconf-cli`, `fd-find` (linked as `fd`),
`fontconfig`, `libc-bin`, `psmisc`, `unzip`, `wget`, `xclip` and `xz-utils`.
Activation also requests `wget` and `dconf-cli` through the package manager.
AWS CLI, Helm and Minikube are not installed; Bash adds completions when
`aws_completer`, `helm` or `minikube` are available.

| AI setup | Tools |
|---|---|
| Coding agents and plugin | Codex (`codex`), Claude Code (`claude`) and Ponytail for both |
| Language servers | `bash-language-server` and `sqllens-language-server` |
| Local retrieval and diagnostics | `smart-read`, `agent-feedback`, `agent-feedback-install-hooks`, `token-profiler` and `token-count` (with `tiktoken`) |

The AI installer ensures `uv` and Homebrew's Node.js formula on macOS; on
Debian/Ubuntu it uses the tools from the base setup. See the
[AI toolchain inventory](ai/INVENTORY.md) for installed skills and hooks, and
[keybindings](keybindings.md) for shortcuts such as `term` (Alacritty) and
`??` (a short, read-only Codex answer).

## Documentation

- [AI toolchain](ai/TOOLCHAIN.md): configuration, operation and permissions.
- [AI toolchain inventory](ai/INVENTORY.md): components, inspected profiles,
  dependencies, and Codex/Claude capability comparison.
- [Optimization principles](ai/OPTIMIZATION-PRINCIPLES.md): how to assess
  opportunities and decide whether to adopt a candidate.
- [Retrieval research record](ai/RETRIEVAL-RESEARCH.md): results, decisions
  and archived evidence for the closed research cycle.
