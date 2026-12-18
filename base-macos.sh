#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(dirname -- "${BASH_SOURCE[0]}")"
source "$SCRIPT_DIR/base-common.sh"
source "$SCRIPT_DIR/brew-env.sh"

ALACRITTY_VERSION=${ALACRITTY_VERSION:-0.17.0}
ALACRITTY_SHA256=${ALACRITTY_SHA256:-ad8d7de35fb38e43184776cac6dfee05ca325caa0b6639a06a55e54e4b026620}
[[ "$(uname -s)" == Darwin ]] || die "base-macos.sh runs only on macOS."

install_alacritty_macos() {
  local app=/Applications/Alacritty.app dmg="$WORK/Alacritty.dmg" mnt="$WORK/alacritty-mount" sha

  if [[ "$(defaults read "$app/Contents/Info" CFBundleShortVersionString 2>/dev/null)" == "$ALACRITTY_VERSION" ]] &&
    ! xattr -p com.apple.quarantine "$app" >/dev/null 2>&1 &&
    codesign --verify --deep --strict "$app" >/dev/null 2>&1; then
    echo "==> Alacritty $ALACRITTY_VERSION is already installed."
    return
  fi

  echo "==> Installing checksum-verified Alacritty $ALACRITTY_VERSION..."
  curl -fsSL -o "$dmg" \
    "https://github.com/alacritty/alacritty/releases/download/v$ALACRITTY_VERSION/Alacritty-v$ALACRITTY_VERSION.dmg"
  sha="$(shasum -a 256 "$dmg" | awk '{print $1}')"
  [[ $sha == "$ALACRITTY_SHA256" ]] || die "Alacritty checksum mismatch: expected $ALACRITTY_SHA256, got $sha"

  mkdir -p "$mnt"
  hdiutil attach "$dmg" -nobrowse -readonly -mountpoint "$mnt" >/dev/null
  backup "$app"
  ditto "$mnt/Alacritty.app" "$app"
  hdiutil detach "$mnt" >/dev/null

  mkdir -p "$HOME/.terminfo/61"
  cp -f "$app/Contents/Resources/61/"{alacritty,alacritty-direct} "$HOME/.terminfo/61/"
  codesign --verify --deep --strict "$app"
  if xattr -p com.apple.quarantine "$app" >/dev/null 2>&1; then
    die "Alacritty unexpectedly has a quarantine attribute; refusing to bypass Gatekeeper."
  fi
}

xcode-select -p >/dev/null 2>&1 || die "Install the Xcode Command Line Tools first: xcode-select --install"

save_python_packages
if ! load_brew; then
  echo "==> Installing Homebrew..."
  curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh -o "$WORK/homebrew-install.sh"
  /bin/bash "$WORK/homebrew-install.sh"
  load_brew || die "Could not load the Homebrew environment."
fi

brew update
brew tap hashicorp/tap
brew trust --formula hashicorp/tap/terraform
brew install bash bash-completion@2 tmux neovim git gh curl btop kubectl lazygit ripgrep fd ranger fzf node \
  "python@$PY_VERSION" uv basedpyright llvm pstree tree tree-sitter-cli hashicorp/tap/terraform yq ast-grep glow
brew install --cask font-blex-mono-nerd-font font-jetbrains-mono-nerd-font vscodium

clang_tidy="$(brew --prefix llvm)/bin/clang-tidy"
[[ -x $clang_tidy ]] || die "Expected clang-tidy binary is missing: $clang_tidy"
[[ ! -e $BIN/clang-tidy || -L $BIN/clang-tidy ]] || die "Refusing to overwrite $BIN/clang-tidy"
ln -sfn "$clang_tidy" "$BIN/clang-tidy"

python_bin="$(brew --prefix "python@$PY_VERSION")/bin/python$PY_VERSION"
[[ -x $python_bin ]] || die "Expected Python binary is missing: $python_bin"
if "$python_bin" -c 'import platform, xml.parsers.expat; raise SystemExit(not platform.mac_ver()[0])' >/dev/null 2>&1; then
  write_python_shims "$python_bin"
else
  echo "==> Homebrew Python failed its runtime check; using uv-managed Python $PY_VERSION..."
  install_uv_python "$(brew --prefix uv)/bin/uv"
fi
restore_python_packages
npm install --global --prefix "$HOME/.local" tldr

install_alacritty_macos
finish_setup Buttonless "$(brew --prefix llvm)/bin/clangd" "$(brew --prefix bash)/bin/bash" \
  'open -na "Alacritty" --args "$@"'

defaults write -g NSSplitViewItemSidebarDefaultsToFloatingAppearance -bool false
defaults write -g NSConvolutionOverride1 -float 4
