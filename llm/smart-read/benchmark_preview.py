"""Measure the built preview CLI against pinned W9/v2 and retained W49 controls."""
import argparse
import hashlib
import json
from math import ceil
import os
import platform
import re
import sqlite3
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from statistics import mean
from time import perf_counter

from benchmark import DATA, latency, package
from benchmark_joint_selection import matched_text
from benchmark_v3 import HERE, V2, budget_spans, corpora_at, scores
from benchmark_oracle import W9
from smart_read import CAP_NOTICE, cache_key
from smart_read_models import BLINK, JINA

RANGE = re.compile(r"^\[\d+\] (.+):(\d+)-(\d+)$", re.M)


def invoke(script, env, root, *args):
    cmd = [sys.executable, *script, *args]
    mac = sys.platform == "darwin"
    timer = ["/usr/bin/time", "-lp"] if mac else ["/usr/bin/time", "-f", "peak_kib=%M"]
    start = perf_counter()
    proc = subprocess.run([*timer, *cmd], cwd=root, env=env, capture_output=True, text=True)
    if proc.returncode:
        raise RuntimeError(proc.stderr)
    ms = (perf_counter() - start) * 1000
    peak = re.search(r"(\d+)\s+maximum resident set size" if mac else r"peak_kib=(\d+)", proc.stderr)
    return proc.stdout, dict(ms=ms, rss_bytes=int(peak[1]) * (1 if mac else 1024) if peak else None,
                             stderr="\n".join(line for line in proc.stderr.splitlines() if line.startswith("smart-read:")))


def state(cache, root, preview):
    file = cache / f"{cache_key(root)}-v2{preview}.db"
    with sqlite3.connect(file) as db:
        spans = list(db.execute("SELECT path,start,end FROM chunks ORDER BY id"))
    return dict(bytes=file.stat().st_size, chunks=len(spans), files=len({p for p, *_ in spans})), spans


def tails(samples):
    return latency(samples) | {"p99_ms": sorted(samples)[ceil(.99 * len(samples)) - 1]}


def summarize(rows):
    hits = [r for r in rows if r["ranked"]]
    return dict(ranked=mean(r["ranked"]["recall5"] for r in hits),
                matched=mean(r["matched"]["recall5"] for r in hits),
                native=mean(r["native"]["recall5"] for r in hits if "native" in r),
                ndcg=mean(r["ranked"]["ndcg10"] for r in hits),
                sets=sum(r["matched"].get("required5", 0) for r in hits),
                categories={c: {metric: mean(r[metric]["recall5"] for r in hits if r["category"] == c)
                                for metric in ("ranked", "matched", "native")}
                            for c in sorted({r["category"] for r in hits})},
                context={metric: mean(r[metric] for r in rows)
                         for metric in ("matched_bytes", "matched_tokens", "native_bytes", "native_tokens")},
                first_loss=dict(Counter(loss for r in rows for loss in r["loss"])),
                ranked_latency=tails([r["rank_process"]["ms"] for r in rows]),
                rendered_latency=tails([r["display_process"]["ms"] for r in rows]),
                peak_rss_bytes=max((r["display_process"]["rss_bytes"] or 0) for r in rows) or None)


def covers(spans, target):
    return any(p == target[0] and a <= target[1] <= target[2] <= b for p, a, b in spans)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus", "wheel", "blink", "jina", "raw", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    from tokenizers import Tokenizer

    tokenizer = Tokenizer.from_file(str(args.blink / "tokenizer.json"))
    tokenizer.no_padding()
    tokenizer.no_truncation()
    if args.output.exists():
        parser.error("choose a new output file")
    env = dict(os.environ, PYTHONPATH=str(args.wheel.resolve()), HF_HUB_OFFLINE="1",
               TOKENIZERS_PARALLELISM="false", SMART_READ_SQL_PARSER="regex", OPENBLAS_NUM_THREADS="1",
               SMART_READ_BLINK_DIR=str(args.blink.resolve()), SMART_READ_JINA_DIR=str(args.jina.resolve()))
    controls = json.loads((args.raw / "smart-read-w30-controls.json").read_text())
    interaction = json.loads((args.raw / "smart-read-w42-w43.json").read_text())
    history = json.loads((DATA / "v3/role-aware-retrieval-results.json").read_text())
    shas = {name: hashlib.sha256((args.raw / name).read_bytes()).hexdigest()
            for name in ("smart-read-w30-controls.json", "smart-read-w42-w43.json")}
    if (shas["smart-read-w30-controls.json"] != history["w42_w43"]["control_sha256"]
            or shas["smart-read-w42-w43.json"] != history["raw_artifacts"]["smart-read-w42-w43.json"]):
        raise ValueError("not the pinned W39/W49 research controls")
    old_balanced = {r["id"]: r["arms"]["identifier-tier"]["ranges"] for r in controls["rows"]}
    old_quality = {r["id"]: r for r in interaction["rows"]["fp32"]}
    old_half = {r["id"]: r for r in interaction["rows"]["fp16"]}
    rows, builds, parity, repeat, edits = {}, {}, [], {}, {}
    with tempfile.TemporaryDirectory(prefix="smart-read-w59-") as scratch:
        work = Path(scratch).resolve()
        arms = {"lexical": (["-m", "smart_read"], ("--lexical",), "")}
        for label, revision in (("v2", V2), ("w9", W9)):
            script = work / f"{label}.py"
            script.write_bytes(subprocess.check_output(["git", "-C", HERE, "show", f"{revision}:llm/smart-read/smart_read.py"]))
            arms[label] = ([str(script)], ("--lexical",), "")
        for name, scope in (("balanced", ()), ("quality", ()), ("shell", ("--shell-scope",)),
                            ("evidence", ("--evidence",))):
            profile = "quality" if name == "quality" else "balanced"
            arms[name] = (["-m", "smart_read"], ("--profile", profile, *scope), "-preview1" if name != "shell" else "-preview1-shell")
        rows = {arm: [] for arm in arms}
        for repo, (original, cases) in corpora_at(args.corpus, "dev", continuation=True):
            root = work / repo
            subprocess.run(["git", "clone", "--shared", "--quiet", str(original), str(root)], check=True, capture_output=True)
            build, spans, source, caches = {}, {}, {}, {}
            for arm, (script, flags, suffix) in arms.items():
                if arm == "shell" and repo != "bats-core":
                    continue
                if arm == "evidence":
                    caches[arm], spans[arm] = caches["balanced"], spans["balanced"]
                    continue
                caches[arm] = cache = work / arm
                local = dict(env, SMART_READ_CACHE=str(cache))
                if arm in ("lexical", "v2", "w9"):
                    _, cold = invoke(script, local, root, "search", cases[0]["query"], *flags, "-k", "10", "--max-tokens", "1024")
                    warm_out, warm = invoke(script, local, root, "search", cases[0]["query"], *flags, "-k", "10", "--max-tokens", "1024")
                else:
                    _, cold_search = invoke(script, dict(env, SMART_READ_CACHE=str(work / f"without-{arm}-cache")),
                                            root, "search", cases[0]["query"], *flags, "--max-tokens", "1024")
                    cold_out, cold = invoke(script, local, root, "index", *flags)
                    warm_out, warm = invoke(script, local, root, "index", *flags)
                    cold["output"], warm["output"] = cold_out, warm_out
                    cold["search_before_index"] = cold_search
                space, spans[arm] = state(cache, root, suffix)
                build[arm] = dict(cold=cold, noop=warm, **space)
            builds[repo] = build
            for arm in spans:
                for p, _, _ in spans[arm]:
                    if p not in source:
                        source[p] = (root / p).read_text(errors="replace").splitlines()
            for i, case in enumerate(cases):
                names = list(caches)
                offset = i % len(names)
                for arm in names[offset:] + names[:offset]:
                    script, flags, _ = arms[arm]
                    local = dict(env, SMART_READ_CACHE=str(caches[arm]))
                    command = ("search", case["query"], *flags, "-k", "10", "--diagnostics")
                    out, rank_time = invoke(script, local, root, *command, "--ranges-only")
                    native, render_time = invoke(script, local, root, *command, "--max-tokens", "1024")
                    if arm in ("balanced", "quality", "shell", "evidence") and "effective=" + ("quality" if arm == "quality" else "balanced") not in rank_time["stderr"]:
                        raise RuntimeError(f"{arm} did not execute: {rank_time}")
                    ranked = [(p, int(a), int(b)) for p, a, b in RANGE.findall(out)]
                    shown, match = matched_text(ranked, source, 4096)
                    prefix = [(p, a, min(b, a + 39)) for p, a, b in ranked]
                    loss = [next((stage for stage, seq in (("not-indexed", spans[arm]), ("not-ranked@5", ranked[:5]),
                                                           ("line-cap", prefix[:5]), ("byte-cap", shown[:5]))
                                  if not covers(seq, target)), "displayed") for target in case["targets"]]
                    rows[arm].append(dict(id=case["id"], repo=repo, category=case["category"], ranges=ranked,
                                          ranked=scores(ranked, case), matched=scores(shown, case), matched_spans=shown,
                                          native=scores(budget_spans(native.rstrip("\n"), CAP_NOTICE), case),
                                          matched_bytes=len(match.encode()), native_bytes=len(native.encode()),
                                          matched_tokens=len(tokenizer.encode(match, add_special_tokens=False).ids),
                                          native_tokens=len(tokenizer.encode(native, add_special_tokens=False).ids),
                                          loss=loss, rank_process=rank_time, display_process=render_time))
                    if i == 0 and arm in ("lexical", "balanced", "quality"):
                        repeat[f"{repo}/{arm}"] = []
                        for _ in range(3):
                            again, sample = invoke(script, local, root, *command, "--max-tokens", "1024")
                            assert again == native
                            repeat[f"{repo}/{arm}"].append(sample)
                    if arm == "quality":
                        fp = old_quality[case["id"]]["profiles"]["30"]
                        full, half = old_quality[case["id"]]["values"], old_half[case["id"]]["values"]
                        boost = next(r["boost"] for r in controls["rows"] if r["id"] == case["id"])
                        head = next(r["traces"]["identifier-tier"]["fused"][:30] for r in controls["rows"] if r["id"] == case["id"])
                        def order(values):
                            values = {c: 2 * bool(boost.get(str(c))) + .5 * values[str(c)] + .5 / (1 + j / 30)
                                      for j, c in enumerate(head)}
                            return sorted(head, key=lambda c: (-values[c], c))
                        full_order, half_order = order(full), order(half)
                        parity.append(dict(id=case["id"], ranges=ranked == [tuple(x) for x in fp["ranges"]],
                                           fp16_order=full_order == half_order, fp16_top10=full_order[:10] == half_order[:10],
                                           max_drift=max(abs(full[str(c)] - half[str(c)]) for c in head)))
                    elif arm == "balanced":
                        parity.append(dict(id=case["id"], balanced_ranges=ranked == [tuple(x) for x in old_balanced[case["id"]]]))
            file = root / "smart_read_preview_probe.py"
            edits[repo] = {}
            for value in (111, 222):
                file.write_text(f"def smartReadPreviewProbe(): return {value}\n")
                for arm in ("lexical", "balanced", "quality"):
                    script, flags, _ = arms[arm]
                    local = dict(env, SMART_READ_CACHE=str(caches[arm]))
                    if arm == "lexical":
                        out, sample = invoke(script, local, root, "search", "smartReadPreviewProbe", *flags)
                        assert f"return {value}" in out
                    else:
                        out, sample = invoke(script, local, root, "index", *flags)
                        sample["output"] = out
                        assert "blink: 1 passages indexed" in out and (
                            arm != "quality" or "jina: 1 passages indexed" in out)
                    edits[repo].setdefault(arm, []).append(sample)
            print(repo, "complete", file=sys.stderr, flush=True)
    result = dict(wheel_sha256=hashlib.sha256(args.wheel.read_bytes()).hexdigest(),
                  host=platform.platform(), python=platform.python_version(), blink=BLINK, jina=JINA,
                  packages={name: package(name) for name in ("numpy", "fastembed", "onnxruntime", "tokenizers", "model2vec")},
                  controls=shas,
                  summaries={arm: summarize(group) for arm, group in rows.items()},
                  build=builds, incremental=edits, repeated=repeat, parity=parity, queries=rows)
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
