#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/base-common.sh"

[[ -r /etc/os-release ]] || die "Linux distribution cannot be identified."
. /etc/os-release
case "${ID:-}:${ID_LIKE:-}" in
  debian:*|ubuntu:*|*:debian*) ;;
  *) die "Supported Linux distributions: Debian and Ubuntu." ;;
esac

run_root() {
  if (( EUID == 0 )); then
    "$@"
  elif ! have sudo; then
    die "sudo is required to install system packages."
  elif [[ $DOTFILES_AUTO_APPROVE == 1 ]]; then
    sudo -n "$@"
  else
    sudo "$@"
  fi
}

apt_get() { run_root env DEBIAN_FRONTEND=noninteractive apt-get "$@"; }

install_linux() {
  echo "==> Installing Debian/Ubuntu packages..."
  apt_get update -y
  apt_get install -y alacritty bash bash-completion build-essential ca-certificates clangd clang-tidy \
    curl dconf-cli fd-find fontconfig fzf git libc-bin psmisc ranger ripgrep tmux tree unzip wget xclip xz-utils
  apt_get install -y btop || true
  install_vscodium_deb

  ln -sfn "$(command -v fdfind)" "$BIN/fd"
  install_linux_tools
  fc-cache -f "$FONT_DIR"
}

install_linux
finish_setup Full "$(command -v clangd)" /bin/bash 'exec /usr/bin/alacritty "$@"'
