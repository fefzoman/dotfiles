# Smart-read v2 W0: architecture and retrieval baseline

Does a high-ranked result actually show the line an agent needs? W0 measures the indexed range and the printed snippet separately. It also captures the cost of finding that evidence without changing production code.

## Reproduce

From the dotfiles root, with Git and Python 3.11+ linked against SQLite with FTS5 and trigram support:

```sh
python llm/smart-read/benchmark.py > smart-read-w0.json
```

Stdout is JSON with per-query scores, split/category summaries, runtime versions, settings, and data hashes. Stderr gives a one-line summary. The harness runs the current source with an isolated checkout of `18c7b9dad06f23a013cda2790dfc6ab5af702da4` plus two checked-in SQL/Terraform fixtures; it does not use the installed binary, the working tree as its corpus, or the user search cache. No model, credentials, or network access are needed. Use an output path outside the indexed tree or Git-ignore it. The engine hash tells baseline and candidate runs apart.

[Queries and judgments](queries.tsv) were authored and checked against source, not selected from a ranking run. They cover exact/partial identifiers, path-like queries, error/config strings, paraphrases, tests, multi-file evidence, SQL, YAML/Terraform, and four negatives. There are 13 tuning and 35 held-out queries, including one and three negatives respectively. Some multi-file judgments name more than one useful range. Use only the tuning split to choose weights; this small held-out set is a regression signal, not an independent or representative product evaluation.

- A hit must contain the whole labeled evidence interval; exact-path results do not get credit for the rest of the file. Recall counts unique labeled intervals, MRR uses the first useful rank, and binary nDCG credits a result only when it adds a previously unseen interval, with an ideal of one interval-bearing result per rank. A single chunk can satisfy multiple recall labels but earns at most one rank credit. Negatives are excluded from ranking averages; their returned hits are counted separately.
- Ranked metrics use stored spans. Displayed metrics use complete numbered source lines in actual CLI stdout, not the header's advertised range. The harness conservatively discards the last potentially cut line when the overall cap is reached. A duplicate is a later range overlapping an earlier range in the same path. Output bytes include headers and the newline; tokens are estimated as Unicode code points divided by four.
- Cold CLI means a fresh Python process and an empty SQLite cache (once per query); warm CLI means a fresh process with a populated cache (twice per query). The in-process measurement includes incremental refresh and ranking, but not process startup, connection, locking, or formatting. Initial index creation is measured five times without ranking. These are not cold OS filesystem-cache measurements. RSS is the OS-reported child high-water mark and can include Git subprocesses.
- Freshness has separate new, modified, deleted, and same-size/same-mtime probes. The stale probe rate is a diagnostic over these four cases, not a prediction of real edit frequency. Index disk size is the SQLite database plus any WAL, not usage logs or models.

## Lexical baseline

[Machine-readable results](baseline-lexical.json) are from an Apple M4 (10 cores), macOS arm64, Python 3.13.18, and SQLite 3.54.1. The pinned corpus produced 403 chunks from 109 refreshed files. FastEmbed 0.9.1, NumPy 2.5.5, and ONNX Runtime 1.32.0 were installed but not used in this run.

| Positive judgments | Recall@5 | Recall@10 | MRR@10 | nDCG@10 |
|---|---:|---:|---:|---:|
| Tuning, ranked (12) | 0.708 | 0.708 | 0.597 | 0.616 |
| Tuning, displayed (12) | 0.708 | 0.708 | 0.597 | 0.616 |
| Held-out, ranked (32) | 0.750 | 0.781 | 0.620 | 0.643 |
| Held-out, displayed (32) | 0.656 | 0.656 | 0.596 | 0.597 |

Held-out exact definitions scored 4/4 at rank five. Partial queries scored 2/4 ranked and 1/4 displayed; path-like queries scored 2/3 both ways. Paraphrases scored 2/6 ranked and 0/6 displayed. Across all held-out queries, 31/35 outputs hit the character cap, averaging 8,145 bytes (about 2,034 estimated tokens). Overlap affected 3/313 ranked hits and no complete displayed ranges. Two queries returned zero results, both negatives; the third held-out negative returned unrelated hits. Ordinary new/modified/deleted probes stayed current; a same-size, same-mtime replacement still matched old content.

| Timing | Samples | p50 | p95 |
|---|---:|---:|---:|
| Initial index, in-process | 5 | 182 ms | 186 ms |
| Cold-index CLI | 48 | 310 ms | 322 ms |
| Warm-index CLI | 96 | 108 ms | 115 ms |
| Warm in-process search | 96 | 21 ms | 23 ms |

The ordinary single-file modification took 19.5 ms to refresh; index files occupied 6.81 MiB and peak child RSS was 41.6 MiB. These are single-machine samples, not universal latency targets. SQL and Terraform evidence comes from small synthetic additions, not a separate production corpus. The sample exposes output truncation but is too sparse in overlap to validate a W3 deduplication gate.

A local Jina model cache existed, but the dotfiles search database had zero vectors and there was no prebuilt vector index for the pinned corpus. No vectors were created for this run. The optional Semble reference and end-to-end agent task measurements were not run.

## Actual behavior

| Layer | Source and contract |
|---|---|
| Entry points | [pyproject.toml](../pyproject.toml) installs the single `smart_read.py` module as a Hatchling wheel and binds `smart-read` to `main()`. [ai-install.sh](../../ai-install.sh) installs it with uv. Both agent profiles use the [navigation skill](../../skills/navigation-retrieval/SKILL.md); their [read hook](../../read_hint.py) recommends bounded reads, not a retrieval API call. The legacy [eval.py](../eval.py) and tests call Python functions directly. |
| Discovery and refresh | [`repo_root`, `repo_files`, `refresh`](../smart_read.py#L160) resolve the Git worktree, discover tracked and non-ignored untracked paths with `git ls-files -co --exclude-standard -z`, and filter to allowlisted text names/extensions. The library falls back to a recursive walk when Git listing fails; the CLI first requires a Git root. Refresh scans file stats on every query, skips files above 512,000 bytes or with NUL in the first 4 KiB, and replaces changed/deleted chunk and FTS rows together before committing. |
| Boundaries | [`segments_of` and `chunk_file`](../smart_read.py#L129) use Python AST (including decorators and qualified names in split large classes) with regex family fallback. The index merges small adjacent segments to about 60 lines and windows segments longer than 80 lines at 60 lines with 10 lines of overlap. [`outline`](../smart_read.py#L417) is index-free: ast-grep first, the built-in detector on failure or Python decorator input; outline ranges can differ from search. |
| Cache and schema | [`connect`](../smart_read.py#L180) uses SQLite WAL at `SMART_READ_CACHE` (default `~/.cache/smart-read`), with a 16-hex SHA-1 prefix of the resolved worktree path for the key. `files` stores path, mtime and size; `chunks` stores path, inclusive start/end, display symbol, text, and optional vector blob; `lex` and `tri` join by rowid. `meta.embed` invalidates vectors on model-name change. There is no schema or parser version. The CLI takes a nonblocking per-worktree OS lock, returns 1 on contention and 130 on interrupt, and has an in-memory lexical fallback on `PermissionError`. |
| Ranking | [`lexical`, `trigram`, `search`](../smart_read.py#L233) use quoted OR terms, Porter/unicode61 BM25 over split identifiers (symbol/path/body weights 5/2/1), and a separate trigram index over **body only**. Per-channel limit is 50. Weighted reciprocal rank fusion uses `k=60` and weights 0.7/0.3/1.0 for BM25/trigram/dense. `--path` is an optional prefix or glob filter (absolute paths are converted to worktree-relative); it does not reduce discovery or refresh. No explicit tie-break is specified. |
| Semantic lifecycle | [`embed_pending` and `dense`](../smart_read.py#L256) lazily load FastEmbed/Jina on CPU. Explicit foreground `index` commits pending vectors every 64 chunks; default search reuses available vectors with NumPy exact cosine and never fills missing vectors. It can initialize the model for a query if vectors exist; pending coverage is repo-wide. `--lexical` bypasses dense retrieval. Despite lazy imports, `fastembed>=0.9,<0.10` and `numpy>=2` are base install dependencies, not extras; ast-grep is an external optional executable. |
| Output | [`main`, `render`, `record`](../smart_read.py#L319): `smart-read search "refresh token" --lexical -k 5` emits ranked path/range headers, synthetic reciprocal-rank scores and numbered lines (40 per result; 9,000 characters plus cap notice). `smart-read outline FILE` emits inclusive ranges. `smart-read index --root PATH` embeds in the foreground; `smart-read gain` reports approximate savings against reading matched files whole. Search and outline log estimated usage; the log counts selected hits rather than what survives the final cap. |

The existing suite already covered Python boundaries, split-identifier normalization, basic path filtering and modification, outline fallbacks, model-free search, vector reuse, lock contention, and interruption/resume. W0 adds model-free exact/split/partial/path examples, ignore/new/delete checks against both FTS channels, an outline header assertion, and a scorer test for overlapping/truncated ranges. The legacy docstring evaluator remains separate: it uses the first paragraph as a proxy query, rebuilds embeddings, and times precomputed rankings for its hybrid row. Its published figures are not comparable to W0.

## Minimal next changes

**W1 — Metadata and cache compatibility.** Keep the current parser and chunk windows. Capture actual definition names, qualification/parent, and kind at the boundary before labels are merged; retain the source range and literal text. Store only metadata with a consumer, not a second parser or a new FTS engine. Keep unknown fields unset. Add a cache schema version and rebuild only the incompatible derived cache under the existing lock, with a test from the old schema and an interruption/failure check. The rebuild must leave lexical search usable without creating embeddings. Do not infer definition identity from a truncated display label, or treat same-size/same-mtime freshness or vector identity as solved by a schema version.

**W2 — Ranking.** Keep both FTS indexes, current limits, and RRF as the control. First test a deterministic tie-break and full path equality for path-intent queries; the path and partial results show room to improve. Test an exact/qualified definition boost on ambiguous tuning fixtures before adopting it: the current held-out exact sample shows no miss. Measure each signal separately; do not penalize tests or general call sites unconditionally. Keep OR term escaping, verify punctuation/quotes and empty input, and add a bounded short-prefix fallback only if tuning shows a need the existing channels cannot cover. Use held-out ranked and displayed scores, output sizes, and warm p95 as gates rather than assuming metadata boosts help.

**Risks.** File mtime/size cannot detect stat-preserving edits, and a file changing between stat and read can invalidate the saved identity. Model-name-only invalidation does not establish vector revision, dimension, or preprocessing compatibility; default search may fall back to asset fetching when a query needs a model not available on disk. Window overlap and renderer truncation are separate from ranking relevance. None of these production behaviors changed in W0.
