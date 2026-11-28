"""W20+ joint retrieval research on the continuation development pilot only."""

import argparse
import hashlib
import json
import os
import platform
import resource
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from itertools import product, zip_longest
from pathlib import Path
from unittest.mock import patch

from benchmark import DATA, package, timed
from benchmark_continuation import baseline, evaluate, metadata_index, representations, select, shell_paths, summarize, words
from benchmark_joint_selection import RELATION, evidence_options, fusion, matched_text, pack
from benchmark_oracle import DEPTHS, W9, oracle
from benchmark_relationships import neighbors, relationship_index
from benchmark_v3 import BLINK, BUDGETS, common_output, corpora_at, engine, order, scores

WEIGHTS = dict(lex=.7, tri=.3, blink=.7, signature=.45, graph=.40)
FACTORS = ("blink", "signature", "graph")
CELLS = {"".join(str(i) for i in cell): ("lex", "tri", *(k for k, i in zip(FACTORS, cell) if i))
         for cell in product(range(2), repeat=3)}


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def round_robin(channels):
    return list(dict.fromkeys(c for group in zip_longest(*channels) for c in group if c is not None))


def rank_dense(ids, values, depth=100):
    positions = (-values).argsort(kind="stable")[:depth]
    return [ids[i] for i in positions if values[i] > 0]


def trace_targets(case, spans, lists, ranked, selected, shown):
    def at(target, result):
        return order(range(len(result)), dict(enumerate(result)), target)

    return [dict(indexed=order(spans, spans, target) is not None,
                 channels={k: order(ids, spans, target) for k, ids in lists.items()},
                 fused=order(ranked, spans, target), reordered=order(selected, spans, target),
                 ranked=at(target, shown[0]), prefix=at(target, shown[1]), display=at(target, shown[2]))
            for target in case["targets"]]


def run_case(sr, db, root, case, chunks, spans, source, dense, model, np, graph, *, followup):
    query = case["query"]
    if case.get("path"):
        raise ValueError("joint pilot requires unscoped queries; auxiliary searches do not apply path filters")
    (lex, tri, boost, base), base_ms = timed(baseline, sr, db, root, query, None)
    q = words(sr, query)
    free = len(q) >= 3 and not (sr.DEFINITION_QUERY.fullmatch(query.strip()) or query.startswith('"'))
    lists = dict(lex=lex, tri=tri)
    times = {}
    dense_scores = {}

    def semantic():
        dense_scores.update({k: dense[k] @ vector for k in ("body", "meta")})
        return rank_dense(list(chunks), np.maximum(dense_scores["body"], dense_scores["meta"]))

    vector, encode_ms = timed(lambda: model.encode([query], use_multiprocessing=False)[0])
    lists["blink"], scan_ms = timed(semantic)
    times["blink"] = encode_ms + scan_ms
    if "behavior" in dense:
        dense_scores["behavior"], times["behavior-scan"] = timed(lambda: dense["behavior"] @ vector)
    match = " OR ".join(f'signature:"{t}"' for t in sorted(q))
    signature, times["signature"] = timed(lambda: list(db.execute(
        "SELECT rowid,bm25(views) AS score FROM views WHERE views MATCH ? ORDER BY score,rowid LIMIT 100",
        (match,))) if free else [])
    lists["signature"] = [cid for cid, _ in signature]
    lists["graph"], times["graph"] = timed(lambda: list(neighbors(graph, base[:4], 1)) if free else [])
    seeds = (base[:4] + [None] * 4)[:4]
    origins = {c: list(graph.execute(
        "SELECT * FROM edges WHERE (src=? AND dst IN (?,?,?,?)) OR (dst=? AND src IN (?,?,?,?)) ORDER BY src,dst,type,path,line",
        (c, *seeds, c, *seeds)))
        for c in lists["graph"]}
    arms, budget_cache, traces = {}, {}, {}
    for cell, names in CELLS.items():
        channels = {k: lists[k][:50] for k in names}
        (ranked, fuse_ms) = timed(sr.rrf, list(channels.values()), tuple(WEIGHTS[k] for k in names), boost)
        union = round_robin([*channels.values(), boost])
        assert set(union) == set(ranked)
        ceiling = oracle([spans[c] for c in union], case, source, include_roles=True)
        for suffix in ("", "+cost"):
            selected, select_ms = timed(select, ranked, chunks, {}, "cost", set()) if free and suffix else (ranked, 0)
            arm = cell + suffix
            row = arms[arm] = evaluate(sr, db, root, case, selected, chunks, budget_cache, source=source)
            row["rank_ms"] = base_ms + fuse_ms + select_ms + sum(times.get(k, 0) for k in names)
            row["oracle"] = ceiling
            ranges = row["ranges"]
            prefix = [(p, a, min(b, a + 39)) for p, a, b in ranges]
            rendered = budget_cache[tuple(ranges)][1024]
            traces[arm] = dict(fused=ranked, reordered=selected, rendered=rendered, union=union,
                               evidence=trace_targets(case, spans, channels, ranked, selected,
                                                      (ranges, prefix, rendered)))
    coverage = {}
    for name, ids in {**lists, "boost": list(boost),
                      "union50": round_robin([*(v[:50] for v in lists.values()), boost])}.items():
        ranks = [order(ids, spans, target) for target in case["targets"]]
        coverage[name] = {n: sum(r is not None and r <= n for r in ranks) for n in (*DEPTHS, len(ids))}
    packing = {}
    wide = {}
    if followup:
        with patch.object(sr, "CANDIDATES", 100):
            (wide_lex, wide_tri), wide_ms = timed(lambda: (sr.lexical(db, query, None), sr.trigram(db, query, None)))
        packing = followups(sr, db, root, case, q, chunks, source, lists, boost, dense, dense_scores, np,
                           (wide_lex, wide_tri), wide_ms, graph, arms, traces, budget_cache, times,
                           model.tokenizer)
        wide = dict(lex=wide_lex, tri=wide_tri)
    dense_pos = {cid: i for i, cid in enumerate(chunks)}
    return dict(**case, guard=not free, arms=arms, traces=traces, channels=lists, coverage=coverage, graph=origins,
                packing=packing, wide_channels=wide,
                stage_ms=dict(base=base_ms, blink_encode=encode_ms, blink_scan=scan_ms, **times),
                boost=boost, signature_scores=dict(signature),
                blink_scores={cid: [float(dense_scores[k][dense_pos[cid]]) for k in ("body", "meta")]
                              for cid in lists["blink"]})


def followups(sr, db, root, case, q, chunks, source, lists, boost, dense, dense_scores, np, wide,
              wide_ms, graph, arms, traces, budget_cache, times, tokenizer):
    query = case["query"]
    fixed = {k: v[:50] for k, v in lists.items()}
    pools = {}
    for name in ("family-max", "conditioned"):
        pools[name], elapsed = timed(fusion, sr, fixed, boost, WEIGHTS, query, name)
        assert set(pools[name]) == set(traces["111"]["union"])
        times[name] = elapsed
    base = traces["111"]["fused"]
    head = traces["101"]["fused"][:5]
    pools["tiered"] = list(dict.fromkeys([*head, *base]))
    if lists["tri"] and sr.DEFINITION_QUERY.fullmatch(query.strip()):
        head = traces["000"]["fused"][:5]
    pools["identifier-tier"] = list(dict.fromkeys([*head, *base]))
    assert set(pools["tiered"]) == set(pools["identifier-tier"]) == set(base)
    cap = min(60, len(base))
    pools["fused-cap"] = base[:cap]
    protected = set(traces["111"]["union"][:cap])
    pools["protected-cap"] = [cid for cid in base if cid in protected]
    broad = {**lists, "lex": wide[0], "tri": wide[1]}
    for depth in (25, 100):
        pools[f"depth{depth}"], times[f"depth{depth}"] = timed(
            sr.rrf, [v[:depth] for v in broad.values()], tuple(WEIGHTS.values()), boost)
    if "behavior" in dense:
        behavior, behavior_ms = timed(rank_dense, list(chunks), dense_scores["behavior"], 50)
        pools["behavior"], elapsed = timed(sr.rrf, [*fixed.values(), behavior],
                                             (*WEIGHTS.values(), WEIGHTS["blink"]), boost)
        pools["behavior-max"], max_ms = timed(
            sr.rrf, [fixed["lex"], fixed["tri"],
                     rank_dense(list(chunks), np.maximum.reduce(list(dense_scores.values())), 50),
                     fixed["signature"], fixed["graph"]], tuple(WEIGHTS.values()), boost)
        times.update(behavior=times["behavior-scan"] + elapsed + behavior_ms,
                     **{"behavior-max": times["behavior-scan"] + max_ms})
        lists["behavior"] = behavior
    for name, pool in pools.items():
        row = arms[name] = evaluate(sr, db, root, case, pool, chunks, budget_cache, source=source)
        row["rank_ms"] = (wide_ms if name.startswith("depth") else arms["000"]["rank_ms"]) + sum(
            times[k] for k in ("blink", "signature", "graph")) + times.get(name, 0)
        row["oracle"] = oracle([chunks[c][:3] for c in pool], case, source, include_roles=True)
        traces[name] = dict(fused=pool)
    packing = {}
    for name in ("010", "101", "111", "conditioned", "tiered", "identifier-tier"):
        pool = traces[name]["fused"]
        ranges = arms[name]["ranges"]
        packing[name + ":reference"] = ref = {}
        for i, n in enumerate(BUDGETS):
            (displayed, output), render_ms = timed(matched_text, ranges, source, n * 4)
            assert displayed == budget_cache[tuple(ranges)][n]
            stages = {}
            calls = [("reread", {}), ("snapshot", {"source": source})]
            for label, kwargs in calls if i % 2 == 0 else reversed(calls):
                result, stages[label] = timed(common_output, root, ranges, n, **kwargs)
                assert result == displayed
            ref[n] = dict(scores=scores(displayed, case), spans=displayed, bytes=len(output.encode()),
                          blink_tokens=len(tokenizer.encode(output, add_special_tokens=False).ids),
                          select_ms=render_ms, renderer_ms=stages)
        graph_ids = set(pool[:20])
        edges = ({frozenset((a, b)) for a, b in graph.execute("SELECT src,dst FROM edges")
                 if a in graph_ids and b in graph_ids} if RELATION.search(query) and name != "010" else set())
        for variant, segments, connected in (("rank", False, False), ("density", True, False),
                                             ("related", True, True)):
            options, opt_ms = timed(lambda: list(evidence_options(pool, chunks, q, lambda s: words(sr, s), segments)))
            packing[name + ":" + variant] = budgets = {}
            for n in BUDGETS:
                (spans, output, ids), elapsed = timed(pack, options, source, n * 4, variant,
                                                       edges if connected else frozenset())
                budgets[n] = dict(scores=scores(spans, case), spans=spans, ids=ids, bytes=len(output.encode()),
                                  blink_tokens=len(tokenizer.encode(output, add_special_tokens=False).ids),
                                  select_ms=opt_ms + elapsed)
    return packing


def shell_scope_paths(sr, root):
    fixtures = subprocess.check_output(
        ["git", "-C", str(root), "ls-files", "-z", "--", "*.bats"], text=True).split("\0")
    return sorted((set(shell_paths(sr, root)) | set(fixtures)) - {""} - set(sr.repo_files(root)))


def shell_blocks(sr, path, text, parent, *, recover=True):
    """Augment a guarded extensionless shell source with complete local blocks."""
    def find(kind):
        result = subprocess.run(["ast-grep", "run", "--lang", "bash", "--kind", kind, "--stdin", "--json=compact"],
                                input=text, text=True, capture_output=True, timeout=5)
        if result.returncode == 1 and result.stdout.strip() == "[]":
            return []
        result.check_returncode()
        return json.loads(result.stdout)

    errors = [r["range"] for r in find("ERROR")]
    if errors and (not recover or subprocess.run(["/bin/bash", "--noprofile", "--norc", "-n"], input=text, text=True,
                                                  env={}, capture_output=True, timeout=5).returncode):
        return parent
    lines = text.splitlines()
    if len(lines) != len(text.split("\n")) - text.endswith("\n"):
        return parent
    seen = {(c.start, c.end) for c in parent}
    extra = []
    for item in find("while_statement,if_statement,for_statement"):
        start, end = item["range"]["start"]["line"] + 1, item["range"]["end"]
        end = end["line"] + bool(end["column"])
        if (1 <= start <= end <= len(lines) and 3 <= end - start + 1 <= sr.HIT_LINES and (start, end) not in seen
                and not any(start <= r["end"]["line"] + 1 and r["start"]["line"] + 1 <= end for r in errors)):
            label = lines[start - 1].strip()[:80]
            extra.extend(sr.windows(path, lines, start, end, [sr.Segment(start, end, label, "block")]))
            seen.add((start, end))
    return parent + extra


def run_repo(sr, root, cases, model, np, *, followup, shell_scope, blocks=None):
    with closing(sr.connect(root)) as db:
        added = shell_scope_paths(sr, root) if shell_scope else []
        if added:
            scoped = sorted(set(sr.repo_files(root)) | set(added))
            parents = sr.chunk_file
            scripts = {p for p in added if not Path(p).suffix}

            def chunk(path, text):
                parent = parents(path, text)
                return shell_blocks(sr, path, text, parent, recover=blocks == "recovered") \
                    if blocks and path in scripts else parent

            with patch.object(sr, "repo_files", return_value=scoped), patch.object(sr, "chunk_file", chunk):
                files, refresh_ms = timed(sr.refresh, db, root)
        else:
            files, refresh_ms = timed(sr.refresh, db, root)
        chunks = {c: (p, a, b, s, t, json.loads(parts)) for c, p, a, b, s, t, parts in db.execute(
            "SELECT id,path,start,end,symbol,text,segments FROM chunks ORDER BY id")}
        spans = {c: chunk[:3] for c, chunk in chunks.items()}
        views = list(representations(chunks))
        _, views_ms = timed(metadata_index, db, sr, views)
        indexed_paths = {chunk[0] for chunk in chunks.values()}
        paths = indexed_paths | {p for case in cases for p, *_ in case["targets"]}
        file_signatures = dict(db.execute("SELECT path,signature FROM files"))
        text, source_hashes = {}, {}
        for p in sorted(paths):
            signature = file_signatures.get(p) or sr.file_signature((root / p).stat(follow_symlinks=False))
            raw = sr.read_current(root / p, root, signature)
            if raw is None:
                raise ValueError(f"source changed during benchmark: {p}")
            text[p] = raw.decode("utf-8", "replace")
            source_hashes[p] = hashlib.sha256(raw).hexdigest()
        source = {p: raw.splitlines() for p, raw in text.items()}
        dense, dense_ms = timed(lambda: {
            k: model.encode(text, use_multiprocessing=False).astype(np.float32)
            for k, text in (("body", [c[4][:2000] for c in chunks.values()]),
                            ("meta", [sig[:2000] for _, sig, _ in views]))})
        graph, graph_ms = timed(relationship_index, chunks,
                               {p: text[p] for p in sorted(indexed_paths) if p.endswith((".py", ".sql"))},
                               dbt=(root / "dbt_project.yml").is_file())
        with closing(graph):
            behavior_ms = 0
            if followup:
                signatures = {cid: sig for cid, sig, _ in views}
                # Bounded snapshot metadata from resolved imports or dbt refs, never printed as source.
                def behavior():
                    inputs = [(s + "\n" + "\n".join(signatures[c][:300] for c in neighbors(graph, [cid], 1)))[:2000]
                              for cid, s, _ in views]
                    return model.encode(inputs, use_multiprocessing=False).astype(np.float32)

                dense["behavior"], behavior_ms = timed(behavior)
            rows = [run_case(sr, db, root, c, chunks, spans, source, dense, model, np, graph, followup=followup)
                    for c in cases]
            edges = graph.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        index_bytes = db.execute("PRAGMA page_size").fetchone()[0] * db.execute("PRAGMA page_count").fetchone()[0]
        return rows, dict(files=files, chunks=len(chunks), edges=edges, refresh_ms=refresh_ms, index_bytes=index_bytes,
                          graph_ms=graph_ms, views_ms=views_ms, dense_ms=dense_ms, behavior_ms=behavior_ms,
                          added_paths=added,
                          dense_bytes=sum(m.nbytes for m in dense.values()),
                          chunk_ids={c: [*s, chunks[c][3], chunks[c][5]] for c, s in spans.items()},
                          source_hashes=source_hashes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("--blink", type=Path, required=True)
    parser.add_argument("--followup", action="store_true")
    parser.add_argument("--shell-scope", action="store_true")
    parser.add_argument("--shell-blocks", nargs="?", const="recovered", choices=("strict", "recovered"))
    args = parser.parse_args()
    if args.blink.resolve().name != BLINK or not (args.blink / "model.safetensors").is_file():
        parser.error("requires the pinned local Blink snapshot")
    if args.shell_scope and not args.followup:
        parser.error("--shell-scope requires --followup")
    if args.shell_blocks and not args.shell_scope:
        parser.error("--shell-blocks requires --shell-scope")
    bash_parser = {cmd[0]: subprocess.check_output(cmd, text=True).splitlines()[0]
                   for cmd in (["ast-grep", "--version"], ["/bin/bash", "--version"])} if args.shell_blocks else None
    os.environ.update(HF_HUB_OFFLINE="1", SMART_READ_SQL_PARSER="regex", TOKENIZERS_PARALLELISM="false")
    import numpy as np
    from model2vec import StaticModel

    model, load_ms = timed(StaticModel.from_pretrained, str(args.blink))
    rows, indexing = [], {}
    with tempfile.TemporaryDirectory(prefix="smart-read-joint-") as tmp:
        sr, engine_sha = engine(Path(tmp), W9)
        for repo, (root, cases) in corpora_at(args.corpus, "dev", continuation=True):
            result, indexing[repo] = run_repo(sr, root, cases, model, np,
                                              followup=args.followup, shell_scope=args.shell_scope, blocks=args.shell_blocks)
            rows.extend(result)
    summary = {arm: summarize(rows, arm) for arm in rows[0]["arms"]}
    print(json.dumps(dict(engine=W9, engine_sha256=engine_sha, weights=WEIGHTS, cells=CELLS, rrf_k=sr.RRF_K,
                          host=platform.platform(), python=sys.version, sqlite=sqlite3.sqlite_version, bash_parser=bash_parser,
                          packages={p: package(p) for p in ("model2vec", "numpy", "tokenizers")},
                          peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                          (1 if sys.platform == "darwin" else 1024), load_ms=load_ms,
                          asset={p.name: file_hash(p) for p in sorted(args.blink.iterdir()) if p.is_file()},
                          manifest={p: file_hash(DATA / "v3" / p)
                                    for p in ("repos.json", "qrels.jsonl", "continuation-dev.jsonl")},
                          summary=summary, indexing=indexing, rows=rows)))


if __name__ == "__main__":
    main()
