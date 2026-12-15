#!/usr/bin/env bash
set -euo pipefail

usage() { echo "Usage: $0 [auto-approve]" >&2; exit 2; }
bold() { printf "\033[1m%s\033[0m\n" "$*"; }
warn() { printf "\033[33m%s\033[0m\n" "$*"; }
ok()   { printf "\033[32m%s\033[0m\n" "$*"; }
have() { command -v "$1" >/dev/null 2>&1; }

run_root() {
  if (( EUID == 0 )); then
    "$@"
  elif ! have sudo; then
    warn "sudo is unavailable; skipped: $*"
    return 1
  elif [[ $DOTFILES_AUTO_APPROVE == 1 ]]; then
    sudo -n "$@"
  else
    sudo "$@"
  fi
}

account_login_shell() {
  if [[ $OS == Darwin ]] && have dscl; then
    dscl . -read "/Users/$LOGIN_USER" UserShell 2>/dev/null | awk '{print $2}'
  elif have getent; then
    getent passwd "$LOGIN_USER" | awk -F: '{print $7}'
  else
    awk -F: -v user="$LOGIN_USER" '$1 == user { print $7 }' /etc/passwd
  fi
}

register_login_shell() {
  [[ -f /etc/shells ]] || return 0
  ! grep -Fxq "$1" /etc/shells || return 0
  bold "Registering login shell: $1"
  if [[ -w /etc/shells ]]; then
    echo "$1" >> /etc/shells
  elif ! echo "$1" | run_root tee -a /etc/shells >/dev/null; then
    warn "Cannot update /etc/shells; run: echo '$1' | sudo tee -a /etc/shells"
    return 1
  fi
}

change_login_shell() {
  if [[ $DOTFILES_AUTO_APPROVE == 1 ]]; then
    run_root chsh -s "$1" "$LOGIN_USER"
  else
    chsh -s "$1"
  fi
}

(( $# <= 1 )) || usage
[[ $# == 0 || $1 == auto-approve ]] || usage

if [[ ${1:-} == auto-approve ]]; then
  export DOTFILES_AUTO_APPROVE=1 NONINTERACTIVE=1 DEBIAN_FRONTEND=noninteractive
  export CI=1 GIT_TERMINAL_PROMPT=0 HOMEBREW_NO_ENV_HINTS=1
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
AI_INSTALL="${SCRIPT_DIR}/ai/install.sh"

OS="$(uname -s)"
case "$OS" in
  Darwin) BASE_INSTALL="${SCRIPT_DIR}/base-macos.sh" ;;
  Linux) BASE_INSTALL="${SCRIPT_DIR}/base-linux.sh" ;;
  *) echo "Unsupported operating system: $OS" >&2; exit 1 ;;
esac

echo "==> Running base install ($(basename "$BASE_INSTALL"))..."
bash "$BASE_INSTALL"

export PATH="$HOME/.local/bin:$PATH"
DOTFILES_AUTO_APPROVE=${DOTFILES_AUTO_APPROVE:-0}
LOGIN_USER="${SUDO_USER:-${USER:-$(id -un)}}"

bold "=== 1) Switch login shell to Bash ==="
BASH_PATH=/bin/bash
if [[ $OS == Darwin ]]; then
  source "$SCRIPT_DIR/brew-env.sh"
  load_brew || { warn "Could not load the Homebrew environment."; exit 1; }
  BASH_PATH="$(brew --prefix bash)/bin/bash"
  BREW_PREFIX="$(brew --prefix)"
fi
[[ -x "$BASH_PATH" ]] || { warn "bash not found in PATH."; exit 1; }
CURRENT_SHELL="$(account_login_shell)"

if [[ $CURRENT_SHELL == "$BASH_PATH" ]]; then
  ok "The account login shell already points to Bash: $BASH_PATH"
else
  register_login_shell "$BASH_PATH" || exit 1
  have chsh || { warn "chsh is unavailable; cannot set the login shell."; exit 1; }
  bold "Changing the login shell from ${CURRENT_SHELL:-unknown} to $BASH_PATH"
  if ! change_login_shell "$BASH_PATH"; then
    if [[ $DOTFILES_AUTO_APPROVE == 1 ]]; then
      warn "Could not change the login shell; auto-approve cannot supply credentials. Run: sudo chsh -s '$BASH_PATH' '$LOGIN_USER'"
    else
      warn "Could not change the login shell. Run manually: chsh -s '$BASH_PATH'"
    fi
    exit 1
  fi
  CURRENT_SHELL="$(account_login_shell)"
  [[ $CURRENT_SHELL == "$BASH_PATH" ]] || { warn "The login shell is still ${CURRENT_SHELL:-unknown}; expected $BASH_PATH."; exit 1; }
  ok "Login shell set to Bash. Log out and back in before checking \$SHELL."
fi

bold $'\n=== 2) Back up and remove Bash/Zsh customizations ==='
mkdir -p "$HOME/.shell-reset-backup"
BACKUP_DIR="$(mktemp -d "$HOME/.shell-reset-backup/$(date +%Y%m%d%H%M%S).XXXXXX")"
for path in \
  .bashrc .bash_profile .bash_login .profile .inputrc .bash_aliases \
  .zshrc .zprofile .zshenv .zlogin .zlogout .oh-my-zsh .zinit .antigen .p10k.zsh \
  .config/starship.toml .oh-my-bash .bash_it; do
  [[ -e $HOME/$path || -L $HOME/$path ]] || continue
  bold "Backing up: $HOME/$path"
  mkdir -p "$(dirname "$BACKUP_DIR/$path")"
  mv "$HOME/$path" "$BACKUP_DIR/$path"
done
warn "If you use chezmoi (or similar), it may re-apply old dotfiles after this."

bold $'\n=== 3) Install Bash prompt and shell settings ==='
{
  if [[ $OS == Darwin ]]; then
    printf 'export PATH=%q:$PATH\n' "$BREW_PREFIX/bin:$BREW_PREFIX/sbin"
  fi
  cat "$SCRIPT_DIR/config/bash/bash_profile"
} > "$HOME/.bash_profile"
cp "$SCRIPT_DIR/config/bash/bashrc" "$HOME/.bashrc"

touch "$HOME/.hushlogin"

bold $'\n=== Done ==='
ok "Close all terminals, log out and back in, then verify with: echo \$SHELL; bash --version"
ok "Backups are in $BACKUP_DIR; copy files back into \$HOME to restore."

echo "==> Installing AI tooling..."
"$BASH_PATH" "$AI_INSTALL"

echo "==> Applying terminal and editor presets..."
"$HOME/.local/bin/python" "$SCRIPT_DIR/manual/apply-terminals.py"

echo "==> Combined setup complete."
echo "==> Restart Alacritty to load the new shell configuration."
