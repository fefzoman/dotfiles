#!/usr/bin/env python3
"""Pinned, labeled smart-read baseline. JSON to stdout, summary to stderr."""

import csv
import hashlib
import json
import math
import os
import platform
import re
import resource
import shutil
import sqlite3
import statistics
import subprocess
import sys
import tempfile
from contextlib import closing
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from time import perf_counter

import smart_read as sr

HERE = Path(__file__).resolve().parent
DATA = HERE / "benchmark"
REVISION = "18c7b9dad06f23a013cda2790dfc6ab5af702da4"
REPEATS = 2
HEADER = re.compile(r"^\[\d+\] (.+?):(\d+)-(\d+)  ", re.M)
SOURCE_LINE = re.compile(r"^ *(\d+)  ", re.M)


def judgments(value):
    spans = []
    for item in filter(None, value.split(";")):
        path, _, span = item.rpartition(":")
        first, _, last = span.partition("-")
        spans.append((path, int(first), int(last or first)))
    return spans


def snippet_spans(output):
    if output.endswith("\n… output capped; narrow with --path or -k\n"):
        output = output.rsplit("\n", 3)[0]
    headers = list(HEADER.finditer(output))
    spans = []
    for i, header in enumerate(headers):
        next_start = headers[i + 1].start() if i + 1 < len(headers) else len(output)
        numbers = [int(n) for n in SOURCE_LINE.findall(output[header.end():next_start])]
        spans.append((header[1], numbers[0], numbers[-1]) if numbers else ("", 0, 0))
    return spans


def quality(spans, targets):
    if not targets:
        return {}
    covered, first, dcg, recall5 = set(), 0, 0.0, 0.0
    for rank, (path, start, end) in enumerate(spans[:10], 1):
        matched = {i for i, (p, a, b) in enumerate(targets) if p == path and start <= a <= b <= end}
        if matched - covered:
            first = first or rank
            dcg += 1 / math.log2(rank + 1)
        covered.update(matched)
        if rank <= 5:
            recall5 = len(covered) / len(targets)
    ideal = sum(1 / math.log2(rank + 1) for rank in range(1, min(10, len(targets)) + 1))
    return dict(recall5=recall5, recall10=len(covered) / len(targets),
                mrr10=1 / first if first else 0.0, ndcg10=dcg / ideal)


def duplicates(spans):
    return sum(any(p == path and start <= b and a <= end for p, a, b in spans[:i])
               for i, (path, start, end) in enumerate(spans) if path)


def latency(samples):
    return {"n": len(samples), "p50_ms": statistics.median(samples),
            "p95_ms": sorted(samples)[math.ceil(0.95 * len(samples)) - 1]}


def timed(fn, *args, **kwargs):
    start = perf_counter()
    result = fn(*args, **kwargs)
    return result, (perf_counter() - start) * 1000


def run(root, cache, query=None):
    if query is None:
        # Same connect/refresh path as search, timed without ranking or rendering.
        sr.CACHE = cache
        with closing(sr.connect(root)) as db:
            return sr.refresh(db, root)
    return subprocess.check_output(
        [sys.executable, str(HERE / "smart_read.py"), "search", "--lexical", "-k", "10", "--", query],
        cwd=root, env={**os.environ, "SMART_READ_CACHE": str(cache)},
    ).decode("utf-8")


def freshness(db, root):
    probes = {}
    for case in ("new", "modified", "deleted", "same_stat"):
        file = root / f"benchmark_{case}.py"
        file.write_text("qzoldneedle = 1\n")
        if case != "new":
            sr.refresh(db, root)
        stat = file.stat()
        if case in ("modified", "same_stat"):
            file.write_text("qznewneedle = 1\n" + ("\n" if case == "modified" else ""))
        if case == "deleted":
            file.unlink()
        if case == "same_stat":
            os.utime(file, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        changed, ms = timed(sr.refresh, db, root)
        old = bool(sr.lexical(db, "qzoldneedle", file.name))
        new = bool(sr.lexical(db, "qznewneedle", file.name))
        probes[case] = dict(refresh_ms=ms, rechunked=changed, old_hit=old, new_hit=new,
                            stale=old and case != "new")
        file.unlink(missing_ok=True)
        sr.refresh(db, root)
    return probes


def summary(rows):
    positive = [row for row in rows if row["ranked"]]
    negative = [row for row in rows if not row["ranked"]]
    result = {"queries": len(rows), "positives": len(positive),
              "zero_result_rate": sum(row["hits"] == 0 for row in rows) / len(rows),
              "negative_with_hits": sum(row["hits"] > 0 for row in negative),
              "duplicate_rate": sum(row["duplicates"] for row in rows) / max(1, sum(row["hits"] for row in rows)),
              "displayed_duplicate_rate": sum(row["displayed_duplicates"] for row in rows)
              / max(1, sum(row["displayed_hits"] for row in rows)),
              "capped_queries": sum(row["capped"] for row in rows),
              "mean_bytes": statistics.mean(row["bytes"] for row in rows),
              "mean_estimated_tokens": statistics.mean(row["estimated_tokens"] for row in rows)}
    for stage in ("ranked", "displayed"):
        result[stage] = {key: statistics.mean(row[stage][key] for row in positive)
                         for key in positive[0][stage]} if positive else {}
    return result


def prepare_corpus(work, cases):
    root = work / "corpus"
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", "--", HERE.parents[1], root], check=True)
    subprocess.run(["git", "-C", root, "-c", "core.hooksPath=/dev/null", "checkout", "-q", "--detach", REVISION],
                   check=True)
    shutil.copytree(DATA / "fixtures", root / "bench-fixtures")
    subprocess.run(["git", "-C", root, "add", "-f", "bench-fixtures"], check=True)
    for case in cases:
        for path, start, end in case["targets"]:
            assert 1 <= start <= end <= len((root / path).read_text().splitlines()), (path, start, end)
    return root


def baseline(work, cases):
    root = prepare_corpus(work, cases)
    initial, cold, warm, in_process, rows = [], [], [], [], []
    for i in range(5):
        files, ms = timed(run, root, work / f"initial{i}")
        initial.append(ms)
    for i, case in enumerate(cases):
        _, ms = timed(run, root, work / f"cold{i}", case["query"])
        cold.append(ms)
    with closing(sr.connect(root)) as db:
        db.commit()
        chunks, = db.execute("SELECT count(*) FROM chunks").fetchone()
        for case in cases:
            query, targets = case["query"], case["targets"]
            for _ in range(REPEATS):
                output, cli_ms = timed(run, root, sr.CACHE, query)
                (hits, note), search_ms = timed(sr.search, db, root, query, None, 10, False)
                warm.append(cli_ms)
                in_process.append(search_ms)
                assert sr.render(db, hits, note) + "\n" == output, query
            ranked = [(hit.path, hit.start, hit.end) for hit in hits]
            shown = snippet_spans(output)
            rows.append({**case, "ranked": quality(ranked, targets), "displayed": quality(shown, targets),
                         "hits": len(ranked), "duplicates": duplicates(ranked),
                         "displayed_hits": sum(bool(path) for path, _, _ in shown),
                         "displayed_duplicates": duplicates(shown), "bytes": len(output.encode()),
                         "estimated_tokens": len(output) / 4, "capped": "… output capped;" in output})
        db_size = sum(p.stat().st_size for p in sr.CACHE.glob("*.db*") if p.suffix != ".db-shm")
        probes = freshness(db, root)
    return {"revision": REVISION, "files": files, "chunks": chunks, "index_bytes": db_size,
            "initial_index": latency(initial), "cold_index_cli": latency(cold), "warm_index_cli": latency(warm),
            "warm_in_process_search": latency(in_process), "freshness": probes,
            "stale_probe_rate": statistics.mean(probe["stale"] for probe in probes.values()),
            "rows": rows, "splits": {split: summary([row for row in rows if row["split"] == split])
                                     for split in ("tune", "heldout")},
            "heldout_categories": {
                cat: summary([row for row in rows if row["split"] == "heldout" and row["category"] == cat])
                for cat in sorted({row["category"] for row in rows if row["split"] == "heldout"})
            }}


def package(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return None


def load_cases():
    with (DATA / "queries.tsv").open() as table:
        cases = []
        for row in csv.DictReader(table, delimiter="\t", quoting=csv.QUOTE_NONE, restval=""):
            row["targets"] = judgments(row.pop("judgments"))
            cases.append(row)
    return cases


def main():
    cases = load_cases()
    with tempfile.TemporaryDirectory(prefix="smart-read-baseline-") as folder:
        report = baseline(Path(folder).resolve(), cases)
    report.update(mode="lexical", k=10, repeat_warm=REPEATS, platform=platform.platform(),
                  cpu_count=os.cpu_count(), python=platform.python_version(), sqlite=sqlite3.sqlite_version,
                  packages={name: package(name) for name in ("fastembed", "numpy", "onnxruntime")},
                  peak_child_rss_bytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
                  * (1 if sys.platform == "darwin" else 1024),
                  index_schema=sr.INDEX_VERSION, sql_parser=sr.sql_parser_identity(),
                  candidate_limit=sr.CANDIDATES, rrf_weights=sr.RRF_WEIGHTS[:2], rrf_k=sr.RRF_K,
                  hit_lines=sr.HIT_LINES, output_cap_chars=sr.OUTPUT_CAP, token_estimator="Unicode characters / 4",
                  engine_sha256=hashlib.sha256(Path(sr.__file__).read_bytes()).hexdigest(),
                  data_sha256={str(p.relative_to(DATA)): hashlib.sha256(p.read_bytes()).hexdigest()
                               for p in sorted([DATA / "queries.tsv", *(DATA / "fixtures").iterdir()])})
    print(json.dumps(report, indent=2))
    stats = report["splits"]["heldout"]
    print(f"Lexical: {len(cases)} queries, {report['chunks']} chunks; held-out {stats['ranked']}; "
          f"warm CLI {report['warm_index_cli']}; stale {report['stale_probe_rate']:.0%} of probes", file=sys.stderr)


if __name__ == "__main__":
    main()
