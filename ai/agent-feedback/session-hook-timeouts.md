# Codex hook timeout investigation — 2026-11-29

During the agent-efficiency benchmark, Orca repeatedly displayed `Hook failed`
with the detail `hook timed out after 3s`. The affected Codex CLI session was
`01a2258c-551c-7562-aa1f-0fd049889653` (CLI 0.172.0, dotfiles worktree).
The evidence points to the `agent-feedback` collector running out of time.
A separate problem meant that even a fast collector could no longer record
events: its SQLite database was full.

## What the session evidence showed

`token-profiler codex` looks under `~/.codex` and `token-profiler codex-work`
looks under `~/.codex-work`. Neither directory held this session. Orca had
launched Codex with `CODEX_HOME` set to its own account directory under
`~/Library/Application Support/orca/codex-accounts/`, so the session was
saved there instead. Pass that directory explicitly with `--home`:

```sh
token-profiler codex --home "$CODEX_HOME" session 01a2258c-551c-7562-aa1f-0fd049889653
```

The profiler reported activity from 04:28:14 to 04:36:58 UTC. The rollout did
not contain hook results. The profile's `logs_2.sqlite` recorded
`hook/started` and `hook/completed` app-server notifications for the
associated process, but those log entries contain neither handler names nor
exit details. Orca's retained terminal screen showed four instances of the
3-second message; the full scrollback was not available, so four is not a
session total. The investigation terminal also displayed the same error.

The active profile's `hooks.json` gives `agent-feedback` three seconds on
`PreToolUse` and `PostToolUse`, as well as on lifecycle events. That matches
the [installer default](src/agent_feedback/install_hooks.py#L61) and explains
why one slow handler can produce repeated warnings during a tool-heavy turn.
The other 3-second handlers in the profile were restricted to `SessionEnd`
and `Interrupt`; they do not account for the repeated failures during tool
work. The terminal output did not name the failed handler, so attribution to
the collector is an inference from the configuration and the replay below.

## What the replay separated

The collector verifies the payload's working directory before opening the
database. Its [scope check](src/agent_feedback/repository.py#L28) resolves
the path and runs `git rev-parse --show-toplevel` to confirm the registered
worktree. The Git subprocess has its own two-second deadline. If that check
times out, the collector drops the event rather than accepting an unverified
repository. The outer three-second limit also includes process startup and
the rest of the collector's work.

| Check | Observed result |
| --- | --- |
| Scope check against the registered dotfiles worktree, three probes | Two Git subprocesses timed out after about 2.01 s; the third succeeded in 1.63 s. |
| Installed collector, synthetic session-start payload, fresh temporary database | Took 3.33 s when allowed to run past Codex's deadline. Exited 0, but recorded no event. |
| Direct append to a fresh temporary database | Succeeded in about 7 ms. |
| Direct append to a private copy of the live database | Failed in about 3 ms with `SQLITE_FULL`. |
| Read-only query of the live database | 4,096 pages of 4,096 bytes (16 MiB), no free pages, and no rows for the hashed session ID. The newest row was from November 28 at 16:15:39 UTC. |

The replay shows that the collector can exceed three seconds without a full
database. It also shows that the full database rejects writes quickly; that
does not explain the three-second waits. The [collector's fail-open error
handling](src/agent_feedback/cli.py#L151) returns success after printing a
generic warning on storage errors, so exit status alone is not proof that an
event was saved. The probes did not establish why Git was slow.

## What to do next

For another timing run in the live Orca profile, pause only the
`agent-feedback:` handlers if telemetry is not needed there. The
[benchmark trial launcher](../benchmarks/context-compression/run.py) uses
disposable Codex profiles and only installs the read-hint hook in the
applicable arms. Treat the warnings as a problem in the live session
coordinating the trials, not as evidence that the trial profiles ran these
collector hooks.

The follow-up raises the hook deadline to 10 seconds and the database cap
to 256 MiB. [Reinstall the package and rerun the hook installer](README.md)
in the affected profile. The upgraded collector can reuse the existing
database. Check for both clean hook completion and newly recorded events
in a short test session. The separate two-second Git deadline is unchanged,
so slow repository checks can still drop events.

The investigation used read-only session and database queries and temporary
replays. It did not change the live hooks or database, test a live-profile
mitigation, or determine the exact number of session timeouts.
