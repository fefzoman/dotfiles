# Engineering Evidence Engine

The engine runs the mechanical parts of a Git worktree investigation in one
invocation. It does not edit source or decide whether a change is correct.
Run it in a trusted worktree with Python 3.11+, Git and ripgrep:

```bash
python3 llm/evidence_engine.py doctor --json
python3 llm/evidence_engine.py locate --query warning --path llm/codex
python3 llm/evidence_engine.py investigate --target warning --path llm/codex --json
```

After the normal dotfiles setup or `bash llm/ai-install.sh --retrieval-only`,
run `python3 "$HOME/.config/dotfiles/evidence_engine.py"` from any trusted
Git worktree. The shared navigation skill uses the same workflow for
Codex and Claude. No added hook forces the engine to run; direct tools
are still appropriate for known ranges and unresolved gaps.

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
If a recorded range is too large for the transport limit, request a smaller
source range with `evidence SESSION EVIDENCE_ID --lines START:END`; use a
direct file read for individual lines that are too large to emit.

State stays outside the worktree in
`${XDG_STATE_HOME:-~/.local/state}/engineering-evidence`. Session directories
are private and inactive sessions expire after 14 days, pruned on creation
of a new session. Discovery persists hashes, ranges and run metadata, not
source excerpts or raw tool streams. Replay reads the live source only
after checking the snapshot. Normal worktree edits and new files invalidate
old evidence; ignored files, nested submodule worktrees and external LSP
configuration are not covered by the fingerprint. Re-run discovery when
those inputs matter.

### Review impact and run checks

```bash
python3 llm/evidence_engine.py impact --session SESSION --json
python3 llm/evidence_engine.py verify --session SESSION --dry-run --json
python3 llm/evidence_engine.py verify --session SESSION --approve-policy REVIEWED_SHA256 --json
```

Impact compares the initial index, status and content fingerprints with the
current worktree. It reports staged and unstaged changes and identifies
pre-existing overlap without assuming who made each edit. Git detects staged
renames; an unstaged rename is inferred only for unique, identical content.
Modified unstaged renames may appear as a deletion and an addition. Python
hunks are mapped against the current AST where the committed baseline is
usable. Signature, decorator and other structural changes, dependency and
configuration paths, and recognized concurrency markers can escalate checks.
The reported references are scoped text evidence, not a complete impact graph.
Use `--escalate shared_contract` or `--escalate unknown_impact` for risks the
engine cannot infer.

The [dotfiles policy](../engine.toml) covers the engine, selected Codex
hook and idle-compaction tests, and retrieval. Other areas still need
repository or agent judgment; an uncovered escalation blocks successful
verification. A policy is TOML with `schema_version = 1`, `[[checks]]`
(ID, argv, required flag, optional cwd and timeout), and `[[rules]]` (ID,
path patterns and check IDs). Patterns are matched against whole
worktree-relative paths with Python's `fnmatch` (a star can cross directories).
Top-level `mandatory` checks always apply. The `[escalation]` table can
require broader checks. Exact argv entries `{changed_paths}`,
`{changed_python_files}`, and `{related_test_paths}` expand to separate
checkout-root-relative arguments. Empty required selections block
verification instead of running an unbounded command.

`--dry-run` never executes checks. Review the policy and the selected
commands in the trusted worktree, then pass its reported SHA-256 to execute
that exact policy. Don't approve a hash from an untrusted source. Commands
run without shell interpolation, with a minimal inherited environment, a
timeout, bounded output, and private logs in the session folder. Logs
contain what the approved command printed; don't configure checks that
print secrets. Results carry the policy hash and worktree fingerprint.
`status` marks results stale after edits. It does not conflate old
discovery evidence with current verification.

Exit 0 means a command ran, or for an executing `verify` that at least one
applicable required check passed and none failed or remained incomplete.
Dry-run exit 0 means a usable plan, not verification. Exit 1 means a
required check failed, 2 means invalid input or policy, and 3 means
blocked or incomplete. A required failure takes precedence over other
verification gaps. Read the statuses and the original check exit codes.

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

**Phase 3:** Reused Git's porcelain/index/diff contracts and the standard
library to map task-relative impact and select explicit TOML checks. Policy
execution requires review and a matching hash; it never follows commands
from source comments or discovery output. Impact is advisory, and a
signature or unsupported mapping can select broader checks or block.
`python3 -m unittest discover -s llm -p test_evidence_engine.py` passed
(19 tests), including real Git staged and unstaged renames, deletion and
untracked paths, dirty-tree overlap, a successful focused unittest run,
a broader failing run, stale verification, unavailable and timed-out
checks, empty test selection, and approval invalidation.

**Phase 4:** Extended the existing navigation skill and `llm/AGENTS.md`,
and integrated the CLI into the existing retrieval installer. A temporary
home confirmed that all four Codex/Claude profiles received the same skill,
`--retrieval-only` copied the CLI and the existing LSP helper, and
`--docs-only` did not install the CLI. From this Codex session, a clean
local Git copy of dotfiles went through investigation, a single simulated
edit to `warning`, impact, dry-run, approved `compact-warning` unittest
(exit 0), verified status, and replay. The fixture changed only the intended
source file. `bash -n llm/ai-install.sh` and all 19 engine tests passed.
No live profile was changed or separate model-backed client session started.

**Phase 5:** See the [benchmark and acceptance results](evidence-benchmark.md).
Removed repeated process work without persisting search results. Delta
responses now reissue an existing range if its provenance or relationship
changes, but not when only a transient tool run ID changes.
