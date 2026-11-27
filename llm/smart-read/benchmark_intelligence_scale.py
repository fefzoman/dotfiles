"""W38 lexical CLI controls on real, pinned development corpora; no reserve option."""

import argparse
import hashlib
import json
import os
import platform
import random
import resource
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

from benchmark import timed
from benchmark_oracle import W9
from benchmark_scale import samples
from benchmark_v3 import V2, corpora_at, engine

SEED = "smart-read-w38-v1"
SHELLCHECK = "400706c352ba5fc306d93a5266e47901a47868e0"


def shellcheck_scope(sr, root):
    git = ["git", "-C", str(root)]
    if (subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != SHELLCHECK
            or subprocess.check_output([*git, "status", "--porcelain", "--untracked-files=all"])):
        raise ValueError("expected clean pinned ShellCheck checkout")
    tracked = set(subprocess.check_output([*git, "ls-files", "-z"], text=True).rstrip("\0").split("\0"))
    scope = set(sr.repo_files(root))
    implementation = {p for p in tracked if p.endswith(".hs")}
    return dict(revision=SHELLCHECK, tracked=len(tracked), in_scope=len(tracked & scope),
                haskell=len(implementation), haskell_in_scope=len(implementation & scope))


def measure(work, corpus, rounds, shellcheck=None):
    rng = random.Random(SEED)
    modules = {}
    for revision in (V2, W9):
        directory = work / revision
        directory.mkdir()
        sr, sha = engine(directory, revision)
        modules[revision] = directory / "engine.py", sha
    scope = shellcheck_scope(sr, shellcheck) if shellcheck else None

    def query(revision, root, cache, q, *, require_marker=None):
        output, ms = timed(subprocess.check_output,
                           [sys.executable, modules[revision][0], "search", "--lexical", "-k", "10",
                            "--max-tokens", "1024", "--", q],
                           cwd=root, env={**os.environ, "TMPDIR": str(work), "SMART_READ_CACHE": str(cache),
                                          "SMART_READ_SQL_PARSER": "regex", "HF_HUB_OFFLINE": "1"})
        if require_marker is not None and (b"w38_scratch_source_marker.py:" in output) != require_marker:
            raise ValueError("unexpected scratch marker visibility")
        return dict(ms=ms, bytes=len(output), sha256=hashlib.sha256(output).hexdigest())

    rows, indexes, updates = [], {}, {}
    for repo, (root, cases) in corpora_at(corpus, "dev", continuation=True):
        cold = rng.sample(cases, min(4, len(cases)))
        warm = cases * rounds
        rng.shuffle(warm)
        for condition, group in (("cold_new_index", cold), ("warm_index", warm)):
            revisions = list(modules)
            rng.shuffle(revisions)
            for i, case in enumerate(group):
                arm = {}
                for revision in revisions if i % 2 == 0 else reversed(revisions):
                    cache = work / revision / repo
                    if condition == "cold_new_index" and i:
                        cache = cache.with_name(f"{repo}-{i}")
                    arm[revision] = query(revision, root, cache, case["query"])
                rows.append(dict(repo=repo, id=case["id"], condition=condition, arms=arm))
        indexes[repo] = {}
        for revision in modules:
            db, = (work / revision / repo).glob("*.db")
            with closing(sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True)) as conn:
                files, = conn.execute("SELECT count(*) FROM files").fetchone()
                chunks, = conn.execute("SELECT count(*) FROM chunks").fetchone()
            indexes[repo][revision] = dict(files=files, chunks=chunks, sqlite_bytes=db.stat().st_size)

        clone = work / ("incremental-" + repo)
        subprocess.run(["git", "clone", "--quiet", "--shared", "--no-checkout", "--", root, clone], check=True)
        subprocess.run(["git", "-C", clone, "checkout", "--quiet", "--detach", "HEAD"], check=True)
        marker = clone / "w38_scratch_source_marker.py"
        with marker.open("x", encoding="utf-8") as stream:
            stream.write("def w38_first_marker():\n    return False\n")
        for revision in modules:
            query(revision, clone, work / revision / clone.name, "w38_first_marker", require_marker=True)
        marker.write_text("def w38_other_marker():\n    return False\n", encoding="utf-8")
        updates[repo] = {revision: query(revision, clone, work / revision / clone.name, "w38_other_marker",
                                         require_marker=True)
                         for revision in modules}
        marker.unlink()
        for revision in modules:
            query(revision, clone, work / revision / clone.name, "w38_other_marker", require_marker=False)
    stats = {}
    for repo in indexes:
        stats[repo] = {condition: {revision: samples([r["arms"][revision]["ms"] for r in rows
                         if r["repo"] == repo and r["condition"] == condition]) for revision in modules}
                       for condition in ("cold_new_index", "warm_index")}
    return dict(rows=rows, stats=stats, indexes=indexes, incremental=updates, shellcheck_scope_only=scope,
                host=platform.platform(),
                python=sys.version, sqlite=sqlite3.sqlite_version, seed=SEED, warm_rounds=rounds,
                engine_sha256={rev: data[1] for rev, data in modules.items()},
                largest_child_peak_rss_bytes=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss *
                (1 if sys.platform == "darwin" else 1024))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--shellcheck", type=Path, help="pinned non-reserve ShellCheck checkout for scope audit")
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")
    with tempfile.TemporaryDirectory(prefix="smart-read-w38-") as temp:
        print(json.dumps(measure(Path(temp), args.corpus, args.rounds, args.shellcheck)))


if __name__ == "__main__":
    main()
