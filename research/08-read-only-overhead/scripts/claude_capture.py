"""Phase C2: capture Claude Code 2.1.332's first Messages request in a --network none container.

The disposable profile is rebuilt from installer constants (ai/agent_config.py) and repository files, not
copied from ~/.claude. No credentials: a dummy ANTHROPIC_API_KEY and ANTHROPIC_BASE_URL at the recorder.
Name sources: pinned `claude --help` (flags) and code.claude.com/docs/en/env-vars.md, each name also found
in the pinned binary (see claude-prefix-inventory.md).
"""
import argparse
import json
import shutil
import subprocess as sp
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capture as c  # noqa: E402

sys.path.insert(0, str(c.ROOT / "ai"))
import agent_config as ac  # noqa: E402

CLIENT = c.PRIVATE / "claude/client-claude"
PONYTAIL = Path.home() / ".claude/plugins/cache/ponytail/ponytail/5.3.3"
MODEL = "claude-opus-5-5"  # model recorded in production 2.1.332 transcripts (C1)
ENV = {"ANTHROPIC_BASE_URL": "http://127.0.0.1:18080", "ANTHROPIC_API_KEY": "dummy-research-8",
       "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "CLAUDE_CODE_DISABLE_TERMINAL_TITLE": "1",
       "DISABLE_AUTOUPDATER": "1", "CLAUDE_CODE_SKIP_PROMPT_HISTORY": "1"}
BASE = ["/opt/claude/claude-linux-arm64", "-p", "--model", MODEL, "--output-format", "json",
        "--system-prompt-file", "/home/benchmark/.claude/system-prompt.md", "--plugin-dir", "/opt/ponytail"]
ARMS = {
    "baseline": [], "baseline-repeat": [],
    "plan-mode": ["--permission-mode", "plan"],
    "no-subagent": ["--disallowedTools", "Agent"],
    "no-web": ["--disallowedTools", "WebSearch", "WebFetch"],
    "no-edit": ["--disallowedTools", "Edit", "Write"],
    "strict-mcp": ["--strict-mcp-config"],
    "no-plugin": ["@drop-plugin"],
    "no-slash-commands": ["--disable-slash-commands"],
    "skill-budget-2000": ["@env", "SLASH_COMMAND_TOOL_CHAR_BUDGET=2000"],
    "all": ["--permission-mode", "plan", "--disallowedTools", "Agent", "WebSearch", "WebFetch", "Edit", "Write",
            "--strict-mcp-config", "--disable-slash-commands", "@drop-plugin"],
    # C4 startup arms: traffic controls removed (waits on blocked egress become visible), and --bare.
    "traffic-on": ["@unset", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC,DISABLE_AUTOUPDATER,CLAUDE_CODE_DISABLE_TERMINAL_TITLE"],
    "bare": ["--bare"],
}
CAPTURE_ARMS = [a for a in ARMS if a not in {"traffic-on", "bare"}]


def settings():
    return {"permissions": {"defaultMode": "dontAsk", "blockWritesOutsideWorkingDirectories": False,
                            "allow": ["Bash", "Read", "Edit", "Write", "WebSearch", "AskUserQuestion"],
                            "deny": list(ac.CLAUDE_DENIED_TOOLS)},
            "sandbox": {"enabled": False}, "effortLevel": ac.EFFORT, "attribution": {"commit": "", "pr": ""},
            "idleCompaction": False, "env": {**ac.CONTEXT_TRIM_ENV, "SLASH_COMMAND_TOOL_CHAR_BUDGET": "8000"},
            "skillOverrides": ac.CONTEXT_TRIM_SKILLS}


def build_profile(home):
    profile = home / ".claude"
    (profile / "skills").mkdir(parents=True)
    (profile / "settings.json").write_text(json.dumps(settings(), indent=2) + "\n")
    shutil.copy(c.ROOT / "ai/__AGENTS.md", profile / "CLAUDE.md")
    shutil.copy(c.ROOT / "ai/claude-system-prompt.md", profile / "system-prompt.md")
    for name in ("natural-article", "navigation-retrieval", "md-to-html", "ui-engineering"):
        shutil.copytree(c.ROOT / "ai/skills" / name, profile / "skills" / name)


def command(arm, prompt):
    extra, env = list(ARMS[arm]), {}
    base = list(BASE)
    if "@unset" in extra:
        i = extra.index("@unset")
        env.update(dict.fromkeys(extra[i + 1].split(",")))
        del extra[i:i + 2]
    if "@drop-plugin" in extra:
        extra.remove("@drop-plugin")
        i = base.index("--plugin-dir")
        del base[i:i + 2]
    if "@env" in extra:
        i = extra.index("@env")
        key, _, value = extra[i + 1].partition("=")
        env[key] = value
        del extra[i:i + 2]
    return [*base, *extra, "--", prompt], env


def run(stage, arm, mode, label=None, quiet=False):
    label = label or arm
    argv, extra_env = command(arm, c.PROMPT)
    env_args = [x for k, v in {**ENV, **extra_env}.items() if v is not None for x in ("-e", f"{k}={v}")]
    docker = ["docker", "run", "--rm", "--network", "none", "--user", "1000:1000",
              "--security-opt", f"seccomp={stage / 'seccomp.json'}",
              "--tmpfs", "/home/benchmark:rw,exec,uid=1000,gid=1000,mode=0700",
              "-v", f"{CLIENT}:/opt/claude:ro", "-v", f"{stage / 'ponytail'}:/opt/ponytail:ro",
              "-v", f"{c.SCRIPTS}:/r8:ro", "-v", f"{stage / 'fixture'}:/fixture:ro",
              "-v", f"{stage / 'home'}:/skeleton:ro", "-v", f"{stage / 'captures'}:/captures",
              "-e", "HOME=/home/benchmark", "-e", "CLAUDE_CONFIG_DIR=/home/benchmark/.claude", "-e", "SHELL=/bin/bash",
              "-e", "PATH=/usr/bin:/bin", *env_args, "-w", "/home/benchmark", c.IMAGE, "sh", "-c",
              'mode=$1 out=$2; shift 2; cp -a /skeleton/. /home/benchmark/ && cp -a /fixture /home/benchmark/work'
              ' && cd /home/benchmark/work && exec python3 -I /r8/recorder.py --mode "$mode" --out "$out" -- "$@"',
              "sh", mode, f"/captures/{label}", *argv]
    res = sp.run(docker, capture_output=True, text=True, timeout=240)
    summary = res.stdout.strip().splitlines()[-1] if res.stdout.strip() else ""
    if not quiet:
        print(f"{label}: docker={res.returncode} {summary}")
    run_json = stage / "captures" / label / "run.json"
    if res.returncode or not run_json.exists() or not any(
            r["method"] == "POST" for r in json.loads(run_json.read_text())["requests"]):
        err = stage / "captures" / label / "stderr"
        print(f"  {label} stderr tail:", err.read_text()[-600:] if err.exists() else res.stderr[-600:])
    return run_json


def prepare(kind, arms, mode):
    stage = c.PRIVATE / "claude" / kind / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    stage.mkdir(parents=True)
    c.build_fixture(stage / "fixture")
    build_profile(stage / "home")
    shutil.copytree(PONYTAIL, stage / "ponytail", ignore=shutil.ignore_patterns(".in_use"))
    seccomp = c.git("show", c.SECCOMP[0])
    assert c.hashlib.sha256(seccomp).hexdigest() == c.SECCOMP[1]
    (stage / "seccomp.json").write_bytes(seccomp)
    (stage / "captures").mkdir()
    (stage / "matrix.json").write_text(json.dumps({
        "image": c.IMAGE, "client": "claude 2.1.332 linux-arm64", "prompt_sha256": c.hashlib.sha256(c.PROMPT.encode()).hexdigest(),
        "base_argv": BASE, "env_names": sorted(ENV), "arms": {a: ARMS[a] for a in arms}, "mode": mode}, indent=2) + "\n")
    print("stage", stage.name)
    return stage


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("capture", "complete"), default="capture")
    parser.add_argument("--arms", nargs="*", default=CAPTURE_ARMS)
    args = parser.parse_args()
    unknown = set(args.arms) - ARMS.keys()
    if unknown:
        parser.error(f"unknown arms: {sorted(unknown)}")
    stage = prepare("captures", args.arms, args.mode)
    for arm in args.arms:
        run(stage, arm, args.mode)


if __name__ == "__main__":
    main()
