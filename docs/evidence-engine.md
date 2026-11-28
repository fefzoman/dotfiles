# Engineering Evidence Engine

The engine runs the mechanical parts of a Git worktree investigation in one
invocation. It does not edit source or decide whether a change is correct.
Run it in a trusted worktree with Python 3.11+, Git and ripgrep:

```bash
python3 llm/evidence_engine.py doctor --json
python3 llm/evidence_engine.py locate --query warning --path llm/codex
python3 llm/evidence_engine.py investigate --target warning --path llm/codex --json
```

Use `--repo` when invoking it from another checkout. A directory passed to
`--path` scopes both lookup and reference collection; with a single-file
scope, references are searched across the worktree. Resolve competing
definitions with a narrower path or `--target relative/file.py:LINE`.
Ranked and lexical mentions are candidates, not automatically resolved
symbols. The JSON envelope is versioned; evidence includes source ranges,
method, content hash, and (where applicable) a tool run reference.

LSP, syntax and text answer different questions. The engine reports LSP
locations as resolved references, and calls with a matching name as
syntactic candidates, not necessarily calls to the selected definition.
Filename and symbol mentions in configuration are review leads, not proof
of execution. Review any gaps and trace runtime relationships directly
when they matter. The command may succeed with `partial` evidence:
that means the collection ran, not that coverage or verification is complete.

### Continue or recover a session

```bash
python3 llm/evidence_engine.py expand SESSION --target relative/file.py:LINE --include caller,test --json
python3 llm/evidence_engine.py status SESSION --json
python3 llm/evidence_engine.py expand SESSION --replay --json
python3 llm/evidence_engine.py evidence SESSION --offset 0 --json
python3 llm/evidence_engine.py evidence SESSION EVIDENCE_ID --json
```

An investigation creates a session. With no target, `expand` reruns the
original investigation and emits only new or changed evidence. Use
`--replay` to see previously emitted evidence; use `evidence` with no ID to
page source ranges (30 per page). `--caller-depth` accepts 1–3 and follows
syntactic caller candidates, at most eight definitions per operation. For
larger traversals, expand individual `file:line` targets. A path identifies
the selected worktree; a session cannot be used in another one.

`--max-output-bytes` is a soft source-evidence budget. Essential metadata
and omitted references can exceed it; oversized responses are limited to
a compact envelope. No definition body is silently cut in half. Use a
larger budget or retrieve a specific range. The engine does not estimate tokens.

State stays outside the worktree in
`${XDG_STATE_HOME:-~/.local/state}/engineering-evidence`. Session directories
are private and inactive sessions expire after 14 days, pruned on creation
of a new session. Discovery persists hashes, ranges and run metadata, not
source excerpts or raw tool streams. Replay reads the live source only
after checking the snapshot. Normal worktree edits and new files invalidate
old evidence; ignored files, nested submodule worktrees and external LSP
configuration are not covered by the fingerprint. Re-run discovery when
those inputs matter.

## Implementation checkpoints

**Phase 0:** See the [tool inventory and baseline](tool-inventory.md).

**Phase 1:** Added one locally runnable module and temporary-Git tests. Reused
native ast-grep JSON, the shared Neovim helper, and lexical smart-read ranges.
Python's built-in AST preserves decorators and identifies call shapes without
running a second parser. No package scaffolding or dependency was needed.
The standalone PATH copy of smart-read was too old for bounded ranked search,
so the repository runner prefers the current checkout.

`python3 -m unittest discover -s llm -p test_evidence_engine.py` passed
(8 tests). The two [baseline tasks](tool-inventory.md#repeatable-discovery-baseline)
each took one engine invocation, with four recorded adapter runs plus Git
root resolution. Localized discovery returned 7358 B in .877 s, and shared
discovery 8695 B in 1.041 s. These were more bytes and slower than the manual
baseline, in exchange for fewer agent actions and additional structured
evidence. The engine found the localized production caller and direct tests,
and all three shared call sites; large caller bodies and indirect tests
still require targeted follow-up. This justified adding replay and delta
responses, not a new search or graph cache.

**Phase 2:** Added atomic, private JSON sessions rather than SQLite. Overlaps
merge with provenance; expansion reruns discovery instead of reusing cached
search results. Git's visible file set, working content, index and status
form the snapshot; discovery checks it before and after collection.
`python3 -m unittest discover -s llm -p test_evidence_engine.py` passed
(12 tests), including a same-size edit with unchanged mtime, a new external
caller, stale replay refusal, bounded traversal, tiny-budget recovery, and
state expiry. Content hashing reads the visible worktree and may be costly
in large repositories.
