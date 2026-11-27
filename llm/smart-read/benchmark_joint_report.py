"""Summarize joint development traces and export an engine-blind local review queue."""

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import mean

from benchmark import DATA, latency
from benchmark_joint import CELLS, FACTORS, file_hash
from benchmark_oracle import mask


def load(path):
    return json.loads(path.read_text())


def first_loss(e):
    if not e["indexed"]:
        return "not_indexed"
    if not e["fused"]:
        return "absent"
    if not 0 < (e["ranked"] or 0) <= 5:
        return "overlap_selection" if e["reordered"] <= 5 else "below_rank5"
    if not 0 < (e["prefix"] or 0) <= 5:
        return "line_limit"
    return "shown" if 0 < (e["display"] or 0) <= 5 else "output_budget"


def cluster_interval(groups):
    """Enumerate all four-repository bootstrap samples, weighted by query count."""
    samples = sorted(mean(d for g in sample for d in g) for sample in product(groups, repeat=len(groups)))
    return [samples[int(p * (len(samples) - 1))] for p in (.025, .975)]


def contrasts(rows, metric, coefficients, category=None):
    by_repo = defaultdict(list)
    for row in rows:
        if not row["targets"] or category and row["category"] != category:
            continue
        by_repo[row["repo"]].append(sum(weight * metric(row["arms"][arm]) for arm, weight in coefficients.items()))
    return {"delta": mean(v for values in by_repo.values() for v in values),
            "by_repo": {k: mean(v) for k, v in by_repo.items()},
            "cluster_interval95_descriptive": cluster_interval(list(by_repo.values()))}


def pareto(profiles):
    return [a for a, values in profiles.items() if not any(
        all(x >= y for x, y in zip(other, values)) and other != values for other in profiles.values())]


def displacements(joint):
    results = []
    for row in joint["rows"]:
        old, new = (row["traces"][k] for k in ("100", "111"))
        targets = row["targets"]
        lost = [i for i, (a, b) in enumerate(zip(old["evidence"], new["evidence"], strict=True))
                if (a["ranked"] or 99) <= 5 < (b["ranked"] or 99)]
        if not lost:
            continue
        catalog = joint["indexing"][row["repo"]]["chunk_ids"]
        credited = 0
        for cid in old["fused"][:5]:
            credited |= mask(catalog[str(cid)][:3], targets)
        replacements = []
        for cid in new["fused"][:5]:
            span = catalog[str(cid)][:3]
            judged = mask(span, targets)
            if cid not in old["fused"][:5]:
                roles = [role for role, options in (row.get("roles") or {}).items()
                         if (role_mask := sum(1 << i for i in options)) & judged and not role_mask & credited]
                replacements.append(dict(id=cid, span=span, judged_target_mask=judged,
                                         new_top5_role_labels=roles, independently_adjudicated=False))
                credited |= judged
        results.append(dict(query_id=row["id"], lost_target_indexes=lost, replacements=replacements))
    return results


def review_pool(rows, comparators, manifest, scoped, scoped_manifest):
    pools = []
    for row in rows:
        catalog = manifest[row["repo"]]["chunk_ids"]
        query_id = row["id"]
        spans = {tuple(s) for a in row["arms"].values() for s in a["ranges"][:10]}
        spans.update(tuple(catalog[str(cid)][:3]) for ids in row["channels"].values() for cid in ids[:10])
        spans.update(tuple(s) for arm in scoped[query_id]["arms"].values() for s in arm["ranges"][:10])
        spans.update(tuple(s) for arm in row["packing"].values() for s in arm["1024"]["spans"] if s[2] >= s[1])
        for comparator in comparators:
            spans.update(map(tuple, comparator[query_id]["ranges"][:10]))
        # Unpooled sentinels measure blind-pool coverage, not automatically negative.
        rng = random.Random("w28:" + query_id)
        unpooled = sorted({tuple(s[:3]) for s in catalog.values()} - spans)
        spans.update(rng.sample(unpooled, min(3, len(unpooled))))
        for p, a, b in sorted(spans):
            uid = hashlib.sha256(json.dumps([query_id, p, a, b]).encode()).hexdigest()
            pools.append(dict(item=uid, query_id=query_id, query=row["query"], repo=row["repo"], path=p,
                              start=a, end=b, source_sha256=scoped_manifest[row["repo"]]["source_hashes"][p]))
    random.Random("w28-order-v1").shuffle(pools)
    return pools


def report(joint, follow, scope, comparators):
    rows = joint["rows"]
    delta = {"ranked": lambda a: a["ranked"]["recall5"], "displayed": lambda a: a["matched"]["1024"]["recall5"],
             "ndcg": lambda a: a["ranked"]["ndcg10"]}
    effects = {"signature_given_blink": {"110": 1, "100": -1},
               "graph_given_blink": {"101": 1, "100": -1},
               "graph_given_blink_signature": {"111": 1, "110": -1},
               "signature_blink_interaction_without_graph": {"110": 1, "100": -1, "010": -1, "000": 1},
               "signature_graph_interaction_given_blink": {"111": 1, "110": -1, "101": -1, "100": 1},
               "cost_given_all": {"111+cost": 1, "111": -1}}
    for degree in (1, 2, 3):
        for indexes in combinations(range(len(FACTORS)), degree):
            name = "factor_" + "×".join(FACTORS[i] for i in indexes)
            effects[name] = {cell: (-1) ** sum(cell[i] == "0" for i in indexes) / (2 ** (3 - degree))
                             for cell in CELLS}
    factorial = {k: {m: contrasts(rows, fn, v) for m, fn in delta.items()} |
                 {"conceptual_ranked": contrasts(rows, delta["ranked"], v, "conceptual")} for k, v in effects.items()}
    profiles = {}
    categories = sorted({r["category"] for r in follow["rows"] if r["targets"]})
    for arm, summary in follow["summary"].items():
        pos = [r["arms"][arm] for r in follow["rows"] if r["targets"]]
        req = [r["arms"][arm] for r in follow["rows"] if r.get("required")]
        profiles[arm] = summary | {
            "conceptual": mean(r["arms"][arm]["ranked"]["recall5"] for r in follow["rows"]
                               if r["category"] == "conceptual"),
            "exact": mean(r["arms"][arm]["ranked"]["recall5"] for r in follow["rows"] if r["category"] == "exact"),
            "ranked_by_category": {c: mean(r["arms"][arm]["ranked"]["recall5"] for r in follow["rows"]
                                           if r["category"] == c and r["targets"]) for c in categories},
            "pool_mean": mean(r["arms"][arm]["pool"] for r in follow["rows"]),
            "oracle_ranked": mean(a["oracle"]["recall5"] for a in pos),
            "oracle_ndcg": mean(a["oracle"]["ndcg10"] for a in pos),
            "oracle_displayed": mean(a["oracle"]["matched_recall5"]["1024"] for a in pos),
            "oracle_complete": sum(a["oracle"]["matched_complete5"]["1024"] for a in req)}
    comparators_summary = {}
    for k, data in comparators.items():
        p = [r for r in data["rows"] if r["targets"]]
        comparators_summary[k] = dict(ranked=mean(r["ranked"]["recall5"] for r in p),
                                      displayed=mean(r["matched_budget"]["1024"]["recall5"] for r in p),
                                      conceptual=mean(r["ranked"]["recall5"] for r in p if r["category"] == "conceptual"),
                                      ndcg=mean(r["ranked"]["ndcg10"] for r in p),
                                      complete=sum(r["matched_budget"]["1024"].get("required5", 0) for r in p))
    follow_paired = {k: {m: contrasts(follow["rows"], fn, {k: 1, "111": -1}) for m, fn in delta.items()}
                     for k in ("family-max", "conditioned", "tiered", "identifier-tier", "depth25", "depth100", "behavior")}
    packing = {}
    for k, budgets in follow["rows"][0]["packing"].items():
        packing[k] = {}
        for n in budgets:
            p = [r["packing"][k][n] for r in follow["rows"]]
            covered_roles = total_roles = 0
            for row, arm in zip(follow["rows"], p, strict=True):
                if row["required"]:
                    covered = 0
                    for span in arm["spans"][:5]:
                        covered |= mask(span, row["targets"])
                    roles = row.get("roles") or {i: [i] for i in range(len(row["targets"]))}
                    covered_roles += sum(any(covered & (1 << i) for i in ids) for ids in roles.values())
                    total_roles += len(roles)
            packing[k][n] = dict(recall=mean(a["scores"]["recall5"] for a in p if a["scores"]),
                                 complete=sum(a["scores"].get("required5", 0) for a in p),
                                 covered_roles=covered_roles, total_roles=total_roles,
                                 mean_bytes=mean(a["bytes"] for a in p),
                                 mean_blink_tokens=mean(a["blink_tokens"] for a in p),
                                 latency=latency([a["select_ms"] for a in p]))
    frontier = {}
    for mode in ("lexical", "hybrid"):
        eligible = {k: v for k, v in profiles.items()
                    if (k[0] == "0") == (mode == "lexical") and k not in ("fused-cap", "protected-cap")}
        frontier[mode] = pareto({k: (v["ranked"], v["matched"]["1024"], v["conceptual"], v["ndcg"], v["complete"],
                                      -v["latency"]["p95_ms"], -v["pool_mean"]) for k, v in eligible.items()})
    losses = {arm: Counter(first_loss(e) for r in rows for e in r["traces"][arm]["evidence"])
              for arm in ("000", "010", "100", "101", "110", "111", "111+cost")}
    renderer = [v["renderer_ms"] for r in follow["rows"] for k, budgets in r["packing"].items()
                if k.endswith(":reference") for v in budgets.values()]
    return dict(comparators=comparators_summary, profiles=profiles, follows_paired=follow_paired, factorial=factorial,
                displacements=displacements(joint),
                losses=losses, packing=packing, frontier=frontier, scoped_profiles=scope["summary"],
                candidates_by_depth={k: {str(n): sum(r["coverage"][k].get(str(n), 0) for r in rows)
                                        for n in (5, 10, 20, 50, 100)} for k in rows[0]["coverage"]},
                manifest=joint["manifest"], engine_sha256=joint["engine_sha256"], asset=joint["asset"],
                host=joint["host"], python=joint["python"], sqlite=joint["sqlite"], packages=follow["packages"],
                process_rss_bytes={k: data["peak_rss_bytes"] for k, data in
                                   (("factorial", joint), ("followup", follow), ("scope", scope))},
                build_by_repo={k: {f: v for f, v in values.items() if not isinstance(v, (list, dict))}
                               for k, values in follow["indexing"].items()},
                rank_stages={k: latency([r["stage_ms"][k] for r in follow["rows"]])
                             for k in ("base", "blink_encode", "blink_scan", "graph", "signature")},
                renderer={k: latency([v[k] for v in renderer]) for k in ("reread", "snapshot")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("joint", "follow", "scope", "v2", "semble", "rg", "cli", "fts"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--review-pool", type=Path, required=True)
    args = parser.parse_args()
    joint, follow, scope = (load(getattr(args, name)) for name in ("joint", "follow", "scope"))
    comparators = {name: load(getattr(args, name)) for name in ("v2", "semble", "rg")}
    manifest = load(DATA / "v3" / "repos.json")
    expected = {(r["id"], r["repo"], r["query"]) for name in ("qrels.jsonl", "continuation-dev.jsonl")
                for line in (DATA / "v3" / name).read_text().splitlines() if (r := json.loads(line))
                if manifest[r["repo"]]["split"] == "dev"}
    for data in (joint, follow, scope, *comparators.values()):
        if len(data["rows"]) != len(expected) or {(r["id"], r["repo"], r["query"]) for r in data["rows"]} != expected:
            parser.error("expected only the complete continuation development suite")
    if any(joint[key] != run[key] for key in ("manifest", "engine_sha256", "asset") for run in (follow, scope)):
        parser.error("joint traces must share engine, judgment and model identities")
    output = report(joint, follow, scope, comparators)
    output["paired_cli"] = load(args.cli)
    output["synthetic_fts"] = load(args.fts)
    output["raw_inputs"] = {name: {"file": path.name, "sha256": file_hash(path)}
                            for name, path in vars(args).items() if name != "review_pool"}
    pools = review_pool(follow["rows"], [{r["id"]: r for r in a["rows"]} for a in comparators.values()],
                        follow["indexing"], {r["id"]: r for r in scope["rows"]}, scope["indexing"])
    with args.review_pool.open("x", encoding="utf-8") as stream:
        for item in pools:
            stream.write(json.dumps(item) + "\n")
    output["review_pool"] = dict(items=len(pools), queries=len(expected), independently_reviewed=0,
                                 sha256=file_hash(args.review_pool))
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
