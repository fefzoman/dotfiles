import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from run import run
from tasks import SOURCE, TARGET


class CandidateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        source = run("git", "show", "5188caf:ai/smart-read/smart_read.py", check=True).stdout
        (cls.root / "smart_read.py").write_text(source)
        patch = Path(__file__).with_name("candidate.patch").resolve()
        run("git", "apply", str(patch), cwd=cls.root, check=True)

    def invoke(self, name, symbol, *flags):
        return subprocess.run([sys.executable, str(self.root / "smart_read.py"), "extract",
                               str(self.root / name), "--symbol", symbol, *flags],
                              env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), capture_output=True)

    def test_exact_bytes_and_coordinates(self):
        path = self.root / "fixture.py"
        for data in (SOURCE.encode(), SOURCE.encode().replace(b"\n", b"\r\n"),
                     b"class Outer:\n    class Inner:\n" + TARGET.encode().rstrip(b"\n")):
            with self.subTest(size=len(data)):
                path.write_bytes(data)
                result = self.invoke(path.name, "Outer.Inner.resolve")
                self.assertEqual(result.returncode, 0, result.stderr)
                header, source = result.stdout.split(b"\n", 1)
                lines = data.splitlines(keepends=True)
                first = next(i for i, line in enumerate(lines, 1) if line.startswith(b"        @identity"))
                self.assertIn(f":{first}-{first + 8} [Outer.Inner.resolve]".encode(), header)
                self.assertEqual(source, b"".join(lines[first - 1:first + 8]))

    def test_ambiguity_budget_and_native_fallback(self):
        path = self.root / "fixture.py"
        path.write_text(SOURCE)
        cases = [
            ("fixture.py", "resolve", b"Other.resolve", b"Outer.Inner.resolve"),
            ("fixture.py", "oversized", b"no source emitted", b"read lines"),
            ("fixture.py", "absent", b"not found"),
            ("fixture.js", "resolve", b"unsupported"),
            ("missing.py", "resolve", b"FileNotFoundError"),
        ]
        for name, symbol, *expected in cases:
            with self.subTest(name=name, symbol=symbol):
                result = self.invoke(name, symbol)
                self.assertEqual(result.returncode, 1)
                self.assertFalse(result.stdout)
                for text in expected:
                    self.assertIn(text, result.stderr)
        path.write_text("def invalid(")
        self.assertIn(b"SyntaxError", self.invoke(path.name, "resolve").stderr)
        path.write_bytes(b"def resolve():\n    return 104")
        self.assertTrue(self.invoke(path.name, "resolve").stdout.endswith(b"    return 104"))
