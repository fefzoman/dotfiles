import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import evidence_engine as engine
import evidence_state


@unittest.skipUnless(shutil.which("git") and shutil.which("rg"), "Git and ripgrep required")
class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        state = tempfile.TemporaryDirectory()
        self.addCleanup(state.cleanup)
        self.home = Path(state.name)
        self.git("init", "-q")
        self.write("lib.py", "import math\n\ndef deco(fn):\n    return fn\n\n@deco\ndef target(value):\n    return math.ceil(value)\n")
        self.write("worker.py", "from lib import target\n\ndef worker():\n    return target(1.1)\n")
        self.write("test_lib.py", "from lib import target\n\ndef test_target():\n    assert target(1.1) == 2\n")
        self.write("config.toml", 'handler = "target"\n')

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def write(self, name, contents):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(contents)
        return path

    def command(self, *args, expected=0, extra_env=None):
        result = subprocess.run([sys.executable, engine.__file__, "--repo", str(self.root), "--json", *args],
                                env={**os.environ, "XDG_STATE_HOME": str(self.home), **(extra_env or {})},
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def test_composite_cli_gathers_current_definition_references_and_test_read_only(self):
        before = {p.name: p.read_bytes() for p in self.root.glob("*") if p.is_file()}
        result = self.command("investigate", "--target", "target")
        self.assertEqual(result["schema_version"], 1)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["coverage"]["dynamic_references"], "unknown")
        rows = result["evidence"]
        self.assertEqual(rows[0]["snippet"], "@deco\ndef target(value):\n    return math.ceil(value)")
        self.assertTrue(any(row["kind"] == "caller" and row["path"] == "worker.py" for row in rows))
        self.assertTrue(any(row["kind"] == "test" and row["path"] == "test_lib.py" for row in rows))
        self.assertTrue(any(row["kind"] == "dependency" and row["snippet"] == "import math" for row in rows))
        self.assertTrue(any(row["kind"] == "config" and row["path"] == "config.toml" for row in rows))
        self.assertTrue(result["relationships"])
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.glob("*") if p.is_file()})

    def test_same_name_requires_disambiguation_and_file_line_resolves(self):
        self.write("other.py", "def target(value):\n    return value\n")
        result = self.command("locate", "--query", "target")
        self.assertEqual(result["status"], "needs_disambiguation")
        self.assertEqual([row["path"] for row in result["candidates"]], ["lib.py", "other.py"])
        resolved = self.command("locate", "--query", "lib.py:7")
        self.assertEqual(resolved["target"]["symbol"], "target")
        self.assertEqual(self.command("locate", "--query", "lib.py:0", expected=2)["status"], "invalid")

    def test_missing_semantic_tool_does_not_hide_text_fallback(self):
        with patch.object(engine.shutil, "which", return_value=None):
            result = engine.discover(self.root, "target", ".", True)
        self.assertTrue(any("Semantic references unavailable" in gap for gap in result["gaps"]))
        self.assertTrue(any(row["method"] == "rg+python-ast" for row in result["evidence"]))

    def test_missing_search_is_not_ordinary_negative_result(self):
        empty = self.write("empty/.keep", "").parent
        result = engine.Run(None, problem="unavailable: not found")
        with patch.object(engine, "run", return_value=result):
            report = engine.discover(self.root, "definitely_missing_12345", empty, False)
        self.assertEqual(report["status"], "blocked")
        self.assertIn("unavailable", report["runs"][0]["diagnostic"])
        self.assertTrue(report["gaps"])

    def test_untrusted_source_path_is_rejected(self):
        outside = self.root.parent / "outside.py"
        (self.root / "escape.py").symlink_to(outside)
        self.assertEqual(self.command("locate", "--query", "escape.py", expected=2)["status"], "invalid")
        self.assertEqual(self.command("locate", "--query", "target", "--path", ".git", expected=2)["status"], "invalid")

    @unittest.skipUnless(shutil.which("ast-grep"), "ast-grep required")
    def test_structured_non_python_definition(self):
        self.write("main.c", "int compute(void) {\n    return 42;\n}\n")
        row = self.command("locate", "--query", "compute")["target"]
        self.assertEqual((row["method"], row["start_line"], row["end_line"]), ("ast-grep outline", 1, 3))

    def test_session_delta_replay_and_retrieval_under_small_budget(self):
        result = self.command("investigate", "--target", "target", "--max-output-bytes", "1")
        session = result["session_id"]
        self.assertEqual(result["evidence"], [])
        self.assertGreater(result["omitted_evidence_count"], 0)
        listing = self.command("evidence", session)
        stored = self.command("evidence", session, listing["references"][0]["id"])
        self.assertIn("@deco", stored["evidence"][0]["snippet"])
        first = self.command("expand", session)
        self.assertTrue(first["evidence"])
        repeated = self.command("expand", session)
        self.assertEqual(repeated["evidence"], [])
        replay = self.command("expand", session, "--replay", "--include", "definition")
        self.assertEqual([row["kind"] for row in replay["evidence"]], ["definition"])
        self.assertTrue(self.command("status", session)["fresh"])
        state_folder = self.home / "engineering-evidence" / session
        self.assertEqual(state_folder.stat().st_mode & 0o777, 0o700)
        state_file = state_folder / "state.json"
        self.assertEqual(state_file.stat().st_mode & 0o777, 0o600)
        self.assertNotIn('"snippet"', state_file.read_text())

    def test_new_reference_and_uncommitted_change_invalidate_previous_evidence(self):
        result = self.command("investigate", "--target", "target")
        session, original = result["session_id"], result["evidence"][0]["id"]
        self.write("new_area/fresh.py", "from lib import target\n\nvalue = target(3)\n")
        self.assertEqual(self.command("status", session)["status"], "stale")
        self.assertEqual(self.command("evidence", session, original, expected=3)["status"], "blocked")
        delta = self.command("expand", session)
        self.assertTrue(any(row["path"] == "new_area/fresh.py" for row in delta["evidence"]))
        self.assertFalse(any(row["id"] == original for row in delta["evidence"]))
        module = self.root / "lib.py"
        stamp = module.stat()
        module.write_text(module.read_text().replace("math.ceil", "math.sqrt"))
        os.utime(module, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        self.assertEqual(self.command("status", session)["status"], "stale")
        self.assertIn("math.sqrt", self.command("expand", session)["evidence"][0]["snippet"])

    def test_overlapping_ranges_and_transitive_caller_are_preserved(self):
        self.write("service.py", "from worker import worker\n\ndef service():\n    return worker()\n")
        self.write("config.toml", 'handler = "target"\nschema = "target"\n')
        result = self.command("investigate", "--target", "target", "--caller-depth", "2",
                              "--max-output-bytes", "40000")
        rows = result["evidence"]
        self.assertTrue(any(row["kind"] == "caller" and row["path"] == "service.py" for row in rows))
        config = [row for row in rows if row["kind"] == "config"]
        self.assertEqual(len(config), 1)
        self.assertEqual(len(config[0]["additional_matches"]), 1)
        self.assertTrue(result["relationships"])

    def test_expiry_prunes_only_engine_owned_sessions(self):
        initial = self.command("investigate", "--target", "target")["session_id"]
        home = self.home / "engineering-evidence"
        session = home / initial
        note = home / "keep-me"
        note.write_text("not a session")
        expired = 1
        os.utime(session / "state.json", (expired, expired))
        os.utime(session, (expired, expired))
        self.command("investigate", "--target", "target")
        self.assertFalse(session.exists())
        self.assertTrue(note.exists())


class RunTests(unittest.TestCase):
    def test_original_status_and_capture_limit(self):
        result = engine.run([sys.executable, "-c", "print('abcdefgh'); raise SystemExit(7)"], Path.cwd(), limit=4)
        self.assertEqual((result.code, result.stdout, result.clipped), (7, b"abcd", True))

    def test_timeout_is_not_success(self):
        result = engine.run([sys.executable, "-c", "import time; time.sleep(30)"], Path.cwd(), timeout=.1)
        self.assertIn("timed out", result.problem)
        self.assertNotEqual(result.code, 0)
