"""Focused tests for development-only review, retrieval and source integrity."""

import hashlib
import os
import shutil
import subprocess
from collections import OrderedDict
from unittest.mock import patch

import pytest

import smart_read as sr
from benchmark_intelligence import snapshot
from benchmark_joint import shell_blocks, shell_scope_paths
from benchmark_review import SEED, source_reader, validate_packet, validate_submission
from benchmark_role_evidence import candidate_facts, reviewed_coverage, role_features
from benchmark_role_interaction import decide_depth, fetch_lru, int8, maxsim, rerank


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()


def test_review_uses_pinned_blob_and_validates_alternative_spans(tmp_path):
    root = tmp_path / "r"
    root.mkdir()
    git(root, "init", "-q")
    raw = b"def run():\n    return 1\n"
    path = root / "real.py"
    path.write_bytes(raw)
    (root / "alias.py").symlink_to(path.name)
    git(root, "add", ".")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "test")
    rev = git(root, "rev-parse", "HEAD")
    manifest = {"r": dict(family="family", revision=rev)}
    _, span = source_reader(tmp_path, manifest)
    source = dict(path=path.name, start=1, end=2, source_sha256=hashlib.sha256(raw).hexdigest())
    item = dict(schema=SEED, item="a" * 64, query_id="q", repo="r", query="find run", **source)
    path.write_bytes(b"stale")
    items, queries, _ = validate_packet([item], span)
    with pytest.raises(ValueError, match="non-blind"):
        validate_packet([item | {"rank": 1}], span)
    with pytest.raises(ValueError, match="duplicate"):
        validate_packet([item, item | {"item": "b" * 64}], span)
    with pytest.raises(ValueError, match="not a pinned regular source file"):
        span("r", source | {"path": "alias.py"})
    with pytest.raises(ValueError, match="source mismatch"):
        span("r", source | {"source_sha256": "bad"})
    reviewer = dict(query_id="q", reviewer="reviewer-1", family="family", revision=rev, reason="synthetic")
    judgment = dict(**reviewer, item=item["item"], label="direct", range=source, sufficient_as_shown=True,
                    uncertain=False, roles=["implementation"], minimum_spans=[source])
    alternative = dict(**reviewer, status="answerable", scope="repo", alternatives=[
        dict(required={"implementation": [source]}, optional={}, relationships=[])])
    result = validate_submission([judgment, alternative], items, queries, manifest, span)
    assert (result["item_judgments"], result["query_judgments"]) == (1, 1)
    with pytest.raises(ValueError, match="invalid required/optional roles"):
        bad = dict(required={"not-a-role": [source]}, optional={}, relationships=[])
        validate_submission([alternative | {"alternatives": [bad]}], items, queries, manifest, span)


def test_research_shell_scope_is_opt_in_and_keeps_refresh_guards(tmp_path):
    git(tmp_path, "init", "-q")
    contents = {"runner": "#!/usr/bin/env bash\nentry() { :; }\n", "test.bats": "@test sample {\n  false\n}\n",
                "plain": "not a shell source\n", "normal.sh": "echo hi\n", "big.bats": "x" * (sr.MAX_FILE_BYTES + 1)}
    for path, body in contents.items():
        (tmp_path / path).write_text(body)
    (tmp_path / "link.bats").symlink_to("normal.sh")
    git(tmp_path, "add", ".")
    (tmp_path / ".gitignore").write_text("ignored.bats\n")
    (tmp_path / "ignored.bats").write_text("excluded\n")
    fixed = set(sr.repo_files(tmp_path))
    additions = shell_scope_paths(sr, tmp_path)
    assert set(additions) == {"runner", "test.bats", "big.bats", "link.bats"}
    with sr.connect(tmp_path, memory=True) as db, patch.object(sr, "repo_files", return_value=sorted(fixed | set(additions))):
        sr.refresh(db, tmp_path)
        files = dict(db.execute("SELECT path,text FROM chunks"))
        assert files["test.bats"] == contents["test.bats"].rstrip("\n")
        assert "runner" in files and not {"big.bats", "link.bats", "ignored.bats"} & files.keys()
        assert sr.refresh(db, tmp_path) == 0
        (tmp_path / "test.bats").unlink()
        sr.refresh(db, tmp_path)
        assert not db.execute("SELECT 1 FROM chunks WHERE path='test.bats'").fetchone()


def test_maxsim_batch_quantization_empty_and_cache_eviction():
    np = pytest.importorskip("numpy")
    q = np.eye(3, dtype=np.float32)
    vs = {1: -q[:2], 2: q[:0], 3: -q[:1], 4: np.zeros_like(q)}
    plain = maxsim(q, vs)
    assert maxsim(q, vs, batched=True) == plain
    assert maxsim(q[:0], vs, batched=True) == dict.fromkeys(vs, 0.)
    assert plain[3] < 0
    data = np.array([[.28482, -.33325, .88769], [0, 0, 0]], dtype=np.float32)
    packed, scale = int8(data)
    np.testing.assert_allclose(packed * scale, data, atol=.004)

    def make_vectors(_, ids, chunks):
        for cid in ids:
            yield cid, (q[:1] * chunks[cid], [True])

    with patch("benchmark_role_interaction.passage", make_vectors):
        cache = OrderedDict()
        _, used, misses, evicted = fetch_lru(cache, 0, None, [1, 2], {1: 1, 2: 2}, q[:1].nbytes)
        assert (used, misses, evicted, list(cache)) == (q[:1].nbytes, 2, 1, [2])
        result, used, misses, evicted = fetch_lru(cache, used, None, [2, 1], {1: 1}, q[:1].nbytes)
        assert (misses, evicted, list(result)) == (1, 1, [2, 1])
        assert result[2][0, 0] == 2
        changed, *_ = fetch_lru(OrderedDict(), 0, None, [2], {2: 3}, q[:1].nbytes)
        assert changed[2][0, 0] == 3


@pytest.mark.skipif(not shutil.which("ast-grep"), reason="optional research Bash parser")
def test_shell_child_ranges_keep_source_and_fall_back_on_parse_error():
    path = "runner"
    text = "#!/bin/bash\n" + "note=1\n" * 40 + "while true; do\n  printf '%s' café\n  break\ndone\n"
    parents = sr.chunk_file(path, text)
    children = shell_blocks(sr, path, text, parents)
    assert children[:len(parents)] == parents
    assert (children[-1].start, children[-1].end, children[-1].text) == (
        42, 45, "\n".join(text.splitlines()[41:45]))
    bad = "if then else fi\n" + text
    parents = sr.chunk_file(path, bad)
    assert shell_blocks(sr, path, bad, parents) == parents


def test_depth_preserves_suffix_and_does_not_lock_ambiguous_identifier():
    base = [2, 1, 3, 4]
    hits = dict(lex=[2, 1], tri=[2, 1], blink=[2])
    chunks = {c: ("p", 1, 1, name) for c, name in zip(base, ("find_first", "find_other", "x", "y"))}
    assert decide_depth(sr, "find", base, {"channels": hits, "boost": {}}, chunks) == (20, None)
    assert decide_depth(sr, "find", base, {"channels": hits, "boost": {"2": .01}}, chunks) == (10, 2)
    scores = {1: 1.0, 2: 0.0}
    assert rerank(base, scores, 2, {})[0] == [1, 2, 3, 4]
    assert rerank(base, scores, 2, {}, 2)[0] == base


def test_isolated_replay_rejects_source_edited_at_original_size_and_mtime(tmp_path):
    git(tmp_path, "init", "-q")
    source = tmp_path / "a.py"
    raw = b"x = 1\n"
    source.write_bytes(raw)
    with sr.connect(tmp_path, memory=True) as db:
        sr.refresh(db, tmp_path)
        import json

        catalog = {str(cid): [path, start, end, symbol, json.loads(parts)] for cid, path, start, end, symbol, parts
                   in db.execute("SELECT id,path,start,end,symbol,segments FROM chunks")}
        recorded = dict(chunk_ids=catalog, source_hashes={source.name: hashlib.sha256(raw).hexdigest()})
        assert snapshot(sr, db, tmp_path, recorded)[1][source.name] == ["x = 1"]
        old = source.stat()
        source.write_bytes(b"x = 2\n")
        os.utime(source, ns=(old.st_atime_ns, old.st_mtime_ns))
        with pytest.raises(ValueError, match="snapshot changed"):
            snapshot(sr, db, tmp_path, recorded)


def test_role_prefix_preserves_contiguous_guards_and_rejects_cross_alternative_union():
    lines = ["@wrapped", "def lookup(key):", "    if not key:", "        return None",
             "    init = normalize(key)", "    if key:", "        return query(", "            init,", "        )"]
    facts = {"a.py": candidate_facts(lines, "a.py"), "bad.py": candidate_facts(["def ?"], "bad.py"),
             "m.sql": candidate_facts(["with source as (select 1) select * from source"], "m.sql")}
    chunks = {1: ("a.py", 1, 9), 2: ("a.py", 7, 9), 3: ("bad.py", 1, 1), 4: ("m.sql", 1, 1)}
    result = role_features(sr, "where is query called", [1, 2, 3, 4], chunks, facts, {})
    assert result["matches"][1] == [["caller", "call-syntax", "query", ["a.py", 7, 9], ["a.py", 1, 9]]]
    assert result["matches"][2][0][-1] is None
    assert result["matches"][3] is result["matches"][4] is None

    def span(p, a, b):
        return dict(path=p, start=a, end=b)

    options = [dict(required={"caller": [span("a.py", 1, 9)], "implementation": [span("b.py", 1, 5)]}),
               dict(required={"caller": [span("c.py", 1, 3)], "implementation": [span("d.py", 1, 6)]})]
    assert reviewed_coverage([("a.py", 1, 9), ("d.py", 1, 6)], options) == (.5, False)
    assert reviewed_coverage([("a.py", 7, 9), ("b.py", 1, 5)], options) == (.5, False)
    assert reviewed_coverage([("a.py", 1, 9), ("b.py", 1, 5)], options) == (1., True)
