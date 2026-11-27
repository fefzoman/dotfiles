"""Isolated v3 search experiments. Only the legacy and development sets are used."""

import argparse
import ast
import json
import os
import re
import statistics
import tempfile
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

from benchmark import latency, load_cases, prepare_corpus, timed
from benchmark_v3 import BUDGETS, V2, budget_spans, corpora_at, order, scores
from benchmark_v3 import engine as load_engine

IDENT = re.compile(r"[\w]+(?:[./:-][\w]+)*", re.UNICODE)
NAME = re.compile(r"(?:[\w./:$-]+)", re.UNICODE)
STOP = frozenset("a an and are as can does find for from how in is it of on or that the to use what when where which who with".split())
ARMS = ("v2", "depth20", "depth100", "depth200", "identifier", "specific", "phrase", "rule", "rule-coverage",
        "abstain", "graph", "chunks30", "chunks120", "sql-cte", "focused", "focused24", "diverse",
        "fts-rank", "fts-filterless")


def terms(text):
    return {word.casefold() for word in IDENT.findall(re.sub(r"(?<=[a-z0-9])(?=[A-Z])|_", " ", text))
            if len(word) > 1 and word.casefold() not in STOP}


def identifier_score(query, candidate):
    token = query.casefold().strip()
    if not NAME.fullmatch(token) or not any(c.isalnum() for c in token):
        return 0
    target = candidate.casefold()
    base = target.rsplit("/", 1)[-1]
    if token in (target, base):
        return 4
    if target.startswith(token) or base.startswith(token):
        return 3
    if len(token) >= 3:
        if target.endswith(token):
            return 2
        if token in target:
            return 1
    return 0


def prepare(db, sr, root):
    sr.refresh(db, root)
    chunks = {cid: (p, a, b, sym, text, json.loads(parts or "[]")) for cid, p, a, b, sym, text, parts in db.execute(
        "SELECT id,path,start,end,symbol,text,segments FROM chunks")}
    names = defaultdict(set)
    for cid, (path, start, end, _, _, parts) in chunks.items():
        names[path].add(cid)
        for part in parts:
            if start <= part["start"] <= end:
                for key in ("name", "qualified"):
                    if part[key]:
                        names[part[key]].add(cid)
    return chunks, names


def links(root, chunks):
    """Resolve only unique indexed module/model paths; references are syntactic."""
    modules, edges = defaultdict(set), defaultdict(set)
    for p, *_ in chunks.values():
        path = Path(p)
        if path.suffix in (".py", ".sql"):
            modules[path.stem].add(p)
    for options in modules.values():
        for path in sorted(options):
            text = (root / path).read_text(encoding="utf-8", errors="replace")
            if path.endswith(".sql"):
                imports = set(re.findall(r"""\bref\(\s*['"]([\w]+)['"]""", text))
            else:
                try:
                    tree = ast.parse(text)
                except (SyntaxError, ValueError):
                    continue
                imports = {n.module.rsplit(".", 1)[-1] for n in ast.walk(tree)
                           if isinstance(n, ast.ImportFrom) and n.module}
            for name in imports:
                if len(modules.get(name, ())) == 1:
                    dest, = modules[name]
                    if path != dest and Path(path).suffix == Path(dest).suffix:
                        edges[path].add(dest)
                        edges[dest].add(path)
    return edges


def rank(sr, db, query, chunks, names, graph, arm):
    sr.CANDIDATES = int(arm[5:]) if arm.startswith("depth") else 50
    lex, tri = sr.lexical(db, query, None), sr.trigram(db, query, None)
    boost = sr.lexical_boosts(db, query, None, [lex, tri])
    ranked = sr.rrf([lex, tri], boosts=boost)
    qterms = terms(query)
    if arm in ("identifier", "specific"):
        priority = {}
        for label, ids in names.items():
            if strength := identifier_score(query, label):
                value = (strength, -len(label.rsplit("/", 1)[-1]) if arm == "specific" else 0)
                for cid in ids:
                    priority[cid] = max(priority.get(cid, (0, 0)), value)
        positions = {cid: i for i, cid in enumerate(ranked)}
        strong = sorted(priority, key=lambda cid: (-priority[cid][0], -priority[cid][1],
                                                   positions.get(cid, len(ranked)), cid))[:50]
        ranked = strong + [cid for cid in ranked if cid not in strong]
    elif arm in ("phrase", "rule", "rule-coverage", "abstain", "graph") and len(qterms) > 1:
        count = Counter()
        matches = {}
        if arm == "graph":
            paths = {chunks[c][0] for c in ranked[:4]}
            neighbors = sorted({p for path in paths for p in graph.get(path, ())} - paths)[:8]
            expanded = [c for p in neighbors for c in sorted(names[p])[:3]]
        else:
            expanded = []
        for cid in dict.fromkeys([*ranked, *expanded]):
            p, _, _, symbol, body, _ = chunks[cid]
            item = (terms(symbol), terms(p), terms(body))
            matches[cid] = item
            count.update(item[2] & qterms)
        idx = {cid: i for i, cid in enumerate(ranked)}
        weights = {word: 1 / (1 + count[word])**0.5 for word in qterms}
        phrase = re.sub(r"\s+", " ", query.casefold().strip().strip('"'))

        def relevance(cid):
            sym, path, body = matches[cid]
            literal = phrase in chunks[cid][4].casefold()
            r = idx.get(cid, len(ranked))
            if arm == "phrase":
                return (not literal, r, cid)
            if arm == "rule-coverage":
                coverage = len(qterms & body) / len(qterms)
            else:
                coverage = sum(weights[t] * (1 + 0.7 * (t in sym) + 0.2 * (t in path))
                               for t in qterms & (sym | path | body)) / sum(weights.values())
            value = 10 / (10 + r) + 0.7 * coverage + 0.3 * literal
            return (-value, r, cid)

        ranked = sorted(matches, key=relevance)
        if arm == "abstain":
            ranked = [cid for cid in ranked if len(qterms & set.union(*matches[cid])) >= 2]
    elif arm == "diverse":
        seen, remainder = set(), []
        first = []
        for cid in ranked:
            p = chunks[cid][0]
            (remainder if p in seen else first).append(cid)
            seen.add(p)
        ranked = first[:6] + sorted(first[6:] + remainder, key=ranked.index)
    return ranked


def focus(hits, chunks, query, sr, size):
    qterms = terms(query)
    selected = []
    for h in hits:
        _, origin, _, _, body, _ = chunks[h.cid]
        lines = body.split("\n")[h.start - origin:h.end - origin + 1]
        if len(lines) > size:
            needle = query.casefold().strip().strip('"')
            winner = max(range(len(lines)), key=lambda i: (
                int(bool(needle) and needle in lines[i].casefold()), len(qterms & terms(lines[i])), -i))
            first = max(0, min(winner - size // 3, len(lines) - size))
            h = sr.Hit(h.cid, h.path, h.start + first, h.start + first + size - 1, h.score)
        selected.append(h)
    return selected


def rank_fts(db, table, weight, terms, limit):
    if not terms:
        return []
    match = " OR ".join('"' + t.replace('"', '""') + '"' for t in sorted(terms))
    return [r[0] for r in db.execute(
        f"SELECT rowid FROM {table} WHERE {table} MATCH ? AND rank MATCH ? ORDER BY rank, rowid LIMIT ?",
        (match, weight, limit))]


def cte_segments(sr, path, lines, fallback):
    """Test CTE starts without interpreting or evaluating dbt templates."""
    if not path.endswith(".sql") or not re.match(r"(?i)^\s*with\b", "\n".join(lines)):
        return fallback(path, lines)
    pattern = re.compile(r"^\s*([\w]+)\s+as\s*\(", re.I)
    starts = [(i, m[1]) for i, line in enumerate(lines, 1) if (m := pattern.match(line))]
    if not starts:
        return fallback(path, lines)
    if starts[0][0] != 1:
        starts.insert(0, (1, "statement"))
    ends = [a - 1 for a, _ in starts[1:]] + [len(lines)]
    return [sr.Segment(first, last, name, "section", name) for (first, name), last in zip(starts, ends)]


def experiment(root, cases, work, sr, arms):
    result = {}
    for arm in arms:
        sr.WINDOW, sr.OVERLAP, sr.MAX_SEGMENT = {
            "chunks30": (30, 8, 40), "chunks120": (120, 16, 130),
        }.get(arm, (60, 10, 80))
        sr.CACHE = work / arm
        with closing(sr.connect(root)) as db:
            boundary = sr.segments_of
            if arm == "sql-cte":
                sr.segments_of = lambda p, lines: cte_segments(sr, p, lines, boundary)
            chunks, names = prepare(db, sr, root)
            sr.segments_of = boundary
            graph = links(root, chunks) if arm == "graph" else {}
            saved = sr.fts
            if arm == "fts-rank":
                sr.fts = lambda db, t, w, terms, p: rank_fts(
                    db, t, "bm25(5.0, 2.0, 1.0)" if t == "lex" else "bm25()", terms, sr.CANDIDATES)
            elif arm == "fts-filterless":
                def unjoined(db, table, weight, terms, path):
                    if not terms:
                        return []
                    match = " OR ".join('"' + t.replace('"', '""') + '"' for t in sorted(terms))
                    return [r[0] for r in db.execute(
                        f"SELECT rowid FROM {table} WHERE {table} MATCH ? ORDER BY {weight}, rowid LIMIT ?",
                        (match, sr.CANDIDATES))]
                sr.fts = unjoined
            rows = []
            sr.refresh(db, root)
            for case in cases:
                ranked, elapsed = timed(rank, sr, db, case["query"], chunks, names, graph, arm)
                hits = sr.unique_hits(db, ranked, 10)
                rr = [(h.path, h.start, h.end) for h in hits]
                if arm.startswith("focused"):
                    hits = focus(hits, chunks, case["query"], sr, 24 if arm == "focused24" else 12)
                rendered = {n: budget_spans(sr.render(db, hits, "", max_tokens=n), sr.CAP_NOTICE) for n in BUDGETS}
                rows.append({**case, "ranked": scores(rr, case), "ranges": rr,
                             "budget": {n: scores(s, case) for n, s in rendered.items()}, "ms": elapsed,
                             "candidate_recall": sum(order(ranked, chunks, t) is not None for t in case["targets"]),
                             "hits": len(hits)})
            sr.fts = saved
            result[arm] = {"chunks": len(chunks), "rows": rows, "latency": latency([r["ms"] for r in rows])}
    return result


def summarize(rows):
    positive = [r for r in rows if r["targets"]]
    return {"n": len(positive), "negatives_with_hits": sum(bool(r["hits"]) for r in rows if not r["targets"]),
            "ranked_r5": statistics.mean(r["ranked"]["recall5"] for r in positive),
            "ndcg": statistics.mean(r["ranked"]["ndcg10"] for r in positive),
            "capacity": sum(r["candidate_recall"] for r in rows) / sum(len(r["targets"]) for r in rows),
            "budget_r5": {n: statistics.mean(r["budget"][n]["recall5"] for r in positive) for n in BUDGETS}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path)
    parser.add_argument("--continuation", action="store_true", help="include the W11 pilot in development runs")
    parser.add_argument("--arms", nargs="+", choices=ARMS, default=ARMS)
    parser.add_argument("--engine", default=V2)
    args = parser.parse_args()
    if args.continuation and not args.corpus:
        parser.error("--continuation requires --corpus")
    os.environ["SMART_READ_SQL_PARSER"] = "regex"
    with tempfile.TemporaryDirectory(prefix="smart-read-ablation-") as tmp:
        work = Path(tmp)
        sr, _ = load_engine(work, args.engine)
        if args.corpus:
            roots = dict(corpora_at(args.corpus, "dev", continuation=args.continuation))
        else:
            cases = load_cases()
            roots = {"corpus": (prepare_corpus(work, cases), cases)}
        report = {repo: experiment(root, cases, work, sr, args.arms) for repo, (root, cases) in roots.items()}
        summary = {arm: summarize([row for result in report.values() for row in result[arm]["rows"]])
                   for arm in args.arms}
        print(json.dumps({"arms": summary, "repos": report}, indent=2))


if __name__ == "__main__":
    main()
