"""Regression for preserving diagnostics with native unittest output."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


CASES = """import unittest, warnings
from pathlib import Path
with Path('runs').open('a') as f: f.write('1')
class Cases(unittest.TestCase):
    def test_warning(self): warnings.warn('fixture warning')
{successes}
"""
FAILURES = """    def test_fail(self):
        try: raise ValueError('inner cause')
        except ValueError as e: raise RuntimeError('outer cause') from e
    def test_other(self): self.fail('second failure')
"""


class NativeCommandOutputTest(unittest.TestCase):
    def test_native_unittest_reporting_preserves_diagnostics_in_one_run(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / "cases.py"
            marker = fixture.with_name("runs")
            for failures in ("", FAILURES):
                fixture.write_text(CASES.format(successes="\n".join(
                    f"    def test_{i:03}(self): pass" for i in range(120))) + failures)
                outputs = []
                for verbosity in (["-v"], []):
                    marker.unlink(missing_ok=True)
                    run = subprocess.run([sys.executable, "-m", "unittest", *verbosity, "cases"],
                                         cwd=directory, capture_output=True, timeout=10)
                    self.assertEqual(marker.read_bytes(), b"1")
                    self.assertEqual(run.returncode, int(bool(failures)))
                    self.assertEqual(run.stdout, b"")
                    self.assertIn(b"fixture warning", run.stderr)
                    self.assertIn(b"cases.py:", run.stderr)
                    for evidence in ((b"Ran 121 tests", b"OK") if not failures else
                                     (b"Ran 123 tests", b"FAILED (failures=1, errors=1)",
                                      b"ERROR: test_fail", b"FAIL: test_other", b"direct cause",
                                      b"ValueError: inner cause", b"RuntimeError: outer cause",
                                      b"AssertionError: second failure")):
                        self.assertIn(evidence, run.stderr)
                    outputs.append(len(run.stderr))
                self.assertLess(outputs[1], 0.8 * outputs[0])
