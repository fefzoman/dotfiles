#!/usr/bin/env python3
"""Regression tests for exact inner-session accounting."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).with_name("token-profiler")
LOADER = importlib.machinery.SourceFileLoader("token_profiler", str(SCRIPT))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
assert SPEC is not None
token_profiler = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = token_profiler
LOADER.exec_module(token_profiler)


def usage(input_tokens: int, cached: int, output: int, reasoning: int) -> dict[str, int]:
    return {
        "input_tokens": input_tokens,
        "cached_input_tokens": cached,
        "output_tokens": output,
        "reasoning_output_tokens": reasoning,
        "total_tokens": input_tokens + output,
    }


class InnerSessionTest(unittest.TestCase):
    def analyze(self, records: list[dict[str, object]]):
        with tempfile.TemporaryDirectory() as directory:
            rollout = Path(directory) / "rollout-test-session.jsonl"
            rollout.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            return token_profiler.analyze_session(rollout)

    def test_codex_reasoning_stays_in_context_until_next_user_message(self) -> None:
        def call(response_id: str, minute: int, reasoning: int) -> dict[str, object]:
            return {
                "timestamp": f"2026-09-20T10:{minute:02d}:00Z",
                "type": "token_usage_record",
                "payload": {"response_id": response_id, "usage": usage(500, 400, 60, reasoning)},
            }

        user = {
            "timestamp": "2026-09-20T10:03:00Z",
            "type": "response_item",
            "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "Next task"}]},
        }
        report = self.analyze([call("one", 1, 40), call("two", 2, 0), user, call("three", 4, 0)])

        self.assertEqual(report.observed_payload["Reasoning/thinking"], 40)
        self.assertEqual(report.calls[1].attributed["Reasoning/thinking"], 40)
        self.assertNotIn("Reasoning/thinking", report.calls[2].attributed)

    def test_latest_window_resets_after_gap_over_30_minutes(self) -> None:
        records = [
            {
                "timestamp": "2026-09-20T10:00:00Z",
                "type": "session_meta",
                "payload": {"id": "test-session", "cwd": "/tmp/project"},
            },
            {
                "timestamp": "2026-09-20T10:05:00Z",
                "type": "token_usage_record",
                "payload": {
                    "response_id": "one",
                    "usage": usage(100, 80, 10, 2),
                    "thread_token_usage": usage(100, 80, 10, 2),
                },
            },
            {
                "timestamp": "2026-09-20T10:20:00Z",
                "type": "event_msg",
                "payload": {"type": "agent_message", "message": "first window"},
            },
            {
                "timestamp": "2026-09-20T11:00:00Z",
                "type": "event_msg",
                "payload": {"type": "agent_message", "message": "second window"},
            },
            {
                "timestamp": "2026-09-20T11:01:00Z",
                "type": "token_usage_record",
                "payload": {
                    "response_id": "two",
                    "usage": usage(200, 150, 20, 3),
                    "thread_token_usage": usage(300, 230, 30, 5),
                },
            },
            {
                "timestamp": "2026-09-20T11:15:00Z",
                "type": "token_usage_record",
                "payload": {
                    "response_id": "three",
                    "usage": usage(300, 250, 30, 4),
                    "thread_token_usage": usage(600, 480, 60, 9),
                },
            },
        ]

        report = self.analyze(records + [{**records[-2], "timestamp": records[-1]["timestamp"]}])

        self.assertEqual(report.total.input_tokens, 600)
        self.assertEqual(report.total.cached_input_tokens, 480)
        self.assertEqual(report.total.output_tokens, 60)
        self.assertEqual(report.total.reasoning_output_tokens, 9)
        self.assertEqual(report.model_calls, 3)
        self.assertEqual(report.inner_started_at, "2026-09-20T11:00:00Z")
        self.assertEqual(report.inner_ended_at, "2026-09-20T11:15:00Z")
        self.assertEqual(token_profiler.duration_seconds(report.inner_started_at, report.inner_ended_at), 900)
        self.assertEqual(report.inner_usage.input_tokens, 500)
        self.assertEqual(report.inner_usage.cached_input_tokens, 400)
        self.assertEqual(report.inner_usage.output_tokens, 50)
        self.assertEqual(report.inner_usage.reasoning_output_tokens, 7)
        self.assertEqual(report.inner_model_calls, 2)

    def test_gap_of_exactly_30_minutes_stays_in_current_window(self) -> None:
        report = self.analyze(
            [
                {
                    "timestamp": "2026-09-20T10:00:00Z",
                    "type": "session_meta",
                    "payload": {"id": "test-session"},
                },
                {
                    "timestamp": "2026-09-20T10:30:00Z",
                    "type": "token_usage_record",
                    "payload": {
                        "response_id": "one",
                        "usage": usage(100, 80, 10, 2),
                    },
                },
            ]
        )

        self.assertEqual(report.inner_started_at, "2026-09-20T10:00:00Z")
        self.assertEqual(report.inner_model_calls, 1)
        self.assertEqual(report.inner_usage.input_tokens, 100)

    def test_cold_calls_name_setting_changes_and_unexplained_misses(self) -> None:
        def call(at: str, name: str, cached: int) -> dict[str, object]:
            return {"timestamp": at, "type": "token_usage_record",
                    "payload": {"response_id": name, "usage": usage(100, cached, 1, 0)}}

        def context(at: str, model: str, effort: str) -> dict[str, object]:
            return {"timestamp": at, "type": "turn_context", "payload": {"model": model, "effort": effort}}

        report = self.analyze([
            context("2026-09-20T10:00:00Z", "gpt-5.5", "high"),
            call("2026-09-20T10:00:01Z", "one", 90),
            call("2026-09-20T10:01:00Z", "two", 90),
            context("2026-09-20T10:02:00Z", "gpt-5.6-sol", "low"),
            call("2026-09-20T10:02:01Z", "three", 10),
            call("2026-09-20T10:03:00Z", "four", 10),
        ])

        self.assertEqual([c.cold_reason for c in report.calls],
                         ["warm", "warm", "model+effort changed", "unexplained miss"])
        self.assertEqual(token_profiler.cold_causes(report.calls),
                         [("model+effort changed", (1, 90)), ("unexplained miss", (1, 90))])

    def test_cold_calls_distinguish_idle_and_compaction(self) -> None:
        report = self.analyze(
            [
                {
                    "timestamp": "2026-09-20T10:00:00Z",
                    "type": "token_usage_record",
                    "payload": {"response_id": "one", "usage": usage(100, 0, 1, 0)},
                },
                {
                    "timestamp": "2026-09-20T10:31:00Z",
                    "type": "token_usage_record",
                    "payload": {"response_id": "two", "usage": usage(200, 10, 1, 0)},
                },
                {
                    "timestamp": "2026-09-20T10:31:01Z",
                    "type": "compacted",
                    "payload": {"replacement_history": "summary"},
                },
                {
                    "timestamp": "2026-09-20T10:31:05Z",
                    "type": "token_usage_record",
                    "payload": {"response_id": "three", "usage": usage(50, 0, 1, 0)},
                },
            ]
        )

        self.assertEqual(report.calls[0].cold_reason, "session start")
        self.assertEqual(report.calls[1].gap_seconds, 1860)
        self.assertEqual(report.calls[1].cold_reason, "resume after idle")
        self.assertEqual(report.calls[2].gap_seconds, 5)
        self.assertEqual(report.calls[2].cold_reason, "post-compaction")
        windows = token_profiler.model_call_windows(report)
        self.assertEqual([window["calls"] for window in windows], [1, 2])
        self.assertEqual(windows[1]["first_call_input_tokens"], 200)
        self.assertEqual(windows[1]["first_call_fresh_tokens"], 190)
        self.assertEqual(windows[1]["later_fresh_tokens"], 50)
        self.assertEqual(windows[1]["later_call_average_fresh_tokens"], 50)
        self.assertEqual(windows[1]["first_call_share"], 0.7917)


class RequestComparisonTest(unittest.TestCase):
    def compare(self, before, after):
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / name for name in ("before.json", "after.json")]
            for path, value in zip(paths, (before, after)):
                path.write_text(json.dumps(value))
            return token_profiler.compare_requests(*paths)

    def test_append_keeps_logical_prefix_without_printing_secrets(self):
        before = {"model": "test", "instructions": "secret", "input": [{"content": "private"}]}
        after = {**before, "input": before["input"] + [{"content": "new"}]}
        result = self.compare(before, after)
        self.assertEqual(result["changed_fields"], [])
        self.assertEqual(result["common_input_prefix"], 1)
        self.assertEqual(result["after_input_length"], 2)
        self.assertNotEqual(result["before_request_sha256"], result["after_request_sha256"])
        self.assertNotIn("secret", json.dumps(result))
        self.assertNotIn("private", json.dumps(result))

    def test_configuration_and_prefix_changes_for_both_providers(self):
        for key in ("input", "messages"):
            with self.subTest(key=key):
                before = {key: [1, 2], "tools": [], "prompt_cache_key": "secret", "system": None}
                after = {key: [1, 3], "tools": [{}], "prompt_cache_key": "changed", "extra": 1}
                result = self.compare(before, after)
                self.assertEqual(result["common_input_prefix"], 1)
                self.assertEqual(result["changed_fields"], ["system", "tools", "prompt_cache_key"])
                self.assertEqual(result["other_fields_changed"], 1)

    def test_incremental_request_is_not_treated_as_full_input(self):
        result = self.compare({"input": "old"}, {"input": "new", "previous_response_id": "id"})
        self.assertTrue(result["incremental_request"])
        self.assertEqual(result["input_unit"], "characters")
        self.assertEqual(result["common_input_prefix"], 0)
        self.assertIn("unavailable", result["routing"])

    def test_object_key_order_is_not_a_logical_change(self):
        result = self.compare({"input": [], "tools": [{"name": "x", "type": "function"}]},
                              {"tools": [{"type": "function", "name": "x"}], "input": []})
        self.assertEqual(result["changed_fields"], [])
        self.assertEqual(result["before_request_sha256"], result["after_request_sha256"])

    def test_invalid_formats_are_rejected(self):
        for before, after in (([], {}), ({}, {}), ({"input": None}, {"input": []}),
                              ({"input": []}, {"messages": []}), ({"input": ""}, {"input": []})):
            with self.subTest(before=before, after=after), self.assertRaises(ValueError):
                self.compare(before, after)

    def test_cli_available_for_all_profiles_and_errors_do_not_echo_content(self):
        import contextlib
        import io
        for profile in ("codex", "claude"):
            args = token_profiler.build_parser().parse_args([profile, "compare-requests", "a", "b"])
            self.assertEqual(args.command, "compare-requests")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            path.write_text("sensitive-invalid-json")
            error = io.StringIO()
            with contextlib.redirect_stderr(error), self.assertRaises(SystemExit) as raised:
                token_profiler.main(["codex", "compare-requests", str(path), str(path)])
            self.assertEqual(raised.exception.code, 2)
            self.assertNotIn("sensitive", error.getvalue())


class CodexProgrammaticToolTest(unittest.TestCase):
    def test_dynamic_tool_lookup_is_resolved_without_executing_script(self) -> None:
        script = (
            'const t = ALL_TOOLS.find(x => /catalog__find_symbol$/.test(x.name));'
            'await tools[t.name]({});'
        )
        self.assertEqual(token_profiler.extract_programmatic_tool_names(script),
                         ["mcp__catalog__find_symbol"])
        self.assertEqual(token_profiler.extract_programmatic_tool_names(
            'const t = ALL_TOOLS.find(x => x.name === "mcp__manual__query_docs");'
            'await tools[t.name]({});'), ["mcp__manual__query_docs"])
        self.assertEqual(token_profiler.extract_programmatic_tool_names(
            'const t = ALL_TOOLS.find(x => /catalog.*symbol/.test(x.name));'
            'await tools[t.name]({});'), ["unresolved_tool"])
        self.assertEqual(token_profiler.extract_programmatic_tool_names(
            'await tools[load("tool")]({});'), ["unresolved_tool"])

    def test_file_arguments_exclude_tail_counts(self) -> None:
        self.assertEqual(token_profiler.extract_files_from_command(
            "rtk proxy tail -n 6 /tmp/build.log"), ["/tmp/build.log"])
        self.assertEqual(token_profiler.extract_files_from_command(
            "rtk cat 'Phase 3.md' requirements.txt"), ["Phase 3.md", "requirements.txt"])

    def test_tool_outliers_include_arguments_and_duplicate_occurrence(self) -> None:
        report = token_profiler.SessionReport(Path("rollout.jsonl"))
        arguments = '{"query":"same query"}'
        token_profiler.record_tool_result(
            report, ["web__run"], 2501, "2026-09-20T10:00:00Z", arguments
        )
        token_profiler.record_tool_result(
            report, ["web__run"], 2502, "2026-09-20T10:01:00Z", arguments
        )
        token_profiler.record_tool_result(
            report,
            ["tool_inventory"],
            2101,
            "2026-09-20T10:02:00Z",
            'const matches = ALL_TOOLS.filter(x => /catalog|manual/i.test(x.name));',
        )
        token_profiler.record_tool_result(
            report,
            ["tool_inventory"],
            2102,
            "2026-09-20T10:03:00Z",
            'const hits = ALL_TOOLS.filter(x => /catalog|manual/i.test(x.name));',
        )

        outliers = token_profiler.tool_result_outliers(report)
        self.assertEqual(outliers[0]["arguments"], arguments)
        self.assertTrue(outliers[0]["repeated"])
        inventory = [row for row in outliers if row["tool"] == "tool_inventory"]
        self.assertEqual({row["occurrence"] for row in inventory}, {1, 2})
        self.assertTrue(all(row["repeated"] for row in inventory))

    def test_programmatic_shell_command_and_quoted_file_are_extracted(self) -> None:
        script = (
            'const r = await tools.exec_command({cmd: "sed -n \'1,20p\' \'Phase 3.md\'", '
            'workdir: "/tmp/project"}); text(r.output);'
        )
        command = token_profiler.extract_command(script)

        self.assertEqual(command, "sed -n '1,20p' 'Phase 3.md'")
        self.assertEqual(
            token_profiler.extract_files_from_command(command),
            ["Phase 3.md"],
        )
        self.assertIsNone(
            token_profiler.extract_command(
                'text(await tools.apply_patch("*** Add File: test.py\\n+python"));'
            )
        )

    def test_nested_mcp_tools_are_visible_in_optimization_report(self) -> None:
        records = [
            {
                "timestamp": "2026-09-20T10:00:00Z",
                "type": "response_item",
                "payload": {
                    "type": "custom_tool_call",
                    "call_id": "exec-one",
                    "name": "exec",
                    "input": (
                        "const a = await tools.mcp__catalog__find_symbol({});\n"
                        "const b = await tools.mcp__manual__query_docs({});"
                    ),
                },
            },
            {
                "timestamp": "2026-09-20T10:00:01Z",
                "type": "response_item",
                "payload": {
                    "type": "custom_tool_call_output",
                    "call_id": "exec-one",
                    "output": "Catalog result\nManual result",
                },
            },
        ]

        with tempfile.TemporaryDirectory() as directory:
            rollout = Path(directory) / "rollout-test-session.jsonl"
            rollout.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            report = token_profiler.analyze_session(rollout)

        self.assertEqual(report.tool_payloads["exec batch"],
                         sum(report.tool_payloads.values()))
        self.assertGreater(report.observed_payload["MCP/tool results"], 0)
        self.assertNotIn("Shell command output", report.observed_payload)
        stats = {
            row["name"]: row for row in token_profiler.tool_statistics(report)
        }
        self.assertIn("mcp__catalog__find_symbol", stats)
        self.assertIn("mcp__manual__query_docs", stats)
        self.assertIsNone(stats["mcp__manual__query_docs"]["result_tokens"])
        self.assertNotIn("exec", stats)

    def test_unresolved_call_reports_incomplete_coverage(self) -> None:
        records = [
            {"type": "response_item", "payload": {
                "type": "custom_tool_call", "call_id": "one", "name": "exec",
                "input": 'await tools[load("tool")]({});'}},
            {"type": "response_item", "payload": {
                "type": "custom_tool_call_output", "call_id": "one", "output": "result"}},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rollout-test.jsonl"
            path.write_text("".join(json.dumps(r) + "\n" for r in records))
            report = token_profiler.analyze_session(path)
        self.assertEqual(report.tool_calls["unresolved_tool"], 1)

    def test_mixed_batch_does_not_assign_all_output_to_first_command(self) -> None:
        records = [
            {"type": "response_item", "payload": {
                "type": "custom_tool_call", "call_id": "one", "name": "exec",
                "input": 'await tools.exec_command({cmd:"cat config.txt"});'
                         'await tools.mcp__manual__query_docs({});'}},
            {"type": "response_item", "payload": {
                "type": "custom_tool_call_output", "call_id": "one", "output": "combined result"}},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rollout-test.jsonl"
            path.write_text("".join(json.dumps(r) + "\n" for r in records))
            report = token_profiler.analyze_session(path)
        self.assertEqual(report.file_payloads, {})
        self.assertGreater(report.tool_payloads["exec batch"], 0)

    def test_shell_batch_does_not_assign_all_output_to_one_file(self) -> None:
        report = token_profiler.SessionReport(Path("rollout.jsonl"))
        token_profiler.record_source(report, token_profiler.SourceItem(
            "Shell command output", "batch", 100, "external", "command output", 1,
            command="cat config.txt; echo other"), text="config contents\nother")
        self.assertEqual(report.file_payloads, {})

    def test_payload_lifecycle_and_instruction_sources_survive_compaction(self) -> None:
        records = [
            {
                "timestamp": "2026-09-20T10:00:00Z",
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "developer",
                    "content": [
                        {"type": "input_text", "text": "PONYTAIL MODE ACTIVE — level: full"}
                    ],
                },
            },
            {
                "timestamp": "2026-09-20T10:00:01Z",
                "type": "compacted",
                "payload": {"replacement_history": "short summary"},
            },
            {
                "timestamp": "2026-09-20T10:00:02Z",
                "type": "token_usage_record",
                "payload": {
                    "response_id": "one",
                    "usage": usage(100, 80, 10, 2),
                },
            },
            {
                "timestamp": "2026-09-20T10:00:03Z",
                "type": "response_item",
                "payload": {
                    "type": "message",
                    "role": "user",
                    "content": [{"type": "input_text", "text": "Continue"}],
                },
            },
        ]

        with tempfile.TemporaryDirectory() as directory:
            rollout = Path(directory) / "rollout-test-session.jsonl"
            rollout.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            report = token_profiler.analyze_session(rollout)

        removed = token_profiler.payload_difference(
            report.observed_payload, report.active_payload
        )
        self.assertGreater(report.instruction_payloads["Ponytail"], 0)
        self.assertGreater(removed["AGENTS.md/instructions"], 0)
        self.assertGreater(report.active_payload["Compacted history"], 0)
        self.assertGreater(report.active_payload["Conversation/history"], 0)


class ClaudeSessionTest(unittest.TestCase):
    def test_exact_usage_tools_compaction_and_inner_session(self) -> None:
        records = [
            {
                "timestamp": "2026-09-20T10:00:00Z",
                "type": "user",
                "sessionId": "claude-session",
                "cwd": "/tmp/project",
                "version": "2.1.0",
                "message": {"role": "user", "content": "Fix the parser"},
            },
            {
                "timestamp": "2026-09-20T10:01:00Z",
                "type": "assistant",
                "sessionId": "claude-session",
                "message": {
                    "id": "message-one",
                    "role": "assistant",
                    "model": "claude-sonnet-test",
                    "usage": {
                        "input_tokens": 100,
                        "cache_creation_input_tokens": 50,
                        "cache_read_input_tokens": 200,
                        "output_tokens": 20,
                        "output_tokens_details": {"thinking_tokens": 5},
                    },
                    "content": [
                        {
                            "type": "tool_use",
                            "id": "bash-one",
                            "name": "Bash",
                            "input": {"command": "pytest -q"},
                        },
                        {
                            "type": "tool_use",
                            "id": "catalog-one",
                            "name": "mcp__catalog__find_symbol",
                            "input": {"name_path_pattern": "Parser"},
                        },
                    ],
                },
            },
            {
                "timestamp": "2026-09-20T10:02:00Z",
                "type": "user",
                "sessionId": "claude-session",
                "message": {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": "bash-one",
                            "content": "2 passed",
                        },
                        {
                            "type": "tool_result",
                            "tool_use_id": "catalog-one",
                            "content": "Parser at src/parser.py:10",
                        },
                    ],
                },
            },
            {
                "timestamp": "2026-09-20T10:20:00Z",
                "type": "assistant",
                "sessionId": "claude-session",
                "message": {
                    "id": "message-two",
                    "role": "assistant",
                    "model": "claude-sonnet-test",
                    "usage": {
                        "input_tokens": 120,
                        "cache_creation_input_tokens": 0,
                        "cache_read_input_tokens": 300,
                        "output_tokens": 30,
                    },
                    "content": [{"type": "text", "text": "First period complete."}],
                },
            },
            {
                "timestamp": "2026-09-20T11:00:01Z",
                "type": "user",
                "sessionId": "claude-session",
                "message": {"role": "user", "content": "Continue"},
            },
            {
                "timestamp": "2026-09-20T11:01:00Z",
                "type": "assistant",
                "sessionId": "claude-session",
                "message": {
                    "id": "message-three",
                    "role": "assistant",
                    "model": "claude-sonnet-test",
                    "usage": {
                        "input_tokens": 50,
                        "cache_creation_input_tokens": 25,
                        "cache_read_input_tokens": 100,
                        "output_tokens": 10,
                    },
                    "content": [{"type": "text", "text": "Continued."}],
                },
            },
            {
                "timestamp": "2026-09-20T11:02:00Z",
                "type": "system",
                "subtype": "compact_boundary",
                "sessionId": "claude-session",
            },
        ]

        with tempfile.TemporaryDirectory() as directory:
            transcript = Path(directory) / "claude-session.jsonl"
            transcript.write_text(
                "".join(json.dumps(record) + "\n" for record in records),
                encoding="utf-8",
            )
            report = token_profiler.analyze_claude_session(transcript)

        self.assertEqual(report.agent, "claude")
        self.assertEqual(report.session_id, "claude-session")
        self.assertEqual(report.total.input_tokens, 945)
        self.assertEqual(report.total.cached_input_tokens, 600)
        self.assertEqual(report.total.cache_creation_input_tokens, 75)
        self.assertEqual(report.total.output_tokens, 60)
        self.assertEqual(report.total.reasoning_output_tokens, 5)
        self.assertEqual(report.model_calls, 3)
        self.assertEqual(report.compactions, 1)
        self.assertEqual(report.inner_started_at, "2026-09-20T11:00:01Z")
        self.assertEqual(report.inner_usage.input_tokens, 175)
        self.assertEqual(report.inner_usage.cached_input_tokens, 100)
        self.assertEqual(report.inner_usage.cache_creation_input_tokens, 25)
        self.assertEqual(report.inner_model_calls, 1)
        self.assertEqual(report.inner_compactions, 1)
        self.assertEqual(report.tool_calls["Bash"], 1)
        self.assertEqual(report.tool_calls["mcp__catalog__find_symbol"], 1)
        self.assertGreater(report.tool_payloads["mcp__catalog__find_symbol"], 0)
        windows = token_profiler.model_call_windows(report)
        self.assertEqual([window["calls"] for window in windows], [2, 1])
        self.assertEqual(windows[1]["first_call_input_tokens"], 175)
        self.assertEqual(windows[1]["first_call_fresh_tokens"], 75)

    def test_split_message_thinking_and_attachments_are_attributed(self) -> None:
        split_usage = {
            "input_tokens": 10,
            "cache_read_input_tokens": 990,
            "output_tokens": 300,
            "output_tokens_details": {"thinking_tokens": 200},
        }
        records = [
            {"type": "attachment", "timestamp": "2026-09-20T10:00:00Z",
             "attachment": {"type": "skill_listing", "content": "- pitstop: resume work " * 20}},
            {"type": "attachment", "timestamp": "2026-09-20T10:00:00Z",
             "attachment": {"type": "prompt_snapshot", "systemPrompt": ["system " * 500]}},
            {"type": "attachment", "timestamp": "2026-09-20T10:00:00Z",
             "attachment": {"type": "hook_success", "hookName": "SessionStart:startup",
                            "content": "PONYTAIL MODE ACTIVE " * 20}},
            {"type": "user", "timestamp": "2026-09-20T10:00:01Z",
             "message": {"role": "user", "content": "Run the tests"}},
            {"type": "assistant", "timestamp": "2026-09-20T10:00:05Z",
             "message": {"id": "split", "role": "assistant", "usage": split_usage,
                         "content": [{"type": "thinking", "thinking": "", "signature": "x" * 900}]}},
            {"type": "assistant", "timestamp": "2026-09-20T10:00:05Z",
             "message": {"id": "split", "role": "assistant", "usage": split_usage,
                         "content": [{"type": "tool_use", "id": "bash-split", "name": "Bash",
                                      "input": {"command": "pytest -q"}}]}},
            {"type": "user", "timestamp": "2026-09-20T10:00:09Z",
             "message": {"role": "user", "content": [
                 {"type": "tool_result", "tool_use_id": "bash-split", "content": "3 passed"}]}},
            {"type": "assistant", "timestamp": "2026-09-20T10:00:12Z",
             "message": {"id": "next", "role": "assistant",
                         "usage": {"input_tokens": 5, "cache_read_input_tokens": 1400, "output_tokens": 10},
                         "content": [{"type": "text", "text": "Done."}]}},
        ]
        with tempfile.TemporaryDirectory() as directory:
            transcript = Path(directory) / "split.jsonl"
            transcript.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
            report = token_profiler.analyze_claude_session(transcript)

        self.assertEqual(report.model_calls, 2)
        self.assertEqual(report.total.output_tokens, 310)
        self.assertEqual(report.tool_calls, {"Bash": 1})
        self.assertGreater(report.tool_payloads["Bash"], 0)
        self.assertEqual(report.observed_payload["Reasoning/thinking"], 200)
        self.assertGreater(report.observed_payload["Platform reminders"], 0)
        self.assertIn("Ponytail", report.instruction_payloads)
        visible = sum(report.observed_payload.values())
        self.assertLess(visible, 1000)  # the 500-word prompt_snapshot is not model-visible
        floor = report.calls[0].attributed["Other/platform context"]
        self.assertGreater(floor, 0)
        self.assertAlmostEqual(report.calls[1].attributed["Other/platform context"], floor)
        self.assertEqual(report.calls[1].attributed["Reasoning/thinking"], 200)
        self.assertAlmostEqual(sum(report.calls[1].attributed.values()), 1405)

    def test_profiles_use_default_homes_and_accept_an_override(self) -> None:
        for agent in ("codex", "claude"):
            profile = token_profiler.profile_for(agent)
            self.assertEqual(profile.agent, agent)
            self.assertEqual(profile.home, Path.home() / f".{agent}")
            custom = Path.home() / "custom-agent-home"
            args = token_profiler.build_parser().parse_args([agent, "--home", str(custom), "sessions"])
            self.assertEqual(token_profiler.profile_for(args.profile, args.home).home, custom)
            with self.assertRaises(ValueError):
                token_profiler.profile_for(f"{agent}-work")

    def test_retired_work_homes_and_transcript_paths_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, HOME=directory):
            home = Path(directory)
            for agent, root in (("codex", "sessions"), ("claude", "projects")):
                with self.subTest(agent=agent):
                    retired = home / f".{agent}-work"
                    transcript = retired / root / "rollout-test.jsonl"
                    transcript.parent.mkdir(parents=True)
                    transcript.touch()
                    alias = home / f"{agent}-alias"
                    alias.symlink_to(retired, target_is_directory=True)
                    for source in (retired, retired / root, alias):
                        with self.assertRaisesRegex(SystemExit, "Retired work profile homes"):
                            token_profiler.main([agent, "--home", str(source), "sessions"])
                    for source in (transcript, alias / root / transcript.name):
                        with self.assertRaisesRegex(SystemExit, "Retired work profile transcripts"):
                            token_profiler.main([agent, "session", str(source)])
                    profile = token_profiler.profile_for(agent)
                    linked_root = profile.home / root
                    linked_root.parent.mkdir()
                    linked_root.symlink_to(transcript.parent, target_is_directory=True)
                    self.assertEqual(token_profiler.discover_sessions(profile), [])
                    linked_root.unlink()
                    linked_root.mkdir()
                    (linked_root / transcript.name).symlink_to(transcript)
                    self.assertEqual(token_profiler.discover_sessions(profile), [])
                    if agent == "claude":
                        parent = linked_root / "parent.jsonl"
                        parent.touch()
                        subagents = parent.with_suffix("") / "subagents"
                        subagents.mkdir(parents=True)
                        (subagents / transcript.name).symlink_to(transcript)
                        self.assertEqual(token_profiler.analyze_claude_session(parent).subagent_sessions, 0)

    def test_claude_parent_includes_companion_subagent_usage(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            project = home / "projects" / "project"
            transcript = project / "parent-session.jsonl"
            subagent = project / "parent-session" / "subagents" / "agent-one.jsonl"
            subagent.parent.mkdir(parents=True)
            transcript.write_text(
                json.dumps(
                    {
                        "timestamp": "2026-09-20T10:00:00Z",
                        "type": "assistant",
                        "sessionId": "parent-session",
                        "message": {
                            "id": "parent-message",
                            "model": "claude-test",
                            "usage": {
                                "input_tokens": 100,
                                "cache_read_input_tokens": 50,
                                "output_tokens": 10,
                            },
                            "content": [],
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            subagent.write_text(
                json.dumps(
                    {
                        "timestamp": "2026-09-20T10:05:00Z",
                        "type": "assistant",
                        "sessionId": "parent-session",
                        "message": {
                            "id": "subagent-message",
                            "model": "claude-test",
                            "usage": {
                                "input_tokens": 40,
                                "cache_creation_input_tokens": 10,
                                "cache_read_input_tokens": 20,
                                "output_tokens": 5,
                            },
                            "content": [],
                        },
                    }
                )
                + "\n",
                encoding="utf-8",
            )

            profile = token_profiler.profile_for("claude", home)
            discovered = token_profiler.discover_sessions(profile)
            report = token_profiler.analyze_profile_session(discovered[0], profile)
            session = token_profiler.report_to_json(report)["session"]

        self.assertEqual(discovered, [transcript])
        self.assertEqual((session["agent"], session["profile"]), ("claude", "claude"))
        self.assertEqual(report.subagent_sessions, 1)
        self.assertEqual(report.total.input_tokens, 220)
        self.assertEqual(report.total.cached_input_tokens, 70)
        self.assertEqual(report.total.cache_creation_input_tokens, 10)
        self.assertEqual(report.total.output_tokens, 15)
        self.assertEqual(report.model_calls, 2)
        self.assertEqual(report.inner_model_calls, 2)

    def test_latest_claude_session_skips_transcripts_without_replies(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            project = home / "projects" / "project"
            project.mkdir(parents=True)
            answered = project / "answered.jsonl"
            answered.write_text(json.dumps({"type": "assistant", "message": {}}) + "\n", encoding="utf-8")
            empty = project / "empty.jsonl"
            empty.write_text(json.dumps({"type": "user", "message": {"content": "/clear"}}) + "\n", encoding="utf-8")
            os.utime(answered, (1, 1))

            profile = token_profiler.profile_for("claude", home)
            self.assertEqual(token_profiler.resolve_session(None, profile), answered)

            answered.unlink()
            self.assertEqual(token_profiler.resolve_session(None, profile), empty)


class TokenCountTest(unittest.TestCase):
    def test_model(self):
        script = Path(__file__).with_name("token-count")
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "input.txt"
            file.write_text("お誕生日おめでとう", encoding="utf-8")
            for options, expected in [([], "8"), (["-m", "gpt-4"], "9"),
                                      (["--model", "gpt-4o"], "8"),
                                      (["--model", "unknown-model"], None)]:
                with self.subTest(options=options):
                    result = subprocess.run([sys.executable, str(script), str(file), *options],
                                            capture_output=True, text=True)
                    if expected is None:
                        self.assertEqual(result.returncode, 2)
                        self.assertIn("Unknown model: unknown-model", result.stderr)
                        self.assertNotIn("Traceback", result.stderr)
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(result.stdout.strip(), expected)

    def test_cli(self):
        script = Path(__file__).with_name("token-count")
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "input.txt"
            for data, expected in [(b"", "0"), (b"Hello world", "2"),
                                   (b"<|endoftext|>", "7"), (b"\xff", None)]:
                with self.subTest(data=data):
                    file.write_bytes(data)
                    result = subprocess.run([sys.executable, str(script), str(file)],
                                            capture_output=True, text=True)
                    if expected is None:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertNotIn("Traceback", result.stderr)
                    else:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(result.stdout.strip(), expected)
            file.unlink()
            result = subprocess.run([sys.executable, str(script), str(file)],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
