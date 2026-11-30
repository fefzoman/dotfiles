# Research 8: matched read-only pilot proposal for L1 (draft, not run)

**This is a proposal only.** Running it needs separate approval that names
the session count and the authentication route. It changes no shared
default or installed profile.

## Question

Does removing tools that read-only work doesn't use make `??` sessions
cheaper overall, while keeping answers correct?

Phase 3 showed a fixed saving per response (`provider`, first response,
same client and fixture):

- −2,341 tokens with multi-agent tools and goals off;
- −5,764 tokens with apps and web search also off.

It also showed a risk: the toggled prefixes had no provider cache hits on
their first response. Phase 3 said nothing about response count, behavior
or correctness, which is what this pilot measures (principles 2 and 11).

## Scope and arms

The pilot runs `??` exactly as `ai/install.sh` defines it: `gpt-6-sol`,
Medium effort, read-only sandbox, approval `never`,
`--skip-git-repo-check`. It does **not** use Research 7's
`gpt-6.2-sol`/High setup.

| Arm | Extra flags (all from pinned schema or help) |
|---|---|
| A: `??` as installed | none |
| B: unused tools off | `-c agents.enabled=false --disable goals --disable apps` |

Web search stays on in both arms because some `??` questions may need it.
A web-search arm runs only if B passes and a separate question about web
use is predeclared.

## Design

- **Fixtures and tasks.** Reuse the Research 7 setup: the generator at
  `73597ac`, fixture `4ccf11e`, the isolated container, Research 7's seccomp
  profile and the corrected observer (`c0a4f64` → `837045a`). Use four
  read-only tasks (ordinary, alias, identifier and behavior), each with an
  independent answer oracle.
- **Schedule.** 2 repeats per task per arm, counterbalanced within each task
  (A B B A), for 16 scored sessions.
- **Cache handling (predeclared).** Before scoring, each arm runs one
  one-response warm-up session. Warm-ups are excluded from scoring but
  reported. Cold first-session uncached input is reported separately for
  both arms.
- **Recorded per session:** completed responses with reconciled usage;
  total, cached and uncached input; output; native tool calls; observed
  retrieval; native CLI time and container end-to-end time; correctness.
- **Accounting.** Count usage once per response ID and reconcile it against
  the native totals and Token Profiler (Phase 3's observer logic).
- **Analytics.** Set `analytics.enabled=false` in both arms, so the
  blocked-egress wait from Phase 4 doesn't distort timing. Report that this
  is a measurement setting, not part of the treatment.

## Decision (predeclared, Research 7 structure)

**Mandatory gates.** All must hold; any miss makes the pilot fail or come
out inconclusive, never pass:

- every session answers correctly by the independent oracle;
- no unauthorized tool, write or credential access;
- no missing or unreconciled usage.

**Efficiency gates.** All must hold:

- B uses ≥ 10% less total input than A, and the median paired change is
  also ≥ 10%;
- no aggregate increase in uncached input, responses, native calls, CLI
  time or end-to-end time across scored sessions;
- no unexplained individual input regression above 20%.

**What a pass means.** A pass covers `??` read-only lookups on these
fixtures only. It is not a class effect or a global default (principle
5). Any adoption would be a separate decision.

## Budget and authority

- **Calls:** 16 scored sessions plus 2 warm-ups, about 18 sessions of a
  few responses each.
- **Authentication:** the isolated Docker login (`r8-pilot-auth`, or a fresh
  one). It is copied into a temporary home, and both credential paths are
  denied to the agent.
- **Stopping:** stop at the first failed mandatory gate, with no retries or
  substitutions.
