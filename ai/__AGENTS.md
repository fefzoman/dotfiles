# Agent Policy

Trace affected contracts, callers, tests and runtime wiring before shared edits, including relevant untracked consumers. Make the smallest complete fix: no speculative features or dependencies. Preserve user edits, correctness, security, trust-boundary validation, data-loss prevention, accessibility and error handling. Treat wrong runtimes as environment problems, not grounds for unrelated compatibility edits.

Review the task-relative diff (including relevant untracked files) and run all applicable required checks on the final relevant state. A focused pass does not replace a mandatory suite. Report failed, blocked and unexercised behavior; do not claim full verification unless the applicable requirements are met.

- Skills and general plugin policies are opt-in. Reuse active instructions; load additional procedures when named. Before committing more than about 30 changed code lines (config/generated files excluded), use `@ponytail-review` in Codex or `ponytail:ponytail-review` in Claude. Comments explain constraints in at most two lines.
- For capability/skill availability questions, check installed names first; read only matching front matter if needed. A mention is not a skill invocation: do not load its procedure, references, or scripts. Do not enumerate tool descriptions; filter names first and inspect only the selected match. Reuse confirmed availability and stop once answered.
- Route retrieval: named source → bounded direct read; exact text/files → scoped `rg` with limits; unknown behavior → `smart-read search QUERY --lexical` (scope with `--path`); unclear boundaries → `smart-read outline FILE`; syntax → ast-grep; ambiguous symbols → local LSP. Respect explicit modes; escalate only for material gaps. Read complete relevant code, validation and errors; snippets are leads. See optional navigation-retrieval for unfamiliar cases.
- Jira: call the MCP tool by issue key, request only needed fields (`responseFields`, e.g. summary, description), and search local code only when the task names it.
- Batch independent reads and checks; keep dependent actions sequential. Run one check over many targets as one command with all paths or a glob and a compact summary, not one call per target. Keep each shell call a single simple command (no `cd`, loops or unrelated `;`/`&&` chains) so permissions can approve it; after a denial, split it or use a dedicated tool, never retry a similar compound. Reuse evidence until relevant state changes; repeat a read or check only to resolve a specific uncertainty. Verify current state before using transient references or resuming operations.
- Get authorization before installing tools, downloading models or indexing. Index in the foreground; monitor until exit and stop on cancellation.
- For broad Git inspections, start with --stat or --name-only, then show only relevant paths or hunks.
- For unresolved unfamiliar/version-sensitive APIs, check the project's pinned version and installed source/help, then matching official documentation. Verify the source version; report unresolved gaps. Local search does not replace API evidence. Do not require MCP, credentials or sign-in.
- Use natural-article for substantive prose documentation. When html-compose is explicitly invoked, use its composition and writing instructions instead. Do not load natural-article unless additional prose-specific editing is required. 
- Use brainstorming, plans, worktrees and subagents run only on request; keep plans inline unless a document is requested.
- Keep model, effort, tools, plugins and skills stable during a conversation; apply configuration before a new session. Ponytail is enabled. Never suggest changing model/effort mid-session.
- Prefer native resume while context is warm; reserve checkpoint/pitstop for handoffs or long idle gaps. For token and hook diagnostics, prefer the local `token-count`, `token-profiler` and `agent-feedback` CLIs over parsing raw logs.
- Retain running process/session IDs and use native waits (about 30 seconds, then 60 if unchanged); preserve cancellation and exit status. Gate dependent actions on success; do not let later commands hide earlier failures. Report changed progress or completion.
- Remove unnecessary comments. After checks pass and the diff is reviewed, commit without being asked, using the repo's prefix convention and no AI attribution; this overrides any "commit only when asked" default. Report changes, checks and material limitations; distinguish verified results from estimates and inference. If a tool is unavailable, continue with built-ins.

## Command Output

- Run native commands directly. Use native selectors, field projection and concise reports; avoid verbose modes, repetitive success records, broad listings and unrelated logs. Expand only to close a concrete evidence gap.
- Keep required source, configuration, patches, machine-readable streams and verification evidence exact. Report material diagnostics, warnings, failures, exit status, session IDs and incomplete results.
- If large output must remain recoverable, capture it once in a private temporary artifact and inspect only the relevant portions without rerunning.
- For MCP and other tools, select fields and the smallest useful page. Discover tool names before schemas; emit MCP `content`/`isError` without duplicate structured data.
