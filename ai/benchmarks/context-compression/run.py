"""Run isolated Codex tasks. JSONL traces can contain source; keep output private."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import random
import shlex
import signal
import subprocess
import sys
import tempfile
from threading import Timer
import time

from tasks import CHECKS, FIXTURE, MODULE, ORACLES, PROMPTS, SOURCE, answer_ok

ROOT = Path(__file__).resolve().parents[3]
SKILL = "ai/skills/navigation-retrieval/SKILL.md"
TEST = [sys.executable, "-m", "unittest", "discover", "-s", "ai/smart-read"]
CANDIDATE_ROW = (
    "| Known Python symbol in a large file | Try `smart-read extract FILE --symbol QUALIFIED_NAME`; "
    "use a native range read if simpler or extraction cannot return the full target. |\n"
)
NATIVE_ROUTING = ("Use optimized native commands for navigation: bounded rg, sed, or existing AST tools. "
                  "Do not use smart-read. Batch independent native commands when useful.")
CURRENT_ROUTING = ("For structural retrieval in the 500+ line Python files in these tasks, consult "
                   f"{SKILL} and follow its routing. Direct-read small known files.")


def run(*command, cwd=ROOT, **kwargs):
    return subprocess.run(command, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, text=True, **kwargs)


def trial(job, args, home, tools):
    arm, task, repeat = job
    dest = args.output / f"{repeat}-{arm}-{task}"
    dest.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(prefix="source-context-") as temp:
        repo = Path(temp) / "repo"
        run("git", "worktree", "add", "--detach", "--quiet", str(repo), args.revision, check=True)
        try:
            isolated = Path(temp) / "codex"
            isolated.mkdir(mode=0o700)
            if (home / "auth.json").is_file():
                (isolated / "auth.json").symlink_to(home / "auth.json")
            return measure(arm, task, repeat, args, isolated, tools, dest, repo)
        finally:
            run("git", "worktree", "remove", "--force", str(repo), check=True)


def measure(arm, task, repeat, args, home, tools, dest, repo):
    baseline = arm != "A"
    (repo / FIXTURE).write_text(SOURCE)
    routing = CURRENT_ROUTING if baseline else NATIVE_ROUTING
    policy = (repo / "ai/__AGENTS.md").read_text() + "\n" if baseline else ""
    (repo / "AGENTS.md").write_text(policy + routing + "\n")
    if arm == "C":
        skill = repo / SKILL
        text = skill.read_text()
        marker = "| Ambiguous definition boundaries"
        if text.count(marker) != 1:
            raise ValueError("candidate skill insertion point not unique")
        skill.write_text(text.replace(marker, CANDIDATE_ROW + marker))
    if baseline:
        (repo / ".codex").mkdir()
        hooks = json.loads((repo / "ai/codex/codex-hooks.json").read_text())["hooks"]
        pre = hooks["PreToolUse"][0]["hooks"][0]
        pre["command"] = f"{shlex.quote(sys.executable)} {shlex.quote(str(repo / 'ai/read_hint.py'))}"
        (repo / ".codex/hooks.json").write_text(json.dumps({"hooks": {"PreToolUse": hooks["PreToolUse"]}}))

    env = dict(os.environ, CODEX_HOME=str(home), SMART_READ_CACHE=str(dest / "cache"),
               PATH=str(tools / arm) + os.pathsep + os.environ["PATH"], PYTHONDONTWRITEBYTECODE="1")
    prompt = PROMPTS[task] + " Do not stage or commit benchmark changes."
    command = ["codex", "-a", "never", "exec", "--ignore-rules", "--ephemeral", "--trust",
               "--json", "-s", "workspace-write", "--dangerously-bypass-hook-trust",
               "-m", args.model, "-c", f"model_reasoning_effort={json.dumps(args.effort)}",
               "-c", f"model_instructions_file={json.dumps(str(repo / 'ai/codex-model-instructions.md'))}", prompt]
    row = dict(arm=arm, task=task, repeat=repeat)
    events = []
    with (dest / "events.jsonl").open("w") as raw, (dest / "stderr").open("w") as errors:
        start = time.monotonic()
        with subprocess.Popen(command, cwd=repo, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=errors, text=True, start_new_session=True) as process:
            timeout = Timer(150, os.killpg, args=(process.pid, signal.SIGKILL))
            timeout.start()
            try:
                for line in process.stdout:
                    raw.write(line)
                    event = json.loads(line)
                    events.append(event)
                    if event["type"] == "item.completed":
                        event["seconds_since_start"] = round(time.monotonic() - start, 3)
                row.update(exit=process.wait(), seconds=round(time.monotonic() - start, 3))
            finally:
                timeout.cancel()
    row["usage"] = next((e["usage"] for e in events if e["type"] == "turn.completed"), None)
    completed = [e["item"] for e in events if e["type"] == "item.completed"]
    results = [i for i in completed if i["type"] in ("command_execution", "mcp_tool_call", "file_change")]
    row["visible_calls"] = len(results)
    (dest / "completion-times.json").write_text(json.dumps(
        {e["item"]["id"]: e["seconds_since_start"] for e in events if e["type"] == "item.completed"}))
    answer = "\n".join(i["text"] for i in completed if i["type"] == "agent_message")
    status = run("git", "status", "--porcelain", "--untracked-files=all", cwd=repo, check=True).stdout.splitlines()
    exclude = {FIXTURE, "AGENTS.md", ".codex/hooks.json"} | ({SKILL} if arm == "C" else set())
    changed = [line[3:] for line in status if line[3:] not in exclude]
    row["changed"] = changed
    row["required_checks_reported"] = any("unittest" in i.get("command", "") and CHECKS[task] in i["command"]
                                          and i.get("exit_code") == 0
                                          for i in results) if task in ORACLES else None
    if task in ORACLES:
        oracle = "import sys; sys.path.insert(0, 'ai/smart-read'); import smart_read as sr\n" + ORACLES[task]
        checks = [run(sys.executable, "-c", oracle, cwd=repo, env=env, timeout=30),
                  run(*TEST, "-k", CHECKS[task], cwd=repo, env=env, timeout=90)]
        (dest / "checks.txt").write_text("\n".join(c.stdout + c.stderr for c in checks))
        row["checks"] = [c.returncode for c in checks]
        row["accepted"] = (row["exit"] == 0 and row["checks"] == [0, 0] and row["required_checks_reported"]
                           and MODULE in changed and set(changed) <= {MODULE, "ai/smart-read/test_smart_read.py"})
    else:
        row["accepted"] = row["exit"] == 0 and not changed and answer_ok(task, answer)
    (dest / "metrics.json").write_text(json.dumps(row) + "\n")
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=lambda s: Path(s).resolve())
    p.add_argument("--revision", required=True)
    p.add_argument("--model", default="gpt-6.2-sol")
    p.add_argument("--effort", default="high")
    p.add_argument("--arms", default="AB", choices=("AB", "ABC", "C"))
    p.add_argument("--repetitions", type=int, default=2)
    p.add_argument("--workers", type=int, default=4)
    args = p.parse_args()
    args.output.mkdir(mode=0o700)
    config = vars(args) | {"codex": run("codex", "--version", check=True).stdout.strip(),
                           "ast_grep": run("ast-grep", "--version", check=True).stdout.strip(),
                           "rg": run("rg", "--version", check=True).stdout.splitlines()[0], "python": sys.version}
    (args.output / "config.json").write_text(json.dumps(config, default=str) + "\n")
    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    with tempfile.TemporaryDirectory(prefix="context-config-") as temp:
        tools = Path(temp)
        for arm in set(args.arms) - {"A"}:
            folder = tools / arm
            folder.mkdir()
            for name in ("smart_read.py", "smart_read_models.py", "smart_read_preview.py", "smart_read_structure.py"):
                source = f"ai/smart-read/{name}"
                (folder / name).write_text(run("git", "show", f"{args.revision}:{source}", check=True).stdout)
            if arm == "C":
                run("git", "apply", str(Path(__file__).with_name("candidate.patch")), cwd=folder, check=True)
            executable = folder / "smart-read"
            executable.write_text(f"#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(folder / 'smart_read.py'))} \"$@\"\n")
            executable.chmod(0o700)
        jobs = [(arm, task, rep) for rep in range(args.repetitions) for task in PROMPTS for arm in args.arms]
        random.Random(19).shuffle(jobs)
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            pending = [pool.submit(trial, job, args, codex_home, tools) for job in jobs]
            for future in as_completed(pending):
                row = future.result()
                print(json.dumps(row), flush=True)
                if row["usage"] is None:
                    for queued in pending:
                        queued.cancel()
                    raise SystemExit("Infrastructure failure: no completed provider turn; retain all attempts.")


if __name__ == "__main__":
    main()
