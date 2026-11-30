# Research 8, Phases C4–C6: Claude startup, shell and read-only prevalence

No model inference was run. Raw runs stay private in `research-8/claude/`.

## C4: startup and shutdown (CL2)

[claude_timing.py](scripts/claude_timing.py) produced
[claude-startup-timing.json](claude-startup-timing.json). It ran the Phase C2
container (`--network none`, verified 2.1.332 Linux build, profile rebuilt
from the installer) against the recorder in `complete` mode.

- **Startup** is child process start to the first request byte.
- **Shutdown** is the last response end to process exit.

Both use the container's monotonic clock, so Docker start-up is excluded. There
were 10 runs per arm, interleaved, none discarded, and every run sent exactly
one request.

| Arm (`timing`, s) | Startup median / p90 | Shutdown median / p90 | Client-side median / p90 |
|---|---:|---:|---:|
| Baseline (traffic controls on) | 0.508 / 0.591 | 0.077 / 0.101 | **0.572** / 0.671 |
| Traffic controls removed | 0.551 / 0.595 | 0.147 / 0.170 | 0.694 / 0.772 |
| `--bare` | 0.324 / 0.350 | 0.050 / 0.057 | 0.367 / 0.417 |

- **The L2 rule fails, so CL2 closes.** The baseline client-side median is
  0.572 s, below the 1.0 s threshold.
- **No control is material.** `--bare` saves 0.205 s, under the 0.5 s bar,
  and it also changes context: it drops hooks, plugin sync and `CLAUDE.md`
  discovery.
- **Blocked network calls fail fast.** Without the traffic controls, they
  added 0.122 s, mostly at shutdown, with no long waits.
- **No warm control exists.** Pinned `claude --help` documents nothing like
  `codex exec --remote`: `--bg` and `attach` manage background sessions; they
  don't reuse a warm client for new prompts.
- **These are lower bounds.** OAuth, keychain, connectors, plugin sync and
  Ponytail's Node.js hooks (no Node in the image) are absent. The container
  runs Linux, while production runs macOS.

## C5: shell semantics and cost (CL3)

**How Claude runs Bash** (observed on production 2.1.332 in this session,
`config`):

- Each Bash call is a non-login `$SHELL -c` (`shopt login_shell` is off).
- It sources a per-session shell snapshot, then `eval`s the command and
  records the working directory.
- Login semantics run only when the snapshot is taken, once per session.

The official docs cover `CLAUDE_CODE_SHELL` (which auto-detects `$SHELL`) and
`CLAUDE_ENV_FILE` (run before each command). They don't describe the snapshot
mechanism itself.

[claude_shell_timing.py](scripts/claude_shell_timing.py) produced
[claude-shell-timing.json](claude-shell-timing.json). It ran Homebrew bash on
the host with the real `HOME`, using dotfiles read-only, with 30 interleaved
runs per mode and one discarded warm-up. `hyperfine` isn't installed, so it
times with `perf_counter`.

| Mode (`timing`, ms) | Median | p90 |
|---|---:|---:|
| `bash -c true` | 10.95 | 21.13 |
| `bash -lc true` | 20.68 | 20.99 |
| Claude per-call path (source snapshot, then `eval`) | 20.81 | 21.07 |

- **The L3 rule fails, so CL3 closes.** The Claude per-call path costs
  +9.86 ms over a bare `bash -c`, below the 100 ms threshold. A login shell
  would cost about the same (+9.73 ms), and it runs once per session anyway.
- **Tool resolution is consistent.** `smart-read`, `rg`, `ast-grep`, `nvim`
  and `token-profiler` resolve to the same path in all three modes.
- **The environment was already initialized.** The timed shells inherited
  this Claude session's environment. Production Bash calls inherit the
  Claude process environment the same way.

## C6: read-only prevalence (CL4, descriptive)

[claude_prevalence.py](scripts/claude_prevalence.py) produced
[claude-prevalence.json](claude-prevalence.json). It reports aggregates of
each session's first recorded `permissionMode` and `entrypoint` across 171
local sessions.

| Initial mode | Sessions | Share of total input |
|---|---:|---:|
| `bypassPermissions` | 113 | 53.7% |
| `auto` | 25 | 42.1% |
| `dontAsk` | 29 | 4.2% |
| `default` / unrecorded | 4 | <0.1% |
| **`plan`** | **0** | 0% |

**Read-only Claude sessions are not observable:**

- No session started in plan mode.
- Claude has no `??` equivalent.
- Allowed-tool restrictions aren't recorded in transcripts.

The five `sdk-cli` sessions are one-response headless runs, not read-only
Q&A. No instrumentation was added.
