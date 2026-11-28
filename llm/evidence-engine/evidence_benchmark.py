"""Compare local discovery recipes on a clean clone of the frozen baseline (no model calls)."""

import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

import evidence_engine as engine


BASELINE = "0066d442763fea4e2afc3fd60889dd1c4705a0e3"
TASKS = {
    "warning": ("llm/codex", "local", "llm/codex/codex_compact_warning.py", (63, 71), (87,),
                "llm/codex/test_codex_compact_warning.py", (38, 41, 42), "63,98p", "27,46p"),
    "lifetime": ("llm", "shared", "llm/idle_compact.py", (108, 112), (610, 736, 809),
                 "llm/test_idle_compact.py", (121, 122, 123), "108,112p;602,616p;733,741p;804,813p", "115,125p"),
}


def measure(root, state):
    def run(argv):
        start = time.perf_counter()
        result = subprocess.run(argv, cwd=root, capture_output=True, check=True, timeout=150,
                                env={**os.environ, "XDG_STATE_HOME": str(state)})
        return result.stdout, len(result.stdout) + len(result.stderr), time.perf_counter() - start

    for symbol, (scope, profile, path, bounds, calls, test, tests, source_range, test_range) in TASKS.items():
        manual = [["rg", "--no-config", "-n", "-w", symbol, scope, "-g", "*.py"],
                  ["sed", "-n", source_range, path], ["sed", "-n", test_range, test]]
        if symbol == "lifetime":
            manual.append(["nvim", "--headless", "-u", "NONE", "-i", "NONE", "-n", "-l",
                           "llm/skills/navigation-retrieval/scripts/lsp.lua", "references", path, "108", "5"])
        old = [sys.executable, "llm/evidence_engine.py"]
        new = [sys.executable, engine.__file__]
        search = ["investigate", "--target", symbol, "--json"]
        adaptive = search + ["--definition-scope", scope, "--profile", profile]
        for label, commands in (
            ("B manual", manual),
            ("C legacy", [old + search + ["--path", scope]]),
            ("D adaptive", [new + adaptive + ["--view", "compact"]]),
        ):
            samples = []
            for attempt in range(4):
                results = [run(cmd) for cmd in commands]
                if label == "B manual":
                    for name, lines in ((path, (bounds[0], *calls)), (test, tests)):
                        for line in lines:
                            assert f"{name}:{line}:".encode() in results[0][0], (name, line)
                else:
                    result = json.loads(results[0][0])
                    rows = result["evidence"] + result.get("omitted_evidence", [])
                    target_ids = {row["id"] for row in rows if row["kind"] == "definition" and row["path"] == path
                                  and row["start_line"] <= bounds[0] <= bounds[1] <= row["end_line"]}
                    related = {(edge["source"], edge["kind"]) for edge in result["relationships"]
                               if edge["target"] in target_ids}
                    for kind, name, lines in (("definition", path, bounds), ("caller", path, calls), ("test", test, tests)):
                        for line in lines:
                            assert any(row["path"] == name and (row["kind"] == kind or (row["id"], kind) in related)
                                       and row["start_line"] <= line <= row["end_line"] for row in rows), (name, line)
                if attempt:
                    samples.append((sum(item[1] for item in results), round(sum(item[2] for item in results), 6)))
            print(json.dumps({"task": symbol, "recipe": label, "commands": len(commands), "bytes_seconds": samples,
                              "median": [statistics.median(column) for column in zip(*samples)]}), flush=True)

        # Project one collection twice; no recollection or change to scope between views.
        result = json.loads(run(new + adaptive + ["--max-output-bytes", "200000"])[0])
        assert not result.get("omitted_evidence_count"), "Fixture must fit before projection"
        for view in ("full", "compact"):
            samples = []
            for _ in range(4):
                start = time.perf_counter()
                payload = engine.encode(engine.project(dict(result), view))
                samples.append((len(payload.encode()) + 1, round((time.perf_counter() - start) * 1e6, 2)))
            print(json.dumps({"task": symbol, "projection": view, "ranges": len(result["evidence"]),
                              "bytes": samples[0][0], "median_us": statistics.median(t for _, t in samples[1:])}), flush=True)
        small = json.loads(run(new + adaptive + ["--view", "compact", "--max-output-bytes", "1"])[0])
        ident = small["omitted_evidence"][0]["id"]
        payload, size, seconds = run(new + ["evidence", small["session_id"], ident, "--json"])
        assert json.loads(payload)["evidence"][0]["id"] == ident
        print(json.dumps({"task": symbol, "follow_up": "retrieve omitted definition", "bytes": size,
                          "seconds": round(seconds, 6)}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline_clone", type=Path, help="clean Git clone checked out at " + BASELINE)
    args = parser.parse_args()
    root = args.baseline_clone.resolve()

    def git(*argv):
        return subprocess.check_output(["git", *argv], cwd=root, text=True).strip()

    if git("rev-parse", "HEAD") != BASELINE or git("status", "--porcelain"):
        parser.error("baseline clone must be clean and at the frozen revision")
    with tempfile.TemporaryDirectory() as state:
        measure(root, state)
    if git("status", "--porcelain"):
        parser.error("recipes unexpectedly changed the baseline clone")
