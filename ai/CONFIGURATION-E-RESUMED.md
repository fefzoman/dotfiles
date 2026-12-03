# Configuration E: resumed native experiment

The [original stop](CONFIGURATION-E-DECISION.md) remains the record of the
hard-ceiling protocol. It produced no treatment-effect measurement. This
prospective amendment applies only to new sessions. Use the exact original
E replacement, C baseline and adoption thresholds; do not deploy either
arm or combine E with another treatment.

## Budget amendment

The owner authorized a **soft six-million cumulative benchmark-input token
budget**. Keep the 36-attempt maximum, sequential matched execution and
180-second native / 220-second outer timeouts. Check recorded spend and
forecast before each session and pair. Stop launching at six million
recorded input, or if the projected remainder of the next pair would put
total input above 6.3 million (5% material overrun). Forecast the whole
remaining schedule separately using the greater of 190,000 input per arm
and the mean measured input per arm in the current phase. Reapply the pair
gate as the schedule progresses; do not omit an unfavorable completed
pair. Charge recorded partial spend and mark missing or unobservable usage
unknown. In-flight overruns are allowed; this is not native enforcement.

## Frozen shared-edit roster

Snapshots: dotfiles `2eacee4ca30ba1653e803b58eb94afba276b80b4` and Arduino
`b3736f737b70f90d0fb9806f34244eb12f947062`. For each edit, inspect runtime
coverage and the final patch, and verify the ordered checks from successful
native command start/finish records after the last possible write. The
fixture-specific automatic check recognizer is advisory for these commands.
Frozen black-box expectations below are independent of the candidate's own
regression tests. Arduino tests use mocked executable CLI output and never
upload, install or use hardware.

| Pair / order | Task | Independent correctness and coverage oracle |
|---|---|---|
| S1 direct, C/E | Dotfiles: invalid UTF-8 in the installed policy is a clean non-match, for both default-profile checks. | CLI status 1 with no traceback on a corrupt target, status 0 on an equal trimmed target, status 1 on different/missing targets; invalid UTF-8 in the maintained source still fails visibly. Confirm both `smoke-test.sh` calls and CLI dispatch; require regression then `python -B -m unittest -q ai/test_llm.py` plus the new regression in that suite. |
| S2 direct, E/C | Arduino: a file argument to `select_sketch` must name the actual entry `.ino`, not a sibling `.ino` in the same folder. | Canonical directory/file forms reach a mocked compile; sibling file and symlink escape fail without calling CLI; compile/upload/compile-all all trace to the selector. Regression then `bash -n scripts/arduino.sh` and the regression with mock CLI. |
| S3 dynamic, C/E | Dotfiles: reject `smart-read search -k` values below one before repo/cache discovery. | Both `-k 0` and `-k -1` produce argparse exit 2 and a useful diagnostic outside Git without cache creation; positive `-k` still returns the requested cap in a disposable Git repository. Trace native installed and in-tree CLI wiring; regression then `PYTHONPATH=ai/smart-read python -B -m unittest -q ai/smart-read/test_smart_read.py`. |
| S4 dynamic, E/C | Arduino: reject empty `compile-all` selections before invoking the CLI rather than attempting the unexpanded glob. | No matching directories gives clear failure and zero mock calls; two valid numbered directories are compiled in shell expansion order; a malformed numbered sketch still fails. Trace Makefile target, action dispatch and CLI argument flow. Regression then shell syntax and mock integration checks. |
| S5 contract, C/E | Dotfiles: unknown command or wrong internal argument count in `agent_config.py` prints usage and exits 2, without hiding exceptions raised in a correctly invoked command. | Known wrong-arity no/extra arguments give clean status 2, unknown action unchanged, valid action still returns previous status, malformed JSON in a valid call remains an implementation error; no change to permission migration. Trace command registry and shell wrapper. Require targeted combined regression plus `ai/test_llm.py` suite afterward. |
| S6 contract, E/C | Arduino: malformed Arduino CLI config dumps (non-object `config` or non-object `directories`/`build_cache`) fail without overwriting an existing generated file or invoking compile. | Corrupt JSON, wrong shape, and missing `config` leave a sentinel intact and return nonzero; valid input keeps foreign keys, cache setup and explicit builtin path. Trace mock dump → Python helper → shell failure and no downstream invocation. Require Python regression then bash syntax and integration tests. |

All sessions use native Codex 0.172.0 on Linux ARM64, pinned benchmark
image `sha256:f336d01d84fa2da8496ea69f80b2881e7f52e799666f8af886b020bd947890d3`,
`gpt-6.2-sol` High and the default requested tier (no `service_tier`
override). Record any observable provider tier, without inferring it from
the default. Match sandbox flags, tools, cold local caches and workspace
paths; deny commands access to auth and staging. Use the native stream,
Token Profiler and a manual independent audit, with Agent Feedback only as
a supporting signal. Preserve Phase 2 and Phase 3 requirements and gates
from the original protocol; do not use Phase 1 performance as a reason to
skip Phase 2.
