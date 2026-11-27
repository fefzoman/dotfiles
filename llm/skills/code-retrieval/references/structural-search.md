# Structural search with ast-grep

Use `ast-grep` when syntax matters, even for a one-off question. For a simple pattern,
use `run` with an explicit language and a narrow path. For example, find actual
Python calls to `subprocess.run`, not mentions in comments or strings:

```sh
rtk ast-grep run --lang python --pattern 'subprocess.run($$$ARGS)' --heading never PATH
```

Use `scan` for node kinds or relationships such as `await` inside a loop. For
example, list files with bare `except` handlers without printing the matches:

```sh
rtk ast-grep scan --inline-rules '{"id":"bare-except","language":"Python","rule":{"kind":"except_clause","regex":"^except\\s*:"}}' --files-with-matches PATH
```

Keep searches read-only. If the syntax is unknown, use `smart-read search --lexical`
to find an example first. Test new patterns against a known match and non-match,
including multiline or reordered arguments when relevant. An empty result can
mean the pattern is wrong. Syntax matches don't resolve imports or aliases. If
`ast-grep` isn't installed, use bounded `rg` and the project's parser; don't
install it mid-task.
