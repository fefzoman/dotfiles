# Terminal Keybindings

This guide covers the interactive tools set up by `activate.sh`. For tools
driven by command arguments rather than keybindings, see the
[installed tools list](./README.md#installed-tools).

Neovim uses `Space` as `<leader>`. tmux uses `Ctrl+b` as its prefix; press the
prefix, release it, then press the action key.

## Alacritty

Alacritty’s copy shortcut also copies tmux selections.

| Action | macOS | Linux |
|---|---|---|
| Copy selection / paste | `Cmd+c` / `Cmd+v` | `Ctrl+Shift+c` / `Ctrl+Shift+v` |
| Increase / decrease / reset font size | `Cmd+=` / `Cmd+-` / `Cmd+0` | `Ctrl+=` / `Ctrl+-` / `Ctrl+0` |

## Bash

| Keybinding | Action |
|---|---|
| `Ctrl+Left` / `Ctrl+Right` | Move one word left / right (configured by the dotfiles) |
| `Alt+Left` / `Alt+Right` | Same, when the terminal sends Alt-arrow sequences (configured by the dotfiles) |
| `Tab` | Complete a command, path, or supported command argument |
| `Ctrl+r` | Search command history backward |
| `Ctrl+a` / `Ctrl+e` | Move to the start / end of the command line |
| `Ctrl+_` or `Ctrl+x`, then `Ctrl+u` | Undo a paste or other edit at the Bash prompt before pressing `Enter` (default Emacs mode) |

## Neovim

### Editing and Movement

| Keybinding | Action | Keybinding | Action |
|---|---|---|---|
| `i` | Insert mode | `Esc` | Normal mode |
| `:w` | Save | `:q` | Quit |
| `:wq` | Save and quit | `:q!` | Quit without saving |
| `/text` | Search | `n` / `N` | Next / previous result |
| `:number` | Go to line | `%` | Matching bracket |
| `h j k l` | Move left/down/up/right | `w` / `b` | Next / previous word |
| `0` / `$` | Start / end of line | `x` | Delete character |
| `gg` / `G` | Top / bottom | `Ctrl+d` / `Ctrl+u` | Half-page down / up |

### Copy, Cut, Paste, and Delete

| Keybinding | Action |
|---|---|
| `yy` / `yw` / `y$` | Copy line / word / to end of line |
| `v`, select, `y` | Copy selected text |
| `v`, select, `Space d` | Cut selected text to the system clipboard |
| `Space dd` / `Space dw` / `Space d$` | Cut line / word / to end of line to the system clipboard |
| `p` / `P` | Paste after / before cursor |
| `dd` / `dw` / `d$` | Delete line / word / to end of line |
| `v`, select, `d` | Delete selected text |
| `cc` / `cw` | Replace line / word by deleting and entering insert mode |
| `"+y` / `"+p` | Copy to / paste from the system clipboard |

Plain yanks also copy to the system clipboard when a clipboard provider is
available. Plain deletes leave the system clipboard alone; `p` pastes from
Neovim's default register.

### Undo and Redo

To undo a paste, press `u` in Normal mode. If you pasted in Insert mode,
press `Esc` first, then `u`.

| Keybinding | Action |
|---|---|
| `u` | Undo the latest change |
| `Ctrl+r` | Redo the latest undone change |

### Windows

| Keybinding or command | Action |
|---|---|
| `:split` / `:vsplit` | Horizontal / vertical split |
| `Ctrl+w`, then `h j k l` | Move between splits |
| `Ctrl+w`, then `q` | Close current split |

### Tabs

| Keybinding or command | Action |
|---|---|
| `Space t`, then a path | Open a file with `:tabedit` |
| `Space tn` | Open an empty tab |
| `Space tw` | Close the current tab |
| `Space`, then `Ctrl+Left` / `Ctrl+Right` | Previous / next tab |
| `:tabe PATH` | Open a file in a new tab |
| `:tabnew` | Open an empty tab |
| `gt` / `gT` | Next / previous tab |
| `:tabclose` | Close current tab |
| `Ctrl+t` in Telescope | Open selected result in a new tab |

### Language Servers

| Language | Server |
|---|---|
| Python | BasedPyright |
| C and C++ | clangd |

The following mappings appear when a language server attaches:

| Keybinding | Action |
|---|---|
| `gd` | Go to definition |
| `gr` | Show references |
| `K` | Show documentation |
| `Space rn` | Rename symbol |
| `Space ca` | Code action |
| `Space f` | Format buffer |
| `[d` / `]d` | Previous / next diagnostic |
| `Tab Tab` | Open completion; select next item when already open |
| `Down` / `Up` | Select next / previous completion item |
| `Enter` | Accept selected completion item |
| `:checkhealth vim.lsp` | Check configuration and attached servers |

### Editing Plugins

| Keybinding or command | Action |
|---|---|
| Type `(`, `[`, `{`, `"`, or `'` | Insert the matching closing character with Mini Pairs |
| `sa` plus a motion and character | Add surrounding characters with Mini Surround |
| `sd` plus a character | Delete surrounding characters |
| `sr` plus old and new characters | Replace surrounding characters |
| `sf` / `sF` plus a character | Find surrounding characters forward / backward |
| `sh` plus a character | Highlight surrounding characters |
| `:TSUpdate` | Update installed Treesitter parsers |
| `:checkhealth nvim-treesitter` | Check Treesitter configuration |

Treesitter provides syntax-aware highlighting for Bash, C, C++, HCL/Terraform,
Lua, Python, Vim, and YAML.

### Telescope

| Keybinding | Action |
|---|---|
| `Space ff` | Find files |
| `Space fg` | Search project text |
| `Space fb` | Find open buffers |
| `Space fh` | Search help |

Equivalent commands are `:Telescope find_files`, `:Telescope live_grep`,
`:Telescope buffers`, and `:Telescope help_tags`.

| Inside Telescope | Action |
|---|---|
| `Ctrl+n` / `Ctrl+p` | Selection down / up |
| `Enter` / `Esc` | Open / close |
| `Ctrl+x` / `Ctrl+v` / `Ctrl+t` | Open in horizontal split / vertical split / tab |

### Buffers

| Normal-mode keybinding | Action |
|---|---|
| `Tab` / `Shift+Tab` | Next / previous buffer |
| `Space x` | Close the current buffer (unsaved changes are protected) |
| `Space bp` | Pin / unpin the current buffer |

### Neo-tree

| Keybinding or command | Action |
|---|---|
| `Space e` | Toggle Neo-tree |
| `Ctrl+w`, then `h` | Focus Neo-tree when it is open on the left |
| `Ctrl+w`, then `l` | Move focus from Neo-tree back to the editor on the right |
| `Ctrl+w`, then `p` | Return to the previously focused window |
| `:Neotree` / `:Neotree toggle` | Open / toggle |
| `:Neotree reveal` / `:Neotree close` | Reveal current file / close |
| `Enter` | Open file or folder |
| `a` / `d` / `r` | Add / delete / rename |
| `m` / `c` | Move / copy |
| `q` / `?` | Close / help |

### LazyGit

Open with `Space lg` or `:LazyGit` in Neovim, or run `lazygit` in Bash.

| Keybinding | Action |
|---|---|
| Arrow keys or `h j k l` | Move between panels |
| `Space` | Stage or unstage |
| `c` | Commit |
| `P` / `p` | Push / pull |
| `b` | Branches |
| `q` / `?` | Quit / help |

## tmux

Alacritty automatically attaches to the `main` session or creates it. Window
and pane numbering starts at `1`, and mouse support is enabled.

### Sessions and Windows

| Command or binding | Action |
|---|---|
| `tmux` | Start a default session |
| `tmux new-session -A -s main` | Attach to or create `main` |
| `tmux new -s NAME` / `tmux attach -t NAME` | Create / attach named session |
| `tmux ls` | List sessions |
| `Ctrl+b d` | Detach |
| `Ctrl+b k` | Kill current session with confirmation |
| `Ctrl+b c` | Create window |
| `Ctrl+b n` / `Ctrl+b p` | Next / previous window |
| `Ctrl+b 1` ... `9` | Select window |
| `Ctrl+b q` | Close current window with confirmation |
| `Ctrl+b ,` | Rename the current window (tmux default) |

`Ctrl+b &` is disabled.

### Panes

Splits inside a tmux window are called panes. To switch to a neighboring pane,
press `Ctrl+b`, release both keys, then press the arrow toward that pane.

| Keybinding | Action |
|---|---|
| `Ctrl+b %` | Split left/right (tmux default) |
| `Ctrl+b "` | Split top/bottom (tmux default) |
| `Ctrl+b`, then `Left` / `Right` / `Up` / `Down` | Focus the pane in that direction; keeping `Ctrl` held for the arrow also works |
| `Ctrl+b`, then `o` | Cycle to the next pane in the current window |
| `Ctrl+b x` | Kill pane |
| `Ctrl+b z` | Toggle pane zoom |
| `Ctrl+b {` / `Ctrl+b }` | Move pane left / right |

### Copy Mode

| Keybinding | Action |
|---|---|
| `Ctrl+b [` | Enter copy mode |
| Arrow keys or `h j k l` | Move |
| Drag, double-click, or triple-click | Select without copying |
| `Cmd+c` (macOS) or `Ctrl+Shift+c` (Linux), in Alacritty | Copy the selection to the system clipboard |
| `Ctrl+w` (Emacs mode) or `Enter` (Vi mode) | Copy the selection |
| `q` | Exit copy mode |

## Other Interactive Tools

These tools use their own defaults. Launch them from Bash before using the
keys below.

| Launch | Keybinding | Action |
|---|---|---|
| `ranger` | `h` / `j` / `k` / `l`; `q` | Move left / down / up / right; close the current tab or quit |
| `fzf` | Type to filter; arrow keys; `Enter` / `Esc` | Narrow matches; move through results; accept / cancel |
| `btop` | `?` / `q` | Open help / quit from the main view (installation is best-effort on Linux) |
| `python` or `node` | `Ctrl+d` at an empty prompt | Exit the interactive interpreter |

Activation installs `fzf` but does not enable its Bash keybindings. `Ctrl+r`
at the Bash prompt searches Readline history, not the `fzf` picker.

## Daily Workflow

```text
Open Alacritty -> main tmux session starts
cd PROJECT && nvim
Space e   file tree       
Space ff  find file
Space fg  search text     
Space lg  Git UI
Ctrl+b c  new window      
Ctrl+b %  left/right split
Ctrl+b "  top/bottom split
Ctrl+b, then arrow  switch panes
```
