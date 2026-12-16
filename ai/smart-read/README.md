# smart-read

Local, context-efficient code search for Claude Code and Codex. Finds relevant source ranges instead of loading entire files. Combines Git-aware indexing, lexical and semantic retrieval, code-aware ranking, and bounded relationship discovery without external APIs, vector databases, or background workers.

## Installation

From the toolchain repository:

```bash
uv tool install --reinstall ./ai/smart-read
uv tool install --reinstall './ai/smart-read[sql]'      # optional Tree-sitter SQL
uv tool install --reinstall './ai/smart-read[preview]'  # optional v3 profiles
```

## Usage

Run search, status, and index inside the target Git repository. `outline` works anywhere.

```bash
smart-read search 'where are API retries configured'
smart-read search 'token refresh' --lexical --path src/auth/ -k 3
smart-read search 'refresh token' --lexical --max-tokens 1200
smart-read search 'refresh token' --lexical --ranges-only
smart-read search 'how are files reconciled' --hybrid --diagnostics
smart-read search 'how are files reconciled' --semantic
smart-read outline models/marts/ad_spend_daily.sql
smart-read status
smart-read index  # explicit foreground indexing
smart-read gain   # estimated context savings
```

`--path` accepts a file, directory prefix, or glob and filters results, not discovery. `-k` controls the result count. `--diagnostics` reports the effective mode, coverage, and fallback reasons on stderr.

## Search modes and profiles

| Selection | Retrieval | Best suited for |
|---|---|---|
| `--lexical` (default) | BM25, trigram, code-aware ranking | Identifiers, configuration, errors |
| `--hybrid` | Lexical + local FastEmbed vectors | General hybrid search |
| `--semantic` | Validated local vectors only | Semantic-only discovery |
| `--profile balanced` | Lexical + Blink dual representations + bounded graph discovery | Lightweight conceptual search |
| `--profile quality` | Balanced + Jina MaxSim reranking at depth 30 | Difficult conceptual queries |

Lexical search never loads a model. Search refreshes its local lexical cache but never embeds the corpus, builds a relationship graph, or downloads models. Hybrid falls back to lexical when vectors are unavailable; semantic-only returns no matches with a coverage message rather than substituting lexical results. Modes are mutually exclusive. Profiles are opt-in hybrid previews and cannot be combined with `--lexical` or `--semantic`. There is no automatic model routing.

### Local model setup

For standard hybrid or semantic search, provision the supported FastEmbed snapshot (default `jinaai/jina-embeddings-v2-base-code`) under `SMART_READ_CACHE/models` (`~/.cache/smart-read/models` by default), including its referenced blobs.

```bash
HF_HUB_OFFLINE=1 smart-read index
smart-read status
```

For the v3 previews, install the `preview` extra and point to the existing pinned local snapshots:

```bash
export SMART_READ_BLINK_DIR=/path/to/0b033346145bfcc95b81658349da73c50abfc7a3
export SMART_READ_JINA_DIR=/path/to/516f4baf13dec4ddddda8631e019b5737c8bc250

smart-read index --profile balanced
smart-read search 'how are files reconciled' --profile balanced
smart-read index --profile quality
smart-read status --profile quality
smart-read search 'where does cancellation stop work' --profile quality
```

Preview assets are digest-validated and never downloaded. Missing or invalid Blink vectors trigger lexical fallback; missing or damaged Jina vectors in the rerank head trigger balanced fallback. Stale graphs are omitted. Search refreshes text but never generates passage vectors or rebuilds graphs; explicitly rerun `index` to restore coverage.

## How it works

```text
Git discovery → Symbol-aware chunks → Incremental SQLite index
  → Lexical / Semantic / Relationship retrieval
  → Protected fusion → Optional MaxSim reranking → Source ranges
```

- **Discovery:** `git ls-files` includes tracked and non-ignored untracked files; skips symlinks, non-regular files, binaries, and files over 512 KB.
- **Chunking:** Python AST preserves functions, classes, and decorators. SQL supports optional Tree-sitter with regex fallback (including Jinja); Terraform, YAML, Markdown, and C-like languages use boundary rules. Long sections split into overlapping ~60-line windows.
- **Lexical retrieval:** FTS5 BM25 with Porter stemming, split camelCase/snake_case identifiers, symbol/path weights of 5/2, trigram matching, and definition/path prioritization.
- **Standard hybrid:** exact cosine similarity over local CPU embeddings; weighted RRF (k=60, BM25/trigram/dense weights 0.7/0.3/1), up to 50 candidates per channel.
- **Balanced:** separate Blink body and metadata similarities contribute one semantic rank; identifier protection, signature discovery, and bounded one-hop resolved Python imports/dbt references enrich candidates. Graph expansion is limited to unscoped prose queries; edges do not prove runtime calls or relevance.
- **Quality:** contextual Jina code-token MaxSim over the first 30 candidates, with FP16 passage storage, FP32 scoring, and direct-match tiers.
- **Rendering:** lexical snippets default to five results and 4,096 UTF-8 bytes. The output marks clipped lines or capped output. Read complete relevant ranges directly, use `--ranges-only` for location headers, or expand with `-k` and `--max-tokens`. An explicit `-k` alone uses the legacy output cap, as do explicit dense modes and profiles. `--max-tokens N` caps stdout at `min(4 × N, 9000)` bytes, including headers and notices. Each result shows at most 40 source lines; overlap handling and ranking are unchanged.

`outline` uses [ast-grep outline](https://ast-grep.github.io/reference/cli/outline) when available, otherwise built-in parsing. SQL shares search boundaries; decorated Python uses the built-in parser.

### Optional scope and evidence

- `--shell-scope`: includes tracked `.bats` files and extensionless scripts with a recognized shell shebang in the first 256 bytes, without executing them. Use consistently for `search`, `status`, and `index` with a profile or `--lexical`.
- `--evidence`: experimental preview search option that may add one import-linked Python candidate with matching call, attribute-read, or assertion syntax. Disabled for scoped queries; does not verify runtime dispatch or evidence sufficiency.

## Cache and configuration

| Setting | Purpose |
|---|---|
| `SMART_READ_CACHE` | Cache root (default `~/.cache/smart-read`) |
| `SMART_READ_EMBED` | Override standard FastEmbed model; requires verifiable local assets |
| `SMART_READ_BLINK_DIR` | Pinned local Blink snapshot |
| `SMART_READ_JINA_DIR` | Pinned local Jina snapshot |
| `SMART_READ_SQL_PARSER=regex` | Disable optional SQL grammar |
| `SMART_READ_SQL_DIAGNOSTICS=1` | Explain SQL parser fallback |

The standard cache uses `*-v2.db`; previews use separate `*-v2-preview1.db` and `*-v2-preview1-shell.db` files. Balanced and Quality share source rows, Blink vectors, and graph data within a scope. Preview caches validate worktree identity, source bytes, parser/model/tokenizer identities, and vector payloads. Changed files invalidate affected vectors and graph snapshots; unchanged content can be reused across branches.

Indexing runs in the foreground, commits resumable batches (standard: 64, preview: 8), and stops on Ctrl-C. Blink supports up to 25,000 chunks per scope; Quality supports up to 4,096 (384 MiB raw FP16 passage limit before SQLite overhead). Fresh processes still incur model verification and initialization costs.

Concurrent commands sharing a cache use a nonblocking OS lock; retry when busy. Preview search rejects detected concurrent source edits, but is not a filesystem-wide atomic snapshot.

**Recovery:** stop all commands using the affected cache, move aside its database and matching `-wal`/`-shm` sidecars together, and explicitly rebuild, or use an empty cache directory. Never delete a live database or lock file. Roll back by dropping preview flags or using the previous wheel; legacy caches remain intact.

## Evaluation

Retrieval on 61 authored development queries across four repositories, with matched source scope and a 1,024-unit common output budget (4,096 bytes).

| Metric | v2 Lexical | v3 Lexical | Balanced | Quality | Semble¹ |
|---|---:|---:|---:|---:|---:|
| Ranked Recall@5 | 55.7% | 55.7% | 64.3% | **68.8%** | 32.7% |
| Displayed Recall@5 | 44.0% | 44.0% | **54.5%** | **54.5%** | 31.0% |
| Conceptual Recall@5 | 39.1% | 39.1% | 52.2% | **60.9%** | 21.7% |
| nDCG@10 | .436 | .443 | .517 | **.551** | .255 |
| Complete evidence sets | 1/15 | 1/15 | 2/15 | 2/15 | 1/15 |

¹ Archived pinned Semble comparison, not a new live run. Quality improves ranked recall by 13.1 percentage points and conceptual recall by 21.8 points versus v2.

Performance on Apple M4, 24 GiB RAM, Python 3.13; fresh CLI processes with warm indexes:

| Metric | Lexical | Balanced | Quality |
|---|---:|---:|---:|
| p50 / p95 latency | 160 / 213 ms | 462 / 545 ms | 1,075 / 1,206 ms |
| Peak query RSS | 32.6 MiB | 135.1 MiB | 1,347.9 MiB |
| Index size² | 13.11 MiB | 19.21 MiB | 150.74 MiB |
| Initial preview index² | — | 1.16 s | 47.19 s |

² Largest tested repository: 1,398 chunks.

These descriptive results use range containment, not independently reviewed evidence sufficiency. Balanced offers the lower-cost advanced profile; Quality improves conceptual ranking but can clip critical matches at the output budget. Multi-file completeness, negative-query handling, independent evaluation, and second-host qualification remain unresolved. The lexical engine remains the stable agent default; both v3 profiles are previews, not certified replacements.

## Agent integration and usage stats

Claude Code and Codex can use `search --lexical` for discovery even with an older CLI and `outline` for file structure. Embedding indexing requires explicit user authorization and must stop on cancellation. The [retrieval guard](../TOOLCHAIN.md#retrieval-guard) checks recognized retrieval bounds in ordinary Git sessions; it never rewrites a command or clips a native read.

`search` and `outline` append usage to `~/.cache/smart-read/usage.jsonl`; sandboxed Codex can write to `$TMPDIR/smart-read-usage.jsonl` instead. `smart-read gain` merges logs and reports calls, ranges, files, and estimated token savings per agent and command. Run it periodically because temporary logs can be purged. Savings are an upper bound: characters / 4 compared with reading every shown file in full, without subtracting later range reads.
