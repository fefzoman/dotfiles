#!/usr/bin/env bash
set -eu

rc="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/bashrc"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
git init -q -b '$(>prompt-ran)'

HOME="$tmp" HISTFILE=/dev/null "$BASH" --noprofile --norc -ic '
  source "$1"
  VIRTUAL_ENV="/tmp/venv/"
  true; __dotfiles_prompt
  rendered=${PS1@P}
  printf -v gray "\001\033[0;90m\002"
  printf -v cyan "\001\033[0;36m\002"
  [[ $rendered == "$gray"*"(venv) "$gray*@*" $cyan"* ]] || exit 1
  [[ $rendered == *"(venv)"* && $rendered == *"\$(>prompt-ran)"* && ! -e prompt-ran ]] || exit 1
  [[ $__dotfiles_status_color == 240 ]] || exit 1
  false; __dotfiles_prompt
  [[ $__dotfiles_status_color == 136 ]] || exit 1
  shopt -q histappend && alias k tf v gst ll >/dev/null || exit 1
  if declare -F __git_complete >/dev/null; then
    complete -p g gco gst >/dev/null || exit 1
  fi
' _ "$rc"
