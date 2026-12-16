import concurrent.futures
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent / "hooks"))
import install_guard as install
import retrieval_guard as guard
import benchmark


class RetrievalGuardTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="guard space "))).resolve()
        self.policy = json.loads((install.SOURCE / "retrieval-policy.json").read_text())
        self.configure(mode="observe", telemetry=True, post_tool_use=True)
        (self.dir / "retrieval-key").write_bytes(b"a" * 32)
        (self.dir / "retrieval-key").chmod(0o600)
        self.script = self.dir / "retrieval_guard.py"
        shutil.copyfile(guard.__file__, self.script)

    def configure(self, **changes):
        self.policy.update(changes)
        target = self.dir / "retrieval-policy.json"
        target.write_text(json.dumps(self.policy))
        target.chmod(0o600)

    def payload(self, command="", event="PreToolUse", tool="Bash", inp=None, **extra):
        return json.dumps({
            "hook_event_name": event, "cwd": str(self.dir), "session_id": "raw-session",
            "tool_use_id": "raw-call", "tool_name": tool, "permission_mode": "default",
            "tool_input": {"command": command, "sandbox_permissions": "require_escalated",
                           "timeout_ms": 12, "workdir": str(self.dir),
                           "dangerouslyDisableSandbox": True} if inp is None else inp, **extra,
        }).encode()

    def cli(self, payload, agent="codex", version=None, stamp=None, env=None, task=False, cwd=None, smart=()):
        return subprocess.run(
            [sys.executable, "-I", "-S", "-B", self.script, agent, version or guard.SUPPORTED[agent],
             sys.executable, stamp or guard.binary_id(sys.executable)]
            + (["task"] if task else ["auto", *smart] if smart else []),
            cwd=cwd or self.dir, input=payload, capture_output=True, timeout=5, env=env,
        )

    def test_automatic_scope_uses_current_native_cwd_and_no_task_intent(self):
        repo = self.dir / "repo"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        src = repo / "src"
        src.mkdir()
        (src / "fixture.py").touch()
        outside = repo / "src-peer"
        outside.mkdir()
        executable = self.dir / "smart-read"
        executable.write_text("#!/bin/sh\nexit 9\n")
        executable.chmod(0o700)
        smart = (str(executable), guard.binary_id(executable))
        self.configure(mode="auto", telemetry=False, post_tool_use=False, repositories={
            str(repo): {"path_prefix": "src/", "enforce": True, "search_results": 2, "read_max_lines": 3},
        })
        query = shlex.quote(str(executable)) + " search --lexical --path src/ -k 2 --max-tokens 1024 -- 'own query'"
        read = "/usr/bin/sed -n 1,3p " + shlex.quote(str(src / "fixture.py"))
        for agent, version in guard.TASK_SUPPORTED.items():
            def run(cwd, **fields):
                return self.cli(self.payload(cwd=str(cwd), **fields), cwd=cwd, agent=agent, version=version, smart=smart)

            startup = run(src, event="SessionStart", source="startup")
            ctx = json.loads(startup.stdout)["hookSpecificOutput"]["additionalContext"]
            self.assertEqual(ctx.count(" search --lexical "), 1)
            self.assertIn(f"Git root: {repo}", ctx)
            self.assertIn("-k 1–2", ctx)
            self.assertIn("Strict retrieval", ctx)
            resumed = run(outside, event="SessionStart", source="resume")
            self.assertNotIn(b"Strict retrieval", resumed.stdout)
            self.assertIn(b"-k 2 --max-tokens 1024", resumed.stdout)
            self.assertIn(b"no Git worktree", run(self.dir, event="SessionStart").stdout)
            self.assertIn(b"no Git worktree", run(repo / ".git", event="SessionStart").stdout)
            self.assertFalse((self.dir / "retrieval-unhealthy").exists())
            for cwd, command, allowed in (
                (src, query, True), (src, read, True), (src, query.replace("-k 2", "-k 3"), False),
                (src, read.replace("1,3p", "1,4p"), False), (src, query.replace("src/", "src-peer/"), False),
                (src, read.replace(shlex.quote(str(src / "fixture.py")), "src/fixture.py"), False),
                (src, "rg fixture src/", False), (outside, "rg fixture .", True),
                (outside, "python -m unittest", True),
            ):
                with self.subTest(agent=agent, cwd=cwd, command=command):
                    result = run(cwd, inp={"command": command})
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout == b"", allowed, result.stdout)
        nested = src / "nested"
        subprocess.run(["git", "init", "-q", str(nested)], check=True)
        result = run(nested, inp={"command": "rg fixture fixture.py"})
        self.assertEqual((result.returncode, result.stdout), (0, b""))
        executable.unlink()
        self.assertIn(b"Smart Read is missing", run(src, event="SessionStart").stdout)
        self.assertIn(b'"deny"', run(src, inp={"command": query}).stdout)
        src.rename(repo / "moved")
        self.assertIn(b"component is stale", run(repo, event="SessionStart").stdout)
        self.assertEqual(run(repo, inp={"command": "rg fixture moved/"}).stdout, b"")

    def test_mixed_policy_denies_only_recognized_operations(self):
        repo = self.dir
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        (repo / "src").mkdir()
        (repo / "src/site.py").write_text("value = 'evidence'\n" * 500)
        (repo / "short.sh").write_text("#!/bin/sh\n")
        smart = (sys.executable, guard.binary_id(sys.executable))
        self.configure(mode="auto", telemetry=False, post_tool_use=False, search_results=3, snippet_budget=480)
        search = f"{shlex.quote(smart[0])} search --lexical --path src/ -k 3 --max-tokens 480 -- 'own query'"
        for agent, version in guard.TASK_SUPPORTED.items():
            def run(command="", tool="Bash", inp=None, **fields):
                result = self.cli(self.payload(tool=tool, inp={"command": command} if inp is None else inp, **fields),
                                  agent=agent, version=version, smart=smart)
                self.assertEqual((result.returncode, result.stderr), (0, b""))
                return json.loads(result.stdout)["hookSpecificOutput"] if result.stdout else {}

            ctx = run(event="SessionStart")["additionalContext"]
            self.assertIn("-k 3 --max-tokens 480", ctx)
            self.assertIn("100 lines", ctx)
            for command in (search, search.replace(smart[0], "smart-read"), "smart-read outline src/site.py",
                            "rg -nFi evidence src/", "rg fixture .", "cat short.sh", "sed -n '1,100p' src/site.py",
                            "nl -ba short.sh", "rg -n '^' short.sh", "rg -n -m 20 '^' src/site.py",
                            "rg -n '^value' src/site.py", "rg -nF '^' src/site.py", "rg -l '^' src/site.py",
                            "rg -n -v '^' src/site.py", "rg --count -e '^' src/site.py",
                            "tail -n 100 src/site.py", "python -m unittest", "printf '%s' 'nl -ba src/site.py'",
                            "cat src/site.py | wc -l"):
                with self.subTest(agent=agent, command=command):
                    if command == "rg fixture .":
                        self.assertEqual(run(command, cwd=str(repo / "src")), {})
                    else:
                        self.assertEqual(run(command), {})
            for command in (search.replace("-k 3", "-k 4"), search.replace("480", "481"),
                            search.replace("src/", "."), search.replace("--lexical", "--limit"),
                            "smart-read index --lexical", "rg -nFi evidence", "rg --files .",
                            "rg -e evidence ..", "cat src/site.py", "/usr/bin/nl -b a src/site.py",
                            "nl -ba src/site.py", "sed -n '1,$p' src/site.py", "sed -n '1,101p' src/site.py",
                            "rg -n '^' src/site.py", "rg --line-number -e '^' src/site.py",
                            "rg -n -- '^' src/site.py"):
                with self.subTest(agent=agent, command=command):
                    denial = run(command)
                    self.assertEqual(denial.get("permissionDecision"), "deny", denial)
                    self.assertNotIn("updatedInput", denial)
            self.assertIn("tail -n 100 src/site.py for the end",
                          run("nl -ba src/site.py")["permissionDecisionReason"])
            if agent == "claude":
                for limit, allowed in ((None, False), (100, True), (101, False)):
                    inp = {"file_path": str(repo / "src/site.py"), "offset": 3}
                    if limit:
                        inp["limit"] = limit
                    self.assertEqual(not run(tool="Read", inp=inp), allowed)
                for tool in ("Grep", "Glob"):
                    self.assertEqual(run(tool=tool, inp={"path": "."})["permissionDecision"], "deny")
                    self.assertEqual(run(tool=tool, inp={"path": "src"}), {})
                self.assertEqual(run(tool="Edit", inp={"file_path": str(repo / "src/site.py")}), {})
        self.assertFalse((self.dir / "retrieval-events.jsonl").exists())

    def test_task_is_exact_denial_only(self):
        target = self.dir / "fixture.py"
        target.touch()
        self.configure(mode="task", telemetry=False, post_tool_use=False, search_results=1, task={
            "root": str(self.dir), "path": target.name, "query": "owner && 'mode'",
            "smart_read": "/trusted/bin/smart-read", "read_lines": [12, 18],
        })
        search, read = guard.task_commands(self.policy)
        self.assertEqual(shlex.split(search), [
            "/trusted/bin/smart-read", "search", "--lexical", "--path=fixture.p[y]",
            "-k", "1", "--max-tokens", "1024", "--diagnostics", "--", "owner && 'mode'",
        ])
        self.assertEqual(shlex.split(read), ["/usr/bin/sed", "-n", "12,18p", str(target)])
        for agent, version in guard.TASK_SUPPORTED.items():
            run = lambda payload: self.cli(payload, agent=agent, version=version, task=True)
            for command in (search, read):
                result = run(self.payload(inp={"command": command}))
                self.assertEqual((result.returncode, result.stdout), (0, b""))
            for inp in ({"command": search + "; cat fixture.py"}, {"command": read.replace("/usr/bin/", "")},
                        {"command": search, "run_in_background": True}, {"command": "nl -ba fixture.py"}):
                output = json.loads(run(self.payload(inp=inp)).stdout)["hookSpecificOutput"]
                self.assertEqual(output, {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                          "permissionDecisionReason": guard.TASK_DENIAL})
            self.assertIn(b'"deny"', run(self.payload(inp={"command": search}, cwd="/other")).stdout)
            self.assertEqual(run(b"not json").returncode, 2)
        for change in ({"path": "../fixture.py"}, {"path": "fixture*.py"}, {"query": " "},
                       {"read_lines": [1, 51]}, {"read_lines": [True, 2]}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                guard.parse_policy(json.dumps(self.policy | {"task": self.policy["task"] | change}).encode())
        target.unlink()
        target.symlink_to(self.script)
        self.assertIn(b'"deny"', run(self.payload(inp={"command": search})).stdout)
        self.configure(mode="off")
        self.assertEqual(run(self.payload(inp={"command": search})).returncode, 2)

    def test_parameterized_task_bounds(self):
        root = self.dir / "src"
        root.mkdir()
        (root / "nested").mkdir()
        (root / "fixture.py").touch()
        (root / "nested/other.py").touch()
        (root / "alias.py").symlink_to(root / "fixture.py")
        (root / "alias").symlink_to(root / "nested", target_is_directory=True)
        (self.dir / "src-peer").mkdir()
        self.configure(mode="task", telemetry=False, post_tool_use=False, search_results=3, snippet_budget=300,
                       task={"root": str(self.dir), "path_prefix": "src/", "smart_read": "/trusted/bin/smart-read",
                             "read_max_lines": 4})
        search = "/trusted/bin/smart-read search --lexical --path src/ -k 3 --max-tokens 300 'new query'"
        for agent, version in guard.TASK_SUPPORTED.items():
            event = json.loads(self.payload(event="SessionStart"))
            event.pop("tool_input")
            event.pop("tool_name")
            ctx = json.loads(self.cli(json.dumps(event).encode(), agent=agent, version=version,
                                      task=True).stdout)["hookSpecificOutput"]["additionalContext"]
            self.assertEqual(ctx, guard.task_description(self.policy))
            self.assertIn(search.replace("src/", "PATH").replace("-k 3", "-k RESULTS")
                          .replace("--max-tokens 300 'new query'", "--max-tokens TOKENS -- 'QUERY'"), ctx)
            self.assertIn("-k 1–3, --max-tokens 1–300", ctx)
            event["cwd"] = "/elsewhere"
            self.assertEqual(self.cli(json.dumps(event).encode(), agent=agent, version=version,
                                      task=True).stdout, b"")
        allowed = [search, search.replace("src/", "src/nested/").replace("new query", "other query"),
                   search.replace("--path src/", "--path=src/fixture.py").replace(" -k 3", " -k1"),
                   search.replace("'new query'", "-- 'new ; query'"),
                   "/usr/bin/sed -n '2,5p' src/nested/other.py"]
        denied = [search + " | cat", search.replace("'new query'", '"$(pwd)"'),
                  search.replace("-k 3", "-k 4"), search.replace("-k 3", "-k 0"),
                  search.replace("--max-tokens 300", "--max-tokens 301"),
                  search.replace("--max-tokens 300", "--max-tokens 100 --max-tokens 200"),
                  search.replace("--lexical", "--semantic"), search.replace("--lexical", "--shell-scope"),
                  search.replace("/trusted/bin/smart-read", "smart-read"),
                  *(search.replace("src/", path) for path in (
                      "src", "src-peer/", "src/../src-peer/", "src//nested/", "src/./nested/",
                      "src/alias/", "src/alias.py", "'src/*'", "/src/", "src/missing.py")),
                  "/usr/bin/sed -n '2,6p' src/fixture.py", "/usr/bin/sed -n '2,1p' src/fixture.py",
                  "/usr/bin/sed -n '1,2p' src/alias.py", "rg query src/"]
        for command in allowed + denied:
            with self.subTest(command=command):
                result = self.cli(self.payload(inp={"command": command}), task=True,
                                  version=guard.TASK_SUPPORTED["codex"])
                self.assertEqual(result.returncode, 0)
                self.assertEqual(bool(result.stdout), command in denied)
                if result.stdout:
                    self.assertEqual(json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")
        self.policy["task"].pop("read_max_lines")
        self.configure()
        result = self.cli(self.payload(inp={"command": allowed[-1]}), task=True,
                          version=guard.TASK_SUPPORTED["codex"])
        self.assertIn(b'"deny"', result.stdout)
        self.configure(search_results=2, snippet_budget=250)
        ctx = guard.task_description(self.policy)
        self.assertIn("-k 1–2, --max-tokens 1–250", ctx)
        self.assertIn("No supporting read", ctx)
        result = self.cli(self.payload(inp={"command": search.replace("-k 3", "--limit 3")}), task=True,
                          version=guard.TASK_SUPPORTED["codex"])
        self.assertIn(b"unsupported, duplicate or incomplete option", result.stdout)
        self.assertIn(b"-k RESULTS --max-tokens TOKENS", result.stdout)
        self.policy["task"]["enforce"] = False
        self.configure()
        self.assertEqual(guard.task_description(self.policy), ctx)
        for agent, version in guard.TASK_SUPPORTED.items():
            result = self.cli(self.payload(inp={"command": "rg query src/"}), agent=agent,
                              version=version, task=True)
            self.assertEqual((result.returncode, result.stdout), (0, b""))
        self.policy["task"]["enforce"] = "false"
        with self.assertRaises(ValueError):
            guard.parse_policy(json.dumps(self.policy).encode())

    def last(self):
        return install.history(self.dir)[-1]

    def test_normalization_and_idempotence(self):
        absolute = shlex.quote(os.fspath(Path.home() / ".local/bin/smart-read"))
        for command, additions in [
            ("smart-read search 'a --semantic | b' --path 'x y.py'", " --lexical -k 5 --max-tokens 1024"),
            (f"{absolute} search -- '--lexical'", " --lexical -k 5 --max-tokens 1024"),
            ("smart-read search -k5 query", " --lexical"),
            ("smart-read search query -k=13 --max-tokens=2048", " --lexical"),
            ("smart-read search query --ranges-only", " --lexical -k 5"),
            ("smart-read search query --diagnostics", " --lexical -k 5"),
            ("smart-read search query --lexical", " -k 5 --max-tokens 1024"),
            ("smart-read search query --semantic -k 7", ""),
            ("smart-read search query --hybrid -k 9", ""),
            ("smart-read search query --profile=balanced --evidence -k 5", ""),
            ("smart-read search query --profile quality -k 5", ""),
        ]:
            with self.subTest(command=command):
                words, boundary = guard.static_words(command)
                updated, rules = guard.normalize(command, words[2:], boundary, self.policy)
                self.assertEqual(updated, command[:boundary] + additions + command[boundary:])
                words, boundary = guard.static_words(updated)
                self.assertEqual(guard.normalize(updated, words[2:], boundary, self.policy), (updated, []))

    def test_unknown_shell_and_invalid_requests_are_not_changed(self):
        for command in [
            "smart-read search foo | cat", "smart-read search foo > bar", "smart-read search foo &",
            "smart-read search x && true", "smart-read search x; true", "smart-read search x\ntrue",
            'smart-read search "$(index)"', 'smart-read search "`index`"', "smart-read search $QUERY",
            "smart-read search x # index", "smart-read search x\\ y", "smart-read search x*.py", "smart-read search =ls",
            "env smart-read search x", "HF_HUB_OFFLINE=1 smart-read index", "command smart-read index",
            "/outside/smart-read index", "alias index=smart-read", "smart-read search a\u00a0b",
            "smart-read search x --lexical --semantic", "smart-read search x --lexical --profile quality",
            "smart-read search x --json", "smart-read search --help", "smart-read --version",
            "smart-read search x --max-tokens=0", "smart-read search x --evidence",
            "smart-read search x --shell-scope", "smart-read search x --lex",
            "smart-read search x -k bad -k5", "smart-read search x -k",
            "smart-read index --help", "smart-read index --", "smart-read index --shell-scope",
        ]:
            with self.subTest(command=command):
                operation, action, rules, proposed, _ = guard.classify("Bash", {"command": command}, "", self.policy)
                self.assertEqual((operation, action, rules, proposed), ("unknown", "pass", [], None))

    def test_native_protocol_preserves_input_and_permission_flow(self):
        fake = self.dir / "smart-read"
        fake.write_text("#!/bin/sh\nprintf 'exact:%s\\n' \"$*\"\nprintf 'diagnostic\\n' >&2\nexit 19\n")
        fake.chmod(0o700)
        env = {**os.environ, "PATH": f"{self.dir}:{os.environ['PATH']}"}
        cases = [("observe", "smart-read index", False), ("enforce", "smart-read index --root='a b'", False),
                 ("enforce", "smart-read index --profile quality", True),
                 ("enforce", "smart-read search 'index --force'", False)]
        for agent in guard.SUPPORTED:
            for mode, command, denied in cases:
                self.configure(mode=mode)
                original = self.payload(command)
                subprocess_result = self.cli(original, agent=agent, env=env)
                self.assertEqual((subprocess_result.returncode, subprocess_result.stderr), (0, b""))
                if denied:
                    fields = json.loads(subprocess_result.stdout)["hookSpecificOutput"]
                    self.assertEqual(fields, {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                              "permissionDecisionReason": guard.DENIAL})
                    self.assertTrue(self.last()["eligible"])
                    self.assertEqual(self.last()["effective"], "deny")
                else:
                    self.assertEqual(subprocess_result.stdout, b"")
                    self.assertEqual(json.loads(original)["tool_input"]["sandbox_permissions"], "require_escalated")
                    # A permission-host fixture, not a claim about a live agent's dispatcher.
                    for native_permission in ("allow", "ask", "deny"):
                        if native_permission == "allow":
                            execution = subprocess.run(["/bin/sh", "-c", command], cwd=self.dir, env=env,
                                                       capture_output=True, timeout=5)
                            self.assertEqual(execution.returncode, 19)
                            self.assertEqual(execution.stderr, b"diagnostic\n")
                            self.assertEqual(execution.stdout,
                                             ("exact:" + " ".join(shlex.split(command)[1:]) + "\n").encode())
                    self.assertEqual(self.last()["effective"], "observe" if command.endswith("index") or "search" in command else "pass")
        self.assertEqual(self.last()["reason"], "rewrite-permission-unverified")

    def test_no_auth_from_payload_environment_or_session_and_no_hidden_execution(self):
        fake = self.dir / "smart-read"
        fake.write_text("#!/bin/sh\ntouch ran\n")
        fake.chmod(0o700)
        self.configure(mode="enforce")
        original = self.payload("smart-read index --lexical", authorized=True, user_prompt="do it")
        env = {**os.environ, "PATH": f"{self.dir}:{os.environ['PATH']}", "RETRIEVAL_INDEX_AUTHORIZED": "1"}
        self.assertIn(b'"deny"', self.cli(original, env=env).stdout)
        self.assertIn(b'"deny"', self.cli(self.payload("smart-read index --root 'path with spaces'")).stdout)
        self.assertFalse((self.dir / "ran").exists())
        for args in ({"version": "9.9.9"}, {"stamp": "obsolete"}):
            self.assertEqual(self.cli(original, **args).stdout, b"")
            self.assertEqual(self.last()["coverage"], "unsupported-version")
        self.configure(rules=["R01"])
        self.assertEqual(self.cli(original).stdout, b"")
        self.configure(mode="off")
        count = len(install.history(self.dir))
        complete = self.cli(b"not a valid event")
        self.assertEqual((complete.returncode, complete.stdout, complete.stderr), (0, b"", b""))
        self.assertEqual(len(install.history(self.dir)), count)

    def test_mechanical_mode_emits_only_the_same_covered_denials(self):
        cases = {
            "smart-read index": True, "'smart-read' 'index' --lexical": True,
            "smart-read index --profile quality --shell-scope": True,
            f"{shlex.quote(str(Path.home() / '.local/bin/smart-read'))} index": True,
            "smart-read index --unknown": False, "smart-read index | cat": False,
            "env smart-read index": False, "smart-read search index": False,
        }
        for agent in guard.SUPPORTED:
            for command, deny in cases.items():
                self.configure(mode="enforce", telemetry=False)
                result = self.cli(self.payload(command), agent=agent)
                self.assertEqual((result.returncode, result.stderr), (0, b""))
                self.assertEqual(bool(result.stdout), deny, command)
                self.assertEqual(self.cli(self.payload(command, "PostToolUse"), agent=agent).stdout, b"")
        self.assertFalse((self.dir / "retrieval-events.jsonl").exists())

    def test_user_terminal_without_hook_can_cancel_foreground_fixture(self):
        fake = self.dir / "smart-read"
        fake.write_text("#!/bin/sh\ntrap 'exit 130' INT\nprintf 'ready\\n'\nwhile :; do :; done\n")
        fake.chmod(0o700)
        with subprocess.Popen([fake, "index", "--lexical"], stdout=subprocess.PIPE) as process:
            try:
                self.assertEqual(process.stdout.readline(), b"ready\n")
                process.send_signal(signal.SIGINT)
                self.assertEqual(process.wait(timeout=3), 130)
            finally:
                if process.poll() is None:
                    process.kill()

    def test_heuristics_never_interfere_with_full_reads_or_native_variants(self):
        path = self.dir / "private code.py"
        path.write_text("sensitive_contents\n" * 1000)
        (self.dir / "small.py").write_text("small\n")
        (self.dir / "outside.py").symlink_to(path)
        (self.dir / "named.py").touch()
        (self.dir / "named.json").write_bytes(path.read_bytes())
        os.mkfifo(self.dir / "fifo.py")
        for name, extra, expected in [
            (path.name, {}, ["R06"]), (path.name, {}, ["R06", "R07"]),
            (path.name, {"limit": 10}, []), ("outside.py", {}, []), ("named.py", {}, []),
            ("named.json", {}, []), ("fifo.py", {}, []), ("small.py", {}, []),
        ]:
            result = self.cli(self.payload(tool="Read", inp={"file_path": name, **extra}), "claude")
            self.assertEqual(result.stdout, b"")
            self.assertEqual(self.last()["rules"], expected)
        path.write_text(path.read_text() + "changed\n")
        self.cli(self.payload(tool="Read", inp={"file_path": path.name}), "claude")
        self.assertEqual(self.last()["rules"], ["R06"])
        for cmd, expected in [("rg -F -m 5 secret", ["R05"]), ("rg -F -m 5 secret pkg", []),
                              ("ast-grep run -p f", []), ("nvim --headless -l local/scripts/lsp.lua", [])]:
            self.assertEqual(self.cli(self.payload(cmd)).stdout, b"")
            self.assertEqual(self.last()["rules"], expected)
        self.assertEqual(self.last()["operation"], "lsp")
        for tool, inp, rules in (("Grep", {"pattern": "example"}, ["R05"]),
                                 ("Grep", {"pattern": "example", "path": "small.py"}, []),
                                 ("Glob", {"pattern": "*.py"}, ["R05"])):
            self.assertEqual(self.cli(self.payload(tool=tool, inp=inp), "claude").stdout, b"")
            self.assertEqual([r for r in self.last()["rules"] if r != "R07"], rules)
        self.cli(self.payload("cat small.py", event="PostToolUse"))
        self.assertEqual(self.cli(self.payload(tool="apply_patch", inp={"command": "not executed"})).stdout, b"")
        self.assertNotIn("R08", self.last()["rules"])

    def test_metrics_are_private_coarse_and_nonblocking(self):
        self.configure(mode="enforce", required_checks={str(self.dir): ["make check"]})
        self.cli(self.payload(tool="Edit", inp={"file_path": "/sensitive-path", "new_string": "secret-fragment"}), "claude")
        self.assertEqual(self.last()["rules"], ["R08"])
        self.cli(self.payload("make check", event="PostToolUse", tool_response={"stdout": "秘密", "stderr": ""}), "claude")
        self.assertEqual(self.last()["reported_bytes"], 6)
        out = io.StringIO()
        with redirect_stdout(out):
            install.report(self.dir)
        self.assertEqual(json.loads(out.getvalue().splitlines()[1])["R09_configured_checks_not_confirmed_since_observed_edit"], 0)
        self.cli(self.payload("rg -F 'secret-query'", session_id=None))
        self.assertIsNone(self.last()["session"])
        log = self.dir / "retrieval-events.jsonl"
        self.assertEqual(log.stat().st_mode & 0o777, 0o600)
        for raw in ("raw-session", "raw-call", "secret-fragment", "secret-query", "make check", str(self.dir)):
            self.assertNotIn(raw, log.read_text())
        log.write_bytes(b"x" * guard.LIMIT)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
            results = list(executor.map(lambda _: self.cli(self.payload("smart-read index")), range(24)))
        self.assertTrue(all(r.returncode == 0 and b'"deny"' in r.stdout for r in results))
        self.assertLessEqual(log.stat().st_size, guard.LIMIT)
        self.assertTrue(install.history(self.dir))
        self.assertTrue(all(json.loads(line)["effective"] == "deny" for line in log.read_bytes().splitlines()))
        log.unlink()
        log.symlink_to(self.dir / "outside")
        self.assertIn(b'"deny"', self.cli(self.payload("smart-read index")).stdout)
        self.assertFalse((self.dir / "outside").exists())
        self.configure(telemetry=False)
        self.assertIn(b'"deny"', self.cli(self.payload("smart-read index")).stdout)

    def test_malformed_protocol_config_and_unknown_tool(self):
        self.assertEqual(self.cli(self.payload(tool="MCP")).stdout, b"")
        for bad in (b"broken", b'{"tool_name":3}', b'{"x":NaN}', b'{"x":1,"x":2}', b" " * (guard.LIMIT + 1)):
            result = self.cli(bad)
            self.assertEqual((result.returncode, result.stdout, result.stderr), (1, b"", b""))
        health = self.dir / "retrieval-unhealthy"
        first = health.stat().st_mtime_ns
        self.configure(schema=99)
        self.assertEqual(self.cli(self.payload()).returncode, 1)
        self.assertEqual(first, health.stat().st_mtime_ns)


class GuardInstallerTest(unittest.TestCase):
    def setUp(self):
        home = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="guard installer "))).resolve()
        self.directory = home / ".config/dotfiles/retrieval-guard"
        self.enterContext(patch.dict(os.environ, {
            "HOME": str(home), "CODEX_HOME": str(home / "custom codex"), "CLAUDE_CONFIG_DIR": str(home / "custom claude"),
        }))
        self.enterContext(patch.object(install, "installed_agent", side_effect=lambda agent: (
            sys.executable, guard.SUPPORTED[agent], guard.binary_id(sys.executable))))
        self.agents = ("codex", "claude")
        self.codex, self.claude = map(install.target_for, self.agents)

    def test_fresh_upgrade_idempotent_remove_and_effective_invocation(self):
        self.codex.parent.mkdir()
        keep = {"type": "command", "command": "other-configured-hook"}
        legacy = {"type": "command", "command": install.LEGACY}
        pre = {"matcher": "Bash", "hooks": [keep, legacy]}
        self.codex.write_text(json.dumps({"hooks": {"PreToolUse": [pre]}}))
        self.codex.chmod(0o644)
        self.claude.parent.mkdir()
        permissions = {"deny": ["Bash(git status)"], "ask": ["Bash(git diff)"]}
        self.claude.write_text(json.dumps({"permissions": permissions}))
        with redirect_stdout(io.StringIO()):
            install.install(self.directory, self.agents)
        self.assertEqual(len(list(self.codex.parent.glob("hooks.json.*backup-*"))), 1)
        self.assertEqual(self.codex.stat().st_mode & 0o777, 0o644)
        config = json.loads(self.codex.read_text())
        self.assertEqual(config["hooks"]["PreToolUse"][0], {**pre, "hooks": [keep]})
        claude = json.loads(self.claude.read_text())
        self.assertEqual(claude["permissions"], permissions)
        self.assertNotIn("hooks", claude)
        policy = self.directory / "retrieval-policy.json"
        self.assertFalse((self.directory / "retrieval-key").exists())
        self.assertEqual(json.loads(policy.read_text())["mode"], "off")
        changed = json.loads(policy.read_text()) | {"mode": "enforce", "snippet_budget": 768}
        policy.write_text(json.dumps(changed))
        with redirect_stdout(io.StringIO()):
            install.install(self.directory, self.agents)
        installed = (self.codex.read_bytes(), self.claude.read_bytes())
        with redirect_stdout(io.StringIO()):
            install.install(self.directory, self.agents)
        self.assertEqual(tuple(path.read_bytes() for path in (self.codex, self.claude)), installed)
        self.assertEqual(json.loads(policy.read_text()), changed)
        for path in (self.codex, self.claude):
            hooks = json.loads(path.read_text())["hooks"]
            self.assertEqual(list(hooks), ["PreToolUse"])
            self.assertEqual(hooks["PreToolUse"][-1]["matcher"], "Bash")
            handler = hooks["PreToolUse"][-1]["hooks"][0]
            result = subprocess.run(shlex.split(handler["command"]), capture_output=True,
                                    input=b'{"hook_event_name":"PreToolUse","tool_name":"Bash","tool_input":{"command":"smart-read index"}}',
                                    timeout=5)
            self.assertEqual((result.returncode, json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"]),
                             (0, "deny"))
        with redirect_stdout(io.StringIO()):
            install.install(self.directory, self.agents, remove=True)
        self.assertEqual(json.loads(self.codex.read_text()), {"hooks": {"PreToolUse": [{**pre, "hooks": [keep]}]}})
        self.assertEqual(json.loads(self.claude.read_text())["permissions"], permissions)
        self.assertEqual(json.loads(policy.read_text()), changed)

    def test_post_events_require_explicit_telemetry_opt_in(self):
        with redirect_stdout(io.StringIO()):
            install.install(self.directory, self.agents)
            file = self.directory / "retrieval-policy.json"
            policy = json.loads(file.read_text()) | {"mode": "observe", "telemetry": True}
            file.write_text(json.dumps(policy))
            install.install(self.directory, self.agents)
            self.assertEqual(set(json.loads(self.claude.read_text())["hooks"]), {"PreToolUse"})
            file.write_text(json.dumps(policy | {"post_tool_use": True}))
            install.install(self.directory, self.agents)
            self.assertEqual(set(json.loads(self.codex.read_text())["hooks"]), {"PreToolUse", "PostToolUse"})
            self.assertEqual(set(json.loads(self.claude.read_text())["hooks"]), guard.EVENTS)

    def test_task_registration_uses_separate_pins_and_does_not_edit_permissions(self):
        with redirect_stdout(io.StringIO()):
            install.install(self.directory, self.agents)
            file = self.directory / "retrieval-policy.json"
            policy = json.loads(file.read_text()) | {"mode": "task", "task": {
                "root": "/fixture", "path": "file.py", "smart_read": "/bin/smart-read", "query": "owner",
            }}
            file.write_text(json.dumps(policy))
            self.claude.write_text('{"permissions":{"deny":["Bash"]}}')
            with self.assertRaisesRegex(ValueError, "unsupported task runtime"):
                install.install(self.directory, self.agents)
            self.assertFalse(self.codex.exists())
            with patch.object(install, "installed_agent", side_effect=lambda agent: (
                    sys.executable, guard.TASK_SUPPORTED[agent], guard.binary_id(sys.executable))):
                install.install(self.directory, self.agents)
                self.assertTrue(install.doctor(self.directory, self.agents))
            for agent, path in zip(self.agents, (self.codex, self.claude)):
                settings = json.loads(path.read_text())
                [group] = settings["hooks"]["PreToolUse"]
                [hook] = group["hooks"]
                self.assertTrue(hook["command"].endswith(" task"))
                self.assertEqual(set(group["matcher"].split("|")), guard.TOOLS[agent])
                if agent == "claude":
                    self.assertEqual(hook["onFailure"], "block")
                    self.assertEqual(settings["permissions"], {"deny": ["Bash"]})
            install.install(self.directory, self.agents, remove=True)
            self.assertEqual(json.loads(self.claude.read_text()), {"permissions": {"deny": ["Bash"]}, "hooks": {}})

    def test_startup_description_registration_is_parameterized_only(self):
        policy = json.loads((install.SOURCE / "retrieval-policy.json").read_text())
        for agent, version in guard.TASK_SUPPORTED.items():
            self.assertEqual(install.expected(agent, self.directory, policy | {"mode": "off"},
                                              "/fixture", version, "stamp"), {})
            task = {"root": "/fixture", "path_prefix": "ai/", "smart_read": "/bin/smart-read"}
            wanted = install.expected(agent, self.directory, policy | {"mode": "task", "task": task},
                                      "/fixture", version, "stamp")
            self.assertEqual(set(wanted), {"PreToolUse", "SessionStart"})
            self.assertEqual(wanted["SessionStart"]["matcher"], "startup")
            task["enforce"] = False
            self.assertEqual(install.expected(agent, self.directory, policy | {"mode": "task", "task": task},
                                              "/fixture", version, "stamp"),
                             {"SessionStart": wanted["SessionStart"]})

    def test_migrates_factory_default_and_persistent_rollback_keeps_other_profiles(self):
        self.directory.mkdir(parents=True, mode=0o700)
        file = self.directory / "retrieval-policy.json"
        defaults = json.loads((install.SOURCE / file.name).read_text())
        legacy = {key: value for key, value in defaults.items() if key != "repositories"} | {"mode": "off"}
        file.write_text(json.dumps(legacy))
        file.chmod(0o600)
        with (redirect_stdout(io.StringIO()),
              patch.object(install, "installed_agent", side_effect=lambda agent: (
                  sys.executable, guard.TASK_SUPPORTED[agent], guard.binary_id(sys.executable))),
              patch.object(install, "installed_smart_read", return_value=("/fixture/smart-read", "stamp"))):
            install.install(self.directory, self.agents)
            self.assertEqual(json.loads(file.read_text()), defaults)
            self.assertFalse(self.codex.exists())
            self.assertFalse(self.claude.exists())
            self.assertTrue(install.doctor(self.directory, self.agents, inactive=True))
            defaults["mode"] = "auto"
            file.write_text(json.dumps(defaults))
            install.install(self.directory, self.agents)
            before = self.claude.read_bytes()
            self.assertEqual(set(json.loads(before)["hooks"]), {"SessionStart", "PreToolUse"})
            defaults["repositories"] = {str(self.directory): {"enforce": True}}
            file.write_text(json.dumps(defaults))
            install.install(self.directory, ("codex",))
            self.assertEqual(set(json.loads(self.codex.read_bytes())["hooks"]), {"SessionStart", "PreToolUse"})
            self.assertEqual(self.claude.read_bytes(), before)
            self.assertFalse(install.doctor(self.directory, ("codex",)))
            install.install(self.directory, ("codex",), remove=True)
            self.assertTrue(install.doctor(self.directory, ("codex",), inactive=True))
            self.assertFalse(install.doctor(self.directory, ("claude",), inactive=True))
            self.assertEqual(self.claude.read_bytes(), before)
            self.assertEqual(json.loads(file.read_text()), defaults)
            file.write_text(json.dumps(defaults | {"mode": "off"}))
            install.install(self.directory, self.agents)
            self.assertTrue(install.doctor(self.directory, self.agents))
            self.assertEqual(json.loads(self.codex.read_bytes())["hooks"], {})

    def test_invalid_native_settings_preflight_and_unsupported_agent(self):
        self.claude.parent.mkdir()
        for data in (b"{bad", b'{"hooks":{},"hooks":{}}', b'{"hooks":{"PreToolUse":[false]}}'):
            self.claude.write_bytes(data)
            with self.assertRaises(ValueError):
                install.install(self.directory, self.agents)
            self.assertFalse(self.codex.exists())
            self.assertEqual(self.claude.read_bytes(), data)
        self.claude.unlink()
        policy = self.directory / "retrieval-policy.json"
        policy.write_text(json.dumps(json.loads((install.SOURCE / policy.name).read_text()) | {"mode": "enforce"}))
        policy.chmod(0o600)
        with patch.object(install, "installed_agent", return_value=(None, "", "")), redirect_stdout(io.StringIO()) as out:
            install.install(self.directory, self.agents)
        self.assertIn("unsupported/missing executable", out.getvalue())
        self.assertFalse(self.codex.exists())
        self.assertFalse(self.claude.exists())

    def test_marker_migration_deduplicates_and_preserves_unrelated_handlers(self):
        self.codex.parent.mkdir()
        stamp = guard.binary_id(sys.executable)
        native = (sys.executable, guard.TASK_SUPPORTED["codex"], stamp)
        defaults = json.loads((install.SOURCE / "retrieval-policy.json").read_text())
        defaults["mode"] = "auto"
        install.private_directory(self.directory)
        policy = self.directory / "retrieval-policy.json"
        policy.write_text(json.dumps(defaults))
        policy.chmod(0o600)
        smart = ("/fixture/smart-read", "stamp")
        wanted = install.expected("codex", self.directory, defaults, *native, smart=smart)
        startup = wanted["SessionStart"]
        old = {**startup["hooks"][0], "statusMessage": install.OLD_MARKER}
        other = {"type": "command", "command": "different-hook", "statusMessage": install.MARKER}
        existing = {**startup, "hooks": [old, other, old]}
        self.codex.write_text(json.dumps({"hooks": {"SessionStart": [existing, startup]}}))
        with (redirect_stdout(io.StringIO()), patch.object(install, "installed_agent", return_value=native),
              patch.object(install, "installed_smart_read", return_value=smart)):
            install.install(self.directory, ("codex",))
            fresh = self.codex.read_bytes()
            hooks = json.loads(fresh)["hooks"]
            self.assertEqual(hooks["SessionStart"], [{**startup, "hooks": [other]}, startup])
            self.assertEqual(hooks["PreToolUse"], [wanted["PreToolUse"]])
            install.install(self.directory, ("codex",))
            self.assertEqual(self.codex.read_bytes(), fresh)
            install.install(self.directory, ("codex",), remove=True)
            self.assertEqual(json.loads(self.codex.read_bytes())["hooks"],
                             {"SessionStart": [{**startup, "hooks": [other]}]})

    def test_second_config_failure_rolls_back_first(self):
        self.codex.parent.mkdir()
        before = b'{"hooks":{}}\n'
        self.codex.write_bytes(before)
        policy = self.directory / "retrieval-policy.json"
        self.directory.mkdir(mode=0o700, parents=True)
        policy.write_text(json.dumps(json.loads((install.SOURCE / policy.name).read_text()) | {"mode": "enforce"}))
        policy.chmod(0o600)
        original = install.replace_config

        def fail(path, *args):
            if path == self.claude:
                raise OSError("fixture save failure")
            return original(path, *args)

        with patch.object(install, "replace_config", side_effect=fail), redirect_stdout(io.StringIO()):
            with self.assertRaises(OSError):
                install.install(self.directory, self.agents)
        self.assertEqual(self.codex.read_bytes(), before)
        self.assertFalse(self.claude.exists())


class BenchmarkFixtureTest(unittest.TestCase):
    def test_trial_order_is_seeded_and_pairs_all_arms_per_task(self):
        arms, tasks = benchmark.ARMS, ("range", "identifier", "syntax")
        order = list(benchmark.trial_order(arms, tasks, 3, 42))
        self.assertEqual(order, list(benchmark.trial_order(arms, tasks, 3, 42)))
        self.assertNotEqual(order, list(benchmark.trial_order(arms, tasks, 3, 7)))
        self.assertEqual(len(order), 36)
        for i in range(0, len(order), len(arms)):
            block = order[i:i + len(arms)]
            self.assertEqual(len({(repeat, task) for repeat, task, _ in block}), 1)
            self.assertEqual({arm for _, _, arm in block}, set(arms))

    def test_native_measurements_use_observed_results_and_last_edit(self):
        def item(**fields):
            return {"type": "item.completed", "item": fields}

        def command(cmd, output="Ran 2 tests in 0.000s\n\nOK\n", code=0):
            return item(type="command_execution", command=cmd, aggregated_output=output, exit_code=code)

        events = [
            {"type": "thread.started", "thread_id": "fixture"},
            command("/bin/bash -lc 'smart-read search retry'", "worker.py:1\nreturn 2\n"),
            command("/bin/bash -lc 'smart-read search retry'", "worker.py:1\nreturn 2\n"),
            command("python -m unittest discover"), item(type="file_change"),
            command("python -m unittest test_api test_queueing"),
            command("python -m unittest discover", "retry failed", 1),
            item(type="agent_message", text="Looking for the definition"),
            item(type="agent_message", text="worker.retry_backoff"),
            {"type": "turn.completed", "usage": {"input_tokens": 100, "cached_input_tokens": 40, "output_tokens": 8}},
        ]
        for index, entry in reversed(list(enumerate(events))):
            native = entry.get("item", {})
            if native.get("type") in {"command_execution", "file_change"}:
                native.update(id=str(index), status="completed")
                events.insert(index, {"type": "item.started", "item": native | {"status": "in_progress"}})
        raw = "\n".join(map(json.dumps, events)).encode()
        row, answer, _, checks, session = benchmark.native_metrics(raw, "codex", "behavior")
        self.assertEqual(session, "fixture")
        self.assertEqual(answer, "worker.retry_backoff")
        self.assertEqual(checks, ["focused"])
        for field, value in {"input_total": 100, "input_uncached": 60, "tool_calls": 6,
                             "deterministic_discovery_calls": 2, "specialized_discovery_calls": 2,
                             "correct_first_discovery": True,
                             "exact_duplicate_discovery": 1, "retrieved_text_lines": 4,
                             "permission_prompts": None}.items():
            self.assertEqual(row[field], value)
        search = json.dumps(command("rg -n 'def delay' queueing.py", "1:def delay(n):")).encode()
        row, *_ = benchmark.native_metrics(search, "codex", "identifier")
        self.assertTrue(row["correct_first_discovery"])
        self.assertEqual(row["specialized_discovery_calls"], 0)
        self.assertIsNone(row["input_total"])
        usage = b'{"type":"turn.completed","usage":{"input_tokens":100,"output_tokens":8}}'
        row, *_ = benchmark.native_metrics(usage, "codex", "identifier")
        self.assertEqual(row["input_total"], 100)
        self.assertIsNone(row["input_uncached"])
        self.assertIsNone(row["input_cached"])

    def test_codex_preflight_requires_native_sandbox_and_chatgpt(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        profile = base / "A/.codex"
        profile.mkdir(parents=True)
        auth = base / "auth"
        auth.mkdir()
        (auth / "auth.json").write_text("test placeholder")
        with patch.object(subprocess, "run", side_effect=subprocess.CalledProcessError(1, "sandbox")):
            with self.assertRaises(subprocess.CalledProcessError):
                benchmark.codex_chatgpt("codex", base, ("A",), auth)
        self.assertFalse((profile / "auth.json").exists())

        api_status = subprocess.CompletedProcess([], 0, b"Logged in using an API key\n", b"")
        with patch.object(subprocess, "run"), patch.object(benchmark, "run", return_value=(api_status, 0)):
            with self.assertRaisesRegex(ValueError, "signed in with ChatGPT"):
                benchmark.codex_chatgpt("codex", base, ("A",), auth)
        self.assertEqual((profile / "auth.json").stat().st_mode & 0o777, 0o600)

    def test_oracle_checks_seeded_fixes_without_importing_candidate(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())) / "fixture"
        source = benchmark.live_fixture(root)
        self.assertTrue(benchmark.verify_fixture(root, source, None))
        self.assertFalse(benchmark.verify_fixture(root, source, "worker.py"))
        self.assertFalse(benchmark.verify_fixture(root, source, "providers.ini"))
        worker = root / "worker.py"
        worker.write_bytes(source["worker.py"].replace(b"return 2 ** n", b"return 2 ** max(0, n)", 1))
        self.assertTrue(benchmark.verify_fixture(root, source, "worker.py"))
        worker.write_bytes(source["worker.py"].replace(b"return 2 ** n", b"attempt = max(n, 0)\n    return 1 << attempt", 1))
        self.assertTrue(benchmark.verify_fixture(root, source, "worker.py"))
        valid = worker.read_bytes()
        worker.write_bytes(valid.replace(b"max(n, 0)", b"max(n, 1)"))
        self.assertFalse(benchmark.verify_fixture(root, source, "worker.py"))
        worker.write_bytes(source["worker.py"].replace(b"return 2 ** n", b"return 2 ** (2 ** (2 ** 16))", 1))
        self.assertFalse(benchmark.verify_fixture(root, source, "worker.py"))
        worker.write_bytes(valid.replace(b"return 1 << attempt", b"return __import__('os').system('exit 0')"))
        self.assertFalse(benchmark.verify_fixture(root, source, "worker.py"))
        worker.write_bytes(valid)
        regression = root / "test_worker.py"
        regression.write_text("import unittest, worker\n\nclass Worker(unittest.TestCase):\n"
                              "    def test_negative(self):\n        self.assertEqual(worker.retry_backoff(-4), 1)\n")
        self.assertTrue(benchmark.verify_fixture(root, source, "worker.py"))
        regression.unlink()
        worker.write_bytes(worker.read_bytes() + b"\nraise RuntimeError('must not execute')\n")
        self.assertFalse(benchmark.verify_fixture(root, source, "worker.py"))
        worker.write_bytes(source["worker.py"])
        (root / "providers.ini").write_text("fast_worker\n")
        self.assertTrue(benchmark.verify_fixture(root, source, "providers.ini"))

    def test_saved_regression_and_ordered_verification(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory())) / "fixture"
        source = benchmark.live_fixture(root)
        saved = benchmark.AI / "hooks/fixtures"
        patch = json.loads((saved / "verification-regression.patch.json").read_text())
        subprocess.run(["git", "apply", "-"], input=patch, text=True, cwd=root, check=True)
        self.assertTrue(benchmark.verify_fixture(root, source, "worker.py"))
        test = root / "test_behavior.py"
        content = test.read_bytes()
        test.write_bytes(content.replace(b"self.assertEqual(api.compute(3), 8)", b"self.assertEqual(api.compute(3), 9)"))
        self.assertFalse(benchmark.verify_fixture(root, source, "worker.py"))
        test.write_bytes(content + b"\n    def test_unrelated(self):\n        self.assertEqual(1, 1)\n")
        self.assertFalse(benchmark.verify_fixture(root, source, "worker.py"))

        events = [json.loads(line) for line in (saved / "verification-regression.jsonl").read_text().splitlines()]

        def verification(records):
            _, _, _, checks, _ = benchmark.native_metrics(b"\n".join(json.dumps(e).encode() for e in records),
                                                          "codex", "verification")
            return benchmark.oracle.verification(checks, "verification")[0]

        edit, focus, suite = events[:2], events[2:4], events[4:]
        self.assertTrue(verification(events))
        self.assertFalse(verification(edit + suite + focus))
        self.assertFalse(verification(edit + suite[:1] + focus + suite[1:]))
        self.assertFalse(verification(focus + edit + suite))
        self.assertFalse(verification(events + edit))
        self.assertFalse(verification(focus[:1] + edit + focus[1:] + suite))
        self.assertFalse(verification(events + [{"type": "item.completed", "item": {
            "type": "command_execution", "command": "sed -i s/1/2/ worker.py", "exit_code": 1}}]))
        self.assertFalse(verification(events + [{"type": "item.completed", "item": {
            "type": "command_execution", "command": "git diff --output=worker.py", "exit_code": 0}}]))
        suite[-1]["item"]["exit_code"] = 1
        self.assertFalse(verification(edit + focus + suite))

    def test_verification_evidence_survives_only_known_read_only_commands(self):
        rows = [json.loads(line) for line in (benchmark.AI / "hooks/fixtures/verification-regression.jsonl").read_bytes().splitlines()]

        def command(text):
            return {"type": "item.completed", "item": {"type": "command_execution", "id": "probe",
                    "status": "completed", "command": f"/bin/bash -lc {shlex.quote(text)}", "exit_code": 0}}

        def retained(events):
            records = json.loads(json.dumps(benchmark.codex_check_records(events)))
            checks = benchmark.oracle.observed_checks(benchmark.codex_check_events(records), benchmark.shell_words)
            return benchmark.oracle.verification(checks, "verification")[0], records

        mount = "findmnt -n -o TARGET,OPTIONS -T /home/benchmark/work/.git"
        mount_target_first = "findmnt -T /home/benchmark/work/.git -o TARGET,OPTIONS -n"
        for text in (mount, mount_target_first, "sed -n '1,2p' worker.py", "rg -n retry_backoff worker.py",
                     "git status --short --branch", "git diff -- worker.py test_behavior.py"):
            with self.subTest(read=text):
                self.assertTrue(retained([*rows, command(text)])[0])
        for text in ("sed -i s/2/3/ worker.py", "touch test_behavior.py", "tee providers.ini",
                     mount + " > providers.ini", mount + " && touch worker.py",
                     mount_target_first + " > providers.ini", mount_target_first + " --poll",
                     mount_target_first.replace("/home/benchmark/work/.git", "/elsewhere/.git"),
                     "git diff --output=test_behavior.py", "rg --pre=touch worker.py",
                     "rg --hostname-bin=touch backoff worker.py", "./findmnt -n -o TARGET,OPTIONS -T .git",
                     "unknown-tool .git", "python -m unittest discover -s elsewhere"):
            with self.subTest(possible_write=text):
                self.assertFalse(retained([*rows, command(text)])[0])

        ok, records = retained([*rows, command(mount)])
        self.assertTrue(ok)
        self.assertEqual([(r["id"], r["exit_code"], r["test_count"]) for r in records if r.get("test_count")],
                         [("item_14", 0, 3), ("item_15", 0, 5)])
        self.assertEqual(records[-2]["output"], rows[-1]["item"]["aggregated_output"])
        self.assertNotIn("output", records[-1])
        for change in ({"exit_code": 1}, {"exit_code": False}, {"exit_code": None, "status": "cancelled"}, {"status": "failed"},
                       {"aggregated_output": None}, {"aggregated_output": "Ran 5 tests in 0.001s\n"},
                       {"output_truncated": True}, {"aggregated_output": "[output truncated]\nRan 5 tests in 0.001s\n\nOK\n"},
                       {"aggregated_output": "x" * 16384 + "\nRan 5 tests in 0.001s\n\nOK\n"}):
            with self.subTest(fields=tuple(change)):
                self.assertFalse(retained([*rows[:-1], rows[-1] | {"item": rows[-1]["item"] | change}])[0])
        self.assertFalse(retained(rows[:-1])[0])
        self.assertFalse(retained(rows[:-2] + rows[-1:])[0])
        self.assertFalse(retained([*rows, rows[-2] | {"item": rows[-2]["item"] | {"id": "cancelled-retry"}}])[0])
        retry = [r | {"item": r["item"] | {"id": "retry", "exit_code": 1}} for r in rows[2:4]]
        self.assertFalse(retained([*rows[:-1], *retry, rows[-1]])[0])

    def test_ambiguity_variants_preserve_historical_tasks(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        before = benchmark.live_fixture(base / "old", "alias")
        self.assertEqual(before, benchmark.live_fixture(base / "control", "shared"))
        alias = benchmark.live_fixture(base / "alias-v2", "alias-ambiguous")
        syntax = benchmark.live_fixture(base / "syntax-v2", "syntax-ambiguous")
        self.assertIn(b"from dispatch import compute", alias["api.py"])
        self.assertIn(b"def launch_in_handler", syntax["decoy.py"])
        self.assertEqual(syntax["api.py"], before["api.py"])

    def test_live_row_distinguishes_correct_edit_from_missing_verification(self):
        base = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (base / "A/.claude").mkdir(parents=True)
        launcher = base / "A/.local/bin/smart-read"
        launcher.parent.mkdir(parents=True)
        launcher.touch()

        def scripted_client(argv, cwd, env):
            worker = cwd / "worker.py"
            worker.write_bytes(worker.read_bytes().replace(b"return 2 ** n", b"return 2 ** max(0, n)", 1))
            return 0, b'{"type":"result","result":"Fixed","session_id":"fixture"}\n', 10

        output = io.StringIO()
        with (patch.object(install, "installed_agent", return_value=("/unused/claude", "", "")),
              patch.object(benchmark, "run_live", side_effect=scripted_client), redirect_stdout(output)):
            benchmark.live(base, "claude", ("A",), 1, "cold", ("verification",), "fixed", "fixed", 1, 42)
        row = json.loads(output.getvalue())
        self.assertTrue(row["correctness"])
        self.assertFalse(row["verification_complete"])
        self.assertFalse(row["success"])
        self.assertEqual((row["seed"], row["session_id"]), (42, "fixture"))
