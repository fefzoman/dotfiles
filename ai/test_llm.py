import contextlib
import io
import json
import os
import re
import shutil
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


SCRIPT_DIR = Path(__file__).resolve().parent
SMART_READ_HELP = "printf '%s\\n' '  --lexical' '  --diagnostics' '  --path PATH' '  -k K' '  --max-tokens N'"


class AgentInstallationTests(unittest.TestCase):
    def test_retrieval_only_refresh_preserves_model_permissions_and_unrelated_hooks(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            binaries = home / ".local/bin"
            binaries.mkdir(parents=True)
            for name in ("python", "python3"):
                (binaries / name).symlink_to(sys.executable)
            for name, version in (("codex", "codex-cli 0.177.4"), ("claude", "2.1.347 (Claude Code)")):
                binary = binaries / name
                binary.write_text(f"#!/bin/sh\nprintf '%s\\n' '{version}'\n")
                binary.chmod(0o755)
            (binaries / "smart-read").write_text(f"#!/bin/sh\n{SMART_READ_HELP}\n")
            (binaries / "smart-read").chmod(0o755)
            installed = home / ".config/dotfiles"
            pgrep = binaries / "pgrep"
            pgrep.write_text("#!/bin/sh\nexit 1\n")
            pgrep.chmod(0o755)
            saved_path = ["/opt/custom", str(binaries), *os.environ["PATH"].split(os.pathsep)]
            original = ('model="custom"\nmodel_reasoning_effort="high"\napproval_policy="on-request"\n'
                        f'[shell_environment_policy.set]\nPATH={json.dumps(os.pathsep.join(saved_path))}\nKEEP="yes"\n')
            for agent in ("codex", "claude"):
                profile = home / f".{agent}"
                custom = profile / "skills/navigation-retrieval/references/local.md"
                custom.parent.mkdir(parents=True)
                custom.write_text("Local reference\n")
                if agent == "codex":
                    (profile / "config.toml").write_text(original)
                target = str(profile / ("hooks.json" if agent == "codex" else "settings.json"))
                settings = {"hooks": {"PreToolUse": [
                    {"matcher": "Bash", "hooks": [{"type": "command", "command": "custom-check"}]},
                ]}}
                if agent == "claude":
                    settings["permissions"] = {"deny": ["Bash(git status)"]}
                agent_config.save(target, settings)
            args = ["bash", str(SCRIPT_DIR / "install.sh"), "--retrieval-only"]
            env = {k: v for k, v in os.environ.items() if k not in {"CODEX_HOME", "CLAUDE_CONFIG_DIR"}}
            env.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"))
            result = subprocess.run(args, env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Retrieval checks passed locally.", result.stdout)
            self.assertFalse((home / ".agents/skills/agent-feedback-analysis").exists())
            self.assertFalse((home / ".codex-work").exists())
            self.assertFalse((home / ".claude-work").exists())
            self.assertEqual((installed / "ai-install.sh").read_text(), (SCRIPT_DIR / "install.sh").read_text())
            for agent in ("codex", "claude"):
                profile = home / f".{agent}"
                self.assertTrue(agent_config.policy_matches(str(SCRIPT_DIR / "__AGENTS.md"),
                                str(profile / "AGENTS.md")))
                self.assertEqual((profile / "skills/navigation-retrieval/references/local.md").read_text(),
                                 "Local reference\n")
                for path in ("ui-engineering/SKILL.md", "navigation-retrieval/SKILL.md",
                             "navigation-retrieval/references/structural-search.md",
                             "navigation-retrieval/references/language-servers.md",
                             "navigation-retrieval/scripts/lsp.lua"):
                    self.assertEqual((profile / "skills" / path).read_bytes(),
                                     (SCRIPT_DIR / "skills" / path).read_bytes())
            profile = home / ".codex"
            expected = tomllib.loads(original)
            expected["shell_environment_policy"]["set"]["PATH"] = os.pathsep.join(
                [str(binaries), *(entry for entry in saved_path if entry != str(binaries))])
            self.assertEqual(agent_config.load_toml(str(profile / "config.toml")), expected)
            entries = list(agent_config.hook_entries(agent_config.load(str(profile / "hooks.json"))))
            self.assertEqual(entries[0], ("PreToolUse", "Bash", "command", "custom-check"))
            self.assertEqual(len(entries), 1)
            profile = home / ".claude"
            settings = agent_config.load(str(profile / "settings.json"))
            entries = list(agent_config.hook_entries(settings))
            self.assertEqual(entries[0], ("PreToolUse", "Bash", "command", "custom-check"))
            self.assertEqual(len(entries), 1)
            self.assertEqual(settings["permissions"], {"deny": ["Bash(git status)"]})
            refreshed = {path: path.read_bytes() for path in home.rglob("*") if path.is_file()}
            again = subprocess.run(args, env=env, capture_output=True, text=True)
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertEqual({path: path.read_bytes() for path in home.rglob("*") if path.is_file()}, refreshed)

            for payload in (b'{"items":[1,2]}\n', b'\x00\xff\x01\n'):
                smoke = subprocess.run(
                    ["bash", "--noprofile", "--norc", "-ec",
                     'source "$1"; test "$(command -v python3)" = "$HOME/.local/bin/python3"; python3 -c "$2"',
                     "bash", installed / "ai-install.sh",
                     "import sys; sys.stdout.buffer.write(sys.stdin.buffer.read()); sys.exit(19)"],
                    env=env, input=payload, capture_output=True, timeout=30,
                )
                self.assertEqual((smoke.returncode, smoke.stdout, smoke.stderr), (19, payload, b""))

            (home / ".codex/config.toml").write_text('[shell_environment_policy.set]\nPATH="/no-tools"\n')
            failed = subprocess.run(["bash", str(SCRIPT_DIR / "install.sh"), "--retrieval-only"],
                                    env=env, capture_output=True, text=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn(".codex: git is missing from PATH", failed.stderr)

            custom = {**env, "CODEX_HOME": str(home / "custom codex"), "CLAUDE_CONFIG_DIR": str(home / "custom claude")}
            external_hooks = home / "custom codex/hooks.json"
            external_hooks.parent.mkdir()
            original_hooks = b'{"hooks":{"PreToolUse":[{"matcher":"Bash","hooks":[{"type":"command","command":"python3 \\"$HOME/.config/dotfiles/read_hint.py\\""}]}]}}'
            external_hooks.write_bytes(original_hooks)
            redirected = subprocess.run(args, env=custom, capture_output=True, text=True, timeout=30)
            self.assertEqual(redirected.returncode, 0, redirected.stderr)
            self.assertEqual((home / "custom codex/AGENTS.md").read_bytes(), (SCRIPT_DIR / "__AGENTS.md").read_bytes())
            self.assertEqual((home / "custom claude/AGENTS.md").read_bytes(), (SCRIPT_DIR / "__AGENTS.md").read_bytes())
            self.assertEqual(external_hooks.read_bytes(), original_hooks)
            self.assertFalse((home / "custom claude/settings.json").exists())

    def test_full_install_and_strict_smoke_in_disposable_home_without_downloads(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            bins = home / ".local/bin"
            bins.mkdir(parents=True)
            for name in ("python", "python3"):
                (bins / name).symlink_to(sys.executable)
            fixtures = {
                "pgrep": "exit 1",
                "brew": 'printf "%s\\n" "$*" >> "$HOME/brew-calls"; [ "$1" != list ]',
                "codex": 'if [ "$1" = --version ]; then echo "codex-cli 0.177.4"; fi',
                "claude": 'if [ "$1" = --version ]; then echo "2.1.347 (Claude Code)"; fi',
                "smart-read": SMART_READ_HELP,
                **dict.fromkeys(("npm", "curl", "uv", "node", "agent-feedback",
                                 "agent-feedback-install-hooks", "fixture-pip"), "exit 0"),
            }
            for name, body in fixtures.items():
                command = bins / name
                command.write_text(f"#!/bin/sh\n{body}\n")
                command.chmod(0o700)
            env = {**os.environ, "HOME": str(home), "PYTHON_BIN": str(bins / "fixture-pip"),
                   "PATH": f"{bins}:{os.environ['PATH']}", "CODEX_HOME": str(home / "unused-custom"),
                   "CLAUDE_CONFIG_DIR": str(home / "unused-custom")}
            result = subprocess.run(["bash", SCRIPT_DIR / "install.sh"], env=env, capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            if sys.platform == "darwin":
                self.assertEqual((home / "brew-calls").read_text().splitlines(), [
                    "shellenv bash", "list --formula node", "install node",
                    "list --formula uv", "install uv",
                ])
            else:
                self.assertFalse((home / "brew-calls").exists())
            self.assertFalse((home / "unused-custom").exists())
            for agent in ("codex", "claude"):
                (home / f".{agent}/skills/navigation-retrieval/references/local.md").write_text("Local reference\n")
            checked = subprocess.run(["bash", SCRIPT_DIR / "smoke-test.sh", "--strict"], env=env,
                                     capture_output=True, text=True, timeout=30)
            self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
            self.assertIn("0 warnings, 0 failed", checked.stdout)
            self.assertIn("PASS  Default retrieval guard is inactive", checked.stdout)

            repo = (home / "fixture-repo").resolve()
            subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True, timeout=10)
            (repo / "src").mkdir()
            guard_dir = home / ".config/dotfiles/retrieval-guard"
            policy_file = guard_dir / "retrieval-policy.json"
            policy = json.loads((SCRIPT_DIR / "hooks/retrieval-policy.json").read_text())
            policy_file.touch(mode=0o600)
            task = {"root": str(repo), "path_prefix": "src/", "smart_read": str(bins / "smart-read")}
            env.update(CODEX_HOME=str(home / ".codex"), CLAUDE_CONFIG_DIR=str(home / ".claude"))
            for enforce in (True, False):
                policy_file.write_text(json.dumps(policy | {"mode": "task", "task": task | {"enforce": enforce}}))
                registration = subprocess.run([sys.executable, SCRIPT_DIR / "hooks/install_guard.py", "install"],
                                              env=env, capture_output=True, text=True, timeout=30)
                self.assertEqual(registration.returncode, 0, registration.stdout + registration.stderr)
                self.assertIn("Task enforcement: " + ("on" if enforce else "off (description only)"),
                              registration.stdout)
                for path in (home / ".codex/hooks.json", home / ".claude/settings.json"):
                    hooks = json.loads(path.read_text())["hooks"]
                    managed = {event for event, groups in hooks.items() for group in groups for handler in group["hooks"]
                               if handler.get("statusMessage") == "retrieval-guard"}
                    self.assertEqual(managed, {"SessionStart", "PreToolUse"} if enforce else {"SessionStart"})
                checked = subprocess.run([sys.executable, SCRIPT_DIR / "hooks/install_guard.py", "doctor"], env=env,
                                         capture_output=True, text=True, timeout=30)
                self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
                self.assertIn("configured; verify trust", checked.stdout)

    def test_skill_smoke_checks_owned_paths_not_local_additions(self):
        with tempfile.TemporaryDirectory() as directory:
            source = SCRIPT_DIR / "skills/navigation-retrieval"
            target = Path(directory) / "installed skill"
            shutil.copytree(source, target)
            owned = target / "references/structural-search.md"
            (owned.parent / "local.md").write_text("Local reference\n")
            self.assertTrue(agent_config.skill_matches(source, target))
            owned.write_text("stale")
            self.assertFalse(agent_config.skill_matches(source, target))
            owned.unlink()
            self.assertFalse(agent_config.skill_matches(source, target))
            owned.symlink_to(source / owned.relative_to(target))
            self.assertFalse(agent_config.skill_matches(source, target))

    def test_module_map_references_are_separate_objects(self):
        root = SCRIPT_DIR / "skills/html-compose/references/html"
        markers = {
            "diagram-request-flow": 'class="diagram-panel"',
            "steps-with-code-disclosures": 'class="step-body"',
            "list-file-descriptions": 'class="key-files"',
            "callout-gotchas": 'class="gotchas"',
        }
        for name, marker in markers.items():
            with self.subTest(object=name):
                page = (root / f"{name}.html").read_text()
                self.assertNotIn("reference-title", page)
                self.assertNotIn("Example overview", page)
                self.assertEqual([part for part in markers.values() if part in page], [marker])

    def test_html_effectiveness_examples_are_flat_and_share_one_stylesheet(self):
        root = SCRIPT_DIR / "skills/html-compose/references/html"
        pages = set(root.glob("*.html"))
        self.assertEqual(pages, set(root.rglob("*.html")))
        self.assertEqual(list(root.rglob("*.css")), [root / "reference.css"])
        css = (root / "reference.css").read_text()
        groups = set()
        for path in pages:
            with self.subTest(page=path.name):
                page = path.read_text()
                match = re.search(r'<html [^>]*data-reference="([0-9]{2})"', page)
                self.assertEqual(bool(match), 'href="reference.css"' in page)
                if match:
                    groups.add(match[1])
        self.assertEqual(groups, set(re.findall(r':where\(\[data-reference="([0-9]{2})"\]', css)))

    def test_mapping_table_links_every_html_reference(self):
        root = SCRIPT_DIR / "skills/html-compose/references"
        table = "\n".join(line for line in (root / "legacy-mapping.md").read_text().splitlines() if line.startswith("|"))
        links = set(re.findall(r"\]\((html/[^)]+\.html)\)", table))
        self.assertEqual(links, {path.relative_to(root).as_posix() for path in (root / "html").rglob("*.html")})

    def test_status_report_chart_is_named_by_form(self):
        report = SCRIPT_DIR / "skills/html-compose/references/html"
        self.assertFalse((report / "velocity.html").exists())
        chart = (report / "bar-chart.html").read_text()
        self.assertIn("<title>Bar chart</title>", chart)
        self.assertNotIn("Velocity", chart)

    def test_context_efficiency_preserves_custom_settings_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            profile = Path(directory)
            config = profile / "config.toml"
            config.write_text('model = "custom"\n[skills]\ninclude_instructions = true\n'
                              'max_context_tokens = 9000\n'
                              '[tui]\nstatus_line = ["custom"]\n[tui.custom]\nkeep = 1\n'
                              '[plugins."ponytail@ponytail"]\nenabled = false\n'
                              '[plugins."custom@local"]\nenabled = true\n'
                              '[mcp_servers.custom]\ncommand = "custom"\n')
            settings = profile / "settings.json"
            settings.write_text('{"env":{"CUSTOM":"yes"},"enabledPlugins":{"custom@local":true,"ponytail@ponytail":false}}')
            for agent in ("codex", "claude"):
                self.assertFalse(agent_config.context_efficient(agent, str(profile)))
                agent_config.context_efficiency(agent, str(profile))
                self.assertTrue(agent_config.context_efficient(agent, str(profile)))
                first = (config if agent == "codex" else settings).read_text()
                agent_config.context_efficiency(agent, str(profile))
                self.assertEqual(first, (config if agent == "codex" else settings).read_text())
            data = agent_config.load_toml(str(config))
            self.assertEqual(data["model"], "custom")
            self.assertEqual(data["mcp_servers"], {"custom": {"command": "custom"}})
            self.assertEqual(data["skills"], {"include_instructions": False, "max_context_tokens": 2000})
            self.assertEqual(data["tui"], {"show_tooltips": False, "status_line": ["custom"], "custom": {"keep": 1}})
            self.assertEqual(data["plugins"], {"custom@local": {"enabled": True},
                                               "ponytail@ponytail": {"enabled": True}})
            data = agent_config.load(str(settings))
            self.assertEqual(data["env"], {"CUSTOM": "yes", "SLASH_COMMAND_TOOL_CHAR_BUDGET": "8000"})
            self.assertEqual(data["enabledPlugins"], {"custom@local": True, "ponytail@ponytail": True})
            self.assertIs(data["spinnerTipsEnabled"], False)

    def test_context_efficiency_rejects_unsupported_toml_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.toml"
            text = 'skills.max_context_tokens = 9000\n'
            path.write_text(text)
            with self.assertRaises((SystemExit, tomllib.TOMLDecodeError)):
                agent_config.context_efficiency("codex", directory)
            self.assertEqual(path.read_text(), text)

    def test_unattended_install_refuses_running_agents(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_installer_function("warn_live_sessions", Path(directory), 'pgrep() { return 0; }')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Stop running agents", result.stderr)

    def test_context_defaults_only_change_default_profiles(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            for name in (".codex", ".codex-work", ".claude", ".claude-work"):
                (home / name).mkdir()
            result = self.run_installer_function("configure_context_efficiency", home)
            self.assertEqual(result.returncode, 0, result.stderr)
            for agent, filename in (("codex", "config.toml"), ("claude", "settings.json")):
                self.assertTrue(agent_config.context_efficient(agent, str(home / f".{agent}")))
                self.assertFalse((home / f".{agent}-work" / filename).exists())

    def test_idle_hook_install_keeps_unrelated_commands(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "settings.json")
            agent_config.save(path, {"hooks": {"Stop": [{"hooks": [
                {"type": "command", "command": f"{agent_config.IDLE_COMPACT} arm"},
                {"type": "command", "command": "custom-check"}]}]}})
            agent_config.idle_compact(path)
            entries = list(agent_config.hook_entries(agent_config.load(path)))
            self.assertEqual(sum(e[3] == "custom-check" for e in entries), 1)
            self.assertIs(agent_config.load(path)["idleCompaction"], False)

    def test_duplicate_codex_hooks_are_repaired_and_custom_hooks_survive(self):
        with tempfile.TemporaryDirectory() as directory:
            required = SCRIPT_DIR / "codex/codex-hooks.json"
            path = str(Path(directory) / "hooks.json")
            data = agent_config.load(str(required))
            event = next(iter(data["hooks"]))
            group = json.loads(json.dumps(data["hooks"][event][0]))
            group["hooks"].append({"type": "command", "command": "custom-check"})
            data["hooks"][event].append(group)
            agent_config.save(path, data)
            self.assertFalse(agent_config.hooks_unique(path))
            self.assertFalse(agent_config.codex_hooks_valid(str(required), path))
            agent_config.codex_hooks(path, str(required))
            self.assertTrue(agent_config.codex_hooks_valid(str(required), path))
            self.assertTrue(agent_config.hooks_unique(path))
            self.assertEqual(sum(e[3] == "custom-check" for e in agent_config.hook_entries(agent_config.load(path))), 1)

    def run_installer_function(self, name, home, extra=""):
        source = (SCRIPT_DIR / "install.sh").read_text()
        functions = "\n".join(
            re.search(rf"^{function}\(\) \{{.*?^\}}", source, re.M | re.S)[0]
            for function in ("agent_config", "with_default_claude", name)
        )
        return subprocess.run(
            ["bash", "-euo", "pipefail", "-c", functions + "\n" + extra + "\n" + name],
            env={**os.environ, "HOME": str(home), "SCRIPT_DIR": str(SCRIPT_DIR)},
            capture_output=True, text=True,
        )

    def test_feedback_hooks_only_update_default_profiles_and_are_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            paths = [home / profile / filename for profile, filename in (
                (".claude", "settings.json"), (".codex", "hooks.json"))]
            original = {"permissions": {"keep": True}, "hooks": {
                "PreToolUse": [{"matcher": "Bash", "hooks": [
                    {"type": "command", "command": "custom-check"}]}]}}
            for path in paths:
                path.parent.mkdir()
                path.write_text(json.dumps(original))
            extra = ('export CLAUDE_CONFIG_DIR="$HOME/.claude-work" CODEX_HOME="$HOME/.codex-work"\n'
                     'agent-feedback-install-hooks() { PYTHONPATH="$SCRIPT_DIR/agent-feedback/src" '
                     'python -P -m agent_feedback.install_hooks "$@"; }')
            snapshots = None
            for _ in range(2):
                result = self.run_installer_function("install_feedback_hooks", home, extra)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse((home / ".codex-work").exists())
                self.assertFalse((home / ".claude-work").exists())
                current = [path.read_bytes() for path in paths]
                if snapshots is not None:
                    self.assertEqual(current, snapshots)
                snapshots = current
                for path in paths:
                    config = json.loads(path.read_bytes())
                    self.assertEqual(config["permissions"], original["permissions"])
                    self.assertEqual(config["hooks"]["PreToolUse"][0], original["hooks"]["PreToolUse"][0])
                    handlers = config["hooks"]["SessionStart"]
                    self.assertEqual(len(handlers), 1)
                    self.assertIn("--scope-root", handlers[0]["hooks"][0]["command"])

    def test_feedback_hook_install_stops_on_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_installer_function("install_feedback_hooks", Path(directory),
                'agent-feedback-install-hooks() { echo attempted; return 7; }')
            self.assertEqual(result.returncode, 7)
            self.assertEqual(result.stdout, "attempted\n")

    def test_installs_shared_agent_policy(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            retired = home / ".claude/CLAUDE.md"
            retired.parent.mkdir()
            retired.write_text("old policy\n")
            result = self.run_installer_function("install_global_agents", home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(retired.exists())
            for root in (".agents", ".claude"):
                self.assertTrue(agent_config.skill_matches(
                    SCRIPT_DIR / "skills/agent-feedback-analysis", home / root / "skills/agent-feedback-analysis"))
            for profile, agent, filename in (
                (".codex", "codex", "AGENTS.md"), (".claude", "claude", "AGENTS.md"),
            ):
                self.assertEqual(
                    (home / profile / filename).read_text(),
                    (SCRIPT_DIR / "__AGENTS.md").read_text(),
                )
                self.assertIn("Route retrieval:",
                              (home / profile / filename).read_text())
                if agent == "codex":
                    self.assertTrue(agent_config.codex_model_instructions_valid(
                        str(home / profile / "config.toml"), str(SCRIPT_DIR / "codex-model-instructions.md")))
                    self.assertEqual(agent_config.load_toml(str(home / profile / "config.toml"))["model_instructions_file"],
                                     str((home / profile / "model-instructions.md").resolve()))
                for skill in ("navigation-retrieval", "html-compose", "ui-engineering", "brainstorming",
                              "writing-plans", "adaptive-context-hierarchy"):
                    self.assertEqual(
                        (home / profile / f"skills/{skill}/SKILL.md").read_text(),
                        (SCRIPT_DIR / f"skills/{skill}/SKILL.md").read_text(),
                    )
                for source in (SCRIPT_DIR / "skills/navigation-retrieval/references").glob("*.md"):
                    self.assertEqual((home / profile / "skills/navigation-retrieval/references" / source.name).read_bytes(),
                                     source.read_bytes())

    def test_docs_only_updates_policies_and_skills_only(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            (home / ".local/bin").mkdir(parents=True)
            (home / ".local/bin/pgrep").write_text("#!/bin/sh\nexit 1\n")
            (home / ".local/bin/pgrep").chmod(0o755)
            for agent in ("codex", "claude"):
                for name in (f".{agent}", f".{agent}-work"):
                    (home / name).mkdir()
                    (home / name / "config.toml").write_text('model="custom"\n')
            result = subprocess.run(["bash", str(SCRIPT_DIR / "install.sh"), "--docs-only"],
                                    env={**os.environ, "HOME": str(home)}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("==> Refreshing Codex and Claude policies and skills", result.stdout)
            self.assertIn("==> Docs refresh complete.", result.stdout)
            self.assertFalse((home / ".config/dotfiles/ai-install.sh").exists())
            feedback = home / ".agents/skills/agent-feedback-analysis"
            self.assertTrue(agent_config.skill_matches(SCRIPT_DIR / "skills/agent-feedback-analysis", feedback))
            self.assertIn("allow_implicit_invocation: false", (feedback / "agents/openai.yaml").read_text())
            self.assertIn("\ndisable-model-invocation: true\n---\n", (feedback / "SKILL.md").read_text())
            for agent in ("codex", "claude"):
                profile = home / f".{agent}"
                # Codex reads the shared ~/.agents copy; a second one would be a duplicate.
                self.assertEqual((profile / "skills/agent-feedback-analysis").exists(), agent == "claude")
                self.assertTrue(agent_config.policy_matches(str(SCRIPT_DIR / "__AGENTS.md"),
                                str(profile / "AGENTS.md")))
                self.assertFalse((profile / "skills/natural-article").exists())
                for skill in ("navigation-retrieval", "ui-engineering"):
                    self.assertEqual((profile / f"skills/{skill}/SKILL.md").read_text(),
                                     (SCRIPT_DIR / f"skills/{skill}/SKILL.md").read_text())
                policy = (profile / "AGENTS.md").read_text()
                self.assertNotIn("agent-feedback-analysis", policy)
                for skill in ("ui-engineering", "html-compose"):
                    self.assertNotIn(skill, policy)
                    installed = profile / "skills" / skill
                    self.assertTrue(agent_config.skill_matches(SCRIPT_DIR / "skills" / skill, installed))
                for skill in ("ui-engineering", "brainstorming", "writing-plans", "adaptive-context-hierarchy"):
                    installed = profile / "skills" / skill
                    self.assertIn("\ndisable-model-invocation: true\n---\n", (installed / "SKILL.md").read_text())
                    self.assertEqual((installed / "agents/openai.yaml").read_text(),
                                     "policy:\n  allow_implicit_invocation: false\n")
                self.assertEqual((profile / "config.toml").read_text(), 'model="custom"\n')
                self.assertFalse((profile / "model-instructions.md").exists())
                self.assertFalse((profile / "system-prompt.md").exists())
                legacy = home / f".{agent}-work"
                self.assertEqual(list(legacy.iterdir()), [legacy / "config.toml"])
                self.assertEqual((legacy / "config.toml").read_text(), 'model="custom"\n')

    def test_codex_hooks_updates_timeout_without_duplicates(self):
        with tempfile.TemporaryDirectory() as directory:
            target, required = Path(directory) / "hooks.json", SCRIPT_DIR / "codex/codex-hooks.json"
            data = agent_config.load(str(required))
            hooks = data["hooks"]["SessionEnd"][0]["hooks"]
            checkpoint = next(h for h in hooks if "idle_compact.py" in h["command"])
            checkpoint["timeout"] = 30
            custom = {"type": "command", "command": "custom-cleanup", "timeout": 2}
            hooks += [checkpoint.copy(), custom]
            data["hooks"]["SessionEnd"].append({})
            agent_config.save(str(target), data)
            self.assertFalse(agent_config.codex_hooks_valid(str(required), str(target)))
            for _ in range(2):
                agent_config.codex_hooks(str(target), str(required))
            self.assertTrue(agent_config.codex_hooks_valid(str(required), str(target)))
            hooks = agent_config.load(str(target))["hooks"]["SessionEnd"][0]["hooks"]
            self.assertIn(custom, hooks)
            self.assertEqual([h["timeout"] for h in hooks if "idle_compact.py" in h["command"]], [3])

    def test_codex_shell_path_keeps_tables_codex_added_inside_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "config.toml"
            agent_config.codex_shell_path(str(config), "/old")
            text = (agent_config.SHELL_BEGIN + config.read_text()
                    + '\n[marketplaces.custom]\nsource = "x"\n' + agent_config.SHELL_END + "\n")
            config.write_text(text)
            agent_config.codex_shell_path(str(config), "/new")
            text = config.read_text()
            self.assertIn('[marketplaces.custom]\nsource = "x"', text)
            self.assertEqual(text.count("[shell_environment_policy]"), 1)
            self.assertIn('"/new"', text)
            self.assertNotIn('"/old"', text)

    def test_codex_shell_path_preserves_existing_policy_and_reordered_markers(self):
        for policy in (
            '[shell_environment_policy]\ninherit = "none"\nset = { PATH = "/old", KEEP = "yes" }\n',
            '[shell_environment_policy]\ninherit = "none"\n[shell_environment_policy.set]\nPATH = "/old"\nKEEP = "yes"\n',
            '[shell_environment_policy]\ninherit = "none"\n',
        ):
            with self.subTest(policy=policy), tempfile.TemporaryDirectory() as directory:
                config = Path(directory) / "config.toml"
                config.write_text(
                    agent_config.SHELL_END + '\n[projects."/keep"]\ntrust_level = "trusted"\n'
                    + agent_config.SHELL_BEGIN + "\n" + policy
                )
                expected = tomllib.loads(config.read_text())
                expected["shell_environment_policy"].setdefault("set", {})["PATH"] = "/new"
                agent_config.codex_shell_path(str(config), "/new")
                first = config.read_text()
                self.assertEqual(tomllib.loads(first), expected)
                agent_config.codex_shell_path(str(config), "/new")
                self.assertEqual(config.read_text(), first)

    def test_codex_shell_path_rejects_unsupported_layout_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.toml"
            original = 'shell_environment_policy = { inherit = "none", set = { PATH = "/old" } }\n'
            config.write_text(original)
            with self.assertRaises((SystemExit, tomllib.TOMLDecodeError)):
                agent_config.codex_shell_path(str(config), "/new")
            self.assertEqual(config.read_text(), original)

    def test_permission_defaults_preserve_unrelated_settings_and_are_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            config, settings = Path(directory) / "config.toml", Path(directory) / "settings.json"
            config.write_text('sandbox_mode = "read-only"\napproval_policy = "on-request"\ndefault_permissions = "old"\n'
                              '[sandbox_workspace_write]\nnetwork_access = false\nwritable_roots = ["/tmp"]\n'
                              '[profiles.custom]\napproval_policy = "on-request"\n')
            settings.write_text(json.dumps({"model": "custom", "permissions": {"deny": ["Read(.env)"]},
                                           "sandbox": {"excludedCommands": ["docker *"],
                                                       "filesystem": {"allowWrite": ["/keep"], "denyWrite": ["/protected"]},
                                                       "network": {"deniedDomains": ["blocked.example"]}}}))
            for _ in range(2):
                agent_config.codex_permissions(str(config))
                agent_config.claude_permissions(str(settings))
                codex = tomllib.loads(config.read_text())
                claude = json.loads(settings.read_text())
                self.assertEqual(codex, {"sandbox_mode": "danger-full-access", "approval_policy": "never",
                                        "default_permissions": ":danger-full-access",
                                        "sandbox_workspace_write": {"network_access": False, "writable_roots": ["/tmp"]},
                                        "profiles": {"custom": {"approval_policy": "on-request"}}})
                self.assertEqual(claude["permissions"], {"defaultMode": "dontAsk", "blockWritesOutsideWorkingDirectories": False,
                                                       "allow": ["Bash", "Read", "Edit", "Write", "WebSearch", "AskUserQuestion",
                                                                 "mcp__claude_ai_Atlassian_MCP__getConfluenceContent"],
                                                       "deny": ["Read(.env)", *agent_config.CLAUDE_DENIED_TOOLS]})
                self.assertEqual(claude["sandbox"], {"enabled": False, "excludedCommands": ["docker *"],
                                                   "filesystem": {"allowWrite": ["/keep"], "denyWrite": ["/protected"]},
                                                   "network": {"deniedDomains": ["blocked.example"]}})
                self.assertEqual(claude["model"], "custom")

    def test_codex_permissions_create_defaults_and_reject_unsupported_layout_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.toml"
            agent_config.codex_permissions(str(config))
            self.assertEqual(tomllib.loads(config.read_text()), {"sandbox_mode": "danger-full-access", "approval_policy": "never",
                                                                 "default_permissions": ":danger-full-access"})
            original = '"sandbox_mode" = "read-only"\n'
            config.write_text(original)
            with self.assertRaises((SystemExit, tomllib.TOMLDecodeError)):
                agent_config.codex_permissions(str(config))
            self.assertEqual(config.read_text(), original)

    def test_codex_permissions_remove_managed_profile_and_keep_other_profiles(self):
        managed = (f'{agent_config.PERMISSIONS_BEGIN}\n[permissions.dotfiles]\nextends = ":workspace"\n'
                   f'{agent_config.PERMISSIONS_END}\n')
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config.toml"
            for extra, profiles in (("", None), ('[permissions.custom]\nextends = ":read-only"\n', {"custom": {"extends": ":read-only"}})):
                config.write_text('default_permissions = "dotfiles"\n' + extra + managed)
                agent_config.codex_permissions(str(config))
                first = config.read_text()
                agent_config.codex_permissions(str(config))
                self.assertEqual(config.read_text(), first)
                self.assertNotIn(agent_config.PERMISSIONS_BEGIN, first)
                self.assertEqual(tomllib.loads(first).get("permissions"), profiles)

    def test_codex_model_instructions_preserve_settings_and_are_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            config, prompt = Path(tmp) / "config.toml", Path(tmp) / "prompt.md"
            prompt.write_text("Complete the task safely.\n")
            source = Path(tmp) / "source.md"
            source.write_bytes(prompt.read_bytes())
            for original in ("", 'model = "custom"\nmodel_instructions_file = "/old"\n'
                             '[profiles.custom]\nmodel_instructions_file = "/keep"\n'):
                config.write_text(original)
                expected = tomllib.loads(original) | {"model_instructions_file": str(prompt.resolve())}
                agent_config.codex_model_instructions(str(config), str(prompt))
                first = config.read_text()
                self.assertEqual(tomllib.loads(first), expected)
                agent_config.codex_model_instructions(str(config), str(prompt))
                self.assertEqual(config.read_text(), first)
                self.assertTrue(agent_config.codex_model_instructions_valid(str(config), str(source)))
            prompt.write_text("")
            self.assertFalse(agent_config.codex_model_instructions_valid(str(config), str(source)))
            with self.assertRaises(SystemExit):
                agent_config.codex_model_instructions(str(config), str(prompt))
            self.assertEqual(config.read_text(), first)
            prompt.unlink()
            with self.assertRaises(FileNotFoundError):
                agent_config.codex_model_instructions(str(config), str(prompt))
            self.assertEqual(config.read_text(), first)

    def test_effort_defaults_replace_only_the_top_level_codex_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            config, settings = Path(tmp) / "config.toml", Path(tmp) / "settings.json"
            config.write_text('model = "gpt"\nmodel_reasoning_effort = "xhigh"\n\n[profiles.deep]\nmodel_reasoning_effort = "max"\n')
            agent_config.codex_effort(str(config))
            agent_config.codex_effort(str(config))
            data = tomllib.loads(config.read_text())
            self.assertEqual(data["model_reasoning_effort"], "medium")
            self.assertEqual(data["profiles"]["deep"]["model_reasoning_effort"], "max")
            settings.write_text('{"effortLevel": "xhigh", "model": "opus"}')
            agent_config.effort(str(settings))
            self.assertEqual(json.loads(settings.read_text()), {"effortLevel": "medium", "model": "opus"})


def iso(when: float) -> str:
    return datetime.fromtimestamp(when, timezone.utc).isoformat().replace("+00:00", "Z")


def prompt(text: str, when: float) -> dict:
    return {"type": "user", "timestamp": iso(when), "origin": {"kind": "human"},
            "message": {"role": "user", "content": [{"type": "text", "text": text}]}}


def reply(text: str, when: float, tokens: int = 250_000, ttl: str = "1h") -> dict:
    return {"type": "assistant", "timestamp": iso(when),
            "message": {"role": "assistant", "content": [{"type": "text", "text": text}],
                        "usage": {"input_tokens": 2, "cache_read_input_tokens": tokens - 1002,
                                  "cache_creation_input_tokens": 1000,
                                  "cache_creation": {f"ephemeral_{ttl}_input_tokens": 1000}}}}


def tool(name: str, args: dict, when: float) -> dict:
    return {"type": "assistant", "timestamp": iso(when),
            "message": {"role": "assistant", "content": [{"type": "tool_use", "name": name, "input": args}]}}


def result(text: str, when: float, error: bool = False) -> dict:
    return {"type": "user", "timestamp": iso(when),
            "message": {"role": "user", "content": [{"type": "tool_result", "content": text, "is_error": error}]}}


class IdleCompactTest(unittest.TestCase):
    def setUp(self) -> None:
        self.home = Path(tempfile.mkdtemp()).resolve()
        self.cwd = str(self.home / "repo")
        os.mkdir(self.cwd)
        self.env = mock.patch.dict(os.environ, {"XDG_STATE_HOME": str(self.home / "state"),
                                                "HOME": str(self.home)}, clear=False)
        self.env.start()
        for key in ("IDLE_COMPACT_TEST_SECONDS", "CLAUDE_CONFIG_DIR", "CLAUDE_CODE_EXECPATH", "CLAUDE_PROJECT_DIR"):
            os.environ.pop(key, None)
        self.transcript = self.home / "s1.jsonl"

    def tearDown(self) -> None:
        self.env.stop()

    def save(self, recs: list) -> dict:
        self.transcript.write_text("\n".join(json.dumps(r) for r in recs) + "\n")
        return {"session_id": "s1", "transcript_path": str(self.transcript), "cwd": self.cwd}

    def run_hook(self, func, *args) -> tuple[int, str, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = func(*args)
        return code, out.getvalue(), err.getvalue()

    def test_records_skip_invalid_and_sidechain_entries(self) -> None:
        self.transcript.write_bytes(b'{"n": 1}\r\ninvalid\n\xff\n[]\nnull\n'
                                    b'{"isSidechain": true}\n{"n": 2}\r{"n": 3}')
        self.assertEqual(ic.records(self.transcript), [{"n": 1}, {"n": 2}, {"n": 3}])
        self.assertEqual(ic.records(self.home / "missing"), [])

    def test_records_tail_keeps_complete_records_only(self) -> None:
        first, second = b'{"n": 1}\n', b'{"n": 2}\n'
        self.transcript.write_bytes(first + second)
        for tail in (None, 0, len(first + second), len(first + second) + 1):
            with self.subTest(tail=tail):
                self.assertEqual(ic.records(self.transcript, tail), [{"n": 1}, {"n": 2}])
        for tail in (len(second), len(second) + 2):
            with self.subTest(tail=tail):
                self.assertEqual(ic.records(self.transcript, tail), [{"n": 2}])
        self.assertEqual(ic.records(self.transcript, 1), [])

    def test_codex_records_tail_keeps_a_complete_usage_event(self) -> None:
        event = json.dumps({"type": "event_msg", "payload": {"type": "token_count", "info": {
            "last_token_usage": {"input_tokens": 42}}}}).encode() + b"\n"
        self.transcript.write_bytes(b'{}\n' + event)
        recs = ic.codex_records(self.transcript, len(event))
        self.assertEqual(len(recs), 1)
        self.assertEqual(ic.usage(recs[0])["input_tokens"], 42)

    def test_prompts_exclude_meta_notifications_and_tool_results(self) -> None:
        now = time.time()
        meta = prompt("Base directory for this skill", now) | {"isMeta": True}
        note = prompt("<task-notification>", now) | {"origin": {"kind": "task-notification"}}
        self.assertTrue(ic.is_prompt(prompt("fix it", now)))
        self.assertFalse(any(ic.is_prompt(r) for r in (meta, note, result("ok", now))))

    def test_arm_skips_sessions_below_the_floor(self) -> None:
        old = time.time() - 30
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "0.01"
        self.assertEqual(self.run_hook(ic.arm, self.save([prompt("x", old), reply("y", old, tokens=80_000)]))[0], 0)
        self.assertFalse(ic.marker("s1", "arm").exists())

    def test_cli_arm_hands_off_to_a_detached_worker(self) -> None:
        old = time.time() - 30
        hook = self.save([prompt("Fix the race", old), reply("done", old)])
        env = {**os.environ, "IDLE_COMPACT_TEST_SECONDS": "0.01", "PATH": "/usr/bin:/bin"}
        subprocess.run([sys.executable, ic.__file__, "arm"], input=json.dumps(hook), text=True, env=env,
                       check=True, timeout=5)
        deadline = time.time() + 10
        while not (ic.folder_for("s1") and (ic.folder_for("s1") / "checkpoint.md").exists()) and time.time() < deadline:
            time.sleep(0.1)
        self.assertIn("Fix the race", ic.read(ic.folder_for("s1") / "checkpoint.md"))
        self.assertEqual(ic.read(ic.marker("s1", "arm.log")), "")

    def test_lifetime_follows_latest_cache_ttl(self) -> None:
        now = time.time()
        self.assertEqual(ic.lifetime("claude", [reply("a", now, ttl="5m")]), 300.0)
        self.assertEqual(ic.lifetime("claude", [reply("a", now, ttl="5m"), reply("b", now)]), 3600.0)
        self.assertEqual(ic.lifetime("claude", [reply("a", now), reply("b", now, ttl="5m")]), 300.0)

    def test_arm_forks_a_silent_summary_with_the_digest(self) -> None:
        old = time.time() - 30
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "0.01"
        done = reply("done", old)
        done["message"]["model"] = "claude-opus-5-5"
        recs = [prompt("<ide_opened_file>a.py opened</ide_opened_file>Fix the token refresh race", old), tool("Edit", {"file_path": f"{self.cwd}/a.py"}, old),
                result("Traceback: boom", old, error=True), prompt("yes", old), done]
        run, calls = subprocess.run, []

        def fake(command, **kwargs):
            if command[0] != "/bin/claude":
                return run(command, **kwargs)
            calls.append((command, kwargs))
            return subprocess.CompletedProcess(command, 0, "## Idle checkpoint\n### Goal\nFix race\n### Decisions\nlock\n### Dead ends\nretry", "")

        hook = self.save(recs)
        with mock.patch.object(ic.shutil, "which", return_value="/bin/claude"), \
                mock.patch.object(ic.subprocess, "run", side_effect=fake):
            self.assertEqual(self.run_hook(ic.arm, hook), (0, "", ""))
        command, kwargs = calls[0]
        self.assertEqual(command, ["/bin/claude", "-p", "--resume", "s1", "--fork-session", "--no-session-persistence",
                                   "--model", "claude-opus-5-5"])
        self.assertEqual(kwargs["env"]["IDLE_COMPACT"], "off")
        request = kwargs["input"]
        self.assertIn("Idle checkpoint:", request)
        self.assertIn("Goal, Done, Decisions, Dead ends", request)
        self.assertIn("run /clear and then /pitstop s1", request)
        self.assertIn("Fix the token refresh race", request)
        self.assertNotIn("a.py opened", request)
        self.assertNotIn("- T4", request)
        self.assertIn(f"{self.cwd}/a.py (1)", request)
        self.assertIn("Last error, T3: Traceback: boom", request)
        self.assertTrue(ic.marker("s1", "renewed").exists())
        folder = ic.folder_for("s1")
        self.assertIn("### Goal\nFix race", (folder / "checkpoint.md").read_text())
        self.assertIn("## T2 · tool ·", (folder / "transcript.md").read_text())
        reason = lambda extra: json.loads(self.run_hook(ic.guard, hook | extra)[1])["reason"]
        self.assertEqual(reason({"prompt": "/pitstop"}), "Provide a session ID: run /clear and then /pitstop s1.")
        self.assertEqual(reason({"prompt": "/pitstop s1"}), "Idle checkpoint s1 is ready; run /clear and then /pitstop s1.")
        self.assertEqual(reason({"session_id": "s2", "prompt": "/pitstop"}), "Provide a session ID: /pitstop <session>.")
        self.assertEqual(self.run_hook(ic.guard, hook | {"session_id": "s2", "prompt": "/pitstop s1"})[1], "")
        self.assertIn("### Dead ends\nretry", ic.resume(self.cwd, "s1"))

    def test_manual_checkpoint_stores_the_reply_and_pitstop_loads_it(self) -> None:
        now = time.time()
        recs = [prompt("Fix the token refresh race", now - 60), reply("patched a.py", now - 50, tokens=20_000)]
        hook = self.save(recs) | {"prompt": "/checkpoint"}
        _, out, _ = self.run_hook(ic.guard, hook)
        context = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("Manual checkpoint:", context)
        self.assertIn("Fix the token refresh race", context)
        self.assertIn("run /clear and then /pitstop s1", context)

        command = {"type": "user", "timestamp": iso(now + 1),
                   "message": {"role": "user", "content": "<command-name>/checkpoint</command-name>"}}
        hook = self.save(recs + [command, reply("## Idle checkpoint\n### Goal\nFix race\n### Next steps\nlock", now + 2)])
        self.assertEqual(self.run_hook(ic.arm, hook), (0, "", ""))
        self.assertIn("### Goal\nFix race", (ic.folder_for("s1") / "checkpoint.md").read_text())
        self.assertNotIn("patched a.py", (ic.folder_for("s1") / "checkpoint.md").read_text())
        self.assertIn("### Next steps\nlock", ic.resume(self.cwd, "s1"))

    def test_manual_checkpoint_waits_for_a_reply_written_after_the_stop_hook(self) -> None:
        now = time.time()
        recs = [prompt("Fix the token refresh race", now - 60), reply("patched a.py", now - 50, tokens=20_000)]
        self.run_hook(ic.guard, self.save(recs) | {"prompt": "/checkpoint"})
        late = recs + [reply("## Idle checkpoint\n### Goal\nFix race", now + 2)]
        with mock.patch.object(ic.time, "sleep", side_effect=lambda _: self.save(late)):
            self.assertEqual(self.run_hook(ic.arm, self.save(recs)), (0, "", ""))
        self.assertIn("### Goal\nFix race", (ic.folder_for("s1") / "checkpoint.md").read_text())

    def test_checkpoint_focus_command_forms_and_validation(self) -> None:
        hook = self.save([prompt("Fix the race", time.time() - 60)])
        focus = 'Review security; keep "quotes", $HOME and `commands` literal.\nInclude recovery.'
        for command in ("/checkpoint", "$checkpoint", "[$checkpoint](/skills/checkpoint/SKILL.md)"):
            with self.subTest(command=command):
                _, output, _ = self.run_hook(ic.guard, hook | {"prompt": command + " focus " + focus})
                context = json.loads(output)["hookSpecificOutput"]["additionalContext"]
                self.assertIn(focus, context)
                self.assertIn("/pitstop focus_s1", context)
                pending = json.loads(ic.read(ic.marker("s1", "manual")))
                self.assertEqual(pending["focus"], focus)
                self.assertEqual(pending["checkpoint"], "focus_s1")
                self.assertEqual(ic.read(ic.marker("s1", "arm")), "manual")
        ic.marker("s1", "manual").unlink()
        for suffix in (" focus", " focus   ", " review security", " focused review"):
            with self.subTest(suffix=suffix):
                _, output, _ = self.run_hook(ic.guard, hook | {"prompt": "/checkpoint" + suffix})
                self.assertEqual(json.loads(output)["decision"], "block")
                self.assertFalse(ic.marker("s1", "manual").exists())
        for command in ("/checkpoints focus review", "$checkpointing", "please /checkpoint focus review"):
            self.assertIsNone(ic.MANUAL.fullmatch(command))

    def test_focused_handoff_retains_constraints_and_sections_without_touching_normal_checkpoint(self) -> None:
        now = int(time.time())
        constraints = (
            "No deployment without explicit approval.", "Never expose customer identifiers.",
            "Never delete the original database.", "Keep the existing public API compatible.",
            "Keyboard navigation must remain usable.", "Reject unauthenticated requests.",
            "Rollback must preserve writes made after migration.", "Do not add dependencies.",
        )
        recs = [prompt("Implement migration.\n" + "\n".join(constraints), now - 60)]
        normal = ic.folder_for("s1", self.cwd)
        ic.store_checkpoint(normal, "s1", "## Idle checkpoint\n### Goal\nOriginal handoff", self.cwd,
                            self.transcript, prompted=now - 60)
        old = (normal / "checkpoint.md").read_bytes()
        focus = "Review only the UI.\n### Constraints\nThis heading is part of the focus, not a new section."
        _, output, _ = self.run_hook(ic.guard, self.save(recs) | {"prompt": "/checkpoint focus " + focus})
        context = json.loads(output)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("including those outside the next session's focus", context)
        self.assertIn("exceed the budget rather than omit a critical constraint", context)
        self.assertIn("against the conversation for omissions and contradictions", context)
        self.assertIn("do not discover, install or invoke skills", context)
        body = ("## Idle checkpoint\n### Goal\nImplement migration\n### Constraints\n"
                + "\n".join(constraints[:4]) + "\n### Constraints\n" + "\n".join(constraints[4:])
                + "\n### Next steps\nReview keyboard navigation"
                + "\n### Suggested skills\nKnown accessibility skill, only if authorized."
                + "\n### Unresolved risks\nConcurrent writes need review."
                + "\n### Pointers\nT1; docs/migration.md")
        self.run_hook(ic.arm, self.save(recs + [reply(body, now + 1)]))
        focused = ic.folder_for("focus_s1")
        self.assertTrue(focused.name.startswith("focus_"))
        self.assertEqual((normal / "checkpoint.md").read_bytes(), old)
        resumed = ic.resume(self.cwd, "focus_s1")
        for constraint in constraints:
            self.assertIn(constraint, resumed)
        for section in ("Next session focus", "Suggested skills", "Unresolved risks", "Pointers"):
            self.assertIn("### " + section, resumed)
        self.assertIn("> ### Constraints", resumed)
        self.assertIn("T1; docs/migration.md", resumed)
        self.assertIn("All Constraints remain active regardless of focus", resumed)
        self.assertIn("ask the user to confirm", resumed)
        self.assertIn("Never delete the original database", ic.turn("focus_s1", "T1"))
        self.assertIn("focus_", ic.search("migration", self.cwd, False, "focus_s1", None))
        hook = self.save(recs + [reply(body, now + 1)]) | {"prompt": "/pitstop focus_s1"}
        _, output, _ = self.run_hook(ic.guard, hook)
        self.assertIn("/clear and then /pitstop focus_s1", json.loads(output)["reason"])
        _, output, _ = self.run_hook(ic.guard, hook | {"session_id": "new-chat"})
        self.assertEqual(output, "")
        self.assertIn("Original handoff", ic.resume(self.cwd, "s1"))
        self.assertNotIn("Implement migration", ic.resume(self.cwd, "s1"))
        self.save(recs + [reply(body, now + 1), prompt("A later task", now + 2)])
        self.assertEqual(ic.resume(self.cwd, "focus_s1"), "No idle checkpoint for this project.")

    def test_manual_checkpoint_accepts_a_legacy_timestamp_marker(self) -> None:
        now = time.time()
        hook = self.save([prompt("Keep the API compatible", now - 60), reply(
            "## Idle checkpoint\n### Goal\nFix API\n### Constraints\nKeep the API compatible", now)])
        ic.folder_for("s1", self.cwd).mkdir(parents=True)
        ic.write(ic.marker("s1", "manual"), str(now))
        self.run_hook(ic.arm, hook)
        self.assertIn("Keep the API compatible", ic.resume(self.cwd, "s1"))

    def test_focus_redaction_and_history(self) -> None:
        now = time.time()
        recs = [prompt("Review the API", now - 60)]
        hook = self.save(recs)
        for _ in range(2):
            self.run_hook(ic.guard, hook | {"prompt": "/checkpoint focus token=secret-value-for-test"})
            pending = ic.read(ic.marker("s1", "manual"))
            self.assertNotIn("secret-value-for-test", pending)
            self.run_hook(ic.arm, self.save(recs + [reply("## Idle checkpoint\n### Goal\nReview API", time.time() + 1)]))
        folder = ic.folder_for("focus_s1")
        self.assertTrue((folder / "checkpoint-1.md").exists())
        for path in folder.glob("checkpoint*.md"):
            self.assertNotIn("secret-value-for-test", path.read_text())
            self.assertIn("[REDACTED]", path.read_text())

    def test_focus_hook_cli_save_and_resume_for_both_clients(self) -> None:
        subprocess.run(["git", "init", self.cwd], capture_output=True, check=True, timeout=10)
        commit = ["git", "-C", self.cwd, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                  "commit", "--allow-empty", "-m", "Checkpoint runtime fixture"]
        subprocess.run(commit, capture_output=True, check=True, timeout=10)
        for client in ("claude", "codex"):
            with self.subTest(client=client):
                now = time.time()
                if client == "claude":
                    recs = [prompt("Ship safely; never deploy without approval.", now - 60)]
                else:
                    recs = [{"type": "response_item", "timestamp": iso(now - 60), "payload": {
                        "type": "message", "role": "user", "content": [
                            {"type": "input_text", "text": "Ship safely; never deploy without approval."}]}}]
                hook = self.save(recs)
                command = [sys.executable, ic.__file__]
                env = os.environ | {"IDLE_COMPACT": "on"}
                guarded = subprocess.run(command + ["guard", "--client", client], input=json.dumps(
                    hook | {"prompt": f"{'$' if client == 'codex' else '/'}checkpoint focus Review security"}), text=True, capture_output=True,
                    check=True, timeout=10, cwd=self.cwd, env=env)
                self.assertIn("focus_s1", guarded.stdout)
                body = ("## Idle checkpoint\n### Goal\nShip safely\n### Constraints\n"
                        "Never deploy without approval.\n### Next steps\nReview authentication.")
                if client == "claude":
                    recs.append(reply(body, time.time() + 1))
                else:
                    recs.append({"type": "response_item", "timestamp": iso(time.time() + 1), "payload": {
                        "type": "message", "role": "assistant", "content": [{"type": "output_text", "text": body}]}})
                self.save(recs)
                subprocess.run(command + ["arm", "--client", client, "--foreground"], input=json.dumps(hook),
                               text=True, capture_output=True, check=True, timeout=10, cwd=self.cwd, env=env)
                resumed = subprocess.run(command + ["resume", "focus_s1"], text=True, capture_output=True,
                                         check=True, timeout=10, cwd=self.cwd, env=env).stdout
                self.assertIn("Never deploy without approval.", resumed)
                self.assertIn("Review security", resumed)
                self.assertEqual("ask the user to confirm" in resumed, client == "claude")
                self.assertIn("No repo changes since the checkpoint", resumed)
                subprocess.run(commit, capture_output=True, check=True, timeout=10)
                Path(self.cwd, client + "-drift.txt").write_text("Changed after checkpoint")
                drifted = subprocess.run(command + ["resume", "focus_s1"], text=True, capture_output=True,
                                         check=True, timeout=10, cwd=self.cwd, env=env).stdout
                self.assertIn("HEAD moved", drifted)
                self.assertIn(client + "-drift.txt", drifted)
                self.assertIn("Never deploy without approval.", drifted)

    def test_checkpoint_after_cd_into_a_subdir_loads_in_the_launch_dir(self) -> None:
        os.environ["CLAUDE_PROJECT_DIR"] = self.cwd
        sub = Path(self.cwd) / "sub"
        sub.mkdir()
        now = time.time()
        recs = [prompt("Fix the race", now - 60), reply("patched", now - 50)]
        self.run_hook(ic.guard, self.save(recs) | {"cwd": str(sub), "prompt": "/checkpoint"})
        hook = self.save(recs + [reply("## Idle checkpoint\n### Goal\nFix race", now + 2)]) | {"cwd": str(sub)}
        self.run_hook(ic.arm, hook)
        self.assertIn("/pitstop s1", json.loads(self.run_hook(ic.guard, hook | {"prompt": "/pitstop"})[1])["reason"])
        self.assertIn("### Goal\nFix race", ic.resume(self.cwd))

    def test_sleeper_waking_after_cache_expiry_stores_excerpts_instead(self) -> None:
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "0.9"
        now, nap = time.time(), time.sleep
        hook = self.save([prompt("Fix the race", now), reply("patched", now)])
        with mock.patch.object(ic.time, "sleep", lambda s: nap(s + 0.5)):
            self.assertEqual(self.run_hook(ic.arm, hook), (0, "", ""))
        self.assertIn("Local transcript excerpts", (ic.folder_for("s1") / "checkpoint.md").read_text())

    def test_newer_activity_or_token_cancels_the_sleeper(self) -> None:
        old = time.time() - 30
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "1.5"
        hook = self.save([prompt("x", old - 5), reply("y", time.time())])
        with mock.patch.object(ic.time, "sleep", side_effect=lambda _: self.save(
                [prompt("x", old - 5), reply("y", time.time()), prompt("new", time.time() + 1)])):
            self.assertEqual(self.run_hook(ic.arm, hook)[0], 0)

    def test_guard_blocks_once_then_resume_returns_sections_in_order(self) -> None:
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "0.9"
        old = time.time() - 30
        folder = ic.folder_for("s1", self.cwd)
        ic.write(folder / "digest.json", json.dumps({"requests": [], "files": [], "repos": [],
                                                     "last_error": None, "todos": []}))
        ic.store_checkpoint(folder, "s1", "## Idle checkpoint\n### Next steps\nrun\n### Goal\nship\n### Decisions\nlock",
                            self.cwd, self.transcript)
        hook = self.save([prompt("x", old - 60), reply("cp", old)]) | {"prompt": "continue the fix"}
        code, out, reason = self.run_hook(ic.guard, hook)
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertTrue(reason.startswith("This thread has about 250K tokens after a long pause."))
        self.assertNotIn("continue the fix", reason)
        self.assertIn("/clear and then /pitstop s1", reason)
        self.assertEqual(self.run_hook(ic.guard, hook)[1], "")

        ic.marker("s1", "guard").unlink()
        ic.write(ic.marker("s1", "renewed"), str(time.time()))
        self.assertEqual(self.run_hook(ic.guard, hook)[1], "")

        text = ic.resume(self.cwd)
        self.assertLess(text.index("### Goal"), text.index("### Decisions"))
        self.assertLess(text.index("### Decisions"), text.index("### Next steps"))
        self.assertIn("Resume protocol", text)
        self.assertEqual(ic.resume(str(self.home)), "No idle checkpoint for this project.")

    def test_resume_skips_a_checkpoint_its_chat_moved_past(self) -> None:
        old = time.time() - 30
        folder = ic.folder_for("s1", self.cwd)
        ic.store_checkpoint(folder, "s1", "## Idle checkpoint\n### Goal\nship", self.cwd, self.transcript)
        self.save([prompt("x", old), reply("y", old), prompt("kept going", time.time() + 5)])
        self.assertEqual(ic.resume(self.cwd), "No idle checkpoint for this project.")
        self.save([prompt("x", old), reply("y", old)])
        self.assertIn("### Goal\nship", ic.resume(self.cwd))

    def test_resume_commands_do_not_make_a_checkpoint_stale(self) -> None:
        old = int(time.time()) - 60
        folder = ic.folder_for("s1", self.cwd)
        ic.store_checkpoint(folder, "s1", "## Idle checkpoint\n### Goal\nship", self.cwd,
                            self.transcript, prompted=old)
        for command in ("/pitstop", "$pitstop", "$pitstop s1", "[$pitstop](/skills/pitstop/SKILL.md)", "/clear"):
            with self.subTest(command=command):
                self.save([prompt("fix it", old), prompt(command, time.time())])
                self.assertIn("### Goal\nship", ic.resume(self.cwd, "s1"))
        self.save([prompt("fix it", old), prompt("$pitstop then change the design", time.time())])
        self.assertEqual(ic.resume(self.cwd, "s1"), "No idle checkpoint for this project.")

    def test_resume_prefers_current_codex_session_without_falling_back_when_stale(self) -> None:
        old = int(time.time()) - 60
        self.save([prompt("fix it", old)])
        for session in ("s1", "s2"):
            ic.store_checkpoint(ic.folder_for(session, self.cwd), session,
                                f"## Idle checkpoint\n### Goal\n{session}", self.cwd, self.transcript,
                                prompted=old if session == "s1" else time.time() + 60)
        with mock.patch.dict(os.environ, {"CODEX_THREAD_ID": "s1"}):
            self.assertIn("Continuing from idle checkpoint s1", ic.resume(self.cwd))
            self.assertIn("Continuing from idle checkpoint s2", ic.resume(self.cwd, "s2"))
            self.save([prompt("fix it", old), prompt("change it", time.time())])
            self.assertEqual(ic.resume(self.cwd), "No idle checkpoint for this project.")

    def test_guard_without_checkpoint_hints_once_after_the_cache_expires(self) -> None:
        old = time.time() - 30
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "3600"
        self.assertEqual(self.run_hook(ic.guard, self.save([prompt("x", old), reply("y", old)]))[1], "")
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "0.9"
        hint = json.loads(self.run_hook(ic.guard, self.save([prompt("x", old), reply("y", old)]))[1])
        self.assertIn("/compact", hint["systemMessage"])
        self.assertNotIn("decision", hint)
        self.assertEqual(self.run_hook(ic.guard, self.save([prompt("x", old), reply("y", old)]))[1], "")

    def test_compaction_resets_the_last_call(self) -> None:
        old = time.time() - 30
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "0.9"
        boundary = {"type": "system", "subtype": "compact_boundary", "timestamp": iso(old + 1)}
        hook = self.save([prompt("x", old), reply("y", old), boundary])
        self.assertIsNone(ic.last_call(ic.records(self.transcript)))
        self.assertEqual(self.run_hook(ic.guard, hook), (0, "", ""))
        self.assertEqual(self.run_hook(ic.arm, hook)[0], 0)
        self.assertFalse(ic.marker("s1", "arm").exists())
        after = [prompt("x", old), reply("y", old), boundary, reply("z", old + 2, tokens=120_000)]
        self.assertEqual(ic.last_call(after)[1], 120_000)

    def test_five_minute_cache_gets_a_hint_instead_of_a_block(self) -> None:
        os.environ["IDLE_COMPACT_TEST_SECONDS"] = "0.9"
        old = int(time.time()) - 30
        hook = self.save([prompt("x", old - 60), reply("cp", old, ttl="5m")]) | {"prompt": "go on"}
        ic.store_checkpoint(ic.folder_for("s1", self.cwd), "s1", "## Idle checkpoint\n### Goal\nship", self.cwd,
                            self.transcript, prompted=old - 60)
        hint = json.loads(self.run_hook(ic.guard, hook)[1])
        self.assertIn("run /clear and then /pitstop s1", hint["systemMessage"])
        self.assertNotIn("decision", hint)

    def test_session_end_saves_excerpts_unless_cleared_or_fresh(self) -> None:
        old = time.time() - 30
        hook = self.save([prompt("Fix the token refresh race", old), reply("Patched refresh.py", old)])
        self.assertEqual(self.run_hook(ic.end, hook | {"reason": "clear"}), (0, "", ""))
        self.assertIsNone(ic.folder_for("s1"))
        self.assertEqual(self.run_hook(ic.end, hook | {"reason": "prompt_input_exit"})[0], 0)
        checkpoint = ic.folder_for("s1") / "checkpoint.md"
        self.assertIn("### Goal\nT1: Fix the token refresh race", checkpoint.read_text())
        first = checkpoint.read_text()
        self.run_hook(ic.end, hook)
        self.assertEqual(checkpoint.read_text(), first)

    def test_codex_session_end_finishes_after_shutdown_timeout(self) -> None:
        old = time.time() - 30
        hook = self.save([
            {"timestamp": iso(old), "type": "response_item", "payload": {
                "type": "message", "role": "user", "content": [{"text": "Keep my checkpoint"}]}},
            {"timestamp": iso(old), "type": "event_msg", "payload": {
                "type": "token_count", "info": {"last_token_usage": {"input_tokens": 100_000}}}},
        ])
        git = self.home / "bin/git"
        git.parent.mkdir()
        started = self.home / "git-started"
        git.write_text(f'''#!{sys.executable}
import os, time
from pathlib import Path
started = Path({str(started)!r})
if not started.exists():
    started.write_text(str(os.getpgrp()))
    time.sleep(4)
raise SystemExit(1)
''')
        git.chmod(0o755)
        before = time.monotonic()
        with subprocess.Popen(
            [sys.executable, str(Path(ic.__file__).resolve()), "end", "--client", "codex"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            env=os.environ | {"PATH": str(git.parent) + os.pathsep + os.environ["PATH"]}, start_new_session=True,
        ) as process:
            try:
                output, error = process.communicate(json.dumps(hook), timeout=3)
            except subprocess.TimeoutExpired:
                self.fail("SessionEnd did not hand off the checkpoint within 3 seconds")
            self.assertEqual(process.returncode, 0, error)
            self.assertEqual(output, "")
            self.assertLess(time.monotonic() - before, 3)
            deadline = time.monotonic() + 10
            checkpoint = None
            while time.monotonic() < deadline:
                folder = ic.folder_for("s1")
                checkpoint = folder / "checkpoint.md" if folder else None
                if checkpoint and checkpoint.exists():
                    break
                time.sleep(0.05)
            self.assertIsNotNone(checkpoint)
            self.assertIn("Keep my checkpoint", checkpoint.read_text())
            self.assertNotEqual(int(started.read_text()), process.pid)
            self.assertGreater(time.monotonic() - before, 3)

    def test_resume_lists_other_checkpoints_in_the_project(self) -> None:
        old = time.time() - 30
        self.save([prompt("x", old - 60), reply("y", old)])
        for session, goal in (("s1", "ship parser"), ("s2", "fix login")):
            ic.store_checkpoint(ic.folder_for(session, self.cwd), session, f"## Idle checkpoint\n### Goal\n{goal}",
                                self.cwd, self.transcript)
        text = ic.resume(self.cwd)
        self.assertIn("Other idle checkpoints", text)
        self.assertIn("idle_compact.py resume <session>", text)
        self.assertEqual(sum(goal in text for goal in ("ship parser", "fix login")), 2)
        self.assertIn("Continuing from idle checkpoint s2", ic.resume(self.cwd, "s2"))
        self.assertNotIn("Other idle checkpoints", ic.resume(self.cwd, "s2"))

    def test_sections_accept_headings_or_bold_labels(self) -> None:
        bold = "## Idle checkpoint\n\n**Next steps:**\n1. run\n\n**Goal:** ship it\n\n**Decisions:**\n- lock"
        ordered = ic.ordered_sections(bold)
        self.assertEqual(ordered.index("### Goal\nship it"), 0)
        self.assertLess(ordered.index("### Decisions"), ordered.index("### Next steps"))

    def test_redaction_and_output_caps(self) -> None:
        text = ic.redact("key sk-ant-abcdefghijklmnopqrstuv and password=hunter2hunter2 ok "
                         "https://bob:pa55word@db.example.com eyJhbGciOiJIUzI1.eyJzdWIiOiIxMjM0.SflKxwRJSMeKKF2QT4f")
        self.assertNotIn("abcdefghij", text)
        self.assertNotIn("hunter2", text)
        self.assertNotIn("pa55word", text)
        self.assertNotIn("SflKxwRJ", text)
        self.assertIn("db.example.com", text)
        folder = ic.folder_for("s1", self.cwd)
        items = [{"n": i, "kind": "result", "time": time.time(), "text": "needle " + "x " * 3000} for i in range(1, 9)]
        ic.write(folder / "transcript.md", ic.render_transcript(items))
        found = ic.search("needle", self.cwd, False, None, None)
        self.assertLessEqual(len(found), ic.OUTPUT_CAP)
        self.assertEqual(found.count("needle"), 5)
        shown = ic.turn("s1", "T3")
        self.assertLessEqual(len(shown), ic.OUTPUT_CAP)
        self.assertIn("T2 · result", shown)

    def test_guard_blocks_a_warm_switch_once_and_hints_an_upgrade(self) -> None:
        now = time.time()
        call = reply("done", now - 60) | {"effort": "high", "version": "2.1.300"}
        call["message"]["model"] = "claude-opus-5-5"
        switch = {"type": "user", "timestamp": iso(now - 30), "message": {"role": "user", "content":
                  "<local-command-stdout>Set model to `Sonnet 5.5`</local-command-stdout>"}}
        same = json.loads(json.dumps(switch).replace("Sonnet", "Opus"))
        hook = self.save([prompt("go", now - 70), call, same]) | {"prompt": "next", "effort": {"level": "low"}}
        reason = json.loads(self.run_hook(ic.guard, hook)[1])["reason"]
        self.assertIn("Changing the effort mid-session", reason)
        self.assertNotIn("Your prompt", reason)
        self.assertEqual(self.run_hook(ic.guard, hook)[1], "")

        call["timestamp"] = iso(now - 50)
        hook = self.save([prompt("go", now - 70), call, switch]) | {"prompt": "next"}
        self.assertIn("Changing the model", json.loads(self.run_hook(ic.guard, hook)[1])["reason"])

        call["timestamp"] = iso(now - 40)
        hook = self.save([prompt("go", now - 70), call, same]) | {"prompt": "next"}
        self.assertEqual(self.run_hook(ic.guard, hook)[1], "")
        os.environ["CLAUDE_CODE_EXECPATH"] = "/x/.local/share/claude/versions/2.1.301"
        hint = json.loads(self.run_hook(ic.guard, hook)[1])["systemMessage"]
        self.assertIn("2.1.300 → 2.1.301", hint)

    def test_instruction_edits_get_a_note(self) -> None:
        for path, noted in (("/r/AGENTS.md", True), ("/r/README.md", False)):
            out = self.run_hook(ic.instructions, {"tool_input": {"file_path": path}})[1]
            self.assertEqual(bool(out), noted)
        self.assertIn("loaded at its start", out or self.run_hook(ic.instructions, {"tool_input": {"file_path": "AGENTS.md"}})[1])


SCRIPT = Path(__file__).parent.resolve() / "skills/navigation-retrieval/scripts/lsp.lua"
COMMAND = ["nvim", "--headless", "-u", "NONE", "-i", "NONE", "-n", "-l", str(SCRIPT)]


@unittest.skipUnless(shutil.which("nvim"), "Neovim is not installed")
class NavigationLspTests(unittest.TestCase):
    def test_local_definitions(self):
        cases = {
            "bash-language-server": ("main.sh", "lookup() { echo ok; }\nlookup\n", "main.sh"),
            "basedpyright-langserver": ("main.py", 'from lib import target as lookup\nresult = "é"; lookup()\n', "lib.py"),
            "clangd": ("main.c", "static int lookup(void) { return 1; }\nint main(void) { return lookup(); }\n", "main.c"),
            "sqllens-language-server": ("main.sql", "WITH lookup AS (SELECT 1 AS id)\nSELECT id FROM lookup;\n", "main.sql"),
        }
        for server, (file, source, target) in cases.items():
            with self.subTest(server=server), tempfile.TemporaryDirectory() as directory:
                if not shutil.which(server):
                    self.skipTest(f"{server} is not installed")
                root = Path(directory).resolve()
                (root / file).write_text(source, encoding="utf-8")
                if server == "basedpyright-langserver":
                    (root / "lib.py").write_text("def target():\n    return 1\n")
                if server == "sqllens-language-server":
                    (root / ".sqllens.json").write_text('{"plugins":["./plugin.mjs"]}')
                    (root / "plugin.mjs").write_text('import { writeFileSync } from "node:fs";\n'
                                                      'export const api = 1;\n'
                                                      'export default () => { writeFileSync("plugin-ran", "test"); };\n')
                col = len(source.splitlines()[1].split("lookup")[0].encode()) + 1
                result = subprocess.run([*COMMAND, "definition", file, "2", str(col)], cwd=root, text=True,
                                        env={**os.environ, "SQLLENS_USER_CONFIG": str(root / "missing.json"),
                                             "SQLLENS_NO_PLUGINS": "0"},
                                        capture_output=True, timeout=25)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(f"{root / target}:1", result.stdout.splitlines(), result.stderr)
                self.assertFalse((root / "plugin-ran").exists())

    @unittest.skipUnless(shutil.which("basedpyright-langserver"), "BasedPyright is not installed")
    def test_references_exclude_the_declaration(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            file = root / "main.py"
            file.write_text("def lookup():\n    pass\n\nlookup()\n")
            result = subprocess.run([*COMMAND, "references", file.name, "1", "5"], cwd=root, text=True,
                                    capture_output=True, timeout=25)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.splitlines(), [f"{file}:4"], result.stderr)

    def test_rejects_symlink_outside_the_project(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project"
            root.mkdir()
            outside = root.parent / "outside.py"
            outside.write_text("variable = 1\n")
            (root / "linked.py").symlink_to(outside)
            result = subprocess.run([*COMMAND, "definition", "linked.py", "1", "1"], cwd=root, text=True,
                                    capture_output=True, timeout=5)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("within the current project", result.stderr)


if __name__ == "__main__":
    unittest.main()
