# Research 8: read-only fixed overhead (preliminary assessment)

**Status:** preliminary assessment only. This work gathers evidence for the
first three rows of the [opportunity gate](../../ai/OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate)
(demonstrated inefficiency, material opportunity, controllable mechanism).
It is not an optimization experiment. Nothing here is adopted, installed or
made a default. Configuration C remains the maintained configuration.

Adjust relative paths if this directory or `ai/` live elsewhere.

## 1. Why this exists

The closed research record measured read-only sessions end to end but never
decomposed their fixed costs. Arithmetic on archived numbers suggests that
fixed costs dominate.

Model each response's provider input as `P + (i - 1) * g`, where `P` is the
fixed starting context and `g` is growth per prior step:

| Session (C arm unless noted) | Responses | Input / response |
|---|---:|---:|
| R7 ordinary, Medium / High | 2 / 3 | 17,543 / 17,849 |
| R7 alias, High / Medium | 5 | 18,383 / 18,435 |
| R7 wiring, Medium / High (edit task) | 8 / 6 | 19,423 / 19,416 |
| Launch C arm, 4 sessions | 9 | 17,554 |
| Strict M3 range / structural | 2 / 3 | 12,308 / 12,512 |
| Strict bound-pair C | 3 | 12,528 |

- **Arithmetic fit, not observation:** R7/Launch-era `P ≈ 17.2k`,
  Strict M3-era `P ≈ 11.9–12.0k`, `g ≈ 0.6k`. That is a gap of about 5.3k
  tokens per response (~30%) under nominal C. `P` is ~94–98% of read-only
  input, so every 1k tokens removed from `P` is ~5.5% of read-only input at
  unchanged response count.
- **Latency fit (Medium arms only, two points):** CLI time ≈ `S + n * r`
  with `r ≈ 3.1 s` per response and `S ≈ 3.5 s` per session. High arms do
  not fit. Treat this as a hint.
- Sessions batch about two native calls per tool round, so per-call
  overhead hits the critical path once per round.

## 2. Leads

| ID | Lead | Hypothesis | Resource |
|---|---|---|---|
| L1 | Fixed-context growth | Part of the ~5.3k gap is model-visible content that read-only sessions never use and that supported config can remove (subagent tools and guidance, apps, goals, skill descriptions, web search, edit tooling under a read-only sandbox, MCP) | Provider input, cold-start uncached |
| L2 | Per-session startup | A material part of `S` is client-side startup or shutdown that warm app-server use (`codex exec --remote`) or startup settings can remove | Latency of fresh sessions |
| L3 | Login shell per call | Login-shell semantics (default) add measurable time per tool round through dotfiles | Latency per tool round |
| L4 | `??` as read-only scope | `??` is a user-selected read-only surface, so read-only changes could be scoped to it without autonomous routing | Enabler; prevalence |

## 3. Hard constraints

Stop and ask the user before any step that would break one of these.

1. **No model inference** except Phase 3, and Phase 3 only after explicit
   user approval that names the number of calls.
2. **No benchmark sessions** and no new production instrumentation.
3. **No changes** to `~/.codex`, `~/.claude`, `CODEX_HOME` or
   `CLAUDE_CONFIG_DIR` targets, shell rc files, the installer, shared policy,
   shared skills, guard settings or project-level configuration.
4. **Credentials:** never open, print or copy `auth.json`, keychain entries,
   tokens, `.env` files or credential paths. Disposable homes contain no
   credentials. The Phase 3 exception uses the existing isolated benchmark
   authentication procedure only.
5. **Private archives** under `~/.local/share/dotfiles-retrieval-research/`:
   - Verify `SHA256SUMS` before use and report pass or fail only.
   - Read them only through scripts that emit the whitelisted fields named in
     each phase.
   - Never print raw traces, prompts, tool output or file contents into the
     agent session.
   - Never copy private content into Git.
6. **Network:** the recorder binds to `127.0.0.1` and never forwards.
   Phases 2 and 4 run with outbound network blocked (container with network
   disabled, or a network namespace with loopback only). If that is
   unavailable, stop and report.
7. **Installs:** none without asking. If `hyperfine` or `tiktoken` is
   missing, ask; use a disposable environment (for example `uv run --with`).
8. **Config keys:** take every Codex key name from the pinned client's
   `--help` output, schema or source, or from the official configuration
   reference. Record the source of each key. Never guess a key.
9. **Write locations:** only `research/08-read-only-overhead/` (public,
   sanitized) and `~/.local/share/dotfiles-retrieval-research/research-8/`
   (private, raw).

## 4. Evidence labels

Label every reported number with one of these:

- `provider` — provider-reported usage
- `local-estimate` — local token count (name the tokenizer)
- `fit` — arithmetic decomposition
- `timing` — wall-clock measurement (give n, median and p90)
- `config` — static configuration fact (give source)

Keep instrumentation failures separate from findings (principle 6). An
unavailable field is reported as unavailable, not estimated silently.

## 5. Predeclared thresholds and kill rules

| Lead | Proceed / pass rule | Kill rule |
|---|---|---|
| L1, Phase 1 | Report candidate explanations | Close if the gap is fully explained by task prompt text or by a client or model difference that config cannot reproduce |
| L1, Phase 2 | Proceed to Phase 3 if components that are unused in read-only scope and removable by documented config total ≥ 2,000 `local-estimate` tokens | Close below 2,000 |
| L1, Phase 3 | Lead passes the preliminary gate if provider-reported first-response input falls ≥ 1,500 tokens versus baseline (same client, fixture and prompt; repeats within 1%) | Close below 1,500 |
| L2, Phase 4 | Proceed if client-side startup plus shutdown has median ≥ 1.0 s (n ≥ 10). A control is material if it cuts the median by ≥ 0.5 s | Close below 1.0 s |
| L3, Phase 5 | Proceed if the `bash -lc` minus `bash -c` median is ≥ 100 ms (n ≥ 30) in the shell path Codex actually uses | Close below 100 ms |
| L4, Phase 6 | Descriptive only | None |

A lead that passes is still **not adopted**. Passing only allows a separate,
predeclared matched read-only pilot proposal (Phase 7), because removing
tools or changing startup can change agent behavior (principles 2 and 11).

## 6. Phases

Phases 1, 2, 4, 5 and 6 are independent after Phase 0. Run them in the
order the user requests. Stop after each phase and report.

### Phase 0: preflight (read-only)

1. Record: `git rev-parse HEAD`, `git status --short` (summary only),
   `codex --version`, `claude --version`, OS, shell, Python, and whether
   `hyperfine`, `uv` and `tiktoken` are available.
2. Archives: list directory names under the private archive root and run
   `sha256sum -c --quiet` for the archives this plan uses. Report pass or
   fail per archive.
3. Git refs: confirm that each ref below exists (`git cat-file -e`) and
   list the files under each path.
4. Locate per-response usage for each harness generation. The record says
   calibration, C/F, Launch, V2 and Research 7 projections have it and old
   exec-only exports do not. Report where the Strict M3 C-arm per-response
   usage lives, or that it is unavailable.
5. Write `preflight.json`.

| Evidence | Reference (confirm by inspection) |
|---|---|
| Research 7 launch inputs | `6d2941b3be48019f84a200cd51774832fd3d1024:research/07-native-effort` (overlays against V2 launchers at `c0a4f64`); private `research-7/` |
| Strict M3 | `1d3d9f6`, `04059b4`, `4d4bf27:ai/STRICT-RETRIEVAL-M3.md` |
| Strict bound pair | runner `5ce1d8d`; `5d9dbf7:ai/STRICT-RETRIEVAL-M3-BOUND.md` |
| Launch Evidence | `4552a46258aada76f3ae37e51654a38927171520:ai/LAUNCH-EVIDENCE.md`; private `2026-11-30/`; fixture `4ccf11e1a767a0b49e9cdd763d6d71a9495c96a7` |
| C+ V2 | `c0a4f64`; private `configuration-c-plus/corrected-pilot/` |

### Phase 1: L1 archive attribution (no inference)

1. Write `scripts/extract_first_response.py`. Per session it emits only
   these fields: harness, task, arm, response count, first-response input,
   total input, cached input, client version if recorded, and whether each
   value is `provider` or unavailable.
2. Write `scripts/diff_launch_inputs.py`. It reconstructs the effective
   launch inputs of the Strict M3 C arm, the bound-pair C arm, the Launch
   C arm and the Research 7 arms. It emits only:
   - client version or pin, model, reasoning effort, service tier
   - profile and `-c` overrides, sandbox and permission settings
   - feature flags, MCP servers, skill settings
   - policy, `AGENTS.md` and `CLAUDE.md` file hash and size
   - prompt template hash and size
   - environment variable names (values only for non-secret config)
3. Replace the arithmetic `P` with the measured first-response input
   wherever available. A first response's input still includes the task
   prompt, so report prompt size alongside it.
4. Write `archive-attribution.json` and a short `archive-attribution.md`
   containing a per-harness table of first-response input and a table of
   differing launch inputs.
5. Apply the L1 Phase 1 kill rule and rank the remaining explanations.

### Phase 2: L1 request capture (no inference)

1. Write `scripts/recorder.py`, a loopback-only HTTP server for the
   Responses endpoint. It writes each request body to the private directory
   and replies in one of two modes:
   - `capture`: a non-retryable HTTP 400 after recording.
   - `complete`: a minimal valid streaming completion, derived from the
     pinned client's own test fixtures or source.

   It opens no outbound sockets.
2. Create a disposable `CODEX_HOME` in a temp directory with no credentials:
   - Reconstruct config from the Research 7 effective config (Phase 1).
   - Point `model_provider` at a recorder entry in `[model_providers]` with
     `wire_api = "responses"` and a dummy key environment variable.
   - Disable the startup update check.
3. Use the pinned client version from Phase 1. If it is not installed
   locally, ask before installing it into a disposable prefix.
4. Working directory: a scratch checkout of the Research 7 fixture
   revision. Use one fixed, neutral read-only prompt for every arm.
5. Run this matrix, one request each:
   - baseline (Research 7 effective config)
   - baseline with a read-only sandbox
   - each documented toggle alone: subagent tools off, apps off, goals off,
     web search off, skill catalog off or descriptions omitted, no MCP
   - all supported toggles together
6. Write `scripts/inventory.py`. It splits each captured body into
   components (base instructions, each tool schema by name, each developer
   message block, policy block, environment context, user message) and
   counts tokens. Use the repository's existing local-token estimator if one
   exists; otherwise use `tiktoken` `o200k_base`, labeled `local-estimate`.
   Report deltas against baseline.
7. Write `prefix-inventory.json` and a short `prefix-inventory.md`, sorted
   by component size. Mark each component as used or unused in read-only
   scope, and as removable by documented config or not.
8. Known limitation: a custom provider may get a different request shape
   (for example non-Lite) and a different catalog-driven tool mode than the
   ChatGPT backend. Phase 2 sizes are therefore estimates; Phase 3 confirms.
9. Apply the L1 Phase 2 rule.

### Phase 3: L1 provider confirmation (tiny inference, approval required)

Do not start without explicit user approval naming the number of calls.
Propose 2 arms × 2 repeats; the maximum is 8 calls.

1. Use the isolated benchmark profile and its existing authentication
   procedure, the pinned client, the Research 7 fixture, and a one-response
   prompt that asks for a direct reply without tools.
2. Arms: the baseline config, and the best candidate from Phase 2 using only
   supported toggles.
3. Record provider-reported first-response input, cached and uncached input
   through the existing observer or Token Profiler projection.
4. Write `provider-confirmation.json` and apply the L1 Phase 3 rule.

### Phase 4: L2 startup decomposition (no inference)

1. Use the recorder in `complete` mode with outbound network blocked.
   Record any outbound attempt that waits instead of failing fast; such
   waits are part of the finding.
2. Timestamps per run: process start (wrapper, monotonic clock), first
   request byte at the recorder, response end sent, process exit. Use
   n ≥ 10 per arm and discard no runs.
3. Arms:
   - baseline
   - startup settings: update check off, plugin discovery prefetch off, lazy
     MCP startup (verify each key name)
   - `codex exec --remote` against a locally started app server in the
     disposable home, if that works without credentials
4. If the pinned client exposes per-turn critical-path timing locally,
   document how to read it. Do not enable telemetry in active profiles.
5. Limitation: ChatGPT-authenticated startup steps are not exercised, so
   results are a lower bound for client-side overhead.
6. Write `startup-timing.json` and apply the L2 rule.

### Phase 5: L3 login-shell overhead (no inference)

1. Determine from the pinned client's docs, config schema or source how
   `exec_command` invokes the shell: login semantics, shell snapshot, and
   `allow_login_shell`. Record the source.
2. Time `bash -lc true` against `bash -c true` with `hyperfine` (n ≥ 30):
   - on the host with the real `HOME` (read-only use of dotfiles)
   - in the benchmark container, if available
3. Resolution parity: compare the output of
   `command -v smart-read rg ast-grep nvim token-profiler` under login and
   non-login shells.
4. Write `shell-timing.json` and apply the L3 rule. Change no shell
   configuration.

### Phase 6: L4 `??` prevalence (no inference, aggregates only)

1. Read the `??` helper definition in the repository and identify launch
   markers that distinguish its sessions (read-only sandbox, Medium
   override, any helper-specific flags).
2. Use `token-profiler codex sessions` (and JSON reports if needed) to
   compute aggregates only:
   - count of matching sessions
   - median responses per session
   - median input per response
   - share of total input
3. Never output prompts, paths or session IDs. If `??` sessions cannot be
   told apart, report "not observable" and add no instrumentation.
4. Write `prevalence.json`.

### Phase 7: closeout

1. Write `RESULTS.md`:
   - per-lead gate table with the ten fields (demonstrated inefficiency,
     evidence, resource and scope, relation to prior research, what is
     new, control, benefit and cost, correctness and security,
     observability, verdict)
   - kill-rule outcomes
   - verdict per lead: JUSTIFIED FOR RESEARCH, INSUFFICIENT EVIDENCE,
     ALREADY INVESTIGATED, BLOCKED BY CURRENT CONSTRAINTS or NOT WORTH THE
     COMPLEXITY
   - unmet questions and reopen triggers
2. Only if a lead passes, draft (do not run) `PILOT-PROPOSAL.md` for a
   matched read-only pilot. Reuse Research 7's predeclared decision
   structure, scope the treatment to `??` where possible, and keep the
   corrected observer and independent correctness gates.
3. Write `SHA256SUMS` for the private `research-8/` directory.
4. Do not edit `TOOLCHAIN.md`, `RETRIEVAL-RESEARCH.md` or
   `OPTIMIZATION-PRINCIPLES.md` without user approval.

## 7. Output layout

```text
research/08-read-only-overhead/          # public, sanitized
  plan.md
  preflight.json
  archive-attribution.{json,md}
  prefix-inventory.{json,md}
  provider-confirmation.json             # only if Phase 3 was approved
  startup-timing.json
  shell-timing.json
  prevalence.json
  RESULTS.md
  PILOT-PROPOSAL.md                      # only if a lead passes
  scripts/
    extract_first_response.py
    diff_launch_inputs.py
    recorder.py
    inventory.py

~/.local/share/dotfiles-retrieval-research/research-8/   # private, raw
  captures/  timings/  SHA256SUMS
```

## 8. Stop conditions

Stop, report and wait for the user if any of these occur:

- A step would break a hard constraint.
- A required key, ref or archive is missing, or an integrity check fails.
- The pinned client is unavailable locally.
- The recorder sees, or a process attempts, an outbound request that is not
  blocked.
- A phase's kill rule closes its lead. Record the result and do not
  continue that lead.
- Any result would require changing a shared default.

## 9. Claude track (amendment, 2026-11-30)

The Codex track found and confirmed a fixed-context cost. Turning off
multi-agent tools, goals, apps and web search cut first-response input
by 5,764 provider tokens (Phase 3), and read-only work may not need
those tools. Claude Code has the same kinds of fixed
content, so this track tests the same leads (CL1–CL4) on Claude.

**Results don't transfer between clients.** A Codex result says nothing
about Claude, and the two tracks are never pooled.

### What differs from the Codex track

- **Baseline.** There is no archived Claude benchmark. The baseline is
  the installed production profile, as configured by `ai/install.sh` and
  `ai/agent_config.py`. That profile is already trimmed:
  - bare-name deny rules for 18 built-in tools (`CLAUDE_DENIED_TOOLS`);
  - deny rules for claude.ai connectors that aren't used;
  - `ENABLE_TOOL_SEARCH=true` and `CLAUDE_CODE_DISABLE_ARTIFACT=1`;
  - bundled skills turned off or limited to user invocation
    (`CONTEXT_TRIM_SKILLS`);
  - `SLASH_COMMAND_TOOL_CHAR_BUDGET=8000`;
  - the wrapper's `--system-prompt-file`.
  
  A candidate counts only beyond these existing controls.
- **Read-only surface.** Claude has no `??` helper. CL4 first asks
  whether a read-only Claude invocation exists or would have to be
  defined. It must not invent one in production.
- **Config keys.** Constraint 8 applies to Claude. Take every setting,
  flag and environment variable name from:
  - pinned `claude --help`;
  - the official Claude Code settings reference matching the pinned
    version;
  - or the published settings JSON schema.
  
  Record the source of each name. Never guess one.
- **Authentication.** The Codex `r8-pilot-auth` volume doesn't apply.
  Phase C3 needs its own isolated Claude login:
  - a separate Docker volume that the user logs in to interactively;
  - a disposable `CLAUDE_CONFIG_DIR`;
  - native denial of the credential paths, verified before any call.
  
  The agent never opens the credential file.

All constraints in section 3 apply unchanged, including no changes to
`~/.claude` or `CLAUDE_CONFIG_DIR` targets.

### Phase C0: preflight (read-only)

1. Record the local `claude --version` (the pin is 2.1.332 unless the
   user changes it) and the installed profile's managed settings. Report
   names and hashes only; never print `settings.json` values beyond the
   managed keys listed above.
2. Locate a Linux build of the pinned version and its official integrity
   reference. Ask before downloading it into
   `research-8/client-claude/`.
3. Write `claude-preflight.json`.

### Phase C1: production first-response baseline (no inference, aggregates only)

1. Use `token-profiler claude` (sessions and JSON reports) to compute,
   per session, the first model call's total input: uncached input plus
   cache creation plus cache reads. Emit aggregates only: session count,
   median and p90 first-call input, and median responses per session.
   Never output prompts, paths or session IDs.
2. Split by client version where recorded, so profile changes don't
   blend together.
3. Write `claude-attribution.{json,md}`.
4. Kill rule: close CL1 if no Claude first-call input is observable.

### Phase C2: Claude request capture (no inference)

1. Add a Messages-endpoint mode to `scripts/recorder.py`:
   - `capture` replies with a non-retryable 400;
   - `complete` replies with a minimal valid stream, derived from the
     pinned client's documented or observed stream format.
   
   It stays loopback-only.
2. In a `--network none` container, run the pinned Linux Claude Code:
   - a disposable `CLAUDE_CONFIG_DIR` rebuilt from the managed production
     settings, with no credentials;
   - the endpoint pointed at the recorder through a documented base-URL
     variable and a dummy key.
   
   Disable non-essential startup traffic only through documented
   settings. Record any outbound attempt.
3. Use the Phase 2 fixture and the same neutral read-only prompt, in
   print mode (`-p`).
4. Matrix, one request per arm:
   - production baseline;
   - a read-only permission mode, if documented;
   - each documented control alone, among:
     - denying the subagent tool;
     - denying web search and web fetch;
     - denying edit and write tools under read-only use;
     - strict empty MCP configuration;
     - disabling plugins;
     - a smaller skill or command listing budget;
   - all supported controls together.
5. Extend `scripts/inventory.py` to split Messages bodies (system blocks,
   each tool schema by name, each message block) and count tokens with
   tiktoken `o200k_base`, labeled `local-estimate`. Anthropic's tokenizer
   differs, so these are relative sizes only.
6. Write `claude-prefix-inventory.{json,md}` and apply the Phase 2 rule
   (≥ 2,000 `local-estimate` tokens unused in read-only scope and
   removable by documented config).

### Phase C3: Claude provider confirmation (tiny inference, approval required)

Do not start without explicit user approval that names the number of
calls (at most 8) and confirms the Claude login route. Use the same
design as Phase 3:

- interleaved arms, a one-response prompt with no tools, and the pinned
  Linux client in the disposable profile;
- an offline dry run against the recorder before any call;
- a call ledger, stopping at the first failed gate with no retry.

Record provider-reported input, cache creation and cache reads for the
first response. Report cache creation separately, because a changed
prefix can miss a warm cache, as the Codex candidates did. Apply the
Phase 3 rule (≥ 1,500 drop, repeats within 1%). Write
`claude-provider-confirmation.json`.

### Phase C4: Claude startup (no inference)

Use the Messages recorder in `complete` mode with outbound network
blocked. Time Claude from process start to first request byte and from
response end to exit (n ≥ 10). Compare the baseline with documented
startup-traffic and update controls. Claude has no documented analogue
of `codex exec --remote`; if the pinned docs show none, record "no warm
control". Apply the L2 rule.

### Phase C5: Claude shell semantics (no inference)

From the pinned docs or observed behavior, determine how the Bash tool
starts shells: login semantics, environment snapshot, and whether
dotfiles are sourced per call or once per session. Time only the path
Claude actually uses (n ≥ 30) and compare command resolution. Apply the
L3 rule.

### Phase C6: Claude read-only prevalence (no inference, aggregates only)

Look for launch markers that distinguish read-only Claude sessions, such
as permission mode, print mode or allowed-tool restrictions, in
`token-profiler claude` data. Report aggregates only. If no such sessions
can be told apart, report "not observable". This phase is descriptive.

### Claude outputs and closeout

Public files go in `research/08-read-only-overhead/` with a `claude-`
prefix. Private raw data goes in `research-8/claude/`. Phase 7 reports
the Codex and Claude verdicts separately. A pilot proposal for either
client needs its own passing evidence.
