# Lexical and semantic search across file contents

## Smart-read selection

Run `search`, `status`, and `index` from the target Git repository, not a parent containing multiple repositories. `outline` works anywhere. Use RTK (for example, `rtk proxy smart-read ...`) when available; examples below show the underlying CLI.

| Need | Command | Use |
|---|---|---|
| Model-free discovery | `smart-read search 'behavior' --lexical -k 5` | Default for agents; exact and near identifiers, configuration, prose discovery. |
| Lightweight conceptual search | `smart-read search 'behavior' --profile balanced -k 5 --diagnostics` | Opt-in preview; Blink body/metadata, protected fusion, bounded relationship discovery. |
| Hard conceptual search | `smart-read search 'behavior' --profile quality -k 5 --diagnostics` | Opt-in preview; Jina code-token MaxSim over the first 30 candidates, with higher cost. |
| Existing standard hybrid | `smart-read search 'behavior' --hybrid -k 5 --diagnostics` | Legacy lexical + local dense vectors; alternative if already provisioned. |
| Semantic-only matches | `smart-read search 'behavior' --semantic -k 5 --diagnostics` | Deliberate vector-only discovery, not routine escalation. |

Prefer a single informed route. Escalate only when the previous evidence is insufficient and the next route addresses the gap. Quality is not uniformly better than Balanced; both are previews, and neither establishes complete multi-file evidence. Do not pay for a second search if a targeted read, LSP request, or structural query resolves the question.

### Modes, availability and scope

- Always specify `--lexical` for model-free search. Omitting the mode uses standard hybrid; modes are mutually exclusive. `--profile` selects an advanced hybrid preview and cannot be combined with `--lexical` or `--semantic`.
- `--diagnostics` reports effective mode, coverage, and fallback reasons on stderr. Standard hybrid falls back to lexical; Balanced falls back to lexical for missing/invalid Blink coverage; Quality falls back to Balanced when the Jina head cannot be fully scored (and to lexical if Blink is unusable). Stale/unbuilt graphs are omitted. Semantic-only never substitutes lexical matches; a valid search with no vectors can exit successfully with no results. Do not mistake fallback for advanced retrieval or an empty result for absence of code.
- If availability is genuinely uncertain, use `smart-read status` or `smart-read status --profile balanced|quality` (choose one profile). Status may be slower than a query; prefer one diagnostic search when it can answer the task. `status --lexical` needs no model. If a preview is unavailable, continue with existing tools rather than repeatedly retrying or indexing.
- `--path PATH` filters results by file, directory prefix or glob, not discovery. Use it for known scope; omit it when finding unknown locations or intentionally discovering graph neighbors. Graph traversal is disabled for scoped queries and is bounded to eligible unscoped prose queries. Resolved imports/dbt refs do not establish calls or relevance.
- If tracked extensionless shell entry points or `.bats` fixtures are missing, try `--shell-scope` with `--lexical` or a preview profile, or use bounded `rg`. Use the same shell scope for any explicitly authorized profile index/status/search; scope-specific preview vectors may not exist. Never execute source to discover it.
- `--evidence` is an optional preview probe for a single import-linked Python candidate containing matching syntax. It has no effect on scoped queries and has no demonstrated pilot retrieval gain. Do not use routinely or treat its results as verified callers, tests, or sufficient evidence.

Search refreshes source but never downloads models, fills missing passage vectors, or rebuilds preview graphs. Index only on explicit user request: `HF_HUB_OFFLINE=1 smart-read index` for standard vectors, `smart-read index --profile balanced` or `smart-read index --profile quality` for provisioned preview assets. Keep it foreground; stop on cancellation. Preview assets must already exist locally. For a busy cache or detected concurrent edit, retry only after the conflict clears; never delete a live database or lock. Do not manage cache recovery mid-task unless authorized.

## Read complete ranges

Use `-k 5` (or fewer), `--ranges-only` for locations, and `--max-tokens N` when a bounded snippet response is useful. The latter enforces a UTF-8 byte budget of `min(4*N, 9000)`, not an exact token count. Search shows at most 40 source lines per result; a symbol header is not proof that the entire body was displayed. A missing match can be due to ranking, clipping, indexing scope, or unavailable models.

For a known symbol, locate its definition and surrounding boundaries with `rg -n`. Read decorators, the complete body, relevant validation, and error handling. A following match is a boundary only when its scope proves it: nested methods and multiline shell bodies require structural inspection. Use `smart-read outline FILE` when boundaries are ambiguous. If a snippet is incomplete, read the missing ranges with `sed`; do not keep requesting the same context.

## Trace callers and verify

Trace references in the narrowest owning package first, then its callers and tests. Distinguish definitions, imports, aliases, overrides, and unrelated symbols with the same spelling; grep hits, semantic similarity, and graph edges alone do not establish symbol identity or execution. Expand the scope only to resolve an actual uncertainty. Use LSP and structural search for reference verification. If static reads cannot establish a dynamic relationship, use a focused test or report the uncertainty rather than claiming complete reference coverage.

If an exact search fails after checking scope and spelling, switch to a behavior query only if the implementation is still unknown. Preserve qualifications and surrounding sections when applying this method to documents rather than code. Stop discovery once the relevant implementation, callers, contracts and verification path are established.
