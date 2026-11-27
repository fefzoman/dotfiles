# W30 and W37 — Adjudicating what displaced the evidence

A replacement with no legacy target is **unjudged**, not a negative. The reproduced Blink dual, Blink + graph, flat factorial, and identifier-tier controls had the same ranked source ranges as the archived W29 traces for all 61 queries. The v2, Semble, and normalized ripgrep comparators likewise reproduced their archived ranges; W9 reproduced its headline quality. See [W30–W39 commands and evidence](w30-w39.md) for trace names and revisions.

For the flat factorial control, 35 of the 74 legacy targets are shown in the first five matched excerpts. The first loss of the others is below rank five (26), outside the indexed source ranges (7), at the line cap (3), at the byte cap (2), or during overlap selection (1). Compared with Blink dual, four tasks lose a target when signature and graph votes are enabled. For example, the buyer aggregation task admits a metric time-spine YAML range and a README range that share vocabulary with the question. That does not establish whether either excerpt is useful. The `sh` displacement similarly admits two expansion ranges that need independent source inspection. The raw displacement matrix gives both sides' paths, ranks, and legacy containment; join the source ranges to the control catalog and channel ranks for provenance.

## Blind review packet, schema w30-v1

Give two reviewers **only** the shuffled `tmp/smart-read-w30-w37-review-ordered.jsonl`, this rubric, and read-only development checkouts from [the pinned manifest](repos.json). Do not share the developer trace (including the sentinel map), old labels, rankings, or experiment results. Check the commit and the file's SHA-256 before reviewing an item. The queue deduplicates exact ranges per query, but does not collapse overlapping spans; the difference can be a guard or a signature. It includes top results from controls and new arms, packed excerpts, and up to three randomly sampled unpooled canonical ranges per query. The researcher-only trace records the seed, digest and origins. Use separate, immutable submission files per reviewer.

For each excerpt, submit one JSON line with `item`, `reviewer`, `label`, `roles`, `minimum_spans` and `reason`. Evaluate the excerpt as shown before opening surrounding source. More than one valid answer is allowed. Use these graded gains for a future separate metric, not as a replacement for legacy Recall@5:

| Label | Gain | What the excerpt establishes |
|---|---:|---|
| `direct` | 3 | Directly answers the question or establishes a required evidence role. |
| `alternative` | 3 | A different valid implementation, configuration, or evidence path answers the same need. |
| `supporting` | 1 | Relevant context, but insufficient to establish the claimed role on its own. |
| `related` | 0 | Same subsystem, words, or verified edge; does not answer the question. |
| `irrelevant` | 0 | Unrelated within the declared scope. |
| `misleading` | 0 | A plausible wrong implementation, deprecated path, unrelated test, or wrong same-name item. |
| `unresolved` | — | Insufficient confidence, missing checkout, or unresolved ambiguity. Do not score as zero. |

For minimum sufficient evidence, submit exact inclusive ranges with `path`, `start`, `end`, `source_sha256`, and which signature, guard, control-flow branch, definition, operation, or dependency each range establishes. A single line is sufficient only if a reviewer could justify the answer from it. If the excerpt is not enough, say which source lines are missing and nominate them separately; don't award a sufficient-span hit to the excerpt. Multiple non-adjacent ranges are separate entries, not one fake contiguous excerpt. For a multi-file query, independently submit a query-level record with `query_id`, intended scope, required roles, alternative sufficient *sets* of ranges per role, and directional edge evidence (kind, source/target, source line, resolution method). Note distinct roles that can be answered from one file. For no-answer tasks, record the checked scope and distinguish unsupported file types or unclear intent from a verified absence.

Have a third reviewer resolve disagreements without engine identities. Keep both independent submissions, the adjudicated record, and rationale. Report double-rated coverage, unresolved fraction, raw agreement and nominal agreement corrected for chance, plus the rates by repository and stratum. Report relevant sentinel results separately as a pool-completeness diagnostic. Do not fit or evaluate a probability calibrator on guessed labels. After enough evidence is collected, group by repository family and near-duplicate query, use only adjudicated training folds for all preprocessing and calibration, and test selective risk and false abstention on disjoint groups with predeclared bounds.

**Status:** no independent submissions, adjudication, calibrated confidence, or reviewed minimum sufficient spans were available. W37's threshold sweep is descriptive only. The five authored no-target queries do not establish a negative precision or false-abstention bound.
