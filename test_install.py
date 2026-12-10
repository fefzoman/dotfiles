import hashlib
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


BASE = Path(__file__).with_name("base-common.sh").resolve()


class BaseInstallTests(unittest.TestCase):
    def run_base(self, script, home, *args):
        return subprocess.run(
            ["bash", "-euo", "pipefail", "-c", script, "test", BASE, *args],
            env={**os.environ, "HOME": home}, capture_output=True, text=True, timeout=15,
        )

    def test_release_assets_match_platform_and_architecture(self):
        for machine, arch in (("aarch64", "arm64"), ("x86_64", "x86_64")):
            with self.subTest(machine=machine), tempfile.TemporaryDirectory() as home:
                result = self.run_base("""
                    target_machine=$2
                    uname() { if [[ $1 == -s ]]; then echo Linux; else echo "$target_machine"; fi; }
                    source "$1"
                    curl() { printf '%s/tag/v1.2.3' "${!#%/latest}"; }
                    install_tar_binary() { printf '%s\n' "$2"; }
                    install_cli_releases
                """, home, machine)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(), [
                    f"lazygit_1.2.3_linux_{arch}.tar.gz",
                    f"glow_1.2.3_Linux_{arch}.tar.gz",
                ])

    def test_macos_activation_uses_homebrew_bash_and_persists_path(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            repo = home / "repo"
            repo.mkdir()
            for name in ("activate.sh", "brew-env.sh"):
                shutil.copy(BASE.with_name(name), repo)
            shutil.copytree(BASE.parent / "config/bash", repo / "config/bash")
            (repo / "base-macos.sh").write_text('test "$DOTFILES_AUTO_APPROVE" = 1\n')
            (repo / "ai").mkdir()
            (repo / "ai/install.sh").write_text('test "$BREW_BASH" = 1\n')
            prefix = home / "homebrew"
            bins = prefix / "bin"
            bins.mkdir(parents=True)
            commands = home / "commands"
            commands.mkdir()
            for name, body in {
                "brew": 'case "$1" in shellenv) :;; --prefix) printf "%s\\n" "$BREW_PREFIX";; *) exit 1;; esac',
                "uname": "echo Darwin",
                "dscl": 'echo "UserShell: $BREW_PREFIX/bin/bash"',
                "bash": 'export BREW_BASH=1; exec /bin/bash "$@"',
                "grep": "exit 0",
                "chsh": "exit 99",
            }.items():
                command = (bins if name in {"brew", "bash"} else commands) / name
                command.write_text(f"#!/bin/sh\n{body}\n")
                command.chmod(0o755)
            env = {**os.environ, "HOME": str(home), "BREW_PREFIX": str(prefix),
                   "PATH": f"{commands}:/bin:{bins}:/usr/bin"}
            result = subprocess.run(["/bin/bash", repo / "activate.sh", "auto-approve"],
                                    env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            login = subprocess.run(["/bin/bash", "-c", 'source "$HOME/.bash_profile"; type -P brew'],
                                   env={**env, "PATH": "/bin:/usr/bin"}, capture_output=True, text=True, timeout=15)
            self.assertEqual(login.returncode, 0, login.stderr)
            self.assertEqual(login.stdout.strip(), str(bins / "brew"))

    def test_bad_checksum_leaves_existing_binary_in_place(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home)
            binary = path / ".local/bin/tool"
            binary.parent.mkdir(parents=True)
            binary.write_text("original")
            release = path / "release"
            release.mkdir()
            tool = path / "tool"
            tool.write_text("update")
            archive = release / "test.tar.gz"
            subprocess.run(["tar", "-czf", archive, "-C", path, "tool"], check=True)
            sums = release / "sums"
            script = """
                source "$1"
                curl() { cp "${!#}" "$3"; }
                install_tar_binary "$HOME/release" test.tar.gz sums tool
            """
            sums.write_text(f"{'0' * 64}  test.tar.gz\n")
            failed = self.run_base(script, home)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("Checksum mismatch for test.tar.gz", failed.stderr)
            self.assertEqual(binary.read_text(), "original")
            sums.write_text(f"{hashlib.sha256(archive.read_bytes()).hexdigest()} *test.tar.gz\n")
            installed = self.run_base(script, home)
            self.assertEqual(installed.returncode, 0, installed.stderr)
            self.assertEqual(binary.read_text(), "update")
            self.assertTrue(os.access(binary, os.X_OK))

    def test_python_shims_do_not_overwrite_symlink_targets(self):
        with tempfile.TemporaryDirectory() as home:
            path = Path(home)
            interpreter = path / "managed $python"
            interpreter.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            interpreter.chmod(0o755)
            shim = path / ".local/bin/python"
            shim.parent.mkdir(parents=True)
            shim.symlink_to(interpreter)
            result = self.run_base("""
                source "$1"
                write_python_shims "$2"
                "$BIN/python" "hello world"
            """, home, interpreter)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "hello world\n")
            self.assertFalse(shim.is_symlink())
            self.assertEqual(interpreter.read_text(), '#!/bin/sh\nprintf "%s\\n" "$@"\n')
