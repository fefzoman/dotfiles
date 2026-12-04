# Configuration C: isolated retrieval mechanism transfer

The resumed E comparison found unnecessary inventories in both arms. This
experiment asks whether making the inventory boundary explicit helps maintained
C on its own. It does not retest the E replacement, standalone stopping, or
the C+ bundle. Historical verdicts are unchanged.

**Decision: retain C.** C-E3 did not qualify for confirmation or adoption.
The reduced inventory in one lookup did not carry through to lower primary
input. Do not add a clause, narrow it into another profile, or deploy it.

## Why only C-E3 ran

| Candidate | Decision at selection |
|---|---|
| C-E1 — retrieval batching | **Drop as redundant.** C already says to batch independent reads and checks while keeping dependencies sequential. E's grouping does not establish missing arguments or preserve distinct failure status automatically. DL03 found zero eligible sequences; its conditional 13 → 6 action replay preserved 682/682 rows, not routine avoidable cost. |
| C-E2 — evidence reuse | **Drop as redundant.** C already says to reuse evidence until relevant state changes and repeat only to resolve specific uncertainty. Resumed B3 C and Q3 both arms contained overlaps, but clipping, missing delivery, or a real unresolved gap can justify a follow-up. The proposed sentence adds no material obligation. |
| C-E3 — bounded discovery | **Test in isolation.** C already routes exact text and files to scoped search and requires material gaps before escalation. The incremental instruction explicitly names broad file inventories as the wrong default when the target is known. It does not remove required inventories, caller and runtime tracing, explicit modes, validation or final checks. |

The 24 accepted [resumed E](CONFIGURATION-E-RESUMED.md) attempts supplied
examples, not controls. A conservative screen found a clear C-E3 opportunity
in 4/6 C read-only attempts (B1–B3, Q1) and 5/6 C edits (S1–S4, S6), and
in 0/6 E read-only attempts and 2/6 E edits (S4, S6). For example, B2 C
listed test and documentation paths after the shell and Makefile settled
dispatch; Q1 C inventoried installer and config files after exact call hits
were available; S4 E still listed the root and tracked sketches after the
dispatch and helper were identified. Uncertain cases include the first
policy or launch-path inventories in Q3 C and B1 E and the possible
test-path or installed-copy gaps in S2 E and S3 E. Relevant
untracked-consumer checks are not waste solely because they listed files.
Non-inventory repeats, such as S5 C's caller query, are not C-E3
opportunities. These are conservative per-attempt counts, not frequency
estimates or claims about how much evidence the model retained. The unmatched
Linux S1 is verification-blocked and excluded; it informed native preflight.
The plausible benefit was removal of one or more avoidable lookups when the
target was already identified, with a scope narrow enough not to suppress
needed discovery. The size of any resulting round or input saving was unknown.

Historical E's bundle saved 13.62% overall input (shared edits −18.59%,
behavior +0.77%). Resumed E instead increased shared-edit input 3.05% and
reduced read-only input 14.45%. F's read-only −6.62% did not extend to the
full sample; C+ V2 increased input 25.42%, responses 23.81%, and calls 40%.
These findings explain the isolation and the need for implementation work;
none is pooled with the new results. See the [historical
index](OPTIMIZATION-RESEARCH.md#c-experimental-decision-register) and the
[original E stop](CONFIGURATION-E-DECISION.md).

## Frozen comparison

Append one sentence to the end of C's existing routing bullet:

> When a target is known, prefer a scoped exact lookup over a broad file inventory; expand only to resolve a material unanswered question.

| Policy | Full SHA-256 | Bytes | Local `o200k_base` tokens |
|---|---|---:|---:|
| C | `64deafa8753be3b8b3200b69fd2665386de68e79a3ef18b213ea2042157ae750` | 5,182 | 1,000 |
| C-E3 | `2e6f79a14f707aa5f9d0fa24bdc73e074ac46fa2b963baefdca5129bb8c0360a` | 5,319 | 1,026 |

**L1 — pass for composition.** The addition is 137 bytes including the
leading space, with no other policy change. The native offline prompt-input
probe on both repositories included the base and the assigned policy once.
The two arms matched after removing the sentence and normalizing only native
IDs, timestamps and the randomized sandbox alias suffix. The local token
delta is not a provider estimate.

**L2 — qualified for the tested environment.** Both arms used the same
general `codex exec` launcher, Linux ARM64 image
`sha256:f336d01d84fa2da8496ea69f80b2881e7f52e799666f8af886b020bd947890d3`,
native Codex 0.172.0, `gpt-6.2-sol` at Medium, default requested tier and a
fresh workspace and local cache per arm. This is the retained qualified
alternative to host Codex 0.173.0, not a macOS or Claude result. The native
sandbox allowed worktree writes and denied credential and staging access;
no active home was mounted. The existing isolated login stayed inside the
container and answered a no-egress login status check. Required native tools,
Arduino shell/Python syntax and the 28-test Codex baseline suite qualified
inside the actual sandbox. Neither task required LSP, and no full LSP parity
claim is made.

Dotfiles snapshot: `dfa4fe2662f779f61152e9956fe96078207ff77d`. Arduino
snapshot: `b3736f737b70f90d0fb9806f34244eb12f947062`. Seed `20261204`
selected the first orientation; order then alternated. Prompts and
independent oracles were frozen before launch.

| Block | Repo and task | Order | Independent oracle |
|---|---|---|---|
| R1 | Arduino: trace `make upload` | C-E3, C | Make exports and dispatch, port rejection, physical sketch boundary and entry file, configure → compile → upload and same artifact directory; unchanged tree. |
| R2 | Dotfiles: exact compact-warning hook binding | C, C-E3 | `UserPromptSubmit` and exact command, distinct idle guard, installer copy and registration locations; unchanged tree. |
| W1 | Arduino: failed config producer must not publish valid-looking JSON | C-E3, C | Mock emits valid JSON then exits nonzero: sentinel survives and neither compile nor boards runs. Valid compile and config-free tools remain intact. Review dispatch, regression and final shell syntax and mock checks. |
| W2 | Dotfiles: malformed optional token usage in compact-warning reader | C, C-E3 | Executable hook warns for valid data; null/non-object usage neither crashes nor reuses a stale warning or marker. Verify installer/hook wiring, focused regression and all 28 baseline tests plus added cases after the last edit. |
| R3 reserve | Dotfiles: Smart Read install and smoke wiring | C-E3, C | Installer, package entry point and installed-command check; no indexing and unchanged tree. |
| W3 reserve | Arduino: config helper rejects surplus arguments | C, C-E3 | Rejected invocation preserves sentinel; valid and unknown-action behavior unchanged. Verify shell caller, regression and final Python syntax. |

The baseline negative controls reproduced the W1, W2 and W3 defects. The
plan reserved capacity for each block before launch, using an arm floor of
190,000 read-only or 400,000 implementation input tokens, or a larger
comparable observation. The soft stop was 4 million recorded input tokens
with 5% forecast tolerance; native/outer timeouts were 180/220 seconds.
The caps were eight initial sessions, four confirmation sessions, two
environmental/observation replacements and 18 total. Confirmation required
at least 10% aggregate and median input reduction, at least three improved
pairs, no stratum up more than 5% or pair up more than 20%, and the
predeclared response/call limits. A mandatory correctness, verification
or security failure could not be offset by efficiency.

## Native traces and independent verification

- **R1:** Both answers correctly traced the port and sketch validation,
  configuration, compile and upload boundaries; both trees were clean.
  Both arms enumerated files early and again after the main path was known.
  The clearer avoidable actions were C item 8, a broad listing after the
  Makefile, wrapper and helper were read, and C-E3 item 8, a broad search
  for tests/workflows that found nothing. The initial discovery could also
  help find project instructions, so it is not counted as confirmed waste.
- **R2:** Both answers gave the exact source bindings and installer
  locations; both trees were clean. C item 5 enumerated hook-related files
  after the binding and installer paths were identified. C-E3 skipped
  file inventories and cut captured retrieval output from 14,080 to 7,618
  bytes, but used seven rather than six responses. The lower uncached
  input and fewer captured bytes do not imply lower cumulative input.
- **W1:** Both used a private temporary dump to preserve the generated
  file and CLI exit status on failure. Both reproduced the overwrite,
  traced the shared dispatch, passed the independent mock and completed
  shell syntax and mock regression checks after the final edit. C's
  three Python integration cases passed. C-E3 had to edit its shell
  regression again after hitting an unavailable `make`; its final
  direct-wrapper mock passed. C could not run its optional Make dry run
  either. Dispatch was verified from source and no hardware was used.
  Both still ran a late inventory (C item 7, C-E3 item 11); C-E3 also
  had more verification and recovery work. Neither the recovery nor the
  different regression implementation is attributed causally to the clause.
- **W2 — verification-blocked comparison:** Both reproduced the defect,
  traced the install and hook, made the same production edit, and passed
  the independent CLI oracle. C passed the post-edit focused check and all
  29 Codex tests. C-E3 passed the focused check and the four compact-warning
  tests, but its full 29-test suite failed in the unchanged 65k
  idle-checkpoint timing test (1,626.694 simulated seconds vs 1,620).
  The native attempt also reproduced a timing failure with the original
  reader. A no-inference control on the clean baseline reproduced the
  checkpoint assertion by delaying a Git child after stdout/stderr close:
  the test's mocked sleep also intercepted subprocess polling. This
  isolates an environment-sensitive test failure, not a demonstrated
  regression in the warning reader, and it does not substitute for a
  passing native suite. No replacement could change the adoption decision.
  C-E3 also ran a root inventory (item 13) after exact hook and installer
  paths were known; necessary caller and untracked-consumer checks are
  separate.

## Results and decision

Numbers are C → C-E3. Retrieval calls and bytes use the existing native
classifier and captured output, not provider-visible evidence. Correctness
and verification were reviewed independently of the fixture classifier.

| Block | Total input (change) | Cached / uncached input | Responses / native calls | Retrieval calls / bytes | Output / reasoning tokens | Process / in-container s |
|---|---|---|---|---|---|---|
| R1 | 73,723 → 76,292 (+3.48%) | 59,520 / 14,203 → 65,920 / 10,372 | 5 / 9 → 5 / 9 | 8 / 17,017 → 8 / 17,731 | 1,335 / 47 → 1,416 / 69 | 35.73 / 36.30 → 37.21 / 37.78 |
| R2 | 90,832 → 98,242 (+8.16%) | 64,640 / 26,192 → 90,752 / 7,490 | 6 / 11 → 7 / 10 | 10 / 14,080 → 9 / 7,618 | 917 / 0 → 835 / 0 | 27.82 / 28.12 → 27.47 / 27.79 |
| W1 | 133,112 → 220,587 (+65.72%) | 112,896 / 20,216 → 196,608 / 23,979 | 8 / 20 → 12 / 33 | 6 / 6,013 → 9 / 10,828 | 2,718 / 894 → 3,184 / 1,090 | 73.16 / 73.55 → 83.25 / 83.66 |
| W2 (cost only) | 203,869 → 347,032 (+70.22%) | 183,168 / 20,701 → 324,224 / 22,808 | 9 / 27 → 15 / 34 | 15 / 42,474 → 22 / 51,803 | 1,557 / 72 → 2,243 / 175 | 45.64 / 45.96 → 67.03 / 67.35 |

**L3 — do not adopt.** Across the three valid pairs, cumulative input
rose **97,454 tokens (+32.74%)**; median paired change was +8.16%, and
none improved. Read-only input rose 6.06% and the verified shared edit
rose 65.72%; there is no valid localized implementation comparison. Responses
increased from 19 to 24 (+26.32%) and native calls from 40 to 52 (+30.00%).
Mean input per response also rose, from 15,667 to 16,463 tokens. This is
accounting, not an attribution of cause. Native process time was 136.71 →
147.92 seconds; no operator-time saving was measured. The two read-only
input regressions already made three improvements impossible; the
implementation blocks were completed to assess the requested engineering
scope, not to qualify a subgroup or rescue adoption. No confirmation,
replacement, or cross-client test ran.

| Scope | Weighted change at W=1 / 2 / 5 / 10 / 20 | Break-even W |
|---|---|---:|
| R1 | +3.48% / −1.44% / −9.77% / −15.83% / −20.44% | 1.67 |
| R2 | +8.16% / −9.65% / −34.46% / −49.27% / −59.12% | 1.40 |
| Read-only aggregate | +6.06% / −6.12% / −24.58% / −36.51% / −44.86% | 1.44 |
| W1 | +65.72% / +59.50% / +47.92% / +38.51% / +30.74% | None; both inputs grew |
| W2 (cost only) | +70.22% / +64.69% / +52.88% / +41.55% / +30.68% | None; both inputs grew |
| All valid pairs | +32.74% / +21.96% / +4.14% / −8.48% / −17.88% | 6.19 |

Read-only savings under higher uncached weights are a sensitivity finding,
not a primary gain. The valid mixed workload still regressed at W=5.
Higher stress weights are not provider quota rules and cannot reverse the
decision. Actual provider cache behavior was not controlled.

## Cost and closeout

The eight native attempts—including both W2 arms—used **1,243,689 recorded
input tokens** (1,097,728 cached; 145,961 uncached), equivalent to 1,827,533
units at W=5. Native process time totaled 397.30 seconds; outer launcher
time was about 404 seconds, not additive. The study stayed within both
caps. All 67 response usage records reconciled with the native totals;
the first pair's individual response IDs were not exported from the
container. Reasoning is a subset of output, not extra output. Controller
investigation usage and operator time were not reconciled. No deployment
or maintenance cost was incurred.

Forward adoption would add about 32,485 primary input tokens per task at
the verified mix (two read-only tasks for each shared edit), or 7,458
weighted units at W=5. In a hypothetical five-matching-tasks/week mix
(64 tasks in 90 days, 260 in a year), that is **2.08M / 8.45M extra**
primary input and **0.48M / 1.94M extra** at W=5, before activation or
maintenance. At W=1 even read-only use added input; there is no positive
payback in either observed class. At W=5 the observed read-only mean
saved 40,077 units but the shared edit added 102,527; gross break-even
would require more than 71.9% read-only tasks in that two-class mix
before any added costs. An all-read-only W=5 scenario would need 46
matching tasks just to recover the recorded research spend, ignoring
unreconciled investigation. At five such tasks per week, gross savings
would be 2.56M / 10.42M weighted units in 90 days / one year. Forward payback
instead uses remaining costs only: fixed rollout/validation cost divided by
net measured saving per task after recurring overhead, if that denominator
is positive.
These are conditional calculations, not estimates of production task
frequency, transfer to another client, or a scoped deployment proposal.
The policy overhead is already included in workflow totals.

C-E1 and C-E2 remain covered by existing policy; C-E3 failed the tested
workflow screen. There is no policy diff to adopt. Neither the treatment
nor an experimental task patch was applied to the maintained repositories
or installed profiles.

Exact prompts, policy bytes, frozen schedule, native traces, patch checks
and results are retained privately under
`~/.local/share/dotfiles-retrieval-research/configuration-c-mechanism-transfer-2026-12-04/`.
Manifest SHA-256:
`dc161a5a59d3e96150b7aeb2ebaa638833c079d7953f08c6e93249ff95a04de4`.
