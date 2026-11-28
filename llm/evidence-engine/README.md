# Engineering Evidence Engine

Start with exact search and bounded reads. Use AST for code shape and LSP for symbol
identity. Use the optional engine only when combining evidence, mapping impact, or
resuming a session saves work. It never edits source or approves policies. Trace
shared callers, runtime entry points, and tests, including relevant untracked files.
The [navigation skill](../skills/navigation-retrieval/SKILL.md) covers both Codex and
Claude Code.

## Install and preflight

Close running clients and run `bash llm/ai-install.sh --retrieval-only` from the
repository root, then reopen them. The [refresh](../../README.md#retrieval-and-retired-tool-cleanup)
installs `~/.local/bin/evidence-engine` and the shared skill, keeps the Python shim
first in both saved Codex PATHs, and checks child Python, Git, ripgrep, and engine
availability locally. It does not exercise live clients or their sandboxes.

### Preflight once per environment

The engine requires Python 3.11+, Git, and ripgrep. Keep the supported Python on
PATH in the actual command environment so checks and child processes inherit it.

```bash
evidence-engine doctor --json
evidence-engine investigate --target warning --definition-scope llm/codex --profile local --view compact
```

Without the launcher, run `python3 llm/evidence-engine/evidence_engine.py` from
the repository root. Use `--repo PATH` to target another worktree. Optional
providers can include ast-grep, the shared Neovim LSP helper, and smart-read
with bounded lexical ranges. The engine does not build a graph or run
`smart-read index`. Missing providers can limit coverage; `partial` does not
mean discovery is complete. Text and syntax matches are candidates, and LSP
coverage depends on the provider; none rules out dynamic callers.

## Discover and reuse evidence

Use `locate` for lookup alone. `investigate` creates a session: `local` finds
direct references and tests, `shared` follows another level of caller
candidates, and `integration` adds filename config leads. `unknown` starts
with direct evidence and config leads. `--definition-scope` does not narrow
references; set `--reference-scope` only deliberately. Use `file.py:LINE` to
disambiguate a target.

```bash
evidence-engine status SESSION
evidence-engine expand SESSION --target file.py:LINE --include caller,test --view compact
evidence-engine expand SESSION --replay --view compact
evidence-engine evidence SESSION EVIDENCE_ID --json
```

Read known missing bodies directly. Use `expand` for new or changed evidence,
`--replay` to recollect previously delivered ranges, or `evidence` for a specific
ID. Check status before reuse and refresh stale evidence. Compact output
prioritizes source and IDs; the output budget is not a token count.

Private sessions live in `${XDG_STATE_HOME:-~/.local/state}/engineering-evidence`,
belong to one worktree, expire after 14 idle days, and store fingerprints,
ranges, and provenance rather than source excerpts. Inspect ignored files,
nested submodules, and external LSP configuration directly when relevant:
the fingerprint does not cover them.

## Review impact and verify

```bash
evidence-engine impact --session SESSION --json
evidence-engine verify --session SESSION --dry-run --json
evidence-engine verify --session SESSION --approve-policy REVIEWED_SHA256 --json
```

Impact compares against the session baseline and may escalate checks. The
[policy](../../engine.toml) maps paths and escalations to required checks.
Dry-run executes nothing. Review the trusted policy and commands before
approving its hash. Checks run without shell interpolation; a changed
worktree or policy invalidates results. Required failures or blockers cannot
produce `verified`, which covers selected checks, not task correctness.

Run checks directly when simpler. Reuse passing baseline results during
unchanged discovery only when command, scope, source, dependencies, runtime,
policy, and configuration match. Preflight does not verify source, and a clean
baseline does not reproduce a seeded defect. Run all applicable required
checks on the final state. For the engine suite:

```bash
python3 -m unittest discover -s llm/evidence-engine -p test_evidence_engine.py
```

## Final adoption

- In isolated local comparisons, one engine invocation replaced three or
  four manual commands but returned more initial output. Earlier model runs
  did not establish engine-specific token savings.
- In O5, 18/18 tasks were scope-clean and passed in-agent final checks; 17/18
  met independent acceptance. Better discipline followed runtime and guidance
  changes, but the comparison does not establish cause. Neither arm invoked
  the engine, so O5 does not show an engine or replay advantage.
- **O5 phase correction (annotation v1):** Stage 1 of T5-1-S, T5-3-B2, and
  T5-3-S each ran four suites on the unchanged seeded discovery tree. Those
  12 passes are `baseline/no-edit`, not `after-edit`, and earn no final-state
  credit. The collector defaulted to `after-edit` without an edit event.
  Matching endpoint snapshots alone cannot rule out edit/revert; check event
  ordering and use `unknown` when evidence is insufficient. The 188.8 summed
  suite seconds are not wall-time savings. Reuse guidance is implemented;
  its effect remains unmeasured.
- Timing failures stay separate. Fix the historical phase classifier before
  reusing it. Implementation and planned optimization are closed; reopen
  only for a recurring problem with a measured baseline and a small,
  correctness-preserving fix.

The full report (including implementation checkpoints), tool inventory,
and unmodified JSONL are in Git at `0ac6c42`. Use
`git show 0ac6c42:docs/<file>` with `evidence-benchmark.md`,
`tool-inventory.md`, `evidence-pilot-results.jsonl`, or
`evidence-selective-results.jsonl`.
