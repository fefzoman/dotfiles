"""Summarize continuation runs and export engine-blind development review pools."""

import argparse
import hashlib
import json
import statistics
from pathlib import Path

from benchmark import DATA, latency


def confidence(rows):
    thresholds = (0, .2, .35, .5, .65, .8, 1)
    groups = sorted({r["repo"] for r in rows})

    def counts(group, threshold, require_agreement):
        outcomes = dict(positive=0, negative=0, false_abstention=0, negative_rejected=0,
                        positives_with_a_hit_rejected=0)
        for row in group:
            f = row["confidence_features"]
            base = row["arms"]["baseline"]
            positive = bool(row["targets"])
            outcomes["positive" if positive else "negative"] += 1
            reject = not f["guarded"] and (f["coverage"] < threshold or require_agreement and not f["agreement"])
            if positive and reject:
                outcomes["false_abstention"] += 1
                outcomes["positives_with_a_hit_rejected"] += int(base["ranked"]["hit5"])
            if not positive and (reject or not base["hits"]):
                outcomes["negative_rejected"] += 1
        return outcomes

    rules = [(t, agreement) for t in thresholds for agreement in (False, True)]
    folds = {}
    for repo in groups:
        train, test = [r for r in rows if r["repo"] != repo], [r for r in rows if r["repo"] == repo]
        feasible = []
        for t, a in rules:
            c = counts(train, t, a)
            if c["false_abstention"] <= .05 * c["positive"]:
                feasible.append((-c["negative_rejected"], c["false_abstention"], t, a))
        _, _, t, a = min(feasible)
        folds[repo] = dict(threshold=t, agreement=a, counts=counts(test, t, a))
    return {"sweep": [dict(threshold=t, agreement=a, counts=counts(rows, t, a)) for t, a in rules],
            "leave_one_repository_out": folds}


def comparator(result):
    rows = result["rows"]
    pos = [r for r in rows if r["targets"]]
    req = [r for r in rows if r["required"]]
    return dict(positives=len(pos), ranked=statistics.mean(r["ranked"]["recall5"] for r in pos),
                matched=statistics.mean(r["matched_budget"]["1024"]["recall5"] for r in pos),
                ndcg=statistics.mean(r["ranked"]["ndcg10"] for r in pos), required=len(req),
                complete=sum(r["matched_budget"]["1024"]["required5"] for r in req),
                negatives_with_hits=sum(bool(r["hits"]) for r in rows if not r["targets"]),
                conceptual=statistics.mean(r["ranked"]["recall5"] for r in pos if r["category"] == "conceptual"),
                latency=latency([r["ms"]["search"] for r in rows]),
                indexing=result["indexing"], peak_rss_bytes=result["peak_rss_bytes"], packages=result["packages"])


def pooled(lexical, dense, controls):
    candidate_maps = [{r["id"]: r for r in report["rows"]} for report in controls]
    dense_map = {r["id"]: r for r in dense["rows"]}
    for row in lexical["rows"]:
        key = row["id"]
        runs = [m[key]["ranges"] for m in candidate_maps]
        runs.extend(row["arms"][a]["ranges"] for a in ("baseline", "signature", "resolved", "union"))
        runs.extend(dense_map[key]["arms"][a]["ranges"] for a in ("dense-dual", "hybrid-dual"))
        spans = {tuple(span) for run in runs for span in run[:10]}
        ordered = sorted(spans, key=lambda span: hashlib.sha256(json.dumps([key, span]).encode()).digest())
        yield dict(id=key, repo=row["repo"], query=row["query"], review_status="unjudged", spans=ordered)


def audit_summary(report):
    fields = ("positive", "targets", "ranked_r5", "matched_r5", "ndcg", "oracle_r5",
              "oracle_ndcg", "oracle_matched", "complete_matched", "complete_oracle", "losses")
    return {k: v for k, v in report.items() if k != "depths"} | {
        "depths": {depth: {"summary": rows["summary"],
                            "slices": {name: {k: values[k] for k in fields}
                                       for name, values in rows["slices"].items()}}
                   for depth, rows in report["depths"].items()}
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("--pool", type=Path)
    args = parser.parse_args()

    def read(name):
        return json.loads((args.raw / f"smart-read-{name}.json").read_text())

    lexical, dense, scope = map(read, ("w12-w17-lexical-final", "w12-dense-final", "w12-scope"))
    granularity = read("w12-granularity")
    v2, semble, rg = controls = [read(f"w11-{name}") for name in ("v2", "semble", "rg")]
    pool = list(pooled(lexical, dense, controls))
    if args.pool:
        with args.pool.open("w") as stream:
            for row in pool:
                stream.write(json.dumps(row) + "\n")
    result = {
        "development_only": True,
        "manifest_sha256": {p: hashlib.sha256((DATA / "v3" / p).read_bytes()).hexdigest()
                            for p in ("repos.json", "qrels.jsonl", "continuation-dev.jsonl")},
        "audit": {r: audit_summary(read(f"w10-{r}")) for r in ("v2", "w9")},
        "audit_misses": {r: [{k: row[k] for k in ("id", "repo", "category")} |
                             {"evidence": [e for e in row["evidence"] if e["first_loss_at_5"] != "displayed"]}
                             for row in read(f"w10-{r}")["depths"]["50"]["rows"]
                             if any(e["first_loss_at_5"] != "displayed" for e in row["evidence"])]
                         for r in ("v2", "w9")},
        "experiments": {arm: {k: v for k, v in report.items() if k != "rows"}
                        for arm, report in (("lexical", lexical), ("dense", dense), ("scope", scope))},
        "comparators": dict(v2=comparator(v2), semble=comparator(semble), ripgrep=comparator(rg)),
        "chunk_boundaries": {"summary": granularity["arms"],
                             "chunks": {repo: {arm: v["chunks"] for arm, v in arms.items()}
                                        for repo, arms in granularity["repos"].items()}},
        "review_pool": {"queries": len(pool), "items": sum(len(r["spans"]) for r in pool), "reviewed": 0},
        "confidence": confidence(lexical["rows"]),
        "paired_cli": read("w18-cli"),
    }
    if (args.raw / "smart-read-w12-w17-lexical.json").is_file():
        unoptimized = read("w12-w17-lexical")
        result["cost_selector_optimization"] = {
            "rows_with_identical_ranges": sum(a["arms"]["cost"]["ranges"] == b["arms"]["cost"]["ranges"]
                                              for a, b in zip(unoptimized["rows"], lexical["rows"], strict=True)),
            "rows": len(lexical["rows"]), "before": unoptimized["summary"]["cost"]["latency"],
            "after": lexical["summary"]["cost"]["latency"],
        }
    for label, name in (("jina_maxsim", "w14-jina-maxsim"), ("jina_maxsim_128", "w14-jina-maxsim-128")):
        model_path = args.raw / f"smart-read-{name}.json"
        if model_path.is_file() and model_path.stat().st_size:
            result[label] = {k: v for k, v in read(name).items() if k != "rows"}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
