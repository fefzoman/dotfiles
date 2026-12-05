import contextlib
import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from agent_feedback.cli import bounded_lines, main
from agent_feedback.diagnosis import analyze
from agent_feedback.exec_trace import Evidence
from agent_feedback.hooks import MAX_MESSAGE_BYTES, fingerprint, normalize
from agent_feedback.install_hooks import install, merged, read_config, replace_config
from agent_feedback.remediation import ProposalError, propose
from agent_feedback.report import markdown, summarize
from agent_feedback.repository import identity, root
from agent_feedback.scan import local
from agent_feedback.storage import Store


def hook(name="SessionStart", **fields):
    return json.dumps({"session_id": "session-1", "hook_event_name": name, **fields}).encode()


def event(raw=None, provider="claude", cursor=None):
    return normalize(raw if raw is not None else hook(), provider, "owner:https://example.test/repo", "0" * 32, cursor)


class HookTests(unittest.TestCase):
    def test_both_providers_and_lifecycle(self):
        expected = {"SessionStart": "session.started", "SessionEnd": "session.ended",
                    "Stop": "turn.completed", "UserPromptSubmit": "turn.started",
                    "SubagentStart": "agent.started", "SubagentStop": "agent.completed",
                    "PermissionRequest": "permission.requested", "PostCompact": "context.compacted"}
        for provider in ("claude", "codex"):
            for name, kind in expected.items():
                with self.subTest(provider=provider, name=name):
                    result = event(hook(name, turn_id="turn-1", agent_id="agent-1"), provider)
                    self.assertEqual(result["event_type"], kind)
                    self.assertEqual(result["turn_id"], fingerprint("turn-1"))
                    self.assertEqual(result["agent_id"], fingerprint("agent-1"))

    def test_tool_status_is_not_inferred_from_completion(self):
        for provider in ("claude", "codex"):
            for code, outcome in ((0, "success"), (127, "failure"), (None, "unknown"),
                                  (False, "unknown"), ("0", "unknown"), (2**40, "unknown")):
                with self.subTest(provider=provider, code=code):
                    result = event(hook("PostToolUse", tool_name="Bash", tool_use_id="call-1",
                                        tool_response={"exit_code": code}, duration_ms=12), provider)
                    self.assertEqual(result["event_type"], "tool.completed")
                    self.assertEqual(result["tool"]["outcome"], outcome)
                    self.assertEqual(result["tool"]["duration_ms"], 12)
                    self.assertEqual("exit_code" in result["tool"], type(code) is int and abs(code) < 2**31)
        self.assertEqual(event(hook("PostToolUseFailure"))["tool"]["outcome"], "failure")

    def test_drop_all_free_form_content(self):
        secret = "sk-secret-DO-NOT-STORE"
        result = event(hook("PostToolUse", session_id=secret, turn_id=secret, agent_id=secret,
                            tool_use_id=secret, tool_name=secret, prompt=secret, cwd=secret,
                            transcript_path=secret, tool_input={"command": secret},
                            tool_response={"stdout": secret}, last_assistant_message=secret))
        self.assertNotIn(secret, json.dumps(result))
        self.assertEqual(result["tool"]["name"], "other")
        self.assertIsNone(result["occurred_at"])

    def test_invalid_messages_become_safe_gaps(self):
        inputs = [b"", b"{", b"[]", b"null", b"\xff", b"{}", hook(session_id=1),
                  hook("Stop", turn_id=[]), hook("unknown"), hook(hook_event_name=[]),
                  b"[" * 2000, b"x" * (MAX_MESSAGE_BYTES + 1)]
        for raw in inputs:
            with self.subTest(raw=raw[:30]):
                result = event(raw)
                self.assertEqual(result["event_type"], "collector.gap")
                self.assertNotIn("payload", result)

    def test_stable_identity_only_where_supported(self):
        raw = hook("PostToolUse", tool_use_id="call-1")
        self.assertEqual(event(raw)["event_id"], event(raw)["event_id"])
        self.assertNotEqual(event(hook("PreToolUse", tool_use_id="call-1"))["event_id"], event(raw)["event_id"])
        self.assertEqual(event(cursor="export:1")["event_id"], event(cursor="export:1")["event_id"])
        self.assertNotEqual(event()["event_id"], event()["event_id"])

    def test_bounded_jsonl_recovers_after_oversized_line(self):
        raw = b"x" * (MAX_MESSAGE_BYTES + 20) + b"\n" + hook() + b"\n{"
        lines = list(bounded_lines(io.BytesIO(raw)))
        self.assertEqual(len(lines), 3)
        self.assertEqual(event(lines[0])["reason"], "oversized_message")
        self.assertEqual(event(lines[1])["event_type"], "session.started")
        self.assertEqual(event(lines[2])["event_type"], "collector.gap")

    def test_published_schema_covers_generated_fields(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "configs/schemas/event-v1.schema.json").read_text())
        for provider in ("claude", "codex"):
            for raw in (hook(), hook("Stop", turn_id="turn"), hook("SubagentStart", agent_id="agent"),
                        hook("PostToolUse", tool_use_id="call", tool_response={"exit_code": 1}), b"{"):
                result = event(raw, provider)
                self.assertLessEqual(set(schema["required"]), set(result))
                self.assertLessEqual(set(result), set(schema["properties"]))
                self.assertIn(result["event_type"], schema["properties"]["event_type"]["enum"])


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name) / "state"
        self.store = Store(self.directory)

    def tearDown(self):
        self.store.close()
        self.temp.cleanup()

    def test_private_permissions_and_durable_installation(self):
        self.assertEqual(self.directory.stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.directory / "events.sqlite3").stat().st_mode & 0o777, 0o600)
        other = Store(self.directory)
        try:
            self.assertEqual(other.installation_id, self.store.installation_id)
        finally:
            other.close()

    def test_idempotent_scoped_events_and_sequence(self):
        result = event(cursor="cursor-1")
        self.assertTrue(self.store.append(result))
        self.assertFalse(self.store.append(result))
        for field in ("provider", "repository_id", "session_id", "installation_id"):
            self.assertTrue(self.store.append({**result, field: "different"}))
        rows = list(self.store.events())
        self.assertEqual(len(rows), 5)
        self.assertEqual(len({row["sequence"] for row in rows}), 5)

    def test_retention_purges_expired_events(self):
        self.store.append({**event(), "observed_at": "2000-01-01T00:00:00+00:00"})
        self.assertEqual(list(self.store.events()), [])
        self.store.append(event())
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM events").fetchone()[0], 1)

    def test_quota_failure_preserves_previous_event(self):
        page_size = self.store.db.execute("PRAGMA page_size").fetchone()[0]
        max_pages = self.store.db.execute("PRAGMA max_page_count").fetchone()[0]
        self.assertEqual(page_size * max_pages, 256 * 1024 * 1024)
        self.store.append(event())
        pages = self.store.db.execute("PRAGMA page_count").fetchone()[0]
        self.store.db.execute(f"PRAGMA max_page_count={pages}")
        with self.assertRaises(sqlite3.DatabaseError):
            self.store.append({**event(), "padding": "x" * MAX_MESSAGE_BYTES})
        self.assertEqual(len(list(self.store.events())), 1)

    def test_concurrent_collectors(self):
        def append(index):
            store = Store(self.directory)
            try:
                return store.append(event(cursor=str(index)))
            finally:
                store.close()
        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertTrue(all(pool.map(append, range(12))))
        self.assertEqual(len(list(self.store.events())), 12)

    def test_reject_insecure_directory_and_database_links(self):
        insecure = Path(self.temp.name) / "insecure"
        insecure.mkdir(mode=0o755)
        with self.assertRaises(PermissionError):
            Store(insecure)
        linked = Path(self.temp.name) / "linked"
        linked.symlink_to(self.directory, target_is_directory=True)
        with self.assertRaises(PermissionError):
            Store(linked)
        target = Path(self.temp.name) / "target"
        target.write_text("untouched")
        private = Path(self.temp.name) / "private"
        private.mkdir(mode=0o700)
        (private / "events.sqlite3").symlink_to(target)
        with self.assertRaises(OSError):
            Store(private)
        self.assertEqual(target.read_text(), "untouched")


class ReportTests(unittest.TestCase):
    def test_stop_is_not_session_end_and_task_outcome_stays_unknown(self):
        rows = summarize([event(), event(hook("Stop"))])
        self.assertEqual(rows[0]["status"], "incomplete")
        self.assertEqual(rows[0]["turn_completions"], 1)
        rows = summarize([event(), event(hook("Stop")), event(hook("SessionEnd"))])
        self.assertEqual(rows[0]["status"], "ended")
        self.assertEqual(rows[0]["outcome"], "unknown")
        self.assertIsNone(rows[0]["missing_event_count"])

    def test_gaps_missing_start_and_unclosed_tools_are_incomplete(self):
        for middle in (event(hook(turn_id=[])), event(hook("PreToolUse", tool_use_id="call-1"))):
            rows = summarize([event(), middle, event(hook("SessionEnd"))])
            self.assertTrue(all(row["status"] == "incomplete" for row in rows))
        self.assertEqual(summarize([event(hook("SessionEnd"))])[0]["status"], "incomplete")

    def test_unattributed_gap_is_not_assigned_to_another_session(self):
        rows = summarize([event(), event(b"{"), event(hook("SessionEnd"))])
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["gaps"], 0)
        self.assertEqual(rows[1]["gaps"], 1)
        self.assertEqual(rows[1]["status"], "incomplete")

    def test_activity_after_session_end_is_incomplete(self):
        rows = summarize([event(), event(hook("SessionEnd")), event(hook("Stop"))])
        self.assertEqual(rows[0]["status"], "incomplete")

    def test_completed_tool_failure_is_not_session_failure(self):
        start = event(hook("PreToolUse", tool_use_id="call-1"))
        end = event(hook("PostToolUse", tool_use_id="call-1", tool_response={"exit_code": 127}))
        row = summarize([event(), start, end, event(hook("SessionEnd"))])[0]
        self.assertEqual(row["tool_failures"], 1)
        self.assertEqual(row["unclosed_tools"], 0)
        self.assertEqual(row["status"], "ended")
        self.assertEqual(row["outcome"], "unknown")

    def test_empty_report_does_not_assert_health(self):
        self.assertIn("does not establish hook health", markdown([]))


class CLITests(unittest.TestCase):
    def invoke(self, state, command, raw=b"", *extra):
        argv = ["--state-dir", str(state), command]
        if command != "report":
            argv += ["--provider", "codex", "--repository", "owner:example.test/repo"]
        argv += list(extra)
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch("sys.stdin", io.TextIOWrapper(io.BytesIO(raw))), contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            status = main(argv)
        return status, stdout.getvalue(), stderr.getvalue()

    def test_collection_is_off_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "off"
            self.assertEqual(self.invoke(path, "collect", hook()), (0, "", ""))
            self.assertFalse(path.exists())

    def test_ingest_replay_truncation_and_report(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = hook() + b"\n" + hook("PostToolUse", tool_use_id="call-1") + b"\n{"
            for _ in range(2):
                self.assertEqual(self.invoke(directory, "ingest", raw, "--mode", "metadata", "--source-id", "export-1"), (0, "", ""))
            status, output, error = self.invoke(directory, "report", b"", "--format", "json")
            self.assertEqual((status, error), (0, ""))
            rows = json.loads(output)
            self.assertEqual(sum(row["events"] for row in rows), 3)
            self.assertEqual(sum(row["gaps"] for row in rows), 1)

    def test_hook_failure_is_fail_open_but_ingest_failure_is_not(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch("agent_feedback.cli.Store", side_effect=OSError("DO-NOT-PRINT-SECRET")):
                for command, extra, status in (("collect", [], 0), ("ingest", ["--source-id", "export"], 1)):
                    result, output, error = self.invoke(directory, command, hook(), "--mode", "metadata", *extra)
                    self.assertEqual(result, status)
                    self.assertEqual(output, "")
                    self.assertIn("telemetry may be missing", error)
                    self.assertNotIn("DO-NOT-PRINT-SECRET", error)

    def test_secrets_do_not_reach_database_reports_or_hook_output(self):
        secret = "postgres://user:super-secret@example.test/private"
        with tempfile.TemporaryDirectory() as directory:
            raw = hook("PostToolUse", tool_name=secret, session_id=secret, tool_input={"command": secret},
                       tool_response={"stdout": secret}, prompt=secret)
            self.assertEqual(self.invoke(directory, "collect", raw, "--mode", "metadata"), (0, "", ""))
            self.assertNotIn(secret.encode(), (Path(directory) / "events.sqlite3").read_bytes())
            for format in ("markdown", "json"):
                status, output, error = self.invoke(directory, "report", b"", "--format", format)
                self.assertEqual((status, error), (0, ""))
                self.assertNotIn(secret, output)


PROJECT = Path(__file__).resolve().parents[1]
REPOSITORY = "origin:https://example.test/team/repo.git"
SECRET = "sk-untrusted-secret-do-not-persist"


def capture(session="session-1", call="call-1", code=127, command="project-test", provider="claude", **extra):
    payload = {"hook_event_name": "PostToolUse", "session_id": session, "tool_use_id": call,
               "tool_name": "Bash", "tool_input": {"command": command},
               "tool_response": {"exit_code": code, "stdout": SECRET}, **extra}
    return normalize(json.dumps(payload).encode(), provider, REPOSITORY, "0" * 32)


def recurring(code=127):
    return [capture(session, f"call-{index}", code=code, provider=provider)
            for session, provider in (("s1", "claude"), ("s2", "codex")) for index in range(3)]


class DiagnosisTests(unittest.TestCase):
    def test_recurrence_evidence_and_cross_agent_clustering(self):
        events = recurring()
        findings = analyze(events)
        self.assertEqual({row["rule"] for row in findings}, {"missing_executable", "repeated_command_failure"})
        references = {(row["provider"], row["session_id"], row["event_id"]) for row in events}
        for finding in findings:
            self.assertEqual((finding["incidents"], finding["sessions"]), (6, 2))
            self.assertEqual(finding["providers"], ["claude", "codex"])
            self.assertTrue(finding["eligible_for_draft"])
            self.assertEqual(finding["task_outcome"], "unknown")
            self.assertLessEqual({(row["provider"], row["session_id"], row["event_id"])
                                  for row in finding["evidence"]}, references)
            self.assertNotIn(SECRET, json.dumps(finding))
        self.assertEqual({row["issue_id"] for row in analyze(events + events)},
                         {row["issue_id"] for row in findings})
        self.assertTrue(all(row["incidents"] == 6 for row in analyze(events + events)))

    def test_recovered_retry_is_not_reported_as_repeated_failure(self):
        events = [capture(call=f"call-{index}", code=1) for index in range(3)]
        events.append(capture(call="recovery", code=0))
        self.assertEqual(analyze(events), [])

    def test_gate_requires_independent_sessions(self):
        events = [capture(call=f"call-{index}") for index in range(5)]
        self.assertTrue(all(not row["eligible_for_draft"] for row in analyze(events)))
        self.assertEqual(analyze([capture(code=0), capture(call="different", code=0)]), [])

    def test_distinct_commands_are_not_conflated_and_legacy_fields_still_work(self):
        events = [capture(call=f"call-{index}", code=1, command=f"test-{index}") for index in range(4)]
        self.assertEqual(analyze(events), [])
        legacy = capture()
        legacy["tool"].pop("command_fingerprint")
        legacy["tool"].pop("error_family")
        self.assertEqual(analyze([legacy])[0]["rule"], "missing_executable")

    def test_command_can_be_correlated_from_start_event(self):
        events = []
        for index in range(3):
            start = capture(call=str(index), code=None, hook_event_name="PreToolUse")
            end = capture(call=str(index), code=1, tool_input={})
            events.extend((start, end))
        self.assertEqual(analyze(events)[0]["rule"], "repeated_command_failure")

    def test_permission_requests_never_enable_instruction_or_sandbox_changes(self):
        events = [capture(session, str(index), hook_event_name="PermissionRequest")
                  for session in ("one", "two") for index in range(3)]
        finding = analyze(events)[0]
        self.assertEqual(finding["rule"], "permission_friction")
        self.assertFalse(finding["eligible_for_draft"])
        self.assertIn("Do not bypass", finding["recommendation"])

    def test_gap_is_unknown_not_task_failure(self):
        result = normalize(b"{", "codex", REPOSITORY, "0" * 32)
        finding = analyze([result])[0]
        self.assertEqual(finding["rule"], "collection_gap")
        self.assertEqual(finding["task_outcome"], "unknown")
        self.assertFalse(finding["eligible_for_draft"])

    def test_long_turns_are_broken_down_by_tool_mix(self):
        def read(session, index):
            return capture(session, f"r{index}", code=None, tool_name="Read", tool_response={}, turn_id="t",
                           tool_input={"file_path": f"/f{index}"})
        exploring = [read("s1", index) for index in range(51)]
        loop = [capture("s2", f"b{index}", code=0, turn_id="t") for index in range(46)]
        loop += [capture("s2", f"e{index}", code=None, tool_name="Edit", tool_response={}, turn_id="t",
                         tool_input={"file_path": "/x"}) for index in range(5)]
        failing = [capture("s3", f"f{index}", code=1, turn_id="t") for index in range(51)]
        large = [capture("s4", f"l{index}", code=0, turn_id="t", command=f"c{index}") for index in range(51)]
        remote = [{**capture("s5", f"a{index}", code=0, turn_id="t", command=f"q{index}"), "local": {"family": "remote"}}
                  for index in range(51)]
        finding = next(row for row in analyze(exploring + loop + failing + large + remote) if row["rule"] == "long_turn")
        kinds = {row["change"].split(":")[0]: (row["target"], row["turns"]) for row in finding["suggestions"]}
        self.assertEqual(kinds, {"Exploration-heavy turns": ("instructions", 1), "Edit-and-rerun loops": ("instructions", 1),
                                 "Turns dominated by failing calls": ("environment", 1), "Broad turns": ("request", 1),
                                 "Remote-system investigations (cloud CLIs, containers, polling)": ("instructions", 1)})

    def test_failure_suggestions_use_error_kind_and_current_path(self):
        failures = [capture(call=str(index), code=1) for index in range(3)]
        failures[0]["local"] = {"error": "permission"}
        [suggestion] = next(row for row in analyze(failures) if row["rule"] == "repeated_command_failure")["suggestions"]
        self.assertIn("failed 3 times unchanged: check sandbox and file permissions", suggestion["change"])
        missing = recurring()
        for event, name in zip(missing, ["sh"] * 3 + ["no-such-tool-for-agent-feedback"] * 3):
            event["local"] = {"executable": name}
        finding = next(row for row in analyze(missing) if row["rule"] == "missing_executable")
        changes = [row["change"] for row in finding["suggestions"]]
        self.assertTrue(any(change.startswith("`sh` is on this shell's PATH now") for change in changes))
        self.assertTrue(any(change.startswith("`no-such-tool-for-agent-feedback` is not on PATH") for change in changes))

    def test_text_classification_does_not_retain_text_or_invent_exit_code(self):
        result = capture(code=None, tool_response=f"{SECRET}: command not found", command=SECRET)
        self.assertEqual(result["tool"]["error_family"], "missing_executable")
        self.assertNotIn("exit_code", result["tool"])
        self.assertNotIn(SECRET, json.dumps(analyze([result])))
        success = capture(code=0, tool_response={"exit_code": 0, "stdout": "command not found"})
        self.assertEqual(analyze([success]), [])


class ScanTests(unittest.TestCase):
    def test_scan_reads_all_profiles_without_leaking_content(self):
        with tempfile.TemporaryDirectory() as home:
            home = Path(home)
            base = {"sessionId": "c1", "cwd": "/nonexistent/work"}

            def call(second, message, tokens, block):
                return {**base, "type": "assistant", "timestamp": f"2026-11-01T00:00:{second:02d}Z",
                        "message": {"id": message, "usage": {"input_tokens": tokens}, "content": [block]}}

            def result(second, block):
                return {**base, "type": "user", "promptId": "p1", "timestamp": f"2026-11-01T00:00:{second:02d}Z",
                        "message": {"content": [block]}}

            read = {"type": "tool_use", "name": "Read", "input": {"file_path": f"/{SECRET}"}}
            claude = [call(0, "m1", 105, {"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": SECRET}}),
                      result(2, {"type": "tool_result", "tool_use_id": "t1", "is_error": True,
                                 "content": f"Exit code 127\nzsh: command not found: {SECRET}"}),
                      call(10, "m2", 100, {**read, "id": "t2"}),
                      result(11, {"type": "tool_result", "tool_use_id": "t2", "content": SECRET * 1000}),
                      call(20, "m3", 50, {**read, "id": "t3"}),
                      result(21, {"type": "tool_result", "tool_use_id": "t3", "content": "short"})]
            for profile, name in ((".claude", "a.jsonl"), (".claude-work", "resumed.jsonl")):
                path = home / profile / "projects/-work" / name
                path.parent.mkdir(parents=True)
                path.write_text("".join(json.dumps(row) + "\n" for row in claude) + "{broken\n")
            codex = [{"type": "session_meta", "payload": {"id": "x1", "cwd": "/nonexistent/work"}},
                     {"type": "response_item", "payload": {"type": "function_call", "name": "exec_command",
                      "call_id": "c1", "arguments": json.dumps({"cmd": SECRET})}},
                     {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "c1",
                      "output": f"Chunk ID: 1\nWall time: 0.1 seconds\nProcess exited with code 127\nOutput:\n{SECRET}"}},
                     {"type": "event_msg", "payload": {"type": "token_count",
                      "info": {"last_token_usage": {"total_tokens": 1000}}}},
                     {"type": "response_item", "payload": {"type": "function_call", "name": "shell",
                      "call_id": "c2", "arguments": json.dumps({"command": ["ls", SECRET]})}},
                     {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "c2",
                      "output": json.dumps({"output": "command not found", "metadata": {"exit_code": 0}})}},
                     {"type": "response_item", "payload": {"type": "function_call", "name": "shell",
                      "call_id": "c3", "arguments": json.dumps({"command": [SECRET]})}},
                     {"type": "response_item", "payload": {"type": "function_call_output", "call_id": "c3",
                      "output": "Exit code: 127\nWall time: 0.1 seconds\nOutput:\n"}},
                     {"type": "event_msg", "timestamp": "2026-11-01T00:01:00Z", "payload": {"type": "token_count",
                      "info": {"last_token_usage": {"total_tokens": 500}}}}]
            path = home / ".codex-work/archived_sessions/rollout.jsonl"
            path.parent.mkdir(parents=True)
            path.write_text("".join(json.dumps(row) + "\n" for row in codex))
            stdout = io.StringIO()
            with patch.dict(os.environ, {"HOME": str(home)}), contextlib.redirect_stdout(stdout):
                self.assertEqual(main(["scan", "--format", "json"]), 0)
        result = json.loads(stdout.getvalue())
        # The resumed copy adds neither calls nor tokens; Claude steps are 10 s, 10 s and 1 s.
        self.assertEqual({key: result[key] for key in ("transcripts", "tool_calls", "tokens", "seconds")},
                         {"transcripts": 3, "tool_calls": 6, "tokens": 1755, "seconds": 21})
        self.assertEqual(list(result["repositories"].values()), ["path:/nonexistent/work"])
        findings = {row["rule"]: row for row in result["findings"]}
        self.assertEqual([row["rule"] for row in result["findings"]],
                         ["missing_executable", "oversized_output", "repeated_read"])
        self.assertEqual((findings["missing_executable"]["incidents"], findings["missing_executable"]["providers"]),
                         (3, ["claude", "codex"]))
        self.assertEqual(findings["missing_executable"]["cost"], {"tokens": 1105, "seconds": 10})
        self.assertEqual(findings["repeated_read"]["cost"], {"tokens": 50, "seconds": 1})
        self.assertNotIn(SECRET, stdout.getvalue())

    def test_details_name_commands_and_paths_only_on_request(self):
        with tempfile.TemporaryDirectory() as home:
            base = {"sessionId": "d1", "cwd": "/nonexistent/work", "timestamp": "2026-11-01T00:00:00Z"}
            uses = [("t1", "Bash", {"command": f"cd sub && RTK_DISABLED=1 rtk proxy git diff {SECRET}"}, "x" * 30_000)]
            uses += [(f"t{index}", "Read", {"file_path": "/nonexistent/work/models/x.sql"}, "short") for index in (2, 3)]
            uses += [(f"t{index}", "Read", {"file_path": f"/tmp/{SECRET}/tool-results/a.txt"}, "short") for index in (4, 5)]
            uses += [(f"t{index}", "Read", {"file_path": f"/tmp/{SECRET}/tasks/b.output"}, "short") for index in (6, 7)]
            rows = []
            for call, name, arguments, output in uses:
                rows.append({**base, "type": "assistant", "message": {"id": call, "content": [
                    {"type": "tool_use", "id": call, "name": name, "input": arguments}]}})
                rows.append({**base, "type": "user", "message": {"content": [
                    {"type": "tool_result", "tool_use_id": call, "content": output}]}})
            path = Path(home) / ".claude/projects/-work/d.jsonl"
            path.parent.mkdir(parents=True)
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
            outputs = []
            for extra in ([], ["--details"]):
                stdout = io.StringIO()
                with patch.dict(os.environ, {"HOME": home}), contextlib.redirect_stdout(stdout):
                    self.assertEqual(main(["scan", *extra]), 0)
                outputs.append(stdout.getvalue())
        default, detailed = outputs
        self.assertIn("## Suggested fixes", default)
        self.assertIn("Bash calls: select the needed output natively", default)
        self.assertIn("Saved tool outputs were re-read", default)
        self.assertIn("Background task output was re-read while it ran", default)
        self.assertNotIn("git diff", default)
        self.assertNotIn("models/x.sql", default)
        self.assertIn("`git diff`: select the needed output natively", detailed)
        self.assertIn("`models/x.sql` was re-read (1x)", detailed)
        self.assertNotIn(SECRET, default + detailed)

    def test_since_counts_only_later_calls_and_tokens(self):
        with tempfile.TemporaryDirectory() as home:
            def call(day, call_id, tokens):
                base = {"sessionId": "w1", "cwd": "/nonexistent/work", "timestamp": f"2026-{day}T00:00:00Z"}
                return [{**base, "type": "assistant", "message": {"id": call_id, "usage": {"input_tokens": tokens},
                         "content": [{"type": "tool_use", "id": call_id, "name": "Bash", "input": {"command": "x"}}]}},
                        {**base, "type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": call_id,
                         "is_error": True, "content": "Exit code 127\ncommand not found: x"}]}}]
            folder = Path(home) / ".claude/projects/-work"
            folder.mkdir(parents=True)
            (folder / "current.jsonl").write_text("".join(json.dumps(row) + "\n"
                                                          for row in call("10-01", "old", 100) + call("11-10", "new", 50)))
            stale = folder / "stale.jsonl"
            stale.write_text("".join(json.dumps(row) + "\n" for row in call("09-01", "stale", 7)))
            os.utime(stale, (1_700_000_000, 1_700_000_000))
            outputs = []
            for format in ("json", "markdown"):
                stdout = io.StringIO()
                with patch.dict(os.environ, {"HOME": home}), contextlib.redirect_stdout(stdout):
                    self.assertEqual(main(["scan", "--format", format, "--since", "2026-11-01T00:00:00+00:00"]), 0)
                outputs.append(stdout.getvalue())
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(["scan", "--since", "last week"])
        result = json.loads(outputs[0])
        self.assertEqual({key: result[key] for key in ("transcripts", "tool_calls", "tokens", "since")},
                         {"transcripts": 1, "tool_calls": 1, "tokens": 50, "since": "2026-11-01T00:00:00+00:00"})
        self.assertEqual(result["findings"][0]["incidents"], 1)
        self.assertIn("1000.0 flagged calls per 1k account-wide tool calls", outputs[1])
        self.assertIn("Admitted transcript files: 1 of 2 discovered since 2026-11-01T00:00:00+00:00", outputs[1])

    def test_shell_commands_get_fixed_families_without_names(self):
        def labels(command, details=False):
            return local({"input": {"command": command}, "cwd": "/w"}, details)
        self.assertEqual(labels(f"cd sub && RTK_DISABLED=1 rtk rg {SECRET}"), {"family": "read"})
        self.assertEqual(labels("aws logs tail x")["family"], "remote")
        self.assertEqual(labels(f"/usr/bin/{SECRET} --flag", True)["command"], SECRET)
        self.assertEqual(labels("git diff --stat", True)["command"], "git diff")
        self.assertEqual(labels(f"curl https://{SECRET}", True)["command"], "curl")

    def test_long_turn_and_paged_reads(self):
        turn = [capture(call=str(index), code=0, turn_id="t") for index in range(51)]
        self.assertEqual([row["rule"] for row in analyze(turn)], ["long_turn"])
        self.assertEqual(analyze(turn[:50]), [])
        pages = [capture(call=str(offset), code=None, tool_name="Read", tool_response={},
                         tool_input={"file_path": "/f", "offset": offset}) for offset in (1, 100)]
        self.assertEqual(analyze(pages), [])


class ExecTraceTests(unittest.TestCase):
    def test_saved_fixture_matches_native_items_without_printing_source(self):
        trace = str(Path(__file__).parent / "fixtures/shared-exec.jsonl")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(main(["scan", "--exec-trace", trace, "--exec-trace", trace, "--format", "json"]), 0)
        report = json.loads(out.getvalue())
        self.assertEqual((report["transcripts"], report["completed_turns"], report["tool_calls"],
                          report["command_executions"]), (1, 1, 11, 10))
        self.assertIsNone(report["seconds"])
        self.assertEqual(report["uncached_input_tokens"], report["input_tokens"] - report["cached_input_tokens"])
        self.assertEqual({f["rule"]: [e["trace_item"] for e in f["evidence"]] for f in report["findings"]}, {
            "full_read_after_targeted": ["item_10"], "overlapping_inventories": ["item_6"],
            "overlapping_source_results": ["item_12"], "repeated_git_probe": ["item_7"],
            "repeated_source_range": ["item_11"],
        })
        self.assertTrue(all(not f["eligible_for_draft"] and f["cost"]["tokens"] is None for f in report["findings"]))
        self.assertNotIn("retry_backoff", out.getvalue())
        self.assertNotIn("worker.py", out.getvalue())
        self.assertNotIn("/home/benchmark", out.getvalue())

    def test_source_evidence_resets_on_edits_and_possible_writes(self):
        scan = Evidence()

        def read(ident, body="return 1\n"):
            return scan.observe("item.completed", {"id": ident, "type": "command_execution",
                                                   "command": "sed -n '2p' worker.py", "exit_code": 0,
                                                   "aggregated_output": body})

        self.assertEqual(read("item_1"), [])
        self.assertEqual(read("item_2", "return 2\n"), [])
        scan.observe("item.started", {"id": "item_9", "type": "command_execution", "command": "python --version"})
        self.assertEqual(read("item_3", "return 2\n"), ["repeated_source_range"])
        scan.observe("item.started", {"id": "item_4", "type": "file_change"})
        self.assertEqual(read("item_5"), [])
        scan.observe("item.completed", {"id": "item_4", "type": "file_change"})
        self.assertEqual(read("item_6"), [])
        scan.observe("item.completed", {"id": "item_7", "type": "command_execution",
                                        "command": "git diff --output=worker.py", "exit_code": 0})
        self.assertEqual(read("item_8"), [])

    def test_missing_usage_is_not_reported_as_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "incomplete.jsonl"
            path.write_text('{"type":"thread.started","thread_id":"fixture"}\n'
                            '{"type":"turn.completed","usage":{"input_tokens":51,"output_tokens":2}}\n')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["scan", "--exec-trace", str(path), "--format", "json"]), 0)
        report = json.loads(out.getvalue())
        self.assertEqual(report["input_tokens"], 51)
        self.assertIsNone(report["cached_input_tokens"])
        self.assertIsNone(report["uncached_input_tokens"])


class RepositoryTestCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="feedback test '")
        self.home = Path(self.temp.name)
        self.repo = self.home / "repo 'quoted'"
        self.repo.mkdir()
        self.git("init", "-q")
        self.git("remote", "add", "origin", "https://example.test/team/repo.git")

    def tearDown(self):
        self.temp.cleanup()

    def git(self, *args, **kwargs):
        return subprocess.run(["git", "-C", str(self.repo), *args], capture_output=True, text=True, check=True, **kwargs)


class TranscriptWorkflowTests(RepositoryTestCase):
    def test_scan_analyze_propose_share_transcript_evidence(self):
        self.git("remote", "remove", "origin")
        subdir = self.repo / "subdir"
        subdir.mkdir()
        other = self.home / "other"
        subprocess.run(["git", "init", "-q", str(other)], check=True, capture_output=True)
        for day, session, cwd, profile in ((1, "local1", subdir, ".claude"), (2, "local1", self.repo, ".claude"),
                                          (3, "local2", self.repo, ".claude"), (3, "foreign", other, ".claude-work")):
            call = f"{session}-{day}"
            base = {"sessionId": session, "cwd": str(cwd), "timestamp": f"2026-11-{day:02d}T00:00:00Z"}
            rows = [{**base, "type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": call, "name": "Bash", "input": {"command": SECRET}}]}},
                    {**base, "type": "user", "message": {"content": [
                        {"type": "tool_result", "tool_use_id": call, "content": SECRET * 2000}]}}]
            path = self.home / profile / "projects/test" / f"{call}.jsonl"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
            os.utime(path, (1_800_000_000, 1_800_000_000))

        def run(*args, since="2026-11-01T00:00:00Z", status=0, format="json"):
            stdout, stderr = io.StringIO(), io.StringIO()
            with patch.dict(os.environ, {"HOME": str(self.home)}), contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                self.assertEqual(main([*args, "--since", since, "--format", format]), status, stderr.getvalue())
            self.assertNotIn(SECRET, stdout.getvalue())
            return json.loads(stdout.getvalue()) if status == 0 else stderr.getvalue()

        scanned = run("scan")["findings"]
        self.assertEqual(run("analyze"), scanned)
        [account] = [row for row in scanned if row["repository_id"] == "account-wide"]
        [local] = run("analyze", "--repo", str(self.repo))
        [foreign] = run("analyze", "--repo", str(other))
        self.assertEqual((account["incidents"], local["incidents"], foreign["incidents"]), (4, 3, 1))
        advisory = run("propose", "--issue", account["issue_id"])
        self.assertFalse(advisory["eligible_for_draft"])
        self.assertNotIn("patch", advisory)
        self.assertIn("do not produce patches", run("propose", "--issue", account["issue_id"], format="patch", status=1))
        issue = ["propose", "--issue", local["issue_id"]]
        self.assertIn("Pass --repo", run(*issue, status=1))
        self.assertIn("Issue not found", run(*issue, "--repo", str(other), status=1))
        self.assertIn("requires at least three", run(*issue, "--repo", str(self.repo), since="2026-11-02T00:00:00Z", status=1))
        proposal = run(*issue, "--repo", str(self.repo))
        self.assertEqual(proposal["evidence"], local["evidence"])
        self.git("apply", "--check", "-", input=proposal["patch"])
        self.assertFalse((self.repo / "AGENTS.md").exists())
        self.assertFalse((self.home / ".local/state/agent-feedback").exists())


class InstallerTests(RepositoryTestCase):
    def setUp(self):
        super().setUp()
        self.environment = {"HOME": str(self.home), "CODEX_HOME": str(self.home / ".codex"),
                            "CLAUDE_CONFIG_DIR": str(self.home / ".claude")}
        self.paths = [self.home / ".claude/settings.json", self.home / ".codex/hooks.json"]
        self.original = b'{"unrelated":{"keep":true},"hooks":{"PostToolUse":[{"matcher":"Bash","hooks":[{"type":"command","command":"my-existing-hook"}]}]}}\n'
        for path in self.paths:
            path.parent.mkdir()
            path.write_bytes(self.original)
            path.chmod(0o640)

    def do_install(self):
        with patch.dict(os.environ, self.environment), contextlib.redirect_stdout(io.StringIO()):
            install(self.repo, None, ("claude", "codex"), self.home / "state 'quoted'")

    def test_merge_preserves_existing_settings_backups_and_permissions(self):
        self.do_install()
        snapshots = []
        for path in self.paths:
            config = json.loads(path.read_bytes())
            self.assertEqual(config["unrelated"], {"keep": True})
            self.assertNotIn(REPOSITORY, path.read_text())
            self.assertEqual(config["hooks"]["PostToolUse"][0]["hooks"][0]["command"], "my-existing-hook")
            self.assertEqual(config["hooks"]["PostToolUse"][0]["matcher"], "Bash")
            self.assertEqual(config["hooks"]["PostToolUse"][1]["hooks"][0]["timeout"], 10)
            self.assertEqual(config["hooks"]["SessionEnd"][0]["hooks"][0]["timeout"],
                             3 if path.name == "hooks.json" else 10)
            backups = list(path.parent.glob(path.name + ".agent-feedback-backup-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_bytes(), self.original)
            self.assertEqual(backups[0].stat().st_mode & 0o777, 0o600)
            self.assertEqual(path.stat().st_mode & 0o777, 0o640)
            snapshots.append(path.read_bytes())
        self.do_install()
        self.assertEqual([path.read_bytes() for path in self.paths], snapshots)
        self.assertTrue(all(len(list(path.parent.glob(path.name + ".agent-feedback-backup-*"))) == 1 for path in self.paths))

    def test_invalid_second_provider_is_detected_before_replacing_first(self):
        self.paths[1].write_bytes(b'{"hooks": [], "secret": "' + SECRET.encode() + b'"}')
        with self.assertRaises(ValueError):
            self.do_install()
        self.assertEqual(self.paths[0].read_bytes(), self.original)
        self.assertFalse(list(self.paths[0].parent.glob("*.agent-feedback-backup-*")))

    def test_new_configs_are_private_and_need_no_backup(self):
        for path in self.paths:
            path.unlink()
        self.do_install()
        for path in self.paths:
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            self.assertFalse(list(path.parent.glob("*.agent-feedback-backup-*")))

    def test_reject_ambiguous_or_invalid_json_without_writes(self):
        for raw in (b"{", b"[]", b'{"hooks":{},"hooks":{}}', b'{"value": NaN}',
                    b'{"hooks":{"Stop":[{}]}}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                merged(raw, "claude", "command", "marker")

    def test_symlink_refused_and_concurrent_changes_preserved(self):
        link = self.home / "link"
        link.symlink_to(self.paths[0])
        with self.assertRaises(OSError):
            read_config(link)
        before, mode = read_config(self.paths[0])
        self.paths[0].write_text('{"changed":true}')
        with self.assertRaises(ValueError):
            replace_config(self.paths[0], before, b"{}", mode)
        self.assertEqual(json.loads(self.paths[0].read_text()), {"changed": True})

    def test_installed_handler_collects_only_opted_in_worktree(self):
        self.do_install()
        config = json.loads(self.paths[1].read_bytes())
        command = config["hooks"]["PostToolUse"][-1]["hooks"][0]["command"]
        scoped = {"hook_event_name": "PostToolUse", "session_id": "s", "tool_name": "Bash",
                  "cwd": str(self.repo), "tool_response": {"exit_code": 127},
                  "tool_input": {"command": SECRET}}
        nested = self.repo / "nested-repository"
        nested.mkdir()
        subprocess.run(["git", "init", "-q", str(nested)], check=True, capture_output=True)
        for cwd in (str(self.repo), str(self.home), str(nested), None):
            result = subprocess.run(["/bin/sh", "-c", command], input=json.dumps({**scoped, "cwd": cwd}),
                                    text=True, capture_output=True, check=True)
            self.assertEqual((result.stdout, result.stderr), ("", ""))
        store = Store(self.home / "state 'quoted'")
        try:
            rows = list(store.events())
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["repository_id"], fingerprint(REPOSITORY))
        finally:
            store.close()
        self.assertNotIn(SECRET.encode(), (self.home / "state 'quoted'/events.sqlite3").read_bytes())

    def test_installer_module_supports_personal_and_work_profiles(self):
        for suffix in ("", "-work"):
            environment = {**os.environ, "PYTHONPATH": str(PROJECT / "src"),
                           "CLAUDE_CONFIG_DIR": str(self.home / (".claude" + suffix)),
                           "CODEX_HOME": str(self.home / (".codex" + suffix))}
            result = subprocess.run([sys.executable, "-P", "-m", "agent_feedback.install_hooks",
                                     "--repo", str(self.repo)], env=environment, cwd=self.home,
                                    capture_output=True, text=True, check=True)
            self.assertIn("Merged", result.stdout)
            self.assertEqual(result.stderr, "")
            for name in ("CLAUDE_CONFIG_DIR", "CODEX_HOME"):
                self.assertIn(environment[name], result.stdout)

    def test_multiple_opted_in_repositories_keep_separate_handlers(self):
        self.do_install()
        another = self.home / "another"
        another.mkdir()
        subprocess.run(["git", "init", "-q", str(another)], check=True, capture_output=True)
        with patch.dict(os.environ, self.environment), contextlib.redirect_stdout(io.StringIO()):
            install(another, "owner:another", ("codex",), self.home / "state")
        entries = json.loads(self.paths[1].read_text())["hooks"]["SessionStart"]
        self.assertEqual(len(entries), 2)
        self.assertNotEqual(entries[0]["hooks"][0]["statusMessage"], entries[1]["hooks"][0]["statusMessage"])


class ProposalTests(RepositoryTestCase):
    def finding(self):
        return next(row for row in analyze(recurring()) if row["rule"] == "missing_executable")

    def test_draft_patch_preserves_existing_files_applies_and_is_idempotent(self):
        existing = "# Existing policy\n\nKeep approvals."
        (self.repo / "AGENTS.md").write_text(existing)
        result = propose(self.repo, self.finding())
        self.assertFalse(result["validated"])
        self.assertTrue(result["human_review_required"])
        self.assertEqual((self.repo / "AGENTS.md").read_text(), existing)
        self.assertFalse((self.repo / "CLAUDE.md").exists())
        self.assertNotIn(SECRET, result["patch"])
        self.git("apply", "--check", "-", input=result["patch"])
        self.git("apply", "-", input=result["patch"])
        agents = (self.repo / "AGENTS.md").read_text()
        claude = (self.repo / "CLAUDE.md").read_text()
        self.assertTrue(agents.startswith(existing))
        self.assertIn("Recovery guidance", claude)
        self.assertEqual(agents.split("<!-- agent-feedback:", 1)[1], claude.split("<!-- agent-feedback:", 1)[1])
        self.assertEqual(propose(self.repo, self.finding())["patch"], "")
        other_command = [capture(row["session_id"], str(index), command="different-command", provider=row["provider"])
                         for index, row in enumerate(recurring())]
        other_finding = next(row for row in analyze(other_command) if row["rule"] == "missing_executable")
        self.assertNotEqual(other_finding["issue_id"], self.finding()["issue_id"])
        self.assertEqual(propose(self.repo, other_finding)["patch"], "")

    def test_existing_newline_empty_file_and_two_new_files_have_valid_patches(self):
        for content in (None, "", "# Existing\n"):
            with self.subTest(content=content):
                for target in ("AGENTS.md", "CLAUDE.md"):
                    path = self.repo / target
                    path.unlink(missing_ok=True)
                    if content is not None:
                        path.write_text(content)
                result = propose(self.repo, self.finding())
                self.git("apply", "--check", "-", input=result["patch"])

    def test_targets_and_frequency_gate_fail_closed(self):
        target = self.home / "outside"
        target.write_text("untouched")
        (self.repo / "AGENTS.md").symlink_to(target)
        with self.assertRaises(OSError):
            propose(self.repo, self.finding())
        with self.assertRaises(ProposalError):
            propose(self.repo, analyze([capture()])[0])
        self.assertEqual(target.read_text(), "untouched")

    def test_altered_marker_is_not_overwritten(self):
        finding = self.finding()
        (self.repo / "AGENTS.md").write_text(f"<!-- agent-feedback:{finding['issue_id']} -->\nEdited by user\n")
        with self.assertRaises(ProposalError):
            propose(self.repo, finding)

    def test_cli_analysis_and_proposal_use_only_fresh_repository_scoped_evidence(self):
        state = self.home / "state"
        store = Store(state)
        try:
            for row in recurring():
                store.append(row)
            store.append({**capture("foreign"), "repository_id": fingerprint("another-repo")})
        finally:
            store.close()
        base = ["--state-dir", str(state)]
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(main(base + ["analyze", "--hooks", "--repo", str(self.repo), "--format", "json"]), 0)
        findings = json.loads(stdout.getvalue())
        self.assertTrue(all(row["incidents"] == 6 for row in findings))
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(main(base + ["propose", "--hooks", "--repo", str(self.repo), "--issue", findings[0]["issue_id"], "--format", "json"]), 0)
        proposal = json.loads(stdout.getvalue())
        self.assertEqual(proposal["status"], "draft")
        self.git("apply", "--check", "-", input=proposal["patch"])
        self.assertFalse((self.repo / "AGENTS.md").exists())

    def test_repository_helpers_do_not_use_basename_identity(self):
        self.assertEqual(root(self.repo), self.repo.resolve())
        self.assertEqual(identity(self.repo), REPOSITORY)

    def test_repository_discovery_ignores_inherited_git_environment(self):
        with patch.dict(os.environ, {"GIT_DIR": "/nonexistent", "GIT_WORK_TREE": "/nonexistent"}):
            self.assertEqual(root(self.repo), self.repo.resolve())
            self.assertEqual(identity(self.repo), REPOSITORY)


if __name__ == "__main__":
    unittest.main()
