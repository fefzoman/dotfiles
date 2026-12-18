import json
import os
import re
import selectors
import signal
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUNNER = Path(__file__).resolve().parent / 'agent-seq'


class TestRunner(unittest.TestCase):
    def execute(self, steps, raw=None, runner=RUNNER):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / 'recipe.json'
            path.write_text(json.dumps({'version': 1, 'steps': steps}) if raw is None else raw)
            p = subprocess.run([str(runner), 'run', str(path)], cwd=root, capture_output=True, text=True, timeout=15)
            events = [json.loads(line.removeprefix('agent-seq ')) for line in p.stderr.splitlines() if line.startswith('agent-seq ')]
            return p, events, (root / 'marker').exists()

    def step(self, label, code):
        return {'id': label, 'argv': [sys.executable, '-c', code]}

    def test_copy_on_select_ownership_evidence(self):
        recipe = RUNNER.parent / 'examples/copy-on-select-ownership.json'
        result = subprocess.run([RUNNER, 'run', recipe], cwd=RUNNER.parents[2],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        events = [json.loads(line.removeprefix('agent-seq ')) for line in result.stderr.splitlines()]
        self.assertEqual([(event['id'], event['returncode']) for event in events if event['event'] == 'result'],
                         [('setting-owners', 0), ('installer-and-smoke-wiring', 0)])
        self.assertEqual(events[-1], {'event': 'complete', 'completed': 2})
        for source, anchor in (
            ('agent_config.py', '("tui", "copy_on_select", "never")'),
            ('agent_config.py', 'global_config["copyOnSelect"] = False'),
            ('agent_config.py', 'get("copy_on_select") == "never"'),
            ('agent_config.py', 'get("copyOnSelect") is False'),
            ('test_llm.py', 'self.assertEqual(json.loads(global_config.read_text())'),
            ('TOOLCHAIN.md', 'copy_on_select = "never"'),
            ('TOOLCHAIN.md', '"copyOnSelect": false'),
            ('install.sh', 'context-efficiency codex "$HOME/.codex"'),
            ('install.sh', 'context-efficiency claude "$HOME/.claude"'),
            ('smoke-test.sh', 'context-efficient codex "$profile"'),
            ('smoke-test.sh', 'context-efficient claude "$profile"'),
        ):
            self.assertRegex(result.stdout, rf'(?m)^ai/{re.escape(source)}:\d+:.*{re.escape(anchor)}')

    def test_order(self):
        p, events, marker = self.execute([self.step('one', "open('marker','w').write('ok'); print('first')"), self.step('two', "assert open('marker').read()=='ok'; print('second')")])
        self.assertEqual(p.returncode, 0)
        self.assertEqual(p.stdout, 'first\nsecond\n')
        self.assertTrue(marker)
        self.assertEqual(events[-1], {'event': 'complete', 'completed': 2})

    def test_failure(self):
        p, events, marker = self.execute([self.step('one', 'import sys; print("diagnostic", file=sys.stderr); sys.exit(7)'), self.step('two', "open('marker','w').close()")])
        self.assertEqual(p.returncode, 7)
        self.assertIn('diagnostic', p.stderr)
        self.assertFalse(marker)
        self.assertEqual(events[-1]['event'], 'stop')

    def test_bad_later_step_rejected_before_execution(self):
        p, events, marker = self.execute([self.step('one', "open('marker','w').close()"), {'id': 'two', 'argv': []}])
        self.assertEqual(p.returncode, 125)
        self.assertFalse(marker)
        self.assertEqual(events[0]['event'], 'invalid_recipe')

    def test_spawn_failure(self):
        p, events, marker = self.execute([{'id': 'one', 'argv': ['/nonexistent/agent-seq-command']}, self.step('two', "open('marker','w').close()")])
        self.assertEqual(p.returncode, 125)
        self.assertFalse(marker)
        self.assertEqual(events[-1]['status'], 'spawn_error')

    def test_executable_permissions_are_not_bypassed(self):
        with tempfile.TemporaryDirectory() as tmp:
            command = Path(tmp) / 'denied'
            command.write_text('#!/bin/sh\nexit 0\n')
            command.chmod(0o644)
            p, events, marker = self.execute([{'id': 'one', 'argv': [str(command)]},
                                               self.step('two', "open('marker','w').close()")])
            self.assertEqual(p.returncode, 125)
            self.assertFalse(marker)
            self.assertEqual(events[-1]['status'], 'spawn_error')
            self.assertIn('Permission denied', events[-1]['error'])

    def test_literal_arguments(self):
        p, events, marker = self.execute([{'id': 'one', 'argv': [sys.executable, '-c', 'import sys; print(sys.argv[1])', '$(touch marker); *']}])
        self.assertEqual(p.stdout, '$(touch marker); *\n')
        self.assertFalse(marker)

    def test_signal(self):
        p, events, marker = self.execute([self.step('one', 'import os,signal; os.kill(os.getpid(),signal.SIGTERM)'), self.step('two', "open('marker','w').close()")])
        self.assertEqual(p.returncode, 143)
        self.assertFalse(marker)
        self.assertEqual(events[-2]['returncode'], -15)
        self.assertEqual(events[-1]['status'], 'interrupted')

    def test_failure_at_every_position_keeps_completed_steps(self):
        for failure in range(3):
            with self.subTest(position=failure):
                steps = [self.step(str(i), 'raise SystemExit(7)' if i == failure else f'print({i})')
                         for i in range(3)]
                p, events, _ = self.execute(steps)
                self.assertEqual(p.returncode, 7)
                self.assertEqual(p.stdout.splitlines(), [str(i) for i in range(failure)])
                self.assertEqual(events[-1], {
                    'event': 'stop', 'id': str(failure), 'status': 'failure', 'completed': failure,
                })

    def test_exact_argv(self):
        args = ['', 'space here', 'two\nlines', 'é', '--', '$HOME *']
        p, _, _ = self.execute([{
            'id': 'echo', 'argv': [sys.executable, '-c', 'import sys,json; print(json.dumps(sys.argv[1:]))', *args],
        }])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout), args)

    def test_duplicate_keys_and_unencodable_argv_are_rejected(self):
        first = self.step('one', "open('marker','w').close()")
        duplicate = '{"version":1,"steps":[' + json.dumps(first) + ',{"id":"one","id":"two","argv":["true"]}]}'
        for raw in (duplicate, json.dumps({'version': 1, 'steps': [first, {'id': 'two', 'argv': ['\ud800']}]})):
            with self.subTest(raw=raw):
                p, events, marker = self.execute(None, raw=raw)
                self.assertEqual(p.returncode, 125)
                self.assertFalse(marker)
                self.assertEqual(events[0]['event'], 'invalid_recipe')

    def test_interrupt_runner_during_child(self):
        for signum in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(signal=signum), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                path = root / 'recipe.json'
                path.write_text(json.dumps({'version': 1, 'steps': [
                    self.step('one', "print('ready', flush=True); import time; time.sleep(5)"),
                    self.step('two', "open('marker','w').close()"),
                ]}))
                with subprocess.Popen([str(RUNNER), 'run', str(path)], cwd=root, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, text=True) as proc, selectors.DefaultSelector() as ready:
                    ready.register(proc.stdout, selectors.EVENT_READ)
                    self.assertTrue(ready.select(5), 'child did not start')
                    self.assertEqual(proc.stdout.readline(), 'ready\n')
                    proc.send_signal(signum)
                    _, stderr = proc.communicate(timeout=5)
                self.assertEqual(proc.returncode, 128 + signum)
                self.assertFalse((root / 'marker').exists())
                self.assertEqual(json.loads(stderr.splitlines()[-1].removeprefix('agent-seq ')),
                                 {'event': 'stop', 'id': 'one', 'status': 'interrupted',
                                  'signal': signum, 'completed': 0})

    def test_installer_refresh_and_smoke_are_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = {**os.environ, 'HOME': tmp, 'CODEX_HOME': str(root / 'account'), 'CLAUDE_CONFIG_DIR': str(root / 'claude')}
            installer = ['bash', str(RUNNER.parents[1] / 'install.sh'), '--agent-seq-only']
            installed = root / '.local/bin/agent-seq'
            installed.parent.mkdir(parents=True)
            installed.write_text('stale')
            for _ in range(2):
                result = subprocess.run(installer, env=env, capture_output=True, text=True, timeout=15)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(installed.read_bytes(), RUNNER.read_bytes())
                self.assertEqual(installed.stat().st_mode & 0o777, 0o755)
            self.assertEqual(sorted(str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()),
                             ['.local/bin/agent-seq'])
            p, events, _ = self.execute([self.step('one', 'print("installed")')], runner=installed)
            self.assertEqual((p.returncode, p.stdout), (0, 'installed\n'))
            self.assertEqual(events[-1], {'event': 'complete', 'completed': 1})


if __name__ == '__main__':
    unittest.main()
