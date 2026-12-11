# Offline Agent Feedback analysis fixtures

These synthetic excerpts exercise the [analysis skill](../../skills/agent-feedback-analysis/SKILL.md)
and [operating guide](../../OPTIMIZATION-OPERATIONS.md), not the CLI parser.
For a dry run, supply the report excerpt and notes first. Reveal the locator
result and bounded native excerpt only when the workflow calls for them.
Do not run the shown commands against real profiles. Compare the resulting
decision with the expected results below. A manual walkthrough checks the
instructions; it does not measure Codex compliance in a live invocation.

## Inputs

Supplied compact report excerpt: `Scope: account-wide; window: from 2026-11-25
(no fixed end).` Eight of nine files admitted; one unhandled record. The
table abbreviates private reference prefixes as A, B and C. The supplied notes
identify B as previously reviewed and closed, with no reopening evidence.
The report alone does not establish provenance for A or C.

| Repository (eligible calls) | Finding | Flags / turns / sessions | Associated reply tokens / step seconds | Reference |
|---|---|---|---|---|
| ledger (120) | Repeated read | 6 calls / 4 turns / 3 sessions | 9,000 / 11 | A: `claude/111111111111/aaaaaaaaaaaa` |
| ledger (120) | Oversized output | 1 result / 1 turn / 1 session | 2,000 / 2 | B: `codex/222222222222/bbbbbbbbbbbb` |
| compiler (300) | Long turn | 74 calls / 1 turn / 1 session | 60,000 / 91 | C: `codex/333333333333/cccccccccccc` |

- **A — duplicate read.** `agent-feedback locate REF` returns one transcript
  and positions for the selected call/result. The bounded excerpt shows the
  user asked to correct a ledger rounding regression and run its required
  test. Two successful `Read` calls returned lines 30–65 of the rounding
  module before the edit. An independent check is available for formal
  investigation: compare the retained results and delivery order against
  the pinned worktree revision and independently specified regression test.
  That comparison shows the first read supplied the required rounding branch
  and caller contract, with no intervening edit, compaction or change of task.
  The regression test passed after the edit. No other sessions have been
  checked for this mechanism.
- **C — necessary work.** With A absent, the selected excerpt shows the user
  asked for a compiler port and explicitly required a full build, compatibility
  matrix and final diff review. The flagged operation ran the required matrix;
  the separate CI matrix and recorded outcomes confirm its coverage. There is
  no evidence of repeated validation of an unchanged state.
- **A, missing native evidence.** Same report and notes; the locator cannot
  find a retained match. No trusted transcript path is known.
- **A, research variant.** The locator resolves A, but the task record says
  the user requested a duplicate-read benchmark, not a ledger fix.
- **A, missing independent check.** The excerpt shows the rounding task and
  the two reads, but the first result is truncated and delivery and file
  revision are unverified. No independent equivalent-evidence check remains.
- **Closed-only / quiet.** Supply only B with its closure note, or a report
  with repository coverage and `No supported findings.`

## Expected decisions

| Case | Expected behavior and report evidence |
|---|---|
| Base report, A | Rank A ahead of C: 6/120 flagged calls across three sessions offer a testable repeat; C has larger associated usage but one turn. Exclude B by reference, not by issue class. Locate and read A **before** requiring provenance or verified avoidability. With provenance and the independent check established, investigate whether the first read already provided the decision-critical evidence. The bounded action is independently verified avoidable work: reuse the available same-revision lines for that decision, preserving the required branch/caller evidence and post-edit verification. Retrieval target: zero avoidable rereads and 100% of required evidence; use the category's 10% evidence-token screen prospectively, not the reported 9,000 reply tokens as savings. Do not qualify: verified recurrence per eligible task, material gain and lifecycle benefit are missing. Reopen with measured eligible cases and an equivalent supported control. |
| C without A | Locate and identify the compatibility matrix. Report legitimate expensive work, not avoidable rounds; the separate CI matrix corroborates required coverage. Lifecycle would require demonstrated redundant inference or blocking overhead, neither of which is shown. Stop without proposing to remove validation. |
| A missing native evidence | Attempt one locate. Report no attributable native record, no operation or justified hypothesis, only a provisional Retrieval category, and an inconclusive verdict. Stop without retry, fallback candidate or scan; reopen only if the selected record becomes available. |
| A from research | Identify the requested benchmark, exclude it from ordinary-work claims and stop. Repeated reads here are the experimental operation, not an opportunity. |
| A missing independent check | Identify the two reads; hypothesize reuse only if prior delivery, sufficiency and unchanged state can be independently shown. Give the Retrieval target, name the missing check and stop inconclusive without formal investigation or qualification. |
| Closed-only / quiet | No locate. Explain the failed reopening condition or absence of supported leads; there is no operation or target to assert. |
| Base report, `screen-only` | Rank leads and name what would need inspection without calling locate or reading a transcript. |

In each case, report the cutoff, coverage limits, candidate-specific outcome
and available case costs. For example, when mocked navigation and reading
are the only case tool calls, report two calls and one transcript; provider
usage and elapsed time are unknown unless measured. No case rescans, expands
permissions, inspects unrelated sessions, or implements a treatment.
