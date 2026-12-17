---
name: adaptive-context-hierarchy
description: Create, audit, or incrementally update a repository's agent context hierarchy. Inspect actual architecture, entry points, caller relationships, existing documentation, and verification paths; then write minimal scoped instructions, navigation indexes, and evidence-backed knowledge files that agents load on demand. Use when bootstrapping or improving repository context for coding agents, reducing repeated exploration, or reorganizing stale agent documentation. Do not invoke for routine code changes unless context maintenance is explicitly requested.
disable-model-invocation: true
---

# Adaptive Context Hierarchy

## Objective

Build the smallest repository-specific context hierarchy that helps coding agents find the right code, trace callers before editing, make the smallest complete change, and run focused checks.

Optimize the total cost of a correct change: exploration, context consumption, maintenance, verification, and rework. Never trade correctness for tokens.

The hierarchy reflects the actual repository, not a template. Create a file only when its navigation or knowledge value outweighs its loading and maintenance cost.

**What earns a place:** task-to-location routing, non-obvious entry points and callers, invariants, pitfalls, rationale, conventions that differ from tool defaults, and verified test commands.
**What does not:** directory listings, dependency lists, generic architecture overviews, symbol inventories, or anything an agent can recover with one `ls`, `rg`, or manifest read.

## 1. Inspect before designing

1. Find the repository root. Run `git status --short` if Git is available and preserve existing user changes. Read all applicable agent instructions first: `AGENTS.md`, `.claude/AGENTS.md`, `.claude/rules/`, `.claude/skills/`, and other tools' rule files (`.cursor/rules/`, `.github/copilot-instructions.md`, etc.).
2. Determine which agents the repository serves (see §2.1). Do not create files for tools that are neither requested nor evident.
3. List tracked files with bounded commands (`git ls-files`, `rg --files`). Exclude dependencies, generated artifacts, caches, build output, and unrelated nested repositories. Never read secrets, large datasets, or full logs.
4. Inspect READMEs, architecture notes, manifests, workspace definitions, CI, test configuration, and deployment entry points. Reuse good documentation by pointing to it; do not copy it.
5. Identify meaningful components from ownership boundaries, runtime entry points, packages, services, pipelines, and shared contracts. A directory is not automatically a component.
6. For candidate components, trace representative entry points, callers, downstream dependencies, external interfaces, and tests with symbol navigation and targeted search. Record only supported, useful relationships. Do not build an exhaustive call graph.
7. Note the gaps that force repeated exploration: hidden entry points, non-obvious dependencies, critical invariants, tricky test commands, cross-component impact boundaries.

**Protect the main context.** On anything beyond a small repository, delegate broad sweeps (steps 3–6) to read-only exploration subagents, one per area if useful, and ask each for conclusions with `path::symbol` evidence, not file dumps. Read source yourself only to confirm consequential claims.

Stop discovery once boundaries, existing knowledge sources, navigation gaps, and verification entry points are understood well enough to design the hierarchy. Investigate further only to resolve consequential uncertainty. Mark uninspected areas explicitly; never invent their architecture.

## 2. Choose the hierarchy

### 2.1 Target agents

- **Claude Code only:** use native mechanisms throughout (table below).
- **Claude Code plus other agents:** keep one canonical shared policy in `AGENTS.md`, which Claude Code reads directly since v2.1.277. Do not add a `CLAUDE.md` or `CLAUDE.local.md`: either one at or above the working directory stops Claude from reading `AGENTS.md`.
- **Other agents only:** use their native instruction files; use `.agent/` (or the repository's existing convention) for on-demand maps and knowledge.

Never duplicate the shared policy across files. Never replace existing tool-specific instructions without cause.

### 2.2 Logical layers and where they live

| Layer | Content | Claude Code native home | Portable home | Loads |
|---|---|---|---|---|
| L0 Policy | Universal constraints, editing and verification rules, key commands | Root `AGENTS.md` | `AGENTS.md` | Every session |
| L1 Index | Task → start-here routing, cross-component pointers | Section of root `AGENTS.md`; split out only if large | `.agent/index.md` or section of `AGENTS.md` | Every session (inline) or on demand |
| L2 Component context | Entry points, callers, dependencies, contracts, tests | `<component>/AGENTS.md`; a path-scoped rule if the component spans directories | `.agent/components/<name>.md` | Automatically when Claude reads or edits files there |
| L3a File-tied knowledge | Invariants and pitfalls bound to specific files or types | `.claude/rules/<topic>.md` with `paths:` frontmatter | `.agent/knowledge/<topic>.md` | Automatically on matching files |
| L3b Procedures | Multi-step how-tos (add a provider, cut a release, run migrations) | `.claude/skills/<name>/SKILL.md` | `.agent/knowledge/` | When invoked or judged relevant |
| L4 Raw evidence | Source, tests, config, Git history | Stays where it is | Stays where it is | Targeted retrieval |

Transient task state (plans, scratch notes, handoffs) is out of scope. Leave it to the agent's own planning and memory features and keep it out of tracked files.

**Prefer automatic, scoped loading over links.** A nested `AGENTS.md` or path-scoped rule arrives exactly when relevant; a plain link arrives only if the agent chooses to follow it. When Claude Code is a target, use plain links only for material too broad to scope by path. Where other agents must share the same maps, keep the canonical map in `.agent/` and have the nested `AGENTS.md` import it with `@path` so it lazy-loads for Claude.

Never `@import` optional maps or knowledge from the root file: imports load with the file that contains them and give no context savings. To mention a path without importing it, wrap it in backticks.

### 2.3 Topology

Choose topology from observed complexity, not file counts:

- **Compact repository:** root policy with an inline task index and pointers to existing docs. No knowledge directory without real content.
- **Modular repository:** root policy and index, plus nested context only for boundaries with non-obvious entry points, dependencies, or verification. Consolidate tightly coupled areas.
- **Monorepo / multi-service:** root policy with cross-component routing; nested `AGENTS.md` per service only where local constraints or ownership differ; shared contracts in one canonical place.
- **Mature existing documentation:** add compact routing that links into it instead of building a parallel agent wiki. Keep the repository's terminology and layout.

Do not pre-create empty folders, placeholder maps, or `invariants.md` / `pitfalls.md` / `verification.md` stubs. Split a document only when its parts serve different retrieval needs or owners; merge files agents normally need together. Keep the hierarchy shallow: no routing through several indexes to reach evidence.

## 3. Create or reconcile files

Unless the user asks for an audit or dry run, apply the changes rather than proposing a tree. Write the minimal set of files. Preserve existing instructions, unrelated content, and user edits.

### L0: Root policy

The root policy tells agents to:

- Find relevant code with targeted search and the index; read only task-relevant context, never the whole documentation tree.
- Verify important claims against current source; trace callers and affected contracts before editing.
- Make the smallest complete change; no unrelated refactoring.
- Run the narrowest sufficient checks, expanding for shared contracts, cross-component impact, uncertainty, or mandatory CI requirements.
- Review the diff and report checks not run and remaining limitations.
- Stop once required behavior and impact boundaries are verified.

Include project-wide commands and non-negotiable constraints only if they apply broadly. Mandatory safety or verification rules belong here, never in optional or lazily loaded files. Write instructions concrete enough to verify ("API handlers live in `src/api/handlers/`", not "keep files organized"). Use block-level HTML comments (`<!-- ... -->`) for maintainer notes; Claude Code strips them before injection.

Target for new root guidance: about 30–60 concise lines, excluding necessary existing content. Hard ceiling: well under 200 lines, since longer files consume context and reduce adherence. Behavior that must happen every time (block a command, lint after every edit) belongs in hooks or permission settings, not prose; recommend these in the report rather than writing settings unasked.

### L1: Navigation index

Add an index only if it saves orientation effort. Route by task, not by directory:

| Task / concern | Start here | Read next only if needed |
|---|---|---|
| Real task category | Real entry point (`path::symbol`) or existing doc | Component context, shared contract, or test |

Cover meaningful boundaries, shared dependencies, and real verification entry points. Each row should identify a starting point without opening every linked file. Mark coverage gaps when discovery was partial.

### L2: Component context

Create context only for components that benefit from selective retrieval; reuse a suitable existing guide. Shape (omit unsupported sections):

```markdown
# <Actual component>

Scope: <responsibility and boundary>

## Navigation
- Entry points: <repo-relative path::symbol>
- Callers / triggers: <verified locations>
- Dependencies / outputs: <verified relationships, contract pointers>

## Constraints
- <non-obvious invariant + evidence, or pointer to its canonical home>

## Verification
- <real test location or supported command, and when to use it>

## Gaps
- <unverified areas, if any>
```

Focus on relationships, not implementation details or symbol lists. Never invent symbols, tests, commands, or dependency edges. Maps are navigation aids, not authoritative call graphs. Target about 40–80 lines. Lazily loaded files (nested `AGENTS.md`, path-scoped rules, and their imports) are truncated past a per-file limit (40,000 characters with a 200K context window); never merge maps into one large file.

For a path-scoped rule, the `paths:` globs are relative to the directory containing the rule's `.claude` folder:

```markdown
---
paths:
  - "src/billing/**/*.ts"
---
# Billing invariants
- ...
```

### L3: Verified knowledge

Record only expensive, reusable findings not already documented well. Place file-tied facts in path-scoped rules or the component's context; place procedures in skills (or `.agent/knowledge/` for portable setups). One canonical home per fact.

Each entry states the finding, why it matters, and precise evidence (`path::symbol`, test). Label it **test-verified** (you ran it), **source-inspected**, or **unverified**; never call a test executed unless you ran it. Note when evidence comes from uncommitted changes. Skip revision hashes and timestamps; they churn and go stale. Keep hypotheses out of durable guidance. When evidence conflicts, prefer current source and executable evidence, and flag what stays unresolved.

Never persist secrets, raw logs, full source files, routine signatures, or easily searched inventories.

## 4. Progressive disclosure for future tasks

The generated hierarchy should lead an agent through:

1. Native policy (loaded automatically).
2. The index, only if the location is unclear; otherwise search the known location directly.
3. Component context and file-tied rules, which load automatically on touching the component (Claude Code) or are read explicitly (others).
4. Current code, callers, contracts, and tests, to set the impact boundary.
5. The smallest complete edit, then focused verification expanded by impact, not habit.
6. Stop when the requirement is met, checks have run (or blockers are disclosed), and the diff is reviewed.

A saved map is never a complete dependency analysis. Do not load every map to find one component. Do not demand documentation updates for routine code changes; update context when a routing pointer, constraint, contract, or verification instruction changes, or when repeated rediscovery shows value.

## 5. Incremental maintenance

On re-invocation, inspect existing context and relevant Git changes before deciding anything. Check the affected claims, paths, and links against current evidence. Reuse what is unchanged. Fix stale relationships, consolidate duplicates and contradictions, and remove obsolete generated guidance only once its replacement or obsolescence is verified. Never delete user-authored content just to meet size targets.

Grow the hierarchy when repeated exploration, distinct retrieval needs, or changed architecture justify it; shrink it when files overlap or stop helping. Do not regenerate everything or rewrite for formatting alone. If nothing useful would change, leave it unchanged and say so.

## 6. Verify and stop

Check the files you created or changed:

- **Paths and symbols:** every referenced path, symbol, link, and `@import` resolves. Root files contain no `@imports` of optional material. `paths:` globs match the intended files (test with `git ls-files '<glob>'`).
- **Commands:** each documented test command is supported by manifests, CI, or test config. Do not run deployment commands or full suites for documentation-only changes; run a safe focused check only when needed to substantiate a claim.
- **Sizes:** root guidance well under 200 lines; each lazily loaded file well under its per-file limit (`wc -m`).
- **Route walk:** pick two or three real tasks (one cross-component or shared-contract task for modular repos) and walk each route: policy → index → component context or rules → code and tests. Each route should avoid unrelated context and surface every critical constraint.
- **Diff review:** only context files changed. No application source, dependencies, deployment config, secrets, or unrelated user changes touched. Every new file has a distinct retrieval purpose and real content.

When Claude Code is a target, include these in the report as follow-up checks for the user (run inside a Claude Code session): `/context all` to confirm what loads at launch; `/doctor prompt-audit` to catch stale references and contradictions; the `InstructionsLoaded` hook to debug lazy loading; and, as the real acceptance test, a fresh session given a real task, watching where it still searches or guesses.

Stop when the hierarchy fits the discovered architecture, its claims have adequate evidence, and further documents would add little. Never claim token savings you did not measure.

## 7. Completion report

Report concisely:

- Observed topology, target agents, and why this hierarchy fits.
- Context files created or updated (tree), or that no change was justified.
- What loads at launch, what loads automatically on demand, and what is read only via links, with one representative task route.
- Checks performed, follow-up checks for the user, unresolved gaps, assumptions, and any recommended hooks or settings.

Do not print the generated documents or large discovery output. Do not commit or push unless asked.