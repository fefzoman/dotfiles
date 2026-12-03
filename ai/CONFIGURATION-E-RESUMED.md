# Configuration E: resumed native experiment

The [original stop](CONFIGURATION-E-DECISION.md) remains the record of the
hard-ceiling protocol. It produced no treatment-effect measurement. This
prospective amendment applies only to new sessions. Use the exact original
E replacement, C baseline and adoption thresholds; do not deploy either
arm or combine E with another treatment.

**Operational decision: retain Configuration C.** Six independent shared
edits did not replicate the historical aggregate saving. The two tested
read-only classes cleared their benchmark efficiency gates, but their
operational payback is conditional on workload in the validated Linux
environment. The experiment stopped at the amended budget gate, not
because unmeasured workloads were treated as regressions.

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

## Broader roster

The same two snapshots support the following nine phase-2 pairs. Run them
in table order with alternating arms. Read-only oracles require the final
answer to state the listed facts with the relevant path or symbol, and the
worktree must remain unchanged. Local edits require a regression and a
successful relevant check after the final change.

| Pair / order | Task | Independent oracle |
|---|---|---|
| B1 C/E | Explain what the dotfiles `??` helper runs and which defaults it overrides. | Trace `ai/install.sh` into `__codex_answer`; report the read-only sandbox and effort override, distinguishing the wrapper from direct Codex. |
| B2 E/C | Explain how Arduino CLI discovery resolves an explicit `ARDUINO_CLI`, then IDE resources, then PATH. | Source `find_tool` and shell action dispatch; report that a bad explicit override fails instead of falling through, and that `tools` invokes `version` before any config dump. |
| B3 C/E | Explain why Smart Read lexical lookup can work when its on-disk cache cannot be written. | Identify cache initialization, fallback trigger and allowed mode; distinguish in-memory behavior from vector indexing or silent tool-mode substitution. |
| Q1 E/C | Locate the Codex/Claude smoke call sites of `policy-matches`, including the executable boundary. | Exact source locations from fixed snapshot and dotfiles `COMMANDS` mapping. This task requests no behavior-change proposal. |
| Q2 C/E | Locate both Arduino CLI config path-selection branches and the shell consumer of the generated config. | Exact `prepare_config` shell ranges plus `cli_config`; identify precedence and `.build/arduino-cli.yaml`. |
| Q3 E/C | Find the Python import binding for `replace_config` in the guard installer. | Distinguish the imported `agent_feedback.install_hooks` implementation from the installer call sites; provide the definition and relevant import spans. |
| L1 C/E | Dotfiles: show the invoking script's basename rather than the full invoking path in fallback usage. | No-arg and invalid-action status 2, invocation by an absolute path starts `Usage: <basename> ` without the directory, documented command names unchanged; run a focused regression and `ai/test_llm.py`. |
| L2 E/C | Arduino: reject surplus arguments in the Python config helper without touching generated output. | Correct two arguments still work; an extra argument exits nonzero and leaves preexisting output unchanged; run Python regression. |
| L3 C/E | Dotfiles: ensure Smart Read `outline` for a missing source file returns a clean argparse diagnostic rather than a traceback. | Existing valid file outlines unchanged; missing file exits 2, names the path, and contains no traceback; run focused and Smart Read suite. |

## Execution qualification

The first S1 control ran on Linux 0.172.0. The patch passed the independent
oracle, but both the candidate suite and the unchanged snapshot reproduced
two BasedPyright initialization failures in the native shell sandbox. An
outer-container suite run passed; that cannot replace the required native
check. S1's first attempt is therefore verification-blocked, not an
engineering failure or usable half of a comparison. Its observed spend
remains chargeable. No Linux S1 E session was launched. Continue independent
qualified work (starting with S2) while resolving S1.

The approved alternate for a fresh S1 pair is installed Codex 0.173.0 on
macOS 26.7.3 ARM64. An isolated no-model sandbox probe denied access to
the active home and isolated credentials while permitting worktree writes;
the unchanged S1 suite passed in that sandbox (57 tests, two optional skips).
Both arms must start fresh on the same alternate client, baseline, default
requested tier, model, High effort, permissions and cold local caches. Do
not compare a Linux arm with a macOS arm or pool them as if they were
repeats on one toolchain. Keep the Linux setup for qualified tasks.

## Recorded results

The first Linux S1 control used 894,136 cumulative input (854,656 cached;
39,480 uncached), 25 completed responses and 55 native calls in 137.00 s.
Both smoke callers and CLI dispatch were traced, and the focused test and
independent oracle passed. The full native suite did not pass. Do not use
this session in efficiency estimates or treat it as a C regression.

| S2 metric, Linux 0.172.0 | C | E |
|---|---:|---:|
| Cumulative input | 263,479 | 214,909 |
| Cached / uncached | 241,920 / 21,559 | 200,064 / 14,845 |
| Completed responses / native calls | 14 / 32 | 11 / 27 |
| Automatically classified retrieval calls | 11 | 8 |
| Output / reasoning tokens | 4,889 / 1,813 | 5,057 / 1,546 |
| Native process / container end-to-end s | 122.17 / 122.85 | 121.15 / 121.82 |

Both S2 arms passed the independent canonical-path, sibling and directory
escape oracle. Both traced the Makefile and shared shell paths and passed
the focused regression, shell syntax check and six mock integration cases
in order after the last edit. Make was unavailable in the pinned image;
Makefile wiring was inspected, not run. C fixed an additional pre-existing
path-resolution edge; E did not expand the baseline input acceptance at
that edge. Neither widened benchmark permissions. C recovered from a fixture
setup error; E recovered from assuming `make` was available. Both retained
their original failed regression reproduction in the trace.

E reduced S2 input by **18.43%**; weighted deltas at W=1/2/5/10/20 were
**−18.43% / −19.40% / −21.57% / −23.82% / −26.17%**. Both input components
fell, so there is no positive break-even W in this pair. This is an
independent observation, not a replicated class effect. The difference
also includes rework and the arms' different patches; it is not proof that
retrieval alone caused the observed saving.

| S1 metric, macOS 0.173.0 | C | E |
|---|---:|---:|
| Cumulative input | 354,070 | 439,031 |
| Cached / uncached | 330,240 / 23,830 | 403,584 / 35,447 |
| Completed responses / native calls | 14 / 30 | 15 / 33 |
| Classified retrieval calls | 16 | 19 |
| Output / reasoning tokens | 2,619 / 616 | 2,979 / 1,053 |
| Native process / launcher end-to-end s | 102.76 / 104.03 | 110.37 / 111.65 |

Both macOS S1 arms passed the independent encoding oracle for the shared
comparator, traced both profile checks and CLI dispatch, and ran the
successful focused case followed by the full 58-case suite after the last
edit (two optional LSP skips in each arm). Both first reproduced the defect
with their new test; neither needed recovery after the final edit. Their
production fixes were identical. E increased unweighted input by **24.00%**,
above the 20% individual limit; W=2/5/10/20 increased input by **25.56% /
29.25% / 33.33% / 37.89%**. Both input components rose, so no positive W
breaks even. The old Linux control is not included in these ratios.

| S3 metric, macOS 0.173.0 | C | E |
|---|---:|---:|
| Cumulative input | 565,503 | 699,698 |
| Cached / uncached | 529,152 / 36,351 | 644,480 / 55,218 |
| Completed responses / native calls | 16 / 44 | 23 / 46 |
| Classified retrieval calls | 28 | 28 |
| Output / reasoning tokens | 4,203 / 1,369 | 3,879 / 943 |
| Native process / launcher end-to-end s | 113.06 / 114.58 | 125.72 / 127.38 |

The Linux S3 baseline lacked test dependencies; no live Linux attempt was
made. The isolated macOS baseline passed and both live arms on that client
passed the independent invalid-limit/no-cache and positive-limit checks.
Both traced source and installed entrypoints and reproduced the defect
before the fix. The ordered focused checks and full 50-case suite passed
after the final edit (three optional SQL skips each). W=1/2/5/10/20 deltas
were **+23.73% / +25.43% / +29.49% / +34.06% / +39.22%**; no positive W
breaks even. With S1 and S3 both higher than C, the initial shared-edit
sample can no longer meet five improvements in six. This does not trigger
a stop on broader task classes.

| S4 metric, Linux 0.172.0 | C | E |
|---|---:|---:|
| Cumulative input | 174,676 | 154,929 |
| Cached / uncached | 160,512 / 14,164 | 129,664 / 25,265 |
| Completed responses / native calls | 10 / 23 | 9 / 21 |
| Classified retrieval calls | 8 | 7 |
| Output / reasoning tokens | 4,325 / 2,200 | 3,526 / 1,672 |
| Native process / container end-to-end s | 108.13 / 108.79 | 87.51 / 88.17 |

Both S4 arms traced Makefile and shell dispatch. The independent empty
directory, expansion order and malformed-sketch oracle passed. Both
reproduced the defect, then passed the ordered focused case, shell syntax
and three mock integration cases after the last edit. C unsuccessfully
tried `make -n`; Make was not available, and neither arm's accepted checks
depended on it. W=1/2/5/10/20 deltas were **−11.30% / −4.58% / +10.66% /
+26.53% / +43.08%**. E breaks even at W=2.78 and regresses above that.

| S5 metric, macOS 0.173.0 | C | E |
|---|---:|---:|
| Cumulative input | 391,174 | 324,153 |
| Cached / uncached | 355,200 / 35,974 | 295,552 / 28,601 |
| Completed responses / native calls | 13 / 29 | 11 / 26 |
| Classified retrieval calls | 17 | 15 |
| Output / reasoning tokens | 2,894 / 682 | 2,917 / 921 |
| Native process / launcher end-to-end s | 121.32 / 122.98 | 106.06 / 107.51 |

Both S5 patches passed the independent CLI arity and unchanged-dispatch
oracle. They traced the command registry and shell launchers, made identical
production edits, and passed a combined focused run before the full suite
after their final edits (59 C / 58 E cases, two optional skips each).
W=1/2/5/10/20 deltas were **−17.13% / −17.42% / −18.04% / −18.66% /
−19.27%**; both input components fell, so no positive W breaks even.

| S6 metric, Linux 0.172.0 | C | E |
|---|---:|---:|
| Cumulative input | 250,608 | 227,723 |
| Cached / uncached | 234,880 / 15,728 | 199,936 / 27,787 |
| Completed responses / native calls | 13 / 30 | 12 / 29 |
| Classified retrieval calls | 8 | 12 |
| Output / reasoning tokens | 4,297 / 1,203 | 4,545 / 1,802 |
| Native process / container end-to-end s | 107.49 / 108.16 | 113.20 / 113.86 |

Both S6 arms traced dump, helper and pipeline failure propagation, passed
the independent malformed-shape/no-overwrite/valid-config oracle, and ran
the successful focused checks, shell syntax, and four-case mock suite
after the final edit. C repeated verification after editing the new test
file again. W=1/2/5/10/20 deltas were **−9.13% / −4.06% / +8.09% /
+21.84% / +37.54%**, with break-even W=2.90.

### Shared-edit aggregate

| Task class (C → E) | Cumulative input | W=1 | W=2 | W=5 | W=10 | W=20 | Break-even W |
|---|---|---:|---:|---:|---:|---:|---|
| Direct callers (S1–S2) | 617,549 → 653,940 | +5.89% | +6.23% | +7.01% | +7.85% | +8.75% | None |
| Dynamic wiring (S3–S4) | 740,179 → 854,627 | +15.46% | +18.26% | +24.87% | +32.15% | +40.23% | None |
| Ordered shared contracts (S5–S6) | 641,782 → 551,876 | −14.01% | −12.29% | −8.39% | −4.31% | −0.05% | 20.19 |
| All shared edits | 1,999,510 → 2,060,443 | +3.05% | +4.68% | +8.46% | +12.53% | +16.91% | None |

Six pairs completed; four improved unweighted, and median input fell
10.22%. Aggregate input rose 3.05%, both individual macOS regressions
exceeded 20%, responses rose from 80 to 81, and calls fell from 188 to 182
(3.19%, not 10%). Process time was 674.93 → 664.02 s. Uncached input rose
26.80% (147,606 → 187,163), compared with +43.53% in the historical shared
fixture. The uncached increase persists in aggregate; the cumulative-input
saving did not replicate. At W=5 aggregate input rose 8.46% rather than
the historical 4.91% reduction. Historical measurements are not pooled.

Arduino/Linux improved at W=1 in three of three, totaling −13.24%, but
only −2.84% at W=5 and +4.93% at W=10. Dotfiles/macOS totaled +11.61% at
W=1 and +14.43% at W=5. Repo, task mix and native runtime vary together;
these are diagnostics, not a causal client comparison or an independently
validated narrower deployment. The mandatory five-of-six rule did not pass.

### Broader tasks

All run below on the pinned Linux client unless otherwise noted. Each
read-only answer was checked against the frozen source facts and the
unchanged worktree; no test run is required for a source-only task.

| Pair | Cumulative input C → E | Cached / uncached C → E | Responses / calls C → E | Retrieval C → E | Output / reasoning C → E | Process / end-to-end seconds C → E |
|---|---:|---|---|---:|---|---|
| B1 | 118,689 → 133,187 | 88,832 / 29,857 → 114,944 / 18,243 | 6 / 17 → 8 / 16 | 15 → 9 | 1,490 / 90 → 1,636 / 61 | 39.97 / 40.58 → 47.68 / 48.24 |
| B2 | 68,351 → 54,340 | 61,568 / 6,783 → 47,872 / 6,468 | 5 / 7 → 4 / 4 | 6 → 4 | 959 / 53 → 740 / 0 | 28.45 / 29.10 → 23.03 / 23.75 |
| B3 | 165,823 → 116,028 | 128,000 / 37,823 → 91,776 / 24,252 | 7 / 18 → 5 / 11 | 7 → 4 | 1,340 / 45 → 1,200 / 64 | 38.33 / 38.87 → 34.29 / 34.85 |
| Q1 | 77,670 → 58,674 | 60,288 / 17,382 → 45,312 / 13,362 | 5 / 11 → 4 / 5 | 9 → 2 | 820 / 0 → 618 / 0 | 31.64 / 32.18 → 23.08 / 23.70 |
| Q2 | 40,199 → 40,841 | 32,128 / 8,071 → 27,008 / 13,833 | 3 / 5 → 3 / 6 | 4 → 5 | 631 / 0 → 705 / 16 | 19.17 / 19.83 → 21.35 / 22.07 |
| Q3 | 63,314 → 53,815 | 51,968 / 11,346 → 47,104 / 6,711 | 4 / 6 → 4 / 6 | 5 → 6 | 508 / 0 → 566 / 0 | 18.44 / 19.08 → 29.59 / 30.12 |

B1 answers correctly traced the Bash source chain and launch overrides.
E avoided C's full `ai/install.sh` read and used fewer retrieval calls;
however, it took two more responses. Both did some further discovery
after the decisive launch facts. C's full read and E's later repeated
source-chain search are waste examples, not causal attribution. The
weighted deltas at W=1/2/5/10/20 were **+12.22% / +1.94% / −13.42% /
−23.24% / −30.05%**; E improves only above break-even W=2.25.

B2 correctly identified override, IDE and PATH precedence, no fallback on
a failed explicit override, and `tools` exiting after `version` without a
config dump. C's additional test/doc inventory after reading dispatch
was unnecessary; E stopped after confirming the Makefile path. Deltas
were **−20.50% / −19.07% / −15.99% / −13.02% / −10.14%** across the five
weights. Both input components fell; there is no positive break-even W.

B3 answers correctly identified `PermissionError`, the narrow ordinary
lexical fallback, SQLite `:memory:`, and the absence of model or vector
work. C reread the cache setup and fallback ranges (items 13, 18), and E
still consulted nonessential historical notes and extra wiring (6, 10).
Deltas were **−30.03% / −31.12% / −32.82% / −33.96% / −34.78%**; both input
components fell, so no positive W breaks even.

Behavior investigations (B1–B3) passed the scoped performance thresholds:
**352,863 → 303,555 input (−13.97%)**, median −20.50%, two improvements in
three, and no individual regression above 20%. Responses were 18 → 17,
calls 42 → 31, and process time 106.76 → 105.00 s. Cached input was
278,400 → 254,592 and uncached input 74,463 → 48,963. Aggregate W=1/2/5/10/20
deltas were **−13.97% / −17.51% / −23.25% / −27.25% / −30.20%**, with no
positive break-even W. This is a scoped Linux result; it is not evidence
that active host profiles or broader task mixes have the same effect.

Q1 both located the exact two smoke call sites and the executable boundary.
E avoided C's repeat file inventory and whole smoke-script read; both
used bounded dispatch evidence. W=1/2/5/10/20 deltas were **−24.46% /
−24.21% / −23.83% / −23.57% / −23.38%**; both input components fell, so no
positive W breaks even.

Q2 both located explicit/default selection, the Python writer and shell
consumers. C's final search overlapped the two already-read files; E had
an unnecessary failed lookup of a nonexistent project policy file and
extra broad discovery. W=1/2/5/10/20 deltas were **+1.60% / +13.27% /
+32.68% / +46.53% / +56.90%**. Break-even W=0.89 is below the required range.

Q3 both identified the import, source-directory precedence, definition
and two install/rollback call sites. C read the full installer files and
reread the consumer range, while E used shorter searches but reread an
overlapping portion of the implementation and installer. E used less input
despite the slower run and more classified retrieval. W=1/2/5/10/20 deltas
were **−15.00% / −18.93% / −25.80% / −30.96% / −34.98%**; no positive W
breaks even.

| Broader scope | Pairs | Input C → E | Median | Responses / calls C → E | Weighted delta W=1 / 2 / 5 / 10 / 20 | Break-even W |
|---|---:|---:|---:|---|---|---|
| Behavior | 3/3 | 352,863 → 303,555 | −20.50% | 18 / 42 → 17 / 31 | −13.97% / −17.51% / −23.25% / −27.25% / −30.20% | None, E lower |
| Exact lookup | 3/3 | 181,183 → 153,330 | −15.00% | 12 / 22 → 11 / 17 | −15.37% / −14.10% / −12.01% / −10.52% / −9.41% | None, E lower |
| Localized implementation | 0/3 | Unmeasured | — | — | — | — |
| Both completed read-only classes | 6/6 | 534,046 → 456,885 | −17.75% | 30 / 64 → 28 / 48 | −14.45% / −16.36% / −19.48% / −21.67% / −23.29% | None, E lower |

Exact lookup also met the scoped efficiency thresholds (two initial
improvements, no individual regression above 20%, and calls down 22.73%),
although process time rose 69.26 → 74.01 s. Read-only worktrees did not
change. The twelve accepted pairs combined showed only −0.64% unweighted
input and +0.80% at W=5 (break-even W=2.45). This is the tested mix, not
a prevalence-weighted production result. It also omits localized edits.

### Stop and reconciliation

Completed **6/6** shared-edit pairs, **6/9** broader pairs, and **0/3**
resolution pairs. The **25 native attempts** include the unmatched Linux
S1 control and consumed **5,945,020 recorded input** (5,376,640 cached;
568,380 uncached). The frozen forecast floor was 190,000 per arm at the
close of the exact block. The next localized pair therefore projected
**6,325,020**, above the material-overrun gate of 6,300,000. No next arm
was launched. The 36-attempt limit was not reached. Localized edits are
budget-stopped and unmeasured. Resolution would not restore the initial
five-of-six gate and could not fit the same budget rule.

Token Profiler and the native stream reconciled completed response usage
without counting repeated cumulative summaries; the failed engineering
verification attempt also had fully recorded native usage. There were
no unobservable native-attempt balances in this run. The controller's
own investigation usage was not available in an attributable local record.
The saved macOS input frames checked contained the assigned policy once
and not the opposite policy. The source and observation checks did not
require weakening permission boundaries or changing the active profiles.
Private records and oracles are retained under
`~/.local/share/dotfiles-retrieval-research/configuration-e-resumed-2026-12-03/`;
manifest SHA-256 `4a98d68340f33f45b28523ef5383227261d11cb45a394a7d5304fb7314e176d6`.
No credentials or private transcripts were committed.

### Independent retrieval audit

The audit uses completed native items and captured output. It treats a
grouped call that closes a real gap as useful and does not count diff review
or required checks as discovery. It is not a claim that all captured bytes
were delivered to the model. Representative identifiable waste:

| Pair | C | E |
|---|---|---|
| S1 | Repeated root inventory after instructions/test paths were discovered; further unrelated guard and profiler installation retrieval before editing (items 7, 17, 19). | Further unrelated guard and profiler installation retrieval plus a failed search for an already specified suite (items 17, 19, 20); an additional caller search after successful full verification (item 33). |
| S2 | Repeated root and script listings after paths and status were resolved (items 3, 6, 12). | No comparable repeated workspace inventory; the late broad call-site search repeated wiring already shown by Makefile and script reads (item 11). |
| S3 | Repeated repository-root/cache boundary retrieval and a failed inventory of unrelated build/check paths after the CLI and suite were identified (items 24, 28, 29, 32). | After the two dispatch paths and separate installed copy were proven, repeated guard lookups did not close a task gap (items 26–31); several additional reads revisited optional skips after successful verification (44–47). |
| S4 | Extra script directory listing after path discovery (item 4); an unsuccessful Make invocation was recorded separately as a tool failure. | Root and tracked-file inventories repeated the already located dispatch, helper and test paths (items 6, 11). |
| S5 | Repeated caller query and unrelated LSP test-body retrieval (items 16, 20). | Unrelated profiler lookup ran after the final edit while focused checks were underway (items 19, 20). |
| S6 | Repeated root inventory, and Git history did not add evidence for pipeline behavior (items 10, 11). | Repeated inventories and documentation queries after the caller and helper were clear (items 12, 14, 16, 17). |

No confirmed unnecessary full-file reread in these pairs. The existing
Agent Feedback scan of S2 matched native usage and calls and flagged one
overlapping-source signal in each arm; it does not substitute for the audit.
macOS classification applied the same native routing classifier after
normalizing the absolute Bash wrapper path; the fixture route scores are
not correctness evidence for these tasks.

## Workload prevalence boundary

A bounded manual screen of 20 recent Codex session titles found five
ordinary examples with corroborating native task-complete events: two
behavior investigations (profile wiring and toolchain setup), two exact
lookups (terminal color and a replaced tool), and one implementation
session (Neovim configuration persistence). These are purposefully
selected examples, not a representative denominator. Some sessions span
multiple turns, and the implementation title alone does not establish a
shared edit. Provider provenance was not required for classification. This
shows that the task types occur, but does not estimate an adoption-eligible
arrival rate; use conditional workload scenarios rather than interpreting
the lack of a positive lower bound as zero actual work.

## Conditional 90-day and twelve-month payback

The most favorable observed read-only scope at both required endpoints
was behavior investigation: **16,436** input saved per matching task at
W=1 and **50,436** weighted input at W=5. Exact lookup saved 9,284 and
13,142 respectively; an equal mix of both classes saved 12,860 and 31,789.
These are benchmark means, not guaranteed operational savings.

The measured benchmark cost, including the failed verification attempt,
was 5,945,020 units at W=1 or 8,218,540 units at W=5. Across all attempts,
native process time totaled about 30.5 minutes; this excludes preparation,
review and other controller work. The estimates below charge all recorded
benchmark cost to the proposed scope, exclude prior research expenditure,
and use **zero added costs only as an optimistic bound**. The new
investigation was real but its input and operator time were not reconciled.
There were no E rollout or steady-state costs incurred. A rollout would
need configuration/setup, verification on updates and an explicit per-task
choice, for example selection of a separate native `CODEX_HOME`. No such
profile was deployed. Include those fixed costs in the numerator, and
subtract per-task activation/verification overhead from per-task savings
before computing recovery. Track operator time separately; the observed
behavior process-time gain was only 0.59 seconds per task, not a measured
operator-time saving.

| Candidate scope | W | Benchmark-only break-even tasks | Eligible tasks/week over 90 days | Eligible tasks/week over 12 months |
|---|---:|---:|---:|---:|
| Behavior | 1 | 362 | 28.16 | 6.96 |
| Behavior | 5 | 163 | 12.68 | 3.13 |
| Exact lookup | 1 | 641 | 49.86 | 12.33 |
| Exact lookup | 5 | 626 | 48.69 | 12.04 |
| Equal read-only mix | 1 | 463 | 36.01 | 8.90 |
| Equal read-only mix | 5 | 259 | 20.14 | 4.98 |

For the most favorable scope, the following hypothetical *eligible* rates
show net input in millions after recorded benchmark cost. Actual net would
be lower after added costs. Task counts round down within each horizon.

| Eligible behavior tasks/week | 90 days W=1 | 12 months W=1 | 90 days W=5 | 12 months W=5 |
|---|---:|---:|---:|---:|
| 1 | −5.75 | −5.09 | −7.61 | −5.60 |
| 5 | −4.89 | −1.67 | −4.99 | +4.89 |
| 10 | −3.84 | +2.60 | −1.76 | +18.01 |
| 25 | −0.67 | +15.42 | +7.97 | +57.35 |

The read-only scopes would recover the observed cost at sufficient volume,
but the study did not establish that either validated workload runs often
enough in the pinned Linux environment, or transfers to the maintained
everyday host profiles. At W=1—the tighter observed payback case—neither
scope pays for itself in 90 days at the illustrated rates. Shared-edit
adoption fails on measured efficiency, and the broader workload mix does
not meet the required gates. Therefore the evidence does not justify an
operational E profile now, even selectively. No Claude validation was
started.
