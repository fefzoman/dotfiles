"""Synthetic FTS scale and paired CLI costs; timing boundaries stay explicit."""

import argparse
import json
import os
import resource
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

from benchmark import latency, load_cases, prepare_corpus, timed
from benchmark_v3 import V2, engine

QUERIES = ("zedcache", "nested invoice line", "reconcile deleted records", "nvoice", "checksum validation",
           "exhausted transfer queue", "transfer_retry", "qznonexistent")


def samples(times):
    n = len(times)
    return {**latency(times), "p99_ms": sorted(times)[(99 * n + 99) // 100 - 1]}


def fill(db, sr, size):
    def row(i):
        group = i % 64
        code = f"def task_{i}():\n    return ({group}, 'ready')"
        if group % 4 == 0:
            code += "\n    # zedcache transfer_retry reconcile deleted records"
        if group % 7 == 0:
            code += "\n    # nested invoice line after checksum validation"
        return (i, f"module_{i % 1024}/task_{i // 1024}.py", f"task_{i}", code)

    with db:
        db.executemany("INSERT INTO chunks(id,path,start,end,symbol,text) VALUES(?,?,1,2,?,?)",
                       (row(i) for i in range(1, size + 1)))
        for start in range(1, size + 1, 1000):
            batch = [row(i) for i in range(start, min(start + 1000, size + 1))]
            db.executemany("INSERT INTO lex(rowid,symbol,path,body) VALUES(?,?,?,?)",
                           [(i, sr.split_identifiers(s), p, sr.split_identifiers(t)) for i, p, s, t in batch])
            db.executemany("INSERT INTO tri(rowid,body) VALUES(?,?)", [(i, t) for i, _, _, t in batch])


def scales(work, revision, sizes, count, guard=None):
    sr, sha = engine(work, revision)
    if guard:
        side = work / "guarded"
        side.mkdir()
        alternate, guard_sha = engine(side, guard)
    output = {}
    for size in sizes:
        root = work / str(size)
        with closing(sr.connect(root)) as db:
            _, build = timed(fill, db, sr, size)
            baseline_fts = sr.fts

            def unjoined(db, table, rank, terms, path):
                if not terms:
                    return []
                match = " OR ".join('"' + t.replace('"', '""') + '"' for t in sorted(terms))
                return [r[0] for r in db.execute(
                    f"SELECT rowid FROM {table} WHERE {table} MATCH ? ORDER BY {rank},rowid LIMIT ?",
                    (match, sr.CANDIDATES))]

            def retrieve(query):
                return sr.rrf([sr.lexical(db, query, None), sr.trigram(db, query, None)])

            variants = {"joined": baseline_fts, "unjoined": unjoined}
            if guard:
                variants["guarded"] = alternate.fts
            times = {key: [] for key in variants}
            for i in range(count):
                query = QUERIES[i % len(QUERIES)]
                ranked = {}
                for arm in (variants if i % 2 else reversed(variants)):
                    sr.fts = variants[arm]
                    ranked[arm], ms = timed(retrieve, query)
                    times[arm].append(ms)
                assert len({tuple(ids) for ids in ranked.values()}) == 1, query
            sr.fts = baseline_fts
            dbfile = next(p for p in sr.CACHE.glob("*.db") if sr.cache_key(root) in p.name)
        output[size] = {"build_ms": build, "database_bytes": dbfile.stat().st_size,
                        "search": {arm: samples(elapsed) for arm, elapsed in times.items()}}
    return {"sha256": sha, "guarded_sha256": guard_sha if guard else None, "synthetic_fts": output}


def paired(work, revisions, count):
    cases = load_cases()
    root = prepare_corpus(work, cases)
    modules = []
    for i, revision in enumerate(revisions):
        side = work / str(i)
        side.mkdir()
        sr, sha = engine(side, revision)
        modules.append((side / "engine.py", sr.CACHE, sha))

    def query(module, text):
        path, cache, _ = module
        return subprocess.check_output([sys.executable, path, "search", "--lexical", "-k", "10", "--", text],
                                       cwd=root, env={**os.environ, "SMART_READ_CACHE": str(cache),
                                                      "SMART_READ_SQL_PARSER": "regex"})

    warm = {rev: [] for rev in revisions}
    changed_outputs = 0
    for module in modules:
        query(module, cases[0]["query"])
    for i in range(count):
        outputs = {}
        for j in (range(len(modules)) if i % 2 == 0 else reversed(range(len(modules)))):
            output, ms = timed(query, modules[j], cases[i % len(cases)]["query"])
            warm[revisions[j]].append(ms)
            outputs[j] = output
        changed_outputs += len(set(outputs.values())) > 1
    return {"engine_sha256": {rev: module[2] for rev, module in zip(revisions, modules)},
            "warm_cli": {rev: samples(times) for rev, times in warm.items()},
            "different_outputs": changed_outputs}


def vectors(work, sizes, count):
    import numpy as np

    rng = np.random.default_rng(24)
    output = {}
    for size in sizes:
        path = work / "vectors.f32"
        matrix = np.memmap(path, dtype="<f4", mode="w+", shape=(size, 256))
        for i in range(0, size, 4096):
            part = rng.standard_normal((min(4096, size - i), 256), dtype=np.float32)
            matrix[i:i + len(part)] = part / np.linalg.norm(part, axis=1, keepdims=True)
        matrix.flush()
        times = {"full_sort": [], "blocked": []}

        def blocked(query):
            best, ids = np.empty(0, dtype=np.float32), np.empty(0, dtype=np.int64)
            for start in range(0, size, 4096):
                scores = matrix[start:start + 4096] @ query
                values = np.concatenate((best, scores))
                options = np.concatenate((ids, np.arange(start, start + len(scores))))
                top = np.lexsort((options, -values))[:50]
                best, ids = values[top], options[top]
            return ids

        for i in range(count):
            query = rng.standard_normal(256, dtype=np.float32)
            query /= np.linalg.norm(query)
            fns = {"full_sort": lambda q: np.argsort(-(matrix @ q), kind="stable")[:50], "blocked": blocked}
            candidates = {}
            for arm in (fns if i % 2 else reversed(fns)):
                ids, ms = timed(fns[arm], query)
                times[arm].append(ms)
                candidates[arm] = ids
            # BLAS blocking can change the last bits of scores; record order and top-k membership separately.
            mismatch = output.setdefault(size, {"file_bytes": path.stat().st_size, "order_mismatches": 0,
                                                "set_mismatches": 0})
            mismatch["order_mismatches"] += int(not np.array_equal(*candidates.values()))
            mismatch["set_mismatches"] += int(set(candidates["full_sort"]) != set(candidates["blocked"]))
        output[size]["search"] = {arm: samples(ms) for arm, ms in times.items()}
        del matrix
    return {"vectors": output, "numpy": np.__version__, "dimension": 256}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", default=V2)
    parser.add_argument("--against", help="alternate two fresh CLI processes against this revision")
    parser.add_argument("--guard", help="also measure this revision's FTS variant in the synthetic scale run")
    parser.add_argument("--vectors", action="store_true", help="compare full vs blocked exact cosine, synthetic vectors")
    parser.add_argument("--sizes", type=int, nargs="+", default=[1000, 10000, 100000])
    parser.add_argument("--count", type=int, default=112)
    args = parser.parse_args()
    if args.count < 1 or min(args.sizes) < 1:
        parser.error("positive counts and sizes required")
    with tempfile.TemporaryDirectory(prefix="smart-read-scale-") as folder:
        work = Path(folder)
        if args.vectors:
            result = vectors(work, args.sizes, args.count)
        elif args.against:
            result = paired(work, [args.against, args.engine], args.count)
        else:
            result = scales(work, args.engine, args.sizes, args.count, args.guard)
    who = resource.RUSAGE_CHILDREN if args.against else resource.RUSAGE_SELF
    result["peak_rss_bytes"] = resource.getrusage(who).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
