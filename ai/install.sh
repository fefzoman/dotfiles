#!/usr/bin/env bash

export RTK_TELEMETRY_DISABLED=1
export TRANSFORMERS_VERBOSITY=error
export MCP_TIMEOUT="${MCP_TIMEOUT:-60000}"

__codex_answer() {
  local dir out err rc

  dir="$(mktemp -d "${TMPDIR:-/tmp}/codex-answer.XXXXXX")" || return 1
  out="$dir/answer"
  err="$dir/error"

  codex --ask-for-approval never exec \
    --model gpt-6-sol \
    -c model_reasoning_effort=\"medium\" \
    --sandbox read-only \
    --skip-git-repo-check \
    --output-last-message "$out" \
    "${*:--}" \
    >/dev/null 2>"$err" && rc=0 || rc=$?

  [[ ! -s "$out" ]] || cat "$out"
  if (( rc != 0 )) && [[ -s "$err" ]]; then
    cat "$err" >&2
  fi
  rm -f "$out" "$err"
  rmdir "$dir"
  return "$rc"
}

alias '??'='__codex_answer'

unset -f codex

# Claude has no persistent setting for this; the VS Code extension keeps the default prompt.
claude() {
  local prompt="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/system-prompt.md" arg
  for arg; do [[ "$arg" == --system-prompt* ]] && prompt=""; done
  if [[ -n "$prompt" && -f "$prompt" ]]; then
    command claude --system-prompt-file "$prompt" "$@"
  else
    command claude "$@"
  fi
}

alias claude-work='CLAUDE_CONFIG_DIR="$HOME/.claude-work" claude'
alias codex-work='CODEX_HOME="$HOME/.codex-work" codex'

export PATH="$HOME/.local/bin:${PATH#"$HOME/.local/bin:"}"

# Sourcing configures the shell; executing continues with installation.
[[ "${BASH_SOURCE[0]}" != "$0" ]] && return 0

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
OS="$(uname -s)"
PYTHON_VERSION=3.13

if (( $# > 1 )) || [[ -n "${1:-}" && "${1:-}" != --retrieval-only && "${1:-}" != --docs-only ]]; then
  echo "Usage: $0 [--retrieval-only | --docs-only]" >&2
  exit 2
fi

agent_config() {
  python "$SCRIPT_DIR/agent_config.py" "$@"
}

# The default Claude profile must run without CLAUDE_CONFIG_DIR: setting it,
# even to ~/.claude, moves user MCPs to ~/.claude/.claude.json, which the
# VS Code extension never reads.
with_claude_profile() {
  local profile="$1"
  shift
  if [[ "$profile" == "$HOME/.claude" ]]; then
    env -u CLAUDE_CONFIG_DIR "$@"
  else
    CLAUDE_CONFIG_DIR="$profile" "$@"
  fi
}

warn_live_sessions() {
  local answer=""

  # Upgrades and hook, MCP or skill edits change the prompt prefix open sessions resume with.
  pgrep -f '(^|/)(claude|codex)( |$)' >/dev/null || return 0
  echo "Warning: Claude or Codex sessions are running; resuming them after this install rebuilds their prompt cache." >&2
  [[ -t 0 ]] || { echo "Stop running agents before an unattended install." >&2; return 1; }
  read -r -p "Continue? [y/N] " answer || true
  [[ "$answer" == [yY]* ]] || exit 1
}

install_ai_tools() {
  if [[ "$OS" == Darwin ]]; then
    command -v brew >/dev/null 2>&1 || { echo "Homebrew is required." >&2; exit 1; }
    brew update || return
    if brew list --cask codex >/dev/null 2>&1; then
      brew upgrade --cask codex || return
    else
      brew install --cask codex || return
    fi
    brew list --formula node >/dev/null 2>&1 || brew install node
    brew list --formula rtk >/dev/null 2>&1 || brew install rtk
    type -P uv >/dev/null 2>&1 || brew install uv
  elif [[ "$OS" == Linux ]]; then
    command -v npm >/dev/null 2>&1 || { echo "npm is required." >&2; exit 1; }
    npm install --global --prefix "$HOME/.local" @openai/codex@latest
    curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh |
      env RTK_INSTALL_DIR="$HOME/.local/bin" sh
  else
    echo "Unsupported operating system: $OS" >&2
    exit 1
  fi

  npm install --global --prefix "$HOME/.local" bash-language-server sqllens-language-server@0.5.0
  curl -fsSL https://claude.ai/install.sh | bash -s latest
  UV_TOOL_BIN_DIR="$HOME/.local/bin" "$(type -P uv)" tool install \
    --python "$PYTHON_VERSION" --reinstall "$SCRIPT_DIR/smart-read"
  UV_TOOL_BIN_DIR="$HOME/.local/bin" "$(type -P uv)" tool install \
    --python "$PYTHON_VERSION" --reinstall "$SCRIPT_DIR/agent-feedback"
}

install_feedback_hooks() {
  local suffix
  for suffix in "" -work; do
    CLAUDE_CONFIG_DIR="$HOME/.claude$suffix" CODEX_HOME="$HOME/.codex$suffix" \
      agent-feedback-install-hooks --repo "$SCRIPT_DIR/.." || return
  done
}

configure_rtk() {
  local profile rtk_bin

  rtk_bin="$(command -v rtk)"
  RTK_TELEMETRY_DISABLED=1 "$rtk_bin" telemetry disable
  for profile in "$HOME/.codex" "$HOME/.codex-work"; do
    RTK_TELEMETRY_DISABLED=1 CODEX_HOME="$profile" \
      "$rtk_bin" init -g --codex --no-trust-filters
    agent_config codex-shell-path "$profile/config.toml" "$PATH"
  done
  for profile in "$HOME/.claude" "$HOME/.claude-work"; do
    RTK_TELEMETRY_DISABLED=1 with_claude_profile "$profile" \
      "$rtk_bin" init -g --agent claude --auto-patch --no-trust-filters
  done
}

install_ponytail() {
  local claude_bin codex_bin profile

  codex_bin="$(type -P codex)"
  for profile in "$HOME/.codex" "$HOME/.codex-work"; do
    CODEX_HOME="$profile" "$codex_bin" plugin marketplace add \
      DietrichGebert/ponytail --json >/dev/null 2>&1 || {
      # A 'ponytail' marketplace left over from another source blocks the add.
      CODEX_HOME="$profile" "$codex_bin" plugin marketplace remove \
        ponytail >/dev/null 2>&1 || true
      CODEX_HOME="$profile" "$codex_bin" plugin marketplace add \
        DietrichGebert/ponytail --json >/dev/null
    }
    CODEX_HOME="$profile" "$codex_bin" plugin marketplace upgrade \
      ponytail --json >/dev/null
    CODEX_HOME="$profile" "$codex_bin" plugin add \
      ponytail@ponytail --json >/dev/null
    sed -i.bak 's/^codex_hooks[[:space:]]*=/hooks =/' "$profile/config.toml"
    rm -f "$profile/config.toml.bak"
    echo "==> Ponytail installed for $profile"
  done

  claude_bin="$(type -P claude)"
  for profile in "$HOME/.claude" "$HOME/.claude-work"; do
    with_claude_profile "$profile" "$claude_bin" plugin marketplace add \
      DietrichGebert/ponytail >/dev/null 2>&1 ||
      with_claude_profile "$profile" "$claude_bin" plugin marketplace update \
        ponytail >/dev/null
    with_claude_profile "$profile" "$claude_bin" plugin install \
      --scope user --yes ponytail@ponytail --json >/dev/null 2>&1 ||
      with_claude_profile "$profile" "$claude_bin" plugin update \
        --scope user --yes ponytail@ponytail --json >/dev/null
    echo "==> Ponytail installed for $profile"
  done
}

install_superpowers() {
  local claude_bin codex_bin profile

  codex_bin="$(type -P codex)"
  for profile in "$HOME/.codex" "$HOME/.codex-work"; do
    if CODEX_HOME="$profile" "$codex_bin" plugin list --json |
      agent_config codex-plugin-enabled superpowers@openai-curated superpowers@superpowers-dev; then
      echo "==> Superpowers already enabled for $profile"
      continue
    fi
    CODEX_HOME="$profile" "$codex_bin" plugin marketplace add obra/superpowers --json >/dev/null || return
    CODEX_HOME="$profile" "$codex_bin" plugin marketplace upgrade superpowers-dev --json >/dev/null || return
    CODEX_HOME="$profile" "$codex_bin" plugin add superpowers@superpowers-dev --json >/dev/null || return
    echo "==> Superpowers installed for $profile"
  done

  claude_bin="$(type -P claude)"
  for profile in "$HOME/.claude" "$HOME/.claude-work"; do
    if with_claude_profile "$profile" "$claude_bin" plugin list --json |
      agent_config claude-plugin-enabled superpowers@claude-plugins-official superpowers@superpowers-dev; then
      echo "==> Superpowers already enabled for $profile"
      continue
    fi
    with_claude_profile "$profile" "$claude_bin" plugin marketplace add \
      anthropics/claude-plugins-official >/dev/null 2>&1 ||
      with_claude_profile "$profile" "$claude_bin" plugin marketplace update \
        claude-plugins-official >/dev/null || return
    with_claude_profile "$profile" "$claude_bin" plugin install \
      --scope user --yes superpowers@claude-plugins-official --json >/dev/null || return
    echo "==> Superpowers installed for $profile"
  done
}

install_global_agents() {
  local profile skill legacy backup
  local config_dir="$HOME/.config/dotfiles"
  local skills=(natural-article navigation-retrieval md-to-html ui-engineering)
  [[ "${1:-}" != --retrieval-only ]] || skills=(navigation-retrieval ui-engineering)
  if [[ "${1:-}" != --docs-only ]]; then
    mkdir -p "$config_dir" "$HOME/.local/bin"
    install -m 0644 "$SCRIPT_DIR/evidence-engine"/evidence_{engine,state,verify,workflow}.py "$config_dir/"
    install -m 0644 "$SCRIPT_DIR/skills/navigation-retrieval/scripts/lsp.lua" "$config_dir/evidence_lsp.lua"
    install -m 0755 "$SCRIPT_DIR/evidence-engine/evidence-engine" "$HOME/.local/bin/evidence-engine"
  fi

  # Partial modes skip configure_rtk, so they restore its RTK import themselves.
  for profile in "$HOME/.codex" "$HOME/.codex-work"; do
    mkdir -p "$profile"
    install -m 0644 "$SCRIPT_DIR/codex/__AGENTS.md" "$profile/AGENTS.md"
    if [[ -n "${1:-}" && -f "$profile/RTK.md" ]]; then
      printf '\n@%s/RTK.md\n' "$profile" >> "$profile/AGENTS.md"
    fi
    if [[ -z "${1:-}" ]]; then
      install -m 0644 "$SCRIPT_DIR/codex-model-instructions.md" "$profile/model-instructions.md"
      agent_config codex-model-instructions "$profile/config.toml" "$profile/model-instructions.md"
    elif [[ "$1" == --retrieval-only ]]; then
      agent_config codex-shell-path "$profile/config.toml" "$PATH" "$HOME/.local/bin"
    fi
  done
  for profile in "$HOME/.claude" "$HOME/.claude-work"; do
    mkdir -p "$profile/commands"
    install -m 0644 "$SCRIPT_DIR/claude/__AGENTS.md" "$profile/CLAUDE.md"
    if [[ -n "${1:-}" && -f "$profile/RTK.md" ]]; then
      printf '\n@RTK.md\n' >> "$profile/CLAUDE.md"
    fi
    if [[ -z "${1:-}" ]]; then
      install -m 0644 "$SCRIPT_DIR/claude-system-prompt.md" "$profile/system-prompt.md"
    fi
  done
  for profile in "$HOME/.codex" "$HOME/.codex-work" "$HOME/.claude" "$HOME/.claude-work"; do
    for skill in "${skills[@]}"; do
      mkdir -p "$profile/skills/$skill"
      cp -R "$SCRIPT_DIR/skills/$skill/." "$profile/skills/$skill/"
    done
    legacy="$profile/skills/code-retrieval"
    if [[ -f "$legacy/SKILL.md" ]] && grep -Fxq 'name: code-retrieval' "$legacy/SKILL.md"; then
      backup="$(mktemp -d "$profile/.code-retrieval-backup.XXXXXX")"
      mv "$legacy" "$backup/"
    fi
  done
}

check_retrieval_install() {
  local profile
  "$HOME/.local/bin/python3" -c '
import os, shutil, subprocess, sys
from pathlib import Path

if sys.version_info < (3, 11):
    raise SystemExit(f"Retrieval requires Python 3.11+: got {sys.version.split()[0]}")
import tomllib

paths = {"installer": os.environ["PATH"]}
for profile in (".codex", ".codex-work"):
    with (Path.home() / profile / "config.toml").open("rb") as config:
        paths[profile] = tomllib.load(config)["shell_environment_policy"]["set"]["PATH"]
for profile, path in paths.items():
    for tool in ("git", "rg"):
        if not shutil.which(tool, path=path):
            raise SystemExit(f"{profile}: {tool} is missing from PATH")
    child = subprocess.check_output(["python3", "-c", "import sys, tomllib; print(sys.executable)"],
                                    env=dict(os.environ, PATH=path), text=True)
    if child.strip() != sys.executable:
        raise SystemExit(f"{profile}: child Python is {child.strip()}")
print("Retrieval Python:", sys.version.split()[0], sys.executable)
'
  for profile in "$HOME/.codex" "$HOME/.codex-work" "$HOME/.claude" "$HOME/.claude-work"; do
    rg -qxF 'name: navigation-retrieval' "$profile/skills/navigation-retrieval/SKILL.md"
  done
  "$HOME/.local/bin/evidence-engine" doctor
  echo "Retrieval checks passed locally. Restart clients and shells to load the updated settings."
}

scope_platform_plugins() {
  agent_config scope-plugins codex "$HOME/.codex"
  agent_config scope-plugins claude "$HOME/.claude"
}

install_codex_hooks() {
  local config_dir="$HOME/.config/dotfiles" profile

  mkdir -p "$config_dir"
  install -m 0755 "$SCRIPT_DIR/codex/codex_compact_warning.py" "$SCRIPT_DIR/codex/codex_rtk_hook.py" \
    "$config_dir/"
  for profile in "$HOME/.codex" "$HOME/.codex-work"; do
    mkdir -p "$profile"
    agent_config codex-hooks "$profile/hooks.json" "$SCRIPT_DIR/codex/codex-hooks.json"
    agent_config codex-statusline "$profile/config.toml"
    agent_config codex-effort "$profile/config.toml"
    agent_config codex-permissions "$profile/config.toml"
  done
}

install_claude_hook() {
  local script="$1" setting="$2" config_dir="$HOME/.config/dotfiles" profile

  mkdir -p "$config_dir"
  install -m 0755 "$SCRIPT_DIR/$script" "$config_dir/"
  for profile in "$HOME/.claude" "$HOME/.claude-work"; do
    mkdir -p "$profile"
    agent_config "$setting" "$profile/settings.json"
  done
}

install_idle_compact() {
  local config_dir="$HOME/.config/dotfiles" name profile

  mkdir -p "$config_dir"
  install -m 0755 "$SCRIPT_DIR/idle_compact.py" "$config_dir/idle_compact.py"
  for name in pitstop checkpoint; do
    mkdir -p "$HOME/.agents/skills/$name"
    install -m 0644 "$SCRIPT_DIR/codex/$name/SKILL.md" "$HOME/.agents/skills/$name/SKILL.md"
  done
  for profile in "$HOME/.claude" "$HOME/.claude-work"; do
    mkdir -p "$profile/commands"
    install -m 0644 "$SCRIPT_DIR/claude/pitstop.md" "$SCRIPT_DIR/claude/checkpoint.md" "$profile/commands/"
    agent_config idle-compact "$profile/settings.json"
  done
}

configure_claude_settings() {
  local claude_bin listing profile

  claude_bin="$(type -P claude)"
  for profile in "$HOME/.claude" "$HOME/.claude-work"; do
    mkdir -p "$profile"
    listing="$(with_claude_profile "$profile" "$claude_bin" mcp list 2>/dev/null || true)"
    agent_config attribution "$profile/settings.json"
    agent_config connectors "$profile/settings.json" "$listing"
    agent_config context-trim "$profile/settings.json"
    agent_config effort "$profile/settings.json"
    agent_config claude-permissions "$profile/settings.json"
  done
}

configure_context_efficiency() {
  local agent profile
  for agent in codex claude; do
    for profile in "$HOME/.$agent" "$HOME/.$agent-work"; do
      agent_config context-efficiency "$agent" "$profile" || return
    done
  done
}

install_shell_config() {
  local config_dir="$HOME/.config/dotfiles"

  mkdir -p "$config_dir"
  # Keep the filename sourced by existing .bashrc entries.
  install -m 0644 "$SCRIPT_DIR/install.sh" "$config_dir/ai-install.sh"
  if ! grep -q '^# BEGIN AI TOOLING$' "$HOME/.bashrc" 2>/dev/null; then
    cat "$SCRIPT_DIR/bashrc-snippet.sh" >> "$HOME/.bashrc"
  fi
}

if [[ "${1:-}" == --retrieval-only ]]; then
  warn_live_sessions || exit 1
  install_global_agents --retrieval-only
  install -m 0644 "$SCRIPT_DIR/install.sh" "$HOME/.config/dotfiles/ai-install.sh"
  check_retrieval_install
  exit 0
fi

if [[ "${1:-}" == --docs-only ]]; then
  warn_live_sessions || exit 1
  install_global_agents --docs-only
  exit 0
fi

warn_live_sessions || exit 1
echo "==> Installing AI command-line tools..."
install_ai_tools
echo "==> Installing global Codex and Claude instructions..."
install_global_agents
echo "==> Installing Codex command and compact-warning hooks..."
install_codex_hooks
echo "==> Configuring RTK for Codex and Claude profiles..."
configure_rtk
echo "==> Installing Claude compact-warning status line..."
install_claude_hook claude/claude_compact_statusline.py statusline
echo "==> Installing idle compaction hooks..."
install_idle_compact
echo "==> Installing smart-read hints for large whole-file reads..."
install_claude_hook read_hint.py read-hint
echo "==> Disabling Claude attribution and unused claude.ai connectors, trimming context, setting effort..."
configure_claude_settings
echo "==> Installing Ponytail for Codex and Claude profiles..."
install_ponytail
echo "==> Installing Superpowers for Codex and Claude profiles..."
install_superpowers
echo "==> Keeping platform plugins in work profiles; preserving work plugin selections..."
scope_platform_plugins
echo "==> Limiting startup context and making Superpowers opt-in..."
configure_context_efficiency || exit 1
echo "==> Installing repository-scoped feedback hooks in personal and work profiles..."
install_feedback_hooks
echo "==> Installing Codex and Claude token profiler..."
bash "$SCRIPT_DIR/token-profiler/install.sh"
echo "==> Installing AI shell configuration..."
install_shell_config
check_retrieval_install
echo "==> Review new or changed Codex hooks in /hooks; Claude user and plugin hooks run by default."
echo "==> Running LLM toolchain smoke test..."
bash "$SCRIPT_DIR/smoke-test.sh"
