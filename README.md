# Dotfiles

A terminal and coding setup for macOS, Debian and Ubuntu (Linux x86-64 and
ARM64). It configures Bash, Alacritty, tmux and Neovim, installs common
development tools, and supplies a shared local toolchain for Codex and
Claude Code.

## Install

Review [the AI profile permissions](ai/TOOLCHAIN.md#permissions) before a
full install. Close running coding agents before changing their profiles.
Review the [VSCodium settings](config/vscodium/settings.json) before activating:
the bundled preset disables Workspace Trust.

On macOS, install the Xcode Command Line Tools (`xcode-select --install`) first.
Setup installs Homebrew if needed, then uses it to install Bash and other tools.
On Debian/Ubuntu, setup uses apt for system packages.

```bash
chmod +x ./activate.sh
./activate.sh
```

Use `./activate.sh auto-approve` for non-interactive package installation.
It does not bypass passwords: privileged steps are skipped with an error if
non-interactive administrator access is unavailable. Run `sudo -v` first if
those steps are needed.

The base installer uses Homebrew Python 3.13 on macOS, with a uv fallback if
that Python fails its runtime check. On Debian/Ubuntu it uses uv-managed
Python 3.13. It migrates top-level packages without uninstalling older Python versions.

For a targeted install, run `bash ./base-macos.sh` or `bash ./base-linux.sh`
for system tooling, or `bash ./ai/install.sh` for the default AI profiles.

## Installed tools

`./activate.sh` runs the platform's base installer, installs the AI tooling,
and applies terminal and editor presets. The base setup installs or uses the following:

| Base setup | Tools |
|---|---|
| Shell and terminal | Bash, Bash completion, Alacritty, tmux, BlexMono and JetBrainsMono Nerd Fonts |
| Files, search and help | `fd`, `fzf`, `ripgrep` (`rg`), `tree`, `ranger`, `ast-grep`, Glow (`glow`) and `tldr` |
| Git, downloads and monitoring | Git, GitHub CLI (`gh`), LazyGit, `curl`, `btop` (best effort on Debian/Ubuntu) |
| Editor and language tooling | [VSCodium](https://github.com/VSCodium/vscodium/releases/latest) (Homebrew on macOS, upstream `.deb` on Debian/Ubuntu); Neovim with vim-plug, [configured plugins](config/nvim/init.vim) and Tree-sitter parsers; `tree-sitter-cli`, `clangd`, `clang-tidy` and `basedpyright` |
| Runtimes and infrastructure | Python 3.13 with `pip`, Node.js with `npm` and `npx`, `kubectl`, Terraform and `yq` |

On macOS, setup uses Homebrew for LLVM, `pstree`, fonts and other tools,
and installs Alacritty from its checksum-verified upstream disk image.
On Debian/Ubuntu, setup uses upstream builds for Node.js 22, Neovim 0.13.0,
`kubectl`, Terraform, `yq`, GitHub CLI, LazyGit and Glow.
On Debian/Ubuntu, the base installer also installs
`build-essential`, `ca-certificates`, `dconf-cli`, `fd-find` (linked as `fd`),
`fontconfig`, `libc-bin`, `psmisc`, `unzip`, `wget`, `xclip` and `xz-utils`.
AWS CLI, Helm and Minikube are not installed; Bash adds completions when
`aws_completer`, `helm` or `minikube` are available.

The base installer adds the VSCodium clangd extension for C/C++ formatting
and Ruff for Python formatting. Reload VSCodium if it was already open.

| AI setup | Tools |
|---|---|
| Coding agents and plugin | Codex (`codex`), Claude Code (`claude`) and Ponytail for both |
| Language servers | `bash-language-server` and `sqllens-language-server` |
| Local retrieval and diagnostics | `smart-read`, `agent-feedback`, `agent-feedback-install-hooks`, `token-profiler` and `token-count` (with `tiktoken`) |

On macOS, the standalone AI installer uses Homebrew to install Node.js and
`uv` if needed. On Debian/Ubuntu, it expects `npm` and `uv` on `PATH`.
Both platforms require `python` on `PATH`. See the
[AI toolchain inventory](ai/INVENTORY.md) for installed skills and hooks, and
[keybindings](keybindings.md) for shortcuts such as `term` (Alacritty) and
`??` (a short, read-only Codex answer).

Activation applies Alacritty, VSCodium, and (on macOS) Terminal and any local
Orca profile. To reapply these presets without reinstalling, run:

```bash
python manual/apply-terminals.py
```

The script merges VSCodium settings and, on macOS, adds the
[shortcuts](config/vscodium/keybindings.json) to the default VSCodium profile.
Changed files are backed up. If your VSCodium files contain comments or trailing
commas, the script rejects them without rewriting them; merge the presets in
VSCodium instead.

## Documentation

- [AI toolchain](ai/TOOLCHAIN.md): configuration, operation and permissions.
- [AI toolchain inventory](ai/INVENTORY.md): components, inspected profiles,
  dependencies, and Codex/Claude capability comparison.
- [Optimization principles](ai/OPTIMIZATION-PRINCIPLES.md): how to assess
  opportunities and decide whether to adopt a candidate.
- [Retrieval research record](ai/RETRIEVAL-RESEARCH.md): results, decisions
  and archived evidence for the closed research cycle.
