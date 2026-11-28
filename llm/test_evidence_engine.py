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


@unittest.skipUnless(shutil.which("git") and shutil.which("rg"), "Git and ripgrep required")
class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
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
                                env={**os.environ, **(extra_env or {})}, capture_output=True, text=True, timeout=30)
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


class RunTests(unittest.TestCase):
    def test_original_status_and_capture_limit(self):
        result = engine.run([sys.executable, "-c", "print('abcdefgh'); raise SystemExit(7)"], Path.cwd(), limit=4)
        self.assertEqual((result.code, result.stdout, result.clipped), (7, b"abcd", True))

    def test_timeout_is_not_success(self):
        result = engine.run([sys.executable, "-c", "import time; time.sleep(30)"], Path.cwd(), timeout=.1)
        self.assertIn("timed out", result.problem)
        self.assertNotEqual(result.code, 0)
