# Research 8: results of the preliminary assessment

**Status: closed as a preliminary assessment. Nothing is adopted. Configuration C
and every shared default are unchanged.** This assessment covered only the
first three gate rows: demonstrated inefficiency, material opportunity and
controllable mechanism. Inference was limited to the six approved Codex calls
in Phase 3. Codex and Claude results are reported separately and never
pooled.

Labels follow plan §4: `provider`, `local-estimate` (tiktoken 0.14.0
`o200k_base`), `fit`, `timing` and `config`.

## Verdicts

| Lead | Client | Verdict |
|---|---|---|
| L1 fixed context | Codex | **JUSTIFIED FOR RESEARCH** ([pilot proposal](PILOT-PROPOSAL.md)) |
| L2 per-session startup and shutdown | Codex | **INSUFFICIENT EVIDENCE** (passes only with network blocked) |
| L3 login shell per call | Codex | **NOT WORTH THE COMPLEXITY** |
| L4 `??` prevalence | Codex | **BLOCKED BY CURRENT CONSTRAINTS** (no Codex sessions on this host) |
| CL1 fixed context | Claude | **NOT WORTH THE COMPLEXITY** for the measured controls |
| CL2 startup | Claude | **NOT WORTH THE COMPLEXITY** |
| CL3 shell per call | Claude | **NOT WORTH THE COMPLEXITY** |
| CL4 read-only prevalence | Claude | **INSUFFICIENT EVIDENCE** (not observable) |

## Kill-rule outcomes

| Lead and phase | Measured | Rule | Outcome |
|---|---|---|---|
| L1, Phase 1 | Gap of 5,172–5,175 per response between Launch C and Strict M3 C on the same range task (`fit`). Prompts differ by ≤46 tokens; same client and model | Close if prompt or uncontrollable difference explains it | Survives |
| L1, Phase 2 | 2,703 tokens unused in read-only scope and removable (`agents.enabled=false` 2,039, goals 664; `local-estimate`) | ≥ 2,000 | Passes |
| L1, Phase 3 | First-response input 17,375.5 → 15,034.5 (−2,341), repeats within 0.02% (`provider`) | ≥ 1,500 | **Passes** |
| L2, Phase 4 | Client-side time 5.692 s median, n = 10; `analytics.enabled=false` cuts 5.048 s (`timing`, network blocked) | ≥ 1.0 s; control ≥ 0.5 s | Passes in the blocked-network setting only |
| L3, Phase 5 | Worst Codex shell path +10.62 ms (`timing`, hyperfine, n = 30) | ≥ 100 ms | Closes |
| L4, Phase 6 | 0 Codex rollouts on this host | Descriptive | Not observable here |
| CL1, C1 | Production first call: median 20,805, min 19,852 (`provider`, n = 20) | Close if unobservable | Survives |
| CL1, C2 | 1,873 tokens unused in read-only scope and removable (`local-estimate`) | ≥ 2,000 | **Closes** |
| CL2, C4 | Client-side time 0.572 s median, n = 10 (`timing`) | ≥ 1.0 s | Closes |
| CL3, C5 | Per-call path +9.86 ms (`timing`, n = 30) | ≥ 100 ms | Closes |
| CL4, C6 | 0 of 171 sessions start in plan mode | Descriptive | Not observable |

## Codex gate table

| Field | L1 fixed context | L2 startup and shutdown | L3 login shell | L4 `??` prevalence |
|---|---|---|---|---|
| Demonstrated inefficiency | Multi-agent, goals, apps and web-search content costs 5,764 provider tokens on every first response (Phase 3) | A ~5.1 s wait at exit, but only with network blocked | None material: +10.6 ms per call | Not observable on this host |
| Evidence | Archived pinned reports (Phase 1); offline capture of pinned 0.172.0 (Phase 2); 6 provider calls (Phase 3) | 60 offline runs; the wait disappears with `analytics.enabled=false` | Pinned source and schema; hyperfine on host and in container | No rollouts in any Codex home on this host |
| Resource and scope | Input on every response of read-only sessions | Wall time per session | Wall time per tool round | Share of input in `??` sessions |
| Relation to prior research | Explains the R7/Launch versus Strict gap: Strict disabled apps, agents and web search | Benchmark harnesses that restricted egress probably included this wait in CLI times (inference: Strict's relay allowed only the ChatGPT hosts) | New | New |
| What is new | Measured component sizes. The gap is config, not run date: both levels reproduced on the same day | The cause of the wait: `otel.metrics_exporter` defaults to Statsig and follows `analytics.enabled` (schema); confirmed by the toggle | Codex rewrites `-lc` into a non-login shell that sources a snapshot (source) | Marker definition for `??` |
| Control | Documented: `-c agents.enabled=false`, `--disable goals`, `--disable apps`, `-c web_search="disabled"` | Documented: `analytics.enabled=false`, or `exec --remote` | — | — |
| Benefit and cost | −2,341 per response (agents and goals) to −5,764 (all four). But a cold prefix: the toggled arms had 0 cached tokens on their first response, against 13,952 for baseline | Up to ~5 s per session, *if* production waits; with network the flush may finish quickly (unmeasured) | ≤ 11 ms per call | — |
| Correctness and security | Removing tools may change behavior. Web search may serve some `??` questions; apps and multi-agent tools likely don't. Sandbox unchanged | Disabling analytics sends less data, but it is a shared default; not changed | — | — |
| Observability | Provider usage per response; reconciled | Container monotonic clock; production shutdown unobserved | hyperfine | Rollout enums, if sessions exist |
| Verdict | JUSTIFIED FOR RESEARCH | INSUFFICIENT EVIDENCE | NOT WORTH THE COMPLEXITY | BLOCKED BY CURRENT CONSTRAINTS |

**Phase 4 detail** ([startup-timing.json](startup-timing.json), `timing`, s,
n = 10 per arm, none discarded):

- Baseline: startup 0.607, shutdown 5.095, client-side 5.692.
- `analytics.enabled=false`: client-side 0.644.
- `exec --remote` against an idle app server: client-side 0.677. The pinned
  client rejects agent flags with `--remote`, so the app server carried the
  Research 7 config.
- Startup settings, `daemon_auto_start` and feedback controls changed the
  median by ≤ 0.015 s. `plugin_discovery_prefetch` is marked *removed* in
  pinned `codex features list`.

**Phase 5 detail** ([shell-timing.json](shell-timing.json), hyperfine 2.0.0,
n = 30, `timing`, ms):

- Host, Homebrew bash with real `HOME`: `-c` 8.26, `-lc` 12.90, snapshot path
  18.88. The snapshot path uses the current Claude snapshot as a proxy,
  because Codex deletes its own.
- Container with empty home: `-c` 0.54, `-lc` 1.09.
- Five tools resolve to the same path in every mode.

**Phase 6 detail** ([prevalence.json](prevalence.json)): `??` sessions would
be `codex_exec` with a read-only sandbox, `gpt-6-sol` and Medium effort.
Neither `~/.codex` nor any other directory under your home holds Codex
rollouts, so this is not observable on this host.

## Claude gate table

| Field | CL1 fixed context | CL2 startup | CL3 shell | CL4 prevalence |
|---|---|---|---|---|
| Demonstrated inefficiency | Measured controls remove 1,873 local tokens. The fixed context is about 19.9k `provider`, but its account-only parts weren't captured | None material: 0.572 s | None: +9.86 ms per call | Not observable |
| Evidence | C1 aggregates from 171 local sessions; C2 offline capture of pinned 2.1.332 | 30 offline runs | Observed production invocation; perf_counter n = 30 | Transcript enums |
| Resource and scope | Input per response | Wall time per session | Wall time per tool call | Share of input |
| Relation to prior research | No prior Claude live result | New | New | New |
| What is new | Component sizes, with the production profile's existing trim already counted. Plan mode *adds* 1,514 | `--bare` saves 0.205 s | Per call: non-login `bash -c` sourcing a session snapshot | No read-only Claude surface in use |
| Control | `--disallowedTools Agent Edit Write WebSearch WebFetch` | `--bare` (also changes context) | — | — |
| Benefit and cost | Below the Phase 2 threshold | Below the materiality bar | Negligible | — |
| Correctness and security | Removing `Agent` drops the read-only Explore subagent | — | — | — |
| Observability | Transcripts record only total usage; the system context isn't recorded | Container monotonic clock | perf_counter | Enums only |
| Verdict | NOT WORTH THE COMPLEXITY (measured controls) | NOT WORTH THE COMPLEXITY | NOT WORTH THE COMPLEXITY | INSUFFICIENT EVIDENCE |

## L1 pilot, Stage 0 (proposal Revision 2; no model calls)

C1 (production prevalence) wasn't run; it needs the other computer.

| Check | Result | Outcome |
|---|---|---|
| C2 cache sequence ([stage0-c2.json](stage0-c2.json)) | Every toggled first response had 0 cached tokens, including an identical repeat 0.4 s later. Baseline had 13,952 cached (80%) in both of its sessions (`provider`) | **Cold, so the proposal stops** |
| C3 `??` offline A/B ([stage0-c3-inventory.json](stage0-c3-inventory.json)) | A totals 12,192, B 9,490, so `S_B,local` = 2,702 (`local-estimate`). The diff holds only multi-agent tools and guidance (2,038) and goals text (664). Apps measured 0 through the custom provider | Passes |
| C4 oracles ([stage0-c4.json](stage0-c4.json)) | Identifier, behavior and alias have frozen oracles at `73597ac` that are true on rebuilt `4ccf11e`. `ordinary`'s only oracle (Research 7's patch) targets fixture `f8389b0`, which isn't in this repo. Alias has two frozen oracles to choose between | **`ordinary` missing, so the proposal stops** |

**Verdict for L1 in `??` scope: NOT WORTH THE COMPLEXITY (cold prefix), per
proposal §9.** No inference was spent.

**The cache finding:** the default Codex prefix is served warm across
sessions, even on this login's first call. A toggled prefix got no
cross-session hits at all, even when repeated immediately. On every new
session, B's first response therefore carries about 11.6k more uncached
input than A's.

**What would reopen it:**

- a written decision, made before Stage 1, that accepts the uncached
  increase (proposal §4 C2);
- **and** either an oracle for `ordinary` on `4ccf11e`, or a predeclared
  task set with oracles, decided before approval.

## Instrumentation findings (separate from engineering results)

- **The analytics wait affects benchmark timing.** Any pinned-Codex harness
  that blocks or restricts egress pays about 5 s per session at exit, unless
  `analytics.enabled=false`. Earlier CLI-time comparisons were matched within
  each harness, so their relative results stand. Their absolute session
  times, and the Phase 1 latency fit (S ≈ 3.5 s), may include this wait.
  This is an inference: the archived harness configs are private.
- **A capture-mode 400 changes the second request.** After a 400, Claude
  retries and then falls back from tool search to loading every tool
  upfront. Only the first request is representative.
- **`hyperfine` 2.0 changed its export format.** The parser reads
  `summary.time_wall_clock` and `measurements`.

## Unmet questions and reopen triggers

- **L1:** whether removing the tools changes `??` correctness, response
  count or uncached input in practice. This needs the matched pilot.
- **L2:** the shutdown time of pinned Codex with normal network. Measuring
  it sends analytics externally, so it needs approval as an outward-facing
  action. Reopen if production shutdown is ≥ 0.5 s.
- **L4:** reopen on the computer that holds production Codex sessions, using
  [codex_prevalence.py](scripts/codex_prevalence.py) unchanged.
- **CL1:** Claude's account-only context (claude.ai connector MCP
  instructions, Ponytail's Node session hook, memory) is unmeasured.
  Reopen with an approved isolated-login measurement, if a cheap
  measurement shows it is ≥ 2,000 tokens and removable.
- **CL4:** reopen if a read-only Claude invocation is introduced.

## Evidence and integrity

Public scripts and JSON are in this directory. The private raw data
(captures, timings, client builds, confirmation outputs) is under
`~/.local/share/dotfiles-retrieval-research/research-8/` and pinned by its
`SHA256SUMS`. It holds no credentials.

- **Codex login:** the isolated login stays in Docker volume
  `r8-pilot-auth` until you remove it.
- **Downloads:** each was verified against its publisher's digest.
  - Codex 0.172.0 Linux: `426f39a5…`.
  - Claude 2.1.332 Linux: `50c305fc…`, the manifest checksum, cross-checked
    against the local macOS binary.
  - hyperfine 2.0.0: `590b839c…` (macOS) and `f0591c2c…` (Linux).
- **Shared docs:** `TOOLCHAIN.md`, `RETRIEVAL-RESEARCH.md` and
  `OPTIMIZATION-PRINCIPLES.md` were not edited.
