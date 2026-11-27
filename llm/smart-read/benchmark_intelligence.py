"""Replay verified development candidate unions for smart-read W30–W39."""

import argparse
import hashlib
import json
import os
import platform
import random
import resource
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import closing
from functools import partial
from pathlib import Path
from statistics import mean

from benchmark import DATA, HERE, latency, package, timed
from benchmark_continuation import evaluate, summarize
from benchmark_evidence import alternatives, options, render_set, select_set, syntax_boundaries
from benchmark_joint import WEIGHTS, file_hash
from benchmark_joint_report import cluster_interval, first_loss, load, pareto
from benchmark_joint_selection import matched_text, pack
from benchmark_oracle import W9, mask, oracle
from benchmark_relevance import features, fusion, ordered, overlap, prepare, rank_scores, tokens
from benchmark_v3 import BUDGETS, V2, budget_spans, corpora_at, engine, order, scores

CONTROLS = {"blink-dual": "100", "blink-graph": "101", "identifier-tier": "identifier-tier"}
VARIANTS = ("flat", "family-rrf", "family-max", "saturated", "percentile", "conditional")
DEPTHS = (20, 50, 100)
REVIEW_SEED = "w30-w37-order-v1"


def inputs(raw, cases, manifest, sha):
    if raw["engine_sha256"] != sha or raw["manifest"] != {
        p: file_hash(DATA / "v3" / p) for p in ("repos.json", "qrels.jsonl", "continuation-dev.jsonl")
    }:
        raise ValueError("control trace engine or development manifest mismatch")
    rows = {r["id"]: r for r in raw["rows"]}
    if len(raw["rows"]) != len(cases) or rows.keys() != cases.keys() or set(raw["indexing"]) != set(manifest):
        raise ValueError("expected only the pinned continuation development pilot")
    if any(any(rows[cid].get(k) != v for k, v in case.items()) for cid, case in cases.items()):
        raise ValueError("control query or evaluation labels mismatch")
    return rows


def snapshot(sr, db, root, recorded):
    chunks = {cid: (p, a, b, s, body, json.loads(parts)) for cid, p, a, b, s, body, parts in db.execute(
        "SELECT id,path,start,end,symbol,text,segments FROM chunks ORDER BY id")}
    if {str(cid): [*c[:4], c[-1]] for cid, c in chunks.items()} != recorded["chunk_ids"]:
        raise ValueError("candidate identity mismatch; regenerate the control trace")
    signatures = dict(db.execute("SELECT path,signature FROM files"))
    source = {}
    for p, expected in recorded["source_hashes"].items():
        path = (root / p)
        signature = signatures.get(p) or sr.file_signature(path.stat(follow_symlinks=False))
        raw = sr.read_current(path, root, signature)
        if raw is None or hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"snapshot changed: {p}")
        source[p] = raw.decode("utf-8", "replace").splitlines()
    return chunks, source


def ranked(sr, db, root, case, pool, chunks, source, cache, disc, ms, tokenizer):
    row = evaluate(sr, db, root, case, pool, chunks, cache, source=source)
    spans = row["ranges"]
    shown, output = matched_text(spans, source, 4096)
    assert shown == cache[tuple(spans)][1024]
    row.update(rank_ms=ms, displayed=shown, matched_bytes=len(output.encode()),
               tokens=len(tokenizer.encode(output, add_special_tokens=False).ids) if tokenizer else None,
               ids=pool, scores=disc)
    return row


def run_case(sr, db, root, case, control, chunks, source, prepared, bounds, tokenizer, neural):
    query = case["query"]
    spans = {cid: c[:3] for cid, c in chunks.items()}
    pool = control["traces"]["111"]["fused"]
    ranks = {k: {cid: i for i, cid in enumerate(control["channels"][k][:50], 1)} for k in WEIGHTS}
    boosts, blink, signature, edges = ({int(k): v for k, v in control[name].items()}
                                      for name in ("boost", "blink_scores", "signature_scores", "graph"))
    (intent, f), feature_ms = timed(features, sr, query, chunks, *prepared, pool, ranks, boosts, blink, signature, edges)
    ceiling = oracle([spans[c] for c in pool], case, source, include_roles=True)
    prefix = partial(tokens, sr)
    terms = set(prefix(query))
    case_cache = {}
    arms = {}
    base_ms = sum(control["stage_ms"][s] for s in ("base", "blink", "signature", "graph"))
    common = partial(ranked, sr, db, root, case, chunks=chunks, source=source, cache=case_cache, tokenizer=tokenizer)

    def add(name, ids, score, ms):
        assert len(ids) == len(set(ids)) and set(ids) <= set(pool)
        arms[name] = common(pool=ids, disc=score, ms=ms)
        arms[name]["first_loss"] = stage_losses(case, chunks, ids, arms[name])

    for name, old in CONTROLS.items():
        add(name, control["traces"][old]["fused"], None, control["arms"][old]["rank_ms"])
        assert [list(s) for s in arms[name]["ranges"]] == control["arms"][old]["ranges"]
    for name in VARIANTS:
        values, ms = timed(fusion, pool, ranks, boosts, sr.RRF_K, name,
                           bool(sr.DEFINITION_QUERY.fullmatch(query.strip())))
        add(name, ordered(values), values, base_ms + ms)
    assert arms["flat"]["ids"] == pool
    relevance_base = base_ms + feature_ms
    for drop in (None, "lexical", "structure", "semantic", "behavior"):
        values, ms = timed(rank_scores, f, drop)
        add("feature" if drop is None else "drop-" + drop, ordered(values), values, relevance_base + ms)
    base = arms["identifier-tier"]["ids"]
    feature = arms["feature"]["scores"]
    relation, relation_ms = timed(lambda: {cid: feature[cid] + .25 * any(":" in role for role in v["roles"])
                                           for cid, v in f.items()})
    add("intent-edge", ordered(relation), relation, arms["feature"]["rank_ms"] + relation_ms)
    for depth in DEPTHS:
        head = base[:depth]
        # Preserve the pinned engine's explicit definition/path tier.
        values, ms = timed(lambda: {c: 2 * bool(boosts.get(c)) + .5 * (
                                    feature[c] - 2 * bool(f[c]["boost"] or f[c]["exact"] or f[c]["path_match"])
                                    + f[c]["alignment"])
                                    + .5 / (1 + i / depth) for i, c in enumerate(head)})
        add(f"interaction-{depth}", ordered(values) + base[depth:], values, relevance_base + ms)
    neural_cost = None
    if neural and base:
        neural_values, neural_cost = neural(query, base[:max(DEPTHS)], chunks)
        for depth in DEPTHS:
            values = {c: 2 * bool(boosts.get(c)) + .5 * neural_values[c] +
                      .5 / (1 + i / depth) for i, c in enumerate(base[:depth])}
            add(f"jina-maxsim-{depth}", ordered(values) + base[depth:], values, None)
    pack_base = base[:20]
    protect = base[0] if base and boosts.get(base[0]) else None

    def span_options():
        return {c: alternatives(spans[c], source, bounds, terms, lambda s: set(prefix(s))) for c in pack_base}

    variants, variant_ms = timed(span_options)
    prepared_options, option_ms = timed(lambda: list(options(pack_base, spans, variants, f, source, terms,
                                                             lambda s: set(prefix(s)), protect=(protect,))))
    packing = {}
    for n in BUDGETS:
        cap = n * 4
        packing[n] = results = {}
        ref = arms["identifier-tier"]["ranges"]
        (shown, output), ms = timed(matched_text, ref, source, cap)
        results["reference"] = rendered(shown, output, case, tokenizer, ms)
        for kinds in ("prefix", "syntax"):
            x = [(c, list(dict.fromkeys(variants[c][:1] if kinds == "prefix" or c == protect else variants[c])))
                 for c in pack_base]
            (shown, output, picked), ms = timed(pack, x, source, cap, "rank")
            results[kinds] = rendered(shown, output, case, tokenizer, ms + (variant_ms if kinds == "syntax" else 0),
                                      picked)
        for name, mode, limit in (("greedy", "greedy", 20), ("beam", "beam", 20), ("coverage", "coverage", 20),
                                  ("greedy10", "greedy", 10), ("beam10", "beam", 10), ("exact10", "exact", 10)):
            existing = set(pack_base[:limit])
            choices = [o for o in prepared_options if o.cid in existing]
            selected, ms = timed(select_set, choices, cap, mode, protected=protect)
            output, render_ms = timed(render_set, selected, source, cap)
            results[name] = rendered([o.span for o in selected], output, case, tokenizer,
                                     ms + render_ms + variant_ms + option_ms, [o.cid for o in selected])
            covered = set().union(*(o.coverage for o in selected))
            results[name]["objective"] = ((sum(o.quality for o in selected) if mode != "coverage" else 0)
                                          + sum(1 if k == "role" else .5 for k, _ in covered))
        assert results["exact10"]["objective"] + 1e-9 >= max(results[k]["objective"] for k in ("greedy10", "beam10"))
    if neural and base:
        # Test a fixed production-width shortlist; do not choose depth per query.
        name = "jina-maxsim-50"
        head = arms[name]["ids"][:20]
        protected = head[0] if boosts.get(head[0]) else None

        def joint_options():
            candidates = {c: alternatives(spans[c], source, bounds, terms, lambda s: set(prefix(s))) for c in head}
            return list(options(head, spans, candidates, f, source, terms, lambda s: set(prefix(s)),
                                protect=(protected,)))

        choices, option_ms = timed(joint_options)
        for n in BUDGETS:
            selected, ms = timed(select_set, choices, n * 4, "beam", protected=protected)
            output, render_ms = timed(render_set, selected, source, n * 4)
            packing[n]["jina50-beam"] = rendered([o.span for o in selected], output, case, tokenizer,
                                                ms + render_ms + option_ms, [o.cid for o in selected])
    return dict(**case, arms=arms, oracle=ceiling, overlap=overlap(ranks), intent=intent, features=f,
                packing=packing, feature_ms=feature_ms, jina_cost_100=neural_cost, span_variants=variants)


def rendered(spans, output, case, tokenizer, ms, ids=None):
    return dict(spans=spans, scores=scores(spans, case), ids=ids, bytes=len(output.encode()), ms=ms,
                tokens=len(tokenizer.encode(output, add_special_tokens=False).ids) if tokenizer else None)


def stage_losses(case, chunks, ids, arm):
    def at(spans, target):
        return order(range(len(spans)), dict(enumerate(spans)), target)

    rank = arm["ranges"]
    prefix = [(p, a, min(b, a + 39)) for p, a, b in rank]
    return [first_loss(dict(indexed=order(chunks, chunks, t) is not None, fused=order(ids, chunks, t),
                            reordered=order(ids, chunks, t), ranked=at(rank, t), prefix=at(prefix, t),
                            display=at(arm["displayed"], t))) for t in case["targets"]]


def drift_matrix(row):
    arms, targets = row["arms"], row["targets"]
    comparisons = {k: "identifier-tier" for k in arms if k != "identifier-tier"}
    comparisons.update({"flat": "blink-dual", "blink-graph": "blink-dual", "identifier-tier": "blink-graph"})
    changes = {}
    for k, control in comparisons.items():
        base = arms[control]["ranges"][:5]
        head = arms[k]["ranges"][:5]
        if base != head:
            def evidence(ranges):
                return [dict(span=s, rank=i, legacy_contains=mask(s, targets),
                             status="legacy-target" if mask(s, targets) else "unjudged")
                        for i, s in enumerate(ranges, 1)]

            changes[k] = dict(control=control, displaced=[e for e in evidence(base) if e["span"] not in head],
                              displacing=[e for e in evidence(head) if e["span"] not in base])
    return changes


def review_items(rows, indexing, comparators):
    pool, audit = [], {}
    for row in rows:
        repo, qid = row["repo"], row["id"]
        catalog = indexing[repo]["chunk_ids"]
        found = defaultdict(set)
        for name, arm in row["arms"].items():
            for span in arm["ranges"][:10]:
                found[tuple(span)].add(name)
            for cid in arm["ids"][:5]:
                found[tuple(catalog[str(cid)][:3])].add(name + ":canonical")
        for arm in row["packing"][1024].values():
            for span in arm["spans"]:
                if span[1] <= span[2]:
                    found[tuple(span)].add("display")
        for name, other in comparators.items():
            for span in other[qid]["ranges"][:10]:
                found[tuple(span)].add(name)
        remaining = sorted({tuple(c[:3]) for c in catalog.values()} - found.keys())
        rng = random.Random(f"{REVIEW_SEED}:{qid}")
        for span in rng.sample(remaining, min(len(remaining), 3)):
            found[span].add("unpooled-sample")
        for (p, a, b), provenance in sorted(found.items()):
            item = hashlib.sha256(json.dumps([qid, p, a, b]).encode()).hexdigest()
            pool.append(dict(schema="w30-v1", item=item, query_id=qid, repo=repo, query=row["query"],
                             path=p, start=a, end=b, source_sha256=indexing[repo]["source_hashes"][p]))
            audit[item] = sorted(provenance)
    random.Random(REVIEW_SEED).shuffle(pool)
    return pool, audit


def profiles(rows):
    positive = [r for r in rows if r["targets"]]
    required = [r for r in positive if r["required"]]
    summaries = {}
    for arm in rows[0]["arms"]:
        a = [r["arms"][arm] for r in rows]
        by_repo = defaultdict(list)
        by_category = defaultdict(list)
        for r in positive:
            value = r["arms"][arm]["ranked"]["recall5"]
            by_repo[r["repo"]].append(value - r["arms"]["identifier-tier"]["ranked"]["recall5"])
            by_category[r["category"]].append(value)
        stats = summarize(rows, arm) if a[0]["rank_ms"] is not None else summarize(
            [{**r, "arms": {arm: r["arms"][arm] | {"rank_ms": 0}}} for r in rows], arm)
        summaries[arm] = stats | dict(
            latency=stats["latency"] if a[0]["rank_ms"] is not None else None,
            first_loss=Counter(loss for result in a for loss in result["first_loss"]),
            matched_bytes=mean(x["matched_bytes"] for x in a),
            matched_tokens=mean(x["tokens"] for x in a) if a[0]["tokens"] is not None else None,
            by_category={k: mean(v) for k, v in by_category.items()},
            repo_delta_vs_identifier={k: mean(v) for k, v in by_repo.items()},
            ranked_delta_descriptive_95=cluster_interval(list(by_repo.values())))
    packaging = {}
    for n in BUDGETS:
        packaging[n] = {}
        for arm in rows[0]["packing"][n]:
            a = [r["packing"][n][arm] for r in rows]
            packaging[n][arm] = dict(recall=mean(r["packing"][n][arm]["scores"]["recall5"] for r in positive),
                                     complete=sum(r["packing"][n][arm]["scores"]["required5"] for r in required),
                                     complete_ids=[r["id"] for r in required
                                                   if r["packing"][n][arm]["scores"]["required5"]],
                                     tokens=mean(x["tokens"] for x in a) if a[0]["tokens"] is not None else None,
                                     bytes=mean(x["bytes"] for x in a), latency=latency([x["ms"] for x in a]))
    return summaries, packaging, dict(
        ranked=mean(r["oracle"]["recall5"] for r in positive),
        display={n: mean(r["oracle"]["matched_recall5"][n] for r in positive) for n in BUDGETS},
        complete={n: sum(r["oracle"]["matched_complete5"][n] for r in required) for n in BUDGETS},
        complete_ids={n: [r["id"] for r in required if r["oracle"]["matched_complete5"][n]] for n in BUDGETS},
        ndcg=mean(r["oracle"]["ndcg10"] for r in positive))


def confidence(rows):
    # Descriptive only: these fixed score quantiles are not probabilities or a policy.
    result = {}
    for name in ("feature", "family-max", "interaction-50"):
        highs = [max(r["arms"][name]["scores"].values(), default=0) for r in rows]
        positive = sum(bool(r["targets"]) for r in rows)
        result[name] = []
        for frac in (0, .1, .25, .5):
            threshold = sorted(highs)[int(frac * len(highs))]
            accepted = [r for r, score in zip(rows, highs, strict=True) if score >= threshold]
            positives = [r for r in accepted if r["targets"]]
            result[name].append(dict(threshold=threshold, accepted=len(accepted), positives_withheld=positive-len(positives),
                                     accepted_without_targets=len(accepted)-len(positives),
                                     accepted_positive_legacy_miss=sum(not r["arms"][name]["ranked"]["hit5"]
                                                                       for r in positives)))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("control", type=Path)
    for key in ("v2", "w9", "semble", "rg", "output", "review"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--blink-tokenizer", type=Path)
    parser.add_argument("--jina", type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.review.exists() or args.output.resolve() == args.review.resolve():
        parser.error("choose distinct new output files")
    os.environ.update(HF_HUB_OFFLINE="1", SMART_READ_SQL_PARSER="regex", TOKENIZERS_PARALLELISM="false")
    raw = load(args.control)
    corpora = dict(corpora_at(args.corpus, "dev", continuation=True))
    cases = {case["id"]: case for _, group in corpora.values() for case in group}
    comparators, control_report = {}, {}
    tokenizer = None
    if args.blink_tokenizer:
        from tokenizers import Tokenizer

        if file_hash(args.blink_tokenizer) != raw["asset"]["tokenizer.json"]:
            parser.error("expected the control's pinned Blink tokenizer")
        tokenizer = Tokenizer.from_file(str(args.blink_tokenizer))
        tokenizer.no_truncation()
        tokenizer.no_padding()
    neural, neural_info = None, {}
    if args.jina:
        from benchmark_intelligence_neural import make_reranker

        (neural, neural_info), load_ms = timed(make_reranker, args.jina)
        neural_info["load_ms"] = load_ms
    rows, build = [], {}
    with tempfile.TemporaryDirectory(prefix="smart-read-intelligence-") as tmp:
        sr, sha = engine(Path(tmp), W9)
        raw_rows = inputs(raw, cases, corpora, sha)
        for key in ("v2", "w9", "semble", "rg"):
            data = load(getattr(args, key))
            dataset = {r["id"]: r for r in data["rows"]}
            if len(data["rows"]) != len(cases) or dataset.keys() != cases.keys() or any(
                any(dataset[cid].get(k) != v for k, v in case.items()) for cid, case in cases.items()
            ):
                raise ValueError(f"{key}: expected only the pinned development pilot")
            if key == "w9":
                if data["engine_sha256"] != sha:
                    raise ValueError("W9 comparator hash mismatch")
                dataset = {qid: row["arms"]["baseline"] for qid, row in dataset.items()}
            elif data["engine"] != V2 or data["mode"] != {"v2": "lexical", "semble": "semble", "rg": "rg-normalized"}[key]:
                raise ValueError(f"{key}: unexpected comparator identity")
            comparators[key] = dataset
            positive = [cid for cid, case in cases.items() if case["targets"]]
            display = "matched" if key == "w9" else "matched_budget"
            control_report[key] = dict(engine_sha256=data["engine_sha256"], packages=data.get("packages"),
                                       peak_rss_bytes=data["peak_rss_bytes"],
                                       ranked=mean(dataset[c]["ranked"]["recall5"] for c in positive),
                                       display=mean(dataset[c][display]["1024"]["recall5"] for c in positive),
                                       conceptual=mean(dataset[c]["ranked"]["recall5"] for c in positive
                                                       if cases[c]["category"] == "conceptual"),
                                       ndcg=mean(dataset[c]["ranked"]["ndcg10"] for c in positive),
                                       complete=sum(dataset[c][display]["1024"]["required5"] for c in positive
                                                    if cases[c]["required"]))
        for repo, (root, group) in corpora.items():
            with closing(sr.connect(root)) as db:
                files, refresh_ms = timed(sr.refresh, db, root)
                (chunks, source), snapshot_ms = timed(snapshot, sr, db, root, raw["indexing"][repo])
                (data, idf, trees), prepare_ms = timed(prepare, sr, chunks, source)
                bounds = syntax_boundaries(trees)
                rows.extend(run_case(sr, db, root, case, raw_rows[case["id"]], chunks, source, (data, idf),
                                     bounds, tokenizer, neural) for case in group)
                build[repo] = dict(files=files, chunks=len(chunks), refresh_ms=refresh_ms, snapshot_ms=snapshot_ms,
                                   prepare_ms=prepare_ms)
                if neural:
                    neural.reset()
    summaries, packing, ceiling = profiles(rows)
    pool, audit = review_items(rows, raw["indexing"], comparators)
    with args.review.open("x") as stream:
        for row in pool:
            stream.write(json.dumps(row) + "\n")
    metadata = dict(engine=W9, engine_sha256=sha, control_sha256=file_hash(args.control), manifest=raw["manifest"],
                    asset=raw["asset"], control_packages=raw["packages"], host=platform.platform(), python=sys.version,
                    packages={k: package(k) for k in ("onnxruntime", "tokenizers", "numpy")},
                    code={p.name: file_hash(p) for p in HERE.glob("benchmark_*.py") if p.name in (
                        "benchmark_intelligence.py", "benchmark_relevance.py", "benchmark_evidence.py",
                        "benchmark_intelligence_neural.py")}, jina=neural_info,
                    peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                    (1 if sys.platform == "darwin" else 1024), features="w32-v1")
    frontier = pareto({k: (v["ranked"], v["matched"][1024], v["by_category"]["conceptual"], v["ndcg"],
                           v["complete"], -v["matched_bytes"], -v["latency"]["p95_ms"])
                       for k, v in summaries.items() if v["latency"] is not None})
    with args.output.open("x") as stream:
        json.dump(dict(metadata=metadata, build=build, comparators=control_report, profiles=summaries, packing=packing,
                       oracle=ceiling, frontier=frontier, confidence=confidence(rows), rows=rows,
                       review=dict(items=len(pool), sha256=file_hash(args.review), seed=REVIEW_SEED, audit=audit),
                       displacements={r["id"]: drift_matrix(r) for r in rows}), stream)


if __name__ == "__main__":
    main()
