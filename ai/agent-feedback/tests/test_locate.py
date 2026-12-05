from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from agent_feedback import scan
from agent_feedback.cli import main


SESSION = "12345678-1234-4321-9876-123456789abc"
CALL = "fixture-call"
START = "2026-11-29T12:30:00.123Z"
END = "2026-11-29T12:30:01.456Z"
PRIVATE = "private_fixture_never_print"


def digest(value):
    return sha256(value.encode()).hexdigest()


def event_id(call=CALL, failure=False):
    hook = "PostToolUseFailure" if failure else "PostToolUse"
    return digest(f"{hook}:{digest(call)}")


def ref(provider="codex", *, event=None):
    return f"{provider}/{digest(SESSION)[:12]}/{event or event_id()[:12]}"


def codex(kind, at, **fields):
    return {"type": "response_item", "timestamp": at, "payload": {"type": kind, **fields}}


class LocateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.path = self.home / ".codex-work" / "archived_sessions" / f"rollout-fixture-{SESSION}.jsonl"
        self.rows = [
            {"type": "session_meta", "payload": {"id": SESSION}},
            {"type": "event_msg", "payload": {"type": "user_message", "message": PRIVATE + "é"}},
            codex("function_call", START, call_id=CALL, name="exec_command",
                  arguments=json.dumps({"cmd": f"rg {PRIVATE}"})),
            codex("function_call_output", END, call_id=CALL, output=f"Exit code: 7\nOutput:\n{PRIVATE}é"),
        ]

    def write(self, path=None, rows=None):
        path = path or self.path
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = [(x if isinstance(x, bytes) else json.dumps(x, ensure_ascii=False).encode()) + b"\r\n"
                 for x in (self.rows if rows is None else rows)]
        path.write_bytes(b"".join(lines))
        return lines

    def run_locate(self, reference=None, path=None, *, error=None):
        args = ["locate", reference or ref()]
        if path is not None:
            args += ["--transcript", str(path)]
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, HOME=str(self.home)), redirect_stdout(stdout), redirect_stderr(stderr):
            status = main(args)
        self.assertNotIn(PRIVATE, stdout.getvalue() + stderr.getvalue())
        self.assertFalse((self.home / ".local/state/agent-feedback").exists())
        if error is not None:
            self.assertEqual(status, 1, stdout.getvalue())
            self.assertIn(error, stderr.getvalue())
            self.assertEqual(stdout.getvalue(), "")
            return
        self.assertEqual(status, 0, stderr.getvalue())
        self.assertEqual(stderr.getvalue(), "")
        return json.loads(stdout.getvalue())

    def test_codex_join_exact_positions_status_privacy_and_one_open(self):
        lines = self.write()
        self.write(self.path.with_name("rollout-other-87654321-1234-4321-9876-123456789abc.jsonl"), [b"unread"])
        self.write(self.home / ".claude/projects/other" / f"{SESSION}.jsonl", [b"unread"])
        self.write(self.home / "custom" / self.path.name, [b"unread"])
        with patch("agent_feedback.locate.os.open", wraps=os.open) as opened, \
                patch("agent_feedback.scan.events", side_effect=AssertionError("must not scan findings")):
            located = self.run_locate()
        self.assertEqual([args[0] for args, _ in opened.call_args_list], [self.path])
        self.assertEqual(located["lookup"], {"filenames_examined": 2, "transcript_files_read": 1,
                                            "transcript_bytes_read": sum(map(len, lines))})
        self.assertEqual((located["session_id"], located["event_id"], located["transcript"]),
                         (SESSION, event_id(), str(self.path)))
        self.assertEqual(located["call"], {"line": 3, "byte_offset": len(lines[0] + lines[1]),
                                          "timestamp": START, "kind": "function_call"})
        self.assertEqual(located["result"], {"line": 4, "byte_offset": len(lines[0] + lines[1] + lines[2]),
                                            "timestamp": END, "kind": "function_call_output"})
        self.assertEqual(located["tool"], {"name": "exec_command", "family": "read"})
        self.assertEqual(located["result_length"], {"value": 22 + len(PRIVATE), "unit": "Unicode code points"})
        self.assertEqual(located["terminal"], {"outcome": "failure", "exit_code": 7})
        self.assertIsNone(located["repository_id"])
        self.assertIsNone(located["repository_verified"])

    def test_locates_reference_emitted_by_screening(self):
        self.rows[-1]["payload"].update(output="é" * 20_001, usage=None)
        self.write()
        compact, detailed = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, HOME=str(self.home)):
            for format_, output in (("compact", compact), ("json", detailed)):
                with redirect_stdout(output):
                    self.assertEqual(main(["scan", "--format", format_]), 0)
        self.assertIn(ref(), compact.getvalue())
        evidence = json.loads(detailed.getvalue())["findings"][0]["evidence"][0]
        self.assertEqual(self.run_locate(json.dumps(evidence)), self.run_locate())

    def test_claude_blocks_and_full_reference_repository_attribution(self):
        repo = self.home / "repo"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "remote", "add", "origin", "https://example.invalid/fixture"], check=True)
        path = self.home / ".claude/projects/fixture" / f"{SESSION}.jsonl"
        rows = [
            {"type": "assistant", "sessionId": SESSION, "cwd": str(repo), "timestamp": START, "message": {"content": [
                {"type": "text", "text": PRIVATE},
                {"type": "tool_use", "id": CALL, "name": "Read", "input": {"file_path": PRIVATE}},
                {"type": "tool_use", "id": "different", "name": "Read", "input": {}},
            ]}},
            {"type": "user", "sessionId": SESSION, "timestamp": END, "message": {"content": [
                {"type": "tool_result", "tool_use_id": "different", "content": PRIVATE},
                {"type": "tool_result", "tool_use_id": CALL, "is_error": True, "content": [
                    {"type": "text", "text": "é𝄞"}, {"type": "image", "source": PRIVATE}, {"type": "text", "text": "🙂"},
                ]},
            ]}},
        ]
        lines = self.write(path, rows)
        full = {"installation_id": "local-scan", "provider": "claude", "session_id": digest(SESSION),
                "event_id": event_id(failure=True), "repository_id": digest("origin:https://example.invalid/fixture")}
        located = self.run_locate(json.dumps(full))
        self.assertEqual(located["call"], {"line": 1, "byte_offset": 0, "timestamp": START, "block_index": 1})
        self.assertEqual(located["result"], {"line": 2, "byte_offset": len(lines[0]), "timestamp": END, "block_index": 1})
        self.assertEqual(located["event_id"], full["event_id"])
        self.assertEqual(located["repository_id"], full["repository_id"])
        self.assertTrue(located["repository_verified"])
        self.assertEqual(located["result_length"], {"value": 3, "unit": "Unicode code points"})
        self.assertEqual(located["terminal"], {"outcome": "failure", "exit_code": None})
        self.run_locate(json.dumps({**full, "repository_id": "0" * 64}), error="repository attribution")
        rows[1]["message"]["content"][1]["is_error"] = False
        self.write(path, rows)
        self.assertEqual(self.run_locate(ref("claude"))["terminal"], {"outcome": "success", "exit_code": None})
        del rows[1]["message"]["content"][1]["is_error"]
        self.write(path, rows)
        self.assertEqual(self.run_locate(ref("claude"))["terminal"], {"outcome": "unknown", "exit_code": None})

    def test_explicit_codex_custom_blocks_and_unavailable_metadata(self):
        path = self.home / "renamed.jsonl"
        rows = self.rows[:2] + [
            codex("custom_tool_call", None, call_id=CALL, name="exec", input=PRIVATE),
            codex("custom_tool_call_output", "invalid", call_id=CALL,
                  output=[{"type": "text", "text": "é🙂"}, {"type": "text", "text": "abc"}]),
        ]
        self.write(path, rows)
        self.run_locate(error="No matching transcript filename")
        with patch("agent_feedback.scan.transcripts", side_effect=AssertionError("explicit path must not glob")):
            located = self.run_locate(path=path)
        self.assertEqual(located["result_length"], {"value": 5, "unit": "Unicode code points"})
        self.assertEqual(located["tool"], {"name": "exec", "family": None})
        self.assertEqual(located["terminal"], {"outcome": "unknown", "exit_code": None})
        self.assertIsNone(located["call"]["timestamp"])
        self.assertIsNone(located["result"]["timestamp"])
        self.assertEqual(located["lookup"]["filenames_examined"], 0)
        del rows[-1]["payload"]["output"]
        self.write(path, rows)
        self.assertIsNone(self.run_locate(path=path)["result_length"])

    def test_ambiguous_filenames_fail_before_read_explicit_path_disambiguates(self):
        self.write()
        self.write(self.path.with_name(f"rollout-second-{SESSION}.jsonl"), [b"unread"])
        with patch("agent_feedback.locate.os.open", side_effect=AssertionError("ambiguous filenames must not open")):
            self.run_locate(error="Ambiguous session prefix")
        self.run_locate(path=self.path)

    def test_ambiguous_events_duplicates_and_missing_pair(self):
        prefix = event_id()[:1]
        other = next(f"call-{i}" for i in range(100) if event_id(f"call-{i}").startswith(prefix))
        self.write(rows=self.rows + [
            codex("function_call", START, call_id=other, name="shell"),
            codex("function_call_output", END, call_id=other, output="ok"),
        ])
        self.run_locate(ref(event=prefix), error="Ambiguous event prefix")
        self.run_locate(ref(event=event_id()))
        for rows in (self.rows + [self.rows[-1]], self.rows[:3] + self.rows[2:]):
            with self.subTest(rows=len(rows)):
                self.write(rows=rows)
                self.run_locate(error="duplicate native")
        for rows in (self.rows[:-1], self.rows[:2] + self.rows[-1:],
                     self.rows[:2] + self.rows[:1:-1]):
            with self.subTest(rows=rows):
                self.write(rows=rows)
                self.run_locate(error="missing an ordered")
        self.write()
        self.run_locate(ref(event="0" * 64), error="event was not found")

    def test_rejects_missing_identity_wrong_identity_malformed_and_unsupported(self):
        for rows, message in [
            (self.rows[1:], "session metadata is unavailable"),
            ([{"type": "session_meta", "payload": {"id": "different"}}] + self.rows[1:], "does not match"),
            (self.rows + [{"type": "session_meta", "payload": {"id": "different"}}], "multiple native session"),
            (self.rows + [b"{broken"], "Malformed transcript JSONL at line 5"),
            (self.rows + [b"\xff"], "Malformed transcript JSONL at line 5"),
            (self.rows + [b'{"duplicated": 1, "duplicated": 2}'], "Malformed transcript"),
            ([{"type": "thread.started", "thread_id": SESSION}], "Unsupported codex transcript"),
            (self.rows[:-1] + [codex("custom_tool_call_output", END, call_id=CALL)], "record types do not match"),
        ]:
            with self.subTest(message=message):
                self.write(rows=rows)
                self.run_locate(error=message)
        self.run_locate(path=self.home / "missing.jsonl", error="file is missing")
        directory = self.home / "directory.jsonl"
        directory.mkdir()
        self.run_locate(path=directory, error="Unsupported transcript format")
        self.run_locate(json.dumps({"installation_id": "hooks"}), error="Unsupported evidence source")
        self.run_locate("codex/not-a-hash/e", error="Expected provider/session/event")

    def test_rejects_appends_replacement_and_oversized_file(self):
        for replace in (False, True):
            with self.subTest(replace=replace):
                self.write()

                def mutate(_):
                    if replace:
                        copy = self.path.with_suffix(".new")
                        copy.write_bytes(self.path.read_bytes())
                        copy.replace(self.path)
                    else:
                        with self.path.open("ab") as stream:
                            stream.write(b"\n")
                    return "path:unknown"

                with patch.object(scan, "repository", side_effect=mutate):
                    self.run_locate(error="changed during lookup")
        with patch("agent_feedback.locate.MAX_TRANSCRIPT_BYTES", 2), \
                patch("agent_feedback.scan.codex", side_effect=AssertionError("oversized file must not be parsed")):
            self.run_locate(error="exceeds the locator read limit")

    def test_codex_terminal_ignores_stdout_and_preserves_success(self):
        for output, status in [("Output:\nExit code: 9", ("unknown", None)),
                               ('{"metadata":{"exit_code":0}}', ("success", 0))]:
            self.rows[-1]["payload"]["output"] = output
            self.write()
            self.assertEqual(self.run_locate()["terminal"], dict(zip(("outcome", "exit_code"), status)))


if __name__ == "__main__":
    unittest.main()
