import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import tomllib
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from ai import agent_config, idle_compact as ic
from ai.agent_config import CODEX_STATUSLINE, codex_statusline
from ai.codex import codex_compact_warning as compact_warning, codex_statusline as statusline_provider


class CodexStatuslineTest(unittest.TestCase):
    def test_custom_provider_advertises_and_renders_thread_snapshot(self):
        usage = {
            "context": {"used_tokens": 33_300, "used_percentage": 5, "context_window_size": 475_000},
            "total": {"total_input_tokens": 740_091, "cache_read_input_tokens": 652_416, "output_tokens": 4050},
        }
        state = {"thread": {"model": {"display_name": "Sol", "reasoning_level": "high"}, "usage": usage},
                 "account": {"rate_limits": [{"limit_id": "codex", "primary_limit": {"window_minutes": 300, "used_percent": 10},
                                              "secondary_limit": {"window_minutes": 10080, "used_percent": 20}}]}}
        requests = [
            ("initialize", {}), ("tools/list", {}),
            ("resources/read", {"uri": statusline_provider.URI, "_meta": {"com.openai/codex-statusline-state": state}}),
            ("resources/read", {"uri": statusline_provider.URI}),
            ("resources/read", {"uri": "ui://another/footer"}),
        ]
        result = subprocess.run(
            [sys.executable, statusline_provider.__file__], capture_output=True, text=True, check=True, timeout=5,
            input="".join(json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": params}) + "\n"
                          for i, (method, params) in enumerate(requests)),
        )
        init, inventory, populated, empty, invalid = map(json.loads, result.stdout.splitlines())
        self.assertEqual(init["result"]["protocolVersion"], "2025-06-18")
        entrypoint, = inventory["result"]["tools"][0]["_meta"]["openai/ui"]["entrypoints"]
        self.assertEqual(entrypoint, {"type": "statusline", "resourceUri": statusline_provider.URI})
        footer = json.loads(populated["result"]["contents"][0]["text"])
        self.assertEqual(footer["props"], {"gap": 1, "wrap": "wrap"})

        def colored(text, color):
            return {"type": "text", "children": [{"type": "text", "props": {"color": color}, "children": [text]}, " ·"]}

        self.assertEqual(footer["children"],
                         [colored("Sol/high", "#928374"), "Context: 33.3K/475K - 5% ·",
                          colored("In: 87.7K", "#928374"), colored("Out: 4K", "cyan"),
                          {"type": "text", "children": [
                              "Limit: 5h ", {"type": "text", "props": {"color": "#C23E73"}, "children": ["90%"]},
                              ", weekly ", {"type": "text", "props": {"color": "#C23E73"}, "children": ["80%"]}]}])
        self.assertEqual(json.loads(empty["result"]["contents"][0]["text"])["children"],
                         [colored("Codex/default", "#928374"), "Context: --"])
        self.assertEqual(invalid["error"]["code"], -32602)

    def test_upgrades_default_with_used_tokens(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.toml"
            path.write_text('[tui]\nstatus_line = ["context-used", "used-tokens", "context-window-size", "five-hour-limit", "weekly-limit"]\n')
            codex_statusline(str(path))
            self.assertEqual(tomllib.loads(path.read_text())["tui"]["status_line"][0], "model-with-reasoning")

    def test_upgrades_previous_default(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.toml"
            path.write_text('[tui]\nstatus_line = ["context-used", "context-window-size", "five-hour-limit", "weekly-limit"] # footer\n')
            codex_statusline(str(path))
            installed = path.read_text()
            self.assertEqual(tomllib.loads(installed)["tui"]["status_line"], CODEX_STATUSLINE)
            self.assertIn("# footer", installed)
            codex_statusline(str(path))
            self.assertEqual(path.read_text(), installed)

    def test_install_preserves_settings_and_is_idempotent(self):
        for original in ('model = "gpt-6.1-sol"\n', '[tui] # existing\nscreen_reader_detection_done = true\n',
                         'model = "gpt-6.1-sol"\n\n[tui.model_availability_nux]\ngpt-6-astra = 1\n'):
            with self.subTest(original=original), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "config.toml"
                path.write_text(original)
                codex_statusline(str(path))
                installed = path.read_text()
                data = tomllib.loads(installed)
                self.assertEqual(data["tui"]["status_line"], CODEX_STATUSLINE)
                self.assertEqual(data["tui"]["status_line"][0], "model-with-reasoning")
                for key, value in tomllib.loads(original).items():
                    if key == "tui":
                        self.assertTrue(value.items() <= data[key].items())
                    else:
                        self.assertEqual(data[key], value)
                codex_statusline(str(path))
                self.assertEqual(path.read_text(), installed)

    def test_preserves_custom_or_disabled_statusline(self):
        for value in ('["model-name"]', '[]'):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "config.toml"
                original = f"[tui]\nstatus_line = {value}\n"
                path.write_text(original)
                codex_statusline(str(path))
                self.assertEqual(path.read_text(), original)


class CompactWarningTest(unittest.TestCase):
    def test_reads_latest_codex_snapshot_and_warns(self) -> None:
        events = [
            {"type": "event_msg", "payload": {"type": "token_count", "rate_limits": {"limit_id": "premium"}}},
            {
                "type": "event_msg",
                "payload": {
                    "type": "token_count",
                    "info": {"last_token_usage": {"input_tokens": 130_000}},
                    "rate_limits": {
                        "limit_id": "codex",
                        "primary": {"used_percent": 90, "resets_at": 2_000},
                    },
                },
            },
            {"type": "event_msg", "payload": {"type": "token_count", "rate_limits": {"limit_id": "premium"}}},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rollout.jsonl"
            path.write_text("\n".join(json.dumps(event) for event in events) + "\n")
            snapshot = compact_warning.latest_snapshot(path)

        self.assertEqual(snapshot, (130_000, [(10.0, 2_000)], 0.0))
        self.assertIn("run /compact now", compact_warning.warning(snapshot, now=1_000))

    def test_does_not_warn_for_small_context_or_expired_window(self) -> None:
        self.assertIsNone(compact_warning.warning((119_999, [(1.0, None)], 0.0), now=1_000))
        self.assertIsNone(compact_warning.warning((130_000, [(1.0, 999)], 0.0), now=1_000))

    def test_leaves_long_gaps_to_the_idle_hint(self) -> None:
        def run(hours_ago: float, session: str) -> str:
            stamp = datetime.fromtimestamp(time.time() - hours_ago * 3600, timezone.utc).isoformat()
            event = {"type": "event_msg", "timestamp": stamp, "payload": {
                "type": "token_count", "info": {"last_token_usage": {"input_tokens": 130_000}},
                "rate_limits": {"limit_id": "codex", "primary": {"used_percent": 90, "resets_at": None}}}}
            path = Path(directory) / f"{session}.jsonl"
            path.write_text(json.dumps(event) + "\n")
            hook = io.StringIO(json.dumps({"transcript_path": str(path), "session_id": session}))
            out = io.StringIO()
            with mock.patch("sys.stdin", hook), contextlib.redirect_stdout(out):
                compact_warning.main()
            return out.getvalue()

        with tempfile.TemporaryDirectory() as directory, mock.patch.dict(os.environ, {"XDG_STATE_HOME": directory}):
            self.assertIn("run /compact now", run(0.1, "fresh"))
            self.assertEqual(run(0.75, "cache_boundary"), "")
            self.assertEqual(run(4, "idle"), "")


class CodexIdleCompactTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name)
        self.env = mock.patch.dict(os.environ, {
            "HOME": str(self.home), "XDG_STATE_HOME": str(self.home / "state"),
            "IDLE_COMPACT_TEST_SECONDS": "0.01", "IDLE_COMPACT": "on",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        which = mock.patch.object(ic.shutil, "which", return_value=None)
        which.start()
        self.addCleanup(which.stop)
        self.transcript = self.home / "session.jsonl"
        self.hook = {"session_id": "codex-session", "transcript_path": str(self.transcript), "cwd": str(self.home)}
        self.started = int(time.time()) - ic.CODEX_CACHE_TTL - 10
        self.rows = [
            self.row("response_item", {"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": "# AGENTS.md instructions\nProject policy"},
                {"type": "input_text", "text": "<environment_context>Bootstrap metadata</environment_context>"},
            ]}),
            self.row("response_item", {"type": "message", "role": "user", "content": [
                {"type": "input_text", "text": "Fix the parser without changing its callers."}
            ]}),
            self.row("response_item", {"type": "custom_tool_call", "name": "functions.apply_patch",
                     "input": "*** Begin Patch\n*** Update File: parser.py\n@@\n-old\n+new\n*** End Patch"}),
            self.row("response_item", {"type": "reasoning", "content": "Private reasoning"}),
            self.row("response_item", {"type": "message", "role": "assistant", "content": [
                {"type": "output_text", "text": "Parser fixed; tests passed. token=secret-value-for-test"}
            ]}),
            self.row("event_msg", {"type": "token_count", "info": {
                "last_token_usage": {"input_tokens": 150_000}
            }}),
        ]
        self.save()

    def row(self, kind, payload, when=None):
        return {"timestamp": datetime.fromtimestamp(self.started if when is None else when, timezone.utc).isoformat(),
                "type": kind, "payload": payload}

    def save(self):
        self.transcript.write_text("\n".join(json.dumps(r) for r in self.rows) + "\n")

    def run_hook(self, function, *args, blocked=False):
        output, error = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            self.assertEqual(function(*args), 2 if blocked else 0)
        self.assertEqual(output.getvalue() if blocked else error.getvalue(), "")
        return error.getvalue() if blocked else output.getvalue()

    def test_checkpoint_resume_and_one_time_cold_guard(self):
        self.assertEqual(self.run_hook(ic.arm, self.hook, "codex"), "")
        folder = ic.folder_for("codex-session")
        checkpoint = (folder / "checkpoint.md").read_text()
        self.assertIn("client: codex", checkpoint)
        self.assertIn("Parser fixed; tests passed.", checkpoint)
        self.assertIn("[REDACTED]", checkpoint)
        transcript = (folder / "transcript.md").read_text()
        self.assertNotIn("Private reasoning", transcript)
        self.assertNotIn("Bootstrap metadata", transcript)
        self.assertNotIn("Project policy", checkpoint)
        self.assertNotIn("secret-value-for-test", transcript)
        self.assertIn("parser.py", ic.resume(str(self.home)))
        self.rows.append(self.row("event_msg", {"type": "task_started"}, time.time()))
        self.save()
        self.hook["prompt"] = "Continue with the next parser case."
        blocked = self.run_hook(ic.guard, self.hook, "codex", blocked=True)
        self.assertIn(self.hook["prompt"], blocked)
        self.assertEqual(self.run_hook(ic.guard, self.hook, "codex"), "")
        self.assertIn("Parser fixed", ic.resume(str(self.home)))

    def test_manual_checkpoint_writes_in_thread_without_a_fork(self):
        out = json.loads(self.run_hook(ic.guard, self.hook | {"prompt": "$checkpoint"}, "codex"))
        self.assertIn("open a new chat in this workspace and run $pitstop codex-session",
                      out["hookSpecificOutput"]["additionalContext"])
        self.assertNotIn("/clear", out["hookSpecificOutput"]["additionalContext"])
        self.rows.append(self.row("response_item", {"type": "message", "role": "assistant", "content": [
            {"type": "output_text", "text": "## Idle checkpoint\n### Goal\nShip the parser fix"}]}, time.time() + 1))
        self.save()
        self.assertEqual(self.run_hook(ic.arm, self.hook, "codex"), "")
        self.assertIn("Ship the parser fix", (ic.folder_for("codex-session") / "checkpoint.md").read_text())
        self.assertIn("Continuing from idle checkpoint codex-session", ic.resume(str(self.home)))

    def test_an_accepted_later_prompt_makes_the_checkpoint_stale(self):
        self.run_hook(ic.arm, self.hook, "codex")
        self.rows.append(self.row("response_item", {"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": "Change the approach to preserve whitespace."}
        ]}, time.time()))
        self.save()
        self.assertEqual(ic.resume(str(self.home)), "No idle checkpoint for this project.")
        self.assertNotIn("decision", json.loads(self.run_hook(ic.guard, self.hook, "codex")))

    def test_linked_pitstop_without_id_asks_for_it(self):
        self.run_hook(ic.arm, self.hook, "codex")
        command = "[$pitstop](/Users/test/.agents/skills/pitstop/SKILL.md)"
        output = json.loads(self.run_hook(ic.guard, self.hook | {"prompt": command}, "codex"))
        self.assertEqual(output["reason"], "Provide a session ID: open a new chat in this workspace "
                                           "and run $pitstop codex-session.")
        output = json.loads(self.run_hook(ic.guard, self.hook | {"session_id": "codex-new", "prompt": command}, "codex"))
        self.assertEqual(output["reason"], "Provide a session ID: $pitstop <session>.")

    def test_linked_pitstop_in_original_chat_is_allowed(self):
        self.run_hook(ic.arm, self.hook, "codex")
        command = "[$pitstop](/Users/test/.agents/skills/pitstop/SKILL.md) codex-session"
        self.rows.append(self.row("response_item", {"type": "message", "role": "user", "content": [
            {"type": "input_text", "text": command}
        ]}, time.time()))
        self.save()
        output = json.loads(self.run_hook(ic.guard, self.hook | {"prompt": command}, "codex"))
        self.assertNotIn("decision", output)
        self.assertIn("keeps the full context", output["systemMessage"])
        self.assertNotIn("$pitstop", output["systemMessage"])
        self.assertIn("Continuing from idle checkpoint codex-session", ic.resume(str(self.home), "codex-session"))
        self.assertEqual(self.run_hook(ic.guard, self.hook | {"session_id": "new-chat", "prompt": command}, "codex"), "")

    def test_cold_guard_names_the_checkpoint_for_a_new_chat(self):
        self.run_hook(ic.arm, self.hook, "codex")
        output = self.run_hook(ic.guard, self.hook | {"prompt": "continue"}, "codex", blocked=True)
        self.assertIn("$pitstop codex-session", output)
        self.assertIn("in that new chat", output)
        self.assertIn("Running $pitstop here will not clear", output)
        self.assertNotIn("/clear", output)

    def test_linked_checkpoint_requests_a_manual_summary(self):
        command = "[$checkpoint](/Users/test/.agents/skills/checkpoint/SKILL.md)"
        output = json.loads(self.run_hook(ic.guard, self.hook | {"prompt": command}, "codex"))
        self.assertIn("Manual checkpoint:", output["hookSpecificOutput"]["additionalContext"])
        self.assertTrue(ic.marker("codex-session", "manual").exists())

    def test_65k_session_checkpoints_before_the_30_minute_cache_boundary(self):
        os.environ.pop("IDLE_COMPACT_TEST_SECONDS")
        self.rows[-1]["payload"]["info"]["last_token_usage"]["input_tokens"] = 65_000
        self.save()
        now = [self.started + 1619]

        def wait(seconds):
            self.assertIsNone(ic.folder_for("codex-session"))
            now[0] += seconds

        with mock.patch.object(ic.time, "time", side_effect=lambda: now[0]), \
                mock.patch.object(ic.time, "sleep", side_effect=wait):
            self.run_hook(ic.arm, self.hook, "codex")
        self.assertIsNotNone(ic.folder_for("codex-session"))
        self.assertEqual(now[0] - self.started, 1620)

    def test_65k_checkpoint_is_offered_once_at_the_cache_boundary(self):
        self.run_hook(ic.arm, self.hook, "codex")
        os.environ.pop("IDLE_COMPACT_TEST_SECONDS")
        self.rows[-1]["payload"]["info"]["last_token_usage"]["input_tokens"] = 65_000
        self.save()
        with mock.patch.object(ic.time, "time", return_value=self.started + 1799):
            self.assertEqual(self.run_hook(ic.guard, self.hook, "codex"), "")
        with mock.patch.object(ic.time, "time", return_value=self.started + 1800):
            output = self.run_hook(ic.guard, self.hook, "codex", blocked=True)
            self.assertTrue(output)
            self.assertEqual(self.run_hook(ic.guard, self.hook, "codex"), "")

    def test_65k_session_without_checkpoint_gets_a_hint_at_the_cache_boundary(self):
        os.environ.pop("IDLE_COMPACT_TEST_SECONDS")
        self.rows[-1]["payload"]["info"]["last_token_usage"]["input_tokens"] = 65_000
        self.save()
        with mock.patch.object(ic.time, "time", return_value=self.started + 1799):
            self.assertEqual(self.run_hook(ic.guard, self.hook, "codex"), "")
        with mock.patch.object(ic.time, "time", return_value=self.started + 1800):
            output = self.run_hook(ic.guard, self.hook, "codex")
            self.assertTrue(output)
            hint = json.loads(output)
            self.assertIn("/compact", hint["systemMessage"])
            self.assertNotIn("decision", hint)

    def test_new_turn_cancels_the_idle_worker(self):
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "60"
        self.rows[-1]["timestamp"] = datetime.now(timezone.utc).isoformat()
        self.save()

        def user_returns(_):
            self.rows.append(self.row("event_msg", {"type": "task_started"}, time.time() + 1))
            self.save()

        with mock.patch.object(ic.time, "sleep", side_effect=user_returns):
            self.assertEqual(self.run_hook(ic.arm, self.hook, "codex"), "")
        self.assertIsNone(ic.folder_for("codex-session"))

    def test_malformed_latest_usage_keeps_the_previous_valid_call(self):
        self.rows.append(self.row("event_msg", {"type": "token_count", "info": "malformed"}))
        self.save()
        self.assertEqual(ic.last_call(ic.codex_records(self.transcript))[1], 150_000)
        self.assertIn("systemMessage", json.loads(self.run_hook(ic.guard, self.hook, "codex")))

    def test_activity_during_snapshot_invalidates_the_checkpoint(self):
        build_digest = ic.build_digest

        def user_returns(*args):
            self.rows.append(self.row("event_msg", {"type": "task_started"}, time.time()))
            self.save()
            return build_digest(*args)

        with mock.patch.object(ic, "build_digest", side_effect=user_returns):
            self.assertEqual(self.run_hook(ic.arm, self.hook, "codex"), "")
        self.assertEqual(ic.resume(str(self.home)), "No idle checkpoint for this project.")
        warning = json.loads(self.run_hook(ic.guard, self.hook, "codex"))
        self.assertNotIn("decision", warning)

    def test_empty_context_and_malformed_usage_do_not_arm(self):
        for info in [{"last_token_usage": {"input_tokens": 0}}, "malformed", {"last_token_usage": None}]:
            with self.subTest(info=info):
                self.rows[-1]["payload"]["info"] = info
                self.save()
                self.assertEqual(self.run_hook(ic.arm, self.hook, "codex"), "")
        self.assertIsNone(ic.folder_for("codex-session"))

    def test_fork_writes_a_model_summary_from_the_thread(self):
        run, calls = subprocess.run, []

        def fake(command, **kwargs):
            if command[0] != "/bin/codex":
                return run(command, **kwargs)
            calls.append((command, kwargs))
            Path(command[command.index("-o") + 1]).write_text(
                "## Idle checkpoint\n### Goal\nFix the parser\n### Decisions\nKeep callers\n### Dead ends\nRegex")

        self.rows.insert(0, self.row("turn_context", {"model": "gpt-test"}))
        self.save()
        with mock.patch.object(ic.shutil, "which", return_value="/bin/codex"), \
                mock.patch.object(ic.subprocess, "run", side_effect=fake):
            self.run_hook(ic.arm, self.hook, "codex")
        command, kwargs = calls[0]
        self.assertEqual(command[1:6], ["exec", "fork", "codex-session", "--ephemeral", "--skip-git-repo-check"])
        self.assertEqual(command[command.index("-m") + 1], "gpt-test")
        self.assertEqual(kwargs["env"]["IDLE_COMPACT"], "off")
        self.assertIn("run $pitstop codex-session", kwargs["input"])
        self.assertNotIn("/clear", kwargs["input"])
        self.assertIn("### Dead ends\nRegex", ic.resume(str(self.home)))
        self.assertFalse(ic.marker("codex-session", "renewed").exists())

    def test_learned_warm_cache_turns_the_block_into_a_hint(self):
        self.rows[-1]["payload"]["info"]["last_token_usage"]["cached_input_tokens"] = 140_000
        self.rows[-1:-1] = [self.row("turn_context", {"model": "gpt-test"}),
                            self.row("event_msg", {"type": "token_count", "info": {"last_token_usage": {"input_tokens": 100_000}}},
                                     self.started - ic.CODEX_CACHE_TTL)]
        self.save()
        ic.write(ic.cache_log(), json.dumps({f"old:{n}": ["gpt-test", True] for n in range(ic.WARM_SAMPLES - 1)}))
        self.run_hook(ic.arm, self.hook, "codex")
        self.assertEqual(len(json.loads(ic.read(ic.cache_log()))), ic.WARM_SAMPLES)
        hint = json.loads(self.run_hook(ic.guard, self.hook | {"prompt": "next"}, "codex"))
        self.assertIn("$pitstop codex-session", hint["systemMessage"])
        self.assertNotIn("decision", hint)

    def test_warm_switch_blocks_once_and_an_upgrade_hints(self):
        os.environ.pop("IDLE_COMPACT_TEST_SECONDS")
        now = time.time()
        usage = {"type": "token_count", "info": {"last_token_usage": {"input_tokens": 150_000}}}
        self.rows += [self.row("turn_context", {"model": "gpt-5.6-sol", "effort": "high"}, now - 90),
                      self.row("event_msg", usage, now - 60),
                      self.row("event_msg", {"type": "thread_settings_applied",
                                             "thread_settings": {"model": "gpt-5.6-sol", "reasoning_effort": "low"}}, now)]
        self.save()
        hook = self.hook | {"prompt": "next", "model": "gpt-5.5"}
        with mock.patch.object(ic, "codex_version", return_value="0.162.1"):
            self.assertIn("Changing the model and effort", json.loads(self.run_hook(ic.guard, hook, "codex"))["reason"])
            self.assertEqual(self.run_hook(ic.guard, hook, "codex"), "")
        self.rows += [self.row("event_msg", usage, now - 30)]
        self.save()
        hook["model"] = "gpt-5.6-sol"
        with mock.patch.object(ic, "codex_version", return_value="0.163.0"):
            hint = json.loads(self.run_hook(ic.guard, hook, "codex"))["systemMessage"]
        self.assertIn("Codex changed 0.162.1 → 0.163.0", hint)

    def test_patched_agents_md_gets_a_note(self):
        patch = "*** Begin Patch\n*** Update File: sub/AGENTS.md\n@@\n-a\n+b\n*** End Patch"
        note = json.loads(self.run_hook(ic.instructions, {"tool_input": {"command": patch}}, "codex"))
        self.assertIn("AGENTS.md changed", note["systemMessage"])
        self.assertEqual(self.run_hook(ic.instructions, {"tool_input": {"command": "*** Update File: a.py"}}, "codex"), "")

    def test_session_end_saves_excerpts(self):
        self.run_hook(ic.end, self.hook, "codex")
        self.assertIn("Fix the parser", ic.resume(str(self.home)))

    def test_installer_sets_up_both_clients_and_codex_hooks_are_idempotent(self):
        root = Path(__file__).resolve().parents[1]
        script = (root / "install.sh").read_text()
        start = script.index("install_idle_compact() {")
        function = script[start:script.index("\n}", start) + 2]
        subprocess.run(["bash", "-c", 'agent_config() { python3 "$SCRIPT_DIR/agent_config.py" "$@"; }\n'
                        + function + "\ninstall_idle_compact"], check=True,
                       env={**os.environ, "SCRIPT_DIR": str(root)}, capture_output=True)
        self.assertEqual((self.home / ".config/dotfiles/idle_compact.py").read_bytes(), (root / "idle_compact.py").read_bytes())
        for name in ("pitstop", "checkpoint"):
            self.assertEqual((self.home / f".agents/skills/{name}/SKILL.md").read_bytes(),
                             (root / f"codex/{name}/SKILL.md").read_bytes())
        profile = self.home / ".claude"
        for name in ("pitstop", "checkpoint"):
            self.assertEqual((profile / f"commands/{name}.md").read_bytes(),
                             (root / f"claude/{name}.md").read_bytes())
        self.assertIn("Stop", json.loads((profile / "settings.json").read_text())["hooks"])
        self.assertFalse((self.home / ".claude-work").exists())
        required = root / "codex/codex-hooks.json"
        target = self.home / "hooks.json"
        agent_config.codex_hooks(str(target), str(required))
        original = target.read_text()
        agent_config.codex_hooks(str(target), str(required))
        self.assertEqual(target.read_text(), original)
        stop = json.loads(original)["hooks"]["Stop"][0]["hooks"][0]
        self.assertTrue(stop["async"])
        self.assertGreater(stop["timeout"], ic.CODEX_CACHE_TTL)

    def test_cli_client_selection_opt_out_and_session_validation(self):
        os.environ["PATH"] = "/usr/bin:/bin"
        command = [sys.executable, ic.__file__, "arm", "--client", "codex"]
        for hook, enabled in [({**self.hook, "session_id": "../escape"}, "on"), (self.hook, "off")]:
            result = subprocess.run(command, input=json.dumps(hook), text=True, capture_output=True,
                                    env={**os.environ, "IDLE_COMPACT": enabled}, check=True)
            self.assertEqual(result.stdout, "")
            self.assertFalse(ic.state_dir().exists())
        result = subprocess.run(command, input=json.dumps(self.hook), text=True, capture_output=True, check=True)
        self.assertEqual(result.stdout, "")
        result = subprocess.run([sys.executable, ic.__file__, "guard", "--client", "codex"], input=json.dumps(self.hook | {"prompt": "$pitstop"}),
                                text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)["reason"],
                         "Provide a session ID: open a new chat in this workspace "
                         "and run $pitstop codex-session.")
        self.assertIn("client: codex", ic.read(ic.folder_for("codex-session") / "checkpoint.md"))
        self.assertTrue(ic.resume(self.hook["cwd"], "codex-session").startswith("Continuing from idle checkpoint codex-session"))


if __name__ == "__main__":
    unittest.main()
