# W38 — Real-corpus process costs and the next development families

The in-process W29 timings could not tell whether a fresh CLI process was losing time to the ranker. This run alternates pinned v2 and W9 child processes with the same queries and output budget on four clean development checkouts. The pairing order and query permutation are seeded. Each repository has four fresh-index pairs and three repetitions of all its development queries with a warm index. Both conditions start new Python processes. “Cold” means a new SQLite index, not cold OS page caches. The generated source-edit check runs in a disposable local clone, with no changes to the pinned corpus.

| Repository | Indexed files / chunks | SQLite disk (both controls) | Cold p50 ms v2 → W9 | Warm p95 ms v2 → W9 (pairs) | Single edit ms v2 → W9 |
|---|---:|---:|---:|---:|---:|
| jaffle-shop | 41 / 69 | 0.57 MiB | 130 → 130 | 183 → 164 (45) | 117 → 115 |
| bats-core | 101 / 225 | 2.01 MiB | 177 → 176 | 172 → 159 (42) | 139 → 124 |
| click | 160 / 1,007 | 10.04 MiB | 436 → 429 | 184 → 208 (48) | 183 → 133 |
| sh | 109 / 1,398 | 13.11 MiB | 445 → 451 | 136 → 130 (48) | 176 → 134 |

The largest child RSS was 53.0 MiB across the combined run. Four of 199 paired outputs differed. All scratch add/edit/delete checks observed source visibility change as expected for the two controls. The Click warm p95 increased by about 13% in this run; the other repositories moved the other way. This is a descriptive tail at 48 repeated pairs, not evidence that W9 or a replacement passes the +10% gate. The small warm p50 range (roughly 113–117 ms) is much larger than either Blink encoding or vector scanning in the W29 harness. This comparison does not separately attribute interpreter startup, git discovery and SQLite work. It supplies no case for ANN, another cached representation, or a service.

Research replay is not an executable shipping search profile. Its build, rank, output and memory measurements are reported separately in [W30–W39](w30-w39.md). There is no two-host candidate latency, disk, concurrent cache, rollback or live-vector verification. The research runner uses disposable indexes, rechecks chunk identities and file digests against the pinned snapshot and rejects changed input. It is not designed to search a live mutable worktree. W9 lifecycle tests cannot qualify a persistent research profile.

## Expand development, not the reserve

The clean, separate ShellCheck family at `400706c352ba5fc306d93a5266e47901a47868e0` supplies a measured scope gap: of 101 tracked paths, W9 discovery admits 22 and none of the 31 Haskell files. The six draft tasks in [W28](w28.md) are therefore suitable for testing **scope** and for sourcing human queries, not for adding zero-recall labels to the matched ranking comparisons. Do not treat a docs-only answer as correct for a task whose necessary implementation is in Haskell. None of these drafts was added to scored qrels.

Additional collection prompts for independent validation on this family:

| Draft query | Roles to confirm independently |
|---|---|
| Why can a warning in an included file disappear even though the file was read? | Include handling; diagnostic filtering; default/override |
| How does an opt-in check named in local configuration become eligible to emit a warning? | Configuration parse; check selection; verification or example |
| Where does a proposed fix become a patch rather than a diagnostic, and how are files without edits handled? | Fix production; patch formatting; no-change branch |
| Trace how the reported source position becomes a field in the JSON output. | Internal position; formatter mapping; test or alternative formatter |
| A directive and a command-line setting differ on which shell a script uses. Where is the final dialect chosen and consumed? | Precedence decision; downstream behavior |
| Find the implementation of check selection by warning code. Which similarly named operation only filters the emitted diagnostics? | Direct implementation; contrast or verified misleading alternative |

These are author drafts, not reviewed query/answer pairs. Reviewers should verify the assumptions in each question, rewrite or reject it, and record alternatives rather than treating the proposed roles as gold.

For the next development collection, use ShellCheck and recruit disjoint families with C/C++, mixed configuration/code and SQL scope. Collect developer questions before generating pools, including lineage and trace tasks with complementary roles, ambiguous names, exact identifiers and verified wrong lookalikes. Use the [blind review rubric](w30-review.md) with different authors and reviewers. Continue toward the 600-query allocation from W28, while sizing the critical slices prospectively using paired clustered variance from a larger reviewed development set. Do not split closely related forks or near-duplicate tasks across folds. No independent submissions or second host were available. No new reserve was created; only an independent custodian should establish its protocol and custody, and no new reserve should be opened without development qualification.
