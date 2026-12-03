# Configuration E: adoption decision

**Retain Configuration C and reject E for operational adoption.** Preparation
recovered the historical treatment and reproduced its prompt composition, but
the supported native runner could not enforce or fully account for the
experiment's input ceiling. No live comparison was launched. The historical
shared-edit result is credible in its original fixture, not a replication or
an estimate of savings in today's workload. No active profile was changed.

## Treatment and protocol

The control was maintained C at `2eacee4ca30ba1653e803b58eb94afba276b80b4`.
As in the original runner, replace exactly one line matching
`(?m)^- Route retrieval: [^\n]+` in [`__AGENTS.md`](__AGENTS.md) with the
single line from `6ddc478:ai/hooks/benchmark-e-policy.txt`, preserving the
original line ending and the rest of the file. The exact replacement is:

```text
- Route retrieval: named source → bounded read; known name → scoped exact `rg`, not a file inventory; unknown behavior → scoped `smart-read search QUERY --lexical`. Serialize Smart Read queries sharing a workspace cache. Locate boundaries with definition hits or `smart-read outline FILE`; read the complete relevant implementation and error paths, not unrelated file contents. Use ast-grep for unresolved syntax and local LSP for unresolved symbol identity; skip either when cheaper evidence is conclusive. Group related file/range or caller lookups in one command when practical. Reuse unchanged results; expand only to answer a named gap, and stop when the answer, or the implementation, callers, wiring and checks needed for an edit, are established.
```

Full-policy SHA-256: C `64deafa8753be3b8b3200b69fd2665386de68e79a3ef18b213ea2042157ae750`;
E `adc2cf87b56c45baf4b670a51168bc7059c93e55b1ef3ee0b7d77723fe299612`.
The maintained C policy bytes also match the historical C file at `6ddc478`.

The pinned native Codex 0.172.0 offline prompt probe included the maintained
developer base, global policy and disposable project policy once each in
both arms. Rendered inputs matched after normalizing the replacement and
native message IDs/timestamps. No other policy or runtime change was made.
E keeps the separate shared-edit, trust-boundary, required-check, permission
and indexing clauses. In the replaced bullet it drops C's explicit
“Respect explicit modes”, `--path` example and standalone instruction to read
relevant validation, though it still calls for scoped search and complete
relevant implementations and error paths. The maintained base still
requires following applicable instructions and preserving validation. This
is a coverage difference to test, not proof of a behavior failure or of
equivalence. No compensating wording was added to E.

The decision rules were fixed before any model call:

| Stage | Design and gate |
|---|---|
| 0 | Require intact obligation and permission boundaries, task-specific independent oracles, final-state observation, and an enforceable budget that includes incomplete and failed attempts. Do not launch on a missing mandatory gate. |
| 1 | Six distinct shared edits across at least two independent repositories: two direct-caller, two indirect-wiring, two validation/regression/ordered-verification contracts. Alternate C/E and E/C within each two-task stratum. |
| 2 | Nine pairs: three behavior investigations, three exact/structural/symbol lookups, three localized edits. Alternate arm order across the nine, with both orders represented in each class. No stop for an unfavorable secondary metric alone. |
| 3 | At most three additional pairs, each specified before launch and justified by a decision it could change. No thresholds or treatment changes. |
| Matching | Fresh isolated native sessions and identical task, snapshot, model, effort, service tier, tools and permissions within each pair. Cold local caches for both arms; record, do not assume, provider cache warmth. No P2, P3, F, profile trimming or effort change. |
| Adoption | At least 10% aggregate and 10% median paired input reduction; five of six shared-edit pairs improve for shared adoption; no unresolved individual input regression over 20%. Neither responses nor calls may rise over 5% aggregate, and at least one must fall by 10%. Preserve all engineering, correctness, final verification and security gates. No weighted regression at W=1–5 in scope and positive lifecycle net benefit. |
| Broad scope | No material aggregate class regression, at least two of three initial pairs improve in each broader class, and positive results in a representative mix. A cross-client default would also need a separately bounded Claude block. |
| Ceiling | 15 planned pairs, three resolution pairs, 36 total native session attempts and 6,000,000 cumulative benchmark-input tokens, including failures. Stop before a launch whose maximum spend cannot be bounded within the remaining budget. |

Repository screening found portable software in the dotfiles baseline and
an independent Raspberry Pi repository (`bac739867af2849d075a37ab197828e214ca5521`):
its common C implementation and host/protocol contract have offline build
targets; physical GPIO checks do not qualify. Linux fieldnotes
(`def5f2e81ee9d39bc5bb1d9472f35ba5f34ae48a`) is a separate read-only workload
candidate, not a tested shared-edit substitute. The budget gate stopped
preparation before freezing a task roster, per-task oracle, service tier or
session-level schedule. These snapshots identify candidates, not results.

## Why the experiment stopped before launch

The maintained [runner](hooks/benchmark.py) rejected the installed host
Codex 0.173.0 at its 0.172.0 version gate. That was not the decisive block:
the retained Linux ARM64 0.172.0 image ran the offline composition check,
the pinned container sandbox passed a no-egress probe with the archived
seccomp profile, and the isolated login passed a no-egress status check.
Login status does not prove live entitlement, model or tier availability.

The runner limits *session attempts* and wall time. Codex `exec` in the
pinned runtime exposes no cumulative-input budget or per-session request
count limit in its help. The runner gets its Codex total from
`turn.completed`, after requests have already executed. The archived native
launcher and Token Profiler can reconcile recorded, completed responses;
neither provides an upper bound on the next session or a receipt for usage
never persisted. An offline `thread.started` / `turn.failed` control returned
missing input/cache/output counters, not zero. Conversely, the archived
Research 7 rejected edit that *did* complete natively recorded 155,381 input
tokens; rejecting an engineering result does not erase its spend.

Six million allows 200,000 input tokens per session on average across 30
sessions, or 166,667 across 36. The historical eight sessions averaged
118,357, but the maximum was 191,396 on a small fixture and neither figure
bounds an independent workload. A check between sessions, a timeout or a
prompt asking the agent to stop cannot enforce the ceiling or recover missing
usage. Without a supported pre-spend bound and complete failure accounting,
the six-million ceiling could not be validated. No live session, calibration
or failed live attempt was charged to this experiment: **0/36 attempts and
0 benchmark-input tokens**. No new observer, wrapper or middleware was added.

The corrected [verification observer](hooks/benchmark_oracle.py) preserves
ordering, nonempty success and invalidation after possible writes in its
fixture. Its automatic focused-check recognizer is specific to
`test_api`/`test_queueing`; using it unchanged for arbitrary repository
suites would not certify ordered verification. An independent task oracle
and review of native start/finish events and final diffs would be needed
for such commands. None of the new edit, caller/runtime, final verification
or security outcomes was exercised. Phase 1 completed **0/6** pairs; Phase 2
completed **0/3** behavior, **0/3** lookup and **0/3** localized-edit pairs;
Phase 3 used **0/3** resolution pairs. These are unmeasured, not failed pairs.

Repository checks are separate from those missing task outcomes. The full
unittest run passed (245 discovered, three optional SQL skips) with inherited
Codex identity markers removed; nine Smart Read preview cases passed via the
archived fixture adapter with its fallback-path patch updated in memory
because pytest was unavailable. Strict toolchain smoke passed 50 checks
without model or API requests. These checks did not test live arm behavior.

## Historical evidence and cache sensitivity

The [previous verdict](OPTIMIZATION-RESEARCH.md#original-abc-e-and-f) and the
archived pilot remain unchanged. The following are the retained per-pair
results, not new trials. All eight sessions were correct; all four edits
added relevant regression coverage and ran the mandatory suite after the
final edit. All figures are C → E; process time is not end-to-end latency.

| Historical pair | Cumulative input | Cached input | Uncached input | Responses / calls | Process s |
|---|---:|---:|---:|---:|---:|
| Behavior 0 | 73,236 → 54,359 | 63,232 → 45,184 | 10,004 → 9,175 | 4/4 → 3/2 | 14.57 → 13.62 |
| Behavior 1 | 57,149 → 77,034 | 46,976 → 70,912 | 10,173 → 6,122 | 3/3 → 4/4 | 11.90 → 13.68 |
| Shared 0 | 191,396 → 145,423 | 181,376 → 127,872 | 10,020 → 17,551 | 9/18 → 7/14 | 34.47 → 32.01 |
| Shared 1 | 186,236 → 162,020 | 169,600 → 141,312 | 16,636 → 20,708 | 9/21 → 8/18 | 38.00 → 32.13 |

Shared edits showed **−18.59%** cumulative input, **−16.67%** responses,
**−17.95%** calls and **−11.51%** process time, with **+43.53%** uncached
input. Behavior input rose **0.77%**, including an individual **+34.80%**
regression. The archived manual audit found shared-edit broad inventories
**2 → 0** and post-sufficiency discovery **2 → 1**; overlapping retrieval
stayed **2 → 2** and unnecessary full-worker reads **1 → 1**. Behavior
post-sufficiency discovery was **5 → 3**, overlap **3 → 1**. Required
caller, untracked-consumer, dependency and test evidence was not counted as
waste. An Agent Feedback scan of the retained exec exports reconciled 84
native calls and 946,853 cumulative input across both arms; its flags are
not a substitute for the independent audit. The archive reports captured
output, not proof of what remained model-visible at each turn. The accounting
does not attribute the response-count change to any one retrieval decision.
Reasoning and comparable end-to-end latency are not separately established.

For `cached + W × uncached`, these are historical E-vs-C changes. Break-even
solves `Δcached + W × Δuncached = 0`; it is not a pricing or quota model.

| Historical scope | W=1 | W=2 | W=5 | W=10 | W=20 | Break-even W |
|---|---:|---:|---:|---:|---:|---:|
| Behavior 0 | −25.78% | −23.67% | −19.60% | −16.13% | −13.15% | None at W≥1 |
| Behavior 1 | +34.80% | +23.52% | +3.76% | −11.15% | −22.79% | 5.91; improves above |
| Shared 0 | −24.02% | −19.09% | −6.85% | +7.74% | +25.44% | 7.10; regresses above |
| Shared 1 | −13.00% | −9.93% | −3.14% | +3.70% | +10.58% | 6.95; regresses above |
| Behavior aggregate | +0.77% | −2.57% | −8.77% | −13.75% | −17.85% | 1.21; improves above |
| Shared aggregate | −18.59% | −14.49% | −4.91% | +5.54% | +17.00% | 7.05; regresses above |
| Both classes | −13.62% | −11.26% | −6.08% | −0.93% | +4.19% | 11.29; regresses above |

Cache weighting does not erase the historical shared-edit signal over W=1–5,
but reduces the margin at W=5 and reverses it in both higher sensitivity
scenarios. Whether the uncached increase persists is unmeasured. Historical
and current evidence were not pooled.

## Net benefit over 90 days and twelve months

The retained short-window cohort contains 75 terminal-attested Codex turns in
14 sessions: 14 investigation, eight verification, eight maintenance, one
generic edit and 44 without a task label. Neither a terminal event nor the
generic edit label establishes a completed eligible shared edit. This narrow
mixed-purpose sample cannot establish an operational arrival rate. Use a
conservative lower bound of zero eligible tasks and upper bound of all
completed engineering tasks; assume no credit for unclassified workloads.

For horizon `H`, let `F(H,W)` be new weighted-input costs for investigation, all benchmark
attempts, adoption/configuration and fixed maintenance/verification; let
`a(W)` be variable activation and verification overhead per eligible task.
With credible per-task weighted saving `s(W)`, expected net over the horizon
is `eligible tasks × (s(W) − a(W)) − F(H,W)`. For a positive denominator, break-even
is `F(H,W)/(s(W) − a(W))` eligible tasks, or that count divided by the eligible
arrival rate for the recovery period. For a selective scope with prevalence
`p > 0`, divide the eligible-task requirement by `p` to get total workload.
Track operator time separately with the same arithmetic in minutes; do not
convert it to tokens. Selective activation would add an explicit per-session
choice and policy/version verification; no mechanism was qualified or
installed and those costs cannot be assumed zero.

As a sensitivity example only, the old shared fixture saved 35,094.5 input
per edit at W=1 and 11,888.5 weighted input at W=5. At those rates, spending
6 million units in the corresponding metric would take at least 171 or 505
eligible edits respectively, even with no activation, adoption or maintenance
cost. That is roughly 13.3 or 39.3 eligible edits per week over 90 days, or
3.3 or 9.7 per week over twelve months. At W=5, six million *unweighted*
benchmark tokens could cost as much as 30 million weighted units if entirely
uncached, raising the illustrative break-even to 2,524 eligible edits. At
W=10 and 20 this historical shared-edit saving
is negative, so no volume recovers a positive fixed cost at those weights.

New investigation and local preflight work was incurred; complete provider
usage and engineering time for it are not reconciled here. New benchmark,
adoption, activation and ongoing E costs were not incurred. Prior research
expenditure is excluded. With no validated saving or positive lower bound on
eligible volume, neither horizon supports positive expected net benefit for
E. There is no validated adoption scope, including for selective Codex use;
no Claude block was warranted. The stop is an observation and budget outcome,
not a finding that E regresses on independent tasks.
