# Smart-read v3 continuation: development evidence

[W10](w10.md) separates three ceilings: candidate availability, ideal ordering and ideal display under the matched budget. [W11](w11.md) adds a development-only pilot and a separate hidden-reserve protocol. The experiments then test [representations](w12.md), [resolved relationships](w13.md), [reranking](w14.md), [vocabulary feedback](w15.md), [selection](w16.md), [abstention](w17.md) and [performance](w18.md). [W19](w19.md) withholds release. The production search implementation and the historical reserve are unchanged.

## Reproduce

Run from the repository root. Supply clean local checkouts at the [manifest revisions](repos.json). The examples use an ignored scratch directory; preserve unique names for raw artifacts. The four historical evaluation repositories are not opened for experiment queries. Models and Semble must already be available locally, and cached dependencies must already exist for offline uv. These commands do not use the installed smart-read executable.

```sh
CORPUS=tmp/smart-read-v3-corpus
V2=24973e1dcbe1d08a75d577d5825200d8e8adc421
W9=91e0d97
BLINK=tmp/smart-read-v3-models/0b033346145bfcc95b81658349da73c50abfc7a3
SEMBLE=./tmp/smart-read-v3-semble
JINA="$HOME/.cache/smart-read/models/models--jinaai--jina-embeddings-v2-base-code/snapshots/516f4baf13dec4ddddda8631e019b5737c8bc250"

rtk python llm/smart-read/benchmark_oracle.py "$CORPUS" "$V2" > tmp/smart-read-w10-v2.json
rtk python llm/smart-read/benchmark_oracle.py "$CORPUS" "$W9" > tmp/smart-read-w10-w9.json
rtk python llm/smart-read/benchmark_v3.py --corpus "$CORPUS" --continuation > tmp/smart-read-w11-v2.json
rtk python llm/smart-read/benchmark_v3.py --corpus "$CORPUS" --continuation --mode rg-normalized > tmp/smart-read-w11-rg.json
rtk proxy uv run --offline --no-project --python 3.13 --with "$SEMBLE" python llm/smart-read/benchmark_v3.py --corpus "$CORPUS" --continuation --mode semble --blink "$BLINK" > tmp/smart-read-w11-semble.json
rtk python llm/smart-read/benchmark_continuation.py "$CORPUS" > tmp/smart-read-w12-w17-lexical-final.json
rtk python llm/smart-read/benchmark_continuation.py "$CORPUS" --arm scope > tmp/smart-read-w12-scope.json
rtk proxy uv run --offline --no-project --python 3.13 --with model2vec==0.10.0 python llm/smart-read/benchmark_continuation.py "$CORPUS" --arm dense --blink "$BLINK" > tmp/smart-read-w12-dense-final.json
rtk python llm/smart-read/benchmark_retrieval.py --corpus "$CORPUS" --continuation --engine "$W9" --arms v2 chunks30 chunks120 sql-cte > tmp/smart-read-w12-granularity.json
rtk proxy uv run --offline --no-project --python 3.13 --with fastembed==0.9.1 --with model2vec==0.10.0 python llm/smart-read/benchmark_neural.py jina-maxsim "$JINA" --seed-blink "$BLINK" --length 64 --batch 8 > tmp/smart-read-w14-jina-maxsim.json
rtk proxy uv run --offline --no-project --python 3.13 --with fastembed==0.9.1 --with model2vec==0.10.0 python llm/smart-read/benchmark_neural.py jina-maxsim "$JINA" --seed-blink "$BLINK" --length 128 --batch 8 > tmp/smart-read-w14-jina-maxsim-128.json
rtk python llm/smart-read/benchmark_scale.py --engine "$W9" --against "$V2" > tmp/smart-read-w18-cli.json
rtk python llm/smart-read/benchmark_continuation_report.py tmp --pool tmp/smart-read-w11-pool.jsonl > tmp/smart-read-continuation-report.json
```

The `v2` label in the granularity tool means unchanged retrieval for the selected engine; `--engine "$W9"` pins that experiment to W9. Semble is pinned at `aaeb5f6d45e703b2e2f082974261d6d4d93098a3`. Rank-only timings exclude refresh and rendering; dense timing is for scoring all views in one pass. The CLI leg alternates fresh processes per query with warmed caches and should run without other benchmarks. Review [continuation-results.json](continuation-results.json) for machine-readable counts, asset digests, slices and timing metadata. The ignored raw files retain per-query traces and original result ranges, not source excerpts.

The historical pre-optimization selector trace may be absent on a fresh clone. The report omits its before/after comparison in that case; it is not needed to reproduce the current arms.
