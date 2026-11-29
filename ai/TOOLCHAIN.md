# Coding Agent Toolchain: Delivery and Efficiency

## 1. Purpose

A small fix can still need careful tracing. Cut work that doesn't change the decision or verify the fix, not work that establishes correctness.

### Default workflow

1. **Find the implementation.** Start with a supplied path, symbol, or failing test. Read known ranges directly; follow the mandatory retrieval routing policy for unknown locations, structures and symbol identities. Consult `navigation-retrieval` only when additional methodology is needed. Resolve third-party API questions only when they affect the fix.
2. **Trace callers before editing.** Follow references to actual consumers and tests. Read the relevant bodies and contracts, including validation and error paths. Widen the search if an indirect caller or shared contract could change the fix.
3. **Make the smallest complete fix.** Reuse existing patterns and fix the root cause once. Include affected callers and a regression check where behavior changes; preserve security, accessibility, and data-loss safeguards.
4. **Run focused checks and review the diff.** Start with the affected tests and required project checks. Broaden validation when focused checks don't cover the change's reach or a failure points beyond it. Inspect the diff, then stop when the requested behavior is covered; report any checks you couldn't run.

| Tool | Layer | Question | Effect |
|---|---|---|---|
| **Ponytail** | Solution policy | How much should we build? | Smaller implementations; fewer abstractions/dependencies/files |
| **Mandatory retrieval routing** | Agent policy | Which retrieval method fits the task? | Routes discovery without a mandatory skill load; compliance is model-dependent |
| **smart-read** | Local CLI | Where is the relevant implementation? | Lexical-first discovery with bounded default output and explicit expansion |
| **Native output selection** | Command and tool options | What output is needed now? | Selects evidence at its source without rewriting commands |

The tools act at different stages; their savings overlap, so percentages are **never added**.

This repo installs the stack for the default Codex and Claude Code homes: smart-read as a shell CLI and Ponytail as a native plugin. Both clients talk to Anthropic and OpenAI directly. `token-profiler` reads local Codex and Claude sessions per profile; `agent-feedback` analyzes transcripts and native execution exports offline and also supports opt-in, metadata-only hook diagnostics. The recommended retrieval configuration is C (compact policy, bounded CLI defaults, retrieval guard off). This is a repository configuration recommendation, not a statement that the active homes have been updated. The comprehensive token-reduction target was not met; see [Measured impact and limitations](#14-measured-impact-and-limitations).

Two local safeguards complement them, neither runs `/compact` automatically:

- Codex: a hook warning when a large same-thread context nears a quota stop;
- Claude Code: the same warning in its native, token-free status line, which also shows prompt-cache warmth, hit ratio, misses and prefix size.
  In the inspected Codex 0.162.1 release, the native status line had no equivalent cache-stat items. This is a version-specific observation, not a claim about later releases.

## 2. Mental model

```mermaid
flowchart TB
    user["You"] --> agent["Codex / Claude Code"]
    agent <-->|"requests / responses"| models["Model providers"]
    policy["AGENTS.md / CLAUDE.md<br/>Mandatory routing and correctness<br/>Ponytail: scope"] -.-> agent

    agent <-->|"repo navigation"| code["Bounded rg / sed · smart-read<br/>ast-grep · local LSP"]
    reference["navigation-retrieval<br/>Optional methodology"] -.-> agent
    guard["Optional retrieval guard<br/>Off in configuration C"] -.-> agent
    agent <-->|"dependency docs"| docs["Version-matched official documentation"]
    agent <-->|"edit, test, git"| shell["File tools + native shell"]

    session["Hooks + checkpoints + pitstop<br/>guard context, save and resume"] -.-> agent
    agent -->|"local session logs / exec exports"| profiler["token-profiler + agent-feedback<br/>Offline usage and action diagnostics"]
```

Solid arrows show the working loop; dotted arrows show guidance and session support. Tools are chosen as needed, directly by the agent; there is no mandatory retrieval dispatcher or orchestration layer. `install.sh` configures the default homes; `smoke-test.sh` checks the setup.

### Library-first UI work

The [UI engineering skill](skills/ui-engineering/SKILL.md) and [Markdown-to-HTML skill](skills/md-to-html/SKILL.md) are explicit opt-ins, not defaults for UI or formatting requests. Use `$ui-engineering` or `$md-to-html` in Codex, and `/ui-engineering` or `/md-to-html` in Claude. Invoking either skill does not enable any MCP servers; use existing project tools unless the session was explicitly started with the optional integrations.

New applications default to React + Tailwind + shadcn/ui, with Sonner, Vaul, cmdk and NumberFlow where useful; existing stacks and explicit user preferences take precedence. The skill bundles a pinned `pick-ui-library` reference, a project design-contract template, optional shadcn/Playwright MCP configuration examples, and a Playwright/axe QA starter. None installs a framework, adds dependencies, or changes an application's files automatically. Follow the [setup guide](skills/ui-engineering/references/setup.md) to refresh both clients with `bash ai/install.sh --docs-only` after closing running agents. Optional tools are configured before a new session; existing project tooling takes precedence.

This workflow supplies defaults, not a hard guarantee of visual quality. Actual browser inspection and project-specific CI provide evidence; unavailable checks must be reported rather than claimed. The dotfiles regression tests verify policy and bundled-file installation, not the appearance of a frontend application.

### Compact Codex base instructions

Codex's base prompt consumes context before the task starts. `ai/codex-model-instructions.md` reduces the inspected Codex CLI 0.167.0 session's base prompt from 3,320 to 244 words (92.7% fewer words, not a measured token or cost saving). It keeps task completion, authorization, safe changes, verification and honest reporting. Detailed writing rules and repeated workflow explanations were removed.

`install_global_agents` copies this file to `model-instructions.md` in `~/.codex`, then sets the absolute `model_instructions_file` path at the top level of `config.toml`. Reinstalling restores the override. Claude has no persistent setting for this. `install_global_agents` copies `ai/claude-system-prompt.md` to `system-prompt.md` in `~/.claude`, and the sourced `claude` shell function passes it with `--system-prompt-file` (skipped when a `--system-prompt*` flag is given). This covers `claude` in the terminal; the VS Code extension keeps the default prompt. The replacement drops the default memory-system instructions, and its quality has not been benchmarked. `AGENTS.md`, plugin instructions, permission context and tool definitions remain separate.

To apply only the Codex base-prompt override, run from the repository root before starting a new session. This does not require changing native permissions:

```bash
profile="$HOME/.codex"
mkdir -p "$profile"
install -m 0644 ai/codex-model-instructions.md "$profile/model-instructions.md"
python3 ai/agent_config.py codex-model-instructions "$profile/config.toml" "$profile/model-instructions.md"
```

The smoke test checks that the configured file matches the repository copy. For a new session, inspect the rollout's `session_meta` event and its `payload.base_instructions.text` to confirm the resolved prompt. Existing sessions can retain their saved base instructions. To restore Codex's default for future sessions, remove the top-level `model_instructions_file` setting; the next installer run will set it again.

Prompt quality after compaction has not been benchmarked. OpenAI [discourages overriding the model instructions](https://github.com/openai/codex/blob/rust-v0.167.0/codex-rs/config/src/config_toml.rs#L251-L255) because performance may degrade. The custom prompt also needs manual review as Codex evolves.

## 3. Ponytail

Implementation-policy plugin: stop at the earliest rung that works — (1) needed at all? (2) already in the codebase? (3) stdlib? (4) native platform? (5) installed dependency? (6) one line? (7) minimum new code. Minimalism comes **after understanding the real flow**; trust-boundary validation, data-loss prevention, security, accessibility and explicit requirements are never cut.

The installer installs and enables Ponytail in both clients.

```bash
codex plugin marketplace add DietrichGebert/ponytail && codex plugin add ponytail@ponytail
claude plugin marketplace add DietrichGebert/ponytail && claude plugin install ponytail@ponytail
```

- Codex: skills + lifecycle hooks; invoke with `@ponytail`, `@ponytail-review`. A root `AGENTS.md` can carry the core policy where the plugin isn't active.
- Claude: `/ponytail` commands. The installer uses `~/.claude`.

**Reduces:** generated LOC, new abstractions, unnecessary dependencies, files changed, and code later read/tested/diffed/reviewed/sent back through context. The project's own benchmark reports ~54% less LOC, 22% fewer tokens, 20% lower cost, 27% less elapsed time — project-reported, not universal; token savings are a side effect and vary by model and task.

**Risk:** over-minimization that skips understanding, validation, security or required edge cases (the rules guard against this).

## 4. Local code retrieval

The mandatory shared policy routes discovery without a skill preflight. Consult
[navigation-retrieval](skills/navigation-retrieval/SKILL.md) for unfamiliar cases.

| Retrieval need | Preferred route |
|---|---|
| Named source or known range | Bounded direct read |
| Exact text or known identifier | Scoped `rg` with limits, then relevant source |
| Unknown implementation or behavior | `smart-read search QUERY --lexical`, scoped with `--path` as needed |
| Unclear definition boundaries | `smart-read outline FILE` |
| Syntax structure | [ast-grep](skills/navigation-retrieval/references/structural-search.md) |
| Ambiguous symbol identity | [Local LSP](skills/navigation-retrieval/references/language-servers.md) |

The LSP helper starts a local server through headless Neovim; no MCP server
or editor session is required. Use the cheapest conclusive evidence when a
preferred tool is unavailable or insufficient, and distinguish legitimate
fallbacks from policy deviations. Neither text nor syntax matches alone
necessarily prove symbol identity; trace imports, aliases, overrides, callers,
runtime wiring and tests before changing shared behavior. Read complete relevant
code, including validation and error paths; snippets are leads. Use focused tests
or report unresolved dynamic edges. Reuse unchanged evidence and expand only
for material gaps. These are behavioral instructions, not runtime guarantees.

### smart-read

`smart-read` (`ai/smart-read/`, installed with `uv tool`) supports finding code by behavior ("where are spend retries configured") and reading part of a large SQL, Terraform, YAML or Markdown file. In the previously measured largest Claude sessions, file reads were 30–55% of re-read input, mostly whole files printed with `cat`; this is historical evidence, not a general estimate. It is a CLI, so both clients use it through the shell with no extra tool schemas.

- `search "<question>" [--path P] [-k N]` inside the target Git repository:
  - Defaults to lexical retrieval (BM25 and trigram) and bounded snippets; `--lexical` is still the explicit policy route and works with older installations.
  - Explicit `--hybrid` combines lexical retrieval and existing local code embeddings (`jina-embeddings-v2-base-code`), with lexical retrieval for pending chunks. Explicit `--semantic` and preview modes remain available subject to their dependencies. Search does not implicitly build embeddings or graphs or start indexing workers.
  - Prints ranked line ranges with line numbers, caps default snippet output, and reports the cap. Explicit expansion is available through the CLI options. A cap is not a substitute for reading complete relevant implementations. Ranking is unchanged; ties can differ across cache histories.
- `outline FILE` uses `ast-grep outline` for symbol and member ranges when available, with a built-in fallback.
- One SQLite index per repository lives under `~/.cache/smart-read` and refreshes incrementally. If sandbox permissions block cache writes, `search --lexical` uses an in-memory index for that call, without escalation or embeddings. `index` embeds pending chunks in the foreground, with batch progress and Ctrl-C cancellation, only on explicit user request. A repository cache lock can reject overlapping searches; a cold-cache collision was observed in the original B pilot. Sequence searches sharing the same cold cache. Ordinary lexical cache refresh during search is not vector indexing.
- Keep agent discovery lexical-first. Use `--max-tokens` or `--ranges-only` to bound output; use `--hybrid` deliberately for conceptual discovery with local vectors. See [smart-read modes and release notes](smart-read/README.md).

### Retrieval guard

Most retrieval work belongs in the shared policy and the CLI. The policy routes
agents without loading a skill, and [smart-read](smart-read/README.md#installation)
now defaults to lexical search and bounded snippets. The optional guard is for
blocking covered indexing calls or collecting local diagnostics; it never
rewrites a command, grants permission, reads source content, or runs a tool.

#### Deploy or roll back configuration C

C uses the compact policy and the new search defaults without retrieval hooks.
Use an authorized maintenance window and close Codex and Claude, including IDE
clients. Check for remaining processes with
`pgrep -f '(^|/)(claude|codex)([[:space:]]|$)'`. A running client or managed
background process needs review; do not bypass the installer's prompt. Record
the result of `bash ai/smoke-test.sh --strict` before changing anything.

For existing default profiles, run the following in a maintenance shell from
the repository root. Keep the backup private: native config may contain secrets.
If an archived path is absent on your system, omit it from the archive and
record its absence so rollback does not leave a newly created file behind.

```bash
umask 077
backup=$(mktemp -d "${TMPDIR:-/tmp}/retrieval-C.XXXXXX")
printf 'Rollback backup: %s\n' "$backup"
uv_tools=$(uv tool dir)
uv_bin=$(uv tool dir --bin)
tar -cpf "$backup/profiles.tar" -C "$HOME" \
  .codex/AGENTS.md .codex/config.toml .codex/hooks.json \
  .claude/CLAUDE.md .claude/settings.json .config/dotfiles/ai-install.sh \
  .codex/skills/navigation-retrieval .codex/skills/ui-engineering \
  .claude/skills/navigation-retrieval .claude/skills/ui-engineering
if [ -d "$HOME/.config/dotfiles/retrieval-guard" ]; then
  tar -cpf "$backup/guard.tar" -C "$HOME" .config/dotfiles/retrieval-guard
fi
tar -cpf "$backup/tool.tar" -C "$uv_tools" smart-read
tar -cpf "$backup/launcher.tar" -C "$uv_bin" smart-read
```

Stop if any backup command fails. Use `tar -tf` to check archive contents.
If a local guard policy already exists, set `mode` to `off` and both
`telemetry` and `post_tool_use` to `false` after backing it up. The installer
sets those defaults when creating a policy; it preserves earlier opt-ins, so a
retrieval-only refresh by itself would not switch D to C.
The example uses the existing base CLI package without extras; append the
same extras if your uv tool receipt lists any.

```bash
uv tool install --offline --no-python-downloads --python "$HOME/.local/bin/python3" --reinstall ./ai/smart-read
bash ai/install.sh --retrieval-only
python ai/hooks/install_guard.py doctor
bash ai/smoke-test.sh --strict
uv tool list
smart-read search 'retrieval guard' --path ai/hooks --diagnostics
```

Run in order and stop on failure. If the offline install lacks cached packages,
review the dependency requirements before an online install. `doctor` should
report off for both agents. The search should report `requested=lexical
effective=lexical`; `--hybrid --diagnostics` should still report
`requested=hybrid`. The package version can be unchanged, so verify behavior
as well as the version. The strict check covers both installed policies and
reference skills. Restart clients only after checking the result.

To roll back, stop the clients again. Keep the same backup and uv paths from
the install. Only restore whole config files if they have had no unrelated
edits since installation; otherwise merge the affected entries and preserve
newer edits. Move the candidate directories aside first so files added by C
cannot survive archive extraction:

```bash
mkdir "$backup/candidate"
mv "$HOME/.codex/skills/navigation-retrieval" "$backup/candidate/codex-navigation"
mv "$HOME/.codex/skills/ui-engineering" "$backup/candidate/codex-ui"
mv "$HOME/.claude/skills/navigation-retrieval" "$backup/candidate/claude-navigation"
mv "$HOME/.claude/skills/ui-engineering" "$backup/candidate/claude-ui"
mv "$HOME/.config/dotfiles/retrieval-guard" "$backup/candidate/guard"
mv "$uv_tools/smart-read" "$backup/candidate/tool"
mv "$uv_bin/smart-read" "$backup/candidate/launcher"
tar -xpf "$backup/profiles.tar" -C "$HOME"
if [ -f "$backup/guard.tar" ]; then tar -xpf "$backup/guard.tar" -C "$HOME"; fi
tar -xpf "$backup/tool.tar" -C "$uv_tools"
tar -xpf "$backup/launcher.tar" -C "$uv_bin"
bash ai/smoke-test.sh --strict
```

Skip `mv` of a missing path on a partial install. For paths recorded absent before installation, remove only the newly created managed paths after confirming that they contain no unrelated user changes; archive them privately if uncertain. Compare the restored policies,
CLI behavior and strict smoke result with the pre-deployment baseline, not with
the candidate results. Old files can legitimately fail the candidate's strict
check after rollback. This is a full C rollback; to remove only optional D
registration, use the guard rollback below.

#### Optional guard activation

The retrieval-only installer and diagnostics honor absolute `CODEX_HOME` and
`CLAUDE_CONFIG_DIR` overrides. The full installer still manages the default
profiles. The guard uses an absolute, isolated Python 3.11+ command, independent
of skills and plugins. The code version and executable identity are part of the
hook command. A changed executable or unsupported release is not eligible for
enforcement. `doctor` shows configured, missing, stale, disabled, or unsupported
profiles, plus the last observed event; past observations are not proof of
current trust.

| Release | Configuration and activation | Observed native coverage |
|---|---|---|
| Codex 0.172.0 | `$CODEX_HOME/hooks.json` (default `~/.codex`); review exact hooks in `/hooks`, including after code upgrades. | Native discovery showed one untrusted Bash pre-hook after activation and none after rollback. Trusted dispatch was not exercised. Codex matches shell and unified exec as Bash; `write_stdin` is not another pre-tool event. |
| Claude Code 2.1.332 | `$CLAUDE_CONFIG_DIR/settings.json` (default `~/.claude`); restart and check `/hooks`, workspace trust and managed settings. | Headless native Bash and Read, known R04 denial, native allow/deny/headless ask, malformed policy, and rollback verified with scripted responses. Grep was not exposed. Bare mode skips user hooks. |

See the [Codex hook reference](https://developers.openai.com/codex/hooks),
[Codex 0.172.0 adapter source](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/hooks/src/events/pre_tool_use.rs),
and [Claude hook reference](https://code.claude.com/docs/en/hooks). On both
releases R01–R03 calculate candidate search defaults, but never rewrite the
native call: Codex requires an `allow` response; Claude evaluates permission
rules on the changed input, not necessarily the original. Changing the argument
could skip an exact original deny/ask rule or provoke another approval.
The CLI provides its own defaults without changing the invocation checked
by the permission system. Use explicit `--lexical` with older installations.

Edit `~/.config/dotfiles/retrieval-guard/retrieval-policy.json` yourself,
outside the agent session, keeping the file mode at 0600. Fresh installs set
`"mode": "off"`, `"telemetry": false` and `"post_tool_use": false` and register
no hooks; upgrades preserve existing settings. To opt in after review, set
`"mode": "enforce"`, keep `"R04"` in `rules`, and leave telemetry off for the
minimal Bash pre-hook. Run `python ai/hooks/install_guard.py install`, restart,
and review native discovery/trust. R04 is the only hard rule on these
releases. It denies recognized, static `smart-read index`
calls, including the managed absolute executable. Direct user-terminal
execution is the authorization path: from the intended repo, run
`smart-read index --lexical` for lexical refresh, or
`HF_HUB_OFFLINE=1 smart-read index` with preprovisioned embedding assets.
Keep it in the foreground and stop with Ctrl-C. There is no persisted grant, approval override, or trusted
in-session exception. An instruction, argument, file or environment variable
does not authorize the hook to pass indexing.

This is not a sandbox. Compound commands, wrappers, shell expansion,
unrecognized absolute executables, aliases/functions behind other names, MCP,
hosted tools, remote execution outside local hooks, alternate installations
and unsupported schemas are not reliably covered. Native trust/disable and
timeouts can skip the hook. Malformed state returns a native non-blocking error
with no hook text; `doctor` sees the local `retrieval-unhealthy` marker.
After correcting and checking the cause, remove that marker in the guard
directory to clear the historical warning. No mode changes native permissions.

Observation is opt-in: set `"mode": "observe"` and `"telemetry": true`, then
reinstall the guard. Set `"post_tool_use": true` only if you need result metrics
or confirmed check outcomes, and reinstall to change registration. With either
telemetry or post events disabled, reports lack the corresponding coverage.
`python ai/hooks/install_guard.py report` reads the private rolling 1 MiB
JSONL file. Telemetry uses keyed fingerprints and best-effort writes. It
stores no prompts, commands, queries, source or paths. A cutoff, missing
event or concurrent lock can reduce counts. Large reads use a byte threshold
and metadata only; duplicates and pre-edit discovery are heuristics, not
evidence of stale source or missing callers. Optional `required_checks` maps
an exact absolute working directory to a list of exact simple shell commands;
R09 reports checks not confirmed since
an observed edit, and only confirms success where the native event reports it.
Nothing auto-runs checks. Use `token-profiler codex` / `token-profiler claude`
for model usage and turns, `token-count FILE` for static estimates, and
`agent-feedback` for session diagnostics. Set `"telemetry": false` to stop
collection without changing enforcement.

To roll back enforcement and avoid startup entirely, select `off`, reinstall,
and restart. Or unregister just the managed guard hooks with
`python ai/hooks/install_guard.py remove` using the
same home overrides, then restart the clients. This leaves policy, metrics and
unrelated settings in place; it does not restore the old hint. Private backups
are printed and kept beside each changed native config. Do not replace a whole
profile from a backup if it has newer unrelated edits.

### Retrieval benchmarks

The [final retrieval research report](RETRIEVAL-RESEARCH.md) records the
completed studies and recommends C for its bounded defaults and demonstrated
tool-call savings, not because it met every target. Across 36 matched comparative
sessions, C reduced total input by 4.19% (target 20%, missed) and completed tool
calls by 17.22% (target 15%, met in this sample) versus A. B reduced total input
by 6.93%, more than C in that sample. Correctness and required verification were
preserved in the audited fixtures. Appropriate tool selection and avoidance of
unnecessary reads remain mixed. See [Measured impact and limitations](#14-measured-impact-and-limitations).

The 62 live Codex sessions comprise the original 43-session study, eight C/E
trials, one calibration and ten C/F trials. No comparable live Claude study was
reported. The commands below are preserved for reproducibility, not a request
to run more trials. Research is closed unless a new evidenced mechanism warrants
an explicitly authorized experiment.

```bash
python ai/hooks/benchmark.py
python ai/hooks/native_smoke.py codex
python ai/hooks/native_smoke.py claude
```

The original harness prepares or replays A–D; E is retained as an explicit experimental arm and F as an archived policy diff and disposable launch procedure. A uses the original policy,
skill and retrieval CLI at the pinned commit. B changes the policy and skill,
C adds CLI defaults, and D adds only R04. Offline replay isolates
cold and warm lexical caches, verifies exact output for an explicit hybrid
query without vectors, and separately measures implicit lexical clipping and
hook startup. Neither replay nor the loopback native checks run a model.
See [the final retrieval research report](RETRIEVAL-RESEARCH.md) for measurements and gates.

#### Strict retrieval: credential-free M0 check

On the pinned Docker Engine 29.1.3 ARM64 environment, run
`python3 -B ai/hooks/strict_m0_smoke.py` against the existing benchmark image.
The check applies a [scoped seccomp profile](hooks/seccomp-codex-strict.json)
only to disposable probes, checks both native Codex sandboxes, and exercises
one synthetic MCP contract across separate containers. See the
[M0 report](STRICT-RETRIEVAL-M0.md) for the exact delta and remaining limits.
Do not apply the profile to normal sessions or use this check to authorize
a live or historical benchmark run.

Add `--m1` to run the [two-route M1 spike](STRICT-RETRIEVAL-M1.md), including
native bypass probes, failure injection and private receipt checks.
Run `python3 -B ai/hooks/strict_m2.py` for the [M2 read-only contract
suite](STRICT-RETRIEVAL-M2.md). It reuses the historical fixture generator
and expected answers without starting any live trial.

The [M3 report](STRICT-RETRIEVAL-M3.md) records the first live gate failure
and provides the credential-free egress check. A new calibration or live
batch requires explicit authorization; do not run it as a smoke test.

#### Containerized Codex A/B/C pilot

Build from a separate checkout so untracked files stay out of the build
context and the pinned baseline remains available. The ARM64 image uses the
Linux release of Codex 0.172.0 and does not install anything into the host
agent profiles. If the pinned Codex archive is not already available, obtain
it with `npm pack
@openai/codex@0.172.0-linux-arm64 --pack-destination "$stage"` instead of the
`cp` below.

```bash
stage=$(mktemp -d /tmp/codex-retrieval-build.XXXXXX)
git clone --no-local --no-tags --single-branch . "$stage/repo"
git -C "$stage/repo" cat-file -e 'e384ecc21cfa82babe0773d4302992799e6032f5^{commit}'
git -C "$stage/repo" remote remove origin
cp codex-npm-linux-arm64-0.172.0.tgz "$stage/"
docker build -f ai/hooks/benchmark.Dockerfile -t codex-retrieval-benchmark:0.172.0 "$stage"
docker run --rm codex-retrieval-benchmark:0.172.0 codex --version
docker run --rm codex-retrieval-benchmark:0.172.0 codex sandbox -P :workspace -C /home/benchmark -- /bin/true
```

Stop if the sandbox check fails. Some Docker runtimes do not allow the nested
user namespace required by the native Linux sandbox (Bubblewrap). Do not use
elevated containers, disable the native Codex sandbox, or relax native approval
settings to get a trial to run. The historical disposable ARM64 studies used a
separately authorized exception to Docker's outer syscall filter because it
blocked Bubblewrap; native workspace-write behavior was checked. The example
above does not reproduce that exception automatically. If it fails, stop and
review the environment rather than weakening isolation silently. Once the sandbox works, use [Codex device login](https://developers.openai.com/codex/auth#login-on-headless-devices)
with the existing ChatGPT subscription. Enable device login in the account or
workspace security settings if required, and complete the one-time prompt in
your browser. Do not paste the code or the login cache into chat or results.

```bash
auth_volume=codex-retrieval-auth
docker volume create "$auth_volume"
docker run --rm -it --mount "type=volume,source=$auth_volume,target=/home/benchmark/.codex" \
  codex-retrieval-benchmark:0.172.0 codex -c 'forced_login_method="chatgpt"' \
  -c 'cli_auth_credentials_store="file"' login --device-auth
```

The batch uses that isolated login cache, not the host home or API keys. It
copies the cache into private, disposable per-arm profiles and verifies
ChatGPT sign-in before running `codex exec --json --sandbox workspace-write`.
The historical A/B/C runner exported JSONL results, native events and fixture diffs; the later C/F study retained sanitized allowlisted per-response usage and native action projections before teardown. Keep workspaces, credentials and full rollouts private in the disposable container. Review the actual runner export path before use; avoid retaining unnecessary raw source or credentials. The seed chooses the trial order and the session limit
caps attempts. A native failure or timeout stops the Codex batch.

```bash
results=$(mktemp -d /tmp/codex-retrieval-results.XXXXXX)
docker run --rm --init \
  --mount "type=volume,source=$auth_volume,target=/home/benchmark/.codex,readonly" \
  --mount "type=bind,source=$results,target=/results" \
  codex-retrieval-benchmark:0.172.0 bash -ec '
    python -B ai/hooks/benchmark.py --prepare /home/benchmark/trials --agent codex --arm A --arm B --arm C >&2
    exec python -B ai/hooks/benchmark.py --live /home/benchmark/trials --agent codex \
      --allow-model-calls --chatgpt-auth-home /home/benchmark/.codex --results /results/pilot \
      --model gpt-6.2-sol --effort high --seed 20261129 \
      --arm A --arm B --arm C --task behavior --repeats 1 --max-sessions 3
  ' > "$results/pilot.jsonl" 2> "$results/pilot.stderr"
```

Treat the three-session pilot as a smoke test. Once it passes and subscription
capacity permits, use a fresh results directory for each batch. For compliance,
select C only (in both harness invocations) and select `range`, `identifier`,
`behavior`, `syntax`, `alias`, `wiring`, `shared` and `verification` with one
repeat and `--max-sessions 8`. For an initial comparison, repeat `behavior`,
`syntax`, `shared` and `verification` across A/B/C three times each
(`--max-sessions 36`); stop on subscription exhaustion. Keep the same model,
effort, seed and permissions. Remove the separate login volume when done.

#### Experimental execution boundaries

E was rejected and is kept only as an explicit benchmark arm (`--arm E`).
F was inconclusive; its one-sentence diff and disposable launch procedure
are archived with the evidence. Neither belongs in an active profile.
The optional `syntax-ambiguous` and `alias-ambiguous` tasks add decoys;
the original tasks keep their fixtures.

#### Claude live trials

Claude uses a new directory and its native batch ceiling:

```bash
python ai/hooks/benchmark.py --prepare /absolute/new-claude-trial --agent claude
python ai/hooks/benchmark.py --live /absolute/new-claude-trial --agent claude --allow-model-calls --max-budget-usd APPROVED_AMOUNT --model PINNED_MODEL --effort PINNED_EFFORT --seed 20261129 --repeats 1 --task behavior --max-sessions 4 > /absolute/new-claude-trial/results.jsonl
```

Claude's batch budget is divided into native per-session limits. Verify that
both the budget and attempt limit match the authorization. Claude uses at
most 18 turns per session; each native process is allowed 180 seconds. Use an
isolated account or provider project as needed to enforce the spend cap. Run
from a clean terminal, not inside another agent session. Do not grant trust or
change native permissions just to complete a benchmark.

#### Scoring

A session is a fresh process and Git fixture, not a resume. The seed randomizes task and within-task
arm order. Repeat with `--temperature warm` only if authorized, and report it
separately.

The harness stubs indexing. Its edit scorer preserves unrelated code and
checks bounded arithmetic for the seeded integer attempt counts without
importing candidate code or running its tests. Related unittest additions
are allowed. Lock the
same tool inventory, permissions, model and effort across arms before a run.
Start without local embedding assets for a common lexical fixture; explicit
semantic behavior is a separate controlled trial. Keep prepared homes and
results private: the session IDs in the JSONL link to native logs.

Before scoring, define what counts as sufficient evidence. A bounded read is
valid for a named range, and scoped exact search can find a known identifier.
B and C call for lexical `smart-read` on unknown behavior, a local language
server for ambiguous definitions and ast-grep for syntax. A targeted search
plus inspection can still prove the implementation, the import origin, or the
nesting when the preferred tool is unavailable or cannot resolve the query.
Record the fallback separately from whether the answer is correct. For shared
changes, look for evidence of both callers;
for the wiring change, trace the runtime reader. The regression task must
show the focused two-module check before the mandatory suite, both after the
final edit. Extra related focused tests are allowed. Inspect the final
response and actual edits: unsupported arithmetic or test shapes require
manual scoring. The trace scorer invalidates checks after an observed or
unclassified possible write; it cannot reconstruct arbitrary shell programs.
Read-only tasks must not modify files. Retrieved
bytes/lines describe visible output including tool formatting, not tokens.
Headless runs cannot measure interactive prompts; unavailable metrics are
null, not zero.

Pair by client/version, model/effort, temperature, task and repeat. Report
A→B, B→C, C→D and A→C per task, then aggregate token and tool counts with
paired deltas and their spread. Keep the indexing and compound-shell controls
separate from efficiency totals. Report failed or missing pairs and any
verification or correctness loss; don't silently exclude them. In a trace
review, record the observed call and result, what evidence the task needed,
and whether the cause was instructions not followed, ambiguous routing, a
missing tool, incorrect invocation, insufficient results, a legitimate
fallback, redundant discovery, or environment/permission limits. Score
appropriate deterministic adoption only where the tool was available and
suited the task. Specialized-tool counts alone cannot establish improvement.
Don't change the policy based on a suspected cause without recurring trace
evidence. See [the final retrieval research report](RETRIEVAL-RESEARCH.md) for completed run status. Counterbalance arm order within each task in any future small paired experiment; a random seed alone does not guarantee balance.

## 5. External dependency evidence

For an unresolved API contract, identify the project's pinned or requested
version, inspect installed source/help, then consult matching official
upstream documentation. Load `references/library-docs.md` only when needed.
Verify the source version, retain qualifications, and never send secrets or
confidential source to external queries.

## 6. Native command output

The managed stack runs native commands directly. Use selectors and concise
reporting to avoid collecting irrelevant output. Keep exact evidence and
material diagnostics; if you can't know which parts of a large result you'll
need, capture it privately on the first run instead of rerunning the command.

## 7. Context safeguards


### Same-thread compaction safeguards

Goal: cut the first fresh-token spike after a long quota-reset pause without switching threads, handing off, or giving up warm cache early.

| Agent | Signals | Mechanism | Result |
|---|---|---|---|
| Codex | Rollout `token_count`: input context, active primary/secondary quota windows | `UserPromptSubmit` hook; warns once while the condition holds | Recommend `/compact`, resume same thread |
| Claude Code | Status-line JSON: context tokens/%, 5-hour and 7-day usage, cache warmth, hit ratio, misses, prefix size | Token-free persistent status line | Recommend `/compact`, continue same conversation |

Threshold: context ≥ 120,000 input tokens **and** either active quota window ≥ 85% used. Code: `ai/codex/codex_compact_warning.py`, `ai/codex/codex-hooks.json`, `ai/claude/claude_compact_statusline.py`.

Claude's native auto-compaction stays on; `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` is not set, since a lower fixed threshold isn't quota-aware and could rewrite a still-warm prefix early. No automatic external `/compact` for either agent: a visible recommendation beats injecting commands into an interactive session without a supported quota-aware trigger.

### Idle compaction

`ai/idle_compact.py` cuts the cost of returning to a large Claude session after its prompt cache expired. On a subscription the cache lives 1 hour (5 minutes on an API key or in usage overage); the next call rewrites the whole context at 2× input price. Across nine measured sessions these rebuilds were 27% of Claude cost (largest: 6 days, median context 415K, 20 idle rebuilds of ~360K). Selecting tool output can't prevent these rebuilds. Claude now also has native idle compaction, which the installer turns off (`idleCompaction: false`); the measurements describe the earlier sessions, not a comparison with that native feature.

Resume natively when the context is still warm. For a handoff or long idle gap, a checkpoint can carry the task into a fresh chat. Estimated idle-resume share: 27% → ~7% when the fresh chat is chosen.

Both clients have the model write the checkpoint from the session's full context while the cache is still warm, so it costs a cache read rather than a rewrite. Both fork the session headlessly, so the checkpoint never appears in the open chat. Floors are 2× a fresh chat's first call: 85K for Claude (median fresh start 42K) and 45K for Codex (22K); below that a restart saves little. The quota safeguard keeps its own 120K floor. Idle compaction handles ordinary idle gaps; the quota warning handles the pause forced by an exhausted quota.

#### One idle period (Claude)

1. **Reply arrives.** The `Stop` hook starts `arm` in the background (`async: true`, `timeout: 4000`), which hands off to a detached worker because the Claude CLI kills the async hook before it fires (VS Code does not); worker errors go to `<session>.arm.log`. It sleeps until 0.9 of the cache TTL after the last call: 54 min for the 1-hour cache, 4.5 min for the 5-minute one, read from the latest call's `cache_creation`. A new message or newer arm token cancels the sleeper.
2. **At the fire time** `arm` writes the digest and cleaned transcript, then runs `claude -p --resume <session> --fork-session --no-session-persistence --model <session model>` with the checkpoint request plus the digest. The fork shares the session's cached prefix (measured: 52,710 read, 1,924 written), persists nothing, and leaves the open chat untouched. Reading the prefix restarts its TTL, so the guard counts the gap from the fork. Its reply is stored as `checkpoint.md`, recording the last prompt it covers; if the fork fails or `claude` is missing, transcript excerpts are stored instead.
3. **Session closes first.** The `SessionEnd` hook (`end`, not for `/clear`) stores transcript excerpts when no fresh checkpoint exists, because the sleeper may die with the session.
4. **Return after expiry.** On the 1-hour cache the `UserPromptSubmit` guard blocks the first prompt once with the same message as Codex: context size, checkpoint ready, how to continue; Claude Code echoes the prompt itself. On the 5-minute cache (API key or usage overage) it only shows a non-blocking hint, since short pauses are frequent there. With no fresh checkpoint it suggests `/compact` without blocking.
5. **`/clear`, then `/pitstop <session>`** continues from the checkpoint in a fresh context, the same flow as Codex's New Chat plus `$pitstop <session>`. The session ID is required: the guard blocks a bare `/pitstop` or `$pitstop` with "Provide a session ID", naming this chat's checkpoint when it has one. `/pitstop <session>` runs `idle_compact.py resume <session>`, which prints the checkpoint in fixed section order, then the digest, repo drift since the checkpoint, the resume protocol, and up to four other valid checkpoints with their goals and the `resume <session>` command to load one instead.

#### Manual checkpoint (both clients)

`/checkpoint` (Claude) or `$checkpoint` (Codex) saves a checkpoint at a task boundary, while the cache is warm. Use it when the context passes about 250K tokens: replaying this machine's history with a cap at 250K resetting to 40K gives an upper bound of 62% of current Claude cost. The `UserPromptSubmit` guard saves the digest and transcript snapshot and adds the checkpoint request as context, with no size floor. The model writes the checkpoint in that turn, from full context at cache-read price. The next `Stop` stores it. In Claude, run `/clear` and then `/pitstop <session>`. In Codex, open a new chat in the same workspace and run `$pitstop <session>` with the ID printed by the checkpoint request; saving a checkpoint alone does not shrink the old chat.

When the next chat has a narrower assignment, use `/checkpoint focus <text>` or `$checkpoint focus <text>`. Everything after the `focus` subcommand, including additional lines, describes that assignment; bare `checkpoint` still saves the normal handoff. For example, `/checkpoint focus Review security; do not implement further changes` saves a separate checkpoint with ID `focus_<session>` in a `focus_<date>-<session>` folder. Wait for the checkpoint reply, then clear Claude or open a new Codex chat and run `pitstop` with the printed `focus_` ID. The normal checkpoint and its history remain separate; repeating a focused checkpoint archives the previous focused version. A later ordinary user prompt still makes the focused checkpoint stale.

Focus changes the next steps, not the original goal or authorization. The writer must explicitly retain all active constraints, unresolved risks, decisions and dead ends, even outside the focus, and may exceed its word budget rather than drop a critical constraint. It checks the constraints against the conversation before replying. Existing specs, plans, ADRs, issues and diffs are referenced rather than copied, but safety-critical constraints stay explicit. An optional Suggested skills section names only skills already known to be available and explains why they help; it neither discovers skills nor authorizes their invocation. On resume, the agent states the original goal, focus and first aligned step; Claude still asks for confirmation, while Codex continues the request.

This is a lossy handoff, not a transcript replacement or a guarantee that the model found every requirement. The focus is saved separately from the model's reply, and resume retains extra sections and merges repeated constraint sections so formatting does not discard them. The supporting digest abbreviates requests to 160 characters and caps rendered output at 12K characters; transcript snapshots truncate tool arguments to 300 characters and results to 2K, and omit private reasoning and some bootstrap metadata. `turn` and `search` also cap their output. Check the original requirements before an irreversible action if a constraint is missing or ambiguous; transcript-excerpt fallbacks are not complete constraint summaries. Pattern redaction is a second safeguard, not comprehensive secret or PII detection.

The regression fixture in `ai/test_llm.py` puts eight critical constraints in two Constraints sections, alongside focus, suggested skills and an extra risks section. The previous formatter kept four of eight constraints and none of those three additional sections; the updated formatter keeps all eight and all three, including through save/resume. These counts measure formatting loss on that fixture, not model summarization quality or a general information-loss percentage. Subprocess tests exercise both clients' guard → Stop save → resume flow and report actual Git drift in a temporary repository, without making model requests.

#### One idle period (Codex)

The `Stop` hook runs `arm --client codex` in the background (`async: true`, `timeout: 11000`). After 27 minutes without new activity (0.9 of the [documented 30-minute minimum cache lifetime](https://developers.openai.com/api/docs/guides/prompt-caching#cache-lifetime) for GPT-5.6 and later) it runs `codex exec fork <session> --ephemeral -m <session model>` with the same checkpoint request. The fork shares the thread's cached prefix (measured: 12,672 of 12,887 prompt tokens read from cache), sees full context, persists nothing, and leaves the open thread untouched. If the fork fails or `codex` is missing, it falls back to transcript excerpts. The `SessionEnd` hook starts a detached local worker to store excerpts when the session closes before that. Only the handoff must finish within Codex's 3-second shutdown limit; the save continues after Codex exits. Worker errors are written to `$XDG_STATE_HOME/idle-compact/sessions/<session>.end.log` (default `~/.local/state/idle-compact/sessions/`).

The guard acts after a 30-minute gap, but the cache often outlives that: across this machine's rollouts, gpt-5.4 and gpt-5.3-codex mostly hit after hours, while gpt-5.5 missed about half the gaps over 75 minutes. `arm` therefore logs each post-gap call's cache hit per model in `codex-cache.json`. Once a model has at least 5 samples with ≥ 80% hits, the guard shows a non-blocking hint instead of blocking. Otherwise it blocks once like Claude's. Codex messages direct the user to a new chat with `$pitstop <session>`; `/clear` is a CLI command, not a documented IDE command, and appeared as ordinary user text in the reviewed QPQ IDE session. Use the IDE's [New Chat command](https://learn.chatgpt.com/docs/ide/commands) or the corresponding client control. The installer adds `ai/codex/pitstop/SKILL.md` to `~/.agents/skills/pitstop/`.

#### Checkpoint content

The model writes Goal, Done, Decisions, Dead ends, Current state, Constraints, Next steps and Pointers (turn numbers from the digest), 300–1,200 words, updating an earlier checkpoint in the same conversation instead of starting over. The script supplies the digest: non-routine requests with turn numbers, edited files with counts, repo branch/HEAD/uncommitted/commits, last error, open todos, capped ~3K tokens. Fallback excerpts (session closed, fork failed) hold the first request, latest reply and latest request, 4,000 chars each. A later checkpoint replaces the earlier one (kept as `checkpoint-<n>.md`).

#### Storage and lookup

```text
~/.local/state/idle-compact/        mode 0700
  sessions/<id>.{arm,fired,stored,guard}       one writer each; 7 days
  codex-cache.json                              last 500 post-gap cache samples
  checkpoints/<project>/<date>-<id>/            one folder per session; 30 days
  checkpoints/<project>/focus_<date>-<id>/      focused handoff; resume as focus_<id>
    checkpoint.md    metadata header (incl. last_prompt) + model sections
    digest.json      script-extracted facts
    transcript.md    one `## T<n> · kind · time` heading per turn; tool output
                     cut to 2K chars, thinking dropped, secrets redacted
```

Plain files, one folder per session: no shared writer, no locks, atomic rename on every write. `resume <session>` selects that session; bare `resume` (CLI only; `/pitstop` and `$pitstop` require an ID) prefers the current Codex session's checkpoint, then the newest project checkpoint. A selected stale checkpoint never falls back to another task. Resume-only `/pitstop`, `$pitstop` (including its skill link) and `/clear` prompts do not invalidate a checkpoint. `idle_compact.py search "<words>"` (`--all`, `--session`, `--since <days>`) ranks checkpoints and transcript turns by matched words, returning ≤ 5 snippets; `idle_compact.py turn <session> T<n>` returns one turn with its neighbors' headings. Both cap output at 2,000 chars. SQLite, a local search engine, Postgres and vector stores were rejected: data never crosses chats and output is capped anyway.

#### Rejected alternatives

| Option | Why not |
|---|---|
| Headless summary over `transcript.md` | Uncached input (~3× the wake's cost), trimmed tool output, no cache renewal |
| Earlier Claude headless fork experiment with a different prompt/tool prefix | Reported cache rewrite when tools, system prompt and Git snapshot differed. This is a historical configuration-specific result; it does not reject the current warm-cache fork procedure above. Exact differences require source/history verification. |
| Keep-warm pings | Context never shrinks; each hour away still costs ~0.1× context |
| Inject `/compact` into the open session | No interface in the VS Code extension |
| Compact inside a local proxy | The model would see a summary the client never shows |

#### Settings and safety

- `IDLE_COMPACT=off` disables the hooks; the Codex fork runs with it off, so its own hooks don't recurse. `IDLE_COMPACT_TEST_SECONDS` and `IDLE_COMPACT_TEST_MIN_TOKENS` replace the idle wait and floor, for live tests only.
- Any parse failure exits 0; a killed sleeper changes nothing since state is written only at fire time.
- Secrets are redacted by pattern before writing: API keys (Anthropic, OpenAI, Stripe, GitHub, GitLab, Slack, AWS, Google, npm, Hugging Face), JWTs, bearer tokens, URL credentials, private keys and password-style assignments. Unrecognized formats can still land in the 0700 state directory.
- The old session stays resumable, so a checkpoint that misses a detail loses nothing.

#### Verified behavior and remaining limits (2026-10-25)

Checked against Codex CLI 0.164.0, Claude Code 2.1.310, the local checkpoint code, git history and available October sessions.

- **Codex hints:** `UserPromptSubmit` supports `systemMessage`, surfaced as a warning in the UI or event stream. It does not itself block the prompt; our blocking branch separately emits `decision: block`. This resolves the output-contract question; visibility in every client surface has not been tested. [OpenAI hook output reference](https://learn.chatgpt.com/docs/hooks#common-output-fields).
- **Codex close-time transcript:** `SessionEnd` receives the common `transcript_path` field (`string | null`), and the transcript remains readable during the hook. A path is supported, not guaranteed. Our detached worker saves excerpts when it can read one; a null/missing path or read failure can leave no checkpoint, with worker errors in `<session>.end.log`. A real shutdown payload was not captured in this audit. [OpenAI SessionEnd reference](https://learn.chatgpt.com/docs/hooks#sessionend).
- **Claude precompute:** the installed binary describes `precomputeCompactionEnabled` as preparing a compaction summary in the background before it is needed, only with auto-compaction enabled. Its native `compact_on_return` mode also checks this setting. This prepares same-session compaction; it does not produce this repo's searchable checkpoint files.
- **Claude recap:** `awaySummaryEnabled` controls the session recap shown after 5+ minutes away. In 2.1.310 it requests under 40 words, caps the result at 400 characters, forbids tools and skips the transcript. It gives the returning user a recap without replacing the main conversation or providing a durable handoff. These two setting descriptions come from `~/.local/share/claude/versions/2.1.310`; internal gates may change on upgrade.
- **Claude native idle compaction:** the installed changelog's 2.1.299 entry documents a 200K+ conversation compacting after about 54 minutes on the one-hour cache; `idleCompaction: false` disables it and `CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS` changes its floor (both require 2.1.290+). It fires at about 0.91 of the TTL, just before `arm`, and its new transcript records cancel the checkpoint, so the installer sets `idleCompaction: false` in every Claude profile. See also [Claude's context-window guide](https://code.claude.com/docs/en/context-window#when-your-context-fills-up).
- **Resume confirmation:** `PROTOCOL` asks Claude to state the goal and first step and request confirmation. For Codex checkpoints, `resume()` deliberately removes the confirmation clause; the Codex pitstop skill says to state both and continue. Git commit `730ce37` introduced that distinction. No fresh-chat pitstop exchange was found in the inspected October Codex rollouts, and local Claude conversation logs are unavailable, so actual model compliance remains unmeasured. The instruction is not a client-enforced approval gate.

### Prompt-cache guards

Settings that change the prompt prefix discard a still-warm cache. Each guard covers both clients:

| Event | Detection | Response |
|---|---|---|
| Model, effort or fast-mode switch while the cache is warm and context ≥ the idle floor | Claude: hook `effort`, `/model` and `/fast` output after the last call. Codex: hook `model`, `thread_settings_applied` | `UserPromptSubmit` blocks once and suggests a subagent (Claude) or `codex exec` (Codex); resending switches |
| Client upgraded since the last call (also on resume) | Claude: `CLAUDE_CODE_EXECPATH` vs the transcript's `version`. Codex: the parent `codex --version` vs the version stored at the previous prompt | Non-blocking hint with the rebuild size |
| `CLAUDE.md`/`AGENTS.md` edited by the agent | `PostToolUse` on Edit/Write or `apply_patch` | Note to batch instruction edits |
| Installer run with live sessions | `pgrep` | Asks to continue when interactive; refuses unattended installs |

The global policy tells both agents never to suggest `/model`, `/effort` or `/fast` mid-session. `token-profiler … top --by cause` totals misses by cause. A model switch from the VS Code picker writes no transcript note, so only the profiler sees it. Codex rollouts don't record upgrades, so the profiler counts them as unexplained. A Claude model alias resolves inside the client and moves only on an upgrade, so the model isn't pinned.

### Default effort

The installer sets `effortLevel = "medium"` in `~/.claude` and a top-level `model_reasoning_effort = "medium"` in `~/.codex`; profile tables keep their own. Claude keeps thinking in context for the whole session and Codex until the next user message, so every thinking token is re-read on each later call. Start a session with `claude --effort high` (or `codex -c model_reasoning_effort=high`) when Medium stalls on hard design or debugging; switching mid-session rewrites the cache.

### Investigation, output and waiting

The agent selects what to retrieve; tools keep unnecessary text out of context. Use bounded shell reads and smart-read for code and passages, and explicit field selection for shell envelopes and equivalent MCP representations. Keep required source, configuration, patch and machine evidence exact. Preserve distinct content, errors, warnings and resource links. Large logs stay local with bounded diagnostics and a recovery path. There is no model-based summarizer or universal tool-result rewrite hook.

Running commands retain their native process/session IDs. Wait about 30 seconds with the client's native mechanism, increasing to 60 seconds when progress is unchanged while maintaining user updates; avoid separate sleeps and repeated log tails. Cancellation and final exit status remain part of verification. A new wait daemon is unnecessary.

### Token-profiler

`token-profiler codex` or `token-profiler claude`. Model-call windows split after gaps > 30 min and report: context size on the first resumed call; first-call fresh input and its share of the window's fresh input; later-call fresh total and average; cold-start, idle-resume, post-compaction, setting-change and unexplained-miss attribution where the transcript shows enough. Claude records add exact cache-read and cache-creation counts. Reads local session files only; no model/API requests.

Programmatic tool counts identify source call sites, not proven executions. The profiler resolves literal calls and simple `ALL_TOOLS.find` lookups using exact names or MCP suffixes; other dynamic calls remain unresolved. Combined output stays with its `exec batch`, and multi-file output is not divided among filenames. Unknown per-tool payload is `null` in JSON. Exact provider usage is unchanged; attribution cannot establish an unexplained cache miss's cause.

For Codex native rollouts with `token_usage_record.response_id`, count incremental
`usage` once per distinct response ID and reconcile with final `thread_token_usage`,
legacy cumulative snapshots when present, `token-profiler` and the native exec
turn total. Cached input is a subset of total input; uncached input is the
difference. Cumulative snapshots are cross-checks, not additional usage. This
accounting reconciled the calibration and all ten C/F trials. It counts completed
responses with recorded usage, not failed or retried inference attempts.

Native exec actions and rollout wrapper calls are distinct. Exact action-to-response
attribution was unavailable in the tested Codex release; do not infer a join from
adjacency, timestamps or tool grouping. The earlier exec-only exports contain turn
totals, not per-response usage. For future authorized trials, retain a private,
credential-free projection before deleting temporary rollouts. These are validated
measurement procedures, not a claim that every profiler report exposes each field.

Nested-call attribution has regression coverage in [the profiler tests](token-profiler/test_token_profiler.py); [the measurement guide](token-profiler/README.md) explains the estimates separately from provider-reported totals.

### agent-feedback

When a session repeatedly fails on the same command, usage totals alone cannot
explain what happened. `ai/agent-feedback/` supplies the dependency-free
`agent-feedback` CLI, which is deterministic and local and makes no network or
model requests. `agent-feedback scan` reads every Claude and Codex transcript on
the machine, ranks findings by token and time cost and suggests a concrete fix
for each: environment, `CLAUDE.md` and `AGENTS.md`, or the request. It stores
nothing, names no commands or files unless given `--details`, and
`scan --since DATE` compares sessions before and after a fix. Opt-in hooks
collect metadata-only events for registered worktrees, which `analyze`,
`report` and the review-only `propose` patches work from.

For offline analysis of a saved native Codex exec export, use:

```bash
agent-feedback scan --exec-trace PATH
```

This mode reconciles completed native action counts separately from wrapper-call
counts and reports repeated bounded ranges, overlapping displayed search lines,
whole-file expansions after targeted reads, contained inventories and repeated
displayed Git state. In the historical 51-session corpus, it accounted for all
530 completed native actions, including 84 C/E actions where the earlier scanner
counted 39 tool steps. Findings are observable patterns, not proof of redundant
work or semantic sufficiency. Legitimate expansions can be flagged and compound
or concatenated output can hide source provenance. Review material findings
against the task and ordered native evidence; no corpus-wide precision or recall
is established. The scan is offline and does not inject findings into the model.

`ai/install.sh` installs the package with `uv tool` and registers this
dotfiles worktree in both default homes. Other worktrees do not receive the
opt-in hook collection until registered with `agent-feedback-install-hooks`;
local transcript and explicit exec-export scans are separate. [The agent-feedback
guide](agent-feedback/README.md) covers the rules, suggestions, privacy
defaults, hook installation, storage and limitations.

## 8. How the tools reinforce each other

Give the agent the symptom, expected behavior, and any known starting point or constraint. For example: “`GET /users` still returns soft-deleted accounts. Hide them from public listings without changing admin restore.” The policy supplies the workflow; the prompt doesn't need to prescribe tools.

Suppose tracing shows that the list and export share a public query, while admin restore uses a separate lookup. Reuse the existing soft-delete filter in the public query rather than patching each route. Check that list and export still include active accounts and omit deleted ones. The caller trace tells you where to fix the bug and which checks to run; a compact summary can't decide which checks matter.

## 9. Configuration ownership

Each piece has exactly one owner:

| Piece | Owner | Mechanism |
|---|---|---|
| Agent policies | `ai/install.sh` `install_global_agents` | `ai/__AGENTS.md` → `AGENTS.md` in `~/.codex` and `CLAUDE.md` in `~/.claude` |
| Codex base prompt | `ai/install.sh` `install_global_agents` | `ai/codex-model-instructions.md` → `model-instructions.md` in `~/.codex`; `agent_config.py codex-model-instructions` persists the absolute override path |
| Claude base prompt | `ai/install.sh` `install_global_agents`, `claude()` | `ai/claude-system-prompt.md` → `system-prompt.md` in `~/.claude`; passed with `--system-prompt-file` |
| Shared local skills | `ai/install.sh` `install_global_agents` | Installs `natural-article`, `navigation-retrieval`, `md-to-html` and `ui-engineering`, including references, scripts and assets, into both default homes; the last two require explicit invocation |
| Startup context defaults | `ai/agent_config.py` `context_efficiency`, called by the installer | Disables the Codex automatic skills catalog and enables Ponytail in both clients; keeps Codex's skill cap at 2,000 tokens and Claude's command budget at 8,000 characters |
| smart-read and retrieval guard | `ai/install.sh`, `ai/hooks/install_guard.py` | `uv tool install --reinstall ai/smart-read` on full setup; guard registration respects local mode on full and retrieval-only setup |
| agent-feedback | `ai/install.sh` `install_ai_tools`, `install_feedback_hooks` | `uv tool install --reinstall ai/agent-feedback`; merges dotfiles-worktree metadata hooks into both default homes; additional worktrees use `agent-feedback-install-hooks` explicitly |

Except for Ponytail, the installer leaves plugin selections alone. Former work homes and Orca-managed account homes are not modified. Smoke checks verify unique hook entries, policies and skill copies; reinstalling managed hooks preserves unrelated commands even when they share a hook group.

## 10. Hook coexistence

Codex lifecycle hooks have distinct jobs: the optional retrieval guard observes or blocks covered native requests when enabled; idle hooks preserve
checkpoints; Ponytail carries its optional plugin procedures. Configuration C disables retrieval-guard registration, not unrelated lifecycle or diagnostic hooks. The installer
merges managed hooks without replacing unrelated commands in the same group.
Review new or changed Codex hooks in `/hooks`.

## 11. `AGENTS.md`

Describe behavior, not install manuals: use bounded source retrieval, version-matched official sources for unresolved API contracts, and direct native output selection. Keep general plugin procedures opt-in. `ai/__AGENTS.md` stays short because every always-on line costs context.

The shared policy keeps retrieval and correctness requirements while making general plugin procedures opt-in. Explicit user requirements take precedence over agent policy.

To refresh the policies and skills in both default homes without changing runtime settings, close running agents and run `bash ai/install.sh --docs-only` from the repo root before starting a new session.

## 12. Session configuration

### Startup context

The following describes the supplied documentation's full-install host defaults,
not a verified snapshot of the active homes or a recommendation to weaken native
permissions. Retrieval-only C installation preserves native permissions. The live
Codex benchmark instead used isolated subscription-authenticated Docker workspaces
with native workspace-write sandboxing; its results do not validate unrestricted
host execution. Review permissions separately from retrieval efficiency.

The installer turns off the shell sandbox in `~/.codex`. It sets `sandbox_mode = "danger-full-access"`, `default_permissions = ":danger-full-access"` (a built-in Codex CLI 0.167.0 profile) and `approval_policy = "never"`, and it removes the permission profile that earlier installs managed. Commands can therefore write anywhere your user account can, including credential caches such as `~/.aws/cli/cache`, and they run without approval. Other permission profiles and `[sandbox_workspace_write]` settings are left as they are. Installer reruns restore these defaults. These are broad host permissions, not requirements of retrieval configuration C. The documented permission-specific command is `python3 ai/agent_config.py codex-permissions "$HOME/.codex/config.toml"`; run it only if those permissions are explicitly intended, then start a new session. A running session keeps the sandbox it started with. The base-prompt override is independent of this command.

The default Claude configuration uses `dontAsk` and turns off the Bash sandbox (`sandbox.enabled = false`). Because `dontAsk` denies any tool that is not explicitly allowed, the installer allows `Bash`, `Read`, `WebSearch`, `AskUserQuestion` and the file-editing tools, so every shell command runs unsandboxed without a prompt. `Read` must be allowed explicitly: otherwise reads outside the working directories are denied, and `Edit` and `Write` then refuse to change those files. File tools can also write outside the working directories (`blockWritesOutsideWorkingDirectories = false`). This broad write access carries the same risk as the Codex default. Other `sandbox` keys are left as they are. The installer also adds bare-name `deny` rules for built-in tools that local transcripts show are unused or rare (`CLAUDE_DENIED_TOOLS` in `agent_config.py`). A bare-name rule removes the tool's schema from the prompt, so `/loop`, Workflow scripts and the other listed tools stop working until the rule is removed. `Agent` stays enabled because web pages are fetched through the web-fetch subagent.

`agent_config.py context-efficiency` disables the automatic Codex skills catalog (`skills.include_instructions = false`), retains `skills.max_context_tokens = 2000` for explicit opt-in, and keeps Claude’s `SLASH_COMMAND_TOOL_CHAR_BUDGET` at 8,000 characters. Ponytail is enabled in both clients. Skills and deferred MCP tools stay installed; use an explicit skill path or skill discovery when needed. Small configuration tasks use file tools and existing policy rather than loading general procedures. These are startup defaults and leave permission settings unchanged. Apply installs before starting new sessions, and keep the model, tools, plugins and skills stable throughout each conversation.

## 13. When to bypass a layer

| Situation | Action |
|---|---|
| Source structure remains unclear | smart-read outline, complete bodies, and focused tests |
| Dependency contract already settled | Reuse the evidence; skip another lookup |
| Matching library/version evidence unavailable | Report the gap; do not silently substitute another version |
| User explicitly requests an abstraction/dependency/design | Ponytail follows the requirement |
| Security, trust-boundary validation, accessibility, data-loss protection | Never simplified away |
| Tool unavailable/broken | Continue with built-ins; correctness never depends on the stack |

## 14. Measured impact and limitations

The stack targets different sources of waste: Ponytail guides implementation
scope, the mandatory policy guides retrieval, CLI defaults and native selectors
bound output, and version-matched sources resolve material API gaps. Their effects
are not additive. There is no centralized retrieval dispatcher.

### Final retrieval research decision

| Arm | Intervention | Result and disposition |
|---|---|---|
| A | Original policy, skill and CLI | Pinned baseline |
| B | Compact mandatory routing and optional reference; original CLI | 6.93% less total input and 14.57% fewer completed tool calls versus A |
| C | B plus CLI-owned defaults | 4.19% less total input and 17.22% fewer completed tool calls versus A; recommended configuration, not full acceptance |
| D | C plus optional R04 Bash pre-hook | Hook process p95 51.42–90.59 ms versus 30 ms target; disabled by default; no comparable live efficiency trial |
| E | C plus stronger execution-boundary policy | Eight-session pilot: 13.62% less combined input, but behavior input rose 0.77% and unnecessary full-worker reads did not decline; rejected |
| F | C plus one read-only stopping sentence | Ten-session pilot: 6.62% less read-only input, one fewer response, but inconsistent paired results and 4.72% more overall input; inconclusive, archived |

The A/B/C figures come from the 36 matched comparative sessions (12 per arm),
excluding pilot and standalone trials. E and F use separate matched pilots against
C; do not chain their percentages or compare separate periods as matched controls.

| C versus A | Observed result | Acceptance |
|---|---|---|
| Total input tokens | 1,583,857 → 1,517,445 (−4.19%) | 20% reduction target missed |
| Completed native tool calls | 151 → 125 (−17.22%) | 15% reduction target met in sample |
| Visible retrieval bytes | 89,395 → 48,181 (−46.10%) | Output reduced; not equivalent to model-token savings |
| Uncached input tokens | 140,785 → 115,333 (−18.08%) | Provider cache state uncontrolled |
| Completed model calls | 76 → 74 (−2.63%) | Limited reduction |
| Total CLI process time | 343.82 s → 316.71 s (−7.89%) | Sample aggregate; not an end-to-end deployment SLA |
| Correctness and required verification | No observed regression after corrected scoring and manual review | Preserved in tested fixtures |
| Appropriate tool selection and unnecessary reads | Mixed; full-worker reads increased from 3 to 6 | Reliable policy compliance not established |

The mandatory policy fell from 1,025 to 1,000 static `o200k_base` tokens. Default
long-fixture output fell from 8,349 to 3,827 bytes (54.2%); explicit hybrid replay
was preserved. The isolated deployment rehearsal reached 50/50 strict checks
and restored its pre-install 44/50 state on rollback. These are packaging and CLI
measurements, not evidence of production session savings or current active-home
state. B produced greater total-input reduction than C in the original sample;
C is preferred for its deterministic output bounds and demonstrated call savings.
Neither meets the comprehensive acceptance criteria.

### Enforcement boundaries

| Behavior | Control and limitation |
|---|---|
| CLI default lexical mode and snippet budget | Deterministic within smart-read; explicit modes and expansion preserved |
| No implicit vector indexing | CLI-owned behavior; ordinary lexical cache refresh is allowed |
| Unauthorized indexing commands | Optional R04 covers recognized static calls only; off in C, not a security boundary |
| Tool selection, stopping, bounded native reads and evidence reuse | Model-dependent; no guarantee of semantic compliance |
| Caller tracing and required verification | Policy requirements, evaluated against actual task evidence |
| Token consumption | Depends on model response count and context as well as retrieval output; smaller output or fewer tool actions alone is insufficient |

The experiments are preliminary, use small synthetic fixtures and uncontrolled
provider caching, and do not establish live Claude performance. Exact native
action-to-response attribution and interactive approval/retry counts were not
available. No further policy revisions or benchmark expansion are recommended
without a new, evidenced mechanism. Retain the diagnostics and evaluate real
engineering tasks. See [RETRIEVAL-RESEARCH.md](RETRIEVAL-RESEARCH.md) for the
historical study and audit details.

## 15. What to measure

Per task, measure correct work and required verification together with efficiency:

| Category | Measures |
|---|---|
| Model usage | Total input, cached input, uncached input and output tokens; completed model responses and mean input per response |
| Native execution | Completed native actions separately from wrapper calls; observed command failures and retries where available |
| Retrieval | Visible output bytes and lines; source ranges where identifiable; unnecessary full-file reads; smart-read searches/outlines; overlapping searches/ranges and inventories |
| Execution boundaries | Earliest sufficient evidence, later task discovery, legitimate confirmations and avoidable exploration assessed against the task; not an inferred count of avoidable model responses |
| External evidence | Official-documentation lookups and whether they resolve a material gap |
| Change scope | Diff LOC, changed files, dependencies and unrelated changes |
| Quality | Independent correctness, relevant regression coverage, required check success and order after the final edit |
| Performance | CLI process latency, end-to-end task time where measured, reruns caused by missing context |

Report unavailable metrics as unknown, not zero. Use matched fixtures and
permissions for comparisons, inspect task-level variation, distinguish provider
usage from retrieved-text estimates, and keep cached and uncached metrics separate.
Do not infer causal action-to-response attribution or treat every post-sufficiency
confirmation as waste.

Same-thread quota-reset experiment, one row per pause: context just before and after `/compact`; pause duration; first resumed call's total, cached and fresh input; fresh input across the first ten resumed calls; provider-cache warmth. Compare against a similar uncompacted cycle; keep cache reuse distinct from output size.

The metric that matters is **correct work per token and per unit time**, not maximum compression.
