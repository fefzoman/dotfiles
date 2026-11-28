# W40 reviewer instructions

Review the excerpt before opening surrounding source. An excerpt can be plausible and still fail to answer the question. We want to know what it establishes, what it leaves out, and whether another implementation or source range could answer the same question.

Use only the shuffled packet, its development-only manifest, this rubric, and read-only checkouts of the specified revisions. Render or inspect the exact inclusive lines in the pinned Git blob; verify the file's SHA-256 first. Do not consult prior results, old qrels, or another reviewer's answers. You can inspect other source in the same pinned checkout. Record missing, ambiguous, or out-of-scope evidence as such.

## Excerpt decisions

| Label | Meaning |
|---|---|
| `direct` | Answers the question or establishes an evidence role. |
| `alternative` | Establishes a genuinely different valid way to answer. |
| `supporting` | Helpful context, but not enough to establish the role. |
| `related` | Shares a name, topic, subsystem, or valid dependency, but does not answer the question. |
| `irrelevant` | Unrelated in the checked source scope. |
| `misleading` | Plausible but wrong: for example a wrong same-name module, obsolete path, or test of different behavior. |
| `unresolved` | Cannot judge reliably. Missing decisions are also unknown, not negatives. |

The role vocabulary is `implementation` (definition or operation), `caller` (invocation), `consumer` (uses a value or setting), `execution` (branch, guard, normal/fallback behavior), `contract` (interface, parameter, configuration or default), `upstream`, `downstream`, `verification` (tests or assertions), and `error_origin` (origin or mapping of the failure). A verified import is not a verified call. A test's name is not proof it exercises a behavior. A code generator's literal output is not itself a runtime invocation. Explain which lines establish a relationship and how you verified it.

Use one JSON line per item, with `item`, `query_id`, `family`, `revision`, `reviewer`, `range`, `label`, `roles`, `sufficient_as_shown`, `minimum_spans`, `uncertain`, and `reason`. A span has `path`, `start`, `end` and `source_sha256`. The `range` repeats the shown range and digest. Use `roles` for established roles, not every topic mentioned. Explain any prerequisite or missing guard, signature, dependency or definition in `reason`. Nominate the necessary lines in `minimum_spans`, even if they were not shown. Set `sufficient_as_shown` only if the shown excerpt itself contains all stated minimum spans for the roles it claims. Distinct intervals must remain distinct; do not bridge gaps by concatenating source.

## Query decisions

Write one additional JSON line per query, with `query_id`, `family`, `revision`, `reviewer`, `reason`, `scope`, `status`, and `alternatives`. Valid dispositions are `answerable`, `verified_absence`, `out_of_scope` and `unresolved`. Describe the checked scope, including exclusions. Only an answerable query has nonempty alternatives. Each alternative has three fields:

- `required`: map from each necessary role to **all** source spans that establish it.
- `optional`: map in the same format for useful but nonessential roles.
- `relationships`: zero or more records with `kind`, `method`, and spans `from`, `to`, and `evidence`. Record the direction and source-level verification method, not just name similarity.

Put substitutable evidence in separate alternatives. One alternative is a compatible set: a configuration key in one implementation and a consumer belonging to another must not count as complete. A single source range may satisfy more than one role. For negative or ambiguous queries, do not assume an answer exists or that a missing match means verified absence.

## Independence and handoff

Give reviewers only the `blind/` files and this rubric. Keep the private mapping and developer traces separate. Have two reviewers work independently, preferably over the whole pilot. If capacity is limited, predeclare the overlap before reviewing, with conceptual, multi-role, exact/partial and difficult-negative queries represented across families. A third reviewer adjudicates conflicts without system identities. Retain raw submissions, agreement and unresolved counts by family and stratum, adjudication rationale, and versioned judgments separately. The validator checks shape and source provenance, not reviewer identity, independence, or the truth of a judgment.

For expansion, collect new questions **before** pooling results. Keep related forks and near-duplicates together for group splits. No part of this development packet is a reserve.
