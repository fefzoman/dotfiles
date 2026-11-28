# Evidence-gated checkpoints

Use these checkpoints for a requested or enrolled workflow, or selectively
when caller, diagnosis or verification risk makes a recorded handoff useful
and the repository has policy coverage. They are not editor or shell permissions.
The engine can block its own verification and refuse a completion result;
Codex and Claude Code are responsible for deciding whether the evidence
supports their claims and for respecting the checkpoints.

## Start before editing

Run `evidence-engine investigate --target target --view compact` and keep the
session ID. Inspect the implementation, material callers (including indirect
and relevant untracked consumers), contracts and tests. Prefer known bounded
reads to rerunning discovery. Use `expand` for a specifically missing range or
relationship; after a reset recover only the missing evidence you still need.

Record the first checkpoint with `gate SESSION pre-edit --record 'JSON'`. The
record enrolls the session. Here is the shape for a rounding fix; substitute IDs
from the current session and only make claims supported by what you reviewed:

```json
{
  "kind": "bugfix",
  "objective": "Round fractional values up",
  "acceptance": ["A fractional value rounds up through the existing caller"],
  "claim": "The existing function rounds down before the caller consumes its result",
  "coverage": "Reviewed the worker and its configured entry point; indirect dispatch is unchanged",
  "evidence": ["DEFINITION_ID"],
  "callers": ["CALLER_ID", "CONFIG_ID"],
  "targets": ["lib.py", "test_lib.py"],
  "rationale": "Correct rounding in the existing function and add a regression case",
  "preserves": "Existing signature, dispatch and error handling",
  "verification": "Rounding regression and affected caller checks",
  "unresolved": []
}
```

For a `feature`, explain the implementation need and current versus expected
behavior; for a `refactor`, explain its purpose and preservation invariants.
`read-only` omits `targets`, `rationale`, `preserves` and `verification`; it
still records source evidence, caller assessment and final acceptance. An
empty caller list is not a claim that there are no callers. Explain the limits
of the trace and record any material gap or contradictory finding in
`unresolved`. Keep investigating only to close a specific material gap. If the
gate says `implement`, proceed without another investigation or gate query.

## Review the actual diff, then verify

Run `git diff` (also inspect staged and relevant untracked changes) and
`evidence-engine impact --session SESSION`. Assess actual symbols, interface
changes, new abstractions or dependencies, fallbacks and unrelated edits.
The engine flags added/removed/renamed files, overlap with prior edits and
risk categories. Its Python signature and path heuristics cannot determine
whether a new abstraction is necessary or identify every change in behavior.
Do not revert another person's work to resolve a finding.

Record `gate SESSION pre-verify --record 'JSON'` with fields `scope` (actual
changes and how they fit the plan), `verification` (checks justified by actual
impact), `findings` (an object mapping each reported `path:…` or `risk:…`
reference to a rationale addressing the impact), and `unresolved` (list).
The original diagnosis can remain historical after an intended body-only edit.
Requesting broader checks doesn't itself invalidate it. If impact detects a
contract change or reviewed caller files changed, refresh the affected evidence
and renew pre-edit against the edited snapshot. Include planned regression-test
paths in pre-edit targets.
Renew pre-edit for an unplanned target or material behavioral change, too.
Record contradictions at pre-edit instead of letting an earlier diagnosis stand.

The repository's `engine.toml` takes precedence. Use `--policy PATH` only if
there is no repository policy, and only for a trusted, applicable policy.
Record `--escalate shared_contract` or `--escalate unknown_impact` on
pre-verify as needed and include its `risk:…` rationale in `findings`.
Explicit escalations persist for the session. Missing
policy/coverage, unavailable tools and skipped required checks block success.
There is no force-pass or generic exception. Without suitable policy coverage,
run justified checks if possible and report a blocked handoff, not completion.

Review the policy hash and commands in the pre-verify result. If a command
is marked `command_omitted`, inspect it with `verify --session SESSION --dry-run`
and the trusted policy file. Run
`verify --session SESSION --approve-policy REVIEWED_SHA256` to execute the plan.
Approval is of trusted policy contents, not of arbitrary commands copied from
evidence. Approval does not waive pre-verify requirements.

## Complete or hand off

Run `gate SESSION complete --record 'JSON'` with `acceptance` (what evidence
shows against the criteria), `limitations` (list, including unexercised
behavior), and `unresolved` (list). Use `gate SESSION STAGE` without `--record`
only to recover the current checkpoint after a handoff or when inputs changed.
It does not rerun tests. If completion says `stop`, report and stop.
`ready` and `not_applicable` exit 0; `blocked` exits 3; invalid input exits 2.
With `--json`, blockers and summary items appear in order in `items`. Use
`--offset` with the returned `next_offset` to recover omitted rows; paging
does not affect the decision. Very long summary prose is abbreviated; the
full record remains in the private session. `status` shows enrollment, recorded
checkpoints and log references, not gate readiness. Do not put secrets in
records or policy commands.

Worktree, policy, selected commands and observable runtime changes invalidate
gated verification. The fingerprint does not track external dependencies,
inputs ignored by Git, submodule worktrees, or transient edits later reverted.
Review relevant external inputs directly and rerun affected checks if their
freshness is uncertain. Check completion before committing, since a commit
changes the Git snapshot. No checks are needed for read-only completion.
