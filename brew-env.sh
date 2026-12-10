load_brew() {
  local brew_bin shellenv
  for brew_bin in "$(type -P brew || true)" /opt/homebrew/bin/brew /usr/local/bin/brew; do
    [[ -x $brew_bin ]] || continue
    shellenv="$("$brew_bin" shellenv bash)" || return
    eval "$shellenv"
    return
  done
  return 1
}
