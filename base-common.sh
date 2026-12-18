# Sourced by base-macos.sh and base-linux.sh.
export PATH="$HOME/.local/bin:$PATH"
DOTFILES_AUTO_APPROVE=${DOTFILES_AUTO_APPROVE:-0}
PY_VERSION=3.13
CONFIG_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/config"
BIN="$HOME/.local/bin"
OPT="$HOME/.local/opt"
STAMP="$(date +%Y%m%d%H%M%S)"
PY_PACKAGES="$HOME/.local/state/dotfiles/python-packages.txt"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/dotfiles-install.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$BIN" "$OPT"

have() { command -v "$1" >/dev/null 2>&1; }
die() { echo "$*" >&2; exit 1; }
backup() { [[ ! -e $1 ]] || mv "$1" "$1.bak.$STAMP"; }

SYSTEM="$(uname -s)"
case "$SYSTEM" in
  Darwin) ;;
  Linux) FONT_DIR="$HOME/.local/share/fonts" ;;
  *) die "Unsupported operating system: $SYSTEM" ;;
esac
case "$(uname -m)" in
  x86_64|amd64) ARCH=x86_64; GO_ARCH=amd64; NODE_ARCH=x64 ;;
  arm64|aarch64) ARCH=arm64; GO_ARCH=arm64; NODE_ARCH=arm64 ;;
  *) die "Unsupported architecture: $(uname -m)" ;;
esac

release_tag() {
  local url
  url="$(curl -fsSIL -o /dev/null -w '%{url_effective}' "https://github.com/$1/releases/latest")"
  [[ ${url##*/} =~ ^v?[0-9]+(\.[0-9]+)+$ ]] || die "Cannot determine the latest release of $1."
  printf '%s\n' "${url##*/}"
}

verify_digest() {
  local actual
  if [[ $SYSTEM == Darwin ]]; then
    actual="$(shasum -a 256 < "$1")"
  else
    actual="$(sha256sum < "$1")"
  fi
  [[ ${actual%% *} == "$2" ]] || die "Checksum mismatch for ${1##*/}."
}

verify_sha() {
  local expected
  expected="$(awk -v f="${1##*/}" '{ sub(/^\*/, "", $2); if ($2 == f) print $1 }' "$2")"
  verify_digest "$1" "$expected"
}

write_python_shims() {
  local shim
  for shim in python python3; do
    printf '#!/usr/bin/env bash\nexec %q "$@"\n' "$1" > "$WORK/$shim"
  done
  for shim in pip pip3; do
    printf '#!/usr/bin/env bash\nexec env PIP_BREAK_SYSTEM_PACKAGES=1 %q -m pip "$@"\n' "$1" > "$WORK/$shim"
  done
  chmod +x "$WORK/"{python,python3,pip,pip3}
  for shim in python python3 pip pip3; do
    [[ ! -d $BIN/$shim ]] || die "Cannot replace directory: $BIN/$shim"
    mv -f "$WORK/$shim" "$BIN/$shim"
  done
  mkdir -p "$HOME/.config/pip" "$HOME/.pip"
  cp "$CONFIG_DIR/pip/pip.conf" "$HOME/.config/pip/pip.conf"
  cp "$CONFIG_DIR/pip/pip.conf" "$HOME/.pip/pip.conf"
}

# Records top-level packages of the active non-system Python so a version change can reinstall them.
save_python_packages() {
  local py prefix pkgs
  py="$(command -v python3 || true)"
  [[ -n $py ]] || return 0
  prefix="$("$py" -c 'import sys; print(sys.base_prefix)' 2>/dev/null)" || return 0
  case $prefix in /usr|/usr/*|/System/*|/Library/Developer/*) return 0 ;; esac
  pkgs="$("$py" -m pip list --not-required --exclude-editable --format=freeze 2>/dev/null |
    sed 's/==.*//' | grep -vixE 'pip|setuptools|wheel')" || return 0
  mkdir -p "${PY_PACKAGES%/*}"
  echo "$pkgs" > "$PY_PACKAGES"
}

restore_python_packages() {
  local pkg
  [[ -s $PY_PACKAGES ]] || return 0
  echo "==> Installing and upgrading saved Python packages..."
  "$BIN/pip" install --upgrade -r "$PY_PACKAGES" && return
  while read -r pkg; do
    "$BIN/pip" install --upgrade "$pkg" || echo "warning: could not install Python package $pkg" >&2
  done < "$PY_PACKAGES"
}

install_uv_python() {
  local uv="$1" python_bin
  "$uv" python install "$PY_VERSION"
  python_bin="$("$uv" python find --no-project --managed-python "$PY_VERSION")"
  "$uv" pip install --python "$python_bin" --break-system-packages pip
  write_python_shims "$python_bin"
}

install_node() {
  local version archive b
  version="$(curl -fsSL https://nodejs.org/dist/index.tab |
    awk 'NR > 1 && /^v22\./ && !found { print $1; found=1 }')"
  [[ $version =~ ^v22\.[0-9]+\.[0-9]+$ ]] || die "Cannot determine the latest Node 22 version."
  archive="node-$version-linux-$NODE_ARCH.tar.xz"
  curl -fsSL -o "$WORK/$archive" "https://nodejs.org/dist/$version/$archive"
  curl -fsSL -o "$WORK/node-sums" "https://nodejs.org/dist/$version/SHASUMS256.txt"
  verify_sha "$WORK/$archive" "$WORK/node-sums"
  tar -xJf "$WORK/$archive" -C "$WORK"
  backup "$OPT/node"
  mv "$WORK/${archive%.tar.xz}" "$OPT/node"
  for b in node npm npx corepack; do
    [[ ! -x $OPT/node/bin/$b ]] || ln -sfn "$OPT/node/bin/$b" "$BIN/$b"
  done
}

install_neovim() {
  local asset="nvim-linux-$ARCH" digest
  case "$asset" in
    nvim-linux-arm64)  digest=2b7008f7f7dbf794b5d9e9a21422d629b4e46df98954b67eca1e0700c21f98b8 ;;
    nvim-linux-x86_64) digest=c5729f72f4e1928b5a986237f6b9e0751471724734389c3d6110dab857a805a0 ;;
    *) die "No Neovim checksum for $asset." ;;
  esac
  curl -fsSL -o "$WORK/$asset.tar.gz" "https://github.com/neovim/neovim/releases/download/v0.13.0/$asset.tar.gz"
  verify_digest "$WORK/$asset.tar.gz" "$digest"
  tar -xzf "$WORK/$asset.tar.gz" -C "$WORK"
  backup "$OPT/nvim"
  mv "$WORK/$asset" "$OPT/nvim"
  ln -sfn "$OPT/nvim/bin/nvim" "$BIN/nvim"
}

install_infrastructure_tools() {
  local url version archive digest asset
  version="$(curl -fsSL https://dl.k8s.io/release/stable.txt)"
  [[ $version =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || die "Cannot determine the latest kubectl version."
  url="https://dl.k8s.io/release/$version/bin/linux/$GO_ARCH/kubectl"
  curl -fsSL -o "$WORK/kubectl" "$url"
  digest="$(curl -fsSL "$url.sha256")"
  verify_digest "$WORK/kubectl" "$digest"
  install -m 0755 "$WORK/kubectl" "$BIN/kubectl"

  version="$(release_tag mikefarah/yq)"
  url="https://github.com/mikefarah/yq/releases/download/$version"
  asset="yq_linux_$GO_ARCH"
  curl -fsSL -o "$WORK/yq" "$url/$asset"
  digest="$(curl -fsSL "$url/checksums-bsd" |
    awk -v f="($asset)" '$1 == "SHA256" && $2 == f { print $4 }')"
  verify_digest "$WORK/yq" "$digest"
  install -m 0755 "$WORK/yq" "$BIN/yq"

  version="$(curl -fsSL https://checkpoint-api.hashicorp.com/v1/check/terraform |
    sed -n 's/.*"current_version":"\([^"]*\)".*/\1/p')"
  [[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || die "Cannot determine the latest Terraform version."
  url="https://releases.hashicorp.com/terraform/$version"
  archive="terraform_${version}_linux_$GO_ARCH.zip"
  curl -fsSL -o "$WORK/$archive" "$url/$archive"
  curl -fsSL -o "$WORK/terraform-sums" "$url/terraform_${version}_SHA256SUMS"
  verify_sha "$WORK/$archive" "$WORK/terraform-sums"
  unzip -oq "$WORK/$archive" terraform -d "$WORK"
  install -m 0755 "$WORK/terraform" "$BIN/terraform"
}

install_tar_binary() {
  local url="$1" archive="$2" sums="$3" member="$4"
  curl -fsSL -o "$WORK/$archive" "$url/$archive"
  curl -fsSL -o "$WORK/checksums" "$url/$sums"
  verify_sha "$WORK/$archive" "$WORK/checksums"
  tar -xzf "$WORK/$archive" -C "$WORK" "$member"
  install -m 0755 "$WORK/$member" "$BIN/${member##*/}"
}

install_cli_releases() {
  local tag asset
  tag="$(release_tag jesseduffield/lazygit)"
  install_tar_binary "https://github.com/jesseduffield/lazygit/releases/download/$tag" \
    "lazygit_${tag#v}_linux_$ARCH.tar.gz" checksums.txt lazygit

  tag="$(release_tag charmbracelet/glow)"
  asset="glow_${tag#v}_Linux_$ARCH"
  install_tar_binary "https://github.com/charmbracelet/glow/releases/download/$tag" \
    "$asset.tar.gz" checksums.txt "$asset/glow"

  tag="$(release_tag cli/cli)"
  asset="gh_${tag#v}_linux_$GO_ARCH"
  install_tar_binary "https://github.com/cli/cli/releases/download/$tag" \
    "$asset.tar.gz" "gh_${tag#v}_checksums.txt" "$asset/bin/gh"
}

install_vscodium_deb() {
  local repo=VSCodium/vscodium tag asset url
  tag="$(release_tag "$repo")"
  asset="codium_${tag#v}_$GO_ARCH.deb"
  url="https://github.com/$repo/releases/download/$tag/$asset"
  curl -fsSL -o "$WORK/$asset" "$url"
  curl -fsSL -o "$WORK/$asset.sha256" "$url.sha256"
  verify_sha "$WORK/$asset" "$WORK/$asset.sha256"
  apt_get install -y "$WORK/$asset"
}

install_fonts() {
  local blex="$WORK/IBMPlexMono.tar.xz" url=https://github.com/ryanoasis/nerd-fonts/releases/download/v3.5.1
  curl -fsSL -o "$WORK/JetBrainsMono.zip" "$url/JetBrainsMono.zip"
  curl -fsSL -o "$blex" "$url/IBMPlexMono.tar.xz"
  verify_digest "$WORK/JetBrainsMono.zip" fab782a66f7d3019da64f6572db9fc5d3a4bcb19f9fa13e2d8a62e3693d6396e
  verify_digest "$blex" 3d226683be9fc35f98683837568497f300307bc9b7aefc1617a368f190ef963a
  mkdir -p "$FONT_DIR/"{JetBrainsMonoNerdFont,BlexMonoNerdFont}
  unzip -oq "$WORK/JetBrainsMono.zip" -d "$FONT_DIR/JetBrainsMonoNerdFont"
  tar -xJf "$blex" --no-same-owner -C "$FONT_DIR/BlexMonoNerdFont"
}

install_linux_tools() {
  save_python_packages
  if [[ ! -x $BIN/uv ]]; then
    echo "==> Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL="$BIN" sh
  fi
  echo "==> Installing Python $PY_VERSION with uv..."
  install_uv_python "$BIN/uv"
  restore_python_packages

  echo "==> Installing CLI tools from upstream releases, npm and PyPI..."
  install_node
  install_neovim
  install_infrastructure_tools
  install_cli_releases
  npm install --global --prefix "$HOME/.local" tldr tree-sitter-cli @ast-grep/cli
  UV_TOOL_BIN_DIR="$BIN" "$BIN/uv" tool install --managed-python --python "$PY_VERSION" --upgrade basedpyright
  install_fonts
}

# Usage: finish_setup <window decorations> <clangd path> <tmux shell> <alacritty launcher command>
finish_setup() {
  local decorations="$1" clangd="$2" tmux_shell="$3" wrapper="$4" themes="$HOME/.config/alacritty/themes" conf copy_mods='Control|Shift'

  [[ $clangd == "$BIN/clangd" ]] || ln -sfn "$clangd" "$BIN/clangd"
  printf '#!/usr/bin/env bash\n%s\n' "$wrapper" > "$WORK/alacritty-launcher"
  install -m 0755 "$WORK/alacritty-launcher" "$BIN/alacritty"

  echo "==> Writing Alacritty config..."
  mkdir -p "$HOME/.config/alacritty" "$HOME/.config/nvim"
  if [[ -d $themes ]]; then
    git -C "$themes" pull --ff-only || true
  else
    git clone https://github.com/alacritty/alacritty-theme "$themes"
  fi
  conf="$(<"$CONFIG_DIR/alacritty/alacritty.toml")"
  conf="${conf//@WINDOW_DECORATIONS@/$decorations}"
  [[ $OSTYPE != darwin* ]] || copy_mods=Command
  conf="${conf//@COPY_MODS@/$copy_mods}"
  backup "$HOME/.config/alacritty/alacritty.toml"
  printf '%s\n' "${conf//@TMUX_BIN@/$(command -v tmux)}" > "$HOME/.config/alacritty/alacritty.toml"

  echo "==> Writing Neovim config and installing plugins..."
  curl -fLo "$HOME/.local/share/nvim/site/autoload/plug.vim" --create-dirs \
    https://raw.githubusercontent.com/junegunn/vim-plug/master/plug.vim
  backup "$HOME/.config/nvim/init.vim"
  cp "$CONFIG_DIR/nvim/init.vim" "$HOME/.config/nvim/init.vim"
  nvim --headless +'PlugUpdate --sync neo-tree.nvim' +qa
  nvim --headless +'PlugInstall --sync' +qa
  nvim --headless +"lua require('nvim-treesitter').install({ 'bash', 'c', 'cpp', 'hcl', 'lua', 'python', 'vim', 'vimdoc', 'yaml' }):wait(300000)" +qa

  echo "==> Writing tmux config..."
  backup "$HOME/.tmux.conf"
  { printf 'set -g default-shell "%s"\n' "$tmux_shell"; cat "$CONFIG_DIR/tmux.conf"; } > "$HOME/.tmux.conf"

  echo "==> Installing VSCodium formatters..."
  codium --install-extension llvm-vs-code-extensions.vscode-clangd --install-extension charliermarsh.ruff

  echo "==> Basic installation complete."
}
