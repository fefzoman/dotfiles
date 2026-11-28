import json
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

import smart_read as sr
import smart_read_preview as p


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args], text=True).strip()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    root = tmp_path.resolve() / "repo"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.invalid")
    monkeypatch.setattr(sr, "CACHE", tmp_path / "cache")
    return root


@pytest.fixture
def fake_models(monkeypatch):
    identities = {"blink": "one", "jina": "two"}
    used = []
    monkeypatch.setattr(p, "assets", lambda name: (identities[name], None, {}))

    def model(name, _):
        used.append(name)
        return lambda texts: [np.ones(256, dtype=np.float32) / 16 if name == "blink"
                              else np.ones((2, 768), dtype=np.float32) / np.sqrt(768) for _ in texts]

    monkeypatch.setattr(p, "encoder", model)
    return identities, used


def call(db, root, command, profile="quality", **kwargs):
    args = dict(command=command, profile=profile, shell_scope=False, path=None, diagnostics=True,
                query="runUnique", k=5, ranges_only=False, max_tokens=1024, evidence=False)
    return p.run(db, root, SimpleNamespace(**(args | kwargs)))


def test_refresh_model_parser_and_corruption(repo, fake_models, capsys, monkeypatch):
    path = repo / "tool.py"
    path.write_text("def runUnique(): return 11\n")
    (repo / "query.sql").write_text("select 1;\n")
    identities, used = fake_models
    with closing(sr.connect(repo, namespace=p.SCHEMA)) as db:
        assert call(db, repo, "index") == 0
        assert "jina: 2 passages indexed" in capsys.readouterr().out
        assert call(db, repo, "index") == 0
        assert "jina: 0 passages indexed" in capsys.readouterr().out
        assert used == ["blink", "jina"]
        call(db, repo, "search")
        out = capsys.readouterr()
        assert "effective=quality" in out.err and "return 11" in out.out
        assert used[-2:] == ["blink", "jina"]

        with db:
            db.execute("UPDATE preview_vectors SET data=zeroblob(length(data)) WHERE kind='jina'")
        call(db, repo, "search")
        out = capsys.readouterr()
        assert "effective=balanced" in out.err and "corrupt" in out.err
        call(db, repo, "index")
        assert "jina: 2 passages indexed" in capsys.readouterr().out

        identities["blink"] = "different-tokenizer"
        call(db, repo, "search")
        assert "effective=lexical" in capsys.readouterr().err
        call(db, repo, "index")
        assert "blink: 2 passages indexed" in capsys.readouterr().out

        stat = path.stat()
        path.write_text("def runUnique(): return 22\n")
        os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        call(db, repo, "search")
        out = capsys.readouterr()
        assert "effective=lexical" in out.err and "return 22" in out.out and "return 11" not in out.out
        assert db.execute("SELECT count(*) FROM preview_vectors").fetchone() == (2,)
        call(db, repo, "index")
        assert "blink: 1 passages indexed" in capsys.readouterr().out
        monkeypatch.setattr(sr, "sql_parser_identity", lambda: "new-parser")
        call(db, repo, "index")
        assert "blink: 1 passages indexed" in capsys.readouterr().out

        path.rename(repo / "other.py")
        call(db, repo, "index")
        assert "blink: 1 passages indexed" in capsys.readouterr().out
        (repo / "other.py").unlink()
        call(db, repo, "status")
        assert "blink=1/1" in capsys.readouterr().out
        assert db.execute("SELECT count(*) FROM preview_vectors").fetchone() == (2,)


def test_branches_and_worktree_do_not_reuse_cached_edges(repo, fake_models, capsys):
    (repo / "impl.py").write_text("def executeJob():\n    return 1\n")
    (repo / "consumer.py").write_text("from impl import executeJob\nassert executeJob()\n")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "base")
    base = git(repo, "rev-parse", "HEAD")
    git(repo, "switch", "-qc", "alternate")
    (repo / "impl.py").write_text("def otherJob():\n    return 2\n")
    git(repo, "commit", "-qam", "different binding")
    git(repo, "switch", "--detach", "-q", base)
    second = repo.parent / "second"
    git(repo, "worktree", "add", "--detach", "-q", str(second), "alternate")
    with closing(sr.connect(repo, namespace=p.SCHEMA)) as db:
        call(db, repo, "index", "balanced")
        seal, = db.execute("SELECT value FROM meta WHERE key='preview-graph'").fetchone()
        assert [row[2:] for row in json.loads(seal)] == [["python-import", "consumer.py", 1, "impl.py", 1]]
        with closing(sr.connect(second, namespace=p.SCHEMA)) as independent:
            call(independent, second, "status", "balanced")
            assert "blink=0/2" in capsys.readouterr().out
        git(repo, "switch", "-q", "alternate")
        call(db, repo, "search", "balanced", query="which source tests executeJob")
        out = capsys.readouterr()
        assert "effective=lexical" in out.err and "return 1" not in out.out
        assert db.execute("SELECT value FROM meta WHERE key='preview-graph'").fetchone() is None
        call(db, repo, "index", "balanced")
        assert db.execute("SELECT value FROM meta WHERE key='preview-graph'").fetchone() == (b"[]",)
        git(repo, "switch", "--detach", "-q", base)
        call(db, repo, "index", "balanced")
        assert db.execute("SELECT value FROM meta WHERE key='preview-graph'").fetchone() == (seal,)
    with closing(sr.connect(repo)) as legacy:
        assert "preview_vectors" not in {row[0] for row in legacy.execute("SELECT name FROM sqlite_schema")}


def test_shell_discovery_is_tracked_guarded_and_source_faithful(repo, capsys):
    (repo / "runs").write_bytes("#!/usr/bin/env -S bash -e\r\nprintf '%s' 'café' <<< word\r\n".encode())
    (repo / "test.bats").write_text("@test \"setup\" {\n  false\n}\n")
    (repo / "nonshell").write_text("#!/usr/bin/python # mention bash\n")
    (repo / "oversized").write_text("#!/bin/bash " + "x" * 250 + "\n")
    (repo / "malformed").write_text("#!/bin/sh\nif [ broken\n")
    git(repo, "add", ".")
    (repo / "untracked").write_text("#!/bin/sh\nsecret\n")
    (repo / ".gitignore").write_text("ignored.bats\n")
    (repo / "ignored.bats").write_text("should_not_read\n")
    (repo / "link.bats").symlink_to(repo / "test.bats")
    git(repo, "add", "link.bats")
    assert set(p.snapshot(repo, True)) == {"runs", "test.bats", "malformed", ".gitignore"}
    assert set(p.snapshot(repo, False)) == {".gitignore"}
    with closing(sr.connect(repo, namespace=p.SCHEMA + "-shell")) as db:
        call(db, repo, "search", None, query="café", shell_scope=True)
        out = capsys.readouterr()
        assert "runs:1-2" in out.out and "café" in out.out and "<<< word" in out.out
        ranges = db.execute("SELECT start,end FROM chunks WHERE path='runs'").fetchall()
        assert ranges == [(1, 2)]


def test_experimental_evidence_discovers_linked_assertion_not_wrong_consumer(repo, fake_models):
    (repo / "impl.py").write_text("def executeJob():\n    return 1\n")
    (repo / "wrong.py").write_text("from impl import executeJob\nassert other()\nvalue = other.executeJob\n")
    (repo / "correct.py").write_text("from impl import executeJob as run\n\n"
                                    "def verify(flag):\n    if flag:\n        return\n"
                                    "    assert run(\n    )\n    value = run.__name__\n")
    (repo / "aaa.py").write_text("from impl import executeJob\ndef verify(executeJob):\n    assert executeJob()\n")
    (repo / "unrelated.py").write_text("from another import executeJob\nassert executeJob()\n")
    with closing(sr.connect(repo, namespace=p.SCHEMA)) as db:
        call(db, repo, "index", "balanced")
        assert p.load_graph(db, p.graph_key(db))
        current = p.snapshot(repo, False)
        anchor, = db.execute("SELECT id FROM chunks WHERE path='impl.py'").fetchone()
        ranked, trace = p.evidence(db, repo, current, "which test verifies executeJob", [anchor])
        assert trace == ("impl.py", 1, "correct.py", 1, "verification", 6, 7, True)
        assert len(ranked) == 2
        assert p.evidence(db, repo, current, "who reads executeJob", [anchor])[1] == (
            "impl.py", 1, "correct.py", 1, "consumer", 8, 8, True)
        assert p.evidence(db, repo, current, "executeJob", [anchor]) == ([anchor], None)
        with db:
            db.execute("UPDATE meta SET value=zeroblob(length(value)) WHERE key='preview-graph'")
        db.execute("DROP TABLE edges")
        assert not p.load_graph(db, p.graph_key(db))


def test_interrupted_writer_and_lock_contention(repo, fake_models, capsys):
    (repo / "source.py").write_text("def important(): return 1\n")
    with closing(sr.connect(repo, namespace=p.SCHEMA)) as db:
        call(db, repo, "index", "balanced")
    dbpath = next(sr.CACHE.glob("*-preview1.db"))
    lock = sr.CACHE / f"{sr.cache_key(repo)}{p.SCHEMA}.indexing"
    program = (
        "import fcntl,sqlite3,sys,time; lock=open(sys.argv[1],'a'); fcntl.flock(lock,fcntl.LOCK_EX); "
        "db=sqlite3.connect(sys.argv[2]); db.execute('DELETE FROM preview_vectors'); "
        "print('locked',flush=True); time.sleep(30)"
    )
    cli = [sys.executable, str(Path(sr.__file__).resolve()), "search", "important"]
    env = dict(os.environ, SMART_READ_CACHE=str(sr.CACHE), SMART_READ_BLINK_DIR="")
    with subprocess.Popen([sys.executable, "-c", program, lock, dbpath], stdout=subprocess.PIPE, text=True) as proc:
        try:
            assert proc.stdout.readline().strip() == "locked"
            contender = subprocess.run([*cli, "--profile", "balanced"], cwd=repo, env=env, capture_output=True, text=True)
            assert contender.returncode == 1 and "index in use" in contender.stderr and not contender.stdout
            legacy = subprocess.run([*cli, "--lexical"], cwd=repo, env=env, capture_output=True, text=True)
            assert legacy.returncode == 0 and "source.py" in legacy.stdout
            with closing(sqlite3.connect(dbpath)) as reader:
                assert reader.execute("SELECT count(*) FROM preview_vectors").fetchone() == (1,)
        finally:
            proc.kill()
            proc.wait()
    with closing(sr.connect(repo, namespace=p.SCHEMA)) as db:
        call(db, repo, "index", "balanced")
        assert "blink: 0 passages indexed" in capsys.readouterr().out


def test_quality_bounded_head_and_direct_match_tier(repo, fake_models):
    for i in range(p.DEPTH + 2):
        (repo / f"file{i:02}.py").write_text(f"def target{i}(): return {i}\n")
    with closing(sr.connect(repo, namespace=p.SCHEMA)) as db:
        call(db, repo, "index")
        base = [row[0] for row in p.catalog(db)]
        assert p.quality_rank(db, "target", base, {base[10]: sr.DEFINITION_BOOST}) == [
            base[10], *base[:10], *base[11:]]
        with db:
            db.execute("DELETE FROM preview_vectors WHERE kind='jina' AND cid=?", (base[-1],))
        assert p.quality_rank(db, "target", base, {}) == base
        with db:
            db.execute("DELETE FROM preview_vectors WHERE kind='jina' AND cid=?", (base[p.DEPTH - 1],))
        with pytest.raises(sr.EmbeddingError, match="depth-30 head"):
            p.quality_rank(db, "target", base, {})


def test_preview_binds_worktree_and_rejects_changed_excerpt(repo, fake_models):
    path = repo / "task.py"
    path.write_text("def work(): return 1\n")
    with closing(sr.connect(repo, namespace=p.SCHEMA)) as db:
        call(db, repo, "index", "balanced")
        with pytest.raises(sr.EmbeddingError, match="another worktree"):
            p.open_preview(db, repo.parent / "other")
        snapshot = p.snapshot(repo, False)
        hits = sr.unique_hits(db, [1], 1)
        path.write_text("def work(): return 2\n")
        with pytest.raises(sr.EmbeddingError, match="source changed"):
            p.verify_hits(db, repo, snapshot, hits)


@pytest.mark.parametrize("mode", ["--lexical", "--semantic"])
def test_incompatible_mode_fails_before_discovery(repo, mode):
    cmd = [sys.executable, sr.__file__, "search", "query", "--profile", "balanced", mode]
    out = subprocess.run(cmd, cwd=repo, capture_output=True, text=True)
    assert out.returncode == 2 and "--profile requires hybrid" in out.stderr
