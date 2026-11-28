# smart-read

Hybrid code search for Claude Code and Codex. It returns the few line ranges a task needs instead of whole files, so
less code enters, and is then re-read from, the conversation context.

Install from this checkout with `uv tool install --reinstall ./llm/smart-read`. Use
`uv tool install --reinstall './llm/smart-read[sql]'` only to opt into the SQL pilot.

```bash
cd /path/to/repository
smart-read search "where are spend API retries configured" --lexical # agent default, no models
smart-read search "token refresh" --path src/auth/ -k 3          # file, directory prefix or glob
smart-read search "facebook_spend" --lexical                     # no models: BM25 + trigram only
smart-read search "refresh token" --lexical --max-tokens 1200    # estimated token budget, with a hard byte limit
smart-read search "refresh token" --lexical --ranges-only       # numbered path/range headers, no source
smart-read search "how are files reconciled" --hybrid --diagnostics
smart-read search "how are files reconciled" --semantic
smart-read outline models/marts/ad_spend_daily.sql               # symbols with line ranges, no models
smart-read status                                                # report current semantic coverage, no downloads
smart-read index                                                 # explicit request only; foreground, Ctrl-C to stop
smart-read gain                                                  # calls, ranges, files and estimated token savings
```

Search accepts exactly one mode. `--lexical` never loads a model. `--hybrid` is equivalent to omitting the
mode flag and falls back to lexical when no valid local vectors are available. `--semantic` only returns
validated vector matches; when none are available it prints a coverage message and exits successfully without
substituting lexical results. `--diagnostics` reports the requested mode, effective mode, and any semantic
coverage on stderr. There is no automatic routing mode.

## Opt-in v3 preview

Keep using `--lexical` when you want model-free search, or omit the profile to keep the existing hybrid behavior.
Choose `--profile balanced` for lightweight conceptual search: it matches Blink vectors against the source body and
signature metadata separately, then combines the stronger match with the lexical results. Identifier-like queries
keep the W9 head. On unscoped prose queries, the bounded relationship channel can discover neighbors through local
Python imports or literal dbt model references. An import is not a call, and a graph neighbor is not proof of relevance.

Choose `--profile quality` to rerank up to 30 of those candidates with Jina contextual code-token MaxSim. It reads
FP16 passage vectors and scores them in FP32. It is slower and needs more disk and RAM; it is not a semantic-only mode
or a purpose-trained reranker. Neither preview changes the default or replaces the original source excerpts.

Use the `preview` package extra with the usual dependencies. Point it at **existing local assets**; the preview
checks their digests and never fetches files:

```sh
export SMART_READ_BLINK_DIR=/path/to/0b033346145bfcc95b81658349da73c50abfc7a3
export SMART_READ_JINA_DIR=/path/to/516f4baf13dec4ddddda8631e019b5737c8bc250
smart-read index --profile balanced         # only when explicitly requested
smart-read search 'how are files reconciled' --profile balanced --diagnostics
smart-read index --profile quality          # builds or reuses balanced data first
smart-read status --profile quality
smart-read search 'where does cancellation stop work' --profile quality --max-tokens 1024
```

`--profile` is incompatible with `--lexical` and `--semantic`. If Blink coverage in the requested scope is missing,
stale or corrupt, search reports the reason on stderr and uses W9 lexical ranking over the same scope. Missing Jina
vectors in the rerank head fall back to balanced; an unbuilt or stale graph is omitted. Search checks models and
refreshes changed text, but never fills passages or rebuilds the graph. Re-run explicit `index` to restore coverage.
`status` verifies stored vectors and reports coverage and model identities; it can be slower than a query.

Add `--shell-scope` to `index`, `status` and `search` consistently (with a profile or `--lexical`) to also consider
tracked `.bats` files and extensionless scripts with a shell shebang in their first 256 bytes. This scope never runs
scripts and keeps ordinary W9 boundaries, not the experimental shell block parser. `--evidence` is a separate opt-in
search probe: it can add one import-linked Python candidate containing matching call, attribute-read or assertion
syntax. It does not establish runtime dispatch, test adequacy, or source sufficiency. It has no effect on scoped queries.

### Preview cache and rollback

Fixed scope and shell scope use separate `*-v2-preview1.db` and `*-v2-preview1-shell.db` files under `SMART_READ_CACHE`.
Balanced and quality share their source rows, graph and Blink vectors within a scope. A preview namespace binds to one
absolute Git worktree and validates source bytes, parser versions, model/tokenizer digests and vector payloads before
reuse. Changes to a source file invalidate its vectors and the relationship snapshot. Content-identical files can be
reused across branch switches. Preview search rechecks the Git scope and source excerpts before printing; if it detects
a concurrent edit, retry. This is not a filesystem-wide atomic snapshot.

Explicit indexing commits batches of eight passages and resumes previously committed work after interruption. Blink
indexing is limited to 25,000 chunks; Jina is limited to 4,096 (at most 384 MiB of raw FP16 passages per repository
scope, before SQLite overhead). Quality search only reads the 30 shortlisted matrices. Matching still scans local
Blink vectors exactly, and model verification and startup cost recur in fresh processes. Each preview scope holds its
own nonblocking OS lock; a racing command gets a retry message rather than waiting or reading partial state.

For an incompatible or damaged cache, stop all commands using it and move aside the affected preview `.db` and any
matching `-wal` and `-shm` sidecars together, then explicitly rebuild. You can also choose an empty `SMART_READ_CACHE`
directory and keep pointing at the same local model assets. Roll back by dropping the preview flags or using the old
wheel: the legacy `*-v2.db` and its model assets were not migrated. Do not delete a live SQLite file or a lock file
while a command may still hold it.

See the [W50–W59 implementation report](benchmark/v3/w50-w59.md) for the measured trade-offs, component decisions,
reproduction commands and release gates. These profiles are runnable previews, not certified replacements.

## Usage stats

Every `search` and `outline` call appends one line to `~/.cache/smart-read/usage.jsonl`. Each line records the
agent, the command, the ranges and files shown, the output size, and the full size of those files. `smart-read gain`
totals them per agent and command. The agent is `codex` when `CODEX_THREAD_ID` or `CODEX_SANDBOX` is set, otherwise
`claude` when `CLAUDECODE` is set, otherwise `other`. Sandboxed Codex cannot write `~/.cache`, so its calls go to
`$TMPDIR/smart-read-usage.jsonl`, and `gain` merges them into the main log. macOS purges `$TMPDIR` after a few idle
days, so run `gain` now and then.

Savings are an upper-bound estimate: tokens are approximated as characters / 4, and the baseline assumes the agent
would otherwise have read every shown file in full. Range reads the agent makes afterwards are not subtracted.

## How it works

1. **Chunks follow symbols.**
   - Python uses `ast`: each function or class is one chunk, and large classes split into their methods.
   - Plain SQL can use the optional Tree-sitter SQL pilot. Missing grammar, unsupported syntax, and Jinja use the existing regex boundaries. Terraform, YAML, Markdown and C-like languages keep their existing boundaries.
   - Chunks are merged up to about 60 lines; longer ones split into overlapping 60-line windows.
   - Files come from `git ls-files` (tracked and untracked, honoring ignores). Symlinks, non-regular files, binary files, and files over 512 KB are skipped.
2. **Three rankings are fused** with Reciprocal Rank Fusion (k = 60):
   - **BM25** over SQLite FTS5 with Porter stemming. camelCase and snake_case identifiers are split, and symbol and path are weighted 5 and 2.
   - **Trigram** FTS5 over source text, for partial identifiers and strings.
   - **Dense cosine** over local ONNX embeddings, computed exactly by brute force.
3. **Fusion is weighted** BM25 0.7 / trigram 0.3 / dense 1. Up to 50 results per channel enter fusion, with stable
   ties on an unchanged index. Exact paths and strong path suffixes contribute bounded candidates.
   Identifier-shaped queries prefer visible Python definitions by exact or normalized name, then partial
   names when there is no exact or normalized definition match.
   Before taking the top `k`, repeated ranges are dropped and overlaps are clipped to unseen lines.
   Lower-ranked candidates backfill available slots. The default numbered format and 9,000-character cap are unchanged.

The [v3 audit](benchmark/v3/w0.md) separates candidate, ranked, and displayed retrieval.
The [evaluation](benchmark/v3/w9.md) compares the candidate with pinned v2 and Semble and explains why v3 is not ready to release.
The [W20–W29 continuation](benchmark/v3/w29.md) traces the interaction between semantic, signature and graph retrieval and keeps W9 unchanged.

Search shows at most 40 source lines per result. A clipped result keeps the indexed symbol label in its header,
separate from source lines. Use `--ranges-only` for numbered path/range headers without source text. With
`--max-tokens N`, smart-read estimates tokens as characters / 4, not with a tokenizer. It enforces a conservative
UTF-8 byte cap of `min(4 × N, 9000)`, including headers, separators, any notice, and the final newline. The opt-in
modes cut output at line boundaries and show a cap notice (just `...` if the budget is very small).

The active index is one versioned SQLite file per repository under `~/.cache/smart-read` (or `SMART_READ_CACHE`).
The first search after upgrading builds the new `*-v2.db` cache under the existing lock. Older caches are left on disk
for rollback; their vectors are not reused because they lack identity information. Each query checks file identity,
including nanosecond change and modification times, and re-chunks changed files. Changing the SQL parser refreshes SQL
rows without rebuilding unrelated files.

Models live in `~/.cache/smart-read/models` by default. Search never downloads a model, embeds repository chunks, or
starts background workers. Hybrid search uses only validated local vectors and falls back to lexical results if they
are unavailable. `--lexical` skips models entirely. `smart-read status` checks local coverage and reports the ready
and total chunk counts; `status --lexical` reports disabled without loading a model. Use an explicit `smart-read index`
to generate vectors for the current cache.

For offline provisioning, make the supported FastEmbed snapshot available under `SMART_READ_CACHE/models`
(default `~/.cache/smart-read/models`). Once the files are in place, an explicitly requested
`HF_HUB_OFFLINE=1 smart-read index` can use the local assets without fetching any missing ones. Check coverage
with `smart-read status`. For migration, rollback, and release checks, see the [release notes](benchmark/w8.md).

Search, status, and index require a Git repository; a parent folder containing multiple repositories is rejected. `--path`
filters search results, not discovery: cd into the actual repository first. `outline` works anywhere. It uses
[`ast-grep outline`](https://ast-grep.github.io/reference/cli/outline) for symbol and member ranges, falling back to the
built-in parser if ast-grep is unavailable, returns no symbols, or can't run. SQL uses the same boundary extractor
for search and outline. Decorated Python files keep the built-in parser so the ranges include decorators.

Indexing runs in the foreground, loads pending text in batches of 64, and prints progress before model loading and
after each committed batch. Ctrl-C exits with status 130; rerunning resumes the remaining chunks. Model inference
can still use substantial RAM, which is released when the process exits. Never detach indexing.
An OS lock is held until the command exits, without a time-based expiry. Concurrent search, status, or index commands in the
same repository fail with an "index in use" message; retry afterward. The lock file stays on disk but does not
represent a running process by itself. Completed batches remain saved after interruption.

Set `SMART_READ_EMBED` to override the default FastEmbed CPU model. The selected model must expose verifiable local
artifacts for vector reuse; the default Jina ONNX model does. The evaluation below describes the original model selection.

## Evaluation

For the pinned v2 W0 lexical baseline, see [the benchmark and source audit](benchmark/README.md).
It measures labeled source ranges, rendered context, and CLI/index costs separately.
The [W1/W2 results](benchmark/w1-w2.md) compare the versioned cache and ranking changes against that baseline.
The [W3 results](benchmark/w3.md) measure overlap removal and printed context.
The [W4 SQL pilot](benchmark/w4.md) documents the optional grammar, fallback, and boundary checks.
The [W5 lifecycle notes](benchmark/w5.md) document vector identity, coverage states, and cache migration.
The [W6 encoder comparison](benchmark/w6.md) explains why the faster static model stayed benchmark-only.

Run `python eval.py` against your own repositories to reproduce it. It uses the CodeSearchNet protocol on this
machine's repositories: Python docstrings are stripped from the indexed copy, each docstring's first sentence is the
query, and the target is the chunk holding that function.

672 queries over 952 chunks from four repositories on this machine, measured on 10 CPU threads. The default is the
weighted hybrid (bold).

| Method | MRR@10 | R@1 | R@5 | ms/query |
|---|---:|---:|---:|---:|
| BM25 | 0.443 | 0.314 | 0.625 | 1 |
| BM25 + trigram | 0.437 | 0.311 | 0.622 | 2 |
| dense `jina-embeddings-v2-base-code` | 0.537 | 0.414 | 0.696 | 17 |
| **hybrid, weighted RRF 0.7 / 0.3 / 1** | **0.554** | **0.418** | **0.754** | 17 |

Model selection, with equal-weight fusion:

| Embedding | dense MRR@10 | hybrid MRR@10 | hybrid R@5 | indexing speed |
|---|---:|---:|---:|---:|
| `snowflake-arctic-embed-xs` | 0.328 | 0.486 | 0.665 | 37 chunks/s |
| `bge-small-en-v1.5` | 0.483 | 0.504 | 0.695 | 13 chunks/s |
| `jina-embeddings-v2-base-code` | 0.537 | 0.534 | 0.722 | 6 chunks/s |

- **Fusion weights:** weighting BM25, trigram and dense 0.7 / 0.3 / 1 raised the hybrid from 0.534 to 0.554 MRR@10.
- **No reranking.** Every CPU cross-encoder fastembed offers lowered the hybrid's MRR@10 (0.509–0.532) and added 0.7–4.8 s per query.
- **Caveat:** docstring queries are a proxy. Agent queries mixing identifiers with prose should favor the lexical and trigram lists more.

## Agent integration

- Both agents default to `search --lexical` inside the target repository or `outline` for file structure. They may
  run foreground embedding indexing only on an explicit user request, and must stop it on cancellation.
- `read_hint.py`, a PreToolUse hook for Claude Read/Bash and Codex Bash, adds a non-blocking note when the agent reads a
  file of 80 or more lines whole with `cat` or an unranged Read. Set `READ_HINT_MIN_LINES` to change the threshold.
