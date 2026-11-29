# Deterministic retrieval enforcement — implementation plan

The research is complete. The [final report](ai/RETRIEVAL-RESEARCH.md)
supersedes the pre-live status and recommendations below: keep C, leave D
off by default, retain E only for reproduction, and leave F undeployed.
The comprehensive 20% total-input reduction target was not achieved.
The rest of this document is historical.

## 1. Objective and scope

Implement the complete policy-as-code integration for Codex and Claude Code. Reduce input tokens, tool calls, redundant discovery and avoidable validation without weakening correctness. The system must use native commands and existing deterministic tools directly, with a small local guard on supported execution boundaries. No new workflow orchestrator, MCP server, LLM, daemon or mandatory preflight model call.

The deliverable is working, tested repository changes, not another design proposal. Preserve the existing `navigation-retrieval` skill, `smart-read`, LSP helper, structural search, installer and diagnostics tooling. Reuse their actual interfaces rather than invent parallel implementations. The repo layout, implementation language and installed agent versions must be discovered before editing.

### Source-derived baseline

- `ai/__AGENTS.md` is copied into the global Codex/Claude instructions by `ai/install.sh`; the retrieval policy currently competes with the opt-in skill policy. Retain all unrelated policy clauses, including user edits, trust boundaries, verification, permission-friendly commands and review/commit rules.
- `navigation-retrieval/SKILL.md` describes an evidence-driven engineering loop and directs known files/identifiers to native bounded reads, unknown behavior to `smart-read search 'behavior' --lexical -k 5`, unclear syntax to ast-grep and ambiguous identities to LSP.
- `references/content-search.md`: omitted search mode currently means hybrid; explicit modes are mutually exclusive; balanced/quality are preview profiles; semantic/hybrid are deliberate alternatives. `--path` is a scope filter; `--ranges-only` and `--max-tokens` are available. The latter represents a byte budget, not exact token counts. The tool already bounds snippets to 40 source lines. Search must not implicitly index/download models or rebuild graphs. Missing results are not proof of absence.
- `references/language-servers.md`: existing Neovim headless LSP helper, cap of 20 locations, configured languages; no new server setup or substitute LSP implementation. An incomplete or empty result may need bounded fallback.
- `references/structural-search.md`: existing ast-grep usage and pattern verification; preserve read-only search and native fallback.
- Existing policy prohibits unrequested foreground indexing and requires `token-count`, `token-profiler` and `agent-feedback` for diagnostics where available.

## 2. Architecture and invariants

```text
Agent always-active compact policy
          |
          v
Native tool request -> PreToolUse adapter -> deterministic guard
                                         | PASS / REWRITE / DENY / OBSERVE
                                         v
                      Original native permission/sandbox path -> actual tool
                                                                  |
                                               compact native output to model
                                                                  |
                                     supported PostToolUse -> local telemetry
```

One shared rules core, thin agent-specific adapters, native tool execution remains with agent. Rules may use bounded metadata inspection but never run discovery on behalf of the agent. Guard must not execute the intercepted command, reroute to another tool, invoke another agent, read all source, run a search, start a language server or trigger indexing. Successful compliant calls must produce no additional model-facing content. No full skill injection on startup or on each call. No per-step workflow state machine, no hidden automatic validation/refactoring.

The enforcement guarantee applies to recognized calls actually intercepted by an enabled and trusted hook, plus CLI-level invariants explicitly implemented. It is not a security sandbox and cannot guarantee optimal semantic tool choice. Report unsupported paths and hook failure behavior; do not represent coverage as universal.

### Candidate layout (adapt to repository conventions)

```text
ai/
  __AGENTS.md
  install.sh
  hooks/
    retrieval_guard.py       # shared core and small adapters, or split only if needed
    policy.toml              # versioned defaults
    codex.json               # config fragment if useful
    claude.json
    tests/
  skills/navigation-retrieval/
  ... existing smart-read and diagnostics tooling ...
```

Use the repository's existing hook/config infrastructure and supported local runtime. Python standard library is a candidate, not a requirement; avoid dependencies and runtime upgrades. For TOML, use an existing parser or the supported runtime's standard library; do not force a Python upgrade for this. Prefer JSON if necessary and document the reason. Keep new modules to the minimum required for testability.

## 3. M0 — Inspect, establish baseline and freeze interfaces

- [ ] Locate actual shared policy, skill, installer branches (including `--retrieval-only`), CLI entry points, tests, native hook configuration/merge helpers, diagnostics, and current repository instructions. Inspect git status, relevant tracked/untracked consumers and installers before editing. Do not overwrite user edits.
- [ ] Record actual Codex and Claude Code versions if installed, `smart-read` parser and runtime behavior, and supported hook protocol for those versions. Use installed help/source and matching official docs, not only examples from this plan. Docs: https://developers.openai.com/codex/hooks and https://code.claude.com/docs/en/hooks . Verify hook matching names, `updatedInput`, permission semantics, failure behavior, trust, config discovery, and post-tool events. Record exact version/evidence.
- [ ] Identify existing installation/uninstall behavior, supported OS/runtime, config overrides and tests. Preserve existing hooks and policies.
- [ ] Capture baseline commit/worktree identity and reproducible fixture state; establish baseline test results and benchmark runner before changing behavior. If historical A data is unavailable, preserve baseline fixtures/commit and report what can actually be run. Never revert the user's worktree to benchmark.
- [ ] Record compact findings and any justified deviations in this plan or existing implementation notes; no sprawling investigation reports.

**Gate:** actual interfaces and version coverage are known or marked unsupported; baseline and validation commands documented. Continue with feasible work even if one external runtime is absent.

## 4. M1 — Always-active policy and reference skill

- [ ] Replace the retrieval-related bullet(s) in `ai/__AGENTS.md` with a compact mandatory decision table or equivalent concise text. Clarify that this retrieval policy applies independently of opt-in skill/plugin activation. Do not delete other policy requirements.
- [ ] Keep these semantics (adapt wording compactly):
  - Named file or range: direct bounded read; small/necessary complete files may be read in full.
  - Exact text or identifier: scoped bounded `rg`; use `-F` for literal text, native filename/match selectors when appropriate; `-m` is per file, not a global cap.
  - Unknown implementation/behavior: `smart-read search 'behavior' --lexical -k 5`; add `--path` for known scope; use `--ranges-only` or `--max-tokens 1024` when useful.
  - Unclear definition boundaries: `smart-read outline FILE`, then relevant complete ranges.
  - Syntax relationship: ast-grep; ambiguous identity/import/alias/references: existing LSP helper.
  - Deliberate semantic escalation only for material evidence gaps and available assets; preserve explicit profile/mode choice and native fallback. Do not blindly run all modes.
  - Trace affected contracts, callers, tests and runtime wiring before editing shared code; read complete relevant bodies, validation, decorators and error handling. Search rankings/snippets are leads, not proof.
  - Batch independent operations; reuse evidence; stop exploration when implementation, scope and verification path are established. Run all applicable required checks; focused tests do not override mandatory suites.
  - Never install tools/download models or index without explicit user authorization. No automatic indexing. Follow existing foreground/cancellation constraints.
- [ ] Make `navigation-retrieval` a detailed optional reference for escalation, LSP, structural syntax, tool limitations and unfamiliar cases. Keep existing engineering loop and reference files; eliminate contradiction, not useful nuance.
- [ ] Update any generated global instruction or installer tests at the canonical source, not independently divergent Codex and Claude policy copies.

**Gate:** baseline vs revised policy text compared; mandatory routing works without loading skill; unrelated policy unchanged; no extra startup output or required skill read for straightforward retrieval.

## 5. M2 — Shared policy guard and CLI defaults

### Modes and decision contract

Implement `off`, `observe`, `enforce` in local configuration. Off disables guard behavior/telemetry as documented; observe records would-be decisions but executes unchanged; enforce applies enabled hard rules. Soft rules only observe in all modes. Return one effective action per call: PASS (no intervention), REWRITE (safe normalized input), DENY (short actionable reason), OBSERVE (no model-facing output). Store candidate and effective decision separately in observe mode. Return original input byte-for-byte when passing. No model-facing output for pass/observe, including success acknowledgments.

Suggested initial policy:

```toml
[enforcement]
mode = "observe"
allow_safe_rewrites = true
preserve_permissions = true
[retrieval]
default_search_mode = "lexical"
default_search_results = 5
default_snippet_token_budget = 1024
max_unbounded_read_lines = 300
[indexing]
require_explicit_authorization = true
[observation]
detect_duplicate_reads = true
detect_duplicate_searches = true
detect_broad_searches = true
detect_missing_pre_edit_discovery = true
[telemetry]
enabled = true
inject_into_context = false
store_source_content = false
```

These are configurable starting values, not universal caps. Support enabling rules individually and switching modes without editing source. Enforce mode must be installable/tested; enable by default in production only for verified, beneficial rules after M6. Otherwise explicitly report observe-only or blocked state. Do not let the agent change user settings or grant itself exceptions during a normal task.

### Rule matrix

| ID | Trigger | Effective action in enforce mode |
|---|---|---|
| R01 | Agent-issued simple `smart-read search` without an explicit mode | Insert `--lexical`; preserve query, paths, cwd and explicit options. |
| R02 | Recognized exploratory `smart-read search` without `-k` / native equivalent | Insert `-k 5` if verified safe. Respect explicit larger retrieval requests; observe unusually large values. |
| R03 | Recognized snippet-oriented exploratory search lacking a budget | Use native `--max-tokens 1024` only if output semantics are compatible and no explicit output mode/budget is set. Leave ranges-only, JSON, evidence, explicit output and machine consumers intact. |
| R04 | Explicit `smart-read index` lacking trusted user authorization | Deny concisely; no indexing in background, no implicit index as part of search. |
| R05 | Recognized broad/unbounded exploratory search/listing | Observe by default; use a verified native total result limit when it is semantically safe, or a short denial only for unambiguously configured violations. No blind piping/truncation. |
| R06 | Large whole-file source read | Observe by default; optional strict rule only where size and operation are clear and an explicit full-read route exists. Preserve full implementations, configs, generated/machine evidence and non-source reads as required. |
| R07 | Repeated read/search with unchanged evidence | Observe only; never suppress automatically. |
| R08 | Shared-file edit without observable pre-edit investigation | Observe only; label as heuristic, never infer missing callers from it. |
| R09 | Explicitly configured required verification command(s) absent or invalidated | Observe/report; enforce only where existing native lifecycle and project config establish an unambiguous requirement without forcing extra model turns. Never invent a mandatory check or auto-run a suite. |
| R10 | Semantic/structural routing, unnecessary exploration, smallest fix | Guidance plus measurable proxies only; no semantic classification by the hook. |

R01–R03 are default normalization for agent calls, not unconditional clamping of explicit requests or a breaking change to public CLI behavior. Verify existing parser behavior and compatibility, including `-k5`, `--flag=value`, option aliases, `--`, quoted text containing flag-like strings, explicit `--lexical`, `--hybrid`, `--semantic`, `--profile balanced|quality`, mutually exclusive invalid modes, help/version, stdout/stderr and exit semantics. Do not turn invalid CLI requests into successful ones by guessing. Prefer native defaults in an existing agent-specific CLI mode if it already exists and is a better integration point; no global PATH shadowing or public default change without compatibility evidence. Ensure search cannot auto-index/download by CLI contract tests; strengthen existing CLI safeguards only if necessary and compatible.

### Shell safety and permissions

- Rewrite only provably simple shell invocations with a trusted parser/strict recognition of static argv; do not use a regex or `shlex` alone as a general shell parser. Treat shell metacharacters, substitutions, redirects, pipelines, compound commands, expansion, assignments and wrappers as unsupported for rewriting unless their exact semantics are explicitly handled and tested. Preserve exact original quoting or use verified safe serialization; never `eval` or execute an intercepted string in the guard.
- Handle actual invocation forms used by the project (absolute paths, `env`, quoted paths, etc.) only if recognized safely. Avoid broad substring rules that match code/comments/query text. Report unclassified calls and bypass routes honestly. Consider compound commands that visibly contain indexing separately for denial only if reliably parsed; never falsely match query strings. Unknown commands follow the original permission flow.
- Preserve working directory, timeout, sandbox settings, escalation flags, tool metadata, environment and original user approval requirements. Never grant `allow` or replace a deny, never execute inside hook privileges. Confirm changed input is evaluated under native permission checks. If rewrite would bypass permissions or cause unsafe/repeated approval, disable it for that version and use native safe defaults or observation.
- Authorization for R04 must come from a user-controlled trusted channel outside command arguments/model-generated state, narrowly scoped to repo/operation/profile/session or a single invocation, expiring/revocable. Reuse an existing trusted approval mechanism if it actually exposes this distinction. Otherwise support explicit user-side opt-in outside agent session (document limitations); default deny intercepted indexing in enforce mode. A prompt substring, `--force`, model-created file, or agent-set env var is not evidence of user authorization. Do not claim a user instruction alone is machine-verifiable. If trusted authorization cannot be established, document the manual user execution path and uncovered alternate paths. Maintain foreground execution and cancellation; no persistent authorization by default.
- Bounded filesystem metadata only for read heuristics. Do not follow arbitrary device/FIFO/network/symlink targets, read secrets, inspect whole file contents in hooks or traverse directories. Unknown size or classification is not a reason to guess. Approximate line/byte thresholds must be labeled accurately; avoid scanning entire files to count lines. Full-read exception must not require a new orchestration call.
- Guard failure must be distinguishable from success. Use documented native error handling; where hook runtime fails open, record/report that gap and do not claim security enforcement. Malformed protocol/config is reported once through local health/installer diagnostics, not as repeated injected context. Do not let unrelated telemetry I/O failure block valid commands. No unbounded retries.

**Gate:** unit tests for decisions, idempotence, input preservation, lexical/profile matrix, unauthorized/authorized index, unsafe/unknown shell syntax, full-read exceptions and no hidden execution. Demonstrate original permissions remain in control.

## 6. M3 — Native adapters and installer

- [ ] Implement Codex `PreToolUse` for actual supported shell/patch tool names; Claude Code `PreToolUse` for `Bash`, `Read`, `Grep`, `Glob`, `Edit`, `Write` and any relevant installed native variants. Do not assume names are portable. Capture edit metadata for observation only. Use corresponding supported `PostToolUse`/failure events for metrics where useful; avoid registering irrelevant events.
- [ ] Translate the normalized internal decision to each verified event schema. PASS/OBSERVE must continue with no context injection; REWRITE only via supported updated input and native permission evaluation; DENY via supported blocking response with short reason and next action. On unsupported versions disable the affected rule rather than invent protocol fields or substitute an extra model call.
- [ ] Integrate into `ai/install.sh` for full and retrieval-only paths as applicable. Use existing configuration locations, including custom home/config roots and plugin setup when supported. Proposed locations are `${CODEX_HOME:-$HOME/.codex}/hooks.json` and `$HOME/.claude/settings.json`; verify actual discovery. Keep global guard independent of skill activation. Resolve installed executable and runtime via trusted paths; never depend on repository-local shell evaluation.
- [ ] Merge and deduplicate only owned hook entries; preserve unrelated hook order, matchers, permissions and settings. Handle invalid config safely (do not overwrite); use atomic replacement, backups, appropriate owner permissions, existing concurrency safeguards and rollback. Reinstall must be idempotent. Upgrade/removal must touch only owned entries; provide documented rollback/uninstall. Preserve existing user-selected modes and thresholds on upgrades.
- [ ] Verify configuration, installed files, invocation permissions, enabled/trusted status and effective hook behavior in a disposable test configuration. Respect native trust prompts; never automatically mark untrusted hooks trusted or alter approval settings. Installation must distinguish configured, trusted/active, unsupported and failed. Provide a lightweight local diagnostic using existing tooling or a small `doctor`/health operation. No mandatory SessionStart call; optional passive health event only if it measurably helps and injects no context.
- [ ] Smoke test real installed agents where feasible: compliant read/search, omitted mode normalization, explicit semantic/profile mode, native Read/Grep, denied unauthorized index, authorized user path, permission denial, hook failure and telemetry. Use harmless fixture commands, not an actual expensive index; mock the indexing backend where necessary. Test both interactive and non-interactive modes if supported. Do not use paid APIs, download models, upgrade agents or request broader permissions without authorization.

**Gate:** idempotent installer/config tests in temporary home dirs; adapter fixture tests; version-matched native integration results or explicitly documented blockers. Native smoke tests are not interchangeable with mocked protocol tests.

## 7. M4 — Output discipline and local observability

- [ ] Preserve direct native tool use. Use `smart-read` native range/snippet budgets, native search selectors and compact test/lint/build output when supported. Maintain exact source, patches, machine-readable streams, failure diagnostics, exit status and cancellation. Do not silently clip required evidence or change pipeline status. If output needs recovery, retain it once in a private artifact with bounded lifetime and reference only the relevant portions; do not rerun to recover it.
- [ ] PostToolUse is observation by default. Implement filtering only on verified, supported output paths where a consumer expects a compact human-readable summary; never pretend built-in outputs are replaceable on all agents. Prefer deterministic filtering in existing tools before output reaches the model. Do not add a global output wrapper or RTK-style intermediary. No blanket truncation of `cat`, `sed`, tests or JSON. For total search bounds use verified native capabilities; `rg -m` is per-file. If native total bounds are unavailable, use narrow scope/selectors, or report uncovered behavior instead of an unsafe rewrite.
- [ ] Keep telemetry private, local and bounded, reuse existing `token-count`, `token-profiler`, `agent-feedback` tools. Never inject metrics or successful hook events into normal model context. Add compatible compact counters or JSONL events, not a new platform. Record timestamp, pseudonymous session/call key if available, agent/version, tool/operation class, eligible/candidate/effective action, rule ID, reason code, known coverage class, hook duration, outcome, output byte count if natively available. No raw prompts, query text, command lines, source, secrets, environment values or sensitive paths; use local keyed fingerprints where duplicate detection needs identity. Protect permissions, rotate/expire bounded files and handle concurrent writes. Failures in metrics must not change successful tool execution.
- [ ] For repetition heuristics use session + normalized operation fingerprint + available file version/snapshot or conservative mutation invalidation. Do not scan/hash entire repositories per call. If unchanged state cannot be established cheaply, label as possible duplicate, not confirmed. For pre-edit heuristics observe relevant prior read/search events when available, but do not claim those prove complete caller coverage. Do not persist a mandatory workflow state machine. Handle parallel calls and compaction/resume without treating unknown state as failure.
- [ ] Report eligible specialized tool adoption, hard-rule violations, automatic correction and denial rates, unknown coverage, duplicate discovery/read estimates, broad output, pre-edit investigation indicators, retries, actual tool output bytes/tokens, latency and total model/tool calls. Only compute metrics when data is available; distinguish inferred tokens from actual provider usage. Integrate with existing diagnostics; use a compact report on explicit request, not per call.

**Gate:** privacy tests, concurrent/rotating telemetry tests, no extra context on pass/observe, compact outputs preserve required evidence and errors. Disabling telemetry leaves enforcement unchanged.

## 8. M5 — Verification matrix

Run unit, integration and all repository-mandated tests on the final relevant state. Use existing test framework and batch independent checks. Add only tests needed to establish new behavior and cover regressions.

| Area | Required cases |
|---|---|
| Routing | Known direct read, bounded exact search, unknown behavior, explicit LSP/ast-grep, fallback when tools absent; no forced skill activation |
| CLI normalization | Missing mode, missing k, missing snippet budget, explicit alternatives and larger budgets, `--ranges-only`, JSON, help, invalid flags, quoted flag-like query, filenames with spaces, no double rewrite |
| Shell boundaries | Simple/quoted paths, pipelines, substitutions, redirects, wrappers, aliases, compound commands, unsupported encodings; no execution or unsafe rewriting |
| Indexing | Unapproved index denied in covered enforce path, approved foreground case via trusted channel, cancellation, expired/revoked/wrong-scope authorization, alternate paths documented, search never starts index/download |
| Reads/searches | Small complete file, large necessary implementation, config/generated/machine output, scoped versus broad, multiple-file rg limits, unchanged and changed duplicate observations |
| Permissions | Native allow/ask/deny, sandbox/escalation preservation, rewrites not broadening authority, hook untrusted/disabled/fails/times out, malformed event, unknown tool |
| Installer | Fresh, full/retrieval-only, upgrade, repeat, custom roots, existing hooks, corrupt config, rollback/uninstall, unavailable runtime, paths with spaces, owned entries only |
| Telemetry | No source/secrets, no pass output, disabled metrics, concurrent writes, rotation, missing session ID, approximate/unavailable metrics |
| Semantics | Complete implementation/validation/error handling retained; mandatory suites not skipped; dynamic callers and empty LSP results treated as uncertainty |

Test fixtures must assert effective command/input, whether the underlying tool executed, preserved permission context and exact outputs/exit status as applicable. Tests of policy text alone are not evidence of enforcement. Keep permission-boundary tests harmless and isolated. If native runtimes are unavailable, distinguish verified fixture behavior from blocked native smoke tests.

## 9. M6 — Benchmark and staged rollout

### Experimental design

| Variant | Configuration |
|---|---|
| A | Original shared policy + original skill and CLI; no new guard |
| B | Mandatory compact policy + retained tools; guard off |
| C-observe | B + installed guard in observation mode |
| C-enforce | B + verified safe rewrites and hard rules enabled |

Use fixed baseline and candidate commits or isolated temporary copies, identical task prompts, fixture states, models/effort, permissions, agent/tool versions and environment. No automatic worktree creation or subagents unless authorized. Use isolated copies/test repositories without touching the user's worktree. Measure warm/cold retrieval separately; keep cache policy consistent and report cached/uncached input separately. Randomize/balance run order if possible; use independent sessions. At least three repeats per task/variant/agent for a preliminary signal; more for stable estimates if affordable and authorized. Run bounded offline microbenchmarks even if live model runs are unavailable; implement a reproducible live benchmark runner and document invocation. Do not spend API credits or start expensive runs without explicit authorization; mark unrun experiments blocked, not successful.

Task set: known file/range; unknown implementation behavior; lexical false positive requiring semantic escalation; ambiguous symbol/import; syntax shape; shared cross-module defect with callers/tests; dynamic wiring/config behavior; large read genuinely needed; duplicate discovery; multi-target focused checks and mandatory suite; unsupported/denied command; explicit indexing prevention. Include realistic seeded bugs and regression oracles, not just lookup microbenchmarks. Task correctness requires intended change, preserved behavior, all applicable verification and no unrelated diffs. Keep hidden fixture oracles outside the agent's input and compare outcomes blindly where practical.

### Measurement definitions

- Actual input (cached and uncached) and output tokens from native usage; tool-returned bytes and estimated tokens separately; count all model turns and agent-issued tool invocations, including denials/retries; record local hook invocations separately (not model calls). Measure total wall time, hook p50/p95/p99, first-run overhead, false positives, unknown coverage, task success, regression tests, verification completeness.
- Hard compliance denominator: recognized eligible operations with active guard and verified supported rule; report excluded/unknown calls and hook health alongside this rate. Count blocked violation vs normalized violation vs unchanged pass. Do not equate covered compliance with global semantic adherence.
- Compare A→B and B→C separately to isolate policy savings from guard overhead. Report absolute counts, medians and per-task results; show variance and sample size. Include denial-induced retry counts, permission prompts and failures, not just successful requests.

### Proposed acceptance thresholds (not results)

| Metric | Target |
|---|---|
| Covered hard-rule compliance | 100% in deterministic tests and supported exercised paths |
| Extra agent-issued calls on compliant paths | 0 |
| Added model-facing tokens on PASS/OBSERVE | 0 |
| Total input token reduction C-enforce vs A | >=20% target |
| Total agent-issued tool-call reduction C-enforce vs A | >=15% target |
| Guard incremental p95 latency | <=30 ms target; measure per runtime including process startup |
| Correctness regressions, unauthorized permission broadening, required-check omissions | 0 in exercised suite |
| Hard-rule false positives in supported fixture tests | 0 |

Savings thresholds are empirical targets, not guarantees. Do not claim the system meets them without measured data. Keep rules only when their benefits justify overhead. If C-enforce performs worse than B, identify the rule, fix it or leave it disabled/observe-only. If live benchmarks are blocked, deliver the complete tested implementation and reproducible runner, but leave unvalidated rules in observe mode; show exact manual enable instructions after review. Hard invariant tests may pass independently of unmeasured cost improvements. No automatic switching between agent models or effort levels.

**Gate:** publish compact measured report (or explicit missing live data), pass mandatory checks and deterministic safety gates. Enable verified hard rules by default only after the rollout gate; otherwise make the default and reason explicit. Provide user-controlled mode/rule configuration, health check, rollback and manual enable procedure.

## 10. M7 — Deliver and stop

- [ ] Update existing user documentation with install/refresh commands, per-agent hook requirements and trust setup, modes, examples, version support, bypass/coverage limitations, authorization path, diagnostics, benchmark commands/results and rollback. Avoid redundant docs; keep the actual supported paths/flags authoritative.
- [ ] Review task-relative diff including relevant untracked files. Use the existing ponytail-review instruction for qualifying changes if available; report if unavailable. Run all applicable required final checks. Preserve user changes; commit per repository convention and existing shared policy only after required checks and review pass; do not commit unrelated or private telemetry/benchmark logs. No AI attribution.
- [ ] Final report: what shipped, exact enabled defaults, version/coverage matrix, actual tests and benchmarks with results, deviations, unverified paths and blockers, deployment instructions. Do not claim all semantic routing can be forced or that every tool was intercepted. Mark each milestone done/blocked with actual evidence. No pending promises, speculative refactors or unnecessary additional work.

## Definition of done

- Always-active compact policy replaces discretionary core routing; reference skill retained.
- Shared local guard with both version-aware adapters, safe defaults, granular controls and no extra inference or compliant-path context.
- Installer registers guard, preserves existing configuration, is idempotent and reports actual activation status; rollback exists.
- Direct deterministic tool execution, safe normalization, covered unauthorized indexing prevention, compact retrieval and useful silent telemetry; unsupported/semantic paths accurately labeled.
- Regression tests, native smoke tests where possible, reproducible benchmark runner and actual measured findings where authorized; no invented results.
- No correctness/permission regression or weakened required verification. Remaining gaps precisely documented.

## Implementation evidence

Baseline: `e384ecc21cfa82babe0773d4302992799e6032f5`; the worktree also had
untracked `plan.md` and `.DS_Store`. The latter was left alone. Python
3.13.18 and smart-read 0.2.0.dev0 were used; the public CLI implementation
is unchanged. Baseline policy: 5,310 bytes / 1,025 static tokens. Before
behavior changes the fixture replay (12 cold + 12 warm) returned 732 stdout
bytes and no stderr, with 149.41 / 145.18 ms cold/warm medians. The baseline
AI/Codex/Claude/smart-read/profiler/feedback unittest suites ran 94 / 28 / 5 /
44 / 28 / 54 cases (three smart-read skips, clear ambient Codex markers for
Claude attribution). Baseline installed strict smoke: 50 passed, one
pre-existing stale Codex `md-to-html` skill.

| Milestone | Status and evidence |
|---|---|
| M0 | Done. Inspected installed help, parser and config helpers, official hook references linked from [TOOLCHAIN](ai/TOOLCHAIN.md#retrieval-guard), and Codex source tagged `rust-v0.172.0`. Claude's proprietary adapter was also checked with the installed executable. |
| M1 | Done. Mandatory compact routing plus optional reference, no required skill call; original unrelated requirements retained. Candidate policy: 5,723 bytes / 1,135 static tokens. The static policy grew by 110 tokens; no net live saving is inferred. |
| M2 | Done for the safe subset. R01–R03 calculate candidates and do not rewrite on these releases: the original permission match is not proven to survive rewriting. R04 denies covered index commands in enforce; no trusted in-session grant is available. User runs any approved index directly in a foreground terminal. Existing search stays model-local and does not index or build graphs; regression tests cover the CLI path. |
| M3 | Installer/rollback and adapter fixtures done. Disposable Codex 0.172.0 `hooks/list` found both handlers under a custom home and reported them untrusted; trusted Codex dispatch and interactive runs are blocked pending user review. Claude 2.1.332 headless loopback exercised native Read and Bash, unchanged default/compliant/profile searches, R04 denial over a fixture allow, native deny/ask behavior, malformed-policy fail-open and telemetry; Grep was not exposed in that session. No real model was used. |
| M4 | Done within supported boundaries. Silent pass/observe; protected bounded metadata and keyed JSONL telemetry; no source/output rewriting. Output-byte counts, duplicate/verification indicators and success status are partial, not provider accounting. |
| M5 | AI/Codex/Claude/smart-read/profiler/feedback unittest suites ran 101 / 28 / 5 / 45 / 28 / 54 cases with no failures and three smart-read skips. Shell syntax, native fixture and isolated strict smoke passed. Live-home strict smoke failed because the candidate was not deployed (old policies, skills and shell config; new guard absent), plus the existing Codex `md-to-html` failure. Pytest-only cases, optional extras, native timeout, interactive approval and IDE dispatch were not exercised. |
| M6 | Offline replay and isolated live-run preparation/refusal implemented and exercised. Real model comparisons, permission-prompt/retry effects and total input/tool-call savings are blocked by lack of spend authorization. Hook startup missed the latency target. Fresh config remains **observe**; no rule is enabled by default in any live profile. |
| M7 | Documentation and local Ponytail review done. Live profile settings were not changed; commit held because the live-home strict check did not pass. |

Final offline replay (`python ai/hooks/benchmark.py`): 12 trials per
temperature per arm; all four produced the same exact 732-byte stdout and
empty stderr. B has no hook process. The timing below includes Python
startup per hook process, not native dispatch. P95 is nearest-rank.

| Arm | Cold/warm CLI p50, ms | Codex pre/post p95, ms | Claude pre/post p95, ms |
|---|---:|---:|---:|
| A | 161.23 / 158.18 | — | — |
| B | 159.03 / 155.95 | — | — |
| C-observe | 164.25 / 162.26 | 64.15 / 91.37 | 71.71 / 59.42 |
| C-enforce | 162.44 / 153.57 | 55.64 / 53.86 | 52.73 / 53.77 |

Each C phase/provider has 24 measurements; C-observe process p99 was
117–258 ms in the sampled run and C-enforce p99 was 53–57 ms. The replay
has zero additional model-facing bytes or agent-issued calls on compliant
paths by construction. It is not evidence for live token or tool-call
savings. The installed-home smoke returned exit 1 (43 passed, 7 failed);
the disposable full installer and strict smoke exercised 50 checks with
external installation steps stubbed. Use the [installation, diagnostics,
benchmark and rollback instructions](ai/TOOLCHAIN.md#retrieval-guard).

## Phase 2 evidence

The policy is now 1,000 static `o200k_base` tokens (5,182 bytes), down from
1,135 in Phase 1 and 1,025 at the pinned original baseline. The optional
reference keeps the detailed routing and caller-tracing methodology.

| Arm | Policy / CLI / guard | Cold / warm replay p50 (ms) | Default output on long fixture |
|---|---|---:|---:|
| A | Original policy, skill and CLI; no new guard | 185.69 / 179.44 | 8,349 B |
| B | Compact policy and reference; original CLI, no guard | 185.88 / 179.72 | 8,349 B |
| C | B, plus CLI-owned defaults | 190.35 / 187.52 | 3,827 B |
| D | C, plus Bash pre-hook for R04 only | 193.12 / 188.46 | 3,827 B |

`python ai/hooks/benchmark.py --repeats 24`: every arm preserved the explicit
hybrid replay (732 stdout bytes, zero stderr) with cold and warm lexical
caches and no vectors. The long lexical fixture emitted 54.2% fewer bytes,
with a cap notice; this is neither model token savings nor a representative
correctness result. Ranking was unchanged: order is repeatable on the same
snapshot/cache, but row-ID ties can differ across cache histories. No
ranking change was needed to bound output. Search still refreshes local lexical
rows, not embeddings or graphs. Explicit hybrid, semantic and preview modes,
range headers and expansion remain available.

D subprocess p95 for passing / denying commands was 51.42 / 58.26 ms for
Codex payloads and 90.59 / 59.34 ms for Claude payloads (48 samples each).
The 30 ms gate **failed**. Shell no-op, isolated Python no-op, Python with
JSON import, and Python guard with telemetry had p95 of 42.12, 44.68, 51.99
and 51.78 ms respectively (24 samples each). In-process policy open/read/stat
and parse was 0.0205 ms median; policy parse alone 0.0036 ms, event parse
0.0021 ms, telemetry serialization 0.0026 ms. The full telemetry path
recorded a 2.6635 ms median before append, excluding startup. The launcher
floor does not justify shipping a second runtime or parser. Hook and CLI
tails varied; the replay does not show a CLI speedup.

Verification on Python 3.13.18, Codex 0.172.0 and Claude Code 2.1.332:

- AI/Codex/Claude/smart-read/profiler/feedback suites: 104 / 28 / 5 / 47 /
  28 / 54 tests, no failures, three smart-read dependency skips. Standalone
  pytest-only cases were unavailable. Python compilation, shell syntax and
  diff whitespace checks passed. Ponytail review covered callers, the guard
  and installer merge/rollback, native and replay paths, and new tests.
  A retry exposed a pre-existing idle-checkpoint fixture rounding mismatch
  (the fixture now uses whole seconds); production compaction was unchanged.
- The disposable full install ran strict smoke with 50 passes, using real
  client version checks and the candidate CLI; external installers were
  stubbed. Active-home strict smoke progressed from 43/7 to 44/6 by ignoring
  runtime `__pycache__` in source comparisons. Both installed policies,
  reference skills, sourced shell config and guard state still reflect an
  older deployment; running sessions were present and no active profile was
  changed. The required active-home smoke gate is incomplete, so no commit.
- Codex native discovery confirmed no hook when off, one untrusted Bash
  pre-hook when activated, and no hook after removal. Trusted Codex dispatch
  needs user review in `/hooks`. Claude's offline loopback verified Bash
  pass-through, covered R04 denial, native deny/headless ask, malformed-policy
  fail-open and successful native rollback; native Read passed, Grep was not
  exposed. Claude's native stream emitted hook responses but no durations;
  process latency is reported from offline replay. IDE/sandbox differences
  and interactive prompts/timeouts were not exercised. No approval, trust
  or permission was changed.
- Prepared all four live arms for both installed clients and checked refusal
  without express spend authorization. No live model calls. Input-token,
  tool-call and correct-tool-selection improvements, correctness across live
  tasks, and native verification completeness are **unmeasured**. The
  20%/15% targets and universal enforcement were not established.

**Recommendation:** trial C (compact policy and CLI defaults) first. Keep
R04 off by default and do not enable D for token savings. Use the minimal
pre-hook only for a separately justified indexing restriction after native
review. R01–R03 still never rewrite input. See the
[installation, diagnostic, rollback and live benchmark commands](ai/TOOLCHAIN.md#retrieval-guard).

## Phase 3 evidence

**Configuration C is ready for an authorized maintenance-window trial; it is
not deployed to the active homes.** Codex processes were running. The
read-only active-home strict baseline was unchanged at 44 passed, 0 warnings,
6 failed: two stale shared policies, two stale navigation references, the old
sourced shell config and no guard state. These failures predate C deployment.

The disposable rehearsal seeded the original shared policy/reference and CLI,
then used the real retrieval-only installer and a uv offline package install
of smart-read 0.2.0.dev0. Strict smoke moved from 44/6 to 50/0 and back to
44/6 after restoring the backed-up profiles and CLI. Profile files and the
CLI probe output matched their pre-install state after rollback. Both agents
had the candidate policy/reference while C was installed, with no retrieval
hook registered and fixture permissions preserved. The CLI reported implicit
lexical and preserved explicit hybrid; a long fixture emitted 8,349 bytes
before, 3,827 with the default cap, and 8,259 with explicit expansion. This
checks packaging/output, not session tokens. No provider call or indexing.

The native checks again confirmed Codex 0.172.0 discovery/removal without
trusting D, and Claude Code 2.1.332 loopback dispatch, native permission
preservation, covered R04 denial, and rollback. No trusted Codex execution,
interactive approval, or IDE path was tested. The Phase 2 30 ms hook p95 gate
still failed (51.42–90.59 ms across the four passing/denial cases); no hook
runtime work was added in this phase.

Both A/B/C/D profiles prepared successfully. The harness now uses a recorded,
seeded random task and arm order with new Git fixtures, includes known range
and identifier probes as well as ambiguous/structural decoys, and separates
correctness from verification in the result rows. Trial pairing, native-log
review and legitimate fallback criteria are documented. The small offline
replay preserved the explicit hybrid output exactly in all four arms.
All six unittest suites finished without failures (268 tests, 3 optional
skips); Python compilation, shell/doc checks and scoped Ponytail review
passed. Standalone pytest was unavailable. No commit: the active-home
strict gate is still unmet.

**Live status: not run.** The runner refused without model-spend authorization.
No paired token/call/duration measurements or recurring route deviations are
available. The 20% input, 15% tool-call, correct-selection, correctness and
verification targets, and the added-model-call comparison, are not established.
Use the [deployment and rollback procedure](ai/TOOLCHAIN.md#deploy-or-roll-back-configuration-c)
after maintenance-window authorization and client shutdown. For the
[live study](ai/TOOLCHAIN.md#retrieval-benchmarks), authorize the client,
model/effort, attempt ceiling and spend cap, provision equivalent sandbox and
tool settings, and review Codex D trust if that arm is required. Leave D
optional, R01–R03 rewriting disabled, and PostToolUse telemetry off.
