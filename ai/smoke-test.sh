#!/usr/bin/env bash
set -uo pipefail

export PATH="$HOME/.local/bin:$PATH"

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
STRICT=0
PASSES=0
WARNINGS=0
FAILURES=0

usage() {
  echo "Usage: $0 [--strict | --agent-seq-only]" >&2
  exit 2
}

case "${1:-}" in
  "") ;;
  --strict) STRICT=1 ;;
  --agent-seq-only) ;;
  *) usage ;;
esac
(( $# <= 1 )) || usage

pass() {
  PASSES=$((PASSES + 1))
  printf 'PASS  %s\n' "$1"
}

warn() {
  WARNINGS=$((WARNINGS + 1))
  printf 'WARN  %s\n' "$1"
}

fail() {
  FAILURES=$((FAILURES + 1))
  printf 'FAIL  %s\n' "$1"
}

check() {
  local ok="$1" bad="$2"
  shift 2

  if "$@" >/dev/null 2>&1; then
    pass "$ok"
  else
    fail "$bad"
  fi
}

agent_config() {
  python "$SCRIPT_DIR/agent_config.py" "$@"
}

if [[ "${1:-}" == --agent-seq-only ]]; then
  check "Installed agent-seq matches the repository" "Installed agent-seq is missing or stale" \
    cmp -s "$SCRIPT_DIR/agent-seq/agent-seq" "$HOME/.local/bin/agent-seq"
  check "agent-seq starts from the maintained PATH" "agent-seq failed to start" agent-seq run --help
  (( FAILURES == 0 ))
  exit $?
fi

echo "LLM toolchain smoke test"
echo "========================"

for command_name in python codex claude token-profiler token-count smart-read agent-feedback agent-feedback-install-hooks node uv; do
  check "$command_name is available" "$command_name is missing" \
    command -v "$command_name"
done

check "Codex starts" "Codex failed to start" env -u CODEX_HOME codex --version
check "Claude Code starts" "Claude Code failed to start" env -u CLAUDE_CONFIG_DIR claude --version
check "Token profiler starts with tiktoken" "Token profiler failed to start" \
  token-profiler --version
check "Agent feedback starts" "Agent feedback failed to start" agent-feedback --help
check "Agent feedback hook installer starts" "Agent feedback hook installer failed to start" \
  agent-feedback-install-hooks --help

for profile in codex claude; do
  check "Token profiler accepts the $profile profile" "Token profiler rejected the $profile profile" \
    token-profiler "$profile" --help
done

check "Installed AI shell config matches the repository" "Installed AI shell config is missing or stale" \
  cmp -s "$SCRIPT_DIR/install.sh" "$HOME/.config/dotfiles/ai-install.sh"
for file in codex/codex_compact_warning.py codex/codex_statusline.py idle_compact.py \
  claude/claude_compact_statusline.py; do
  check "Installed $file matches the repository" "Installed $file is missing or stale" \
    cmp -s "$SCRIPT_DIR/$file" "$HOME/.config/dotfiles/${file##*/}"
done

check "Codex pitstop skill matches the repository" "Codex pitstop skill is missing or stale" \
  cmp -s "$SCRIPT_DIR/codex/pitstop/SKILL.md" "$HOME/.agents/skills/pitstop/SKILL.md"
check "Codex checkpoint skill matches the repository" "Codex checkpoint skill is missing or stale" \
  cmp -s "$SCRIPT_DIR/codex/checkpoint/SKILL.md" "$HOME/.agents/skills/checkpoint/SKILL.md"
for profile in "$HOME/.agents" "$HOME/.claude"; do
  check "agent-feedback-analysis skill matches the repository in $profile" \
    "agent-feedback-analysis skill is missing or stale in $profile" \
    agent_config skill-matches "$SCRIPT_DIR/skills/agent-feedback-analysis" "$profile/skills/agent-feedback-analysis"
done

for profile in "$HOME/.codex" "$HOME/.claude"; do
  for skill in navigation-retrieval html-compose ui-engineering brainstorming writing-plans adaptive-context-hierarchy; do
    check "$skill skill matches the repository in $profile" "$skill skill is missing or stale in $profile" \
      agent_config skill-matches "$SCRIPT_DIR/skills/$skill" "$profile/skills/$skill"
  done
done

check "Sourcing AI configuration loads functions without running the installer" \
  "AI configuration source-only mode is broken" \
  bash --noprofile --norc -ec '
    codex() { return 1; }
    source "$1"
    ! declare -F codex >/dev/null || exit 1
    ! declare -F install_ai_tools >/dev/null || exit 1
    declare -F __codex_answer claude >/dev/null
    alias "??" >/dev/null
    ! alias codex-work >/dev/null 2>&1 || exit 1
    ! alias claude-work >/dev/null 2>&1
  ' \
  _ "$HOME/.config/dotfiles/ai-install.sh"

profile="$HOME/.codex"
check "Codex hooks are configured in $profile" "Codex hooks are invalid in $profile" \
  agent_config codex-hooks-valid "$SCRIPT_DIR/codex/codex-hooks.json" "$profile/hooks.json"
check "Codex policy is valid in $profile" "Codex policy is invalid in $profile" \
  agent_config policy-matches "$SCRIPT_DIR/__AGENTS.md" "$profile/AGENTS.md"
check "Codex compact base instructions are installed in $profile" "Codex compact base instructions are stale in $profile" \
  agent_config codex-model-instructions-valid "$profile/config.toml" "$SCRIPT_DIR/codex-model-instructions.md"
check "Codex context defaults are set and copy-on-select is off in $profile" "Codex context or copy-on-select defaults are stale in $profile" \
  agent_config context-efficient codex "$profile"

profile="$HOME/.claude"
check "Claude compact system prompt is installed in $profile" "Claude compact system prompt is stale in $profile" \
  cmp -s "$SCRIPT_DIR/claude-system-prompt.md" "$profile/system-prompt.md"
check "Claude hook entries are unique in $profile" "Duplicate Claude hooks in $profile" \
  agent_config hooks-unique "$profile/settings.json"
if agent_config statusline-enabled "$profile/settings.json"; then
  pass "Claude compact-warning status line is enabled in $profile"
else
  warn "Claude compact-warning status line is not enabled in $profile"
fi

check "Claude policy is valid in $profile" "Claude policy is invalid in $profile" \
  agent_config policy-matches "$SCRIPT_DIR/__AGENTS.md" "$profile/AGENTS.md"
check "No retired CLAUDE.md remains in $profile" "Retired CLAUDE.md still loads from $profile" \
  test ! -e "$profile/CLAUDE.md"
check "Claude commit and PR attribution is disabled in $profile" \
  "Claude adds commit or PR attribution in $profile" \
  agent_config attribution-disabled "$profile/settings.json"
check "Claude startup context is trimmed in $profile" "Claude startup context trim is missing in $profile" \
  agent_config context-trimmed "$profile/settings.json"
for sub in arm guard end instructions; do
  check "Idle compaction $sub hook is enabled in $profile" "Idle compaction $sub hook is missing in $profile" \
    agent_config claude-hook-enabled "$profile/settings.json" \
    "python3 \"\$HOME/.config/dotfiles/idle_compact.py\" $sub"
done
check "/pitstop command matches the repository in $profile" "/pitstop command is missing or stale in $profile" \
  cmp -s "$SCRIPT_DIR/claude/pitstop.md" "$profile/commands/pitstop.md"
check "/checkpoint command matches the repository in $profile" "/checkpoint command is missing or stale in $profile" \
  cmp -s "$SCRIPT_DIR/claude/checkpoint.md" "$profile/commands/checkpoint.md"
check "Claude context defaults are set and copy-on-select is off in $profile" "Claude context or copy-on-select defaults are stale in $profile" \
  agent_config context-efficient claude "$profile"
check "Default retrieval guard is inactive" "Managed retrieval hooks still registered; run install_guard.py doctor --inactive" \
  env -u CODEX_HOME -u CLAUDE_CONFIG_DIR python "$SCRIPT_DIR/hooks/install_guard.py" doctor --inactive

echo "------------------------"
printf 'Result: %d passed, %d warnings, %d failed\n' "$PASSES" "$WARNINGS" "$FAILURES"
echo "No model or API requests were made."

if (( FAILURES > 0 || STRICT == 1 && WARNINGS > 0 )); then
  exit 1
fi
