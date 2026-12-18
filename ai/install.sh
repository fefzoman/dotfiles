#!/usr/bin/env bash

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

export PATH="$HOME/.local/bin:${PATH#"$HOME/.local/bin:"}"

# Sourcing configures the shell; executing continues with installation.
[[ "${BASH_SOURCE[0]}" != "$0" ]] && return 0

set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
OS="$(uname -s)"
PYTHON_VERSION=3.13

if (( $# > 1 )) || [[ -n "${1:-}" && "${1:-}" != --retrieval-only && "${1:-}" != --docs-only && "${1:-}" != --agent-seq-only ]]; then
  echo "Usage: $0 [--retrieval-only | --docs-only | --agent-seq-only]" >&2
  exit 2
fi

if [[ "${1:-}" == --agent-seq-only ]]; then
  mkdir -p "$HOME/.local/bin"
  install -m 0755 "$SCRIPT_DIR/agent-seq/agent-seq" "$HOME/.local/bin/"
  bash "$SCRIPT_DIR/smoke-test.sh" --agent-seq-only
  exit 0
fi

agent_config() {
  python "$SCRIPT_DIR/agent_config.py" "$@"
}

# Setting CLAUDE_CONFIG_DIR moves user MCPs away from the VS Code extension.
with_default_claude() {
  env -u CLAUDE_CONFIG_DIR "$@"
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
  case "$OS" in
    Darwin)
      source "$SCRIPT_DIR/../brew-env.sh"
      load_brew || { echo "Homebrew is required; run the base setup first." >&2; return 1; }
      brew list --formula node >/dev/null 2>&1 || brew install node
      brew list --formula uv >/dev/null 2>&1 || brew install uv
      export PATH="$HOME/.local/bin:${PATH#"$HOME/.local/bin:"}"
      ;;
    Linux) ;;
    *) echo "Unsupported operating system: $OS" >&2; return 1 ;;
  esac

  local tool
  for tool in npm uv python; do
    type -P "$tool" >/dev/null || { echo "$tool is required on PATH; run the base setup first." >&2; return 1; }
  done
  npm install --global --prefix "$HOME/.local" @openai/codex@latest
  npm install --global --prefix "$HOME/.local" bash-language-server sqllens-language-server@0.5.0
  curl -fsSL https://claude.ai/install.sh | bash -s latest
  UV_TOOL_BIN_DIR="$HOME/.local/bin" "$(type -P uv)" tool install \
    --python "$PYTHON_VERSION" --reinstall "$SCRIPT_DIR/smart-read"
  UV_TOOL_BIN_DIR="$HOME/.local/bin" "$(type -P uv)" tool install \
    --python "$PYTHON_VERSION" --reinstall "$SCRIPT_DIR/agent-feedback"
}

install_feedback_hooks() {
  CLAUDE_CONFIG_DIR="$HOME/.claude" CODEX_HOME="$HOME/.codex" \
    agent-feedback-install-hooks --repo "$SCRIPT_DIR/.."
}

install_ponytail() {
  local claude_bin codex_bin profile

  codex_bin="$(type -P codex)"
  profile="$HOME/.codex"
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

  claude_bin="$(type -P claude)"
  profile="$HOME/.claude"
  with_default_claude "$claude_bin" plugin marketplace add \
    DietrichGebert/ponytail >/dev/null 2>&1 ||
    with_default_claude "$claude_bin" plugin marketplace update \
      ponytail >/dev/null
  with_default_claude "$claude_bin" plugin install \
    --scope user --yes ponytail@ponytail --json >/dev/null 2>&1 ||
    with_default_claude "$claude_bin" plugin update \
      --scope user --yes ponytail@ponytail --json >/dev/null
  echo "==> Ponytail installed for $profile"
}

install_global_agents() {
  local profile skill codex_profile="$HOME/.codex" claude_profile="$HOME/.claude"
  local skills=(navigation-retrieval html-compose ui-engineering brainstorming writing-plans adaptive-context-hierarchy)
  if [[ "${1:-}" == --retrieval-only ]]; then
    skills=(navigation-retrieval ui-engineering)
    codex_profile="${CODEX_HOME:-$codex_profile}"
    claude_profile="${CLAUDE_CONFIG_DIR:-$claude_profile}"
  fi

  profile="$codex_profile"
  mkdir -p "$profile"
  install -m 0644 "$SCRIPT_DIR/__AGENTS.md" "$profile/AGENTS.md"
  if [[ -z "${1:-}" ]]; then
    install -m 0644 "$SCRIPT_DIR/codex-model-instructions.md" "$profile/model-instructions.md"
    agent_config codex-model-instructions "$profile/config.toml" "$profile/model-instructions.md"
    agent_config codex-shell-path "$profile/config.toml" "$PATH"
  elif [[ "$1" == --retrieval-only ]]; then
    agent_config codex-shell-path "$profile/config.toml" "$PATH" "$HOME/.local/bin"
  fi
  profile="$claude_profile"
  mkdir -p "$profile/commands"
  install -m 0644 "$SCRIPT_DIR/__AGENTS.md" "$profile/AGENTS.md"
  # Earlier installs copied the policy here; leaving it would load the policy twice.
  rm -f "$profile/CLAUDE.md"
  if [[ -z "${1:-}" ]]; then
    install -m 0644 "$SCRIPT_DIR/claude-system-prompt.md" "$profile/system-prompt.md"
  fi
  for profile in "$codex_profile" "$claude_profile"; do
    for skill in "${skills[@]}"; do
      mkdir -p "$profile/skills/$skill"
      cp -R "$SCRIPT_DIR/skills/$skill/." "$profile/skills/$skill/"
    done
  done
  if [[ "${1:-}" != --retrieval-only ]]; then
    for profile in "$HOME/.agents" "$claude_profile"; do
      mkdir -p "$profile/skills/agent-feedback-analysis"
      cp -R "$SCRIPT_DIR/skills/agent-feedback-analysis/." "$profile/skills/agent-feedback-analysis/"
    done
  fi
}

check_retrieval_install() {
  local profile codex_profile="${CODEX_HOME:-$HOME/.codex}" claude_profile="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
  "$HOME/.local/bin/python3" -c '
import os, shutil, subprocess, sys
from pathlib import Path

if sys.version_info < (3, 11):
    raise SystemExit(f"Retrieval requires Python 3.11+: got {sys.version.split()[0]}")
import tomllib

paths = {"installer": os.environ["PATH"]}
with (Path(sys.argv[1]) / "config.toml").open("rb") as config:
    paths[".codex"] = tomllib.load(config)["shell_environment_policy"]["set"]["PATH"]
for profile, path in paths.items():
    for tool in ("git", "rg"):
        if not shutil.which(tool, path=path):
            raise SystemExit(f"{profile}: {tool} is missing from PATH")
    child = subprocess.check_output(["python3", "-c", "import sys, tomllib; print(sys.executable)"],
                                    env=dict(os.environ, PATH=path), text=True)
    if child.strip() != sys.executable:
        raise SystemExit(f"{profile}: child Python is {child.strip()}")
print("Retrieval Python:", sys.version.split()[0], sys.executable)
' "$codex_profile"
  for profile in "$codex_profile" "$claude_profile"; do
    rg -qxF 'name: navigation-retrieval' "$profile/skills/navigation-retrieval/SKILL.md"
  done
  echo "Retrieval checks passed locally. Restart clients and shells to load the updated settings."
}

install_codex_hooks() {
  local config_dir="$HOME/.config/dotfiles" profile="$HOME/.codex"

  mkdir -p "$config_dir"
  install -m 0755 "$SCRIPT_DIR/codex/codex_compact_warning.py" "$SCRIPT_DIR/codex/codex_statusline.py" "$config_dir/"
  mkdir -p "$profile"
  agent_config codex-hooks "$profile/hooks.json" "$SCRIPT_DIR/codex/codex-hooks.json"
  agent_config codex-statusline "$profile/config.toml"
  agent_config codex-effort "$profile/config.toml"
  agent_config codex-permissions "$profile/config.toml"
}

install_claude_hook() {
  local script="$1" setting="$2" config_dir="$HOME/.config/dotfiles" profile="$HOME/.claude"

  mkdir -p "$config_dir"
  install -m 0755 "$SCRIPT_DIR/$script" "$config_dir/"
  mkdir -p "$profile"
  agent_config "$setting" "$profile/settings.json"
}

install_idle_compact() {
  local config_dir="$HOME/.config/dotfiles" name profile="$HOME/.claude"

  mkdir -p "$config_dir"
  install -m 0755 "$SCRIPT_DIR/idle_compact.py" "$config_dir/idle_compact.py"
  for name in pitstop checkpoint; do
    mkdir -p "$HOME/.agents/skills/$name"
    install -m 0644 "$SCRIPT_DIR/codex/$name/SKILL.md" "$HOME/.agents/skills/$name/SKILL.md"
  done
  mkdir -p "$profile/commands"
  install -m 0644 "$SCRIPT_DIR/claude/pitstop.md" "$SCRIPT_DIR/claude/checkpoint.md" "$profile/commands/"
  agent_config idle-compact "$profile/settings.json"
}

configure_claude_settings() {
  local claude_bin listing profile="$HOME/.claude"

  claude_bin="$(type -P claude)"
  mkdir -p "$profile"
  listing="$(with_default_claude "$claude_bin" mcp list 2>/dev/null || true)"
  agent_config attribution "$profile/settings.json"
  agent_config connectors "$profile/settings.json" "$listing"
  agent_config context-trim "$profile/settings.json"
  agent_config effort "$profile/settings.json"
  agent_config claude-permissions "$profile/settings.json"
}

configure_context_efficiency() {
  agent_config context-efficiency codex "$HOME/.codex" || return
  agent_config context-efficiency claude "$HOME/.claude"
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
  env -u CODEX_HOME -u CLAUDE_CONFIG_DIR python "$SCRIPT_DIR/hooks/install_guard.py" remove
  install_global_agents --retrieval-only
  mkdir -p "$HOME/.config/dotfiles"
  install -m 0644 "$SCRIPT_DIR/install.sh" "$HOME/.config/dotfiles/ai-install.sh"
  check_retrieval_install
  exit 0
fi

if [[ "${1:-}" == --docs-only ]]; then
  warn_live_sessions || exit 1
  echo "==> Refreshing Codex and Claude policies and skills in the default homes..."
  install_global_agents --docs-only
  echo "==> Docs refresh complete. Restart Codex and Claude to load the updates."
  exit 0
fi

warn_live_sessions || exit 1
echo "==> Installing AI command-line tools..."
install_ai_tools
echo "==> Keeping default retrieval hooks inactive..."
env -u CODEX_HOME -u CLAUDE_CONFIG_DIR python "$SCRIPT_DIR/hooks/install_guard.py" remove
echo "==> Installing global Codex and Claude instructions..."
install_global_agents
echo "==> Installing Codex command and compact-warning hooks..."
install_codex_hooks
echo "==> Installing Claude compact-warning status line..."
install_claude_hook claude/claude_compact_statusline.py statusline
echo "==> Installing idle compaction hooks..."
install_idle_compact
echo "==> Disabling Claude attribution and unused claude.ai connectors, trimming context, setting effort..."
configure_claude_settings
echo "==> Installing Ponytail for Codex and Claude profiles..."
install_ponytail
echo "==> Limiting startup context and disabling copy-on-select..."
configure_context_efficiency || exit 1
echo "==> Installing repository-scoped feedback hooks for Codex and Claude..."
install_feedback_hooks
echo "==> Installing Codex and Claude token profiler..."
bash "$SCRIPT_DIR/token-profiler/install.sh"
echo "==> Installing AI shell configuration..."
install_shell_config
CODEX_HOME="$HOME/.codex" CLAUDE_CONFIG_DIR="$HOME/.claude" check_retrieval_install
echo "==> Review new or changed Codex hooks in /hooks; Claude user and plugin hooks run by default."
echo "==> Running LLM toolchain smoke test..."
env -u CODEX_HOME -u CLAUDE_CONFIG_DIR bash "$SCRIPT_DIR/smoke-test.sh"
