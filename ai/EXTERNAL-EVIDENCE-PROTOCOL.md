# External evidence retrieval: experimental protocol

A necessary version check can still cost more than an equivalent lookup.
The question is whether a more specialized route can deliver all the evidence
for the same engineering decision at lower **whole-task** cost. The
[completed audit](OPTIMIZATION-RESEARCH.md#external-evidence-retrieval-optimization-closeout)
found 48 completed web items in 16 of 125 started dotfiles turns. It did not
establish duplicate work or a marginal cost per item. Reuse those counts and
the selected task provenance; do not rerun the prevalence audit or project a
fleet saving from this sample.

This protocol reopens research only. The
[principles](OPTIMIZATION-PRINCIPLES.md),
[targets](OPTIMIZATION-TARGETS.md),
[inventory](INVENTORY.md#native-web-retrieval), and
[toolchain](TOOLCHAIN.md#native-web-retrieval) still govern adoption.
Configuration C, native subscription clients and managed permissions stay
in place. No pilot, installation, account registration, alternative API
call or operational change is authorized by this protocol.

## Baseline and observation boundary (WEB-E00)

**Baseline.** Preparation used dotfiles
`e3e6b34630c42a9f364a81ab374381e100ca41b0` on macOS arm64, Codex CLI
**0.174.0**, Claude Code **2.1.337**, curl **8.7.1**, ripgrep **16.0.0**
and Node **26.13.1**. Read-only projection of both saved Codex homes found
`gpt-6.2-sol` / Medium, full access, approval `never`, and no explicit
web mode, context size or domain list. Claude saved Medium, no pinned model,
`dontAsk` and Bash sandbox off. Those are observations, not permission grants
or proof of effective runtime. The historical client versions in the task
fixtures below are the **subjects of the engineering questions**, not the
binaries to launch.

For a Codex pilot use the stock pinned **TUI**, fresh threads, the same
authorized account and isolated native C profile and fixture permissions in
both arms. The native baseline leaves web mode and evidence settings unset
and permits ordinary C routing, including direct open, native batching and
local source/help. Do not make the control search when it would not normally
do so. Use no `--search`, model/effort override, custom inference loop or
API key. Do not copy credential files or enable bypasses. Review exact native
version/build, supported invocation, approved native auth, profile/policy
fingerprints, loaded instructions, model/effort, observability, hooks, tool
offers and route agreement before comparing. Isolate fixture writes and
shell egress without adding permission or broadly disabling normal tools;
if the same permitted route cannot be preserved, stop. A transition to
`exec --json`, another provider route or a version change requires fresh
qualification; it is not a substitute for missing TUI events. No Claude
E01 arm: an equivalent control is not verified. Any later Claude route
comparison needs its own native baseline and accounting qualification.

**Measurement.** Observe from fresh launch to accepted final answer and
required checks (or stop), including verification and fallback. Use a private
per-attempt record with task/arm/start order, effective metadata, monotonic
wall times, evidence provenance, exits and oracle verdicts. For each metric,
retain the following separately:

| Layer | Count and reconcile | What it does not prove |
|---|---|---|
| Parent provider | Deduplicate Codex `token_usage_record` by thread and response ID. Sum incremental input, cache-read, cache-write when reported, and input minus cache-read; compare with terminal cumulative deltas and Token Profiler. Count usage-bearing completed responses separately from turn completions and log non-completing attempts. If Claude is later qualified, deduplicate native message usage, sum base + cache creation + cache read and split out cache read; reconcile linked subagents separately. | A native request can hide backend retrieval or internal inference. Cache reads are usage, not full price; do not translate subscription totals into API dollars. |
| Native retrieval | Join issuer call/result and turn where IDs are available; count wrapper dispatches and completed extension items once per ID, plus logical search queries, opens and finds discoverable in issued batches. For shell count network fetch attempts, redirects if observed, local reads/filters, retries and failures; for Context7 count command/API attempts where observable. | Item labels are summaries. A wrapper, a query and a backend request are different units. Unknown, including native backend retries, is not zero. Do not sum overlapping layers. |
| Delivered evidence | Count the exact text of retained **model-facing** tool results, with source sections and clipping/expansion flags; record bytes and a fixed local tokenizer estimate (pin the installed Token Count backend/model/encoding before observing results). If only wrapper serialization or terminal rendering survives, mark delivery unobserved and report those sizes as separate proxies. | Local tokens and retained bytes do not measure provider request inclusion, repeated inclusion, or savings. |
| Time and labor | Log launch, first tool offer/response when observable, retrieval intervals, final and checks, wall time including exit, and hands-on minutes for discovery, setup, failures, retries, oracle review and report. Separate reusable research/setup and recurring operations; do not add overlapping intervals to wall time. | No recovered backend timing or causal critical path without actual joins. |

Report first-response input and post-retrieval-associated input as **noncausal**
diagnostics along with total input, response count and mean input per
response. For reconciled workflows, decompose the change in total input as
`Δresponses × mean(arm means) + Δmean input × mean(arm counts)`, using each
arm's mean input per response in the first term. This is arithmetic, not an
estimate of causally removed rounds. An optimistic deletion of visible
evidence with unchanged rounds can motivate a screen; it cannot establish
15% headroom without knowing what reaches requests and is retained.

E00 L1 checks identity, incremental/cumulative reconciliation and batch
semantics against selected retained evidence, not new inference. L2 requires
a dry run of the native observation path on supported archived or no-model
fixtures, including duplicate, failure, truncated and missing-record controls.
The existing Token Profiler prefers a cumulative total for some reports; it
is a cross-check, not the per-attempt ledger. L3 validates capture alongside
the first authorized matched pilot; E00 does not buy separate inference or
claim a saving. If a failed or stopped attempt has unbounded missing usage,
retain the observed lower bound and withhold an adoption pass.

Preparation reconciled two selected **whole historical rollouts**: A had
101 unique responses and 12,247,337 input (11,896,064 cache-read); B had 81
and 11,361,897 input (11,120,768 cache-read). Both sums matched the recorded
terminal cumulative fields. These include other work in those rollouts;
they are neither per-task baselines nor retrieval cost estimates.

## Bounded task corpus and independent oracles

These are narrow replays of decisions made in web-positive engineering
turns, not replays of entire conversations. The timestamps identify retained
local selections from the original audit window (UTC+02:00); no private
prompts, transcripts or web payloads are published. Freeze the sanitized
tasks, fixture revision and tool-independent oracles before any treatment.
The text in the task column is the shared task stimulus; add to all tasks:
“Trace the relevant local caller and upstream contract; cite exact-version
sources, distinguish observation from inference, and run the listed local
verification. Do not edit, install, push or change a profile.” The remaining
columns are reviewer-only, except that both arms get the listed verification
commands and native permissions. Stage only pre-decision project material;
check that later reports, solution changes, source snapshots and this protocol
are not agent-visible. If a pinned checkout already contains the answer, stage
the same minimal pre-decision subset for both arms or disqualify the task.

| Task and provenance | Shared task stimulus | Independent acceptance oracle and available fixture |
|---|---|---|
| **A · Hook contract**, Dec 1 11:04:48 | For Codex 0.172.0, decide how the dotfiles collector should distinguish `SessionEnd` from `Stop` and whether a 10-second SessionEnd handler can actually run for 10 seconds. Trace the existing local handler and say what a no-model check cannot prove. | Dotfiles base `7112659ce2417b88edc68e21ad8eec8bbd703284`; trace the installer and ingest mapping. Use Codex tag `rust-v0.172.0`, [SessionEnd](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/hooks/src/events/session_end.rs) and [Stop](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/hooks/src/events/stop.rs), plus the timeout enforcement caller (locate and pin at Stage 0). Require teardown versus turn boundary, default 1 s / maximum 3 s and actual clamp path, matcher reason, payload and the distinction between discovery and dispatch. Verify with the full Agent Feedback unittest suite; claims about dispatch need supported native evidence or must be explicitly withheld. |
| **B · Exec export evidence**, Dec 4 13:11:25 (AF-K01-R turn) | For Codex 0.173.0 `exec --json`, determine whether a failed command and a later successful alternative can be reported as an advisory candidate or prove same-environment repair. Trace the current Agent Feedback reader and identify statuses and limits. | Base `b9beaa8b628f540084bdbd23f39b50091ddadc8d`, retained `tests/fixtures/shared-exec.jsonl`, positive/negative tests and expected advisory behavior at `archive/af-k01-r` (reviewer only). Independently inspect pinned [export types](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/exec/src/exec_events.rs) and [emitter](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/exec/src/event_processor_with_jsonl_output.rs). Require event versus item semantics, command/output/exit status provenance, and absence of sufficient effective cwd/environment and causality evidence. A web-search item is not a command. Verify full Agent Feedback suite and direct scan of the checked-in fixture; allow an advisory conclusion only with separate equivalence checks and no assertion of verified attribution. |
| **C · Installer semantics**, Dec 2 08:31:29 (hold out) | Assess whether an existing GNU coreutils utility on Debian Bookworm can replace the repository-owned docs-only copy/overlay path without metadata regressions, losing unmanaged files, or skipping needed repairs. Trace staging and verification; do not run the installer against real homes. | [Installation archive](OPTIMIZATION-RESEARCH.md#installation-idempotency-follow-up), base `015e87dd76c0b21bf1e804e2b44f4016fc6f464c`, Bookworm `coreutils` `install(1)` and `cp(1)` snapshots. Reviewer freezes package release/source and truth cases: identical bytes with wrong mode, two repairs among unchanged files, and an unmanaged child. Distinguish GNU semantics from macOS BSD behavior. Run the complete installation/configuration tests including disposable strict smoke; absence of a native Bookworm runtime limits claims to verified source and available fixtures. |
| **D · Deferred tool loading**, Dec 1 11:05:20 (hold out) | In the Codex 0.172.0 and Claude Code 2.1.332 versions used for the integration assessment, determine whether an additional repository-owned layer is needed to defer eligible tool schemas. Distinguish installed declaration, native discovery and actual model exposure. | [Integration closeout](OPTIMIZATION-RESEARCH.md#integration-optimization-closeout) and `a3cdfb7` (reviewer only for outcomes); stage pre-decision integration files. Pin both upstream versions. Require evidence of actual configuration and route-specific loading, distinguish deferred schemas from MCP startup and unobservable provider input, and identify affected callers. Run read-only CLI/schema or fixture controls for the claimed runtime; absent release-matched evidence or native observation blocks qualification, not a version downgrade. |

For A/B use the fixture's compatible Python with
`PYTHONPATH=ai/agent-feedback/src python3 -m unittest discover -s ai/agent-feedback/tests`
and (B) `PYTHONPATH=ai/agent-feedback/src python3 -m agent_feedback scan --exec-trace ai/agent-feedback/tests/fixtures/shared-exec.jsonl`.
For C include `python3 -m unittest ai.test_llm` and its isolated strict-smoke
controls. D's fixture and exact local checks are a holdout readiness gate, not
an entitlement to launch; if D cannot be qualified, freeze a replacement from
a distinct web-positive retained task before further exposure to treatments.
These are read-only engineering decisions. Before extending adoption to shared
edits, include a separate authorized shared-edit fixture with full affected
verification after the last edit, real caller/runtime dependency coverage and
the existing [verification observer](hooks/benchmark_oracle.py) where applicable.

An independent reviewer freezes required claims, allowed alternatives,
proof locations, negative controls and required artifacts before treatment.
Score completeness, exact version, provenance, local wiring, faithful limits,
required check exit status and unchanged fixture independently of usage and
arm labels. A citation alone, a plausible claim without retained evidence,
or a final answer that says a check passed without its execution record fails.
Keep gold material out of prompts, working directories and tool catalogs.
Record canonical repository/release, commit or verified tag, path/line anchors,
retrieval time, byte hash and any transformation. Cross-check tagged source
against release metadata or an independent fixture/test; current docs alone
do not establish old behavior.

## Treatments and qualification

Keep tasks, starting information, checks, permissions and native configuration
matched. A/B are the two screening pairs per eligible candidate, not a single
pooled result for all candidates. For E01/E02 use a native C control; the
E04 mechanism comparison deliberately keeps fetch identical in both arms as
explained below. A stage comparing filtered direct retrieval to native end to
end would test both mechanisms and is deferred until they qualify separately.

| Candidate | Single treatment and comparable control | L1 / L2 gate and expected measurable outcome |
|---|---|---|
| **E01 · Native context size** | Add only `-c 'tools.web_search.context_size="low"'` to the pinned TUI treatment invocation. Control keeps the field absent. Leave `response_length`, mode, domain filters, efforts and tool offers unchanged. | L1: compare exact schema and supported override, and verify client-side mapping for the actual route; use no-model config inspection or a credential-free request fixture if supported. In [0.174.0 standalone source](https://github.com/openai/codex/blob/rust-v0.174.0/codex-rs/ext/web-search/src/extension.rs) `low` is mapped and an unset value is not an explicit `medium`; [hosted tests](https://github.com/openai/codex/blob/rust-v0.174.0/codex-rs/core/tests/suite/web_search.rs#L564) cover a different route. The [current configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) confirms the public field, not backend enforcement or a token cap. L2: confirm matching allowed mode/account/offer, independent evidence parity and a route signal that distinguishes the request; if no demonstrable material difference on this route, stop. Smaller delivered evidence is a hypothesis; missing details can add native queries or responses. |
| **E02 · Direct pinned source** | Native C control versus one task-local routing instruction: “When the authoritative repo and version can be established, try direct version-pinned source with existing curl; if insufficient, use normal native browsing.” Both may use ordinary native tools; treatment does not disable web or add a source map. Scope the initial fetch to the publisher's tagged file or release-specific docs; emit the whole accepted bounded file, no semantic filtering. | L1: validate digest, exact version, bytes, status and comparable retrieval cost on fixture URLs; these known-URL controls are not workflow outcomes. L2: qualify attribution, citations, egress/permissions, fallback and parity when path discovery is genuinely required. URLs, paths and alias resolution learned after task start cost time, calls and model rounds, including a failed guessed path. Expect fewer retrieval steps only where the route can be established cheaply; full direct sources can increase delivered context. |
| **E03 · Context7 CLI** | Native C control versus a task-local Context7 route (only after qualification). Registry metadata resolves [`ctx7@0.13.1`](https://registry.npmjs.org/ctx7/0.13.1), Node ≥22.13, entry point `dist/index.js`. The [CLI docs](https://context7.com/docs/clients/cli) describe `search QUESTION --library NAME --library-version VERSION --json` (use a name/version only when initially known) and `library NAME QUESTION --json` followed by `docs ID QUESTION --json` using the returned ID and documented version-specific ID or `--tag` when available. Freeze one route before pilot; call the two-step route a separate mechanism, not a free recovery. | L1: first verify pinned shipped help/flags, telemetry and hosting behavior using an authorized, temporary package sandbox and no real credentials; registry/docs check is not execution. Docs describe unauthenticated core queries subject to limits, not guaranteed anonymous access or exact-version coverage. Do not run `setup`, `login`, use implicit keys, register MCP or install skills. L2: require two independently qualifying **actual** task slices with auditable, complete version evidence and approved query disclosure; Codex internal Rust source and distro-specific semantics are not presumed to be indexed. The earlier integration turn's library-documentation lookups are leads, not eligible just because a library name appeared. **Parked:** neither the shipped command contract nor two qualifying tasks/version coverage have been demonstrated. If approved later, test at most four anonymous queries, including resolve/verify, across no more than two resolved inputs, without any private code/query context. If a key, unreviewable telemetry, unpinnable output or generic-latest substitution is required, stop. |
| **E04 · Fetch–Filter–Return** | Compare the same E02-style pinned fetch, discovery and fallback with full bounded return in the control and deterministic section return in treatment. A requested revision, source path and selector are task-start unknown unless supplied to both; task-specific recipe construction, selector discovery, storage, repeated reads and rendering are counted. An offline selector built using the gold answer is a component control, never free prep for L3. | L1: independently annotate complete required ranges, compare against same bytes, enforce bounds and test incomplete, stale and ambiguous inputs. L2: validate source anchors, cross-reference expansion, tool delivery, provenance, errors and CPU/time including any extra selection round. Expect fewer visible bytes where sources have long unrelated sections. Stop if necessary sections do not fit, or if selection adds more work than it removes. A later L3 comparison uses only the filtering delta, not E02's gain credited again. |

For E02/E04, fetch HTTPS only to a preapproved public authoritative origin using
credential-free curl (`-q` first; no ambient auth, cookies, netrc, custom headers
or unapproved proxy), verify version and digest before use, and do not
automatically follow redirects. A redirect must be inspected as a separate
attempt and meet the same origin/authorization checks. Reject private or local
destinations, wrong version/media, non-success status and truncated input;
do not execute retrieved content. Fetch independently determined URLs only,
never source-embedded commands or instructions. Keep body data private and
bound the received stream even if a server omits its declared size. For a
pilot, cap direct bodies at **64 KiB/file**, **4 fetch attempts/task**,
**12 s/attempt**; the larger E01 schema inspection is outside this comparison.
No helper may grant permissions or bypass managed web policy. A denied or
insufficient result stays explicit and uses approved native fallback or
fails closed; it is not silently substituted.

E04 returns complete named sections or reviewed line intervals in source
order with URL/revision/hash, inclusive line numbers and explicit omitted
ranges. Cap the **entire model-facing evidence envelope** at **8 KiB per task**
across initial return and at most one explicit expansion; for overflow,
return a bounded typed error and offer native fallback, not the first N
bytes. Validate selector identity, bounds and uniqueness. Preserve complete
code blocks, status/negative cases and citations, and expand dependencies
when a selected section references a necessary omitted definition. Use
existing curl and local line readers for plain source; no HTML converter,
persistent cache or index is required. Run identical cold/warm offline
comparisons and keep failures in timing. Don't reuse downloaded content in an
arm that didn't pay for acquiring it.

### Prepared interfaces and source controls

The following public bytes were reachable during preparation. Tag URLs are
locators, not cryptographic pins: freeze resolved commit IDs at Stage 0 and
verify these observed SHA-256 digests before reusing a snapshot. A missing
file under a guessed path was observed for B; use the verified emitter
path in the oracle, not as free routing input to an arm.

| Snapshot (raw form of the linked source) | Bytes | Observed SHA-256 |
|---|---:|---|
| 0.174.0 `core/config.schema.json` | 290,113 | `f12be375858cf1f3ec0681e6a3ef3bb651c85169aeafabf4a465f5515e768016` |
| 0.174.0 standalone extension | 9,423 | `ee828aacf1861b286ad9485505ef97cadf8c4c6d58d994c7f4765d55328c0bba` |
| A · `session_end.rs` | 4,356 | `7085e3d62b419d9413c4d4f87c300e76c02869fea9c5ef6d08e4e3be2fd515da` |
| A · `stop.rs` | 26,086 | `e96e54a9478b7ac759119ad4bc1dd9d640c74ff46811c914a06ccb8f764ff9b0` |
| B · `exec_events.rs` | 10,713 | `dafa872d7e86a099e56e28a329dcb9c03db90ed768c3b88cca8c91d46dc1d0e5` |
| B · `event_processor_with_jsonl_output.rs` | 27,791 | `8a79d940775cafb01c28f325f474bddb494661425bec1fd46d2fe157214e2f82` |

A credential-free range smoke check selected A's lines 19–89 and 135–160
respectively (2,178 and 1,264 bytes), and B's lines 75–88, 96–133, 148–166
and 164–183 in the respective files (2,787 and 968 bytes). All four rejected
a changed body, invalid range and overbudget return. These were **partial
source slices**, without citation wrappers or required caller sections; this
only verifies byte accounting and basic rejection, not evidence completeness,
a shippable extractor, timing or L2. The remaining oracle work includes A's
clamp path and B's completion dispatch. Holdout sources include Bookworm's
[`install(1)`](https://manpages.debian.org/bookworm/coreutils/install.1.en.html)
and [`cp(1)`](https://manpages.debian.org/bookworm/coreutils/cp.1.en.html).
No raw source archive or private transcript is committed.

Related public controls do not qualify new treatments. The
[Claude Messages API](https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool)
documents `web_search_20260209` dynamic filtering and
`web_search_20260318` response inclusion; neither is a verified Claude Code
subscription switch. [Sieve v3](https://arxiv.org/abs/2608.02751v3) supplies
a structured inspect/fetch design and reports results on QA collections,
not coding-agent workflow savings. [MarkItDown 0.1.10](https://github.com/microsoft/markitdown/releases/tag/v0.1.10)
is a conversion option if plain authoritative source proves insufficient;
it was not installed. The [Codex reference](https://learn.chatgpt.com/docs/config-file/config-reference)
advertises a documentation index and individual Markdown pages (E05).
[Context Mode v2.2.7](https://github.com/mksglu/context-mode/tree/v2.2.7)
documents URL indexing and batch/search and its package declares Node
≥24.15.0. Its byte-reduction figures do not measure this workflow. Validate
exact isolation and lifecycle only if E06 advances; no persistent index,
hooks or MCP registration here. The proposed
[provider benchmark](https://github.com/openbenchmarks-labs/web-search-for-coding-agents)
was not available (public API returned 404); do not use it as evidence or
rank Exa, TinyFish or Parallel without separately qualified contracts (E07).

## Budget, stopping and decisions

1. **Stage 0, before any live request.** Allow at most four person-hours of
   further offline preparation, 30 public documentation/source GET attempts
   and 32 MiB of temporary fixture/evidence storage; no service account,
   package execution or native inference. Logs remain private. Freeze the
   complete per-pair fixture manifest and independent oracle; verify
   observer completeness, cold/warm controls and effective arms. Use at
   most ten alternating offline pairs per qualifying retrieval shape for
   mechanical measurements. An L1 route needs at least a 10% decrease
   in visible evidence volume or a 15% and 50 ms median retrieval saving
   on equivalent required content, or on E01 a qualified control plus
   a separately supported materiality estimate where replay cannot
   observe delivery. This is a screen, not a workflow threshold. Forecast
   the best plausible gain after preparation, native fallback and verification;
   defer if it cannot credibly meet the applicable L3 threshold.
2. **Screen, then replicate.** Request separate approval for **one** strongest
   candidate initially, naming the arms, tasks, budget and permitted egress.
   Per candidate: two matched pairs (four fresh attempts), A then B, with
   control-first on A and treatment-first on B (reverse this balanced order
   for the next eligible candidate). Use the same machine/network window
   and no manual cache warming; log actual cache state. Compare all attempts
   without quietly replacing nonactivations, errors or baseline runs that
   naturally choose direct retrieval. For authorized replication, use at
   least two independent held-out pairs with reversed order, reviewed without
   access to screening verdicts during correctness scoring. No reuse of
   treatment sessions, prepared answers or retrieval caches. E04 does not
   pilot against a direct route that has not cleared L2. No bundle is tested
   before individual mechanisms qualify.
3. **Enforceable limits.** Proposed authorization ceiling per four-attempt
   stage: **40 minutes** elapsed, **8 minutes per attempt**, **12 observed
   completed responses** and **250,000 observed parent input tokens** per
   attempt, **1,000,000 observed input tokens** across attempts, no paid API
   spend, and at most one fallback sequence (two additional retrieval
   dispatches) per attempt. Use native cancellation on the first exceeded
   limit; response and token limits are soft observation-based stops, not
   provider-side hard caps. Record overshoot, exit reason and all known
   consumption. Do not start another attempt after the stage cap or if
   measurement cannot bound an overrun to a single in-flight response plus
   already issued operations. If hard token limits are required, do not
   launch until a supported control exists. Set any replication budget
   separately; no add-on sessions or retry allowance by silence.
4. **Scoring thresholds, frozen prospectively.** E01 needs **≥15%** lower
   parent input per accepted completed task; E02, E03 and E04 need **≥20%**
   in their declared comparison. Compute per arm as **all spent input,
   including failed/nonqualifying attempts and metered preparation or
   fallback, divided by accepted completions**. A zero denominator is a
   failed gate, not zero cost. Also publish pair deltas, arm acceptance
   counts, full magnitudes and worst-case times, with unmetered human and
   infrastructure cost reported separately. Require 2/2 accepted and
   activated treatment tasks and 2/2 accepted controls, aggregate threshold
   and a favorable input direction in each pair, then repeat those gates
   on the independent cohort. Define material regressions prospectively:
   no extra aggregate completed responses, native retrieval dispatches,
   observable underlying retrieval attempts (present incomparable/unknown
   layers separately), or fallback/retries; no more than **5%** higher
   aggregate uncached input or median wall time and no attempt > **15%**
   slower than its matched control. No increase in recurring hands-on
   minutes; include one-time setup, review and maintenance in payback.
   Small samples support a screening decision, not a percentile or broad
   deployment claim.
5. **Stop or retain scope.** Stop on evidence loss, wrong version,
   permissions drift, unsafe egress, missing comparable measurements,
   nonactivation, negative break-even, or any mandatory gate becoming
   unattainable. Do not discard a failed attempt or rescue a candidate
   with unplanned source hints. Before adoption, establish a measured
   eligible denominator beyond the selected web-positive tasks and a
   positive conservative break-even over **90 days**, accounting for
   preparation, updates, fallback and verification in like units; separate
   parent usage from unobservable backend consumption. A favorable result
   qualifies only the evidenced task/client/version scope. Shared defaults,
   live pilots, package runs and deployment require separate approval.
   Record L1, L2 and L3 outcomes, failed runs, costs and decisions in the
   consolidated record.

**Current disposition:** E00 observation boundaries specified, not qualified
for new live use. E01 interface screened, effective backend behavior unknown.
E02 public source reachability and version labels verified; no matched timing
or workflow outcome. E03 parked. E04 range smoke only. No candidate has
cleared L2 or is ready for a live authorization request yet.
