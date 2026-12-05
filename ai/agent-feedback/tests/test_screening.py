import contextlib
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from agent_feedback.cli import main
from agent_feedback import diagnosis, scan, screening
from agent_feedback.hooks import normalize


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
            with patch("agent_feedback.scan.events", wraps=scan.events) as events:
                screen = run(home, "scan", *base, "--format", "compact")
                events.assert_called_once()
            scoped = json.loads(run(home, "analyze", "--repo", str(a), *base, "--format", "json"))
            scoped_compact = run(home, "analyze", "--repo", str(a), *base, "--format", "compact")
            scoped_color = run(home, "analyze", "--repo", str(a), *base, "--format", "compact", "--color", "always")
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
        self.assertIn("window: from 2026-11-30T00:00:00+00:00 (no fixed end)", screen)
        self.assertIn("files 5/6 admitted/discovered; sessions 4 recognized, 3 contributing, 2 with findings",
                      " ".join(screen.split()))
        self.assertIn("invalid records: 1", screen)
        self.assertIn("103 recorded reply tokens (1 measured replies)", screen)
        self.assertIn("Rate denominator: 54 account-wide tool calls.", screen)
        self.assertIn("Rate denominator: 53 repository tool calls.", scoped_compact)
        self.assertIn("\x1b[31mMissing executable [suspected cause]", scoped_color)
        self.assertEqual(re.sub(r"\x1b\[[0-9;]+m", "", scoped_color), scoped_compact)
        self.assertIn("53 eligible calls; sessions: 2 contributing, 1 with findings", scoped_compact)
        self.assertNotIn(repo_b[:12], scoped_compact)
        self.assertNotIn(session, screen + scoped_compact)
        self.assertNotIn(PRIVATE, screen + scoped_compact)
        for (repo, _), finding in by_rule.items():
            self.assertEqual(screen.count(finding["issue_id"]), int(repo != "account-wide"))
            self.assertNotIn("example", json.dumps(finding["suggestions"]))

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
            compact = run(home, "scan", "--exec-trace", str(trace), "--format", "compact")
        [finding] = report["findings"]
        self.assertNotIn("coverage", report)
        self.assertEqual(finding["output_threshold"], {"value": 20_000, "unit": "UTF-8 bytes"})
        self.assertEqual([row["trace_item"] for row in finding["evidence"]], ["item_2"])
        self.assertEqual(finding["rate_denominator"], {"scope": "saved-export", "tool_calls": 2})
        self.assertIsNone(report["tokens"])
        self.assertIn("Native transcript coverage is unknown", compact)
        self.assertIn("recorded tokens: unknown", compact)
        self.assertIn("20,000 UTF-8 bytes", compact)
        self.assertIn("Rate denominator: 2 saved-export tool calls", compact)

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

    def test_compact_empty_and_unavailable_coverage(self):
        with tempfile.TemporaryDirectory() as folder:
            home = Path(folder)
            empty = run(home, "scan", "--format", "compact")
            subprocess.run(["git", "init", "-q", str(home)], check=True)
            scoped = run(home, "analyze", "--repo", str(home), "--format", "compact")
            hooks = run(home, "--state-dir", str(home / "state"), "analyze", "--hooks",
                        "--repo", str(home), "--repository", "fixture", "--format", "compact")
        for report in (empty, scoped, hooks):
            self.assertIn("No supported findings.", report)
        self.assertIn("Rate denominator: 0 account-wide tool calls.", empty)
        self.assertIn("Rate denominator: 0 repository tool calls.", scoped)
        self.assertIn("coverage, eligible calls and recorded reply usage are unknown", " ".join(hooks.split()))
        self.assertNotIn("Rate denominator", hooks)


def multi_repository_fixture():
    events, labels = [], {}
    for index in range(9):
        for call in range(51 if index == 0 else 12):
            provider = "codex" if index % 2 else "claude"
            name = f"origin:https://example.invalid/repo-{index}"
            payload = {"hook_event_name": "PostToolUse", "session_id": f"session-{index}",
                       "tool_use_id": f"call-{call}", "tool_name": "Bash" if call % 2 else "Read"}
            if index == 0:
                payload["turn_id"] = "one-turn"
            event = normalize(json.dumps(payload).encode(), provider, name, "fixture")
            event["tool"]["output_bytes"] = 20_001
            if index == 0:
                event["tool"].update(tokens=10, seconds=0.5)
            events.append(event)
            labels[event["repository_id"]] = name
    findings = diagnosis.analyze(events, account=True, output_unit="Unicode code points", group_examples=True)
    denominator = {"scope": "account-wide", "tool_calls": 147}
    for row in findings:
        row["rate_denominator"] = denominator
    stats = {"tool_calls": 147, "tokens": 510, "measured_replies": 51, "seconds": 25.5, "coverage": {
        "discovered_files": 10, "admitted_files": 9, "recognized_sessions": 9, "contributing_sessions": 9,
        "sessions_with_findings": 9, "files_before_cutoff": 1, "calls_without_turn": 96,
        "normalization_gaps": {}, "unlinked_finding_sessions": 0,
        "repositories": {repo: {"eligible_calls": 51 if index == 0 else 12, "contributing_sessions": 1,
                                "sessions_with_findings": 1} for index, repo in enumerate(labels)},
    }}
    return findings, stats, labels, denominator


class CompactComparisonTests(unittest.TestCase):
    def test_same_analysis_compactness_and_decision_fields(self):
        findings, stats, labels, denominator = multi_repository_fixture()
        detailed = diagnosis.markdown(findings, stats["tokens"], transcript=True)
        compact = screening.compact(findings, stats, labels, since=CUTOFF, denominator=denominator)
        self.assertLessEqual(len(compact.encode()), 0.30 * len(detailed.encode()))
        self.assertLess(len(compact.splitlines()), len(detailed.splitlines()))
        self.assertEqual(compact.count(": private ref "), 19)
        self.assertEqual(compact.count("Rate denominator:"), 1)
        self.assertNotIn("## Suggested fixes", compact)
        self.assertNotIn("Evidence:", compact)
        self.assertIn("files 9/10 admitted/discovered; sessions 9 recognized, 9 contributing, 9 with findings",
                      " ".join(compact.split()))
        self.assertIn("147 account-wide tool calls", compact)
        self.assertIn("files before cutoff: 1; calls without turn: 96", compact)

        first = digest("origin:https://example.invalid/repo-0")
        long_id = "ISSUE-" + digest(f"{first}:long_turn:None")[:16]
        oversized = "ISSUE-" + digest(f"{first}:oversized_output:None")[:16]
        rollup = "ISSUE-" + digest("account-wide:oversized_output:None")[:16]
        self.assertIn(f"Long turn [observation] {long_id}", compact)
        self.assertIn("51 flagged calls turns: 1 sessions: 1 tokens: 510 step s: 25.5 346.9/1k",
                      " ".join(compact.split()))
        legacy = detailed.split(f"## {long_id}:", 1)[1].split("Evidence:", 1)[0]
        for fragment in ("Flagged calls: 51", "affected sessions: 1", "identified affected turns: 1",
                         "510 associated reply tokens", "346.9 flagged calls per 1k account-wide"):
            self.assertIn(fragment, legacy)
        self.assertGreater(len([line for line in legacy.splitlines() if line.strip()]), 1)
        self.assertIn(f"Oversized output [suspected waste] {oversized}", compact)
        self.assertNotIn(rollup, compact)
        session_prefix = digest("session-0")[:12]
        for call, label, count in ((0, "Read", 26), (1, "Bash", 25)):
            event_prefix = digest("PostToolUse:" + digest(f"call-{call}"))[:12]
            self.assertIn(f"{label} calls ({count}): private ref claude/{session_prefix}/{event_prefix}", compact)
        self.assertNotIn(digest("session-0"), compact)
        quiet_repo = digest("origin:https://example.invalid/repo-1")
        unknown_id = "ISSUE-" + digest(f"{quiet_repo}:oversized_output:None")[:16]
        self.assertIn(f"{unknown_id} (12 events without turn identity)", compact)
        self.assertIn("12 flagged results turns: unknown sessions: 1 tokens: unknown step s: unknown",
                      " ".join(compact.split()))
        legacy_unknown = detailed.split(f"## {unknown_id}:", 1)[1].split("Evidence:", 1)[0]
        for fragment in ("Flagged results: 12", "identified affected turns: unknown",
                         "associated usage unknown; tool-step time unknown"):
            self.assertIn(fragment, legacy_unknown)

    def test_width_styles_and_safe_display_keep_evidence_intact(self):
        findings, stats, labels, denominator = multi_repository_fixture()
        repo = next(iter(labels))
        # A quiet repo with the same display name and digest prefix still has its own identity.
        quiet = repo[:12] + "0" * 52
        labels[repo] = labels[quiet] = "origin:ssh://private.example/界é\x1b[2J\n\u202e" + "界" * 90 + ".git"
        labels["f" * 64] = "path:/private/quiet-二"
        repos = stats["coverage"]["repositories"]
        for ident in (quiet, "f" * 64):
            repos[ident] = dict(eligible_calls=2, contributing_sessions=1, sessions_with_findings=0)
        for rule, classification in (("missing_executable", "suspected_cause"),
                                     ("collection_gap", "unverifiable_outcome")):
            findings.append(dict(findings[0], issue_id="ISSUE-" + digest(rule)[:16],
                                 rule=rule, classification=classification, suggestions=[]))
        group = findings[0]["suggestions"][0]
        group["group"] = "café\r\x9b31m\x07\u202e"
        group["example"]["trace_item"] = "item_" + "x" * 65
        ref = f"{group['example']['provider']}/{group['example']['session_id'][:12]}/{group['example']['trace_item']}"
        def render(width, color=False):
            return screening.compact(findings, stats, labels, since=CUTOFF, denominator=denominator,
                                     color=color, width=width)
        for width in (50, 132):
            with self.subTest(width=width):
                plain, styled = render(width), render(width, color=True)
                self.assertEqual(re.sub(r"\x1b\[[0-9;]+m", "", styled), plain)
                for code in ("1;36", "34", "33", "31", "1", "2"):
                    self.assertIn(f"\x1b[{code}m", styled)
                for signal in ("[observation]", "[suspected waste]", "[suspected cause]", "[unverifiable outcome]"):
                    self.assertIn(signal, plain)
                self.assertIn("界é", plain)
                self.assertIn(r"café\r\x9b31m\x07\u202e", plain)
                self.assertNotRegex(plain, r"[\x00-\x09\x0b-\x1f\x7f-\x9f\u202e]")
                self.assertNotIn("private.example", plain)
                self.assertEqual(plain.count("## Repositories without supported findings"), 1)
                for value in (repo, quiet, "quiet-二", ref, "session buckets: 1"):
                    self.assertIn(value, plain)
                for line in plain.splitlines():
                    if screening.cells(line) > width:
                        self.assertTrue(any(token in line for token in (repo, quiet, ref)), line)
        self.assertLess(len(render(132).splitlines()), len(render(50).splitlines()))


class TerminalTests(unittest.TestCase):
    def test_cli_color_policy_and_other_formats(self):
        class Terminal(io.StringIO):
            def isatty(self):
                return True

            def fileno(self):
                return 42

        import curses
        with tempfile.TemporaryDirectory() as folder:
            def output(mode=None, *, env=None, tty=True, fmt="compact", columns=100, colors=8, unsupported=False):
                stream = Terminal() if tty else io.StringIO()
                args = ("scan", "--format", fmt, *(("--color", mode) if mode else ()))
                with (patch.dict(os.environ, {"HOME": folder, **(env or {})}, clear=True),
                      patch("curses.setupterm", side_effect=curses.error if unsupported else None) as setup,
                      patch("curses.tigetnum", return_value=colors),
                      patch("os.get_terminal_size", return_value=os.terminal_size((columns, 24))),
                      contextlib.redirect_stdout(stream)):
                    self.assertEqual(main(args), 0)
                return stream.getvalue(), setup.call_count

            xterm = {"TERM": "xterm-256color"}
            plain, probes = output("never", env=xterm)
            self.assertEqual(probes, 0)
            self.assertNotIn("\x1b", plain)
            auto, probes = output(env=xterm)
            self.assertEqual(probes, 1)
            self.assertEqual(re.sub(r"\x1b\[[0-9;]+m", "", auto), plain)
            self.assertEqual(output("auto", env=dict(xterm, NO_COLOR=""))[0], auto)
            self.assertEqual(output("auto", env=dict(xterm, NO_COLOR="1"))[0], plain)
            self.assertEqual(output("always", env=dict(xterm, NO_COLOR="1"), tty=False), (auto, 0))
            self.assertEqual(output("never", env=dict(xterm, NO_COLOR="1"), tty=False), (plain, 0))
            self.assertEqual(output(env=xterm, tty=False), (plain, 0))
            self.assertEqual(output(env={"TERM": "dumb"}), (plain, 0))
            self.assertEqual(output(), (plain, 0))
            self.assertEqual(output(env={"TERM": "test-unsupported"}, unsupported=True), (plain, 1))
            self.assertEqual(output(env={"TERM": "vt100"}, colors=-1), (plain, 1))
            for fmt in ("markdown", "json"):
                self.assertEqual(output("always", env=xterm, fmt=fmt), output("never", env=xterm, fmt=fmt))
                self.assertNotIn("\x1b", output("always", env=xterm, fmt=fmt)[0])
            self.assertGreater(len(output("never", columns=45)[0].splitlines()), len(plain.splitlines()))
