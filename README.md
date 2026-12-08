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

The base setup supplies familiar CLI tools such as Git, ripgrep, ast-grep,
Python, Terraform and kubectl. AWS CLI, Helm and Minikube get completions if
already installed. See [keybindings](keybindings.md) for the terminal,
editor and agent shortcuts.

| Command | Use |
|---|---|
| `term` | Open Alacritty, which attaches to tmux |
| `v`, `tf`, `k` | Neovim, Terraform and kubectl |
| `glow README.md` | Render Markdown in the terminal |
| `codex`, `claude` | Native clients with shared policy and opt-in skills |
| `?? QUESTION` | Short read-only Codex answer with its own model and effort override |
| `smart-read search QUERY --lexical` | Bounded local code discovery in a Git repository |
| `token-profiler codex short` / `token-profiler claude short` | Summarize recorded usage locally |
| `agent-feedback scan` | Diagnose recurring failures from saved local transcripts |

Everyday retrieval uses **Configuration C**: native direct reads, scoped
ripgrep, structural search and local language servers, plus bounded lexical
Smart Read. The shared policy advises the agent which route to use; the
optional retrieval guard is off by default. For profile refreshes and
tool-specific commands, see the operational guide.

## Documentation

- [AI toolchain](ai/TOOLCHAIN.md): configuration, operation and permissions.
- [AI toolchain inventory](ai/INVENTORY.md): components, inspected profiles,
  dependencies, and Codex/Claude capability comparison.
- [Optimization principles](ai/OPTIMIZATION-PRINCIPLES.md): how to assess
  opportunities and decide whether to adopt a candidate.
- [Retrieval research record](ai/RETRIEVAL-RESEARCH.md): results, decisions
  and archived evidence for the closed research cycle.
