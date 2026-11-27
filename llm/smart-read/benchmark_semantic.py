"""W6 offline experiment: run each backend in its own process with local assets."""

import argparse
import hashlib
import json
import os
import platform
import resource
import statistics
import sys
import tempfile
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import smart_read as sr
from benchmark import DATA, REPEATS, REVISION, latency, load_cases, package, prepare_corpus, quality, snippet_spans, timed

MODELS = {
    "jina": ("jinaai/jina-embeddings-v2-base-code", "516f4baf13dec4ddddda8631e019b5737c8bc250", 768),
    "static": ("minishlab/potion-code-16M-v2", "e9d2a44ca6a05ac6685f3b23709ea57eb7352d5b", 256),
}


def local_model(mode, directory):
    name, revision, dimension = MODELS[mode]
    if not directory.is_dir() or directory.name != revision:
        raise ValueError(f"expected the local {name} snapshot directory named {revision}")
    if mode == "jina":
        from fastembed import TextEmbedding

        model = TextEmbedding(name, threads=os.cpu_count(), cache_dir=str(sr.CACHE / "models"),
                              specific_model_path=str(directory), local_files_only=True, lazy_load=True)
        if model.embedding_size != dimension:
            raise ValueError("unexpected Jina dimension")
    else:
        from model2vec import StaticModel

        static = StaticModel.from_pretrained(directory, normalize=False)
        if static.embedding.shape[1] != dimension:
            raise ValueError("unexpected Model2Vec dimension")

        def encode(texts, batch_size=64):
            return iter(static.encode(texts, batch_size=batch_size, use_multiprocessing=False))

        model = SimpleNamespace(embed=encode, query_embed=encode)
    return model, f"w6:{name}@{revision}", dimension


def compare(db, root, cases, loaded):
    rows, dense_ms, hybrid_ms = [], [], []
    for case in cases:
        query = case["query"]
        for _ in range(REPEATS):
            dense_ids, elapsed = timed(sr.dense, db, query, None, loaded=loaded)
            dense_ms.append(elapsed)
            (hits, note), elapsed = timed(sr.search, db, root, query, None, 10)
            hybrid_ms.append(elapsed)
        dense = sr.unique_hits(db, dense_ids, 10)
        rows.append({**case, "dense": quality([(h.path, h.start, h.end) for h in dense], case["targets"]),
                     "hybrid": quality([(h.path, h.start, h.end) for h in hits], case["targets"]),
                     "displayed": quality(snippet_spans(sr.render(db, hits, note) + "\n"), case["targets"])})
    averages = {}
    for group in ("all", "conceptual"):
        relevant = [r for r in rows if r["split"] == "heldout" and r["targets"]
                    and (group == "all" or r["category"] == group)]
        averages[group] = {"n": len(relevant), **{
            mode: {key: statistics.mean(r[mode][key] for r in relevant) for key in relevant[0][mode]}
            for mode in ("dense", "hybrid", "displayed")}}
    return {"heldout": averages, "dense_query": latency(dense_ms), "hybrid_search": latency(hybrid_ms), "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("snapshot", type=Path, help="explicit local directory named for the pinned revision")
    args = parser.parse_args()
    directory = args.snapshot.expanduser().resolve()
    sr.EMBED_MODEL = MODELS[args.model][0]
    os.environ["HF_HUB_OFFLINE"] = "1"
    cases = load_cases()
    with tempfile.TemporaryDirectory(prefix="smart-read-w6-") as folder, patch.dict(
        os.environ, {"SMART_READ_SQL_PARSER": "regex"}
    ):
        work = Path(folder).resolve()
        root = prepare_corpus(work, cases)
        sr.CACHE = work / "cache"
        with closing(sr.connect(root)) as db:
            files = sr.refresh(db, root)
            loaded, load_ms = timed(local_model, args.model, directory)
            with patch.object(sr, "embedder", return_value=loaded):
                chunks, index_ms = timed(sr.embed_pending, db)
                assert sr.semantic(db, None, None, loaded=loaded)[1:] == ("ready", chunks, chunks)
                report = compare(db, root, cases, loaded)
                edit = root / "bench-fixtures" / "storage.tf"
                edit.write_text(edit.read_text() + "\n# Incremental embedding probe\n")
                changed, refresh_ms = timed(sr.refresh, db, root)
                embedded, incremental_ms = timed(sr.embed_pending, db)
                assert changed == 1 and embedded > 0
        report["index_bytes"] = next(sr.CACHE.glob("*.db")).stat().st_size
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    name, revision, dimension = MODELS[args.model]
    weights = directory / ("onnx/model.onnx" if args.model == "jina" else "model.safetensors")
    with weights.open("rb") as stream:
        weight_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
    report.update(model=name, model_revision=revision, dimension=dimension, files=files, chunks=chunks,
                  weight_sha256=weight_sha256,
                  model_bytes=sum(p.stat().st_size for p in directory.rglob("*") if p.is_file()),
                  revision=REVISION, k=10, repeat_warm=REPEATS, sql_parser="sql-regex-v1",
                  queries_sha256=hashlib.sha256((DATA / "queries.tsv").read_bytes()).hexdigest(),
                  platform=platform.platform(), python=platform.python_version(), cpu_count=os.cpu_count(),
                  packages={p: package(p) for p in ("fastembed", "model2vec", "model2vec-rs", "numpy", "onnxruntime")},
                  local_loader_ms=load_ms, initial_embedding_ms=load_ms + index_ms,
                  incremental={"files": changed, "chunks": embedded, "refresh_ms": refresh_ms, "embedding_ms": incremental_ms},
                  peak_rss_bytes=peak)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
