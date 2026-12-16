# Experimental Smart Read for Claude Code

This local plugin is qualified on Claude Code **2.1.347**. The normal dotfiles
installer does not enable it. It requires Smart Read at
`~/.local/bin/smart-read` and does not change permission or sandbox settings.

From the dotfiles root, add the local marketplace and install the plugin:

```sh
claude plugin marketplace add "$PWD/ai/claude"
claude plugin install smart-read-retrieval@dotfiles-experiments --scope user
```

Start a fresh ordinary `claude` session. The enabled plugin offers
`find_implementation(query, scope?)` upfront, without a task mode or Tool Search.
Use a repository-relative file or a directory with a trailing slash as the
optional scope (for example, `ai/hooks/`). Scope narrows returned hits, not
Smart Read's worktree refresh or cache. Do not broaden Bash permissions to make
the tool work. The model still chooses the operation and judges the result.

To roll back, uninstall the plugin and start a fresh session:

```sh
claude plugin uninstall smart-read-retrieval@dotfiles-experiments --scope user
```

If no other plugin uses this marketplace, optionally remove it with
`claude plugin marketplace remove dotfiles-experiments`.
