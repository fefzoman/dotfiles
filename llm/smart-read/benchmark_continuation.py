"""Isolated W12–W18 retrieval ablations on the W11 development pilot."""

import argparse
import hashlib
import json
import math
import os
import platform
import resource
import re
import sqlite3
import statistics
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import closing, nullcontext
from itertools import zip_longest
from pathlib import Path
from unittest.mock import patch

from benchmark import latency, timed
from benchmark_oracle import W9, mask
from benchmark_relationships import relationship_index, neighbors
from benchmark_retrieval import STOP, links
from benchmark_v3 import BLINK, BUDGETS, V2, budget_spans, common_output, corpora_at, engine, scores

ARMS = ("baseline", "clean", "signature", "docs", "metadata", "basename", "resolved", "resolved2",
        "resolved-rank", "feedback", "union", "features10", "features20", "features50", "features100",
        "diverse", "mmr", "cost", "evidence", "signature-graph", "signature-cost",
        "best-view", "dense-body", "dense-meta", "dense-doc", "dense-concat", "dense-dual",
        "hybrid-body", "hybrid-dual", "hybrid-signature", "hybrid-graph", "hybrid-cost", "scope")


def words(sr, text):
    return {w.lower() for w in sr.WORD.findall(sr.split_identifiers(text)) if len(w) > 1 and w.lower() not in STOP}


def representations(chunks):
    for cid, (path, start, end, symbol, body, parts) in chunks.items():
        names = " ".join(p["qualified"] or p["name"] or "" for p in parts)
        lines = body.split("\n")
        signatures = [lines[p["start"] - start].strip() for p in parts if start <= p["start"] <= end]
        docs = " ".join(line.strip().lstrip("#/- ") for line in body.splitlines()
                        if line.lstrip().startswith(("# ", "//", "--", "* ", '"""', "'''")))
        yield cid, f"{path}\n{symbol}\n{names}\n" + "\n".join(signatures), docs


def metadata_index(db, sr, views):
    db.execute("CREATE VIRTUAL TABLE temp.views USING fts5(signature,docs,tokenize='porter unicode61')")
    db.executemany("INSERT INTO views(rowid,signature,docs) VALUES(?,?,?)",
                   ((cid, sr.split_identifiers(sig), sr.split_identifiers(doc)) for cid, sig, doc in views))


def metadata_rank(db, query, field=""):
    if not query:
        return []
    match = " OR ".join(f'{field}:"{t}"' if field else f'"{t}"' for t in sorted(query))
    return [cid for cid, in db.execute(
        "SELECT rowid FROM views WHERE views MATCH ? ORDER BY bm25(views),rowid LIMIT 50", (match,))]


def shell_paths(sr, root):
    """A cold-snapshot discovery ablation, not a production cache policy."""
    listed = subprocess.check_output(["git", "-C", str(root), "ls-files", "-z"]).decode().split("\0")
    for path in listed:
        if not path or Path(path).suffix:
            continue
        file = root / path
        info = file.stat(follow_symlinks=False)
        if info.st_size > sr.MAX_FILE_BYTES:
            continue
        raw = sr.read_current(file, root, sr.file_signature(info))
        if raw and re.fullmatch(rb"#![^\r\n]*[/ ](?:bash|dash|sh|zsh)(?:\s+[^\r\n]*)?", raw.split(b"\n", 1)[0]):
            yield path


def dense_index(ids, chunks, views, model, np):
    body = [chunks[c][4][:2000] for c in ids]
    meta = [sig[:2000] for _, sig, _ in views]
    docs = [doc[:2000] for _, _, doc in views]
    joined = [(sig + "\n" + chunks[c][4])[:2000] for c, sig, _ in views]
    truncated = {"body": sum(len(chunks[c][4]) > 2000 for c in ids),
                 "meta": sum(len(sig) > 2000 for _, sig, _ in views),
                 "docs": sum(len(doc) > 2000 for _, _, doc in views),
                 "concat": sum(len(sig) + len(chunks[c][4]) + 1 > 2000 for c, sig, _ in views)}
    matrices = {name: model.encode(texts, use_multiprocessing=False).astype(np.float32)
                for name, texts in (("body", body), ("meta", meta), ("docs", docs), ("concat", joined))}
    return matrices, truncated


def dense_ranks(ids, matrices, query, model, np):
    q = model.encode([query], use_multiprocessing=False)[0]
    values = {k: m @ q for k, m in matrices.items()}
    values["doc"] = values["docs"]
    values["dual"] = np.maximum(values["body"], values["meta"])
    values["best-view"] = np.maximum(values["dual"], values["docs"])
    return {k: [ids[i] for i in (-v).argsort(kind="stable")[:50] if v[i] > 0] for k, v in values.items()}


def focus_rank(pool, token_sets, q, depth):
    if len(q) < 2:
        return pool
    head = pool[:depth]
    freq = Counter(w for c in head for w in token_sets[c][0] & q)
    weights = {w: 1 + math.log((1 + len(head)) / (1 + freq[w])) for w in sorted(q)}
    weight = sum(weights.values())
    priorities = []
    for i, cid in enumerate(head):
        body, meta, lines = token_sets[cid]
        cover = sum(v for w, v in weights.items() if w in body) / weight
        local = max((len(q & line) for line in lines), default=0) / len(q)
        score = 8 / (8 + i) + .75 * cover + .35 * local + .25 * len(q & meta) / len(q)
        priorities.append((-score, i, cid))
    return [cid for _, _, cid in sorted(priorities)] + pool[depth:]


def select(pool, chunks, tokens, arm, bridges, depth=10):
    if len(pool) < 2:
        return pool
    chosen, rest = [pool[0]], list(enumerate(pool[1:20], 1))
    paths = Counter([chunks[pool[0]][0]])
    cost = {}
    if arm in ("cost", "evidence"):
        for _, c in rest:
            p, _, _, _, body, _ = chunks[c]
            cost[c] = sum(len(line.encode()) + 8 for line in body.splitlines()[:40]) + len(p.encode()) + 20
    while rest and len(chosen) < depth:
        def merit(item):
            i, c = item
            relevance = 6 / (6 + i)
            if arm == "cost":
                return relevance - .00018 * cost[c]
            novelty = .24 / (1 + paths[chunks[c][0]])
            if arm == "diverse":
                return relevance + novelty
            overlap = max((len(tokens[c][0] & tokens[t][0]) / max(1, len(tokens[c][0] | tokens[t][0]))
                           for t in chosen), default=0)
            if arm == "mmr":
                return relevance - .35 * overlap
            return relevance - .00018 * cost[c] + novelty - .2 * overlap + .2 * (c in bridges)
        item = max(rest, key=merit)
        chosen.append(item[1])
        paths[chunks[item[1]][0]] += 1
        rest.remove(item)
    return list(dict.fromkeys([*chosen, *pool]))


def evaluate(sr, db, root, case, pool, chunks, budget_cache, *, source=None):
    hits = sr.unique_hits(db, pool, 10)
    spans = [(h.path, h.start, h.end) for h in hits]
    span_key = tuple(spans)
    if span_key not in budget_cache:
        budget_cache[span_key] = {n: common_output(root, spans, n, source=source) for n in BUDGETS}
    covered = 0
    for cid in pool:
        covered |= mask(chunks[cid][:3], case["targets"])
    rendered = sr.render(db, hits, "", max_tokens=1024)
    return dict(ranked=scores(spans, case), matched={n: scores(x, case) for n, x in budget_cache[span_key].items()},
                native=scores(budget_spans(rendered, sr.CAP_NOTICE), case),
                pool=len(pool), covered=covered.bit_count(), hits=len(hits),
                ranges=spans, output_bytes=len(rendered.encode()))


def run_query(sr, db, root, case, chunks, tokens, graph, old_graph, paths, dense, arms):
    query, scope = case["query"], case.get("path")
    q = words(sr, query)
    (lex, tri, boost, base), base_ms = timed(baseline, sr, db, root, query, scope)
    free = len(q) >= 3 and not (sr.DEFINITION_QUERY.fullmatch(query.strip()) or query.startswith('"') or scope)
    variants = {"baseline": base}
    ms = {}
    if free and ("union" in arms or dense):
        additions, extra, costs = channels(sr, db, q, base, tokens, graph, old_graph, paths, chunks)
    else:
        additions, extra, costs = {}, [], {}
    for name, weight in (("clean", .55), ("signature", .45), ("docs", .45), ("metadata", .50),
                         ("feedback", .40), ("basename", .40), ("resolved", .40), ("resolved2", .40),
                         ("resolved-rank", .75), ("union", .60)):
        addition = additions.get(name, [])
        variants[name], ms[name] = timed(sr.rrf, [lex, tri, addition], (.7, .3, weight), boost)
        ms[name] += costs.get(name, 0)
    variants["signature-graph"], ms["signature-graph"] = timed(
        sr.rrf, [lex, tri, additions.get("signature", []), additions.get("resolved", [])],
        (.7, .3, .45, .40), boost)
    ms["signature-graph"] += costs.get("signature", 0) + costs.get("resolved", 0)
    variants["signature-cost"], ms["signature-cost"] = timed(
        select, variants["signature"], chunks, tokens, "cost", set()) if free else (base, 0)
    ms["signature-cost"] += ms["signature"]
    variants["scope"] = base
    for name in arms:
        if name.startswith("features"):
            variants[name], ms[name] = timed(focus_rank, base, tokens, q if free else set(), int(name[8:]))
        if name in ("diverse", "mmr", "cost", "evidence"):
            source = variants["union"] if name == "evidence" else base
            variants[name], ms[name] = timed(select, source, chunks, tokens, name,
                                              set(additions.get("resolved", ()))) if free else (source, 0)
            if name == "evidence":
                ms[name] += ms["union"]
    dense_ms = 0
    if dense:
        ranks, dense_ms = timed(dense, query)
        for name in arms:
            if name.startswith("dense-") or name == "best-view":
                variants[name] = ranks[name.removeprefix("dense-")]
            elif name.startswith("hybrid"):
                views = ranks["body" if name == "hybrid-body" else "dual"]
                extra_channels = {"hybrid-signature": ("signature",), "hybrid-graph": ("signature", "resolved"),
                                  "hybrid-cost": ("signature", "resolved")}.get(name, ())
                variants[name], ms[name] = timed(sr.rrf, [lex, tri, views, *[additions.get(c, []) for c in extra_channels]],
                                                 (.7, .3, .7, .45, .40), boost)
                ms[name] += sum(costs.get(c, 0) for c in extra_channels)
                if name == "hybrid-cost" and free:
                    variants[name], selection_ms = timed(select, variants[name], chunks, tokens, "cost", set())
                    ms[name] += selection_ms
    out, cache = {}, {}
    for name in arms:
        pool = variants[name]
        row, eval_ms = timed(evaluate, sr, db, root, case, pool, chunks, cache)
        row["rank_ms"] = (0 if name.startswith("dense-") or name == "best-view" else base_ms) + ms.get(name, 0)
        if name.startswith(("dense-", "hybrid-")) or name == "best-view":
            row["rank_ms"] += dense_ms
        row["evaluation_ms"] = eval_ms
        out[name] = row
    top = base[0] if base else None
    strength = len(q & (tokens[top][0] | tokens[top][1])) / max(1, len(q)) if top else 0
    return {**case, "arms": out, "confidence_features": {"coverage": strength, "guarded": not free,
            "agreement": bool(top in lex[:5] and top in tri[:5])}, "feedback_terms": extra}


def channels(sr, db, q, base, tokens, graph, old_graph, paths, chunks):
    def lexical(q):
        return sr.fts(db, "lex", "bm25(lex, 5.0, 2.0, 1.0)", q, None)

    def feedback():
        frequency = Counter(w for cid in base[:4] if len(tokens[cid][0] & q) >= 2 for w in tokens[cid][1] - q)
        extra = [w for w, count in sorted(frequency.items(), key=lambda item: (-item[1], item[0])) if count >= 2][:5]
        return (lexical(q | set(extra)) if extra else []), extra

    def basename():
        seeds = {chunks[cid][0] for cid in base[:4]}
        others = sorted(set().union(*(old_graph.get(p, ()) for p in seeds)) - seeds)
        return [cid for path in others[:8] for cid in paths[path][:3]]

    adds, ms = {}, {}
    adds["clean"], ms["clean"] = timed(lexical, q)
    for name, field in (("signature", "signature"), ("docs", "docs"), ("metadata", "")):
        adds[name], ms[name] = timed(metadata_rank, db, q, field)
    (adds["feedback"], extra), ms["feedback"] = timed(feedback)
    adds["basename"], ms["basename"] = timed(basename)
    adds["resolved"], ms["resolved"] = timed(lambda: list(neighbors(graph, base[:4], 1)))
    adds["resolved-rank"], ms["resolved-rank"] = adds["resolved"], ms["resolved"]
    adds["resolved2"], ms["resolved2"] = timed(lambda: list(neighbors(graph, base[:4], 2)))
    used = ("clean", "metadata", "feedback", "resolved")
    adds["union"], ms["union"] = timed(lambda: list(dict.fromkeys(
        c for group in zip_longest(*(adds[name] for name in used)) for c in group if c is not None)))
    ms["union"] += sum(ms[name] for name in used)
    return adds, extra, ms


def baseline(sr, db, root, query, scope):
    lex, tri = sr.lexical(db, query, scope), sr.trigram(db, query, scope)
    boost = sr.lexical_boosts(db, query.removeprefix(f"{root}/"), scope, [lex, tri])
    return lex, tri, boost, sr.rrf([lex, tri], boosts=boost)


def summarize(rows, arm):
    pos = [r["arms"][arm] for r in rows if r["targets"]]
    required = [r["arms"][arm] for r in rows if r["required"]]
    return dict(n=len(rows), positives=len(pos), targets=sum(len(r["targets"]) for r in rows),
                candidate=sum(a["covered"] for a in pos), ranked=statistics.mean(a["ranked"]["recall5"] for a in pos),
                matched={n: statistics.mean(a["matched"][n]["recall5"] for a in pos) for n in BUDGETS},
                native=statistics.mean(a["native"]["recall5"] for a in pos),
                ndcg=statistics.mean(a["ranked"]["ndcg10"] for a in pos),
                complete=sum(a["matched"][1024]["required5"] for a in required), required=len(required),
                negatives_with_hits=sum(bool(r["arms"][arm]["hits"]) for r in rows if not r["targets"]),
                output_bytes_mean=statistics.mean(r["arms"][arm]["output_bytes"] for r in rows),
                latency=latency([r["arms"][arm]["rank_ms"] for r in rows]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("--engine", default=W9, choices=(W9, V2))
    parser.add_argument("--blink", type=Path)
    parser.add_argument("--arm", choices=("lexical", "dense", "scope"), default="lexical")
    args = parser.parse_args()
    os.environ.update(HF_HUB_OFFLINE="1", SMART_READ_SQL_PARSER="regex", TOKENIZERS_PARALLELISM="false")
    model = None
    asset = {}
    if args.arm == "dense":
        if not args.blink or args.blink.resolve().name != BLINK or not (args.blink / "model.safetensors").is_file():
            parser.error("dense arms require the pinned local Blink snapshot")
        import numpy as np
        from model2vec import StaticModel

        model, elapsed = timed(StaticModel.from_pretrained, str(args.blink))
        asset = dict(revision=BLINK, weight_sha256=hashlib.sha256((args.blink / "model.safetensors").read_bytes()).hexdigest(),
                     tokenizer_sha256=hashlib.sha256((args.blink / "tokenizer.json").read_bytes()).hexdigest(), load_ms=elapsed)
    arms = [a for a in ARMS if a not in ("scope", "best-view") and "dense" not in a and "hybrid" not in a]
    if args.arm == "dense":
        arms = ["baseline", *[a for a in ARMS if "dense" in a or "hybrid" in a or a == "best-view"]]
    if args.arm == "scope":
        arms = ["scope"]
    rows, indexing = [], {}
    with tempfile.TemporaryDirectory(prefix="smart-read-continuation-") as tmp:
        sr, engine_sha = engine(Path(tmp), args.engine)
        for repo, (root, cases) in corpora_at(args.corpus, "dev", continuation=True):
            default_paths = sr.repo_files(root)
            added = list(shell_paths(sr, root)) if args.arm == "scope" else []
            with closing(sr.connect(root)) as db:
                with patch.object(sr, "repo_files", return_value=sorted(set(default_paths + added))) if added else nullcontext():
                    files, refresh_ms = timed(sr.refresh, db, root)
                chunks = {c: (p, a, b, s, t, json.loads(parts)) for c, p, a, b, s, t, parts in db.execute(
                    "SELECT id,path,start,end,symbol,text,segments FROM chunks ORDER BY id")}
                views, view_ms = timed(lambda: list(representations(chunks)))
                _, metadata_ms = timed(metadata_index, db, sr, views)
                source = {p: (root / p).read_text(errors="replace") for p in {c[0] for c in chunks.values()}
                          if p.endswith((".py", ".sql"))}
                graph, graph_ms = timed(relationship_index, chunks, source, dbt=(root / "dbt_project.yml").is_file())
                old, old_ms = timed(links, root, chunks)
                tokens, token_ms = timed(lambda: {
                    c: (words(sr, body), words(sr, sig), [words(sr, line) for line in body.splitlines()])
                    for c, sig, _ in views for body in [chunks[c][4]]})
                paths = defaultdict(list)
                for cid, (path, *_) in chunks.items():
                    paths[path].append(cid)
                dense = None
                sizes = {}
                if model:
                    ids = list(chunks)
                    (matrices, truncation), dense_index_ms = timed(dense_index, ids, chunks, views, model, np)
                    dense = lambda query: dense_ranks(ids, matrices, query, model, np)
                    sizes.update(dense_index_ms=dense_index_ms, dense_storage_bytes={k: m.nbytes for k, m in matrices.items()},
                                 dimension=matrices["body"].shape[1], truncation_2000_chars=truncation)
                try:
                    rows.extend(run_query(sr, db, root, case, chunks, tokens, graph, old, paths, dense, arms)
                                for case in cases)
                    indexing[repo] = dict(files=files, refresh_ms=refresh_ms, chunks=len(chunks), extra_shell_paths=added,
                                          main_bytes=db.execute("PRAGMA main.page_count").fetchone()[0] *
                                          db.execute("PRAGMA main.page_size").fetchone()[0],
                                          views_ms=view_ms + metadata_ms, views_bytes=(
                                              db.execute("PRAGMA temp.page_count").fetchone()[0] *
                                              db.execute("PRAGMA temp.page_size").fetchone()[0]),
                                          graph_ms=graph_ms, token_prep_ms=token_ms, basename_graph_ms=old_ms, graph_edges=graph.execute(
                                              "SELECT count(*) FROM edges").fetchone()[0], graph_bytes=(
                                              graph.execute("PRAGMA page_count").fetchone()[0] *
                                              graph.execute("PRAGMA page_size").fetchone()[0]), **sizes)
                finally:
                    graph.close()
    summary = {a: summarize(rows, a) for a in arms}
    slices = {category: {a: summarize([r for r in rows if r["category"] == category], a) for a in arms}
              for category in ("conceptual", "multi_file", "exact")}
    print(json.dumps(dict(engine=args.engine, engine_sha256=engine_sha, asset=asset, indexing=indexing,
                          host=platform.platform(), python=sys.version, sqlite=sqlite3.sqlite_version,
                          peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                          (1 if sys.platform == "darwin" else 1024), summary=summary, slices=slices, rows=rows), indent=2))


if __name__ == "__main__":
    main()
