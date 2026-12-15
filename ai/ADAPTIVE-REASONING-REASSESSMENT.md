# Adaptive reasoning allocation: opportunity reassessment

**Disposition: continue prospective observation only.** RA01 excluded most of
the observed cost by design. It is not a logical prerequisite for every
reasoning-allocation question, but none of RA02, RA04 or RA05 clears the
[opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate)
on this evidence. Keep the sequence and the [research plan](ADAPTIVE-REASONING-PLAN.md)
unchanged. Research 7 remains incomplete; [RA01](RA01-READINESS.md) remains
deferred on its original eligibility and payback criteria.

**Scope and limit.** At most 15 minutes of desk investigation, one accounting
pass over the 13 already identified ordinary interactive CLI rollouts and at
most three targeted case reads. Matched the known rollout start anchors in the
two retained date directories; no new historical discovery or cross-profile
sweep. Selected the largest-input workflow, the only workflow with gaps over
30 minutes, and the largest remaining data-pipeline workflow. Stopped at
missing counterfactual and prevalence evidence. No inference benchmarks,
persistent instrumentation or configuration changes.

## What the cohort establishes

These are **observations**, not savings estimates. All 13 rollouts recorded
Codex 0.177.1, `gpt-6.2-sol` and Medium. Reconciled Token Profiler against
unique native response-usage IDs and their cumulative totals. All 445
responses reported a reasoning counter, including explicit zeros. Tool counts
are unique top-level native call IDs joined to results, not nested shell
operations or proof of tool success. The 42 completed user turns are not 42
independent workflows.

| Per-workflow metric | Total (13) | Min | Median | Max | RA01 lookup |
|---|---:|---:|---:|---:|---:|
| Cumulative provider input | 28,560,611 | 42,574 | 1,049,996 | 7,073,222 | 70,298 |
| Cache-read input | 27,396,480 | 35,584 | 990,976 | 6,924,672 | 47,104 |
| Uncached input | 1,164,131 | 4,942 | 60,000 | 244,984 | 23,194 |
| Completed responses | 445 | 4 | 23 | 84 | 4 |
| Top-level native tool calls | 403 | 3 | 22 | 76 | 3 |
| Recorded reasoning output | 24,216 | 0 | 1,188 | 6,832 | 0 |

The twelve workflows outside RA01 accounted for **99.75% of input**; ten
individually exceeded the lookup, and their median was about **1.26M** input
and **33 responses**. Three workflows accounted for 62.9% of all input.
Cache reads made up 95.9% of input. None of these are amounts of avoidable work
or equivalent to fresh-token spend. The cohort covers a short retained period
with no alternate effort arm or verified downstream engineering-time savings.

### Distinguishable decisions, not measured reasoning requirements

- **Document maintenance and verifier repair:** one rebuild workflow reached
  7.07M input through a rebuild, timeout diagnosis and a verifier fix. These
  three turns used 2.76M, 2.46M and 1.85M input respectively. Rebuilding to a
  known contract is a different decision from isolating a failure and changing
  verification code; neither makes the required checks optional. Across four
  similar rebuild requests on different working directories, cost ranged from
  42.6k to 7.07M at the same effort. Matching prompts alone did not establish
  matched scope, failure path or an intake-visible complexity label. Another
  rebuild used 5.30M in a single user turn, where a turn-boundary selector
  could not split the work without changing the interaction.
- **Pipeline changes:** a 5.60M-input workflow moved from requirements and
  planning to contract and pipeline edits, deployment follow-up and a source
  path correction. The late correction makes early resolution of source
  semantics a plausible candidate. It does not establish that the correct
  evidence was accessible and sufficient earlier, or that a different
  effort would have changed the outcome. Runtime tracing, edits and
  verification often occurred in the same turn; native usage can be joined
  to turns here, not reliably to those finer phases.
- **Long operations workflow:** one of 13 had three response gaps over
  30 minutes. The response after a roughly 55-minute gap read most of its
  input from cache; after the roughly 99- and 537-minute gaps, the responses
  were fully uncached (40,629 and 48,839 input). No native compactions were
  recorded in the cohort. The gaps are not verified resumes or evidence
  of cache expiry. All were at Medium, with changing task state.

These distinctions identify what must be resolved—evidence ambiguity,
runtime selection, verification and continuation—not how much model reasoning
any phase needs. Neither a small reasoning counter nor a short user prompt
proves a phase can safely run at lower effort.

## Can any field qualify without RA01?

| Field | Independent hypothesis and native control | Why the opportunity gate does not pass |
|---|---|---|
| **RA02 — task complexity** | Yes in principle. The plan already allows a well-measured task contrast to qualify independently. A launch-time Medium/Low comparison could hold dependency depth and verification fixed and vary evidence ambiguity in one matched task family. No mid-task transition is needed. | The expensive workflows mix scope, risk, failures and context, and the rebuild spread occurred at the same setting. There is no independently validated, intake-visible classifier for the costly decisions, no measured prevalence for the proposed contrast, and no credible estimate of savings after classification and misrouting. |
| **RA04 — context and lifecycle** | Yes in principle. A same-history effort comparison inside a controlled gap or context stratum can establish its own fixed-effort reference; an exact standalone lookup is not causally necessary. Use native continuation without changing the compaction or prompt policy. | High cached input and two cold follow-on responses in one workflow establish cost, not effort-controllable waste. No repeated matched continuation with equal history and required evidence was observed. Cache carryover, rewarming, repeated reads, recovery and effective local resume settings remain unqualified for a treatment. |
| **RA05 — phase allocation** | Yes in principle. A fixed-Medium baseline and one explicit, naturally occurring decision boundary could test a native next-turn schedule without a successful RA01 experiment. Compare the staged schedule with both a staged fixed control and ordinary unsplit execution before claiming net gain. | Observed phases are not a recurring supported trigger with known error rate. No independent evidence shows a switch would have prevented a specific correction or verification round. In-turn boundaries would require extra turns; prompt/cache effects, saved-setting carryover, human switches, final verification and recovery are not priced. A boundary observed after failure is not a prospective selector. |

The [native control evidence](ADAPTIVE-REASONING-PLAN.md#operational-baseline-and-native-controls)
supports launch-time selection, and documents next-turn control on some
surfaces. It does not attest provider-effective effort or validate switching
on the ordinary local surface with equivalent permissions, context and
observer coverage. Adding a remote route or controller is not an eligible
substitute. **L1:** plausible interfaces; no new mechanism qualification.
**L2:** no demonstrated equivalent net benefit. **L3:** untested.

**Counterfactual scale, not payback:** at the plan's hypothetical 5,000 net
input tokens saved per eligible workflow, the screen ceilings alone require
500 eligible RA02 workflows, 1,200 for the full short/long RA04 design's
screen, or 400 for one RA05 schedule screen within 90 days. The full
contrast ceilings require twice those counts. The cohort's arithmetic
average is 64,181 input tokens per recorded response: one added transition
response at that size would more than erase a 5,000-token saving if everything
else stayed equal. Neither figure forecasts transition cost, eligible volume,
cache economics or engineer time. No candidate has both a measured recurring
decision and a credible positive net benefit.

**Next evidence:** when ordinary work naturally exposes an ambiguous owner,
a long-gap continuation or a consequential phase boundary, retain the already
available private reference, what was knowable before the decision, required
checks and comparable unaffected cases. Use the existing bounded prospective
tally to measure frequency and cover missing cases; do not start a monitoring
program. Revisit sequencing only when one specific field has a credible
native counterfactual that preserves those obligations and can repay the
experiment on its own.
