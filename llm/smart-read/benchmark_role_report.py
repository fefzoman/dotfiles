"""Summarize local W40–W49 development artifacts without querying any engine."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import correlation, mean
from tempfile import TemporaryDirectory

from benchmark import DATA, latency
from benchmark_intelligence_scale import shellcheck_scope
from benchmark_joint import file_hash
from benchmark_joint_report import cluster_interval, first_loss, load
from benchmark_oracle import W9
from benchmark_review import source_reader
from benchmark_v3 import engine, order


def scope_audit(corpus, variants):
    manifest = {k: v for k, v in load(DATA / "v3/repos.json").items() if v["split"] == "dev"}
    file, span = source_reader(corpus, manifest)
    fixed = variants["fixed"]
    records = {}
    for name, trace in variants.items():
        by_repo = {k: {int(c): r for c, r in v["chunk_ids"].items()} for k, v in trace["indexing"].items()}
        losses, missing = Counter(), []
        matched_roles = []
        for row in trace["rows"]:
            catalog = by_repo[row["repo"]]
            base = fixed["indexing"][row["repo"]]["chunk_ids"]
            arm = row["arms"]["identifier-tier"]
            shown = row["packing"]["identifier-tier:reference"]["1024"]["spans"]
            ranks = row["traces"]["identifier-tier"]["fused"]
            resolved = []
            for path, a, b in row["targets"]:
                target = path, a, b
                indexed = order(catalog, catalog, target)
                pool = order(ranks, catalog, target)
                ranked = {i: r for i, r in enumerate(arm["ranges"])}
                prefix = {i: (p, s, min(e, s + 39)) for i, (p, s, e) in ranked.items()}
                display = order(range(len(shown)), dict(enumerate(shown)), target)
                loss = first_loss(dict(indexed=indexed, fused=pool, reordered=pool,
                                       ranked=order(ranked, ranked, target), prefix=order(prefix, prefix, target),
                                       display=display))
                losses[loss] += 1
                resolved.append(display is not None and display <= 5)
                if order(base, base, target) is None:
                    digest, _ = file(row["repo"], path)
                    span(row["repo"], dict(path=path, start=a, end=b, source_sha256=digest))
                    source = trace["indexing"][row["repo"]]["source_hashes"][path]
                    if source != digest:
                        raise ValueError("changed target source")
                    cands = [dict(id=c, span=v[:3], metadata=v[3], pool_rank=ranks.index(c)+1 if c in ranks else None,
                                  channel_ranks={k: v.index(c)+1 for k, v in row["channels"].items() if c in v})
                             for c, v in catalog.items() if v[0] == path and v[1] <= a <= b <= v[2]]
                    missing.append(dict(id=row["id"], span=target, sha256=digest, candidates=cands, first_loss=loss))
            if row["required"]:
                roles = row.get("roles") or {str(i): [i] for i in range(len(resolved))}
                matched_roles.append(mean(any(resolved[i] for i in role) for role in roles.values()))
        records[name] = dict(first_loss=dict(losses), legacy_role_recall=mean(matched_roles), missing=missing,
                             bats={k:v for k, v in trace["indexing"]["bats-core"].items()
                                   if k not in ("chunk_ids", "source_hashes", "added_paths")},
                             parser=trace.get("bash_parser"), profiles={k: trace["summary"][k]
                                                                       for k in ("111", "identifier-tier")},
                             oracle_sets=sum(r["arms"]["identifier-tier"]["oracle"].get("matched_complete5", {})
                                             .get("1024", False) for r in trace["rows"]))
    return records


def matrix_comparison(matrix, history):
    rows = matrix["rows"]
    baselines = {r["id"]: r for r in history["rows"]}
    reference = {r["id"]: r for r in rows["lazy50"]}
    diagnostics = {}
    for name, group in rows.items():
        if name == "fp32":
            continue
        error, same, corr, overlap = [], 0, [], []
        for row in group:
            ref = reference[row["id"]]
            vs, base = row["values"], ref["values"]
            if vs.keys() != base.keys():
                raise ValueError("candidate prefix mismatch")
            err = [abs(vs[c] - base[c]) for c in vs]
            error.extend(err)
            sorted_ids = lambda scores: sorted(scores, key=lambda c: (-scores[c], int(c)))
            old, new = sorted_ids(base), sorted_ids(vs)
            if len(old) > 1:
                ordinal = {c: i for i, c in enumerate(new)}
                corr.append(correlation(range(len(old)), [ordinal[c] for c in old]))
            a, b = ref["profiles"]["50"]["ids"], row["profiles"]["50"]["ids"]
            overlap.append(len(set(a[:10]) & set(b[:10])) / min(10, len(a)))
            same += a == b
        diagnostics[name] = dict(mean_abs_score_error=mean(error), max_abs_score_error=max(error),
                                 ordinal_score_rank_correlation=mean(corr), top10_overlap=mean(overlap),
                                 exact_ranked_orders=same)
    attribution = {}
    controls = rows["fp32"]
    for label in controls[0]["profiles"]:
        families, extra, roles = defaultdict(list), {}, []
        for row in controls:
            old = baselines[row["id"]]
            profile = row["profiles"][label]
            if row["targets"]:
                families[row["repo"]].append(profile["ranked"]["recall5"] -
                                             old["arms"]["identifier-tier"]["ranked"]["recall5"])
            if old["required"]:
                hit = [x == "shown" for x in profile["first_loss"]]
                required = old.get("roles") or {str(i): [i] for i in range(len(hit))}
                roles.append(mean(any(hit[i] for i in options) for options in required.values()))
            if row["id"] in history["oracle"]["complete_ids"]["1024"] and not old["arms"]["identifier-tier"]["matched"]["1024"].get("required5"):
                extra[row["id"]] = dict(loss=profile["first_loss"], shown=profile["displayed"],
                                        complete=profile["matched"]["1024"]["quality"].get("required5", 0))
        attribution[label] = dict(legacy_role_recall=mean(roles), remaining_oracle_sets=extra,
                                  repo_delta_vs_identifier={k: mean(v) for k, v in families.items()},
                                  descriptive_cluster_95=cluster_interval(list(families.values())),
                                  depth_counts=dict(Counter(r["profiles"][label]["depth"] for r in controls)),
                                  protected=sum(r["profiles"][label]["protected"] is not None for r in controls),
                                  rendering_ms=latency([r["profiles"][label]["render_ms"]["1024"] for r in controls]))
    return dict(compression=diagnostics, depth=attribution, archive_exact_orders={
        str(d): sum(r["profiles"][str(d)]["ids"] == baselines[r["id"]]["arms"][f"jina-maxsim-{d}"]["ids"]
                    for r in controls) for d in (20, 50, 100)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("corpus", "tmp", "output"):
        parser.add_argument(k, type=Path)
    args = parser.parse_args()
    artifacts = {}

    def read(name):
        path = args.tmp / name
        artifacts[name] = file_hash(path)
        return load(path)

    history = read("smart-read-w30-w37-ordered.json")
    replay = read("smart-read-w42-w39-replay.json")
    review = read("smart-read-w40-final/private.json")
    review.pop("provenance")
    scope = {name: read("smart-read-w41-" + name + "-final.json") for name in ("fixed", "scope", "blocks")}
    scope["blocks-recovered"] = read("smart-read-w41-blocks-recovered.json")
    matrix = read("smart-read-w42-w43.json")
    structural = read("smart-read-w44-structural-final.json")
    traced = {"queries_with_role_hits": sum(any(r["in_pool_role_shortlists"].values()) for r in structural["rows"]),
              "queries_with_verified_references": sum(bool(r["source_relationships"]) for r in structural["rows"]),
              "role_fact_occurrences": sum(len(variants or []) for r in structural["rows"] for variants in r["matches"].values()),
              "bounded_prefix_occurrences": sum(f[-1] is not None and f[-1][2] - f[-1][1] < 40 for r in structural["rows"]
                                                for v in r["matches"].values() for f in v or []),
              "build": structural["build"], "trace_ms": latency([r["ms"] for r in structural["rows"]])}
    isolated = {}
    for arm in ("lazy50", "disk32", "fp16"):
        x = read(f"smart-read-w48-{arm}.json")
        log = args.tmp / f"smart-read-w48-{arm}-time.log"
        artifacts[log.name] = file_hash(log)
        isolated[arm] = {k: v for k, v in x.items() if k != "rows"} | {
            "process_wall_s": float(log.read_text().splitlines()[0].split()[1]),
            "rank_ms": latency([r["profiles"]["50"]["rank_ms"] for r in x["rows"][arm]]),
            "dedup_ms": latency([r["profiles"]["50"]["dedup_ms"] for r in x["rows"][arm]]),
            "render_ms": latency([r["profiles"]["50"]["render_ms"]["1024"] for r in x["rows"][arm]])}
    with TemporaryDirectory(prefix="smart-read-w48-scope-") as tmp:
        sr, _ = engine(Path(tmp), W9)
        shellcheck = shellcheck_scope(sr, args.tmp / "smart-read-v3-shellcheck")
    result = dict(schema="w40-w49-v1", w40=review, w41=scope_audit(args.corpus, scope),
                  w42_w43={k: v for k, v in matrix.items() if k != "rows"} | matrix_comparison(matrix, history),
                  pinned_controls=dict(comparators=replay["comparators"], oracle=history["oracle"],
                                       exact_reproduced_rank_ranges={
                                           k: sum(a["arms"][k]["ranges"] == b["arms"][k]["ranges"] for a, b in
                                                  zip(history["rows"], replay["rows"], strict=True))
                                           for k in history["profiles"]}),
                  w44_w46=traced, w47=dict(independent_judgments=0, calibration=None, hard_negative_learning=None),
                  w48=dict(isolated_evaluator=isolated, shellcheck_scope=shellcheck, second_host=False,
                           interpreter_and_import_probe=read("smart-read-w48-import-start.json")["summary"]),
                  w49=dict(production="W9", qualified=False, frozen=False, release=False, opened_reserve=False),
                  raw_artifacts=artifacts)
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
