import contextlib
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from agent_feedback.cli import main


CUTOFF = "2026-11-30T00:00:00Z"
PRIVATE = "fixture-private-output-do-not-print"


def digest(value):
    return sha256(value.encode()).hexdigest()


def write(path, rows, *, mtime=1_800_000_000):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join((row if isinstance(row, str) else json.dumps(row)) + "\n" for row in rows))
    os.utime(path, (mtime, mtime))


def run(home, *args):
    out = io.StringIO()
    with patch.dict(os.environ, {"HOME": str(home)}), contextlib.redirect_stdout(out):
        if main(args) != 0:
            raise AssertionError(args)
    return out.getvalue()


def claude_reply(cwd, session, at, ids, *, turn=None, usage=None):
    record = {"type": "assistant", "sessionId": session, "cwd": str(cwd), "timestamp": at,
              "message": {"id": ids[0], "content": [
                  {"type": "tool_use", "id": ident, "name": "Bash", "input": {"command": PRIVATE}} for ident in ids]}}
    if turn:
        record["promptId"] = turn
    if usage is not None:
        record["message"]["usage"] = usage
    return record


def claude_result(session, ident, text="ok", *, at=None, failed=False):
    return {"type": "user", "timestamp": at, "sessionId": session, "message": {"content": [
        {"type": "tool_result", "tool_use_id": ident, "content": text, "is_error": failed}]}}


def codex_record(kind, at=None, **fields):
    return {"type": "response_item", "timestamp": at, "payload": {"type": kind, **fields}}


class ScreeningTests(unittest.TestCase):
    def test_transcript_coverage_reconciles_without_counting_rollups_twice(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            a, b = home / "a", home / "b"
            for repo in (a, b):
                subprocess.run(["git", "init", "-q", str(repo)], check=True)
                subprocess.run(["git", "-C", str(repo), "remote", "add", "origin",
                                f"https://example.invalid/{repo.name}"], check=True)
            repo_a, repo_b = (digest(f"origin:https://example.invalid/{repo.name}") for repo in (a, b))
            project = home / ".claude/projects/fixture"
            session = "fixture-native-session"
            reply = claude_reply(a, session, CUTOFF, ["first", "second"], turn="same-turn",
                                 usage={"input_tokens": 20, "cache_read_input_tokens": 80, "output_tokens": 3})
            prefix = "command not found: " + PRIVATE
            at = "2026-11-30T00:00:01Z"
            pair = [reply, claude_result(session, "first", "é" * 20_000, at=at),
                    claude_result(session, "second", prefix + "é" * (20_001 - len(prefix)), at=at, failed=True)]
            rows = [claude_reply(a, session, "2026-11-29T23:59:00Z", ["old"], turn="same-turn"),
                    claude_result(session, "old", at=CUTOFF), *pair]
            for index in range(2, 51):
                ident = f"call-{index}"
                at = f"2026-11-30T00:00:{index:02d}Z"
                rows.extend([claude_reply(a, session, at, [ident]), claude_result(session, ident, at=at)])
            rows.extend([claude_reply(a, session, "2026-11-30T00:00:51Z", ["incomplete"]),
                         claude_reply(a, session, None, ["untimed"]),
                         claude_result(session, "unmatched"),
                         {"type": "future", "promptId": "ignored"}, '{"tool_use":', "{not examined"])
            write(project / "a.jsonl", rows)
            write(project / "b-resumed.jsonl", pair)
            write(project / "identity-only.jsonl", [{"type": "user", "sessionId": "identity-only"}])
            write(project / "quiet.jsonl", [claude_reply(a, "quiet", CUTOFF, ["quiet-call"]),
                                          claude_result("quiet", "quiet-call")])
            write(project / "stale.jsonl", [reply], mtime=1_700_000_000)
            write(home / ".codex-work/archived_sessions/rollout.jsonl", [
                {"type": "session_meta", "payload": {"id": session, "cwd": str(b)}},
                codex_record("function_call", CUTOFF, call_id=[], name="shell"),
                codex_record("function_call", CUTOFF, call_id="foreign", name="shell", arguments="{"),
                codex_record("function_call_output", call_id="foreign", output="z" * 20_001),
            ])
            base = ("--since", CUTOFF)
            raw = run(home, "scan", *base, "--format", "json", "--coverage-sessions")
            report = json.loads(raw)
            compact = json.loads(run(home, "scan", *base, "--format", "json"))
            self.assertNotIn("sessions", compact["coverage"])
            scoped = json.loads(run(home, "analyze", "--repo", str(a), *base, "--format", "json"))
            scoped_b = run(home, "analyze", "--repo", str(b), *base)
            self.assertFalse((home / ".local/state/agent-feedback").exists())
        self.assertNotIn(session, raw)
        self.assertNotIn(PRIVATE, raw + scoped_b)

        self.assertEqual((report["transcripts"], report["tool_calls"], report["tokens"],
                          report["measured_replies"], report["timed_calls"]), (5, 54, 103, 1, 51))
        coverage = report["coverage"]
        expected = {"discovered_files": 6, "admitted_files": 5, "files_before_cutoff": 1, "recognized_sessions": 4,
                    "contributing_sessions": 3, "sessions_with_findings": 2, "duplicate_calls": 2,
                    "calls_before_cutoff": 1, "calls_without_timestamp": 1, "calls_without_result": 1,
                    "calls_without_turn": 2, "identity_only_records": 1, "invalid_records": 1,
                    "uninspected_lines": 1, "unhandled_records": 1, "invalid_call_ids": 1, "invalid_arguments": 1,
                    "unmatched_results": 1}
        self.assertEqual({key: coverage[key] for key in expected}, expected)
        self.assertEqual(coverage["repositories"], {
            repo_a: {"eligible_calls": 53, "contributing_sessions": 2, "sessions_with_findings": 1},
            repo_b: {"eligible_calls": 1, "contributing_sessions": 1, "sessions_with_findings": 1},
        })
        self.assertEqual({
            (row["provider"], row["session_id"]): (row["eligible_calls_by_repository"], row["finding_repositories"])
            for row in coverage["sessions"]
        }, {
            ("claude", digest(session)): ({repo_a: 52}, [repo_a]),
            ("codex", digest(session)): ({repo_b: 1}, [repo_b]),
            ("claude", digest("identity-only")): ({}, []),
            ("claude", digest("quiet")): ({repo_a: 1}, []),
        })
        by_rule = {(row["repository_id"], row["rule"]): row for row in report["findings"]}
        self.assertEqual({key: (row["incidents"], row["affected_turns"], row["sessions"]) for key, row in by_rule.items()}, {
            (repo_a, "oversized_output"): (1, 1, 1), (repo_b, "oversized_output"): (1, None, 1),
            ("account-wide", "oversized_output"): (2, 1, 2), (repo_a, "long_turn"): (51, 1, 1),
            (repo_a, "missing_executable"): (1, 1, 1),
        })
        oversized = by_rule[repo_a, "oversized_output"]
        missing = by_rule[repo_a, "missing_executable"]
        long = by_rule[repo_a, "long_turn"]
        self.assertEqual(oversized["evidence"], missing["evidence"])
        self.assertIn(oversized["evidence"][0], long["evidence"])
        self.assertEqual(oversized["output_threshold"], {"value": 20_000, "unit": "Unicode code points"})
        self.assertEqual(oversized["incident_unit"], "results")
        self.assertEqual(long["incident_unit"], "calls")
        self.assertEqual((oversized["cost"]["tokens"], long["cost"]["tokens"]), (None, 103))
        self.assertEqual(by_rule[repo_b, "oversized_output"]["cost"], {"tokens": None, "seconds": None})
        self.assertEqual(by_rule["account-wide", "oversized_output"]["evidence_without_turn"], 1)
        self.assertTrue(all(row["rate_denominator"] == {"scope": "account-wide", "tool_calls": 54}
                            for row in report["findings"]))
        self.assertTrue(all(row["rate_denominator"] == {"scope": "repository", "tool_calls": 53} for row in scoped))
        self.assertIn("1000.0 flagged results per 1k repository tool calls", scoped_b)
        self.assertIn("associated usage unknown; tool-step time unknown", scoped_b)

    def test_saved_export_threshold_is_utf8_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            trace = home / "fixture.jsonl"
            write(trace, [{"type": "thread.started", "thread_id": "trace"},
                          {"type": "item.completed", "item": {"id": "item_1", "type": "command_execution",
                           "aggregated_output": "é" * 10_000}},
                          {"type": "item.completed", "item": {"id": "item_2", "type": "command_execution",
                           "aggregated_output": "é" * 10_001}}])
            report = json.loads(run(home, "scan", "--exec-trace", str(trace), "--format", "json"))
        [finding] = report["findings"]
        self.assertNotIn("coverage", report)
        self.assertEqual(finding["output_threshold"], {"value": 20_000, "unit": "UTF-8 bytes"})
        self.assertEqual([row["trace_item"] for row in finding["evidence"]], ["item_2"])
        self.assertEqual(finding["rate_denominator"], {"scope": "saved-export", "tool_calls": 2})
        self.assertIsNone(report["tokens"])

    def test_unknown_scan_totals_are_not_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            write(home / ".claude/projects/fixture/quiet.jsonl", [
                claude_reply(home, "quiet", CUTOFF, ["call"], usage={}), claude_result("quiet", "call")])
            write(home / ".claude/projects/fixture/unlinked.jsonl", [
                claude_reply(home, None, CUTOFF, ["unlinked"]), claude_result(None, "unlinked")])
            report = json.loads(run(home, "scan", "--format", "json"))
            for args in (("scan", "--coverage-sessions"),
                         ("scan", "--coverage-sessions", "--format", "json", "--exec-trace", "unused")):
                with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                    main(args)
                self.assertEqual(error.exception.code, 2)
        self.assertEqual((report["tokens"], report["seconds"], report["measured_replies"], report["timed_calls"]),
                         (None, None, 0, 0))
        coverage = report["coverage"]
        self.assertEqual((coverage["calls_without_session"], coverage["unlinked_finding_sessions"]), (1, 1))
        self.assertEqual(coverage["normalization_gaps"], {"invalid_message": 2})
