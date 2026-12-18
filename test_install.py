import hashlib
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch


BASE = Path(__file__).with_name("base-common.sh").resolve()


class TerminalPresetTests(unittest.TestCase):
    def test_vscodium_merges_and_backs_up_configs(self):
        main = runpy.run_path(str(BASE.parent / "manual/apply-terminals.py"))["main"]
        other_presets = dict.fromkeys(("apply_alacritty", "apply_macos_terminal", "apply_orca"), lambda: None)
        presets = BASE.parent / "config/vscodium"
        for platform, relative in (("darwin", "Library/Application Support"), ("linux", "xdg")):
            with self.subTest(platform=platform), tempfile.TemporaryDirectory() as temporary:
                home = Path(temporary)
                user = home / relative / "VSCodium/User"
                user.mkdir(parents=True)
                settings = user / "settings.json"
                shortcuts = user / "keybindings.json"
                old_settings = '{"editor.fontSize": 10, "workbench.colorCustomizations": {"other": "keep"}}'
                old_shortcuts = '[{"key": "cmd+k", "command": "example"}]'
                settings.write_text(old_settings)
                shortcuts.write_text(old_shortcuts)
                with patch("sys.platform", platform), patch.object(Path, "home", return_value=home), \
                        patch.dict(os.environ, XDG_CONFIG_HOME=str(home / "xdg")), \
                        patch.dict(main.__globals__, other_presets), redirect_stdout(StringIO()):
                    self.assertEqual(main(), 0)
                    self.assertEqual(main(), 0)
                    updated = json.loads(settings.read_text())
                    self.assertEqual(updated["editor.fontSize"], 14.7)
                    self.assertEqual(updated["workbench.colorCustomizations"]["other"], "keep")
                    self.assertEqual([p.read_text() for p in user.glob("settings.json.bak.*")], [old_settings])
                    if platform == "darwin":
                        expected = json.loads(old_shortcuts) + json.loads((presets / shortcuts.name).read_text())
                        self.assertEqual(json.loads(shortcuts.read_text()), expected)
                        self.assertEqual([p.read_text() for p in user.glob("keybindings.json.bak.*")], [old_shortcuts])
                    else:
                        self.assertEqual(shortcuts.read_text(), old_shortcuts)
                    settings.write_text("{\n// keep comment\n}")
                    with patch("sys.stderr", new_callable=StringIO) as errors:
                        self.assertEqual(main(), 1)
                    self.assertIn(f"INCOMPLETE VSCodium: {settings}:", errors.getvalue())
                    self.assertEqual(settings.read_text(), "{\n// keep comment\n}")


class BaseInstallTests(unittest.TestCase):
    def run_base(self, script, home, *args):
        return subprocess.run(
            ["bash", "-euo", "pipefail", "-c", script, "test", BASE, *args],
            env={**os.environ, "HOME": home}, capture_output=True, text=True, timeout=15,
        )

    def test_release_assets_match_platform_and_architecture(self):
        for machine, arch in (("aarch64", "arm64"), ("x86_64", "x86_64")):
            gh_asset = f"gh_1.2.3_linux_{'amd64' if machine == 'x86_64' else arch}"
            with self.subTest(machine=machine), tempfile.TemporaryDirectory() as home:
                result = self.run_base("""
                    target_machine=$2
                    uname() { if [[ $1 == -s ]]; then echo Linux; else echo "$target_machine"; fi; }
                    source "$1"
                    curl() { printf '%s/tag/v1.2.3' "${!#%/latest}"; }
                    install_tar_binary() { printf '%s %s %s %s\n' "$@"; }
                    install_cli_releases
                """, home, machine)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(), [
                    f"https://github.com/jesseduffield/lazygit/releases/download/v1.2.3 "
                    f"lazygit_1.2.3_linux_{arch}.tar.gz checksums.txt lazygit",
                    f"https://github.com/charmbracelet/glow/releases/download/v1.2.3 "
                    f"glow_1.2.3_Linux_{arch}.tar.gz checksums.txt glow_1.2.3_Linux_{arch}/glow",
                    f"https://github.com/cli/cli/releases/download/v1.2.3 "
                    f"{gh_asset}.tar.gz gh_1.2.3_checksums.txt {gh_asset}/bin/gh",
                ])

    def test_vscodium_deb_checks_latest_asset_before_apt_install(self):
        digest = hashlib.sha256(b"package").hexdigest()
        for machine, arch, checksum in (("x86_64", "amd64", digest), ("aarch64", "arm64", digest),
                                        ("aarch64", "arm64", "0" * 64)):
            with self.subTest(machine=machine, valid=checksum == digest), tempfile.TemporaryDirectory() as home:
                asset = f"codium_1.2.3_{arch}.deb"
                result = self.run_base("""
                    uname() { if [[ $1 == -m ]]; then echo "$target_machine"; else command uname "$@"; fi; }
                    target_machine=$2; asset=$3; checksum=$4
                    source "$1"
                    curl() {
                        case "${!#}" in
                            https://github.com/VSCodium/vscodium/releases/latest) echo https://github.com/VSCodium/vscodium/releases/tag/1.2.3 ;;
                            "https://github.com/VSCodium/vscodium/releases/download/1.2.3/$asset") printf package > "$3" ;;
                            "https://github.com/VSCodium/vscodium/releases/download/1.2.3/$asset.sha256") printf '%s  %s\\n' "$checksum" "$asset" > "$3" ;;
                            *) return 1 ;;
                        esac
                    }
                    apt_get() { printf '%s %s %s\\n' "$1" "$2" "${3##*/}"; }
                    install_vscodium_deb
                """, home, machine, asset, checksum)
                if checksum == digest:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.strip(), f"install -y {asset}")
                else:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(f"Checksum mismatch for {asset}.", result.stderr)
                    self.assertEqual(result.stdout, "")

    def test_base_setup_installs_vscodium_formatters(self):
        with tempfile.TemporaryDirectory() as home:
            result = self.run_base("""
                source "$1"
                git() { :; }
                curl() { :; }
                nvim() { :; }
                tmux() { :; }
                codium() { printf 'codium %s\\n' "$*"; }
                finish_setup Full "$BIN/clangd" /bin/bash 'exit 0'
            """, home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "codium --install-extension llvm-vs-code-extensions.vscode-clangd "
                "--install-extension charliermarsh.ruff",
                result.stdout.splitlines(),
            )

    def test_macos_activation_uses_homebrew_bash_and_applies_presets(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            repo = home / "repo"
            repo.mkdir()
            for name in ("activate.sh", "brew-env.sh"):
                shutil.copy(BASE.with_name(name), repo)
            shutil.copytree(BASE.parent / "config/bash", repo / "config/bash")
            (repo / "base-macos.sh").write_text('test "$DOTFILES_AUTO_APPROVE" = 1\n')
            (repo / "ai").mkdir()
            (repo / "ai/install.sh").write_text('test "$BREW_BASH" = 1\ntouch "$HOME/ai-installed"\n')
            (repo / "manual").mkdir()
            presets = repo / "manual/apply-terminals.py"
            presets.write_text('from pathlib import Path\nassert (Path.home() / "ai-installed").exists()\n'
                               '(Path.home() / "presets-applied").touch()\n')
            python = home / ".local/bin/python"
            python.parent.mkdir(parents=True)
            python.symlink_to(sys.executable)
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
            self.assertTrue((home / "presets-applied").exists())
            login = subprocess.run(["/bin/bash", "-c", 'source "$HOME/.bash_profile"; type -P brew'],
                                   env={**env, "PATH": "/bin:/usr/bin"}, capture_output=True, text=True, timeout=15)
            self.assertEqual(login.returncode, 0, login.stderr)
            self.assertEqual(login.stdout.strip(), str(bins / "brew"))
            presets.write_text("raise SystemExit(7)\n")
            failed = subprocess.run(["/bin/bash", repo / "activate.sh", "auto-approve"],
                                    env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(failed.returncode, 7, failed.stdout + failed.stderr)
            self.assertNotIn("Combined setup complete", failed.stdout)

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
