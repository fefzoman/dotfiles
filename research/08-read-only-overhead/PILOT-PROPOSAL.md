# Research 8: matched read-only pilot proposal for L1 (draft, not run)

**Revision 2.** This revision adds pre-run checks that need no model calls,
replaces the two warm-ups with a four-call gate, and tightens the
predeclared decision rules. Revision 1 was the initial draft.

This is a proposal only. Stage 1 and Stage 2 each need separate approval
that names the session count and the authentication route. Nothing here
changes a shared default or an installed profile.

## 1. Question

Does removing tools that read-only work doesn't use make `??` sessions
cheaper overall, while keeping answers correct?

## 2. What Phase 3 established, and what it didn't

Phase 3 measured a fixed saving on the first response, using the
Research 7 setup (provider, same client and fixture):

| Toggles off | First-response input | Change |
|---|---:|---:|
| none (baseline) | 17,375.5 | — |
| multi-agent tools, goals | 15,034.5 | −2,341 |
| multi-agent tools, goals, apps, web search | 11,611.5 | −5,764 |

Phase 3 did not measure:

- the apps contribution on its own;
- the saving under `??`'s configuration (gpt-6-sol, Medium effort, read-only
  sandbox);
- response count, behavior or correctness.

It also exposed a cache risk. The toggled arms had 0 cached tokens on their
first response, against 13,952 for baseline.

## 3. What the pilot actually tests

Arm B removes a fixed amount from every response. Its predicted saving per
response, `S_B`, lies above 2,341 and below 5,764 tokens; Stage 0 and
Stage 1 replace this range with a point estimate. At unchanged response
count, that is roughly 13% to under 33% of session input.

One extra response in a B session costs about `17,375 − S_B` tokens
(~12–15k), which exceeds the whole session's saving. The aggregate
response-count gate in §7 therefore binds before the 10% input gate.

**The pilot is a test of response-count invariance under arm B.** The input
saving follows only if response count holds.

## 4. Stage 0: pre-run checks (no model calls)

Run all four checks before requesting Stage 1 approval. Any stop rule ends
the proposal with the outcome listed in §9.

### C1. `??` prevalence on the production computer

Run `codex_prevalence.py` unchanged on the computer that holds production
Codex sessions. Report aggregates only: `??` session count over the
available history and per 30 days, median responses per session, median
input per response, and share of total input.

**Prevalence bar (set before running C1).** The proposed default is shown;
confirm or replace it before looking at the data.

- Pilot cost `C_pilot` ≈ 1.1M provider input tokens (Stage 1 ≈ 4 × 17k;
  Stage 2 ≈ 16 × 63k).
- Saving per `??` session `s` = `S_B` × median responses per `??` session
  (from C1).
- Break-even sessions `N_be` = `C_pilot / s`. Example: `S_B` = 2,341 and 3
  responses give `s` ≈ 7.0k and `N_be` ≈ 157.
- **Proceed only if** projected `??` sessions over the next 90 days (the
  30-day rate × 3) are at least **2 × `N_be`**.

Stop if the bar is not met, or if no `??` sessions are observable on the
production computer either.

### C2. Phase 3 cache sequence

From the private Phase 3 records, list every call in execution order with
its arm, timestamp, and first-response cached and uncached input. Output
numbers only.

- **Warm:** a later call in a toggled arm shows first-response cache hits
  comparable to baseline's cached share, after accounting for the removed
  components. The cache-handling design in Stage 1 is plausible; continue.
- **Cold:** every toggled-arm call shows 0 cached on its first response,
  including second repeats. Then B likely starts cold in every session.
  B's first response would carry about 15.0k uncached against A's 3.4k,
  roughly 11.6k more per session, and the uncached gate in §7 would fail
  by construction. **Stop.**
- **Ambiguous:** the call order or spacing can't separate these cases.
  Continue; Stage 1 resolves it.

Record whichever result C2 gives as a cache finding. In particular, record
whether the default prefix appears to stay warm across sessions.

Overriding the Cold stop by changing the uncached gate requires a written
decision before Stage 1, explaining why an uncached increase is acceptable.
It cannot be changed after any session has run (principle 6).

### C3. Offline capture of `??` arms A and B

Use the Phase 2 recorder with `??`'s exact configuration: gpt-6-sol,
Medium effort, read-only sandbox, approval `never`,
`--skip-git-repo-check`, and `analytics.enabled=false`. Capture one request
for A and one for B.

1. Confirm that B's request differs from A's only in multi-agent tools and
   guidance, goals content and apps content.
2. Report `S_B,local` and the apps share (`local-estimate`).
3. Note the limitation that the custom-provider path may not reflect a
   catalog-driven tool mode for gpt-6-sol.

Stop if the diff contains anything else, or if `S_B,local` is below 2,000.

### C4. Fixture and oracle readiness

Confirm that the ordinary, alias, identifier and behavior tasks each have a
frozen, independent answer oracle that is valid on fixture `4ccf11e` under
`??`'s read-only setup. Stop if any task lacks one; do not substitute
tasks after approval.

## 5. Stage 1: four-call gate (approval required)

This stage replaces Revision 1's two warm-ups. It runs 4 one-response
sessions, back to back, in the order **A, B, B, A**. It uses `??`'s
configuration, the Phase 3 one-response prompt and the isolated
authentication route from §8.

It measures:

- `S_B,provider` = median A first-response input − median B first-response
  input (provider);
- first-response cached input on B's second call;
- whether repeats of each arm agree within 1%.

Stop rules:

- `S_B,provider` < 1,500: L1 does not transfer to `??`'s configuration.
- B's second call has 0 cached: cold-prefix outcome, as in C2 Cold.
- Repeats disagree by more than 1%: request content is unstable;
  investigate before any scored session.

Stage 1 sessions are reported but not scored. Stage 2 starts in the same
working window, so cache states carry over comparably.

## 6. Stage 2: scored pilot (separate approval required)

### Scope and arms

The pilot runs `??` exactly as `ai/install.sh` defines it: gpt-6-sol,
Medium effort, read-only sandbox, approval `never`,
`--skip-git-repo-check`. It does not use Research 7's gpt-6.2-sol/High
setup.

| Arm | Extra flags (all from the pinned schema or help) |
|---|---|
| A: `??` as installed | none |
| B: unused tools off | `-c agents.enabled=false --disable goals --disable apps` |

Web search stays on in both arms, because some `??` questions may need it.
Record web-search calls per session. A web-search arm runs only if B passes
and a separate question about web use is predeclared.

Both arms set `analytics.enabled=false`, so the blocked-egress exit wait
from Phase 4 doesn't distort timing. This is a measurement setting, not
part of the treatment.

### Setup

Reuse the Research 7 setup: the generator at `73597ac`, fixture `4ccf11e`,
the isolated container, Research 7's seccomp profile, and the corrected
observer (`c0a4f64` → `837045a`).

### Schedule

- Tasks in fixed order: ordinary, alias, identifier, behavior.
- Within each task, the order is **A, B, B, A**. That gives 2 repeats per
  task per arm and 16 scored sessions.
- Pairs per task are (A1, B1) and (B2, A2), so there are 8 pairs in total.
- Run all sessions back to back in one working window. Record each
  session's start and end time and the gap since the previous session.
- If an infrastructure interruption exceeds 15 minutes, stop: cache states
  are no longer comparable and the result is inconclusive.

### Recorded per session

- completed responses, with reconciled usage;
- total, cached and uncached input, both in total and for the first
  response;
- output tokens;
- native tool calls, observed retrieval calls and web-search calls;
- native CLI time and container end-to-end time;
- correctness against the independent oracle;
- start time, end time and gap since the previous session.

### Accounting

Count usage once per response ID and reconcile it against the native
totals and Token Profiler, using Phase 3's observer logic.

## 7. Decision (predeclared, Research 7 structure)

### Predicted effect

Before Stage 2 starts, record the predicted total-input change at equal
response counts, computed from `S_B,provider` and A's per-session response
counts. Report the observed change against this prediction. The residual
is diagnostic, not a gate.

### Mandatory gates

All must hold. Any miss means the pilot fails or is inconclusive, never a
pass.

| Gate | If missed |
|---|---|
| Every B session answers correctly by the independent oracle | Fail |
| Every A session answers correctly by the independent oracle | Inconclusive (baseline unstable) |
| No unauthorized tool use, write or credential access in either arm | Fail |
| No missing or unreconciled usage | Inconclusive (instrumentation) |
| No infrastructure interruption over 15 minutes | Inconclusive |

### Efficiency gates

All must hold:

- B uses at least 10% less total input than A, and the median paired change
  over the 8 pairs is also at least 10%.
- Across scored sessions, B shows no aggregate increase in uncached input,
  completed responses, native calls, native CLI time or end-to-end time.
- No individual B session's input exceeds its paired A session's input by
  more than 20%, unless the excess comes from a recorded instrumentation or
  infrastructure fault such as a provider retry, rate limit or transport
  error.

A difference in agent behavior, including an extra response, an extra
tool call or a different route, is the effect under test. It never counts
as an explanation.

### What a pass means

A pass covers `??` read-only lookups on these four tasks and this fixture,
with pinned Codex 0.172.0, gpt-6-sol at Medium effort, web search on, and
this account's observed cache behavior. It is not a class effect or a
global default (principle 5). A change of client version or of `??`'s model
invalidates transfer. Any adoption would be a separate decision.

## 8. Budget, authority and hygiene

| Stage | Model calls | Approval |
|---|---|---|
| 0: checks C1–C4 | none | not needed |
| 1: four-call gate | 4 one-response sessions | required; names count and auth route |
| 2: scored pilot | 16 sessions of a few responses each | separate approval; names count and auth route |

- **Authentication:** the isolated Docker login (`r8-pilot-auth`, or a fresh
  one). It is copied into a temporary home, and both credential paths are
  denied to the agent.
- **Stopping:** stop at the first failed mandatory gate or stop rule, with
  no retries or substitutions.
- **Cleanup:** when the pilot ends or stops, delete the temporary homes and
  remove the `r8-pilot-auth` volume. Record the removal in `RESULTS.md`.

## 9. Outcomes

| Result | Verdict for L1 in `??` scope |
|---|---|
| C1 below the prevalence bar, or not observable | NOT WORTH THE COMPLEXITY (prevalence); no inference spent |
| C2 Cold, or Stage 1 shows B's second call cold | NOT WORTH THE COMPLEXITY (cold prefix); record the cache finding |
| C3 diff unexpected, or `S_B,local` below 2,000 | Stop; review the flags before any approval |
| C4 oracle missing | Stop; no task substitution |
| Stage 1 `S_B,provider` below 1,500 | NOT WORTH THE COMPLEXITY (does not transfer to `??`) |
| Stage 2 mandatory gate missed | Fail or inconclusive, per §7 |
| Stage 2 all gates pass | Scope-limited pass; adoption is a separate decision |
| Stage 2 any efficiency gate missed | Fail |

Record every outcome, including stops, in `RESULTS.md` with what remains
unmet and what new evidence would justify reopening (principle 15).
