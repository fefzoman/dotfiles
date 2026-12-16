"""Install, remove or inspect the managed retrieval hooks without changing trust."""
import argparse
from collections import Counter
from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import stat
import subprocess
import sys
import tomllib

import retrieval_guard as guard

# Reuse the repository's bounded, atomic config edits without requiring a tool install.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent-feedback/src"))
from agent_feedback.install_hooks import decode_config, read_config, replace_config

SOURCE = Path(__file__).resolve().parent
MARKER = "retrieval-guard"
OLD_MARKER = "dotfiles-retrieval-guard"
LEGACY = 'python3 "$HOME/.config/dotfiles/read_hint.py"'


def root_for(agent):
    env = {"codex": "CODEX_HOME", "claude": "CLAUDE_CONFIG_DIR"}[agent]
    return Path(os.environ.get(env) or Path.home() / ("." + agent)).expanduser().resolve()


def target_for(agent):
    return root_for(agent) / ("hooks.json" if agent == "codex" else "settings.json")


def codex_settings(path):
    raw, _ = read_config(path.parent / "config.toml")
    return tomllib.loads(raw.decode("utf-8")) if raw is not None else {}


def installed_agent(agent):
    binary = shutil.which(agent)
    if not binary or not os.path.isabs(binary):
        return None, "", ""
    try:
        stamp = guard.binary_id(binary)
        result = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=5, check=True)
        if stamp == guard.binary_id(binary):
            match = re.search(r"\b\d+\.\d+\.\d+(?:[-+][\w.-]+)?\b", result.stdout)
            if match:
                return binary, match[0], stamp
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return None, "", ""


def installed_smart_read():
    binary = shutil.which("smart-read") or ""
    if not os.path.isabs(binary) or not binary.isprintable():
        return "", ""
    try:
        stamp = guard.binary_id(binary)
        result = subprocess.run([binary, "search", "--help"], capture_output=True, text=True, timeout=5, check=True)
        flags = set(re.findall(r"^  (-[\w-]+)(?: |$)", result.stdout, re.M))
        if guard.TASK_VALUES | guard.TASK_FLAGS <= flags and guard.matches_binary(binary, stamp):
            return binary, stamp
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return binary, ""


def managed(handler, directory):
    if (handler.get("type") != "command" or handler.get("statusMessage") not in (MARKER, OLD_MARKER)
            or not isinstance(handler.get("command"), str)):
        return False
    try:
        args = shlex.split(handler["command"])
    except ValueError:
        return False
    return (len(args) >= 9 and args[1:4] == ["-I", "-S", "-B"] and Path(args[4]).parent == directory
            and re.fullmatch(r"retrieval_guard-[0-9a-f]{16}\.py", Path(args[4]).name) is not None)


def script_path(directory):
    content = (SOURCE / "retrieval_guard.py").read_bytes()
    return directory / f"retrieval_guard-{hashlib.sha256(content).hexdigest()[:16]}.py", content


def active(policy):
    return policy["mode"] in {"task", "auto"} or (policy["mode"] != "off" and (
        policy["telemetry"] or (policy["mode"] == "enforce" and "R04" in policy["rules"])))


def expected(agent, directory, policy, binary, version, stamp, smart=("", "")):
    task = policy["mode"] == "task"
    automatic = policy["mode"] == "auto"
    versions = guard.TASK_SUPPORTED if task or automatic else guard.SUPPORTED
    if not active(policy) or version != versions[agent]:
        return {}
    tools = guard.TOOLS[agent] if task or policy["telemetry"] or (
        automatic and any(entry.get("enforce") for entry in policy.get("repositories", {}).values())) else (
        guard.MIXED_TOOLS[agent] if automatic else {"Bash"})
    events = {"PreToolUse"}
    if policy["telemetry"] and policy.get("post_tool_use", False):
        events |= {"PostToolUse"} if agent == "codex" else {"PostToolUse", "PostToolUseFailure"}
    mode_args = ["auto", *smart] if automatic else ["task"] if task else []
    command = shlex.join([str(Path(sys.executable).resolve()), "-I", "-S", "-B", str(script_path(directory)[0]),
                          agent, version, binary, stamp, *mode_args])
    handler = {"type": "command", "command": command, "timeout": 2, "statusMessage": MARKER}
    if task and agent == "claude":
        handler["onFailure"] = "block"
    wanted = {
        event: {"matcher": "|".join(sorted(tools)),
                "hooks": [handler]}
        for event in sorted(events)
    }
    if task and "path_prefix" in policy["task"]:
        wanted["SessionStart"] = {"matcher": "startup", "hooks": [handler]}
        if not policy["task"].get("enforce", True):
            del wanted["PreToolUse"]
    if automatic:
        wanted["SessionStart"] = {"matcher": "startup|resume|clear|compact|fork", "hooks": [handler]}
    return wanted


def merge(before, wanted, migrate, directory):
    data = decode_config(before) if before is not None else {}
    if not isinstance(data, dict) or not isinstance(data.get("hooks", {}), dict):
        raise ValueError("invalid settings")
    hooks = {}
    for event, groups in data.get("hooks", {}).items():
        if not isinstance(groups, list):
            raise ValueError("invalid hook groups")
        kept = []
        seen = False
        for group in groups:
            if (not isinstance(group, dict) or not isinstance(group.get("hooks"), list)
                    or any(not isinstance(item, dict) for item in group["hooks"])):
                raise ValueError("invalid hook handlers")
            if not seen and wanted.get(event) == group:
                kept.append(group)
                seen = True
                continue
            remaining = [h for h in group["hooks"] if not managed(h, directory)
                         and not (migrate and event == "PreToolUse" and h.get("type") == "command"
                                  and h.get("command") == LEGACY)]
            if remaining or not group["hooks"]:
                kept.append({**group, "hooks": remaining})
        if event in wanted and not seen:
            kept.append(wanted[event])
        if kept or not groups:
            hooks[event] = kept
    for event, group in wanted.items():
        hooks.setdefault(event, [group])
    result = {**data, "hooks": hooks} if hooks or "hooks" in data else data
    if result == data:
        return before
    raw = (json.dumps(result, indent=2) + "\n").encode()
    if len(raw) > guard.LIMIT:
        raise ValueError("merged config too large")
    return raw


def private_directory(directory):
    directory.mkdir(parents=True, mode=0o700, exist_ok=True)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError("guard directory must be private")


def lock_at(stack, path):
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    stream = stack.enter_context(os.fdopen(fd, "rb"))
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1 or info.st_mode & 0o077:
        raise ValueError("unsafe install lock")
    fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)


def install(directory, agents, remove=False):
    directory = directory.absolute()
    private_directory(directory)
    targets = {agent: target_for(agent) for agent in agents}
    plans = []
    with ExitStack() as stack:
        lock_at(stack, directory / ".install.lock")
        for parent in sorted({path.parent for path in targets.values()}):
            parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            lock_at(stack, parent / ".agent-feedback-install.lock")
        policy_file = directory / "retrieval-policy.json"
        default = (SOURCE / policy_file.name).read_bytes()
        existing, _ = read_config(policy_file) if not remove else (None, None)
        defaults = guard.parse_policy(default)
        policy = guard.policy_at(directory) if existing is not None else defaults
        legacy_default = {**defaults, "mode": "off"}
        del legacy_default["repositories"]
        seed = not remove and (existing is None or policy == legacy_default)
        if seed:
            policy = defaults
            plans.append((policy_file, existing, default, 0o600))
        smart = installed_smart_read() if policy["mode"] == "auto" and not remove else ("", "")
        if policy["mode"] == "task" and "path_prefix" in policy["task"]:
            root = policy["task"]["root"]
            result = subprocess.run(["git", "-C", root, "rev-parse", "--show-toplevel"],
                                    capture_output=True, text=True, timeout=5)
            if result.returncode or result.stdout.rstrip("\n") != root or os.path.realpath(root) != root:
                raise ValueError("task root must be the canonical Git working-tree root")
        for agent, path in targets.items():
            before, mode = read_config(path)
            if agent == "codex" and not remove:
                codex_settings(path)
            native = installed_agent(agent) if not remove and active(policy) else (None, "", "")
            wanted = expected(agent, directory, policy, *native, smart=smart)
            if policy["mode"] == "task" and not wanted:
                raise ValueError(f"unsupported task runtime: {agent}")
            plans.append((path, before, merge(before, wanted, True, directory), mode))
        if not remove:
            if policy["telemetry"]:
                key = directory / "retrieval-key"
                if read_config(key)[0] is None:
                    plans.insert(0, (key, None, secrets.token_bytes(32), 0o600))
            path, content = script_path(directory)
            before, _ = read_config(path)
            plans.insert(0, (path, before, content, 0o600))
        applied = []
        try:
            for path, before, after, mode in plans:
                if before == after:
                    continue
                applied.append((path, before, after, mode))
                backup = replace_config(path, before, after, mode)
                if backup:
                    print("Backup:", backup)
        except (OSError, ValueError):
            for path, before, after, mode in reversed(applied):
                try:
                    if read_config(path)[0] != after:
                        continue
                    if before is None:
                        path.unlink()
                    else:
                        replace_config(path, after, before, mode)
                except (OSError, ValueError):
                    print("Rollback could not restore:", path, file=sys.stderr)
            raise
    if not remove:
        doctor(directory, agents, smart=smart)


def history(directory):
    try:
        with os.fdopen(guard.private_open(directory / "retrieval-events.jsonl", os.O_RDONLY), "rb") as stream:
            fcntl.flock(stream, fcntl.LOCK_SH | fcntl.LOCK_NB)
            return guard.rows(stream)
    except (OSError, ValueError):
        return []


def doctor(directory, agents, *, smart=None, inactive=False):
    if inactive:
        ready = True
        for agent in agents:
            path = target_for(agent)
            config, _ = read_config(path)
            clean = merge(config, {}, True, directory.absolute()) == config
            print(f"{agent}: {'intentionally unregistered' if clean else 'retrieval hooks still registered'} ({path})")
            ready = ready and clean
        return ready
    if not directory.exists():
        print(f"{MARKER}: not installed.")
        return False
    p = guard.policy_at(directory)
    records = history(directory)
    healthy = not (directory / "retrieval-unhealthy").exists()
    print(f"{MARKER}: {p['mode']}{' (mixed enforcement)' if p['mode'] == 'auto' else ''}; "
          f"telemetry={'on' if p['telemetry'] else 'off'}; "
          f"post-tool={'on' if p['telemetry'] and p.get('post_tool_use', False) else 'off'}; "
          f"rules={','.join(p['rules'])}")
    if p["mode"] == "task":
        print("Retrieval task root:", p["task"]["root"])
        if "path_prefix" in p["task"]:
            print("Task enforcement:", "on" if p["task"].get("enforce", True) else "off (description only)")
            print(guard.task_description(p))
        else:
            for command in guard.task_commands(p):
                print("Exact task command:", command)
    if smart is None:
        smart = installed_smart_read() if p["mode"] == "auto" else ("", "")
    if p["mode"] == "auto":
        print("Smart Read:", smart[0] if smart[1] else "missing or incompatible (search --help)")
        for root, entry in p.get("repositories", {}).items():
            component = Path(root) / entry.get("path_prefix", "")
            try:
                stale = (not component.is_dir() or component.resolve() != component
                         or guard.repository_root(root) != root)
            except (OSError, ValueError, subprocess.SubprocessError):
                stale = True
            healthy = healthy and not stale
            print(f"Repository override: {component}; " + ("stale" if stale else
                  "strict" if entry.get("enforce") else "mixed"))
    script, content = script_path(directory)
    raw, script_mode = read_config(script)
    ready = raw == content and not script_mode & 0o077
    if not ready or not healthy:
        print("Guard health: missing/stale code or configuration, or prior protocol error; inspect before enabling.")
    for agent in agents:
        path = target_for(agent)
        native = installed_agent(agent) if active(p) else (None, "", "")
        wanted = expected(agent, directory.absolute(), p, *native, smart=smart)
        config, _ = read_config(path)
        data = decode_config(config) if config is not None else {}
        configured = merge(config, wanted, True, directory.absolute()) == config
        disabled = data.get("disableAllHooks") if agent == "claude" else False
        if agent == "codex":
            disabled = codex_settings(path).get("features", {}).get("hooks") is False
        seen = [r["time"] for r in records if r.get("agent") == agent and r.get("version") == guard.SUPPORTED[agent]
                and r.get("coverage") != "unsupported-version"]
        status = ("unsupported/missing executable" if active(p) and not wanted else "not configured or stale"
                  if not configured else "intentionally unregistered" if not wanted else
                  "configured; disabled in profile" if disabled else
                  "configured; verify trust in /hooks" if agent == "codex" else
                  "configured; verify /hooks and workspace trust")
        print(f"{agent}: {status}; last observed UTC epoch={max(seen) if seen else 'none'} ({path})")
        ready = ready and configured and (not active(p) or (bool(wanted) and not disabled))
    return healthy and ready and (p["mode"] != "auto" or bool(smart[1]))


def report(directory):
    rows = history(directory)
    for agent in guard.SUPPORTED:
        selected = [r for r in rows if r.get("agent") == agent]
        pre = [r for r in selected if r.get("phase") == "PreToolUse"]
        eligible = [r for r in pre if r.get("eligible") and r.get("mode") == "enforce"]
        pending = {}
        for r in selected:
            scope = (r.get("session"), r.get("scope"))
            if (not all(scope)):
                continue
            if r.get("phase") == "PreToolUse" and r.get("operation") == "edit":
                pending[scope] = set()
            elif scope in pending and r.get("check") and r.get("outcome") == "success":
                pending[scope].add(r["check"])
        p = guard.policy_at(directory)
        required = p.get("required_checks", {}) if "R09" in p["rules"] else {}
        missing = None
        if required and pending:
            with os.fdopen(guard.private_open(directory / "retrieval-key", os.O_RDONLY), "rb") as stream:
                key = stream.read(32)
            checks = {guard.digest(key, cwd): {guard.digest(key, cmd) for cmd in cmds}
                      for cwd, cmds in required.items()}
            missing = sum(len(checks.get(scope, set()) - verified) for (_, scope), verified in pending.items())
        times = sorted(r["hook_ms"] for r in selected)
        print(json.dumps({"agent": agent, "hook_events": len(selected), "pre_calls": len(pre),
                          "operations": Counter(r["operation"] for r in pre),
                          "coverage": Counter(r["coverage"] for r in pre),
                          "candidates": Counter(r["candidate"] for r in pre),
                          "effective": Counter(r["effective"] for r in pre),
                          "enforce_eligible": len(eligible), "rules": Counter(rule for r in pre for rule in r["rules"]),
                          "outcomes": Counter(r["outcome"] for r in selected if r["phase"] != "PreToolUse"),
                          "reported_string_response_bytes": sum(r.get("reported_bytes", 0) for r in selected),
                          "measured_string_responses": sum("reported_bytes" in r for r in selected),
                          "hook_ms_p50_p95_p99_excludes_startup": [
                              times[(len(times) * i + 99) // 100 - 1] for i in (50, 95, 99)] if times else None,
                          "R09_configured_checks_not_confirmed_since_observed_edit": missing}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["install", "remove", "doctor", "report"])
    parser.add_argument("--agent", choices=["all", *guard.SUPPORTED], default="all")
    parser.add_argument("--inactive", action="store_true", help="doctor: verify no managed retrieval hooks")
    args = parser.parse_args()
    if args.inactive and args.operation != "doctor":
        parser.error("--inactive requires doctor")
    agents = tuple(guard.SUPPORTED) if args.agent == "all" else (args.agent,)
    directory = Path.home() / ".config/dotfiles/retrieval-guard"
    try:
        if args.operation in {"install", "remove"}:
            install(directory, agents, args.operation == "remove")
        elif args.operation == "doctor":
            return 0 if doctor(directory, agents, inactive=args.inactive) else 1
        else:
            report(directory)
    except (OSError, ValueError, TypeError, KeyError, RecursionError, subprocess.SubprocessError) as exc:
        print(f"{MARKER}: {args.operation} failed ({type(exc).__name__}); check JSON and file permissions.",
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
