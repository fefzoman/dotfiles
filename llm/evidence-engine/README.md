# Engineering Evidence Engine

Keep exact search and bounded reads as the default. Use AST for code shape
and LSP when symbol identity matters. Reach for the optional
Evidence Engine when collecting several kinds of
evidence, mapping impact, or resuming a session would save work. It does not
edit source or approve policies. Trace shared callers, including relevant
untracked files, whichever route you use. The
[navigation skill](../skills/navigation-retrieval/SKILL.md) is shared by
Codex and Claude Code.

## Install and preflight

Close running clients and run `bash llm/ai-install.sh --retrieval-only`
from the repository root. See the [retrieval setup](../../README.md#retrieval-and-retired-tool-cleanup)
for what the refresh changes. Run the examples below from the repository
root unless you pass `--repo PATH`.

### Preflight once per environment

The engine requires Python 3.11+, Git and ripgrep. The installer checks the
saved Codex command PATHs and the inherited Python used by child processes.
The sourced launcher sets the shell PATH used by Claude Code. These are
local checks, not a test of live profile loading or a client's sandbox.
If working in a different command environment, put the supported Python
first on PATH before running checks; an absolute launcher alone does not
fix a separate shell's PATH.

```bash
export PATH="$HOME/.local/bin:$PATH"
python3 -c 'import subprocess, sys, tomllib; print(sys.executable); subprocess.run(["python3", "-c", "import sys, tomllib; print(sys.executable); assert sys.version_info >= (3, 11)"], check=True)'
evidence-engine doctor --json
evidence-engine investigate --target warning --definition-scope llm/codex --profile local --view compact
```

From a checkout without an installed launcher, substitute
`python3 llm/evidence-engine/evidence_engine.py` for `evidence-engine`.
Use `--repo PATH` to target another worktree. Missing required tools block
the command; missing optional providers limit coverage. A `partial` result
means the command ran, not that discovery is complete.

## Discover and reuse evidence

Use `locate` for a lookup without caller discovery. `investigate` creates a
session. Its `local` preset finds direct references and tests; `shared` adds
another level of caller candidates; `integration` adds filename config
leads; `unknown` starts with direct evidence and config leads. Narrowing
`--definition-scope` leaves references worktree-wide by default. Use
`--reference-scope` only to bound them deliberately. Legacy `--path` cannot
be combined with the scope flags. When a name is ambiguous, use a narrower
scope or pass `file.py:LINE` as the target.

```bash
evidence-engine status SESSION
evidence-engine expand SESSION --target file.py:LINE --include caller,test --view compact
evidence-engine expand SESSION --replay --view compact
evidence-engine evidence SESSION EVIDENCE_ID --json
```

Read a known missing body directly; use `expand` for a missing relationship
or `evidence` for a particular range. `expand` returns new or changed
evidence; replay recollects and includes previously delivered ranges. Check
`status` before reuse and refresh stale evidence. Compact output prioritizes
source and stable IDs; full JSON retains detail; diagnostic output exposes
fingerprints and tool runs. The output budget is not a token count. Use
`evidence ... --lines START:END` when a recorded range is too large.

Private sessions live in
`${XDG_STATE_HOME:-~/.local/state}/engineering-evidence` and expire after 14
days of inactivity. Sessions belong to one worktree and store fingerprints,
ranges and provenance rather than source excerpts. Ignored files, nested
submodules and external LSP configuration are outside the fingerprint.
Check those inputs directly when relevant. Syntax and text matches are
candidates, not a complete caller graph or proof of execution.

## Review impact and verify the final state

```bash
evidence-engine impact --session SESSION --json
evidence-engine verify --session SESSION --dry-run --json
evidence-engine verify --session SESSION --approve-policy REVIEWED_SHA256 --json
```

Impact compares the worktree with the session baseline. It flags structural
changes and can escalate verification, but cannot establish complete
coverage. The [dotfiles policy](../../engine.toml) maps paths and escalations to
required checks. A dry run executes nothing. Review the selected commands
and policy in the trusted worktree before approving its hash. Checks run
without shell interpolation; results are tied to the policy and worktree
fingerprints. A changed policy or worktree invalidates old results.
Required failures or blockers cannot produce `verified`.

You can run checks directly without an engine session. Reuse matching
passing baseline checks for unchanged discovery only; preflight does not
verify source, and a clean baseline does not reproduce a seeded defect.
At completion, review the task-relative diff and run all required checks
on the final relevant state. `verified` covers the selected checks, not
task correctness. To run the focused engine suite:

```bash
python3 -m unittest discover -s llm/evidence-engine -p test_evidence_engine.py
```

## Final adoption

Implementation and planned optimization are closed. In
[isolated command comparisons](../../docs/evidence-benchmark.md#discovery-comparison),
one engine invocation replaced three or four manual commands but returned
more initial output. Earlier model-backed runs did not establish
engine-specific token savings. Better scope discipline and final-check
coverage followed runtime and guidance changes; that comparison does not
establish cause. Neither arm invoked the engine in the
[18-task selective pilot](../../docs/evidence-benchmark.md#o5-matched-results), so
it shows no engine or replay advantage. Verification reuse is implemented
as guidance; its savings are unmeasured. Historical
[phase corrections](../../docs/evidence-benchmark.md#c0c2-closeout) remain separate
from raw records; timing failures remain separate from workflow changes.
Fix the historical collector before relying on it again.

Reopen optimization only for a recurring problem in everyday use. Establish
a baseline and choose the smallest change that preserves correctness. No
new orchestration, persistent language servers, caches, renderer work or
benchmark campaign is planned.
