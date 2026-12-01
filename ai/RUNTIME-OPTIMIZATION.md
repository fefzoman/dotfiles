# Native runtime optimization: baseline and opportunity assessment

**No-go. Keep Configuration C and the existing model and effort defaults.**
This audit found a real cost for native compaction, significant uncached input
after some long gaps, and differences between saved profiles and recorded
turns. It did not establish a supported change that removes a material cost
without displacing work or losing capability. This is the Phase 0–2
assessment only; no treatment, deployment, or live pilot followed.

## Phase 0 · Effective configuration and provenance

The control was `328c38fa9e521d7d27a3d7396aae76ebf352d1e6` on
macOS 26.7.3 ARM64 (Mac16,12). Compared with the inventory's `322e5292`
implementation revision, the only runtime code change under `ai/` was the
Agent Feedback installer's Codex SessionEnd timeout correction. All four
installed Smart Read Python modules byte-match this control; the isolated
C.1 compact-label renderer was not adopted. See the [inventory](INVENTORY.md),
[operating guide](TOOLCHAIN.md), [opportunity gate](OPTIMIZATION-PRINCIPLES.md)
and [closed retrieval and effort research](RETRIEVAL-RESEARCH.md).

| Surface | Codex default | Codex Orca-selected | Claude default |
|---|---|---|---|
| Executable and launch provenance | Homebrew cask, `/opt/homebrew/bin/codex`, 0.172.0; native CLI and IDE metadata exist | Same CLI resolves in this shell; external launcher selects `CODEX_HOME`. Native CLI, exec and IDE metadata exist; launcher argv and timing unknown | Native `~/.local/bin/claude`, 2.1.332. Bash can source the maintained wrapper; direct CLI and IDE omit wrapper injection. No recent native Claude usage trace in inspected home |
| Saved model / effort / tier | `gpt-6.2-sol` / High / `default` (Standard intent) | Same | Model unpinned / Medium / not established |
| Recorded locally | 25 selected CLI turns recorded High, four Medium, all `gpt-6.2-sol`; no populated tier | 24 selected CLI turns recorded `gpt-6.2-sol` / Medium; two exec turns recorded `gpt-6-sol` / Medium, consistent with but not proven to be `??`. No populated tier | No model/effort resolved from trace. Inventory reported signed out; not rechecked. No account or provider probe |
| Saved execution boundary | `:danger-full-access` / `danger-full-access`; approval `never` | Same; the launcher can supply overrides. Maintained `??` explicitly uses read-only, approval `never` | `dontAsk`, Bash sandbox off, explicit allows and denies; not read-only |
| Prompt and policy source | Same-home replacement file and global AGENTS; nested `ai/AGENTS.md` is project-scoped | Configured replacement resolves to the default home's matching file, not an Orca-local file; own matching global AGENTS | Matching global CLAUDE.md; sourced wrapper passes the replacement system prompt unless overridden. Nested `ai/CLAUDE.md` is project-scoped |
| Capability settings | Hooks on, skill catalog off, 2,000-token explicit skill cap; three enabled / 11 disabled plugin entries and one implicitly enabled local MCP | Same; matching cached catalog maps the saved model to `code_mode_only` in both homes | Tool search on, 8,000-character command budget, 17 skill overrides; no explicit MCP in inspected settings or worktree |
| Registered handlers | 24 command-handler entries: idle, quota, Feedback and other handlers; not a dispatch count | 24; same caveat | 15 entries plus a separate status line; native idle compaction off, not ordinary auto-compaction |
| Ownership and scope | Full installer owns the default files; one top-level TOML, no named layer found | Outside full-installer ownership; one top-level TOML, no named layer found | Full installer owns selected user settings and wrapper, not account or managed policy |

The original worktree has an explicit Codex trust entry in both homes; the
isolated worktree does not. This is not a determination of its resolved trust.
The isolated root has no native config/hook overlays, Claude project settings,
MCP file, or root instruction mirrors; the `ai/` mirrors still exist. The
checked standard system files (`/etc/codex/config.toml` and the macOS Claude
managed-settings file) were absent. Other managed sources, native trust,
remote policy, hidden launch overrides and provider-effective routing remain
unknown. In a disposable home, Codex app-server `config/read` resolved a High
CLI override over a Medium file (three layers); this proves precedence for
that probe, not how an Orca turn selected Medium.

### Verified discrepancies

- **Profile intent vs. runtime metadata:** both saved Codex files request High;
  the full installer writes Medium in the default home. Recorded Medium in
  both homes and unset recorded tier are provenance gaps, not proof of an
  accidental override or evidence for changing effort. The explicit
  `??` model/effort and read-only sandbox, Orca's separate ownership and
  the Claude wrapper/direct prompt difference are deliberate distinctions.
- **Installed Codex Feedback registration drift:** the `SessionEnd` Feedback
  handler still says 10 s in both homes; `99c517c` set 3 s in the maintained
  installer to respect the Codex cap. The separate owned idle SessionEnd
  handler has a 3 s timeout. No measured delay or lost event was attributable
  to the stale entry. This is a registration discrepancy, not an optimization
  candidate or authorization to repair the installed profiles. Feedback is
  registered against the original worktree, not this experiment.
- **Orca prompt provenance:** the configured path exists and its content
  matches; the inventory's byte-match still holds for the configured file,
  not for a copy under the Orca home. Strict install smoke does not establish
  this launcher's effective prompt, hook trust, or account state.

**Fingerprints.** The following are SHA-256 over byte content; they cover the
verified sources, not an assembled provider prompt.

| Source | SHA-256 |
|---|---|
| [Shared policy](__AGENTS.md) | `64deafa8753be3b8b3200b69fd2665386de68e79a3ef18b213ea2042157ae750` |
| [Codex base](codex-model-instructions.md) | `c9000f4f3567da759d0c9e12ebdd548abc5ab14b28688413e1d5299e37d57a19` |
| [Claude base](claude-system-prompt.md) | `1c80eecb4ddedde4ac2e245fa6ad5cbc7bdaa0b1cb6fd1b2927c9660615c4399` |
| [Project policy mirrors](AGENTS.md) | `30a1237ee447c84c568fd2bdbe25b202abf19e7023ade1a4683143220233c198` |
| [Sourced wrapper](install.sh) | `b0a3d676f99256868198999c72f5ab97c713b198dbff27e1f2039b2e8084fc36` |
| [Owned Codex hook template](codex/codex-hooks.json) | `8f78eff62e660ddc0d209cd9f74df561715eb2e770fe20d86b12a231ca2e3679` |

Allowlisted settings projections (sorted, compact UTF-8 JSON; excludes paths,
commands, unknown keys and credentials): both Codex homes
`3f616b2f811cf84a56eaf413b2bf351891fd6292fc913c1513b4c4c03a154989`;
Claude `c0f88a1a41636259405914161a119c3667acfe95cfcbabb6d9fe77869b158c11`.
The Codex projection covers model/effort/tier, the three permission settings,
hooks feature, two skill settings, MCP enablement and handler counts;
Claude covers model/effort, idle-compaction and hook flags, permission mode,
sandbox, tool search, skill character budget and handler counts.

**G0:** usable for the named disk and disposable-mode observations only.
No installed mode has all the contemporaneous capability, launch and security
evidence required for an optimization treatment baseline.

## Phase 1 · Startup, capabilities and process footprint

The numbers below describe different layers. A file count is not an exposed
schema, the debug list is not a wire payload, and a provider input counter
is not proof of what remains usable in context. Do not add overlapping views.

| Profile or mode | Observed footprint and boundary | Candidate-removable cost |
|---|---|---|
| Codex disposable `debug prompt-input`, same client version | Seven JSON items, 48,716 serialized bytes in one fixture, including an `additional_tools` item. Byte-identical global policy (5,182 B), project policy (372 B) and custom base (1,766 B) each appeared once. Separate skill fixture: with catalog off/on, description occurrences 0/1 and body 0/0; compact-recoded tool item was 23,135 B in each arm. This is local assembly with no real plugins or connectors | No duplicate owned body shown; catalog already off in both homes |
| Codex default and Orca native CLI / exec | Inventory estimates: shared policy 1,000, custom base 301, nested policy 73 local `o200k_base` tokens if applicable. The pinned client resolver and matching cached model imply a search-capable Code Mode route for saved `gpt-6.2-sol`; ordinary search-eligible connector definitions can defer. The historical controls and current sampled turns have no attested initial offers | Unknown eager or deferred provider payload; no measured startup initialization gain |
| Claude wrapper and print | Inventory estimates: 1,000 shared, 334 custom base, 73 nested. Research 8's isolated Linux wrapper/print mock yielded 7,013 local tokens, including a 1,715-token system message and a 1,176-token Agent schema. The 1,873-token removal control discarded Agent/edit/web capabilities in that fixture; it missed that study's gate. Not a host/provider estimate; no account connector or production Ponytail hook context in that capture | No verified workload in which capability loss is harmless; no measured removable production payload |
| Claude direct, IDE and bare | Direct or IDE does not acquire Bash's replacement; pinned help describes bare as skipping normal discovery, including hooks, with separate explicit configuration/auth routes. No live comparison or offer set | Not interchangeable with wrapper/default; not a policy-preserving speed control |

In both Codex homes, `code_index` is configured and GitHub, app tools and
Ponytail are enabled on disk; several other MCP entries are disabled.
The selected model's cached tool mode is stronger evidence than feature flags
alone, but not observation that any server was started, schema sent or tool
called. Claude tool search is configured; account connectors, including
Atlassian availability, were not tested. Ponytail guidance is visible in the
hosted audit session, not attributable to a native disk hook by that fact.
No remote connector was activated. Existing [native smoke](hooks/native_smoke.py)
distinguishes Codex fixture hook discovery from trust and Claude mock dispatch
from registration; that retrieval fixture was not rerun or treated as proof of
production dispatch. The strict install smoke confirms the guard remains off.

Saved Agent Feedback metadata gives narrower dispatch evidence. For UTC
Nov 24–30 the read-only store contained 18,453 Codex records across 92 session
IDs, including tool start/completion and eight compaction events, and eight
Claude SessionEnd records across eight IDs. Three of the seven sampled Codex
session IDs matched retained Feedback rows, including all six sampled
compactions. These are retained normalized events, not per-profile dispatch
rates, readiness or timings; they do not attest Ponytail, quota, idle or
connector handlers. A missing row can reflect scope, retention, registration,
trust, disabled dispatch or failed delivery.

### Host process screen

Warm-page-cache screen, eight fresh processes per row after one untimed
warm-up, fixed interleaved cases except the separately measured app-server
handshake. Wall clock surrounds process launch through captured completion
unless split below; CPU is user + system from macOS `time -lp` rounded to
10 ms, and RSS is median peak MiB. Nearest-rank p95 with eight samples is the
maximum; these are screening measurements, not tail guarantees.

| Local command / path | Wall median / p95 (ms) | Median CPU (ms) | Median peak RSS (MiB) |
|---|---:|---:|---:|
| `true` / Python 3.13.18 `-c pass` baselines | 32.4 / 60.5 · 55.3 / 89.3 | 0 · 0 | 1.2 · 12.7 |
| Codex `--version` / Claude `--version` | 42.3 / 44.5 · 43.3 / 68.1 | 0 · 0 | 19.9 · 25.7 |
| Claude `--help` | 88.3 / 118.0 | 50 | 100.9 |
| Codex disposable `debug prompt-input` | 151.3 / 164.3 | 70 | 68.8 |
| Codex disposable app-server `initialize` reply / stdin EOF to exit | 53.9 / 60.0 · 3.8 / 3.8 | 10 total | 57.0 |
| Codex quota handler, empty transcript | 64.1 / 123.1 | 10 | 15.8 |
| Claude status formatter, synthetic context | 61.1 / 92.0 | 10 | 15.2 |
| Idle Stop worker with no usage, Codex / Claude | 80.7 / 98.0 · 82.1 / 239.8 | 30 · 20 | 25.5 · 25.5 |

Tests ran in disposable homes with a minimal credential-free environment.
Each row launched one target executable per trial (excluding the timer); the
idle worker used the foreground code path with an empty synthetic transcript.
The app-server endpoint only reached RPC readiness, not TUI ready, an exec
turn, or MCP ready. Help/version are executable microbenchmarks. The
Claude wrapper adds a shell function and a file test before invoking the
CLI. A Bash stub confirmed that the sourced wrapper adds the prompt-file
argument, while a direct call and an explicit system prompt do not. The
Codex `??` helper also uses temporary output files and cleanup. Neither
wrapper was timed as session overhead.

Source shows a detached worker for Claude Stop and Codex SessionEnd and
a possible extra native CLI for an idle summary. Dispatch frequency,
complete child counts, cold-page-cache startup, wrapper/Orca timing and
production foreground contribution were not isolated. One disposable
first-home RPC handshake created 73 regular files under its fixture Codex
home; the process reported zero block input/output operations. This does
not measure bytes transferred, sustained disk activity or initialization
I/O attributable to any connector. Do not sum hook durations as critical-path
time.

Reuse rather than repeat Research 8: shell deltas were +10.6 ms Codex and
+9.9 ms Claude; Claude's 0.57 s startup result was not a proven removable
delay. Codex's 5.095 → 0.048 s exit-flush result is specific to blocked egress;
there is no corresponding production exit measurement. Neither the host
screen nor the historical results identifies recurring removable delay here,
so no 30-trial arm or full startup comparison was run.

**G1:** no verified startup or capability removal that preserves the intended
mode, and no measured process bottleneck on the production critical path.
Interactive, print, bare, review, persistent resume/fork and non-persistent
exec are different products for this purpose: they differ in prompt or
permission provenance, hook discovery, recording or resume. `--ephemeral`
and `--no-session-persistence` are not inference bypasses. Login-shell
presence in an argument is not proof of startup cost on the native path.

## Phase 2 · Lifecycle and cache accounting

**Selection and coverage.** The production screen required at most 20
recent completed ordinary turns with attested mode, task class and effective
configuration. None qualified: no sample could establish all three without
assuming provenance or task class. As a separate accounting screen, used the
eight newest nonempty active-tree files per Codex home, capped at 8 MB each
and modified before 2026-12-01 00:00 UTC. Kept up to four per home with pinned
version, CLI/exec source, modern usage and balanced starts/completions ending
in a completed turn. Retained three default and four Orca files; exclusions
include IDE, incomplete/aborted, no usage, and the per-home cap. The Claude
active project tree yielded zero files. These are mixed-purpose session
samples, not a production cohort or an estimate of work that can be removed.

The read-only audit reused [Token Profiler](token-profiler/README.md) rollout
iteration and usage arithmetic. It deduplicated response IDs locally and
cross-checked thread and turn totals; no IDs, transcript text or configurations
with secrets were retained in this report. All seven sessions reconcile to
the last cumulative thread record; 50 of 55 completed turns reconcile to
their native turn counters, with no modern usage record for the other five
(not a zero-usage claim). A secondary per-turn summary used the latest 18
reconciled CLI turns (10 default, eight Orca) and both exec turns: input
min/median/max 82,494 / 1,474,706.5 / 12,502,054 for CLI and
24,342 / 30,875 / 37,408 for exec. This is a descriptive split, not a paired
comparison. Recorded window sizes were 475,000 for these CLI sessions and
258,400 for exec; they do not measure effective retention.

| Session, in sample order | Completed turns | Recorded responses | Total input | Cache read | Uncached input | Output |
|---|---:|---:|---:|---:|---:|---:|
| Default CLI 1 | 16 | 322 | 43,089,409 | 42,561,536 | 527,873 | 190,382 |
| Default CLI 2 | 9 | 220 | 21,173,401 | 20,638,592 | 534,809 | 153,353 |
| Default CLI 3 | 4 | 24 | 1,041,848 | 946,176 | 95,672 | 7,562 |
| Orca CLI 1 | 19 | 160 | 21,753,407 | 21,199,104 | 554,303 | 59,899 |
| Orca CLI 2 | 5 | 80 | 8,637,773 | 8,437,888 | 199,885 | 29,931 |
| Orca exec 1 | 1 | 3 | 37,408 | 20,352 | 17,056 | 218 |
| Orca exec 2 | 1 | 2 | 24,342 | 11,776 | 12,566 | 108 |
| **Accounting total** | **55** | **811** | **95,757,588** | **93,815,424** | **1,942,164** | **441,453** |

These are saved provider-reported counts, not local estimates, billing or quota.
Codex uncached input is total less cache read; no independent cache-creation
account was observed. Claude's profiler would keep fresh input, cache read
and cache creation distinct and include uniquely recorded subagent messages;
there are no comparable current Claude usage figures.

### What lifecycle work cost

- **Native compaction:** six native records in two default CLI sessions link
  `compaction_response_id` to six distinct, reconciled responses. They cost
  941,692 input (937,088 cached and 4,604 uncached) and 14,213 output.
  That is 1.44% of default-sample input and 1.06% of its responses; across
  the accounting sample, 0.98% and 0.74% respectively. This cost is
  **already included** in the totals, not additional to the table. It neither
  proves avoidability nor captures follow-on recaching, rereads, or hidden
  provider operations.
- **Checkpoint and pitstop:** manual checkpoint can spend a summarization
  turn; the helper saves the transcript-derived response. Pitstop's local
  read/digest is not inference, but rehydration and recovery turns can cost
  input, time and user effort. Same-thread pitstop does not erase context.
  No explicit checkpoint/pitstop command marker or matching checkpoint
  snapshot was identified in the seven sampled sessions.
- **Idle and background:** [the helper](idle_compact.py) can fork a native
  summary above the 45k/85k Codex/Claude context gates; the fork is ephemeral
  or uses no session persistence. It can instead fall back to local excerpts,
  including when a sleeping host misses the intended window. SessionEnd can
  generate local excerpts, not its own inference. The Nov 24–30 state-file
  screen saw 57 current checkpoint snapshots and 52 end-log files by mtime,
  but no Claude successful-idle-fork renewal marker. These counts do not
  identify trigger frequency, distinguish all generation paths, or join a
  fork to billed usage. No sampled record showed a differing root-turn ID,
  but that does not exclude detached, independently logged or hidden child
  responses. Background inference costs outside the matched compaction
  records are **unknown**, not zero.
- **Resume:** no successful resume/fork outcome with equivalent state and an
  independent usage join was identified. Future equivalence would require
  the same two-part fixture workflow: trace and record a shared caller and
  invariant before the break; after it, implement one wiring change, add
  a regression, run the ordered focused and final checks, and compare
  unchanged permissions, caller coverage, final diff and oracle. Count
  summarization, restored context, rereads, recovery, all responses and
  human handoff time in each arm. A cheaper fresh session that forgets
  required evidence fails this comparison. No such comparison was run.

### Cache behavior

Nine observed inter-response gaps exceeded 30 minutes. The nine following
calls used 282,544 uncached input (14.55% of the accounting total); three
read less than half their input from cache. Two of seven first calls read
less than half; one zero-read first call occurs in each Orca mode. Gaps
are timestamps between recorded responses, not proven resume operations
or cache expiry. Prefix identity, exact request offers, service tier,
settings transitions and account cache conditions were not independently
attested. No amount is attributable to a supported churn control.

The [Research 8 prefix comparison](RETRIEVAL-RESEARCH.md#research-8-read-only-fixed-overhead)
is a stronger but narrower observation: the default Codex prefix read about
13,952 cached first-response tokens; trimmed variants reduced total input
but started uncached, including an immediate repeat. It gives a concrete
reason not to conflate shortening the prefix with saving uncached input,
not a prediction about Claude or these sampled sessions. No warmups,
configuration changes, provider requests or TTL experiments ran.

**G2:** no recurring, controllable lifecycle or cache cost with an equivalent
recovery path and established net saving. The sample cannot support a
production prevalence claim (fewer than ten verified ordinary engineering
turns across two task classes).

## Ranked opportunity ledger and stop decision

Rank is by measured cost or credible exposure relevance, not a savings
forecast. For a preliminary screen, the plan sets 500 independently
removable local tokens or 5% of attested startup input; 5% of whole-workflow
input or responses for extra inference; 5% of critical-path time or a
recurring removable wait of at least 250 ms for process work; and 10% of
uncached input associated with a supported control for cache churn. These
thresholds do not replace the six-part [opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate).

| Rank / workstream | Cost or observation | Opportunity gate verdict and what could change it |
|---|---|---|
| 1 · R05 Cache | 282,544 uncached tokens after nine long gaps; prior trimmed-prefix cache loss | **Inconclusive.** The apparent association passes a size screen only. Need matched prefix/usage and a supported control that removes churn without extra rounds, context loss, or worse total input. No warmup or default change justified. |
| 2 · R04 Lifecycle | Six linked compactions, 941,692 input; detached inference unpriced | **No-go for measured compaction; unknown for idle/fork.** Below 5% in the sample and not shown removable. Need independent child/parent accounting and equivalent recovery on a fixed workflow before assigning net benefit. |
| 3 · R02 Startup | Owned Codex fixture bodies occur once; Claude mock has a measurable local footprint, but trimmed variants remove capabilities | **No-go.** No measured redundancy or equivalent supported removal. Reopen on repeated, attested removable content with an unchanged policy/discovery contract and cache-aware usage. |
| 4 · R03 Capabilities | Local tool item and prior mock schema counts; real integration exposure and readiness unknown | **Inconclusive.** An explicit native profile can omit optional capabilities, but no usually-unused exposed payload or eagerly started process was established for a declared workload. Need version/mode-matched offers, process evidence, and independent discovery, access, approvals and denial checks. |
| 5 · R06 Process | Sub-250 ms screened p95 values; historical blocked-egress exit wait | **No-go.** No demonstrated recurring removable user-visible or critical-path delay. Need stage timing linked to actual foreground dispatch and workflow impact, not help, configured deadlines or parallel-time sums. |
| 6 · R07 Modes | Startup and persistence differ; timing only for isolated no-turn surfaces | **No-go.** No equivalent faster path shown. Prove prompt, permission, hooks, capability, resume and verification equivalence for a declared workload before timing it. |
| — · R01 Provenance | Effort, prompt-path and registration differences verified | **Audit only.** Supports local evidence boundaries but no material performance intervention. Need contemporaneous launch provenance before treating these observations as performance arms. |
| — · R08 Model/effort | [Research 7](RETRIEVAL-RESEARCH.md#native-reasoning-effort) missed acceptance; provider-effective effort remains unknown | **Deferred, unchanged.** Do not reopen or change defaults. |

No row cleared demonstration, materiality, controllability, expected net
benefit, independent verification and reproducibility together. There is
therefore **no qualifying intervention, expected saving, treatment diff or
rollback to propose**. Strict install smoke passed 50 checks with zero
warnings or failures. Only sanitized aggregates are recorded; no raw
transcripts, credentials, private identifiers or profile copies are included.
No live inference was performed. Configuration C, installed profiles,
instructions, retrieval behavior, defaults and boundaries remain unchanged.
Phases 3–4 were not started.
