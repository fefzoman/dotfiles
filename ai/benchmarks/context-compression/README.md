# Exact source extraction pilot

The question was whether reading a complete definition by name saves work beyond a
bounded native read. `smart-read search` already finds and clips ranked snippets;
it does not promise complete definitions. `outline` already supplies ranges, but
its Python fallback can group small classes and its other fallbacks can use
heuristics. Neither contract should change to support this experiment.

The candidate patch adds an opt-in, Python-only extraction probe. It reads one
current file without an index or a model, resolves names from the AST, and emits
unaltered bytes after a range header. Ambiguity, unsupported input and oversized
definitions produce nonzero exits and explicit native fallbacks. There is no
dependency expansion, multi-file batching or guessed non-Python boundary. The
patch and routing rule run only in temporary benchmark directories.

## Decision: REJECT

Do not add extraction to the installed CLI or recommend it in the live
retrieval skill. All 30 Codex trials passed, but the candidate did not meet
either token threshold. Agents chose native reads for all six candidate
trials where extraction could have returned a complete definition. They
called it only in the two oversized trials; both calls returned an explicit
fallback, followed by a successful native read. Keeping the extra command
would add a path to maintain without showing that it saves work.

All-task values are median / p90 (nearest rank, 10 trials per arm).
The [per-trial measurements](results.jsonl) retain all outcomes. The
summarizer also prints paired differences by task and repetition.

| All tasks | A: native | B: current | C: candidate |
|---|---:|---:|---:|
| Acceptance | 10/10 | 10/10 | 10/10 |
| Provider input tokens | 55,326 / 119,010 | 82,164 / 133,542 | 83,368 / 138,931 |
| Cached input tokens | 49,344 / 106,880 | 71,552 / 120,320 | 69,056 / 126,720 |
| Provider output tokens | 394 / 816 | 424 / 1,290 | 551.5 / 1,322 |
| Reasoning tokens, included in output | 0 / 0 | 7 / 231 | 46 / 115 |
| Reported tool events | 3.5 / 5 | 6.5 / 26 | 6 / 23 |
| Shell events | 3 / 4 | 6.5 / 25 | 6 / 22 |
| Estimated shell-result tokens | 1,774.5 / 6,502 | 2,400 / 5,682 | 2,330.5 / 5,485 |
| Estimated retrieval tokens | 1,220 / 1,831 | 1,226.5 / 1,750 | 1,107.5 / 1,680 |
| Estimated on-demand instruction reads | 0 / 0 | 844 / 844 | 881 / 881 |
| First target evidence, seconds | 13.404 / 21.201 | 13.741 / 23.181 | 12.481 / 22.326 |
| End-to-end seconds | 30.059 / 49.730 | 33.759 / 70.845 | 41.093 / 60.991 |

| Large-file tasks, including fallback (8 per arm), median / p90 | A | B | C |
|---|---:|---:|---:|
| Provider input tokens | 65,326 / 120,363 | 95,866.5 / 167,299 | 94,542 / 179,916 |
| Estimated retrieval tokens | 1,671 / 3,150 | 1,392.5 / 1,866 | 1,188 / 1,831 |
| Reported tool events | 4 / 6 | 12.5 / 26 | 12.5 / 25 |
| End-to-end seconds | 37.789 / 50.625 | 37.529 / 86.141 | 46.096 / 62.124 |

- **Against B:** C used 14.7% fewer median estimated retrieval tokens (goal:
  25%) and 1.4% fewer median provider input tokens (goal: 10%). Median tool
  events were unchanged. Median elapsed time rose 22.8% and estimated total
  shell-result tokens rose 8.4% on that cohort. Excluding the two oversized
  trials per arm still misses both gates: 9.7% and 5.3% reductions, respectively.
- **Against A:** on large-file tasks C used 44.7% more median provider input
  tokens, with 12.5 tool events versus 4 and a 22.0% higher median elapsed
  time. A had the lightest startup instructions and no less task acceptance.
- **Small control:** every run used one direct read. Median input was 25,300
  for B and 25,302.5 for C (+0.01%, below the 5% investigation threshold).
- **Quality:** all 12 edits changed only the intended module and passed the
  required regression and independent behavior check. All exact-definition
  answers and fixture byte comparisons passed, with no observed silent
  omission. The unit fixtures verify emitted bytes directly; live trials
  did not exercise a successful extraction. The CLI trace showed no exact
  repeated retrieval commands; overlapping ranges and semantically duplicate
  searches were not exhaustively tallied.

These are observed pilot differences, not causal savings attributable to
extraction. There were two trials per task and arm, no control over provider
caching, and too few independent tasks for useful uncertainty intervals.

## Reproduce

Use the pinned revision, Codex CLI, Python, `rg` and `ast-grep` versions in
[`configuration.json`](configuration.json). The launcher reuses local Codex
authentication without copying it. It calls the model; the candidate itself
does not. The token estimator uses the existing token-count dependency
(`tiktoken`), not another model.

```sh
python3 -m unittest discover -s ai/benchmarks/context-compression
python3 ai/benchmarks/context-compression/run.py tmp/context-rerun \
  --revision 5188caf50513e9197148dbdccc568a313bc95f93 --arms ABC --repetitions 2 --workers 5
python ai/benchmarks/context-compression/summarize.py tmp/context-rerun
python ai/benchmarks/context-compression/summarize.py tmp/context-rerun --rows
```

Each trial gets a detached worktree and a fresh disposable Codex profile.
A uses native routing. B adds the revision's shared policy, retrieval skill,
smart-read and read-hint hook. C adds only the prototype and one opt-in routing
line. The other installed profile hooks and plugins are excluded from all
arms; neither Claude nor a live-profile migration was tested. All arms use the
same compact model instructions and prompts. One fixed seed shuffles scheduling,
not model sampling. Trials overlap; provider caches are uncontrolled and times
are descriptive. The Python case study includes two edits in production functions,
decorator/ambiguity and oversized-definition fixtures, and a small direct-read
control. It does not generalize to all languages or workloads.

The two edit oracles check the changed behavior independently of the agent.
They also rerun the named existing regression. Completion times cover the
agent's turn, including its own validation, but not the independent grader.
The original preflights exposed untrusted project config, incompatible CLI
flags, and an unsuitable full-suite environment (system Python lacks NumPy).
They were stopped or superseded, not pooled with the focused comparison.
The local raw directories are `tmp/context-baseline*`, `tmp/context-comparison`
and `tmp/context-final`; they are intentionally not committed. Keep these
directories private because traces can include exact source and paths.

## Measurement boundaries

The provider reports input, cached input, output and reasoning. Cached input
is a subset of input; reasoning is not added to output. Estimated retrieval
tokens count target-associated shell results; command-result tokens include
all reported shell output. Both use `o200k_base`, not provider billing counts.
The estimator separately counts reads of policy and skill files. It does not
reconstruct the client's built-in messages, patch receipts or tool envelopes.
The known startup inputs are 301 estimated tokens of common instructions and
30 (A) or 1,070 (B and C) of worktree instructions. C adds 37 estimated tokens
when the retrieval skill is read, none at startup.
Shell events are observed subprocess launches at the CLI boundary, not a count
of native children, parser subprocesses or the read-hint hook. Those totals,
provider cost, and semantically duplicate source across differently phrased
commands are not available from these traces.

## Validation

The two prototype tests passed. With the parent Codex markers unset,
the smart-read unittest suite ran 44 tests (3 skipped) in the installed
smart-read Python environment, and the shared AI suite passed all 63 tests.
The live-profile smoke check was separate: 66 passed, 15 failed on stale
installed files and policies. No live profile was changed to make it pass.

## Rollback

Nothing is installed or enabled in the live profiles. To discard the study,
revert the benchmark-only commit and remove the private run directories when
you no longer need the traces. Existing commands, policy, and hook are unchanged.
