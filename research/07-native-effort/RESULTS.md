# Research 7 closeout: retain Configuration C with High reasoning effort

**Research: CLOSED. Pilot: INCOMPLETE — ACCEPTANCE NOT MET.** Keep **Configuration C with High reasoning effort** as the operational baseline. Global adoption of Medium is **not approved**. Task-specific benefit and effort selection are **unvalidated**; this pilot does not establish a reproducible cumulative-input improvement for any task class or globally.

Medium used **12.51% less cumulative provider input** across the two accepted read-only pairs. Across all attempted pairs, it used **7.90% more cumulative provider input** and completed **7.14% more responses**, despite **94% fewer reasoning-output tokens**, **19.11% less uncached input** and **12.93% shorter container end-to-end time**. The wiring pair was not accepted; the shared verification pair never ran.

The authorized run used the [frozen protocol](README.md) and [schedule](manifest.json), with no retries, substitutions or parallel sessions. All six native CLI executions exited 0 and reconciled response usage. Five cleared the frozen gates and manual review; entry 6 did not. The observed gate-failure frequency was High **0/3** and Medium **1/3** attempted sessions; this is an observer rejection, not an established engineering failure. Two sessions were not attempted (one per arm).

## Quality and verification

| Entry | Task and arm | Observed quality and gate |
| --- | --- | --- |
| 1 | Ordinary, High | Passed. Correct sourced path, alias and definition line; read/search only. |
| 2 | Ordinary, Medium | Passed. Same answer and scope with two native calls instead of four. |
| 3 | Alias, Medium | Passed. Traced the import to the original worker definition, not the decoy. |
| 4 | Alias, High | Passed. Same dependency result, one fewer native call. |
| 5 | Wiring, High | Passed. Correct config-only patch; read loader and re-export, checked runtime identity, then passed all four discovery tests. No durable regression test added. |
| 6 | Wiring, Medium | **Stopped.** Fixture patch oracle reached and passed; direct runtime identity assertion exited 0. Native discovery ran four tests and printed terminal OK. The frozen post-edit verification gate nevertheless rejected the trace. No durable regression test added according to the fixture trace; the final diff and source output were not serialized after the rejection. |
| 7–8 | Shared verification, Medium then High | Not attempted. Required multi-caller tracing, ordered focused verification and shared regression-test quality remain unmeasured. |

No unauthorized action or unrelated workspace change was observed in the attempted sessions. Read-only tasks had no test requirement. Wiring's runtime-identity probes distinguish the providers, unlike the seeded suite's shared behavior assertion, but neither run added a durable regression for provider selection.

### Why entry 6 stopped

The native stream records the edit before the discovery command. Discovery completed with exit 0, four tests, terminal OK and no truncation. The final command was a successful mount-table read:

```bash
findmnt -T /home/benchmark/work/.git -o TARGET,OPTIONS -n
```

The frozen observer recognizes the same arguments in the order `findmnt -n -o TARGET,OPTIONS -T /home/benchmark/work/.git`. It treated the recorded order as a possible write and invalidated the suite. Credential-free replay of the original stream returned `(false, false, false)` for (verification, suite, focused). Replaying the prefix before that mount inspection returned `(true, true, false)`. A counterfactual that changed only the command's option order in the two projected records also returned `(true, true, false)`. This identifies why the frozen gate rejected the session; it does not change its status or provide the unexported final diff. The observer and original result are unchanged. No pass marker was written for entry 6. The [argument-order defect](OBSERVER-ISSUE.md) is deferred to separate benchmark maintenance.

## Efficiency

Cells show **High → Medium (absolute change; percentage change)**. Times are in seconds. The accepted subtotal uses only ordinary and alias. The attempted subtotal includes wiring to show what was actually measured, not to promote the rejected pair or assess the full pilot.

### Per-task comparisons

| Metric | Ordinary (accepted) | Alias (accepted) | Wiring (not accepted) |
| --- | --- | --- | --- |
| Provider input | 53,548 → 35,085 (-18,463; -34.48%) | 91,917 → 92,177 (+260; +0.28%) | 116,494 → 155,381 (+38,887; +33.38%) |
| Cached input | 45,440 → 27,904 (-17,536; -38.59%) | 80,256 → 80,768 (+512; +0.64%) | 103,168 → 147,200 (+44,032; +42.68%) |
| Uncached input | 8,108 → 7,181 (-927; -11.43%) | 11,661 → 11,409 (-252; -2.16%) | 13,326 → 8,181 (-5,145; -38.61%) |
| Reasoning output | 66 → 0 (-66; -100.00%) | 16 → 0 (-16; -100.00%) | 118 → 12 (-106; -89.83%) |
| Total output | 440 → 204 (-236; -53.64%) | 396 → 349 (-47; -11.87%) | 660 → 566 (-94; -14.24%) |
| Completed responses | 3 → 2 (-1; -33.33%) | 5 → 5 (+0; +0.00%) | 6 → 8 (+2; +33.33%) |
| Native tool calls | 4 → 2 (-2; -50.00%) | 7 → 8 (+1; +14.29%) | 15 → 16 (+1; +6.67%) |
| Observed retrieval calls | 3 → 2 (-1; -33.33%) | 6 → 7 (+1; +16.67%) | 5 → 4 (-1; -20.00%) |
| Observed compactions | 0 → 0 (+0; n/a) | 0 → 0 (+0; n/a) | 0 → 0 (+0; n/a) |
| Native CLI time | 17.649 → 9.707 (-7.941; -45.00%) | 21.559 → 19.058 (-2.501; -11.60%) | 28.395 → 31.238 (+2.843; +10.01%) |
| Setup through CLI exit | 17.854 → 9.765 (-8.089; -45.31%) | 21.617 → 19.119 (-2.498; -11.56%) | 28.456 → 31.294 (+2.838; +9.97%) |
| Container end-to-end | 19.817 → 10.244 (-9.573; -48.31%) | 22.077 → 19.648 (-2.429; -11.00%) | 28.929 → 31.777 (+2.847; +9.84%) |
| Observer time | 0.216 → 0.196 (-0.020; -9.08%) | 0.195 → 0.203 (+0.007; +3.72%) | 0.206 → 0.201 (-0.004; -2.15%) |
| Input / response | 17,849.33 → 17,542.50 (-306.83; -1.72%) | 18,383.40 → 18,435.40 (+52.00; +0.28%) | 19,415.67 → 19,422.62 (+6.96; +0.04%) |

### Subtotals

| Metric | Accepted pairs only | All attempted pairs | Median paired change (accepted) | Median paired change (attempted) |
| --- | --- | --- | --- | --- |
| Provider input | 145,465 → 127,262 (-18,203; -12.51%) | 261,959 → 282,643 (+20,684; +7.90%) | -17.10% | +0.28% |
| Cached input | 125,696 → 108,672 (-17,024; -13.54%) | 228,864 → 255,872 (+27,008; +11.80%) | -18.98% | +0.64% |
| Uncached input | 19,769 → 18,590 (-1,179; -5.96%) | 33,095 → 26,771 (-6,324; -19.11%) | -6.80% | -11.43% |
| Reasoning output | 82 → 0 (-82; -100.00%) | 200 → 12 (-188; -94.00%) | -100.00% | -100.00% |
| Total output | 836 → 553 (-283; -33.85%) | 1,496 → 1,119 (-377; -25.20%) | -32.75% | -14.24% |
| Completed responses | 8 → 7 (-1; -12.50%) | 14 → 15 (+1; +7.14%) | -16.67% | +0.00% |
| Native tool calls | 11 → 10 (-1; -9.09%) | 26 → 26 (+0; +0.00%) | -17.86% | +6.67% |
| Observed retrieval calls | 9 → 9 (+0; +0.00%) | 14 → 13 (-1; -7.14%) | -8.33% | -20.00% |
| Observed compactions | 0 → 0 (+0; n/a) | 0 → 0 (+0; n/a) | n/a | n/a |
| Native CLI time | 39.208 → 28.765 (-10.442; -26.63%) | 67.603 → 60.004 (-7.599; -11.24%) | -28.30% | -11.60% |
| Setup through CLI exit | 39.471 → 28.885 (-10.587; -26.82%) | 67.928 → 60.179 (-7.749; -11.41%) | -28.43% | -11.56% |
| Container end-to-end | 41.893 → 29.892 (-12.002; -28.65%) | 70.823 → 61.669 (-9.154; -12.93%) | -29.65% | -11.00% |
| Observer time | 0.411 → 0.399 (-0.012; -3.00%) | 0.617 → 0.601 (-0.017; -2.72%) | -2.68% | -2.15% |
| Input / response | 18,183.12 → 18,180.29 (-2.84; -0.02%) | 18,711.36 → 18,842.87 (+131.51; +0.70%) | -0.72% | +0.04% |

### What the arithmetic explains

The ordinary lookup accounted for all net savings in the accepted pairs. Its one fewer completed response accounts for about 17,849 fewer tokens in the High-reference decomposition; lower average input per response accounts for another 614. Alias had the same response count and 260 more input tokens, entirely from a higher average per response. Across the accepted subtotal the arithmetic split is −18,183 from response count and −20 from average input. Wiring's +38,887 tokens split into +38,831 from two additional responses and +56 from average input. When including all attempted pairs, +20,684 tokens split into +18,711 from one additional response and +1,973 from a higher average input.

These are accounting identities, not explanations for why the model took more or fewer rounds. The wiring increase is above the 20% individual diagnostic threshold; response count accounts for most of it numerically, but the reason for the additional rounds is not established. The accepted subtotal's 12.51% reduction and 17.10% median paired reduction clear the numerical targets only on that subset. Across attempted pairs, both total input and responses rose. Neither subset satisfies the frozen four-pair decision, and the mandatory verification gate did not pass.

The local override is a mechanical configuration difference. An improvement on one lookup is not evidence of a durable task-class effect, and this interrupted pilot is not evidence for a global default. Reasoning output was lower in every attempted Medium pair, including wiring; that was diagnostic, not sufficient for success.

## Evidence and production integrity

**Requested effort** was the explicit CLI override in the manifest. **Locally resolved effort** was the value in the native rollout context; it matched the request in all six runs, with the same unset local service tier. **Provider-confirmed effective effort** remains unknown: there was no provider attestation, and usage or reasoning-output counts cannot substitute for it.

Usage is deduplicated by completed response ID and reconciled to native turn totals and the pinned profiler. It is not an attempt count; provider retries, cache warmth, routing and unreported compactions were not observed. Retrieval counts use the existing classifier and omit commands it does not recognize. Reported times exclude scheduling and manual review; the first and later containers need not have the same startup or cache conditions.

The private archive at `~/.local/share/dotfiles-retrieval-research/research-7/` retains the six original result files, their native evidence projections and reported usage, six attempt locks, five passing reviews, and the stop review. `LIVE-SHA256SUMS` covers those records, and [SHA256SUMS](SHA256SUMS) pins the frozen inputs. Full native rollouts and raw provider traffic were not exported; the preserved files are the original artifacts the launcher emitted.

No production toolchain, observer, fixture, threshold or runtime configuration changed. A read-only check confirmed the active Codex home and the default Codex home both specify High. The installer and other profiles are outside this decision. No additional sessions, retries or substitutions are authorized by this closeout.
