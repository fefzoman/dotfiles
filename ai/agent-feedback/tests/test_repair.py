import contextlib
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest

from agent_feedback.cli import main
from agent_feedback.hooks import fingerprint


PASS = '...\n----------------------------------------------------------------------\nRan 3 tests in 0.001s\n\nOK\n'


def execution(number, command, code, output):
    item = dict(id=f"item_{number}", type="command_execution", command=command)
    return [dict(type="item.started", item=dict(item, status="in_progress", exit_code=None, aggregated_output="")),
            dict(type="item.completed", item=dict(item, status="failed" if code else "completed",
                                                  exit_code=code, aggregated_output=output))]


def trace(first="python -m unittest discover -q", second=".venv/bin/python -m unittest discover -q", *,
          code=0, output=PASS):
    return [{"type": "thread.started", "thread_id": "private-thread"}, {"type": "turn.started"},
            *execution(1, first, 1, "private failure"), *execution(2, second, code, output),
            {"type": "turn.completed", "usage": {}}]


class RepairTests(unittest.TestCase):
    def scan(self, *captures, format="json", advisory=True):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stdout(io.StringIO()) as out:
            args = ["scan", "--format", format] + (["--repair-candidates"] if advisory else [])
            for index, rows in enumerate(captures):
                path = Path(directory) / f"{index}.jsonl"
                path.write_text("\n".join(json.dumps(row) if row is not None else "{bad" for row in rows) + "\n")
                args += ["--exec-trace", str(path)]
            self.assertEqual(main(args), 0)
        return json.loads(out.getvalue()) if format == "json" else out.getvalue()

    def test_observed_not_verified_and_opt_in_only(self):
        rows = trace(output="synthetic-secret\n" + PASS)
        self.assertNotIn("repair_candidates", self.scan(rows, advisory=False))
        report = self.scan(rows)
        [candidate] = report.pop("repair_candidates")
        self.assertEqual(report, self.scan(rows, advisory=False))
        self.assertEqual(candidate["detector"], "python-unittest-form")
        self.assertEqual(candidate["classification"], "observed_unverified")
        for field in ("worktree", "environment", "causality"):
            self.assertEqual(candidate[field], "unknown")
        self.assertEqual(candidate["operation_equivalence"], "syntactic_only")
        self.assertEqual(candidate["session_id"], fingerprint("private-thread"))
        self.assertEqual(candidate["failure"], {"item": "item_1", "form": "python", "exit_code": 1})
        self.assertEqual(candidate["alternative"], {"item": "item_2", "form": ".venv/bin/python", "exit_code": 0})
        self.assertEqual(candidate["reported_tests"], 3)
        self.assertNotIn("recurrence", candidate)
        for rendered in (json.dumps(candidate), self.scan(rows, format="markdown")):
            for secret in ("private-thread", "synthetic-secret", "private failure", "discover -q"):
                self.assertNotIn(secret, rendered)

    def test_rejects_unsupported_operations_and_outcomes(self):
        for opts in (
            {"second": "python -m unittest discover -q"},
            {"second": ".venv/bin/python -m pytest discover -q"},
            {"second": ".venv/bin/python -m unittest other -q"},
            {"second": ".venv/bin/python -m unittest discover -v"},
            {"second": ".venv/bin/python -m unittest discover -q; true"},
            {"second": ".venv/bin/python -m unittest $(secret) -q"},
            {"second": ".venv/bin/python -m unittest --token=secret"},
            {"second": "KEY=secret .venv/bin/python -m unittest discover -q"},
            {"code": 1}, {"code": False}, {"output": PASS.replace("Ran 3", "Ran 0")},
            {"output": "[output truncated]\n" + PASS},
            {"output": PASS.replace("Ran 3", "Ran 0") + PASS},
        ):
            with self.subTest(opts=opts):
                self.assertEqual(self.scan(trace(**opts))["repair_candidates"], [])

    def test_native_shell_wrapper_and_reasoning(self):
        rows = trace("/bin/zsh -lc 'python -m unittest private_target'",
                     "/bin/zsh -lc '.venv/bin/python -m unittest private_target'")
        rows.insert(4, {"type": "item.completed", "item": {"type": "reasoning", "id": "item_3", "text": "private"}})
        report = self.scan(rows)
        self.assertEqual(len(report["repair_candidates"]), 1)
        self.assertNotIn("private_target", json.dumps(report))

    def test_rejects_contradictions_and_nonserial_pairs(self):
        for case in ("missing", "status", "scope", "start", "command", "concurrent", "edit", "env", "gap", "turn"):
            rows = trace()
            if case == "missing":
                rows[5]["item"].pop("exit_code")
            elif case == "status":
                rows[5]["item"]["status"] = "failed"
            elif case == "scope":
                rows[3]["item"]["cwd"], rows[5]["item"]["cwd"] = "/different/a", "/different/b"
            elif case == "start":
                rows[4]["item"]["id"] = "item_9"
            elif case == "command":
                rows[4]["item"]["command"] = "python3 -m unittest discover -q"
            elif case == "concurrent":
                rows[3], rows[4] = rows[4], rows[3]
            elif case == "edit":
                rows.insert(4, {"type": "item.completed", "item": {"id": "item_9", "type": "file_change"}})
            elif case == "env":
                rows[4:4] = execution(9, "pip install something", 0, "")
            elif case == "gap":
                rows.insert(4, None)
            else:
                rows[4:4] = [dict(type="turn.completed", usage={}), dict(type="turn.started")]
            with self.subTest(case=case):
                self.assertEqual(self.scan(rows)["repair_candidates"], [])

    def test_export_scope_and_duplicate_captures(self):
        rows = trace()
        self.assertEqual(len(self.scan(rows, rows)["repair_candidates"]), 1)
        conflict = copy.deepcopy(rows)
        conflict[5]["item"]["exit_code"] = 1
        self.assertEqual(self.scan(rows, conflict)["repair_candidates"], [])
        self.assertEqual(self.scan([dict(type="session_meta"), *rows[1:]])["repair_candidates"], [])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["scan", "--repair-candidates"])
