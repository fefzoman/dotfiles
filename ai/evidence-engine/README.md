# Engineering Evidence Engine

A local, deterministic CLI for collecting code evidence, tracing references, reviewing change impact, and executing policy-defined verification in Git worktrees.

The engine complements the existing navigation toolchain used by Codex and Claude Code. It combines related discovery operations when doing so is useful, preserves evidence across sessions, and reports coverage gaps explicitly. It does not edit source code, determine semantic correctness, or approve verification policies.

The opt-in [evidence-gated workflow](../skills/navigation-retrieval/references/evidence-workflow.md) adds three checkpoints to a session. See the [capability inventory and evaluation](WORKFLOW.md) for what those checkpoints reuse and what they can enforce.

**Use the simplest sufficient tool.** Start with exact search and bounded reads; use the engine when composite discovery, impact analysis, or session recovery would save work.

## When to use it

| Task | Preferred approach |
| --- | --- |
| Known file, symbol, or source range | Exact search and bounded reads |
| Structural code search | AST tools |
| Symbol identity, aliases, or reference resolution | LSP |
| Literal configuration or runtime entry point | Exact search and configuration tracing |
| Complex investigation spanning callers, tests, and configuration | Evidence Engine, when composite retrieval is useful |
| Interrupted investigation or evidence audit | Evidence Engine session and replay |
| Change impact and policy-defined checks | Evidence Engine or direct Git and test commands |

Trace affected callers, contracts, runtime entry points, and relevant tests before editing, including relevant untracked files. The [shared navigation skill](../skills/navigation-retrieval/SKILL.md) describes the workflow for both clients.

## Installation

Requirements: Python 3.11+, Git, and ripgrep. Optional providers include ast-grep, the shared Neovim LSP helper, and smart-read with bounded lexical range support.

Close running clients, execute the retrieval installer from the repository root, and reopen them:

```bash
bash ai/install.sh --retrieval-only
```

The installer places `evidence-engine` in `~/.local/bin`, installs the shared navigation skill, and keeps the supported Python shim first in both saved Codex PATHs. See [retrieval installation and cleanup](../../README.md#retrieval-and-retired-tool-cleanup).

### Preflight

Run once in the actual command environment, and repeat when relevant runtime or configuration changes:

```bash
evidence-engine doctor --json
```

Ensure the supported Python is on `PATH` so test runners and child processes inherit it. Installer checks are local; they do not establish that live clients or their sandboxes work. A runtime preflight also does not verify application behavior.

Without the installed launcher, invoke the script from the repository root:

```bash
python3 ai/evidence-engine/evidence_engine.py doctor --json
```

Use `--repo PATH` to target another Git worktree.

## Quick start

Collect a definition, direct references, and relevant tests:

```bash
evidence-engine investigate \
  --target warning \
  --definition-scope ai/codex \
  --profile local \
  --view compact
```

The investigation creates a session and returns evidence with source locations, identifiers, and coverage information. Keep the returned session identifier if further investigation or verification is needed.

After reviewing the affected code and making the smallest complete change, inspect its impact and prepare verification:

```bash
evidence-engine impact --session SESSION --json
evidence-engine verify --session SESSION --dry-run --json
```

Review the trusted policy and the selected commands. If approved, execute the checks using the reported policy hash:

```bash
evidence-engine verify --session SESSION --approve-policy REVIEWED_SHA256 --json
```

`SESSION` and `REVIEWED_SHA256` are placeholders for values returned by the CLI. A dry run does not execute checks. A successful engine verification covers the selected checks; it is not proof of task correctness.

## Command reference

| Command | Purpose |
| --- | --- |
| `doctor` | Inspect runtime and provider availability. |
| `locate` | Find candidate files or symbols without a composite investigation. |
| `investigate` | Collect evidence and create a session. |
| `status SESSION` | Inspect session state and evidence freshness. |
| `expand SESSION` | Retrieve new or changed evidence, or expand a specific target. |
| `expand SESSION --replay` | Recollect previously delivered evidence ranges. |
| `evidence SESSION EVIDENCE_ID` | Retrieve an individual evidence item. |
| `impact --session SESSION` | Compare current worktree changes against the session baseline. |
| `gate SESSION STAGE` | [Opt into or resume evidence-gated checkpoints](../skills/navigation-retrieval/references/evidence-workflow.md). |
| `verify --session SESSION --dry-run` | Select checks without executing them. |
| `verify --session SESSION --approve-policy HASH` | Execute checks from a reviewed policy. |

Use `--json` where structured output is needed. The examples below use the documented CLI options; consult the installed command help for additional options.

## Investigation

### Select the appropriate profile

Profiles are deterministic collection presets, not guarantees of dependency completeness.

| Profile | Collection scope |
| --- | --- |
| `local` | Direct references and relevant tests. |
| `shared` | Direct evidence and an additional level of caller candidates. |
| `integration` | Evidence with filename-based configuration leads. |
| `unknown` | Initial direct evidence and configuration leads when impact is uncertain. |

Do not select a broader profile merely because more evidence is available. Escalate when the change affects shared contracts, when runtime relationships remain unresolved, or when evidence is insufficient to establish the safety of the change.

### Scope and symbol resolution

- `--definition-scope` limits target discovery without narrowing reference discovery.
- `--reference-scope` limits reference discovery; set it only when the narrower scope is justified.
- Use a `file.py:LINE` target to disambiguate competing definitions.
- Treat lexical mentions and syntactic calls as candidates, not confirmed semantic relationships. LSP can improve symbol resolution, but its coverage depends on the provider.
- `partial` means discovery has limitations; it does not establish complete caller coverage.

### Evidence presentation

Use `--view compact` for agent-facing investigation output. It prioritizes source evidence and identifiers. Output budgets are not model-token budgets, and a compact response is not necessarily a complete investigation.

Read known missing bodies directly rather than repeating the complete investigation. Broaden retrieval only to resolve a concrete missing fact, coverage gap, or stale result.

## Sessions and evidence reuse

```bash
evidence-engine status SESSION
evidence-engine expand SESSION \
  --target file.py:LINE --include caller,test --view compact
evidence-engine expand SESSION --replay --view compact
evidence-engine evidence SESSION EVIDENCE_ID --json
```

| Need | Action |
| --- | --- |
| Check whether prior evidence is usable | `status` |
| Collect additional or changed evidence | `expand` |
| Recover previously delivered ranges | `expand --replay` |
| Retrieve a particular evidence item | `evidence` |
| Read a known missing source range | Direct bounded read |

Check freshness before reusing evidence. Refresh stale evidence rather than reasoning from an outdated snapshot.

Session state is stored privately under `${XDG_STATE_HOME:-~/.local/state}/engineering-evidence`. Sessions are bound to a single worktree and expire after 14 idle days. They store fingerprints, source ranges, and provenance rather than source excerpts. Replay recollects source from the worktree; it is not an archive of historical source content.

## Impact analysis and verification

`impact` compares the current worktree against the session baseline and can identify changes that require broader verification. Its output is advisory, not a complete semantic impact graph.

The repository's [verification policy](../../engine.toml) maps changed paths and escalation conditions to required checks. Review the selected checks and the trusted policy before approving its hash. Commands execute without shell interpolation. Worktree or policy changes invalidate prior verification results.

A required failure or blocker cannot produce a `verified` result. Run additional direct checks when necessary to cover gaps or when that approach is simpler than using the engine.

### Verification discipline

- **Preflight:** establish runtime and tool availability, not application correctness.
- **Baseline and reproduction:** validate the relevant initial state and reproduce a defect when appropriate.
- **Discovery-only handoff:** reuse valid passing checks when command, scope, relevant source, dependencies, runtime, policy, and configuration match. Run checks if provenance is uncertain, reproduction is needed, or the stage explicitly requires them.
- **Final verification:** run all applicable required checks against the final relevant state. A clean baseline does not prove a seeded defect is reproduced, and baseline checks cannot substitute for required post-edit verification.

Review the final diff for unrelated modifications and report any failed, blocked, or unexecuted checks. The optional workflow checks that these decisions and their evidence are present and current; semantic completion remains an engineering decision.

## Limitations

- Static discovery cannot establish the absence of dynamic callers, framework registrations, or configuration-driven execution paths.
- Semantic coverage depends on the installed providers and project configuration. Missing optional providers may reduce discovery coverage.
- Worktree fingerprints do not cover ignored files, nested submodule worktrees, or external LSP configuration. Inspect these inputs directly when relevant.
- The engine does not build a persistent dependency graph or invoke `smart-read index`.
- Composite investigations can return more evidence and require more local execution than direct tools. Use them selectively.

## Development

Run the engine's focused test suite from the repository root using the supported Python runtime:

```bash
python3 -m unittest discover -s ai/evidence-engine -p test_evidence_engine.py
```

Follow the repository's applicable verification policy for broader changes. Keep improvements small and evidence-driven; preserve existing provider interfaces, session freshness checks, and policy approval requirements.

## Project status

The earlier discovery optimization pass is closed. The engine and its gated workflow remain optional; direct tools are the default.

Local experiments demonstrated fewer discovery invocations, but larger initial output. Model-backed experiments did not establish engine-specific token savings. The final selective pilot achieved scope-clean changes and in-agent final checks in 18 of 18 tasks, with 17 of 18 independently accepted; neither arm invoked the engine. The benefit of stage-aware verification reuse has not been measured.

Reopen optimization only for a recurring, measured problem with a small, correctness-preserving solution. Treat timing-related test failures separately. Correct the historical telemetry phase classifier before reusing it for new benchmarks.

### Historical records

The original implementation checkpoints, tool inventory, benchmark reports, and raw sanitized JSONL records are retained in Git at `0ac6c42`:

```bash
git show 0ac6c42:docs/evidence-benchmark.md
git show 0ac6c42:docs/tool-inventory.md
git show 0ac6c42:docs/evidence-pilot-results.jsonl
git show 0ac6c42:docs/evidence-selective-results.jsonl
```

Historical O5 phase correction (annotation v1): the stage-1 checks in `T5-1-S`, `T5-3-B2`, and `T5-3-S` were baseline/no-edit checks, not post-edit checks. They earn no final-state verification credit. The 188.8 seconds of summed suite execution are not measured wall-time savings. Matching endpoint fingerprints alone cannot establish that no edit/revert occurred; use event ordering and mark uncertain attribution as unknown. Preserve the original raw records.
