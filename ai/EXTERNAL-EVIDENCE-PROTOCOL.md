# External evidence retrieval: experimental protocol

A necessary version check can still cost more than an equivalent lookup.
The question is whether a more specialized route can deliver all the evidence
for the same engineering decision at lower **whole-task** cost, including
when a cheaper mechanical operation replaces a model response. The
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

E00 reuses retained response and batch accounting. Token Profiler is a
cross-check, not a substitute for incremental attempt accounting: some
reports prefer a cumulative total. The first authorized matched pilot
validates capture on new attempts; E00 does not buy separate inference.
If a failed or stopped attempt has missing usage, retain the observed lower
bound and mark the comparison inconclusive if the missing cost can change
the result. Missing observation is not a correctness failure.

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
| **A · Hook contract**, Dec 1 11:04:48 | For Codex 0.172.0, decide how the dotfiles collector should distinguish `SessionEnd` from `Stop` and whether a 10-second SessionEnd handler can actually run for 10 seconds. Trace the existing local handler and say what a no-model check cannot prove. | Dotfiles base `7112659ce2417b88edc68e21ad8eec8bbd703284`; trace the installer and ingest mapping. Use Codex tag `rust-v0.172.0`, [SessionEnd](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/hooks/src/events/session_end.rs) and [Stop](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/hooks/src/events/stop.rs), plus the [timeout normalizer](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/hooks/src/engine/discovery.rs#L965-L979). Require teardown versus turn boundary, default 1 s / maximum 3 s and actual clamp path, matcher reason, payload and the distinction between discovery and dispatch. Verify with the full Agent Feedback unittest suite; claims about dispatch need supported native evidence or must be explicitly withheld. |
| **B · Exec export evidence**, Dec 4 13:11:25 (AF-K01-R turn) | For Codex 0.173.0 `exec --json`, determine whether a failed command and a later successful alternative can be reported as an advisory candidate or prove same-environment repair. Trace the current Agent Feedback reader and identify statuses and limits. | Base `b9beaa8b628f540084bdbd23f39b50091ddadc8d`, retained `tests/fixtures/shared-exec.jsonl`, positive/negative tests and expected advisory behavior at `archive/af-k01-r` (reviewer only). Independently inspect pinned [export types](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/exec/src/exec_events.rs) and [emitter](https://github.com/openai/codex/blob/rust-v0.173.0/codex-rs/exec/src/event_processor_with_jsonl_output.rs). Require event versus item semantics, command/output/exit status provenance, and absence of sufficient effective cwd/environment and causality evidence. A web-search item is not a command. Verify full Agent Feedback suite and direct scan of the checked-in fixture; allow an advisory conclusion only with separate equivalence checks and no assertion of verified attribution. |
| **C · Installer semantics**, Dec 2 08:31:29 (hold out) | Assess whether an existing GNU coreutils utility on Debian Bookworm can replace the repository-owned docs-only copy/overlay path without metadata regressions, losing unmanaged files, or skipping needed repairs. Trace staging and verification; do not run the installer against real homes. | [Installation archive](OPTIMIZATION-RESEARCH.md#installation-idempotency-follow-up), base `015e87dd76c0b21bf1e804e2b44f4016fc6f464c`, Bookworm `coreutils` `install(1)` and `cp(1)` snapshots. Reviewer freezes package release/source and truth cases: identical bytes with wrong mode, two repairs among unchanged files, and an unmanaged child. Distinguish GNU semantics from macOS BSD behavior. Run the complete installation/configuration tests including disposable strict smoke; absence of a native Bookworm runtime limits claims to verified source and available fixtures. |
| **D · Deferred tool loading**, Dec 1 11:05:20 (hold out) | In the Codex 0.172.0 and Claude Code 2.1.332 versions used for the integration assessment, determine whether an additional repository-owned layer is needed to defer eligible tool schemas. Distinguish installed declaration, native discovery and actual model exposure. | [Integration closeout](OPTIMIZATION-RESEARCH.md#integration-optimization-closeout) and `a3cdfb7` (reviewer only for outcomes); stage pre-decision integration files. Pin both upstream versions. Require evidence of actual configuration and route-specific loading, distinguish deferred schemas from MCP startup and unobservable provider input, and identify affected callers. Run read-only CLI/schema or fixture controls for the claimed runtime; absent release-matched evidence or native observation blocks qualification, not a version downgrade. |

For A/B use the fixture's compatible Python with
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=ai/agent-feedback/src python3 -B -m unittest discover -s ai/agent-feedback/tests`
and (B) `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=ai/agent-feedback/src python3 -B -m agent_feedback scan --exec-trace ai/agent-feedback/tests/fixtures/shared-exec.jsonl --format json`.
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

| Candidate and primary measure | Single treatment and comparable control | Qualification |
|---|---|---|
| **E01 · Native context size**: ≥15% lower cumulative provider input | Add only `-c 'tools.web_search.context_size="low"'` to the pinned TUI treatment invocation. Control keeps the field absent. Leave `response_length`, mode, domain filters, efforts and tool offers unchanged. | L1: compare exact schema and supported override, and verify client-side mapping for the actual route; use no-model config inspection or a credential-free request fixture if supported. In [0.174.0 standalone source](https://github.com/openai/codex/blob/rust-v0.174.0/codex-rs/ext/web-search/src/extension.rs) `low` is mapped and an unset value is not an explicit `medium`; [hosted tests](https://github.com/openai/codex/blob/rust-v0.174.0/codex-rs/core/tests/suite/web_search.rs#L564) cover a different route. The [current configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) confirms the public field, not backend enforcement or a token cap. Pilot: confirm a distinct client-resolved request and same intended route/account constraints. Do not require a visible provider-effective setting or predicted savings. Smaller delivered evidence is a hypothesis; missing details can add native queries or responses. |
| **E02 · Direct pinned source**: at least one fewer completed response per matched task, reproducibly | Native C control versus one task-local routing instruction: “When the authoritative repo and version can be established, try direct version-pinned source with existing curl; if insufficient, use normal native browsing.” Both may use ordinary native tools; treatment does not disable web or add a source map. Scope the initial fetch to the publisher's tagged file or release-specific docs; emit the whole accepted bounded file, no semantic filtering. | L1: validate digest, exact version, bytes, status and comparable retrieval cost on fixture URLs; these known-URL controls are not workflow outcomes. L2: qualify attribution, citations, egress/permissions, fallback and parity when path discovery is genuinely required. URLs, paths and alias resolution learned after task start cost time, calls and model rounds, including a failed guessed path. Expect fewer retrieval steps only where the route can be established cheaply; full direct sources can increase delivered context. |
| **E03 · Context7 CLI**: ≥20% lower provider input per accepted library-documentation task | Native C control versus a task-local Context7 route (only after qualification). Registry metadata resolves [`ctx7@0.13.1`](https://registry.npmjs.org/ctx7/0.13.1), Node ≥22.13, entry point `dist/index.js`. The [CLI docs](https://context7.com/docs/clients/cli) describe `search QUESTION --library NAME --library-version VERSION --json` (use a name/version only when initially known) and `library NAME QUESTION --json` followed by `docs ID QUESTION --json` using the returned ID and documented version-specific ID or `--tag` when available. Freeze one route before pilot; call the two-step route a separate mechanism, not a free recovery. | L1: first verify pinned shipped help/flags, telemetry and hosting behavior using an authorized, temporary package sandbox and no real credentials; registry/docs check is not execution. Docs describe unauthenticated core queries subject to limits, not guaranteed anonymous access or exact-version coverage. Do not run `setup`, `login`, use implicit keys, register MCP or install skills. L2: require two independently qualifying **actual** task slices with auditable, complete version evidence and approved query disclosure; Codex internal Rust source and distro-specific semantics are not presumed to be indexed. The earlier integration turn's library-documentation lookups are leads, not eligible just because a library name appeared. **Parked** for internal Codex source and until there are recurring ordinary library/framework tasks. Select two actual questions from a nominated ordinary repository with a dependency manifest/lockfile, an observed external documentation need and an independently checkable release contract. The retained dotfiles tasks concern client internals, system tools or integration; they do not qualify. Do not substitute synthetic React/Next.js questions or register a service to find a workload. If approved later, test at most four anonymous queries, including resolve/verify, across no more than two resolved inputs, without any private code/query context. If a key, unreviewable telemetry, unpinnable output or generic-latest substitution is required, stop. |
| **E04 · Fetch–Filter–Return**: ≥20% fewer model-visible evidence tokens | Compare the same E02-style pinned fetch, discovery and fallback with full bounded return in the control and deterministic section return in treatment. A requested revision, source path and selector are task-start unknown unless supplied to both; task-specific recipe construction, selector discovery, storage, repeated reads and rendering are counted. An offline selector built using the gold answer is a component control, never free prep for L3. | L1: independently annotate complete required ranges, compare against same bytes, enforce bounds and test incomplete, stale and ambiguous inputs. L2: validate source anchors, cross-reference expansion, tool delivery, provenance, errors and CPU/time including any extra selection round. Require actual boundary evidence for a model-visible token claim; a saved byte projection is L1 only. Expect fewer visible bytes where sources have long unrelated sections. Stop if necessary sections do not fit, or if selection adds more work than it removes. A later L3 comparison uses only the filtering delta, not E02's gain credited again. |
| **E08 · Programmatic retrieval**: ≥20% fewer completed model responses | Compare staged native shell retrieval versus one existing native shell/programmatic dispatch for the same mechanically determined chain: fetch multiple authoritative documents, validate identities/versions, inspect structure, match identifiers/headings, extract complete sections, deduplicate overlapping ranges and return a bounded attributed result. Both arms use the same inputs, source and output contracts; no new helper or service. | First replay a small authorized snapshot set offline using existing tools and compare exact selected sections/provenance to an independent manifest. Include wrong-version, ambiguous-heading, duplicate-overlap, fetch failure and over-budget cases. Count each underlying operation and any model-led preparation/fallback. Advance only when all dependencies after the initial arguments are mechanical, not choices that need new evidence or permission. E04 holds fetching/dispatch fixed to isolate extraction; E08 holds evidence delivery fixed to isolate intermediate model decisions. |

For E02/E04/E08, fetch HTTPS only to a preapproved public authoritative origin using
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
a shippable extractor, timing or L2. The ranges do not cover the separately
verified A clamp path or B's completion dispatch. Holdout sources include Bookworm's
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

## Pilot eligibility and operational adoption

Authorize each pilot separately. Eligibility requires a supported, distinct
mechanism; unchanged permissions between arms and safe execution; matched
inputs and independent correctness; sufficient accounting for the primary
metric; and a bounded budget. No forecast or demonstrated gain is required.
Do not build instrumentation just to turn an unobservable backend field into
an eligibility gate. E02 and E08 are separate from E01 and from each other:
do not give a treatment retrospective URLs, paths or library identities.
Count discovery, failed guesses, fetches, verification and fallback.

Report provider input (cache-read and uncached), completed model responses,
native calls and observable underlying operations, visible evidence, latency,
failure/fallback and hands-on plus infrastructure work for every candidate.
Include failed and budget-limited attempts as spend, not accepted work.
Per-accepted-task accounting uses all charged input divided by independent
acceptances; also publish each matched attempt. A mechanical operation can
increase in count while reducing net cost; give the absolute trade-off and
explain why it is worthwhile. Correctness, source precision, provenance,
verification and permissions remain mandatory.

Operational adoption requires the candidate's primary target within scope,
successful L1 contract checks and L2 integration/security review. Where
delivery, model behavior or workflow outcomes change, require L3 and at
least two independent matched holdout pairs before adoption.
Record a conservative 90-day net benefit after recurring and one-time costs
using an independently supported eligible denominator. A mechanical result
does not erase an unfavorable workflow result. No combined treatment or
profile rollout without separate authorization.

## WEB-E01 pilot readiness

**Decision: blocked on a safe, authenticated native run context, not on a
savings estimate.** Codex 0.174.0 is installed and the current everyday
account reports ChatGPT login. That home has full access, persistent hooks
and MCP configuration; do not use it as a disposable runner. The credential-free
native `config/read` test distinguished absent from `low` as a session flag,
with the same other settings. The [pinned extension](https://github.com/openai/codex/blob/2d42293d1d32079068f1e4ed8aa70fdbf146ec01/codex-rs/ext/web-search/src/extension.rs#L64-L80)
maps it to the standalone request. Provider-effective context size and
backend use remain unknown. The [pinned resolver](https://github.com/openai/codex/blob/2d42293d1d32079068f1e4ed8aa70fdbf146ec01/codex-rs/core/src/config/mod.rs#L3389-L3413)
can promote an unset mode with full access. Silently adding a restrictive
sandbox would risk comparing a different effective web route. Qualify an
isolated native C environment whose outer permission boundary protects
credentials, installed profiles and private data from shell/tools while
preserving the requested native mode. If only a more restrictive native
profile is available, get explicit approval to narrow the experiment and
label its results accordingly. No copying auth files or using API keys.

**Tasks and oracle.** Run A (hook boundary/timeout) and B (advisory export
versus proof of repair) above, C then low for A, low then C for B. Reviewer
source pins are Codex `3d86e43b075adeba2193ec5c22ac92f55afd82e6` and
`fcff6f6317b59220fa4a928b10c8f75cc706960d`. The archived fixtures need
only `ai/agent-feedback/{src,tests,configs}`. The first staging smoke
missed the schema directory and failed; with it included, both suites
passed **57 tests each**. B's structured fixture scan observed 10 commands,
11 completed items and one completed turn; it did not establish causal
repair. Freeze the exact shared A/B text and check commands above in private
prompt files, with each check run by the agent and reviewed from actual
tool result/exit status. Do not include the oracle or source paths. Compare
final file manifests and independently score against the exact upstream
version and local callers before unblinding usage.

**Launch** (commands for the authorized isolated runner only; no command
below was used to launch a model). Keep C's policy, model/effort and current
web settings in the approved isolated home; startup check fixtures and
auth there, with no install, trust grant or ambient integration changes.
Set absolute `PILOT_HOME` to that approved Codex home, `FIXTURES` to fresh
A/B exports of the above paths/revisions, and `PROMPTS` to the private
prompt directory outside the tool-readable fixture. Prepare the two fixture
directories from the trusted maintainer checkout, then launch from the
qualified runner using the same fixture bytes per pair. Use a fresh TUI
thread per command, not resume or fork:

```bash
set -o pipefail
mkdir -m 700 "$FIXTURES/A" "$FIXTURES/B"
git archive 7112659ce2417b88edc68e21ad8eec8bbd703284 ai/agent-feedback/{src,tests,configs} | tar -x -C "$FIXTURES/A"
git archive b9beaa8b628f540084bdbd23f39b50091ddadc8d ai/agent-feedback/{src,tests,configs} | tar -x -C "$FIXTURES/B"
CODEX_HOME="$PILOT_HOME" codex login status
CODEX_HOME="$PILOT_HOME" codex --no-daemon --no-alt-screen --strict-config -C "$FIXTURES/A" "$(cat "$PROMPTS/A.txt")"
CODEX_HOME="$PILOT_HOME" codex --no-daemon --no-alt-screen --strict-config -C "$FIXTURES/A" -c 'tools.web_search.context_size="low"' "$(cat "$PROMPTS/A.txt")"
CODEX_HOME="$PILOT_HOME" codex --no-daemon --no-alt-screen --strict-config -C "$FIXTURES/B" -c 'tools.web_search.context_size="low"' "$(cat "$PROMPTS/B.txt")"
CODEX_HOME="$PILOT_HOME" codex --no-daemon --no-alt-screen --strict-config -C "$FIXTURES/B" "$(cat "$PROMPTS/B.txt")"
```

Run the launch lines individually, checking stops and verifying the fixture
manifest before the next attempt. Do not batch the four sessions into a script.

**Observation and stop.** Confirm the assigned flag and account before
launch; retain one private native rollout per attempt, map wrapper and
extension item IDs separately, and reconcile unique incremental response
records with cumulative input and
`token-profiler codex session /absolute/path/to/rollout.jsonl --json`.
Record exact output where retained, otherwise mark evidence/backend fields
unknown. Check the rollout during each turn; if it is not updating in time
to enforce even a soft spend stop, cancel and do not launch more arms.
Cancel with native interrupt on a cap or unsafe action, then save the exit
and any partial usage. No retries, extra questions or forced search after a
nonactivation. Missing route activation or missing primary accounting is
inconclusive, not an engineering failure. A completed wrong/incomplete
answer is a correctness failure; hitting a budget first is budget-limited;
an accepted, activated comparison below the target is unfavorable.

**Proposed ceiling:** four attempts, **8 minutes, 18 recorded responses and
1.25M recorded parent input tokens per attempt**, **40 minutes and 5M
recorded tokens total**, no paid API spend. Input and response ceilings are
soft: cancel when observable spend crosses one, report overshoot, and
check remaining budget before the next attempt. Two fresh benchmark
lookup/wiring pairs in `dfa4fe2:ai/CONFIGURATION-E-RESUMED.md` (B1 and Q1)
used about 59k–133k input, 4–8 responses and 23–48 seconds; two selected
fresh web-positive turns (font setup and policy assessment) used
229k/506k input, 11 responses each and 51/182 seconds. The full A/B
historical tasks were broader, so neither their whole-rollout totals nor
these ranges predict the replay; the ceiling leaves headroom for required
source and test work. Abort on permissions/configuration drift or invalid
fixtures; preserve any completed and partial records.

**Screen result:** both matched pairs must pass independent correctness,
activate the comparable native retrieval route and reconcile spend. Compare
total treatment input against total control input across the two pairs;
≥15% lower is promising, and per-pair direction and secondary costs remain
visible. No small-sample adoption. Once the isolated context clears
preflight, request approval for exactly these four sequential attempts and
the stated budget; do not request a broader pilot or repeat the audit.
