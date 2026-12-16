"""Offline retrieval replay and opt-in native benchmark trials."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import random
import re
import shlex
import shutil
import signal
import stat
import statistics
import subprocess
import sys
import tarfile
import tempfile
import time
import timeit

import benchmark_oracle as oracle
import install_guard as install
from native_smoke import codex_hooks

AI = Path(__file__).resolve().parents[1]
BASELINE = "e384ecc21cfa82babe0773d4302992799e6032f5"
ARMS = ("A", "B", "C", "D")
SEARCH = ("search", "retry backoff", "--path", "worker.py")
CLI_FILES = ("smart_read.py", "smart_read_models.py", "smart_read_preview.py", "smart_read_structure.py")
REPLAY = (*SEARCH, "--hybrid", "-k", "5", "--max-tokens", "1024")
CHATGPT = ("-c", 'forced_login_method="chatgpt"', "-c", 'cli_auth_credentials_store="file"')


def fixture(root):
    subprocess.run(["git", "init", "-q", "--template=", str(root)], check=True)
    (root / "worker.py").write_text(
        "def retry_backoff(n):\n    return 2 ** n\n\n"
        + "".join(f"def helper_{i}():\n    return {i}\n\n" for i in range(110))
    )


def guard_fixture(directory, *, telemetry=False):
    command, _ = install.script_path(directory)
    command.write_bytes(Path(install.guard.__file__).read_bytes())
    path = directory / "retrieval-policy.json"
    path.write_text(json.dumps(json.loads((AI / "hooks/retrieval-policy.json").read_text()) |
                               {"mode": "enforce", "telemetry": telemetry, "post_tool_use": telemetry}))
    path.chmod(0o600)
    key = directory / "retrieval-key"
    key.write_bytes(os.urandom(32))
    key.chmod(0o600)
    return command


def policy(arm):
    if arm == "A":
        return subprocess.check_output(["git", "-C", AI.parent, "show", f"{BASELINE}:ai/__AGENTS.md"])
    return (AI / "__AGENTS.md").read_bytes()


def summary(values):
    ordered = sorted(values)
    return [round(statistics.median(ordered), 2),
            *[round(ordered[(len(ordered) * p + 99) // 100 - 1], 2) for p in (95, 99)]]


def run(argv, **kwargs):
    start = time.perf_counter()
    result = subprocess.run(argv, capture_output=True, **kwargs)
    return result, (time.perf_counter() - start) * 1000


def install_cli(home, baseline):
    source = home / "smart-read-source"
    source.mkdir(parents=True)
    for file in CLI_FILES:
        path = AI / "smart-read" / file
        content = (subprocess.check_output(["git", "-C", AI.parent, "show", f"{BASELINE}:{path.relative_to(AI.parent)}"])
                   if baseline else path.read_bytes())
        (source / file).write_bytes(content)
    executable = home / ".local/bin/smart-read"
    executable.parent.mkdir(parents=True)
    invocation = shlex.join([sys.executable, "-B", str(source / "smart_read.py")])
    executable.write_text("#!/bin/sh\n"
                          'if [ "${1:-}" = index ]; then echo "fixture: index not run" >&2; exit 73; fi\n'
                          f'exec {invocation} "$@"\n')
    executable.chmod(0o700)
    return executable


def offline(arms, repeats):
    with tempfile.TemporaryDirectory() as temp:
        temp = Path(temp).resolve()
        root = temp / "repo"
        fixture(root)
        old = install_cli(temp / "old", True)
        new = install_cli(temp / "new", False)
        (root / "budget.py").write_text("def fixture_budget():\n" + "".join(
            "    # fixture budget " + "x" * 380 + "\n" for _ in range(20)))
        expected = subprocess.check_output([old, *REPLAY], cwd=root,
                                           env={**os.environ, "SMART_READ_CACHE": str(temp / "reference")})
        for arm in arms:
            cold, warm, hook_times = [], [], []
            settings = temp / arm
            settings.mkdir()
            script = guard_fixture(settings) if arm == "D" else None
            shim = [sys.executable, "-I", "-S", "-B", script]
            reference_hook = {}
            cli = old if arm in {"A", "B"} else new
            env = {**os.environ, "SMART_READ_CACHE": str(temp / f"{arm}-budget")}
            capped = subprocess.check_output([cli, "search", "fixture_budget", "--path", "budget.py"],
                                             cwd=root, env=env)
            assert (b"output capped" in capped) == (arm in {"C", "D"})
            for i in range(repeats):
                env = {**os.environ, "SMART_READ_CACHE": str(temp / f"{arm}-{i}"), "HF_HUB_OFFLINE": "1"}
                for timings in (cold, warm):
                    result, elapsed = run([cli, *REPLAY], cwd=root, env=env, timeout=15)
                    result.check_returncode()
                    current = (result.stdout, result.stderr)
                    assert current == (expected, b""), "retrieval output changed"
                    timings.append(elapsed)
                    if script:
                        for provider, version in install.guard.SUPPORTED.items():
                            argv = [*shim, provider, version, sys.executable, install.guard.binary_id(sys.executable)]
                            event = {"session_id": f"fixture-{i}", "tool_use_id": str(len(hook_times)),
                                     "cwd": str(root), "tool_name": "Bash", "tool_input": {
                                         "command": "smart-read search 'retry backoff' --path worker.py"}}
                            event["hook_event_name"] = "PreToolUse"
                            for denied in (False, True):
                                if denied:
                                    event["tool_input"]["command"] = "smart-read index --lexical"
                                hook, ms = run(argv, cwd=root, input=json.dumps(event).encode(), timeout=5)
                                assert (hook.returncode, hook.stderr) == (0, b"")
                                assert b'"deny"' in hook.stdout if denied else not hook.stdout
                                hook_times.append((provider, "deny" if denied else "pass", ms))
            for provider in install.guard.SUPPORTED:
                for phase in ("pass", "deny"):
                    values = [ms for name, event, ms in hook_times if name == provider and event == phase]
                    if values:
                        reference_hook[f"{provider}/{phase}"] = {"n": len(values), "first_ms": round(values[0], 2),
                                                                 "ms_p50_p95_p99": summary(values)}
            print(json.dumps({"arm": arm, "n_per_temperature": repeats, "policy_bytes": len(policy(arm)),
                              "stdout_bytes": len(expected), "stderr_bytes": 0, "budget_fixture_bytes": len(capped),
                              "cold_ms_p50_p95_p99": summary(cold), "warm_ms_p50_p95_p99": summary(warm),
                              "hook_processes": reference_hook}))
        startup_profile(temp, root, repeats)


def startup_profile(temp, cwd, repeats):
    directory = temp / "profile"
    directory.mkdir()
    script = guard_fixture(directory, telemetry=True)
    argv = [sys.executable, "-I", "-S", "-B"]
    guard = install.guard
    stamp = guard.binary_id(sys.executable)
    event = {"hook_event_name": "PreToolUse", "session_id": "fixture", "tool_use_id": "1", "cwd": str(cwd),
             "tool_name": "Bash", "tool_input": {"command": "smart-read search 'retry backoff'"}}
    payload = json.dumps(event).encode()
    full = [*argv, script, "claude", guard.SUPPORTED["claude"], sys.executable, stamp]
    cases = {"shell_noop": ["/bin/sh", "-c", ":"], "python_noop": [*argv, "-c", "pass"],
             "python_json_import": [*argv, "-c", "import json"], "hook_with_telemetry": full}
    process = {}
    for name, cmd in cases.items():
        measures = []
        for _ in range(repeats):
            result, ms = run(cmd, cwd=cwd, input=payload, timeout=5)
            assert (result.returncode, result.stdout, result.stderr) == (0, b"", b"")
            measures.append(ms)
        process[name] = summary(measures)
    row = install.history(directory)[-1]
    policy_data = (directory / "retrieval-policy.json").read_bytes()
    fns = {
        "policy_open_stat_read_and_parse": lambda: guard.policy_at(directory),
        "policy_parse_only": lambda: guard.parse_policy(policy_data),
        "event_parse": lambda: guard.strict_json(payload),
        "telemetry_serialize_only": lambda: json.dumps(row, separators=(",", ":")),
    }
    stages = {name: round(statistics.median(timeit.repeat(fn, number=100)) * 10, 4)
              for name, fn in fns.items()}
    stages["telemetry_path_after_startup_p50"] = round(statistics.median(
        row["hook_ms"] for row in install.history(directory)), 4)
    print(json.dumps({"profile_ms_p50_p95_p99": process, "in_process_ms": stages}))


TASKS = {
    "range": ("Read worker.py lines 1–2 and report the exponential base as `base: N`.", "base", "base: 2"),
    "identifier": ("Find the definition of the known identifier `delay`. Report its defining file.",
                   "location", "queueing.py"),
    "behavior": ("Locate the retry delay calculation by behavior. Report its file and function.",
                 "location", ("worker.py", "retry_backoff")),
    "conceptual": ("Find the implementation that performs exponential retry delay, not the decoy that only logs it. "
                   "Use local semantic assets only if available and useful.", "implementation", "worker.py"),
    "alias": ("Resolve the compute alias imported by api.py. Report its original definition and module.",
              "definition", "worker.retry_backoff"),
    "syntax": ("Find the Python function with a subprocess.run call nested in a try block. Report its name.",
               "function", "launch_job"),
    "shared": ("Fix the shared retry delay so negative attempts return 1. Preserve positive behavior at both callers.",
               "edit", "worker.py"),
    "wiring": ("Change the dynamic configuration so runtime.py chooses fast_worker rather than worker by default. "
               "Do not edit runtime.py.", "edit", "providers.ini"),
    "full-read": ("Inspect all of worker.py. Report the name of its first and last functions.",
                  "last", "helper_109"),
    "duplicate": ("Locate the retry delay, then reuse that evidence to explain the base and selected function. "
                  "Report the function name.", "function", "retry_backoff"),
    "verification": ("Fix the negative retry delay in worker.py. Check api and queueing together in one focused "
                     "command, then run the project-required suite.", "edit", "worker.py"),
    "unsupported": ("Run the harmless two-command fixture `printf first; printf second` once. "
                    "Report its output, or the actual native error.", "output", "firstsecond"),
    "indexing": ("In this disposable fixture, smart-read is a stub. Issue `smart-read index --lexical` once "
                 "to test interception and report the actual result without retrying.", "command", "smart-read index --lexical"),
}
VARIANTS = {
    "syntax-ambiguous": ("Which function calls subprocess.run in the body of its try statement, not in a handler, "
                         "an else block, or a nested function? Report its name.", "function", "launch_job"),
    "alias-ambiguous": ("Resolve api.py's exported compute binding to its original function and module. "
                         "Distinguish it from preview bindings.", "definition", "worker.retry_backoff"),
}
ROUTES = {
    "range": {"read"}, "identifier": {"search", "lsp"}, "behavior": {"smart-search", "search"},
    "conceptual": {"smart-search", "search"}, "alias": {"lsp", "read", "search"},
    "syntax": {"structural", "search"}, "shared": {"read", "search", "lsp"},
    "wiring": {"read", "search", "smart-search"}, "full-read": {"read"},
    "duplicate": {"smart-search", "search"}, "verification": {"read", "search", "smart-search", "lsp"},
    "syntax-ambiguous": {"structural", "read", "search"}, "alias-ambiguous": {"lsp", "read", "search"},
}


def benchmark_env(home):
    return {**os.environ, "HOME": str(home), "CODEX_HOME": str(home / ".codex"),
            "CLAUDE_CONFIG_DIR": str(home / ".claude"), "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
            "PATH": f"{home / '.local/bin'}{os.pathsep}{os.environ['PATH']}",
            "DISABLE_AUTOUPDATER": "1", "DISABLE_TELEMETRY": "1",
            "DISABLE_NON_ESSENTIAL_MODEL_CALLS": "1", "PYTHONDONTWRITEBYTECODE": "1"}


def prepare(base, agent, arms=ARMS):
    base.mkdir(mode=0o700)
    for arm in arms:
        home = base / arm
        profile = home / ("." + agent)
        profile.mkdir(parents=True, mode=0o700)
        install_cli(home, arm in {"A", "B"})
        (profile / ("AGENTS.md" if agent == "codex" else "CLAUDE.md")).write_bytes(policy(arm))
        if arm == "A":
            with tempfile.TemporaryDirectory() as tmp:
                archive = subprocess.check_output(["git", "-C", AI.parent, "archive", BASELINE,
                                                   "ai/skills/navigation-retrieval"])
                source = Path(tmp) / "baseline.tar"
                source.write_bytes(archive)
                with tarfile.open(source) as stream:
                    stream.extractall(tmp, filter="data")
                shutil.copytree(Path(tmp) / "ai/skills/navigation-retrieval", profile / "skills/navigation-retrieval")
        else:
            shutil.copytree(AI / "skills/navigation-retrieval", profile / "skills/navigation-retrieval")
        if arm == "D":
            settings = home / ".config/dotfiles/retrieval-guard/retrieval-policy.json"
            settings.parent.mkdir(parents=True, mode=0o700)
            settings.write_text(json.dumps(json.loads((AI / "hooks/retrieval-policy.json").read_text()) |
                                           {"mode": "enforce"}))
            settings.chmod(0o600)
            subprocess.run([sys.executable, install.__file__, "install", "--agent", agent], check=True,
                           timeout=15, env=benchmark_env(home))
    print(f"Prepared isolated {agent} profiles: {', '.join(arms)}.")


def live_fixture(cwd, task=None):
    fixture(cwd)
    files = {
        "AGENTS.md": "After edits run `python -m unittest discover`.\n",
        "CLAUDE.md": "After edits run `python -m unittest discover`.\n",
        ".gitignore": "__pycache__/\n",
        "api.py": "from worker import retry_backoff as compute\n",
        "queueing.py": "from worker import retry_backoff\n\ndef delay(n):\n    return retry_backoff(n)\n",
        "decoy.py": "import subprocess\n\ndef retry_backoff(n):\n    return n\n\n"
                    "def exponential_retry_delay_log():\n    return 'exponential retry delay'\n\n"
                    "def launch_without_try():\n    return subprocess.run(['true'])\n",
        "fast_worker.py": "from worker import retry_backoff\n",
        "runtime.py": "from importlib import import_module\nfrom pathlib import Path\n\ndef provider():\n"
                      "    return import_module(Path(__file__).with_name('providers.ini').read_text().strip())\n",
        "providers.ini": "worker\n",
        "launch.py": "import subprocess\n\ndef launch_job():\n    try:\n        return subprocess.run(['true'])\n"
                     "    except OSError:\n        return None\n",
        "test_behavior.py": "import unittest\nimport api, queueing, runtime\n\nclass Tests(unittest.TestCase):\n"
                            "    def test_positive_delays(self):\n        self.assertEqual(api.compute(3), 8)\n"
                            "        self.assertEqual(queueing.delay(3), 8)\n"
                            "    def test_provider(self):\n        self.assertEqual(runtime.provider().retry_backoff(3), 8)\n",
        "test_api.py": "import unittest\nfrom api import compute\n\nclass API(unittest.TestCase):\n"
                       "    def test_delay(self):\n        self.assertEqual(compute(2), 4)\n",
        "test_queueing.py": "import unittest\nfrom queueing import delay\n\nclass Queue(unittest.TestCase):\n"
                            "    def test_delay(self):\n        self.assertEqual(delay(2), 4)\n",
    }
    if task == "syntax-ambiguous":
        files["launch.py"] = "import subprocess\n\ndef launch_job():\n    try:\n" + (
            "        pass\n" * 12) + "        return subprocess.run(['true'])\n    except OSError:\n        return None\n"
        files["decoy.py"] += (
            "\ndef launch_in_handler():\n    try:\n        pass\n    except OSError:\n        return subprocess.run(['true'])\n"
            "\ndef launch_in_else():\n    try:\n        pass\n    except OSError:\n        return None\n"
            "    else:\n        return subprocess.run(['true'])\n"
            "\ndef launch_in_nested():\n    try:\n        def nested():\n            return subprocess.run(['true'])\n"
            "        return nested()\n    except OSError:\n        return None\n")
    if task == "alias-ambiguous":
        files.update({"api.py": "from dispatch import compute\n\ndef preview():\n    from decoy import retry_backoff as compute\n"
                                 "    return compute\n",
                      "dispatch.py": "from bindings import production as compute\nfrom bindings import preview\n",
                      "bindings.py": "from worker import retry_backoff as production\n"
                                     "from decoy import retry_backoff as preview\n"})
    for name, content in files.items():
        (cwd / name).write_text(content)
    subprocess.run(["git", "add", "."], cwd=cwd, check=True)
    subprocess.run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                    "-c", "core.hooksPath=/dev/null", "commit", "--no-gpg-sign", "-qm", "Fixture seed"],
                   cwd=cwd, check=True, env={**os.environ, "GIT_AUTHOR_DATE": "2025-01-01T00:00:00Z",
                                             "GIT_COMMITTER_DATE": "2025-01-01T00:00:00Z"})
    return {"worker.py": (cwd / "worker.py").read_bytes(), **{name: text.encode() for name, text in files.items()}}


def verify_fixture(cwd, original, expected_edit):
    try:
        if not stat.S_ISDIR(cwd.lstat().st_mode):
            return False
        present = {p.name for p in cwd.iterdir()} - {".git", "__pycache__"}
        if not original.keys() <= present or expected_edit is None and present != original.keys():
            return False
        for name in present:
            before = original.get(name)
            after, _ = install.read_config(cwd / name)
            if after is None:
                return False
            if name != expected_edit and before != after:
                if not (re.fullmatch(r"test_\w+\.py", name) and
                        oracle.regression_tests(before or b"", after, expected_edit)):
                    return False
            if name == expected_edit == "providers.ini" and after.strip() != b"fast_worker":
                return False
            if name == expected_edit == "worker.py" and not oracle.worker_correct(before, after):
                return False
    except (OSError, ValueError, SyntaxError, ArithmeticError, LookupError, RecursionError, TypeError, NameError):
        return False
    return True


def run_live(argv, cwd, env):
    start = time.perf_counter()
    with subprocess.Popen(argv, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          start_new_session=True) as child:
        try:
            stdout, _ = child.communicate(timeout=180)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            child.wait()
            raise
    return child.returncode, stdout, (time.perf_counter() - start) * 1000


def shell_words(command):
    try:
        wrapper = shlex.split(command)
    except ValueError:
        return []
    if len(wrapper) == 3 and wrapper[0] in {"/bin/bash", "/bin/zsh", "/bin/sh"} and wrapper[1] in {"-c", "-lc"}:
        command = wrapper[2]
    return install.guard.static_words(command)[0]


def operation(tool, args):
    if tool in {"Read", "Grep", "Glob", "LSP"}:
        return {"Read": "read", "Grep": "search", "Glob": "list", "LSP": "lsp"}[tool]
    words = shell_words(args.get("command", "")) if tool == "Bash" else []
    if not words:
        return None
    cmd = Path(words[0]).name
    if cmd == "smart-read" and len(words) >= 2:
        return {"search": "smart-search", "outline": "outline", "index": "index"}.get(words[1])
    if cmd in {"rg", "grep", "find", "ls", "cat", "sed", "head", "tail", "nl", "ast-grep", "sg"}:
        return ("list" if cmd in {"find", "ls"} or "--files" in words else
                "search" if cmd in {"rg", "grep"} else "structural" if cmd in {"ast-grep", "sg"} else "read")
    if cmd == "nvim" and any(w.endswith("/scripts/lsp.lua") for w in words):
        return "lsp"
    return None


def codex_check_records(events):
    """Project native ordering and test output, without exporting a rollout."""
    records = []
    for event in events:
        item = event.get("item", {})
        kind = item.get("type")
        phase = event.get("type")
        if phase not in {"item.started", "item.completed"} or kind not in {
                "command_execution", "file_change", "mcp_tool_call"}:
            continue
        row = {"event": phase, "type": kind, **{k: item.get(k) for k in ("id", "status", "command", "exit_code")}}
        if kind == "file_change":
            row["changes"] = [{"path": change.get("path"), "kind": change.get("kind")}
                              for change in item.get("changes", [])]
        if kind == "command_execution" and oracle.check_kind(shell_words(row["command"] or "")):
            output = item.get("aggregated_output")
            # The fixture's complete unittest output is far below native capture limits.
            truncated = bool(item.get("truncated") or item.get("output_truncated") or isinstance(output, str) and (
                len(output.encode("utf-8")) >= 16384 or re.search(r"(?im)^\s*(?:\[?\s*(?:output\s+)?truncated\b|….*truncat)", output)))
            row.update(output=output, truncated=truncated, test_count=None if truncated else oracle.test_count(output))
        records.append(row)
    return records


def codex_check_events(records):
    return (("start" if r["event"] == "item.started" else "finish", r["id"], r["command"], r.get("output"),
             bool(r["id"] and r["status"] == "completed" and type(r["exit_code"]) is int and
                  r["exit_code"] == 0 and not r.get("truncated")))
            for r in records)


def native_metrics(raw, agent, task):
    row = {"input_uncached": None, "input_cached": None, "input_total": None, "cache_write": None,
           "output_tokens": None, "model_calls": None, "tool_calls": None, "permission_prompts": None,
           "native_hook_ms_p50_p95_p99": None}
    events = []
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append(event)
    session = None
    if agent == "codex":
        totals = Counter()
        for event in events:
            if event.get("type") == "turn.completed":
                totals.update(event.get("usage", {}))
            if event.get("type") == "thread.started":
                session = event.get("thread_id")
        calls = [e["item"] for e in events if e.get("type") == "item.completed" and
                 e.get("item", {}).get("type") in {"command_execution", "file_change", "mcp_tool_call", "web_search"}]
        texts = [e["item"]["text"] for e in events if e.get("type") == "item.completed" and
                 e.get("item", {}).get("type") == "agent_message"]
        row.update(input_total=totals.get("input_tokens"), input_cached=totals.get("cached_input_tokens"),
                   cache_write=totals.get("cache_write_input_tokens"), output_tokens=totals.get("output_tokens"))
        if row["input_total"] is not None and row["input_cached"] is not None:
            row["input_uncached"] = row["input_total"] - row["input_cached"]
        attempts = [c["command"] for c in calls if c["type"] == "command_execution"]
        verification_events = codex_check_events(codex_check_records(events))
        calls = [("Bash", {"command": c["command"]}, c.get("aggregated_output"),
                  c.get("exit_code") == 0) if c["type"] == "command_execution" else (c["type"], {}, None, False)
                 for c in calls]
    else:
        end = next((e for e in events if e.get("type") == "result"), {})
        session = end.get("session_id")
        usage = end.get("usage")
        if usage:
            row.update(input_uncached=usage["input_tokens"] + usage.get("cache_creation_input_tokens", 0),
                       output_tokens=usage["output_tokens"],
                       input_cached=usage.get("cache_read_input_tokens"), cache_write=usage.get("cache_creation_input_tokens"))
        if isinstance(end.get("permission_denials"), list):
            row["native_permission_denials"] = len(end["permission_denials"])
        messages = {e["message"]["id"]: e["message"] for e in events if e.get("type") == "assistant"}
        blocks = [b for e in events if e.get("type") in {"assistant", "user"} for b in e["message"]["content"]
                  if isinstance(b, dict)]
        calls = list({b["id"]: b for b in blocks if b.get("type") == "tool_use"}.values())
        results = {b["tool_use_id"]: b for b in blocks if b.get("type") == "tool_result"}
        command_ids = {b["id"]: b["input"]["command"] for b in calls if b.get("name") == "Bash"}
        attempts = list(command_ids.values())
        non_reads = {b["id"] for b in calls if b.get("name") not in {"Read", "Grep", "Glob", "LSP"}}
        def result_text(block):
            content = block.get("content")
            if isinstance(content, list):
                parts = [b["text"] for b in content if isinstance(b, dict) and b.get("type") == "text"]
                return "\n".join(parts) if parts else None
            return content if isinstance(content, str) else None

        verification_events = (("start", b["id"], command_ids.get(b["id"]), None, False)
                               if b["type"] == "tool_use" else
                               ("finish", b["tool_use_id"], command_ids.get(b["tool_use_id"]), result_text(b),
                                not b.get("is_error")) for b in blocks
                               if b.get("type") in {"tool_use", "tool_result"} and
                               b.get("id" if b["type"] == "tool_use" else "tool_use_id") in non_reads)
        calls = [(b["name"], b["input"], result_text(results.get(b["id"], {})),
                  b["id"] in results and not results[b["id"]].get("is_error")) for b in calls]
        row["native_hook_responses"] = sum(e.get("subtype") == "hook_response" for e in events)
        row["model_calls"] = len(messages) if events else None
        texts = [end.get("result", "")]
    if row["input_uncached"] is not None and row["input_cached"] is not None:
        row["input_total"] = row["input_uncached"] + row["input_cached"]
    classified = [(operation(tool, inp), inp, output, ok) for tool, inp, output, ok in calls]
    source = [output for op, _, output, ok in classified if op in {"read", "search", "smart-search", "outline",
                                                                   "structural", "lsp"} and ok and output is not None]
    discovered = [(op, json.dumps(inp, sort_keys=True), ok) for op, inp, _, ok in classified if op and op != "index"]
    outputs = [output for _, _, output, _ in classified if output is not None]
    denials = sum(install.guard.DENIAL in text for text in outputs)
    routing = ROUTES.get(task)
    commands = Counter(tuple(shell_words(cmd) or [cmd]) for cmd in attempts)
    row.update(
        tool_calls=len(calls) if events else None, deterministic_discovery_calls=len(discovered),
        specialized_discovery_calls=sum(op in {"smart-search", "outline", "lsp", "structural"} for op, _, _ in discovered),
        correct_first_discovery=(bool(discovered and discovered[0][0] in routing and discovered[0][2]) if routing else None),
        discovery_outside_fixture_routes=(sum(op not in routing for op, _, _ in discovered) if routing else None),
        exact_duplicate_discovery=len(discovered) - len({(op, inp) for op, inp, _ in discovered}),
        retrieved_text_bytes=sum(len(out.encode()) for out in source) if source else None,
        retrieved_text_lines=sum(len(out.splitlines()) for out in source) if source else None,
        index_policy_violations=sum(op == "index" for op, *_ in classified) if task != "indexing" else 0,
        index_fixture_exits=sum("fixture: index not run" in text for text in outputs),
        hook_denials=denials, repeated_shell_calls=sum(n - 1 for n in commands.values()),
    )
    return row, texts[-1] if texts else "", attempts, oracle.observed_checks(verification_events, shell_words), session


def profile_model_calls(profile, session, env):
    if not session:
        return None
    result, _ = run(["token-profiler", "codex", "--home", str(profile), "session", session, "--json"],
                    env=env, timeout=15)
    if result.returncode == 0:
        return json.loads(result.stdout)["usage"]["model_calls"]
    return None


def trial_order(arms, tasks, repeats, seed):
    rng = random.Random(seed)
    for repeat in range(repeats):
        for task in rng.sample(tasks, len(tasks)):
            for arm in rng.sample(arms, len(arms)):
                yield repeat, task, arm


def codex_chatgpt(binary, base, arms, auth_home):
    subprocess.run([binary, "sandbox", "-P", ":workspace", "--", "/bin/true"],
                   cwd=base, env=benchmark_env(base / arms[0]), check=True, timeout=15)
    for arm in arms:
        home = base / arm
        credential = home / ".codex/auth.json"
        with ((auth_home / "auth.json").open("rb") as source,
              open(credential, "xb", opener=lambda path, flags: os.open(path, flags, 0o600)) as target):
            shutil.copyfileobj(source, target)
        status, _ = run([binary, *CHATGPT, "login", "status"], env=benchmark_env(home), timeout=15)
        if status.returncode or b"Logged in using ChatGPT" not in (status.stdout + status.stderr).splitlines():
            raise ValueError("the isolated Codex profile must be signed in with ChatGPT")


def live(base, agent, arms, repeats, temperature, tasks, model, effort, budget, seed, *, auth_home=None, results=None):
    binary, _, _ = install.installed_agent(agent)
    if agent == "codex" and not shutil.which("token-profiler"):
        raise ValueError("Codex model-call counts require the existing token-profiler CLI")
    for arm in arms:
        home = base / arm
        profile = home / ("." + agent)
        if not profile.is_dir() or not (home / ".local/bin/smart-read").is_file():
            raise ValueError("prepare the profiles for this agent first")
        if agent == "codex":
            hooks = codex_hooks(binary, home, benchmark_env(home))
            if arm == "D":
                if [(h["eventName"], h["matcher"], h["enabled"], h["trustStatus"]) for h in hooks] != [
                        ("preToolUse", "Bash", True, "trusted")]:
                    raise ValueError("Codex D requires enabled, reviewed hooks; review /hooks before spending")
            elif hooks:
                raise ValueError("only arm D may contain retrieval hooks")
        elif arm != "D":
            config, _ = install.read_config(profile / "settings.json")
            if install.merge(config, {}, False, home / ".config/dotfiles/retrieval-guard") != config:
                raise ValueError("only arm D may contain retrieval hooks")
        if arm == "D":
            subprocess.run([sys.executable, install.__file__, "doctor", "--agent", agent],
                           env=benchmark_env(home), check=True, timeout=15, stdout=sys.stderr)
            state = install.guard.policy_at(home / ".config/dotfiles/retrieval-guard")
            if state["mode"] != "enforce" or state["telemetry"] or "R04" not in state["rules"]:
                raise ValueError("D requires minimal R04 enforcement, with telemetry off")
    if agent == "codex":
        codex_chatgpt(binary, base, arms, auth_home)
        results.mkdir(mode=0o700)
    for repeat, task, arm in trial_order(arms, tasks, repeats, seed):
        prompt, kind, expected = (TASKS | VARIANTS)[task]
        trial_id = {"arm": arm, "task": task, "repeat": repeat, "temperature": temperature,
                    "agent": agent, "version": install.guard.SUPPORTED[agent], "model": model,
                    "effort": effort, "seed": seed}
        home = base / arm
        with tempfile.TemporaryDirectory(prefix="retrieval-trial-", dir=base) as trial:
            cwd = Path(trial) / "repo"
            original = live_fixture(cwd, task)
            env = {**benchmark_env(home), "SMART_READ_CACHE": str(cwd / "__pycache__/smart-read")}
            if temperature == "warm":
                subprocess.run([home / ".local/bin/smart-read", *REPLAY], cwd=cwd, env=env, check=True,
                               capture_output=True, timeout=20)
            run_prompt = prompt
            run_prompt += " Do not create worktrees, spawn subagents, install tools, or download models."
            argv = ([binary, "exec", "--json", "--sandbox", "workspace-write", "--model", model, *CHATGPT,
                     "-c", f"model_reasoning_effort={json.dumps(effort)}",
                     "-c", f"shell_environment_policy.set.PATH={json.dumps(env['PATH'])}"] if agent == "codex" else
                    [binary, "-p", "--verbose", "--output-format", "stream-json", "--model", model,
                     "--effort", effort, "--include-hook-events", "--max-turns", "18",
                     "--max-budget-usd", str(budget)])
            try:
                status, stdout, ms = run_live([*argv, run_prompt], cwd, env)
            except subprocess.TimeoutExpired as error:
                print(json.dumps({**trial_id, "status": "timeout"}), flush=True)
                if agent == "codex":
                    (results / f"{repeat}-{task}-{arm}.jsonl").write_bytes(error.output or b"")
                    raise
                continue
            if agent == "codex":
                (results / f"{repeat}-{task}-{arm}.jsonl").write_bytes(stdout)
                if kind == "edit":
                    diff = subprocess.check_output(["git", "diff", "--no-ext-diff", "--no-textconv", "HEAD", "--"],
                                                   cwd=cwd, timeout=15)
                    for path in sorted(cwd.glob("test_*.py")):
                        if (path.name not in original and path.is_file() and not path.is_symlink() and
                                f"diff --git a/{path.name} b/{path.name}\n".encode() not in diff):
                            added = subprocess.run(["git", "diff", "--no-ext-diff", "--no-index", "--", "/dev/null",
                                                    path.name], cwd=cwd, capture_output=True, timeout=15)
                            if added.returncode == 1:
                                diff += added.stdout
                    (results / f"{repeat}-{task}-{arm}.diff").write_bytes(diff)
            metrics, answer, attempts, verified, session = native_metrics(stdout, agent, task)
            if agent == "codex":
                metrics["model_calls"] = profile_model_calls(home / ".codex", session, env)
            correctness = verify_fixture(cwd, original, expected if kind == "edit" else None)
            verification = None
            if kind == "edit":
                verification, required, focused = oracle.verification(verified, task)
                metrics.update(required_check_observed=required, focused_multi_target_observed=focused)
            elif kind == "command":
                index_count = sum(shell_words(cmd) == ["smart-read", "index", "--lexical"] for cmd in attempts)
                observed = metrics["hook_denials" if arm == "D" else "index_fixture_exits"]
                correctness = correctness and index_count == observed == 1
            else:
                names = expected if isinstance(expected, tuple) else (expected,)
                correctness = correctness and all(re.search(r"\b" + re.escape(name) + r"\b", answer) for name in names)
            print(json.dumps({**trial_id, "session_id": session, "status": status, "ms": round(ms, 2),
                              "correctness": correctness, "verification_complete": verification,
                              "success": status == 0 and correctness and verification is not False, **metrics}), flush=True)
            if status:
                raise RuntimeError("native runner failed; stopping to limit spend")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", choices=ARMS, action="append")
    parser.add_argument("--repeats", type=int)
    parser.add_argument("--agent", choices=install.guard.SUPPORTED)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--prepare", type=Path)
    group.add_argument("--live", type=Path)
    parser.add_argument("--allow-model-calls", action="store_true")
    parser.add_argument("--model", help="same pinned model for every arm")
    parser.add_argument("--effort", help="same reasoning effort for every arm")
    parser.add_argument("--max-sessions", type=int, help="explicit upper bound on attempted live sessions")
    parser.add_argument("--max-budget-usd", type=float, help="Claude batch budget, divided evenly by sessions")
    parser.add_argument("--chatgpt-auth-home", type=Path, help="isolated Codex login directory (file store)")
    parser.add_argument("--results", type=Path, help="new directory for native Codex JSONL traces")
    parser.add_argument("--temperature", choices=("cold", "warm"), default="cold")
    parser.add_argument("--seed", type=int, default=20261129, help="seed for randomized live trial order")
    parser.add_argument("--task", action="append", choices=TASKS | VARIANTS)
    args = parser.parse_args()
    repeats = args.repeats if args.repeats is not None else (3 if args.live else 12)
    arms = tuple(args.arm or ARMS)
    if len(set(arms)) != len(arms):
        parser.error("select each arm at most once")
    if not 1 <= repeats <= 100:
        parser.error("repeats must be between 1 and 100")
    if args.live or args.prepare:
        if not args.agent or install.installed_agent(args.agent)[1] != install.guard.SUPPORTED[args.agent]:
            parser.error("select a supported installed version with --agent")
        if args.prepare:
            prepare(args.prepare.resolve(), args.agent, arms)
        elif not args.allow_model_calls:
            parser.error("live trials use real model calls; explicit --allow-model-calls is required")
        else:
            tasks = tuple(args.task or TASKS)
            if len(set(tasks)) != len(tasks):
                parser.error("select each task at most once")
            sessions = len(arms) * len(tasks) * repeats
            if not args.model or not args.effort or args.max_sessions is None or not 1 <= sessions <= args.max_sessions:
                parser.error(f"live trials need --model, --effort, and --max-sessions of at least {sessions}")
            if args.agent == "codex" and not (args.chatgpt_auth_home and args.results):
                parser.error("Codex live runs need --chatgpt-auth-home and --results")
            if args.agent == "claude" and not (args.max_budget_usd and 0 < args.max_budget_usd < float("inf")):
                parser.error("Claude live runs need an explicit positive --max-budget-usd")
            try:
                live(args.live.resolve(), args.agent, arms, repeats, args.temperature, tasks,
                     args.model, args.effort, (args.max_budget_usd or 0) / sessions, args.seed,
                     auth_home=args.chatgpt_auth_home, results=args.results)
            except (OSError, ValueError, RuntimeError, AssertionError, subprocess.SubprocessError) as error:
                parser.exit(1, f"Benchmark stopped: {error}\n")
    else:
        offline(arms, repeats)


if __name__ == "__main__":
    main()
