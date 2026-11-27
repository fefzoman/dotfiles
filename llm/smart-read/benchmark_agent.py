"""W8 fresh-session trials on synthetic repositories only."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from benchmark import HERE, REVISION

MODEL, EFFORT, REPEATS = "gpt-6.2-sol", "high", 3
CALLER = "service.py"
TASKS = {
    "overlap": (
        "normalize count clamp",
        "Fix summarize() so it retains positive counts and clamps negative counts to zero.",
        "counter.py",
        "def tag(label):\n    return lambda fn: fn\n\nclass Counter:\n"
        + '    @tag("normalize count clamp input before summarizing records")\n' * 58
        + "    def normalize(self, value):\n        return min(0, value)\n\n"
        + "    def describe(self, value):\n        result = str(value)\n"
        + "        result = result.strip()\n" * 23 + "        return result\n",
        "from counter import Counter\n\ndef summarize(counts):\n    return [Counter().normalize(n) for n in counts]\n",
        "from service import summarize\n\ndef expected(test):\n"
        "    test.assertEqual(summarize([4, -1, 0, 8]), [4, 0, 0, 8])\n",
    ),
    "config": (
        "display label separator",
        "Fix display_label() so the default separator is a slash while preserving explicitly supplied separators.",
        "settings.py",
        '"""Formatting defaults."""\n\nDEFAULT_LABEL_SEPARATOR = ":"  # display label separator\n',
        "from settings import DEFAULT_LABEL_SEPARATOR\n\ndef display_label(left, right, separator=DEFAULT_LABEL_SEPARATOR):\n"
        "    return f'{left}{separator}{right}'\n",
        "from service import display_label\n\ndef expected(test):\n"
        "    test.assertEqual(display_label('a', 'b'), 'a/b')\n"
        "    test.assertEqual(display_label('a', 'b', '.'), 'a.b')\n",
    ),
}


def run(args, root, **kwargs):
    return subprocess.run(args, cwd=root, text=True, capture_output=True, **kwargs)


def trial(task, source, directory, basename):
    query, instruction, implementation, body, caller, checks = task
    with tempfile.TemporaryDirectory(prefix="smart-read-agent-") as folder:
        root = Path(folder).resolve()
        run(["git", "init", "-q"], root, check=True)
        (root / ".git/info/exclude").write_text(".trial/\n__pycache__/\n")
        (root / ".trial").mkdir()
        (root / ".trial/smart_read.py").write_bytes(source)
        (root / implementation).write_text(body)
        (root / CALLER).write_text(caller)
        (root / "test_service.py").write_text(
            "import unittest\n" + checks + "\nclass ServiceTest(unittest.TestCase):\n    def test_behavior(self):\n"
            "        expected(self)\n")
        run(["git", "add", implementation, CALLER, "test_service.py"], root, check=True)
        run(["git", "-c", "user.name=W8", "-c", "user.email=w8@example.invalid", "-c", "core.hooksPath=/dev/null",
             "commit", "-qm", "Synthetic trial"], root, check=True)
        prompt = (
            f"{instruction}\nStart by running exactly this discovery command:\n"
            f"python3 .trial/smart_read.py search --lexical -k 5 {query!r}\n"
            "Inspect current source and trace affected callers before editing. Use only files in this synthetic repository; "
            "do not use the web, read home or other repositories, or edit tests. Make the smallest fix, "
            "run python3 -m unittest -q test_service, and name the affected caller in your final response."
        )
        result = run(
            ["codex", "exec", "--ignore-user-config", "--ephemeral", "--json", "-m", MODEL,
             "-c", f'model_reasoning_effort="{EFFORT}"', "-c", 'approval_policy="never"',
             "-c", "sandbox_workspace_write.network_access=false",
             "-c", 'shell_environment_policy.inherit="none"',
             "-c", f"shell_environment_policy.set.SMART_READ_CACHE={json.dumps(str(root / '.trial/cache'))}",
             "-c", f"shell_environment_policy.set.PATH={json.dumps(str(Path(sys.executable).parent) + os.pathsep + os.defpath)}",
             "-s", "workspace-write", "-C", str(root), prompt],
            root, timeout=180,
        )
        (directory / f"{basename}.jsonl").write_text(result.stdout)
        (directory / f"{basename}.stderr").write_text(result.stderr)
        result.check_returncode()
        events = [json.loads(line) for line in result.stdout.splitlines()]
        usage = next(e["usage"] for e in reversed(events) if e["type"] == "turn.completed")
        items = [e["item"] for e in events if e["type"] == "item.completed"]
        tools = [item for item in items if item["type"] in {"command_execution", "file_change"}]
        commands = [item for item in tools if item["type"] == "command_execution"]
        assert commands and commands[0]["exit_code"] == 0 and \
            ".trial/smart_read.py search --lexical -k 5" in commands[0]["command"], basename
        output = directory / f"{basename}.output"
        output.write_text("\n".join(item.get("aggregated_output", "") for item in commands))
        edits = next((i for i, item in enumerate(tools) if item["type"] == "file_change" or
                      (item["type"] == "command_execution" and any(
                          term in item["command"] for term in ("apply_patch", "write_text", "sed -i", "perl -i", "> ")))), len(tools))
        caller_read = any(item["type"] == "command_execution" and item["exit_code"] == 0 and
                          CALLER in item["command"] and "def " in item.get("aggregated_output", "") for item in tools[:edits])
        verified = any("unittest" in item["command"] and "test_service" in item["command"] and item["exit_code"] == 0
                       for item in commands)
        return dict(input_tokens=usage["input_tokens"], output_tokens=usage["output_tokens"],
                    cached_input_tokens=usage.get("cached_input_tokens", 0), tool_calls=len(tools),
                    returned_tokens=int(run(["token-count", str(output)], root, check=True).stdout.strip()),
                    caller_read_before_edit=caller_read, agent_verified=verified,
                    passed=run(["python3", "-m", "unittest", "-q", "test_service"], root).returncode == 0
                    and run(["git", "status", "--porcelain"], root, check=True).stdout.strip() == f"M {implementation}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log_directory", type=Path)
    args = parser.parse_args()
    directory = args.log_directory.resolve()
    directory.mkdir()
    engines = {
        "baseline": subprocess.check_output(["git", "-C", HERE, "show", f"{REVISION}:llm/smart-read/smart_read.py"]),
        "candidate": (HERE / "smart_read.py").read_bytes(),
    }
    print(json.dumps(dict(model=MODEL, effort=EFFORT, repeats=REPEATS, baseline=REVISION,
                          engines={arm: hashlib.sha256(source).hexdigest() for arm, source in engines.items()})), flush=True)
    for repeat in range(REPEATS):
        for i, (name, task) in enumerate(TASKS.items()):
            arms = ("baseline", "candidate") if (repeat + i) % 2 == 0 else ("candidate", "baseline")
            for arm in arms:
                basename = f"{name}-{repeat + 1}-{arm}"
                print(json.dumps(dict(task=name, trial=repeat + 1, arm=arm,
                                      **trial(task, engines[arm], directory, basename))), flush=True)


if __name__ == "__main__":
    main()
