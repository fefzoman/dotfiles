"""Pilot Stage 0, check C4: is there a frozen, independent oracle valid on fixture 4ccf11e for each task?

An oracle counts as frozen if it is in pinned Git; as independent if it checks fixture integrity and the
answer text, not agent-reported success; as valid if its expected answer is true on a rebuilt 4ccf11e.
"""
import ast
import json
import re
import subprocess as sp
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capture as c  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "stage0-c4.json"
TREE, R7 = c.TREE, c.R7
bench = ast.parse(c.git("show", f"{TREE}:ai/hooks/benchmark.py"))
TASKS = next(ast.literal_eval(n.value) for n in bench.body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "TASKS")
patch = c.git("show", f"{R7}:research/07-native-effort/live_pilot.py.patch").decode()
manifest = {r["task"]: r for r in json.loads(c.git("show", f"{R7}:research/07-native-effort/manifest.json"))}

with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp) / "fixture"
    c.build_fixture(work)  # asserts commit 4ccf11e and tree 041675f2
    files = {p.name: p.read_text() for p in work.iterdir() if p.is_file()}


def defines(name, function):
    return bool(re.search(rf"^def {re.escape(function)}\(", files.get(name, ""), re.M))


facts = {
    "identifier": {"oracle": f"{TREE}:ai/hooks/benchmark.py TASKS['identifier'] + verify_fixture",
                   "expected": TASKS["identifier"][2], "true_on_4ccf11e": defines("queueing.py", "delay")},
    "behavior": {"oracle": f"{TREE}:ai/hooks/benchmark.py TASKS['behavior'] + verify_fixture",
                 "expected": list(TASKS["behavior"][2]), "true_on_4ccf11e": defines("worker.py", "retry_backoff")},
    "alias": {"oracle": f"{TREE}:ai/hooks/benchmark.py TASKS['alias'] (\\bworker.retry_backoff\\b); "
                        f"{R7} live_pilot.py.patch alias regex (looser) - pick one before Stage 2",
              "expected": TASKS["alias"][2],
              "true_on_4ccf11e": "from worker import retry_backoff as compute" in files.get("api.py", "")
                                 and defines("worker.py", "retry_backoff"),
              "r7_manifest_fixture": manifest["alias"]["fixture"]},
    "ordinary": {"oracle": f"{R7} live_pilot.py.patch only (not in TASKS)",
                 "expected": ["$HOME/.config/dotfiles/ai-install.sh", "__codex_answer", "??", "ai/install.sh:6"],
                 "in_frozen_TASKS": "ordinary" in TASKS, "oracle_in_r7_patch": 'task=="ordinary"' in patch,
                 "r7_manifest_fixture": manifest["ordinary"]["fixture"],
                 "true_on_4ccf11e": any("__codex_answer" in t or "ai-install.sh" in t for t in files.values()),
                 "own_fixture_in_repo": sp.run(["git", "cat-file", "-e", manifest["ordinary"]["fixture"] + "^{commit}"],
                                               cwd=c.ROOT, capture_output=True).returncode == 0},
}
for task, fact in facts.items():
    fact["ready"] = fact["true_on_4ccf11e"] is True
report = {"fixture": {"commit": c.FIXTURE[0], "tree": c.FIXTURE[1], "rebuilt_and_verified": True},
          "independent_oracle_shape": "fixture unchanged (verify_fixture) + expected names as whole words in the answer",
          "tasks": facts, "missing": [t for t, f in facts.items() if not f["ready"]]}
report["stop"] = bool(report["missing"])
OUT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=1))
