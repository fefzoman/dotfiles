---
name: adaptive-context-hierarchy
description: Create, audit, or incrementally update a repository's agent context hierarchy. Inspect actual architecture, entry points, caller relationships, existing documentation, and verification paths; then write minimal scoped instructions, navigation indexes, and evidence-backed knowledge files that agents load on demand. Use when bootstrapping or improving repository context for coding agents, reducing repeated exploration, or reorganizing stale agent documentation. Do not invoke for routine code changes unless context maintenance is explicitly requested.
---

# Adaptive Context Hierarchy

## Objective

Build the smallest useful repository-specific context hierarchy that helps coding agents find relevant code, trace callers before editing, make the smallest complete fix, and run focused checks.

Optimize total cost of a correct change, including exploration, context consumption, maintenance, verification, and rework. Never reduce correctness to save tokens.

The hierarchy must reflect the actual repository, not a predefined directory tree. Create files only when their navigation or knowledge value justifies their loading and maintenance cost.

## 1. Inspect before designing

1. Identify the target repository root and inspect `git status --short` (if Git is available). Preserve existing user changes. Read applicable agent instructions before proceeding.
2. Discover tracked or relevant non-ignored files with bounded listings (`git ls-files`, `rg --files`, or equivalents). Exclude dependencies, generated artifacts, caches, build output, and unrelated nested repositories. Do not read secrets, large datasets, or full logs.
3. Inspect existing instruction files, READMEs, architecture notes, manifests, workspace definitions, CI configuration, test configuration, and deployment entry points. Reuse useful documentation instead of copying it.
4. Identify meaningful components using actual ownership boundaries, runtime entry points, packages, services, pipelines, and shared contracts. A directory is not automatically a component.
5. For candidate components, inspect representative entry points and trace relevant callers, downstream dependencies, external interfaces, and tests using symbol navigation and targeted search. Record only useful, supported relationships. Do not attempt an exhaustive call graph.
6. Identify documentation gaps that force repeated exploration: hidden entry points, non-obvious dependencies, critical invariants, tricky test commands, and cross-component impact boundaries.

Stop discovery when the repository's meaningful boundaries, existing knowledge sources, navigation gaps, and verification entry points are understood sufficiently to design the hierarchy. Expand investigation only to resolve consequential uncertainty. Mark uninspected areas explicitly; do not invent their architecture.

## 2. Choose the hierarchy dynamically

Use the following logical layers. Not every layer requires a separate file or directory.

| Layer | Purpose | Loading rule |
|---|---|---|
| L0: Execution policy | Universal constraints, editing and verification rules, navigation pointer | Native instruction discovery |
| L1: Navigation index | Task-to-component routing and cross-component pointers | When orientation is needed |
| L2: Component context | Entry points, callers, dependencies, contracts, test locations | Only for the affected component |
| L3: Verified knowledge | Expensive-to-discover invariants, pitfalls, diagnostic and verification guidance | Only when relevant |
| L4: Task state | Current evidence, decisions, unresolved questions, next action | Complex tasks or handoffs only |
| L5: Raw evidence | Source, tests, configuration, Git history, logs | Targeted retrieval as needed |

L5 stays in its existing locations. L4 is optional and is not durable repository policy. Keep transient notes out of tracked knowledge by default; use the existing local scratch convention if one exists.

Select topology using observed complexity, not line count or arbitrary file-count thresholds:

- **Compact repository:** root instructions plus pointers to existing documentation. Add a separate index only when routing is not obvious. Do not create a knowledge directory without useful content.
- **Modular repository:** one lightweight index and selective component maps for boundaries with non-obvious entry points, dependencies, or verification paths. Consolidate tightly coupled areas.
- **Monorepo / multi-service:** root policy and cross-component routing, with scoped policies or maps only where local constraints and ownership boundaries differ. Use local indexes when the root index becomes too broad. Keep shared contracts in one canonical location.
- **Existing mature documentation:** prefer links and compact navigation additions to a parallel agent wiki. Preserve the repository's terminology and layout.

Choose the existing documentation convention first. If none is suitable, use `.agent/` for on-demand context. Create `index.md`, `components/`, or `knowledge/` only when needed. Do not pre-create empty folders, placeholder maps, or an exhaustive inventory.

Split a document only when its sections serve different retrieval needs or ownership boundaries. Merge files that agents normally need together. Keep hierarchy depth shallow; avoid routing through multiple indexes to reach useful evidence.

## 3. Create or reconcile files

Unless the user requests an audit or dry run, apply the documentation changes, not just a proposed tree. Select the minimal set of files; preserve existing instructions, unrelated content, and user edits.

### L0 — Root and scoped instructions

Use the target agent's supported instruction files. Prefer a single canonical shared policy (normally `AGENTS.md` for a new portable repository policy); if Claude Code support is needed, use its native `CLAUDE.md` import mechanism when supported, without duplicating the shared policy. Do not replace existing tool-specific instructions or create adapters for tools not requested or evident in the repository. Preserve native discovery and scoping behavior; use scoped instruction files only for genuine local constraints, never simply to store component documentation.

The root policy should tell agents to:

- Locate relevant code using targeted search and existing navigation pointers.
- Consult only task-relevant context; do not recursively load the documentation tree.
- Verify important claims against current source, trace callers and affected contracts before editing.
- Make the smallest complete change; avoid unrelated refactoring.
- Run the narrowest sufficient checks, expanding for shared contracts, cross-component impact, uncertainty, or mandatory CI requirements.
- Inspect the diff and report unexecuted checks or limitations.
- Stop once required behavior and impact boundaries are adequately verified.

Keep project-wide commands and non-negotiable constraints here only if broadly applicable. Use plain links or explicit on-demand read instructions for context files; do not use automatic imports for optional maps or knowledge. Do not bury mandatory safety or verification rules in optional files.

Default size target for newly generated root guidance: about 30–60 concise lines, excluding necessary existing content. This is a heuristic, not a reason to remove requirements.

### L1 — Navigation index

Create or update an index only if it saves orientation effort. Prefer task-oriented routing over a directory listing.

Use a compact table or equivalent:

| Task / concern | Start here | Read next only if needed |
|---|---|---|
| Actual task category | Real entry point or existing doc | Relevant map, shared contract, or test |

Cover discovered meaningful boundaries and shared dependencies. Include pointers to actual verification entry points. Each route should identify where to start without requiring all linked files to be opened. Link directly to canonical sources where possible. Keep coverage and gaps explicit when discovery is partial.

### L2 — Component context

Create maps only for components that benefit from selective retrieval. Reuse an existing suitable guide. Use this compact shape, omitting unsupported or unnecessary sections:

```markdown
# <Actual component>

Scope: <responsibility and boundary>
Use when: <tasks that need this map>

## Navigation
- Entry points: <repo-relative path::symbol>
- Callers / triggers: <verified locations>
- Dependencies / outputs: <verified relationships and contract pointers>

## Constraints
- <non-obvious invariant with evidence, or link to canonical knowledge>

## Verification
- <actual test location or supported command and when to use it>

## Evidence / gaps
- <source pointers and unverified areas, if relevant>
```

Focus on relationships rather than copying implementation details or listing every symbol. Use repo-relative source paths; do not invent symbols, tests, commands, or dependency edges. Keep maps as navigation aids, not authoritative call graphs. Default target: about 40–80 concise lines for a new map, with justified exceptions.

### L3 — Verified knowledge

Create knowledge files only for expensive, reusable findings that are not already documented effectively. Group by concern or component according to how agents will retrieve them. Keep a single canonical home per fact.

For each entry capture the finding, why it matters, and precise source/test evidence. Include a revision identifier when available and meaningful; if evidence comes from uncommitted changes, say so. Distinguish source-inspected, test-verified, and unverified claims. Do not represent a test as executed unless it was actually run. Keep hypotheses out of durable factual guidance. When evidence conflicts, prefer current source and executable evidence; flag unresolved conflicts rather than selecting a convenient answer.

Do not persist secrets, raw logs, full source files, routine signatures, or easily searchable inventories. Avoid creating empty `invariants.md`, `pitfalls.md`, or `verification.md` files just to satisfy a template.

## 4. Make future retrieval efficient

Generated instructions must direct a coding agent through progressive disclosure:

1. Read applicable native policy.
2. If the relevant location is unclear, use the index to select a component; otherwise search the known location directly.
3. Read only the applicable component map and any necessary linked knowledge.
4. Inspect relevant current code, callers, contracts, and tests to establish the impact boundary.
5. Make the smallest complete edit and execute focused verification. Expand checks based on impact, not habit.
6. Stop when the requirement is met, the necessary checks have run (or blockers are disclosed), and the diff has been reviewed.

Never equate a saved map with complete dependency analysis. Do not load all maps to find one component. Do not require a documentation update for every routine code change. Update context when a relevant routing pointer, constraint, contract, or verification instruction changes, or when recurring rediscovery demonstrates value.

## 5. Maintain an existing hierarchy incrementally

When invoked again, inspect existing context and relevant Git changes before deciding what to update. Compare the affected claims and links against current evidence. Reuse unchanged content. Correct stale relationships, consolidate duplication, and remove obsolete generated guidance only when its replacement or obsolescence is verified. Do not delete user-authored content solely to meet size targets.

Grow the hierarchy when repeated exploration, distinct retrieval needs, or changed architecture justifies it. Shrink it when files overlap or no longer help navigation. Do not regenerate everything, rewrite files for formatting alone, or add timestamps that cause churn. If no useful change is justified, leave the hierarchy unchanged.

## 6. Verify and stop

Perform focused checks on the files created or changed:

- Verify new local links, source paths, and referenced symbols against the repository; validate native imports and scope where applicable.
- Verify that documented test commands are supported by manifests, CI, or test configuration. Do not run production/deployment commands or a full application suite for documentation-only changes. Execute a safe focused check only when necessary to substantiate a claim or satisfy repository policy.
- Select representative real tasks and walk their retrieval routes: root policy → optional index → relevant map/evidence → code and tests. For a modular repository, include a cross-component/shared-contract task when applicable. Check that each route avoids unrelated context and does not omit critical constraints.
- Review the diff and untracked generated files. Confirm no application source, dependencies, deployment configuration, secrets, or unrelated user changes were modified. Fix broken routing, contradictions, and duplication.
- Confirm every new file has a distinct retrieval purpose and substantive content. Check that optional files are not automatically imported by root instructions.

Stop when the hierarchy is usable for the discovered architecture, its claims and pointers have adequate evidence, and additional documents would have little demonstrated value. Do not claim measured token savings unless measured.

## 7. Completion report

Report concisely:

- Observed repository topology and why the chosen hierarchy fits.
- Actual created/updated file tree (context files only), or that no changes were justified.
- What loads automatically versus on demand, including a representative task route.
- Checks performed, unresolved gaps, and any assumptions or unsupported tool-specific behavior.

Do not print all generated documents or large discovery output. Do not commit or push changes unless requested.
