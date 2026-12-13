"""Build and browser verification contracts."""
import contextlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import build
import snippet


class ExecutionTests(unittest.TestCase):
    def invoke(self, flags=(), codes=(0, 0, 0), node='/usr/bin/node'):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fragment = root / 'content.html'
            output = root / 'result.html'
            cases = root / 'cases.json'
            fragment.write_text('<h2 id="a">A</h2><p>Content.</p>')
            cases.write_text('[]')
            argv = ['build.py', str(fragment), str(output), '--title', 'Test']
            argv += [str(cases) if v == 'CASES' else v for v in flags]
            with patch.object(sys, 'argv', argv), \
                    patch.object(build.subprocess, 'run', side_effect=[subprocess.CompletedProcess([], c) for c in codes]) as run, \
                    patch.object(build.shutil, 'which', return_value=node), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                try:
                    build.main()
                    status = 0
                except SystemExit as exc:
                    status = exc.code
                commands = [c.args[0] for c in run.call_args_list]
            return status, commands, output.exists()

    @unittest.skipUnless(shutil.which('node') and shutil.which(os.getenv('CHROME_BIN') or
                         ('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
                          if sys.platform == 'darwin' else 'chromium')), 'Node and Chrome required')
    def test_verify_loads_with_javascript_disabled(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fragment = root / 'content.html'
            fragment.write_text('<h2 id="a">A</h2><p>Content.</p>')
            run = subprocess.run([sys.executable, str(ROOT / 'scripts/build.py'), str(fragment),
                                  str(root / 'result.html'), '--title', 'Test', '--bundle', '--verify'],
                                 capture_output=True, text=True, timeout=45)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn('0 failures', run.stdout)

    def test_unchanged_default(self):
        status, calls, exists = self.invoke()
        self.assertEqual((status, len(calls), exists), (0, 2, True))

    def test_verify_after_both_validators(self):
        status, calls, exists = self.invoke(['--verify', '--require-objects'])
        self.assertEqual((status, len(calls), exists), (0, 3, True))
        self.assertEqual([Path(c[1]).name for c in calls], ['check_objects.py', 'check_diagrams.py', 'verify.mjs'])
        self.assertIn('--require-objects', calls[0])
        self.assertNotIn('--require-objects', calls[1])

    def test_cases_imply_verify(self):
        status, calls, _ = self.invoke(['--cases', 'CASES'])
        self.assertEqual((status, len(calls)), (0, 3))
        self.assertEqual(calls[-1][-2], '--cases')
        self.assertEqual(Path(calls[-1][-1]).name, 'cases.json')

    def test_first_validator_failure_stops(self):
        status, calls, _ = self.invoke(['--verify'], codes=(1,))
        self.assertEqual((status, len(calls)), (1, 1))

    def test_second_validator_failure_stops(self):
        status, calls, _ = self.invoke(['--verify'], codes=(0, 1))
        self.assertEqual((status, len(calls)), (1, 2))

    def test_browser_failure_propagates(self):
        status, calls, exists = self.invoke(['--verify'], codes=(0, 0, 1))
        self.assertEqual((status, len(calls), exists), (1, 3, True))

    def test_browser_incomplete_propagates(self):
        status, calls, exists = self.invoke(['--verify'], codes=(0, 0, 2))
        self.assertEqual((status, len(calls), exists), (2, 3, True))

    def test_node_unavailable_preserves_built_file(self):
        status, calls, exists = self.invoke(['--verify'], node=None)
        self.assertEqual((status, len(calls), exists), (2, 2, True))

    def test_missing_cases_stops_before_build(self):
        status, calls, exists = self.invoke(['--cases', '/nonexistent/invalid-cases.json'])
        self.assertEqual((status, len(calls), exists), (2, 0, False))

    def test_combined_snippet(self):
        with patch.object(sys, 'argv', ['snippet.py', 'comparison', '--calculator']), contextlib.redirect_stdout(io.StringIO()) as out:
            snippet.main()
        self.assertIn('example-comparison', out.getvalue())
        self.assertIn('Declarative calculator', out.getvalue())
        self.assertNotIn('## Worked example', out.getvalue())
        self.assertNotIn('example-topology', out.getvalue())

    def test_calculator_only(self):
        with patch.object(sys, 'argv', ['snippet.py', '--calculator']), contextlib.redirect_stdout(io.StringIO()) as out:
            snippet.main()
        self.assertIn('Declarative calculator', out.getvalue())
        self.assertNotIn('example-comparison', out.getvalue())


if __name__ == '__main__':
    unittest.main()
