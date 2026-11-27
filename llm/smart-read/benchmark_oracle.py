"""Development-only stage audit; judgments cannot affect engine ranking."""

import argparse
import json
import math
import os
import platform
import resource
import sqlite3
import statistics
import sys
import tempfile
from collections import Counter
from contextlib import closing
from pathlib import Path

from benchmark import latency, timed
from benchmark_v3 import BUDGETS, V2, common_output, corpora_at, engine, scores, trace

W9 = "91e0d97"
DEPTHS = (5, 10, 20, 50, 100)


def mask(span, targets):
    path, start, end = span
    return sum(1 << i for i, (p, a, b) in enumerate(targets) if p == path and start <= a <= b <= end)


def oracle(spans, case, source, *, include_roles=False):
    """Best raw ordering and matched renderer ceiling before overlap trimming."""
    targets = case["targets"]
    if not targets:
        return {}
    masks = {mask(s, targets) for s in spans} - {0}
    states = {0: 0.0}
    ideal = sum(1 / math.log2(i + 2) for i in range(min(10, len(targets))))
    roles = [sum(1 << i for i in group) for group in (case.get("roles") or {}).values()]
    if not roles and case.get("required"):
        roles = [1 << i for i in range(len(targets))]

    def complete(covered):
        return bool(roles) and all(covered & role for role in roles)

    dcg = recall = 0
    ranked_complete = False
    for i in range(1, min(10, len(targets)) + 1):
        next_states = {}
        for covered, gain in states.items():
            for m in masks:
                union = covered | m
                if union != covered:
                    next_states[union] = max(next_states.get(union, 0), gain + 1 / math.log2(i + 1))
        states = next_states
        if states:
            dcg = max(dcg, max(states.values()))
            if i <= 5:
                recall = max(recall, max(m.bit_count() for m in states))
                ranked_complete |= include_roles and any(map(complete, states))
    options = {}
    for p, a, b in dict.fromkeys(spans):
        end = min(b, a + 39)
        m = mask((p, a, end), targets)
        if not m:
            continue
        costs = [len(f"{line:>5}  {source[p][line - 1]}\n".encode()) for line in range(a, end + 1)]
        cost = len(f"[1] {p}:{a}-{b}\n".encode())
        full_cost = cost + 1 + sum(costs)
        for line, line_cost in enumerate(costs, a):
            cost += line_cost
            partial = mask((p, a, line), targets)
            if partial:
                key = m, partial
                old = options.get(key, (math.inf, math.inf))
                options[key] = (min(old[0], full_cost), min(old[1], cost))
    displayed, states = {n: 0 for n in BUDGETS}, {0: 0}
    displayed_complete = dict.fromkeys(BUDGETS, False)
    for _ in range(min(5, len(targets))):
        next_states = {}
        for covered, used in states.items():
            for (m, partial), (full, prefix) in options.items():
                if not partial & ~covered:
                    continue
                for n in BUDGETS:
                    if used + prefix <= n * 4:
                        displayed[n] = max(displayed[n], (covered | partial).bit_count())
                        displayed_complete[n] |= include_roles and complete(covered | partial)
                new = covered | m
                next_states[new] = min(next_states.get(new, math.inf), used + full)
        states = next_states
    return {"recall5": recall / len(targets), "ndcg10": dcg / ideal,
            "matched_recall5": {n: c / len(targets) for n, c in displayed.items()},
            **({"ranked_complete5": ranked_complete, "matched_complete5": displayed_complete} if include_roles else {})}


def audit(sr, db, root, cases, depth):
    chunks = dict((cid, (p, a, b)) for cid, p, a, b in db.execute("SELECT id,path,start,end FROM chunks"))
    source = {p: (root / p).read_text(errors="replace").splitlines() for case in cases for p, *_ in case["targets"]}
    rows = []
    for case in cases:
        row = trace(sr, db, root, case, "lexical", audit=True)
        pool = [chunks[c] for c in row.pop("pool")]
        row["oracle"] = oracle(pool, case, source)
        row["matched"] = scores(common_output(root, row["ranges"], 1024), case)
        row["candidate_counts"] = {
            channel: {str(n): sum(bool(r and r <= n) for r in ranks) for n in DEPTHS}
            | {"max": sum(r is not None for r in ranks)}
            for channel, ranks in {
                **{c: [e["channels"][c] for e in row["evidence"]] for c in row.pop("channels")},
                "union": [e["union_rank"] for e in row["evidence"]],
                "fusion": [e["fusion_rank"] for e in row["evidence"]],
            }.items()
        }
        row.pop("union")
        row["depth_limit"] = depth
        rows.append(row)
    return rows


def summary(rows):
    pos = [r for r in rows if r["targets"]]
    required = [r for r in pos if r["required"]]
    return {
        "queries": len(rows), "positive": len(pos), "targets": sum(len(r["targets"]) for r in pos),
        "negative_hits": sum(bool(r["hits"]) for r in rows if not r["targets"]),
        "required": len(required),
        "complete_matched": sum(r["matched"]["required5"] for r in required),
        "complete_oracle": sum(r["oracle"]["matched_recall5"][1024] == 1 for r in required),
        "ranked_r5": statistics.mean(r["ranked"]["recall5"] for r in pos),
        "matched_r5": statistics.mean(r["matched"]["recall5"] for r in pos),
        "ndcg": statistics.mean(r["ranked"]["ndcg10"] for r in pos),
        "oracle_r5": statistics.mean(r["oracle"]["recall5"] for r in pos),
        "oracle_ndcg": statistics.mean(r["oracle"]["ndcg10"] for r in pos),
        "oracle_matched": statistics.mean(r["oracle"]["matched_recall5"][1024] for r in pos),
        "losses": Counter(e["first_loss_at_5"] for r in rows for e in r["evidence"]),
        "candidate_counts": {c: dict(sum((Counter(r["candidate_counts"][c]) for r in rows), Counter()))
                             for c in rows[0]["candidate_counts"]},
        "search_latency": latency([r["ms"]["search"] for r in rows]),
        "channel_latency": {c: latency([r["ms"][c] for r in rows])
                            for c in ("refresh", "lexical", "trigram", "rrf", "unique_hits", "render")},
    }


def summarize_slices(rows):
    groups = {}
    for r in rows:
        groups.setdefault(r["category"], []).append(r)
    return {key: summary(group) for key, group in sorted(groups.items()) if any(r["targets"] for r in group)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("revision", choices=(V2, W9))
    args = parser.parse_args()
    os.environ["SMART_READ_SQL_PARSER"] = "regex"
    with tempfile.TemporaryDirectory(prefix="smart-read-oracle-") as folder:
        sr, digest = engine(Path(folder), args.revision)
        depths = dict.fromkeys((20, sr.CANDIDATES, 100, 200))
        runs = {n: [] for n in depths}
        indexing = {}
        for repo, (root, cases) in corpora_at(args.corpus, "dev"):
            with closing(sr.connect(root)) as db:
                files, elapsed = timed(sr.refresh, db, root)
                indexing[repo] = dict(files=files, ms=elapsed, chunks=db.execute(
                    "SELECT count(*) FROM chunks").fetchone()[0], bytes=sum(
                        p.stat().st_size for p in sr.CACHE.glob(f"{sr.cache_key(root)}-v*.db*")))
                for depth in depths:
                    sr.CANDIDATES = depth
                    runs[depth].extend(audit(sr, db, root, cases, depth))
    print(json.dumps(dict(revision=args.revision, sha256=digest, host=platform.platform(),
                          sqlite=sqlite3.sqlite_version, python=sys.version, peak_rss_bytes=(
                              resource.getrusage(resource.RUSAGE_SELF).ru_maxrss *
                              (1 if sys.platform == "darwin" else 1024)), indexing=indexing,
                          depths={n: {"summary": summary(rows), "rows": rows,
                                      "slices": summarize_slices(rows)}
                                  for n, rows in runs.items()}), indent=2))


if __name__ == "__main__":
    main()
