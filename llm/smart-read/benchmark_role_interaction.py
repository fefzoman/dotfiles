"""Development-only matched-pool MaxSim efficiency and depth replay."""

import argparse
import json
import math
import os
import platform
import resource
import sys
import tempfile
from collections import OrderedDict
from contextlib import closing
from pathlib import Path
from statistics import mean
from time import perf_counter

from benchmark import DATA, latency, package, timed
from benchmark_intelligence import inputs, snapshot, stage_losses
from benchmark_intelligence_neural import BATCH, LENGTH, REVISION
from benchmark_joint import file_hash
from benchmark_joint_report import load
from benchmark_joint_selection import matched_text
from benchmark_neural import ort_model, unit
from benchmark_oracle import W9
from benchmark_v3 import BUDGETS, budget_spans, corpora_at, engine, scores

ARMS = ("fp32", "lazy50", "disk32", "fp16", "int8", "prune", "dim256", "batch", "lru")
DEPTHS = (10, 20, 30, 50, 100)
LRU_BYTES = 16 * 1024 * 1024


def encode(infer, texts):
    import numpy as np

    vectors, tokens = infer(texts)
    for vector, item, text in zip(vectors, tokens, texts, strict=True):
        keep = np.asarray(item.attention_mask, bool) & ~np.asarray(item.special_tokens_mask, bool)
        content = [any(c.isalnum() or c == "_" for c in text[a:b]) for a, b in item.offsets]
        yield unit(vector[keep]), np.asarray(content, bool)[keep]


def passage(infer, ids, chunks):
    for i in range(0, len(ids), BATCH):
        batch = ids[i:i + BATCH]
        texts = ["\n".join((chunks[c][0], chunks[c][3], chunks[c][4]))[:2000] for c in batch]
        yield from zip(batch, encode(infer, texts), strict=True)


def int8(vector):
    import numpy as np

    scale = (np.max(np.abs(vector), axis=1, keepdims=True) / 127).astype(np.float32)
    safe = np.where(scale > 0, scale, 1)
    return np.rint(vector / safe).astype(np.int8), scale


def maxsim(query, vectors, *, batched=False):
    import numpy as np

    if not len(query):
        return dict.fromkeys(vectors, 0.)
    if not batched:
        return {cid: float((query @ v.T).max(axis=1).mean()) if len(v) else 0. for cid, v in vectors.items()}
    result = dict.fromkeys(vectors, 0.)
    nonempty = {cid: v for cid, v in vectors.items() if len(v)}
    if nonempty:
        offsets = np.cumsum([0, *(len(v) for v in nonempty.values())])
        sim = query @ np.concatenate(tuple(nonempty.values())).T
        result.update(zip(nonempty, map(float, np.maximum.reduceat(sim, offsets[:-1], axis=1).mean(axis=0)),
                          strict=True))
    return result


def decide_depth(sr, query, base, control, chunks):
    """Use source-independent channel agreement; leave ambiguous names unlocked."""
    boost = {int(c): v for c, v in control["boost"].items()}
    head = base[0]
    definition = sr.DEFINITION_QUERY.fullmatch(query.strip())
    lex = control["channels"]["lex"]
    tri = control["channels"]["tri"]
    agree = bool(lex and tri and lex[0] == tri[0] == head)
    lock = head if len(boost) == 1 and head in boost else None
    if lock is None and definition and not boost and agree and len(definition[1]) >= 4:
        name = definition[1].casefold()
        matches = {c for c in base if name in chunks[c][3].casefold()}
        if matches == {head}:
            lock = head
    if definition:
        return (10 if lock is not None else 20), lock
    blink = control["channels"]["blink"]
    return (30 if agree and head in blink[:5] else 50), lock


def rerank(base, values, depth, boost, lock=None):
    result = {c: 2 * bool(boost.get(str(c))) + .5 * values[c] + .5 / (1 + i / depth)
              for i, c in enumerate(base[:depth])}
    head = sorted(result, key=lambda c: (c != lock, -result[c], c))
    return head + base[depth:], result


def vector_bytes(value):
    return sum(v.nbytes for v in value) if isinstance(value, tuple) else value.nbytes


def materialize(name, work, memory, values, metrics):
    import numpy as np

    for cid, (v, mask) in values:
        if name == "disk32":
            path = work / f"{cid}.npy"
            _, ms = timed(np.save, path, v, allow_pickle=False)
            metrics["write_ms"] += ms
            metrics["bytes"] += path.stat().st_size
            memory[cid] = path
        else:
            value, ms = timed(lambda: (v.astype("float16") if name == "fp16" else int8(v) if name == "int8"
                                       else v[mask] if name == "prune" else unit(v[:, :256]) if name == "dim256"
                                       else v))
            memory[cid] = value
            metrics["conversion_ms"] += ms
            metrics["bytes"] += vector_bytes(value)


def fetch_lru(cache, used, infer, ids, chunks, cap):
    result = {c: cache[c] for c in ids if c in cache}
    for c in result:
        cache.move_to_end(c)
    missing = [c for c in ids if c not in result]
    evicted = 0
    for c, (v, _) in passage(infer, missing, chunks):
        result[c] = v
        if v.nbytes <= cap:
            while used + v.nbytes > cap:
                used -= cache.popitem(last=False)[1].nbytes
                evicted += 1
            cache[c] = v
            used += v.nbytes
    return {c: result[c] for c in ids}, used, len(missing), evicted


def evaluate(sr, db, case, ids, ranks, chunks, source, tokenizer):
    hits, dedup = timed(sr.unique_hits, db, ids, 10)
    ranges = [(h.path, h.start, h.end) for h in hits]
    native, native_ms = timed(sr.render, db, hits, "", max_tokens=1024)
    matches, render_ms = {}, {}
    for budget in BUDGETS:
        (displayed, output), render_ms[budget] = timed(matched_text, ranges, source, budget * 4)
        matches[budget] = dict(spans=displayed, quality=scores(displayed, case), bytes=len(output.encode()),
                               tokens=len(tokenizer.encode(output, add_special_tokens=False).ids))
    row = dict(ids=ids, scores=ranks, ranges=ranges, displayed=matches[1024]["spans"],
               ranked=scores(ranges, case), native=scores(budget_spans(native, sr.CAP_NOTICE), case),
               matched=matches, render_ms=render_ms, native_render_ms=native_ms, dedup_ms=dedup)
    return row | dict(first_loss=stage_losses(case, chunks, ids, row))


def summarize(rows):
    positive = [r for r in rows if r["targets"]]
    return dict(ranked=mean(r["ranked"]["recall5"] for r in positive), ndcg=mean(r["ranked"]["ndcg10"] for r in positive),
                native=mean(r["native"]["recall5"] for r in positive),
                first_loss={k: sum(r["first_loss"].count(k) for r in rows)
                            for k in sorted({k for r in rows for k in r["first_loss"]})},
                matched={n: dict(recall=mean(r["matched"][n]["quality"]["recall5"] for r in positive),
                                 complete=sum(r["matched"][n]["quality"].get("required5", 0) for r in positive),
                                 bytes=mean(r["matched"][n]["bytes"] for r in rows),
                                 tokens=mean(r["matched"][n]["tokens"] for r in rows)) for n in BUDGETS},
                by_category={k: mean(r["ranked"]["recall5"] for r in positive if r["category"] == k)
                             for k in sorted({r["category"] for r in positive})})


def run_repo(arms, infer, sr, db, root, cases, controls, recorded, work, tokenizer):
    chunks, source = snapshot(sr, db, root, recorded)
    eager_arms = set(arms) - {"fp32", "lazy50", "lru"}
    distinct = list(dict.fromkeys(c for case in cases for c in
                                   controls[case["id"]]["traces"]["identifier-tier"]["fused"][:50]))
    rows = {name: [] for name in arms}
    build = {}
    shared = len(eager_arms) > 1
    eager_vectors, encode_ms = timed(lambda: dict(passage(infer, distinct, chunks))) if shared else ({}, 0.)
    for name in arms:
        eager = name in eager_arms
        memory, cache, used = {}, OrderedDict(), 0
        metrics = dict(passage_ms=0., conversion_ms=0., write_ms=0., bytes=0, max_retained_bytes=0)
        if eager and shared:
            metrics["passage_ms"] = encode_ms
            materialize(name, work, memory, eager_vectors.items(), metrics)
        elif eager:
            for i in range(0, len(distinct), BATCH):
                values, ms = timed(lambda: list(passage(infer, distinct[i:i + BATCH], chunks)))
                metrics["passage_ms"] += ms
                materialize(name, work, memory, values, metrics)
        for case in cases:
            control = controls[case["id"]]
            base = control["traces"]["identifier-tier"]["fused"]
            if not base:
                raise ValueError("unexpected empty historical candidate pool")
            depth, lock = decide_depth(sr, case["query"], base, control, chunks)
            ids = base[:100 if name == "fp32" else 50]
            (q, _), q_ms = timed(lambda: next(encode(infer, [case["query"]])))
            hits = len(ids)
            evictions = 0
            passage_ms = load_ms = 0.
            if not eager:
                (vs, used, misses, evictions), passage_ms = timed(
                    fetch_lru, cache, used, infer, ids, chunks, LRU_BYTES if name == "lru" else sys.maxsize)
                hits -= misses
            else:
                def load_vectors():
                    if name == "disk32":
                        import numpy as np

                        return {c: np.load(memory[c], allow_pickle=False) for c in ids}
                    if name == "int8":
                        return {c: memory[c][0] * memory[c][1] for c in ids}
                    if name == "fp16":
                        return {c: memory[c].astype("float32") for c in ids}
                    return {c: memory[c] for c in ids}

                vs, load_ms = timed(load_vectors)
            if name == "dim256":
                q = unit(q[:, :256])
            values, sim_ms = timed(maxsim, q, vs, batched=name == "batch")
            (repeat, repeat_ms) = timed(maxsim, q, vs, batched=name == "batch")
            if values != repeat:
                raise ValueError("nonrepeatable similarity")
            stages = dict(query_encode_ms=q_ms, passage_or_lookup_ms=passage_ms, vector_load_decode_ms=load_ms,
                          maxsim_ms=sim_ms, repeat_maxsim_ms=repeat_ms, hits=hits, evictions=evictions,
                          retained_bytes=used)
            metrics["max_retained_bytes"] = max(metrics["max_retained_bytes"], used)
            profiles = {}
            configs = [(str(d), d, None) for d in DEPTHS] + [("adaptive", depth, lock), ("protected50", 50, lock)] \
                if name == "fp32" else [("50", 50, None)]
            for label, d, protected in configs:
                if name == "fp32":
                    _, stage = timed(maxsim, q, {c: vs[c] for c in base[:d]})
                    stages[f"maxsim_{label}_ms"] = stage
                (rank, rank_scores), rank_ms = timed(rerank, base, values, d, control["boost"], protected)
                profiles[label] = evaluate(sr, db, case, rank, rank_scores, chunks, source, tokenizer) | dict(
                    rank_ms=rank_ms, depth=min(d, len(base)), protected=protected)
            rows[name].append(dict(id=case["id"], repo=case["repo"], category=case["category"], targets=case["targets"],
                                   values=values, profiles=profiles, stages=stages))
        build[name] = metrics
        if name == "disk32":
            for path in memory.values():
                path.unlink()
    return rows, build


def main():
    started = perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus", "control", "jina", "blink_tokenizer", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--arms", nargs="+", default=ARMS, choices=ARMS)
    args = parser.parse_args()
    if args.output.exists() or len(set(args.arms)) != len(args.arms):
        parser.error("use a new output path and distinct arms")
    os.environ.update(HF_HUB_OFFLINE="1", TOKENIZERS_PARALLELISM="false", SMART_READ_SQL_PARSER="regex")
    historical = load(DATA / "v3/relevance-intelligence-results.json")
    raw = load(args.control)
    if file_hash(args.control) != historical["metadata"]["control_sha256"] or args.jina.name != REVISION:
        parser.error("expected pinned W39 control and Jina revision")
    model = args.jina / "onnx/model.onnx"
    assets, verification_ms = timed(lambda: {p.name: file_hash(p) for p in (model, args.jina / "tokenizer.json")})
    if assets != historical["metadata"]["jina"]["asset_sha256"] or file_hash(args.blink_tokenizer) != raw["asset"]["tokenizer.json"]:
        parser.error("asset digest mismatch")
    from tokenizers import Tokenizer

    tokenizer = Tokenizer.from_file(str(args.blink_tokenizer))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    infer, model_ms = timed(ort_model, model, 1, LENGTH)
    corpora = dict(corpora_at(args.corpus, "dev", continuation=True))
    rows = {name: [] for name in args.arms}
    build = {}
    with tempfile.TemporaryDirectory(prefix="smart-read-w42-") as tmp:
        work = Path(tmp)
        sr, sha = engine(work, W9)
        controls = inputs(raw, {c["id"]: c for _, cases in corpora.values() for c in cases}, corpora, sha)
        for repo, (root, cases) in corpora.items():
            with closing(sr.connect(root)) as db:
                _, refresh_ms = timed(sr.refresh, db, root)
                group, stats = run_repo(args.arms, infer, sr, db, root, cases, controls, raw["indexing"][repo],
                                        work, tokenizer)
            build[repo] = dict(refresh_ms=refresh_ms, vectors=stats)
            for name in rows:
                rows[name].extend(group[name])
    reports = {}
    for name, group in rows.items():
        def tail(series):
            return latency(series) | {"p99_ms": sorted(series)[math.ceil(.99 * len(series)) - 1]}

        reports[name] = dict(
            profiles={label: summarize([r | r["profiles"][label] for r in group]) for label in group[0]["profiles"]},
            stages={key: tail([r["stages"][key] for r in group]) for key in group[0]["stages"] if key.endswith("_ms")},
            hits=sum(r["stages"]["hits"] for r in group), evictions=sum(r["stages"]["evictions"] for r in group))
    with args.output.open("x") as stream:
        json.dump(dict(arms=reports, build=build, rows=rows, model_init_ms=model_ms, verification_ms=verification_ms,
                       script_ms=(perf_counter()-started)*1000,
                       assets=assets, engine_sha256=sha, control_sha256=file_hash(args.control),
                       host=platform.platform(), python=sys.version,
                       packages={k: package(k) for k in ("onnxruntime", "tokenizers", "numpy")},
                       peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                       (1 if sys.platform == "darwin" else 1024)), stream)


if __name__ == "__main__":
    main()
