import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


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
