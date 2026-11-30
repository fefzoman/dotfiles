"""Phase C0: Claude preflight. Emits managed setting names/values, file hashes and the Linux build reference only.

Never prints settings.json wholesale: non-managed env entries are reported by name, claude.ai connector
deny rules by count, and ~/.claude.json contributes MCP server names only.
"""
import hashlib
import json
import os
import shutil
import subprocess as sp
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "ai"))
import agent_config as ac  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "claude-preflight.json"
PROFILE = Path.home() / ".claude"  # installer target; CLAUDE_CONFIG_DIR is unset by with_default_claude
CLIENT = Path.home() / ".local/share/dotfiles-retrieval-research/research-8/claude/client-claude"
PIN = "2.1.332"
MANAGED_ENV = set(ac.CONTEXT_TRIM_ENV) | {"SLASH_COMMAND_TOOL_CHAR_BUDGET"}


def digest(path):
    if not path.is_file():
        return None
    data = path.read_bytes()
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}


settings = json.loads((PROFILE / "settings.json").read_text())
perms = settings.get("permissions", {})
deny = perms.get("deny", [])
env = settings.get("env", {})
connector_denies = [rule for rule in deny if rule.startswith("mcp__claude_ai_")]
managed = {
    "permissions.defaultMode": perms.get("defaultMode"),
    "permissions.blockWritesOutsideWorkingDirectories": perms.get("blockWritesOutsideWorkingDirectories"),
    "permissions.allow": perms.get("allow", []),
    "permissions.deny.tools": [rule for rule in deny if not rule.startswith("mcp__")],
    "permissions.deny.claude_ai_connectors": len(connector_denies),
    "permissions.deny.other_mcp": len([r for r in deny if r.startswith("mcp__") and r not in connector_denies]),
    "sandbox.enabled": settings.get("sandbox", {}).get("enabled"),
    "effortLevel": settings.get("effortLevel"),
    "attribution": settings.get("attribution"),
    "idleCompaction": settings.get("idleCompaction"),
    "statusLine.present": "statusLine" in settings,
    "hooks.events": sorted(settings.get("hooks", {})),
    "env.managed": {k: env.get(k) for k in sorted(MANAGED_ENV)},
    "env.other_names": sorted(set(env) - MANAGED_ENV),
    "skillOverrides.managed": {k: settings.get("skillOverrides", {}).get(k) for k in ac.CONTEXT_TRIM_SKILLS},
    "skillOverrides.other_count": len(set(settings.get("skillOverrides", {})) - set(ac.CONTEXT_TRIM_SKILLS)),
    "enabledPlugins.managed": {ac.PONYTAIL: settings.get("enabledPlugins", {}).get(ac.PONYTAIL)},
    "enabledPlugins.other_enabled": sum(v is True for k, v in settings.get("enabledPlugins", {}).items() if k != ac.PONYTAIL),
}
REPO_SKILLS = {p.name for p in (ROOT / "ai/skills").iterdir() if p.is_dir()}
user_skills = {p.name for p in (PROFILE / "skills").iterdir()} if (PROFILE / "skills").is_dir() else set()
expected = {
    "denied_tools_present": all(t in deny for t in ac.CLAUDE_DENIED_TOOLS),
    "context_trim_env": ac.CONTEXT_TRIM_ENV.items() <= env.items(),
    "context_trim_skills": ac.CONTEXT_TRIM_SKILLS.items() <= settings.get("skillOverrides", {}).items(),
    "slash_budget_8000": env.get("SLASH_COMMAND_TOOL_CHAR_BUDGET") == "8000",
    "effort": settings.get("effortLevel") == ac.EFFORT,
}
files = {
    "CLAUDE.md": digest(PROFILE / "CLAUDE.md"), "repo __AGENTS.md": digest(ROOT / "ai/__AGENTS.md"),
    "system-prompt.md": digest(PROFILE / "system-prompt.md"),
    "repo claude-system-prompt.md": digest(ROOT / "ai/claude-system-prompt.md"),
}
user_json = Path.home() / ".claude.json"
mcp_names = sorted(json.loads(user_json.read_text()).get("mcpServers", {})) if user_json.is_file() else []

local_bin = Path(shutil.which("claude") or "").resolve()
manifest = json.loads((CLIENT / f"manifest-{PIN}.json").read_text())
report = {
    "claude_version": sp.run(["claude", "--version"], capture_output=True, text=True).stdout.strip(),
    "claude_config_dir_set_in_env": "CLAUDE_CONFIG_DIR" in os.environ,
    "managed_settings": managed, "matches_installer": expected, "files": files,
    "files_match_repo": {"CLAUDE.md": files["CLAUDE.md"] == files["repo __AGENTS.md"],
                         "system-prompt.md": files["system-prompt.md"] == files["repo claude-system-prompt.md"]},
    "skills_dir.repo_managed": sorted(user_skills & REPO_SKILLS),
    "skills_dir.other_count": len(user_skills - REPO_SKILLS),
    "commands_dir_count": len(list((PROFILE / "commands").iterdir())) if (PROFILE / "commands").is_dir() else 0,
    "user_mcp_server_count": len(mcp_names),
    "system_managed_settings_file": Path("/Library/Application Support/ClaudeCode/managed-settings.json").is_file(),
    "linux_build": {
        "source": f"https://downloads.claude.ai/claude-code-releases/{PIN}/manifest.json (via claude.ai/install.sh)",
        "url": f"https://downloads.claude.ai/claude-code-releases/{PIN}/linux-arm64/claude",
        "manifest_commit": manifest.get("commit"), "manifest_signature_enforcement": manifest.get("manifestSignatureEnforcement"),
        "linux-arm64": manifest["platforms"]["linux-arm64"],
        # Cross-check the same-origin manifest against the independently installed macOS binary.
        "local_darwin_binary_matches_manifest": hashlib.sha256(local_bin.read_bytes()).hexdigest()
                                                 == manifest["platforms"]["darwin-arm64"]["checksum"],
        "downloaded": (CLIENT / "claude-linux-arm64").is_file(),
    },
}
OUT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k: report[k] for k in ("claude_version", "claude_config_dir_set_in_env", "matches_installer",
                                         "files_match_repo", "user_mcp_server_count", "linux_build")}, indent=1))
print("deny.tools", len(managed["permissions.deny.tools"]), "connectors", managed["permissions.deny.claude_ai_connectors"],
      "env.other_names", managed["env.other_names"], "plugins", managed["enabledPlugins.managed"],
      "other plugins enabled", managed["enabledPlugins.other_enabled"], "skills", report["skills_dir.repo_managed"],
      "+", report["skills_dir.other_count"], "other; system managed file", report["system_managed_settings_file"])
