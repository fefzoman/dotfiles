"""V3 benchmark: pinned v2, local-only corpus and stage traces (no source in JSON)."""

import argparse
import hashlib
import importlib.util
import json
import math
import os
import platform
import resource
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from contextlib import ExitStack, closing
from itertools import zip_longest
from pathlib import Path
from unittest.mock import patch

from benchmark import DATA, HERE, latency, load_cases, package, prepare_corpus, quality, snippet_spans, timed

V2 = "24973e1dcbe1d08a75d577d5825200d8e8adc421"
BLINK = "0b033346145bfcc95b81658349da73c50abfc7a3"
K = 10
BUDGETS = (256, 512, 1024, 2048)


def engine(work, revision):
    source = ((HERE / "smart_read.py").read_bytes() if revision == "worktree" else
              subprocess.check_output(["git", "-C", HERE, "show", f"{revision}:llm/smart-read/smart_read.py"]))
    path = work / "engine.py"
    path.write_bytes(source)
    spec = importlib.util.spec_from_file_location("v3_bench_engine", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    module.CACHE = work / "index"
    return module, hashlib.sha256(source).hexdigest()


def order(rank, chunks, target):
    p, a, b = target
    return next((i for i, cid in enumerate(rank, 1)
                 if (span := chunks.get(cid)) and span[0] == p and span[1] <= a <= b <= span[2]), None)


def scores(spans, case):
    targets = case["targets"]
    values = quality(spans, targets)
    if not values:
        return values
    ranks = [order(range(len(spans)), dict(enumerate(spans)), target) for target in targets]
    grades = case.get("grades", [1] * len(ranks))
    gain = {}
    for rank, grade in zip(ranks, grades):
        if rank and rank <= K:
            gain[rank] = max(gain.get(rank, 0), 2**grade - 1)
    ideal = sum((2**g - 1) / math.log2(i + 1) for i, g in enumerate(sorted(grades, reverse=True)[:K], 1))
    values.update(hit5=float(values["recall5"] > 0), graded_ndcg10=sum(
        g / math.log2(rank + 1) for rank, g in gain.items()) / ideal)
    if case.get("required"):
        roles = case.get("roles")
        values["required5"] = float(all(any(ranks[i] and ranks[i] <= 5 for i in options)
                                       for options in roles.values()) if roles else values["recall5"] == 1)
    return values


def budget_spans(output, notice):
    return snippet_spans(output.removesuffix("\n" + notice) + "\n")


def trace(sr, db, root, case, mode, *, audit=False):
    query, targets = case["query"], case["targets"]
    path = case.get("path")
    observed, ms = {}, {}
    names = ("refresh", "read_current", "repo_files", "embedder", "valid_vectors", "semantic", "lexical", "trigram",
             "lexical_boosts", "rrf", "unique_hits")
    with ExitStack() as stack:
        for name in names:
            original = getattr(sr, name)

            def capture(*args, fn=original, key=name, **kwargs):
                result, elapsed = timed(fn, *args, **kwargs)
                ms[key] = ms.get(key, 0) + elapsed
                if key == "read_current":
                    observed[key] = observed.get(key, 0) + len(result or b"")
                elif key != "embedder":
                    observed[key] = len(result[0]) if key == "valid_vectors" else result
                return result

            stack.enter_context(patch.object(sr, name, capture))
        (hits, note), ms["search"] = timed(sr.search, db, root, query, path, K, mode != "lexical",
                                           semantic_only=mode == "semantic")
    ranked = [(h.path, h.start, h.end) for h in hits]
    output, ms["render"] = timed(sr.render, db, hits, note)
    printed = snippet_spans(output + "\n")
    head = [(p, a, min(b, a + sr.HIT_LINES - 1)) for p, a, b in ranked]
    budgeted = {n: budget_spans(sr.render(db, hits, note, max_tokens=n), sr.CAP_NOTICE) for n in BUDGETS}
    names = ("lexical", "trigram", "lexical_boosts", "semantic")
    channels = {name: list(observed.get(name, [])) for name in names[:2]}
    extra = set(observed.get("lexical_boosts", ())).difference(*channels.values())
    channels["path_only"] = sorted(extra)
    if "semantic" in observed:
        channels["semantic"] = observed["semantic"][0]
    fused = observed.get("rrf", channels.get("semantic", []))
    chunks = {cid: (p, a, b) for cid, p, a, b in db.execute("SELECT id,path,start,end FROM chunks")}
    clause, args = sr.path_clause(path)
    scoped = set(chunks) if not path else {cid for cid, in db.execute(f"SELECT c.id FROM chunks c WHERE 1 {clause}", args)}
    if audit:
        union = list(dict.fromkeys(cid for peers in zip_longest(*channels.values()) for cid in peers if cid is not None))
    evidence = []
    for target in targets:
        stages = {
            "indexed": order(chunks, chunks, target) is not None,
            "in_scope": order(scoped, chunks, target) is not None,
            "channels": {name: order(ids, chunks, target) for name, ids in channels.items()},
            "fusion_rank": order(fused, chunks, target),
        }
        if audit:
            stages["union_rank"] = order(union, chunks, target)
        for name, spans in (("selected_rank", ranked), ("snippet_rank", head), ("display_rank", printed)):
            stages[name] = order(range(len(spans)), dict(enumerate(spans)), target)
        reason = loss(stages)
        evidence.append({"target": target, **stages, "first_loss_at_5": reason})
    return {**case, "evidence": evidence, "ranked": scores(ranked, case), "displayed": scores(printed, case),
            **({"pool": fused, "union": union, "channels": channels} if audit else {}),
            "hits": len(ranked), "displayed_budgets": {n: scores(s, case) for n, s in budgeted.items()},
            "count": {**{name: len(ids) for name, ids in channels.items()}, "fused": len(fused),
                      "files_discovered": len(observed.get("repo_files", [])), "files_changed": observed.get("refresh", 0),
                      "source_bytes_read": observed.get("read_current", 0)},
            "semantic_state": observed.get("semantic", [])[1:], "ms": ms, "ranges": ranked}


def loss(stages):
    if not stages["indexed"]:
        return "not_indexed"
    if not stages["in_scope"]:
        return "filtered"
    if not stages["fusion_rank"]:
        return "no_candidate"
    for field, reason in (("display_rank", "displayed"), ("snippet_rank", "output_cap"),
                          ("selected_rank", "snippet_limit"), ("fusion_rank", "selection")):
        if 0 < (stages[field] or 0) <= 5:
            return reason
    return "below_5"


def common_output(root, spans, budget, *, source=None):
    """Matched renderer: original source, 40 lines/result, complete lines only."""
    shown, used = [], 0
    for rank, (path, start, end) in enumerate(spans, 1):
        lines = source[path] if source is not None else (root / path).read_text(
            encoding="utf-8", errors="replace").splitlines()
        if not 1 <= start <= end <= len(lines):
            raise ValueError(f"invalid comparator span: {path}:{start}-{end}")
        used += len(f"[{rank}] {path}:{start}-{end}\n".encode())
        last = start - 1
        for i in range(start, min(end, start + 39) + 1):
            used += len(f"{i:>5}  {lines[i - 1]}\n".encode())
            if used > budget * 4:
                break
            last = i
        shown.append((path, start, last))
        if used > budget * 4:
            break
        used += 1
    return shown


def ripgrep(sr, root, case, candidates, normalized):
    query = case["query"].strip().strip('"')
    terms = sorted(set(sr.WORD.findall(sr.split_identifiers(query).lower()))) if normalized else [query]
    if not query or not terms:
        return []
    cmd = ["rg", "--no-config", "--json", "--hidden", "--glob=!.git", "-i", "-F"]
    proc = subprocess.run([*cmd, *[arg for t in terms for arg in ("-e", t)], "--", "."],
                          cwd=root, capture_output=True, check=False)
    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.stderr.decode(errors="replace"))
    matches = []
    for line in proc.stdout.splitlines():
        item = json.loads(line)
        if item["type"] != "match" or "text" not in item["data"]["path"]:
            continue
        data = item["data"]
        path = data["path"]["text"].removeprefix("./")
        if path not in candidates:
            continue
        start = data["line_number"]
        text = data["lines"].get("text", "").casefold()
        score = sum(term.casefold() in text for term in terms)
        matches.append((-score, path, start))
    result = []
    for _, path, line in sorted(matches):
        if any(p == path and a <= line <= b for p, a, b in result):
            continue
        result.append((path, max(1, line - 4), min(candidates[path], line + 7)))
        if len(result) == K:
            break
    return result


def report(rows):
    return {"rows": rows, "loss_at_5": Counter(e["first_loss_at_5"] for row in rows for e in row.get("evidence", [])),
            "query_latency": latency([row["ms"]["search"] for row in rows])}


def corpora_at(parent, split, *, continuation=False):
    manifest = json.loads((DATA / "v3/repos.json").read_text())
    cases = [json.loads(s) for s in (DATA / "v3/qrels.jsonl").read_text().splitlines()]
    if continuation:
        if split != "dev":
            raise ValueError("continuation queries are development-only")
        cases.extend(json.loads(s) for s in (DATA / "v3/continuation-dev.jsonl").read_text().splitlines())
    for repo, entry in manifest.items():
        if entry["split"] != split:
            continue
        root = (parent / repo).resolve()
        if (subprocess.check_output(["git", "-C", root, "rev-parse", "HEAD"], text=True).strip()
                != entry["revision"] or subprocess.check_output(
                    ["git", "-C", root, "status", "--porcelain", "--untracked-files=all"])):
            raise ValueError(f"{repo}: expected clean checkout at {entry['revision']}")
        group = [r for r in cases if r["repo"] == repo]
        for case in group:
            for path, start, end in case["targets"]:
                if not 1 <= start <= end <= len((root / path).read_text().splitlines()):
                    raise ValueError(f"{case['id']}: invalid target {path}:{start}-{end}")
        yield repo, (root, group)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", default=V2, help="Git revision of the engine, or worktree")
    parser.add_argument("--mode", choices=("lexical", "semantic", "hybrid", "rg-literal", "rg-normalized",
                                          "semble", "semble-bm25"), default="lexical")
    parser.add_argument("--models", type=Path, help="preprovisioned FastEmbed cache; required for vectors")
    parser.add_argument("--corpus", type=Path, help="parent of local corpus checkouts; otherwise run legacy cases")
    parser.add_argument("--split", choices=("dev", "eval"), default="dev")
    parser.add_argument("--continuation", action="store_true", help="include W11 development pilot queries")
    parser.add_argument("--blink", type=Path, help="preprovisioned Blink model snapshot for pinned Semble")
    args = parser.parse_args()
    if args.continuation and (not args.corpus or args.split != "dev"):
        parser.error("--continuation requires a development --corpus")
    semantic = args.mode in ("semantic", "hybrid")
    if semantic and (not args.models or not args.models.is_dir()):
        parser.error("semantic/hybrid baselines require an existing --models cache")
    if args.mode.startswith("semble") and (not args.blink or args.blink.resolve().name != BLINK
                                             or not (args.blink / "model.safetensors").is_file()):
        parser.error(f"Semble requires --blink pointing to the local {BLINK} snapshot")
    os.environ.update(HF_HUB_OFFLINE="1", SMART_READ_SQL_PARSER="regex")
    os.environ.pop("SMART_READ_EMBED", None)
    with tempfile.TemporaryDirectory(prefix="smart-read-v3-") as folder:
        work = Path(folder)
        os.environ.update(SEMBLE_CACHE_LOCATION=str(work / "semble"), SEMBLE_INDEX_WORKERS="0")
        sr, sha = engine(work, args.engine)
        if args.models:
            sr.CACHE.mkdir()
            (sr.CACHE / "models").symlink_to(args.models.resolve(), target_is_directory=True)
        if args.corpus:
            try:
                corpora = dict(corpora_at(args.corpus, args.split, continuation=args.continuation))
            except (OSError, ValueError, subprocess.CalledProcessError) as exc:
                parser.error(str(exc))
        else:
            cases = load_cases()
            corpora = {"legacy": (prepare_corpus(work, cases), cases)}
        rows, indexing = [], {}
        for repo, (root, cases) in corpora.items():
            repo_rows = []
            indexing[repo] = {}
            if args.mode.startswith(("rg-", "semble")):
                candidates = {}
                for file in sr.repo_files(root):
                    source = root / file
                    if source.is_symlink() or not source.is_file() or source.stat().st_size > sr.MAX_FILE_BYTES:
                        continue
                    raw = source.read_bytes()
                    if b"\0" not in raw[:4096]:
                        candidates[file] = len(raw.decode("utf-8", "replace").splitlines())
            else:
                with closing(sr.connect(root)) as db:
                    files, refresh = timed(sr.refresh, db, root)
                    vectors, embedding = 0, 0
                    if semantic:
                        local = sr.embedder
                        with patch.object(sr, "embedder", side_effect=lambda **_: local(local_files_only=True)):
                            vectors, embedding = timed(sr.embed_pending, db)
                    chunks, = db.execute("SELECT count(*) FROM chunks").fetchone()
                    if semantic and (not chunks or vectors != chunks):
                        raise RuntimeError(f"{repo}: expected complete fresh vector coverage, got {vectors}/{chunks}")
                    repo_rows = [trace(sr, db, root, case, args.mode) for case in cases]
                index_bytes = (sr.CACHE / f"{sr.cache_key(root)}-v{sr.INDEX_VERSION}.db").stat().st_size
                indexing[repo] = dict(files=files, chunks=chunks, vectors=vectors, refresh_ms=refresh,
                                      embedding_ms=embedding, index_bytes=index_bytes)
            if args.mode.startswith("semble"):
                from semble import SembleIndex
                from semble.types import ContentType

                scope = work / "scope" / repo
                for file in candidates:
                    dest = scope / file
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(root / file, dest)
                index, elapsed = timed(SembleIndex.from_path, scope, content=list(ContentType),
                                       model_path=str(args.blink.resolve()))
                indexing[repo]["semble_build_ms"] = elapsed
                indexing[repo]["semble_chunks"] = len(index.chunks)
            for i, case in enumerate(cases):
                if args.mode.startswith("semble"):
                    results, elapsed = timed(index.search, case["query"], top_k=K,
                                             alpha=0.0 if args.mode == "semble-bm25" else None)
                    spans = [(c.file_path, c.start_line, c.end_line) for c in (r.chunk for r in results)]
                elif args.mode.startswith("rg-"):
                    spans, elapsed = timed(ripgrep, sr, root, case, candidates, args.mode == "rg-normalized")
                else:
                    spans = repo_rows[i]["ranges"]
                row = repo_rows[i] if repo_rows else {**case, "ms": {"search": elapsed}, "ranges": spans,
                                                     "ranked": scores(spans, case), "hits": len(spans)}
                row["matched_budget"] = {n: scores(common_output(root, spans, n), case) for n in BUDGETS}
                rows.append(row)
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
        print(json.dumps({**report(rows), "indexing": indexing, "mode": args.mode, "engine": args.engine,
                          "engine_sha256": sha, "k": K, "platform": platform.platform(),
                          "python": platform.python_version(), "sqlite": sqlite3.sqlite_version,
                          "peak_rss_bytes": peak, "packages": {name: package(name) for name in
                            ("semble", "semble-grammars", "model2vec", "vicinity", "fastembed", "numpy")}}, indent=2))


if __name__ == "__main__":
    main()
