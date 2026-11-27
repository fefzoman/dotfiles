"""Compare frozen-corpus benchmark reports without exposing their source or qrels."""

import argparse
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

METRICS = {"ranked_r5": ("ranked", "recall5"), "ndcg10": ("ranked", "ndcg10"),
           "hit5": ("ranked", "hit5"), "mrr10": ("ranked", "mrr10"),
           "graded_ndcg10": ("ranked", "graded_ndcg10"),
           "displayed_r5": ("matched_budget", "1024", "recall5"),
           "required5": ("matched_budget", "1024", "required5")}


def value(row, *fields):
    for field in fields:
        row = row.get(field, {})
    return row if isinstance(row, (int, float)) else None


def interval(groups):
    rng = random.Random(901)
    n = len(groups)
    samples = sorted(statistics.mean(y for group in rng.choices(groups, k=n) for y in group)
                     for _ in range(4000))
    return [samples[99], samples[3899]]


def summarize(reports):
    data = {name: {r["id"]: r for r in report["rows"]} for name, report in reports.items()}
    baseline = data["v2"]
    if not baseline or any(set(rows) != set(baseline) for rows in data.values()):
        raise ValueError("all reports must cover exactly the same nonempty set of query IDs")
    for rows in data.values():
        for key, row in rows.items():
            if any(row[f] != baseline[key][f] for f in ("query", "targets", "grades", "required", "repo", "category")):
                raise ValueError(f"mismatched qrels for {key}")
    groups = {"all": list(baseline)}
    for key, row in baseline.items():
        groups.setdefault(row["category"], []).append(key)
        groups.setdefault("repo:" + row["repo"], []).append(key)
    summary = {}
    for group, ids in groups.items():
        positive = [i for i in ids if baseline[i]["targets"]]
        metrics = summary[group] = {
            "positives": len(positive), "negatives": len(ids) - len(positive),
            "negative_with_hits": {name: sum(bool(rows[i]["hits"]) for i in ids if i not in positive)
                                   for name, rows in data.items()},
        }
        for name, fields in METRICS.items():
            selected = [i for i in positive if value(baseline[i], *fields) is not None]
            if not selected:
                continue
            results = {arm: [value(rows[i], *fields) for i in selected] for arm, rows in data.items()}
            effects = [x - y for x, y in zip(results["candidate"], results["v2"])]
            clusters = defaultdict(list)
            for i, effect in zip(selected, effects):
                clusters[baseline[i]["repo"]].append(effect)
            metrics[name] = {"means": {arm: statistics.mean(v) for arm, v in results.items()},
                             "delta": statistics.mean(effects), "n": len(selected), "repos": len(clusters)}
            if group == "all":
                metrics[name].update(query_ci95=interval([[e] for e in effects]),
                                     repo_ci95=interval(list(clusters.values())))
    for name in METRICS:
        repos = [m[name]["means"] for g, m in summary.items() if g.startswith("repo:") and name in m]
        if repos:
            summary["all"][name]["repo_macro"] = {arm: statistics.mean(r[arm] for r in repos) for arm in data}
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v2", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("semble", type=Path)
    args = parser.parse_args()
    reports = {name: json.loads(path.read_text()) for name, path in vars(args).items()}
    print(json.dumps(summarize(reports), indent=2))


if __name__ == "__main__":
    main()
