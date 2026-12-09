import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from agent_feedback import diagnosis, scan, screening
from agent_feedback.cli import main

from test_screening import CUTOFF, PRIVATE, claude_reply, claude_result, codex_record, run, write


class InspectionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name)
        self.repo = self.home / "a"
        other = self.home / "b"
        for repo in (self.repo, other):
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "remote", "add", "origin",
                            f"https://example.invalid/{repo.name}"], check=True)
        self.session = "12345678-1234-1234-1234-123456789abc"
        self.claude = self.home / ".claude/projects/fixture" / f"{self.session}.jsonl"
        ids = [f"call-{n}" for n in range(51)]
        write(self.claude, [
            claude_reply(self.repo, self.session, CUTOFF, ids, turn="fixture-turn", usage={"input_tokens": 123}),
            *(claude_result(self.session, ident, (PRIVATE + "é" * 20_000) if n < 2 else "ok",
                            at=f"2026-11-30T00:00:{n+1:02d}Z", failed=n == 1) for n, ident in enumerate(ids)),
        ])
        write(self.home / ".codex/archived_sessions/rollout.jsonl", [
            {"type": "session_meta", "payload": {"id": "codex-session", "cwd": str(other)}},
            codex_record("function_call", CUTOFF, call_id="unknown", name="exec_command",
                         arguments=json.dumps({"cmd": "cat " + PRIVATE})),
            codex_record("function_call_output", call_id="unknown",
                         output="Output:\nExit code: 6\n" + "é" * 20_000),
            codex_record("function_call", CUTOFF, call_id="known", name="exec_command", arguments="{}"),
            codex_record("function_call_output", CUTOFF, call_id="known",
                         output="Process exited with code 0\nOutput:\n" + "é" * 20_000),
        ])
        self.raw = run(self.home, "scan", "--since", CUTOFF, "--format", "json")
        self.report = json.loads(self.raw)
        self.long = next(row for row in self.report["findings"] if row["rule"] == "long_turn")
        self.rollup = next(row for row in self.report["findings"] if row["repository_id"] == diagnosis.ACCOUNT)
        self.oversized = next(row for row in self.report["findings"] if row["rule"] == "oversized_output"
                              and row["repository_id"] == self.long["repository_id"])

    def show(self, finding, *args):
        return run(self.home, "show", finding["issue_id"], *args)

    def fail(self, *args, status=1):
        out, err = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, {"HOME": str(self.home)}), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            if status == 2:
                with self.assertRaises(SystemExit) as raised:
                    main(args)
                self.assertEqual(raised.exception.code, status)
            else:
                self.assertEqual(main(args), status)
        self.assertEqual(out.getvalue(), "")
        return err.getvalue()

    def parity(self, actual, expected):
        for key in ("issue_id", "repository_id", "rule", "category", "classification", "incidents", "incident_unit",
                    "sessions", "affected_turns", "evidence_without_turn", "cost", "rate_denominator",
                    "eligible_for_draft", "task_outcome", "coverage"):
            self.assertEqual(actual[key], expected[key], key)

    def test_exact_native_selection_and_summary_parity(self):
        cutoff = ("--since", CUTOFF, "--format", "json")
        for finding in (self.rollup, self.long, self.oversized):
            shown = json.loads(self.show(finding, *cutoff))
            self.parity(shown, finding)
            self.assertEqual(shown["window"], {"since": "2026-11-30T00:00:00+00:00"})
            self.assertEqual(shown["rate_per_1000_tool_calls"], finding["incidents"] * 1000 / 53)
            self.assertNotIn("incident_details", shown)
        scoped = json.loads(run(self.home, "analyze", "--repo", str(self.repo), *cutoff))
        shown = json.loads(self.show(self.long, "--repo", str(self.repo), *cutoff))
        self.parity(shown, next(row for row in scoped if row["issue_id"] == self.long["issue_id"]))
        self.assertEqual(shown["rate_denominator"], {"scope": "repository", "tool_calls": 51})
        self.assertIn("not found", self.fail("show", self.rollup["issue_id"], "--repo", str(self.repo)))
        self.assertIn("not found", self.fail("show", self.long["issue_id"][:-1]))
        self.assertIn("not found", self.fail("show", self.long["issue_id"], "--since", "2026-12-01"))

    def test_complete_incidents_one_pass_and_locate(self):
        args = ("--since", CUTOFF, "--incidents", "--format", "json")
        with patch("agent_feedback.scan.records", wraps=scan.records) as reads, \
                patch("agent_feedback.scan.events", wraps=scan.events) as scans, \
                patch("agent_feedback.diagnosis.analyze", wraps=diagnosis.analyze) as analyses, \
                patch("agent_feedback.locate.locate", side_effect=AssertionError("must not locate")):
            raw = self.show(self.long, *args)
            scans.assert_called_once()
            analyses.assert_called_once()
            self.assertEqual(reads.call_count, 2)
            self.assertEqual(len({call.args[0] for call in reads.call_args_list}), 2)
        result = json.loads(raw)
        self.assertEqual(raw, self.show(self.long, *args))
        self.assertEqual((result["incident_unit"], result["affected_turns"]), ("calls", 1))
        self.assertIsNone(result["incident_limit"])
        details = result["incident_details"]
        self.assertEqual(len(details), 51)
        refs = [row["reference"] for row in details]
        self.assertCountEqual(refs, self.long["evidence"])
        self.assertEqual([ref["event_id"] for ref in refs], sorted(ref["event_id"] for ref in refs))
        self.assertTrue(all(row["turn_id"] and row["tool"]["name"] == "Bash" for row in details))
        self.assertNotIn(PRIVATE, raw)
        self.assertNotIn("fixture-turn", raw)
        self.assertNotIn(self.session, raw)

        rollup = json.loads(self.show(self.rollup, *args))
        self.assertEqual((rollup["incidents"], rollup["incident_unit"]), (4, "results"))
        codex = [item for item in rollup["incident_details"] if item["reference"]["provider"] == "codex"]
        self.assertTrue(all(row["turn_id"] is None for row in codex))
        known = next(row for row in codex if row["timestamp"] is not None)
        unknown = next(row for row in codex if row["timestamp"] is None)
        self.assertEqual(known["terminal"], {"exit_code": 0})
        self.assertIsNone(unknown["terminal"])  # An exit-looking line after Output: is not recorded status.
        self.assertEqual(known["result_length"]["unit"], "Unicode code points")
        self.assertEqual(unknown["tool"], {"name": "Bash", "family": "read"})

        representative = json.loads(self.show(self.oversized, "--incidents", "--format", "json"))["incident_details"]
        second = next(item for item in representative if item["reference"] != self.oversized["evidence"][0])
        self.assertEqual(second["terminal"], {"is_error": True})
        self.assertEqual(second["result_length"], {"value": 20_000 + len(PRIVATE), "unit": "Unicode code points"})
        ref = second["reference"]
        located = json.loads(run(self.home, "locate", json.dumps(ref)))
        self.assertEqual(located["event_id"], ref["event_id"])
        self.assertEqual(located["result_length"], second["result_length"])
        self.assertFalse((self.home / ".local/state/agent-feedback").exists())

    def test_saved_reports_no_scan_and_explicit_failures(self):
        report_file = self.home / "report.json"
        report_file.write_text(self.raw)
        args = ("--from-report", str(report_file), "--incidents", "--format", "json")
        scoped = run(self.home, "analyze", "--repo", str(self.repo), "--format", "json")
        with patch("agent_feedback.scan.events", side_effect=AssertionError("must not read transcripts")), \
                patch("agent_feedback.cli.root", side_effect=AssertionError("must not resolve repository")), \
                patch("agent_feedback.diagnosis.analyze", side_effect=AssertionError("must not analyze")):
            shown = json.loads(self.show(self.rollup, *args))
            self.parity(shown, self.rollup)
            self.assertEqual(shown["window"], {"since": "2026-11-30T00:00:00+00:00"})
            for item in shown["incident_details"]:
                self.assertIn(item["reference"], self.rollup["evidence"])
                self.assertTrue(all(value is None for key, value in item.items() if key != "reference"))
            self.assertEqual(len(shown["incident_details"]), self.rollup["incidents"])
            self.assertIn("not found", self.fail("show", "missing", *args))
            for option in (("--since", CUTOFF), ("--repo", str(self.repo))):
                self.assertIn("error:", self.fail("show", self.rollup["issue_id"], *args, *option, status=2))
            report_file.write_text(scoped)
            shown = json.loads(self.show(self.long, *args))
            self.parity(shown, next(row for row in json.loads(scoped) if row["rule"] == "long_turn"))
            self.assertIsNone(shown["window"])
            report_file.write_text(json.dumps([self.long, self.long]))
            self.assertIn("Ambiguous", self.fail("show", self.long["issue_id"], *args))
            for invalid in ("{", '{"findings":[]}', json.dumps([dict(self.long, rate_denominator=None)]),
                            json.dumps([dict(self.long, rate_denominator={"scope": "saved-export"})]),
                            json.dumps([dict(self.long, evidence=[])]),
                            json.dumps([dict(self.long, repository_id="a" * 64)]),
                            json.dumps([dict(self.long, issue_id="\x1b[31m" + PRIVATE)])):
                report_file.write_text(invalid)
                self.assertIn("compatible detailed", self.fail("show", self.long["issue_id"], *args))

            row = dict(self.long, suggestions=[dict(self.long["suggestions"][0], change=PRIVATE)], private=PRIVATE)
            report_file.write_text(json.dumps([row]))
            self.assertNotIn(PRIVATE, self.show(self.long, *args))
            report_file.unlink()
            os.mkfifo(report_file)
            self.assertIn("compatible detailed", self.fail("show", self.long["issue_id"], *args))

    def test_terminal_styles_and_targeted_output(self):
        options = ("--since", CUTOFF, "--incidents")
        plain = self.show(self.rollup, *options, "--color", "never")
        styled = self.show(self.rollup, *options, "--color", "always")
        self.assertIn("\x1b[", styled)
        self.assertEqual(screening.SGR.sub("", styled), plain)
        self.assertEqual(self.show(self.rollup, *options), plain)
        self.assertIn("4 flagged results", plain)
        self.assertIn("Incidents (all 4;", plain)
        self.assertIn("no limit", plain)
        self.assertIn("status: unknown", plain)
        self.assertIn("not an immutable historical snapshot", plain)
        self.assertNotIn(self.long["issue_id"], plain)
        self.assertLess(len(plain.encode()), len(self.raw.encode()))
        ref = json.loads(self.show(self.rollup, *options, "--format", "json", "--color", "always"))
        self.assertEqual(ref["issue_id"], self.rollup["issue_id"])
        self.assertNotIn("\x1b", self.show(self.rollup, *options, "--format", "json", "--color", "always"))
        for item in ref["incident_details"]:
            self.assertIn("/".join(item["reference"][key] for key in ("provider", "session_id", "event_id")), plain)
