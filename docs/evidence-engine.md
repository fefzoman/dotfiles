# Engineering Evidence Engine

The engine runs the mechanical parts of a Git worktree investigation in one
invocation. It does not edit source or decide whether a change is correct.
Start with exact search and bounded reads when you know the target. For example,
trace a hook path from its JSON registration through the installer rather than
investigating every symbol with the same name. Use targeted LSP or syntax when
identity is ambiguous. Use the engine when combined evidence, impact analysis,
or session recovery saves work. Shared contracts still require worktree-wide
caller discovery, including relevant untracked files, whichever route you use.

### Final adoption

Implementation and planned optimization are closed. Direct investigation is
the default; AST and LSP are selective, and smart-read retains its existing
lookup and indexing capabilities. The engine remains optional, with evidence
persistence, provenance and replay, impact analysis, freshness checks and
policy-driven verification intact. The
[shared navigation skill](../llm/skills/navigation-retrieval/SKILL.md)
is the operational guide for both clients. No new orchestration, persistent
language servers, caches, or renderer work is planned.

In [isolated command comparisons](evidence-benchmark.md#discovery-comparison),
one engine invocation replaced three or four manual discovery commands on
the tested fixtures, but returned more initial output. The earlier
[model-backed experiments](evidence-benchmark.md#model-backed-pilot-results)
did not establish engine-specific token savings. Runtime stabilization and
revised instructions preceded better scope discipline and final-check
coverage in the [18-task selective pilot](evidence-benchmark.md#o5-matched-results);
that comparison does not establish cause. Neither pilot arm invoked the
engine, so those runs do not validate an engine or replay advantage.
Stage-aware reuse is implemented as guidance, but its efficiency is
unmeasured. The [O5 closeout](evidence-benchmark.md#c0c2-closeout) records
the phase correction separately from the raw records. Timing failures remain
separate; correct the historical collector before relying on it again.

The implementation, adaptive-delivery and selective-optimization plans are
historical; deferred items are not an active backlog. Reopen only if everyday
use reveals a recurring problem (excessive context, repeated discovery or
checks, missed callers, failed recovery, slow execution, or scope and
completion violations). Establish a baseline for that problem and select the
smallest change that preserves correctness. No further benchmark campaign is
scheduled.

### Preflight once per environment

EEE requires Python 3.11+, Git and ripgrep. Dotfiles base setup provides the
`$HOME/.local/bin/python3` shim (currently Python 3.13). Full AI setup puts
that directory first in Codex's command PATH and in the sourced shell for
both clients. Retrieval-only prepends the same directory to each saved
Codex command PATH and preserves other settings. Docs-only leaves the PATH
and engine alone. If a client starts with a different PATH, set it in the same
command environment as verification; an absolute interpreter by itself does
not fix bare `python3` calls in approved checks or their children.

For an existing installation, use the
[retrieval-only refresh](../README.md#retrieval-and-retired-tool-cleanup)
after closing running clients. It installs the shared skill and
`~/.local/bin/evidence-engine` without upgrading tools. The installer checks
that a child `python3` inherits the supported interpreter and that Git and
ripgrep are available on the installer and saved Codex PATHs. It also checks
the shared skill in each profile and runs the installed engine's `doctor`.
Restart clients and shells afterward. These local checks do not exercise
live client loading or sandbox behavior.

```bash
export PATH="$HOME/.local/bin:$PATH"
python3 -c 'import shutil, subprocess, sys, tomllib; print(sys.executable, sys.version.split()[0], flush=True); print(*(shutil.which(tool) for tool in ("git", "rg")), sep="\n", flush=True); subprocess.run(["python3", "-c", "import sys, tomllib; print(sys.executable, sys.version.split()[0]); assert sys.version_info >= (3, 11)"], check=True)'
python3 llm/evidence_engine.py doctor --json
python3 llm/evidence_engine.py investigate --target warning --definition-scope llm/codex --profile local --view compact
```

After the normal dotfiles setup or `bash llm/ai-install.sh --retrieval-only`,
use `"$HOME/.local/bin/evidence-engine"`
instead of the checkout script. Without dotfiles, put your provisioned
compatible interpreter on PATH instead. If the preflight fails, check the
resolved interpreter and repair the environment rather than retrying or
changing the application. A missing required tool blocks the check; a
missing optional provider is a coverage gap when relevant. For an agent
experiment, run the preflight in the actual agent command environment, not
just in the operator shell.

Use `--repo` when invoking it from another checkout. `--definition-scope`
narrows lookup without narrowing callers, tests or config leads. References
default to the repository; use `--reference-scope DIR` only for an intentionally
bounded search (or `repository` to request the root explicitly). The legacy
`--path` still scopes both to one directory, or searches for references
repository-wide if passed a file. It cannot be combined with the scope flags
on the same command. Resolve competing definitions with a narrower scope or
`--target relative/file.py:LINE`.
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

### Pick a preset for the work

Use `locate` for lookup, without investigating callers. `local` collects
direct references and tests; `shared` also follows a second level of
syntactic caller candidates. Both retain explicit symbol mentions in
supported config files. `integration` adds filename-only config leads to
shared discovery. `unknown` (the default with independent scopes) starts
with direct evidence plus filename config leads. These are deterministic
bounds, not a judgment that verification is sufficient. An explicit
`--caller-depth` overrides the preset. New routing options report requested
and effective scopes, depth and config coverage. The legacy invocation
keeps its original collection defaults.

### Continue or recover a session

```bash
python3 llm/evidence_engine.py expand SESSION --target relative/file.py:LINE --include caller,test --json
python3 llm/evidence_engine.py status SESSION --json
python3 llm/evidence_engine.py expand SESSION --replay --view compact
python3 llm/evidence_engine.py status SESSION --view diagnostic
python3 llm/evidence_engine.py evidence SESSION --offset 0 --json
python3 llm/evidence_engine.py evidence SESSION EVIDENCE_ID --json
```

An investigation creates a session. `expand` inherits the original scopes
and preset unless overridden for that invocation. Changing the preset
selects its depth unless you also supply a depth. With no overrides,
`expand` recollects the original investigation and emits only new or
changed evidence. `--replay` recollects and also emits previously delivered
ranges; it does not serve stale snippets from disk. Use `evidence` with no ID
to page stored ranges (30 per page); stale sessions refuse stored-source
retrieval until refreshed. `--caller-depth` accepts 1–3 and follows
syntactic caller candidates, at most eight definitions per operation. For
larger traversals, expand individual `file:line` targets. A path identifies
the selected worktree; a session cannot be used in another one.

Use returned source while it is fresh. Read a known missing body directly,
retrieve an omitted ID with `evidence`, or use targeted `expand` for a missing
relationship. After interruption, check `status` before replaying; refresh
stale evidence before relying on it. Start another investigation only for a
different question.

`--view compact` emits JSON with verbatim source, stable evidence IDs,
locations, relationships, coverage and gaps. It spends the source budget on
the target, direct caller and test ranges first, then other ranges. It leaves
hashes, tool traces and run IDs in the session. `--view full --json` retains the
usual schema and detail; existing commands keep their default output.
`--view diagnostic` emits JSON with details such as discovery adapter times
and, on `status`, the stored/current fingerprints and latest discovery runs.
Changing views does not make an already delivered source new; use replay or
retrieve a specific ID to inspect additional provenance.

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
configuration are not covered by the fingerprint. Independent-scope or
profile investigations use only fingerprinted regular files as source.
Lexical tools may respect narrower ignore rules or output limits. Inspect
excluded inputs directly when relevant.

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

You do not need an engine session to run the same checks directly. For
example, a localized quota-predicate fix requires the `compact-warning`
command below. A hook registration fix also calls for parsing its JSON,
tracing the installed target, and checking installer syntax; report if the
live Codex hook was not exercised. A shared signature change requires these
four suites under the current policy, not just the nearest passing test:

```bash
export PATH="$HOME/.local/bin:$PATH"
python3 -m unittest discover -s llm/codex -p test_codex_compact_warning.py
python3 -m unittest discover -s llm -p test_evidence_engine.py
python3 -m unittest discover -s llm -p test_idle_compact.py
python3 -m unittest discover -s llm/codex -p test_idle_compact.py
```

Check the current policy and repository instructions before selecting checks.
Separate environment preflight from verification on a known source state.
Reuse valid baseline results only at an unchanged discovery handoff; use a
targeted check when reproducing a defect or resolving a gap. The
[shared skill](../llm/skills/navigation-retrieval/SKILL.md#verify-and-stop)
defines the reuse conditions.
Review the task-relative diff including relevant untracked files, preserve
user changes, and rerun affected checks after further edits. An engine
`verified` result covers the selected checks, not task semantics. Call the
task complete only when the requested behavior, scope and required checks
are verified on the final state; distinguish failed, blocked and unexercised
behavior in the report.

## Historical implementation checkpoints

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

### Phases 6–8 checklist

- [x] Pin the Phase 0–5 implementation and record telemetry capabilities,
  the B/C/D task corpus, and per-run metrics in the [benchmark report](evidence-benchmark.md).
- [x] Separate definition and reference scope. Verify cross-directory callers,
  tests and config; restricted and legacy scopes; ambiguity, external paths,
  ignored files, submodule boundaries, and refresh after a new caller.
- [x] Project compact/full/diagnostic views over the same stored evidence.
  Verify deltas, replay, tiny budgets, oversized definitions and retrieval.
- [x] Add deterministic presets to the existing skill. Check the installer
  in temporary homes for all four client profiles; docs-only still does not
  install the CLI and neither mode adds a hook.
- [x] Run the local B/C/D discovery checks. Both compact projections are smaller
  on equal evidence; D's actual recipe is not smaller or faster than C on
  these fixtures.
- [x] Run the 27 matched model-backed workflows. The [benchmark report](evidence-benchmark.md#model-backed-pilot-results)
  records actual usage, verification gaps, and the recommendation to use the engine selectively.
- [x] Defer Phase 8: the pilot did not justify new optimization or state.

The changes preserve the default full JSON contract, the legacy directory
behavior and the original query of an existing session. Compact is opt-in
at the CLI and selected by the skill. Replay still recollects rather than
returning stale source; `evidence` is the path for a fresh stored range.
Impact and verification still use the existing policy and approval rules;
discovery settings do not reduce verification requirements.

The local regression run completed 125 tests with two optional language
server subtests skipped (Bash and SQL). Python compilation, installer shell
syntax, documentation links and whitespace passed. A disposable checkout
passed investigation with the installed CLI, a localized edit, impact, a
reviewed `compact-warning` check, status and replay. This establishes tested
behavior, not complete runtime caller coverage or model efficiency.

### Selective optimization checklist

- [x] **O0 — baseline.** Started from `a6c42a48419d33bf658f5fc7f352adf5b5eacd0c`
  with only an unrelated untracked `.DS_Store`. Compared the existing engine,
  shared skill, installer and profile settings, `engine.toml`, deterministic
  benchmark runner and [historical 27-run report](evidence-benchmark.md).
  The historical JSONL and policy are unchanged.
- [x] **O1 — runtime implementation.** Here bare Python resolved to Apple
  3.9.6 and reproduced the `tomllib` error. Existing `base-common.sh` shims
  resolve to Homebrew Python 3.13.18. The AI installer now keeps the shim
  directory first when sourced for either client and when recording both
  Codex command PATHs; partial modes preserve saved profile settings. The
  engine rejects old Python before importing verification code. Verification
  still inherits allowlisted PATH and executes the exact reviewed argv.
- [x] **O1 — actual agent-command gate.** After the preliminary OS sandbox
  check, two authorized, uncounted Codex 0.172.0 sessions verified Python
  3.13, nested bare Python and the frozen compact-warning and idle suites
  inside the actual pilot agent command sandbox. The S smoke also passed
  installed doctor and investigation. Live client hooks remain unexercised.
- [x] **O2–O4 — workflow and safeguards.** Both clients receive the same
  direct-first routing, evidence reuse and completion guidance. Regression
  coverage includes omitted source, unchanged deltas, replay of refreshed
  source, dirty-worktree impact, and a shared contract with an untracked
  consumer and required broader checks. The historic localized quota seed
  failed before the one-file fix and passed after it, including the exact
  reset boundary. No application logic, CLI schema, or policy rules changed.
- [x] **O5 — matched follow-up.** The [matched B2/S results](evidence-benchmark.md#o5-matched-results)
  report actual model outcomes separately from deterministic verification.
- [x] **O6 — first targeted change.** Avoid repeating valid baseline
  checks at unchanged discovery-only handoffs. Final-state verification
  stays mandatory. [Measured cause and limits](evidence-benchmark.md#o6-first-optimization).

**Deterministic checks.** Baseline: 125 `llm` tests (two optional Bash/SQL
language-server cases skipped) and 29 Codex tests, exit 0. After edits,
the engine (27), isolated idle (53), Codex (29), installer/config (26)
and profiler (27) suites each exited 0. Installer syntax, compilation,
links and whitespace passed. The aggregate `llm` rerun exited 1: 127 tests,
one existing idle focused-handoff assertion failure and the two optional
skips. The isolated suite and a single-test rerun passed, but a fixed clock
reproduced the same failure (exit 1) on unchanged baseline and current
code: the transcript rounds the fixture timestamp up to a microsecond,
making the original checkpoint appear stale. No idle logic or assertions
were changed. The OS sandbox smoke used temporary profiles and kept all
required suites executable; Bash/SQL providers and ranked range discovery
were unavailable there and not required. No full networked installation
or live profile update was performed.

The O6 guidance change passed 27 engine tests and 29 installer/navigation
tests (two optional language-server subtests skipped). These checks establish
compatibility, not the model-level savings of the new instruction.
