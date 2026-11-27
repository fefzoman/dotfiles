#!/usr/bin/env python3
"""Model-free checks: chunking, identifier splitting, lexical retrieval, fusion."""

import contextlib
import fcntl
import hashlib
import io
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import smart_read as sr

CLI = [sys.executable, "-c", f"import sys; sys.path.insert(0, {str(Path(sr.__file__).parent)!r}); "
       "import smart_read as sr; "
       "sr.embedder = lambda **kw: (_ for _ in ()).throw(AssertionError('models disabled in CLI tests')); "
       "sys.exit(sr.main())"]

PYTHON = '''import os


def refresh_token(session):
    return session.renew()


class TokenStore:
    def load(self):
        return os.environ["TOKEN"]
''' + "\n".join(f"    def helper_{i}(self):\n        return {i}\n" for i in range(40))

SQL = "with spend as (\n  select * from raw\n)\nselect * from spend\n\ncreate table facebook_spend as select 1\n"


class SmartReadTest(unittest.TestCase):
    def test_cli_modes_are_exclusive_and_hybrid_preserves_the_default(self):
        def search(*flags):
            return subprocess.run([*CLI, "search", "refresh_token", *flags], cwd=self.root,
                                  capture_output=True, text=True)

        default, hybrid = search(), search("--hybrid", "--diagnostics")
        self.assertEqual((default.returncode, hybrid.returncode), (0, 0))
        self.assertEqual(default.stdout, hybrid.stdout)
        self.assertEqual(default.stderr, "")
        self.assertIn("requested=hybrid effective=lexical semantic=missing", hybrid.stderr)
        semantic = search("--semantic", "--diagnostics")
        self.assertEqual(semantic.returncode, 0)
        self.assertIn("No semantic matches: missing", semantic.stdout)
        self.assertNotIn("[1]", semantic.stdout)
        self.assertIn("requested=semantic effective=none", semantic.stderr)
        self.assertEqual(search("--lexical", "--semantic").returncode, 2)

    def test_lexical_search_works_when_cache_is_not_writable(self):
        with patch.object(sr, "CACHE", Path("/unwritable/cache")), \
                patch.object(Path, "mkdir", side_effect=PermissionError("sandbox")), \
                patch.object(sys, "argv", ["smart-read", "search", "renew token", "--lexical"]), \
                patch.object(sr, "repo_root", return_value=self.root), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(sr.main(), 0)
        self.assertIn("auth.py", output.getvalue())

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        work = Path(directory.name).resolve()
        cache = work / "cache"
        cache.mkdir()
        self.enterContext(patch.multiple(sr, CACHE=cache, USAGE=cache / "usage.jsonl",
                                         SANDBOX_USAGE=work / "fallback.jsonl"))
        self.enterContext(patch.dict(os.environ, {"SMART_READ_CACHE": str(cache)}))
        self.root = work / "repo"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        (self.root / "auth.py").write_text(PYTHON)
        (self.root / "models").mkdir()
        (self.root / "models" / "spend.sql").write_text(SQL)
        (self.root / "image.png").write_bytes(b"\x89PNG\0\0")

    def test_gain_reports_logged_search_and_outline_calls(self):
        logs = Path(tempfile.mkdtemp())
        usage, fallback = logs / "cache" / "usage.jsonl", logs / "fallback.jsonl"
        with patch.object(sr, "USAGE", usage), patch.object(sr, "SANDBOX_USAGE", fallback), \
                patch.dict(os.environ, {"CLAUDECODE": "1"}), patch.object(sr, "repo_root", return_value=self.root):
            with patch.object(sys, "argv", ["smart-read", "search", "renew token", "--lexical", "-k", "1"]), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(sr.main(), 0)
            usage.chmod(0o400)
            with patch.object(sys, "argv", ["smart-read", "outline", str(self.root / "auth.py")]), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(sr.main(), 0)
            usage.chmod(0o600)
            self.assertTrue(fallback.exists())
            report = sr.gain()
        self.assertFalse(fallback.exists())
        size = (self.root / "auth.py").stat().st_size
        self.assertEqual([json.loads(line)["baseline"] for line in usage.read_text().splitlines()], [size, size])
        self.assertRegex(report, r"claude\s+search\s+1\s+1\s+1")
        self.assertRegex(report, r"total\s+2\s+2\s+2")

    def test_python_chunks_follow_symbols_and_split_large_classes(self):
        chunks = sr.chunk_file("auth.py", PYTHON)
        self.assertTrue(chunks[0].symbol.startswith("def refresh_token, class TokenStore"))
        self.assertTrue(all(c.symbol.startswith("def TokenStore.helper_") for c in chunks[1:]))
        self.assertTrue(all(c.end - c.start < sr.MAX_SEGMENT for c in chunks))
        lines = PYTHON.splitlines()
        for c in chunks:
            self.assertEqual(c.text, "\n".join(lines[c.start - 1:c.end]))

    def test_identifier_splitting(self):
        self.assertIn("refresh Token", sr.split_identifiers("refreshToken"))
        self.assertIn("facebook spend", sr.split_identifiers("facebook_spend"))

    def test_metadata_keeps_merged_definitions_and_window_parent(self):
        (self.root / "long.py").write_text("def long_job():\n" + "    work()\n" * 90)
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            sr.refresh(db, self.root)
            language, content, body, parts = db.execute(
                "SELECT language,content_id,text,segments FROM chunks WHERE path='auth.py' ORDER BY start LIMIT 1"
            ).fetchone()
            self.assertEqual(language, "python")
            self.assertEqual(content, hashlib.sha256(body.encode()).hexdigest())
            definitions = [p for p in json.loads(parts) if p["kind"] == "definition"]
            self.assertEqual([p["name"] for p in definitions[:3]], ["refresh_token", "TokenStore", "load"])
            self.assertEqual(definitions[2]["qualified"], "TokenStore.load")
            start, parts = db.execute("SELECT start,segments FROM chunks WHERE path='long.py' ORDER BY start DESC LIMIT 1").fetchone()
            self.assertGreater(start, 1)
            self.assertEqual(json.loads(parts)[0]["name"], "long_job")
            language, parts = db.execute("SELECT language,segments FROM chunks WHERE path='models/spend.sql' LIMIT 1").fetchone()
            self.assertEqual(language, "sql")
            self.assertTrue(all(p["name"] is None for p in json.loads(parts)))

    def test_versioned_cache_rebuild_leaves_legacy_cache_untouched(self):
        key = sr.cache_key(self.root)
        legacy = sr.CACHE / f"{key}.db"
        with contextlib.closing(sqlite3.connect(legacy)) as db:
            db.executescript("CREATE TABLE chunks(vec BLOB); INSERT INTO chunks VALUES (X'01');")
        original = legacy.read_bytes()
        with contextlib.closing(sr.connect(self.root)) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone(), (sr.INDEX_VERSION,))
            with patch.object(sr, "chunk_file", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
                sr.refresh(db, self.root)
        with contextlib.closing(sr.connect(self.root)) as db:
            self.assertEqual(sr.refresh(db, self.root), 2)
            self.assertEqual(sr.refresh(db, self.root), 0)
            self.assertEqual(db.execute("SELECT count(vec) FROM chunks").fetchone(), (0,))
            db.execute("PRAGMA user_version=999")
        self.assertEqual(legacy.read_bytes(), original)
        with self.assertRaisesRegex(sqlite3.DatabaseError, "incompatible index schema"):
            sr.connect(self.root)

    def test_lexical_search_refresh_and_path_filter(self):
        db = sr.connect(self.root)
        self.addCleanup(db.close)
        self.assertEqual(sr.refresh(db, self.root), 2)
        self.assertEqual(sr.refresh(db, self.root), 0)
        hits, _ = sr.search(db, self.root, "renew the token", None, 3, use_dense=False)
        path, symbol = db.execute("SELECT path, symbol FROM chunks WHERE id=?", (hits[0].cid,)).fetchone()
        self.assertEqual(path, "auth.py")
        self.assertTrue(symbol.startswith("def refresh_token"))
        hits, _ = sr.search(db, self.root, "facebook spend", "models/", 3, use_dense=False)
        self.assertTrue(hits)
        self.assertTrue(all(hit.path == "models/spend.sql" for hit in hits))
        (self.root / "auth.py").write_text("def other():\n    pass\n")
        self.assertEqual(sr.refresh(db, self.root), 1)
        hits, _ = sr.search(db, self.root, "renew", None, 3, use_dense=False)
        self.assertEqual(hits, [])
        self.assertIn("1-", sr.render(db, sr.search(db, self.root, "other", None, 1, False)[0], ""))

    def test_rrf_rewards_agreement(self):
        self.assertEqual(sr.rrf([[1, 2, 3], [2, 3, 1], [2]])[0], 2)
        self.assertEqual(sr.rrf([[1], [2], [3]])[0], 3)  # dense outweighs BM25 and trigram
        self.assertEqual(sr.rrf([[2], [1]], (1, 1)), [1, 2])

    def test_ranking_boosts_definitions_without_overriding_callsite_intent(self):
        (self.root / "auth.py").write_text("def refresh_token(session):\n    return session.renew()\n")
        (self.root / "store.py").write_text("class TokenStore:\n    def load(self):\n        return 42\n")
        (self.root / "first.py").write_text("def relay():\n    return refreshToken()  # refreshToken\n")
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            sr.refresh(db, self.root)
            reference, = db.execute("SELECT id FROM chunks WHERE path='first.py'").fetchone()
            definition, = db.execute("SELECT id FROM chunks WHERE path='auth.py' AND start=1").fetchone()
            method, = db.execute("SELECT id FROM chunks WHERE path='store.py' AND start=1").fetchone()
            ranks = [sr.lexical(db, "refreshToken", None), sr.trigram(db, "refreshToken", None)]
            self.assertEqual(sr.rrf(ranks)[0], reference)
            for query, expected in (("refreshToken", definition), ("refresh_token definition", definition),
                                    ("TokenStore.load", method), ("where is refreshToken called", reference)):
                with self.subTest(query=query):
                    hits, _ = sr.search(db, self.root, query, None, 1, False)
                    self.assertEqual(hits[0].cid, expected)

    def test_overlaps_keep_unique_lines_and_backfill_top_k(self):
        lines = [f"line {i}" for i in range(1, 111)]
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            db.executemany("INSERT INTO chunks(id,path,start,end,symbol,text) VALUES(?,?,?,?,?,?)", [
                (1, "long.py", 1, 60, "def long_job", "\n".join(lines[:60])),
                (2, "long.py", 1, 60, "def long_job", "\n".join(lines[:60])),
                (3, "long.py", 2, 55, "def long_job", "\n".join(lines[1:55])),
                (4, "long.py", 51, 110, "def long_job", "\n".join(lines[50:])),
                (5, "other.py", 1, 1, "other", "other()"),
            ])
            hits = sr.unique_hits(db, [1, 2, 3, 4, 5], 4)
            self.assertEqual([(h.cid, h.start, h.end) for h in hits],
                             [(1, 1, 40), (3, 41, 55), (4, 56, 110), (5, 1, 1)])
            text = sr.render(db, hits, "")
            self.assertIn("[2] long.py:41-55  def long_job  (0.50)\n   41  line 41", text)
            self.assertEqual(text.count("   55  line 55"), 1)
            hits = sr.unique_hits(db, [4, 1], 2)
            self.assertEqual([(h.start, h.end) for h in hits], [(51, 110), (1, 50)])

    def test_explicit_budget_keeps_whole_utf8_lines_and_counts_the_newline(self):
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            db.execute("INSERT INTO chunks(id,path,start,end,symbol,text) VALUES(1,?,?,?,?,?)",
                       ("é.py", 10, 12, "def show", "é🙂\n" + "🙂" * 10000 + "\n"))
            hits = sr.unique_hits(db, [1], 1)
            text = sr.render(db, hits, "", max_tokens=30)
            self.assertEqual(text.count("é🙂"), 1)
            self.assertNotIn("   11", text)
            self.assertIn(sr.CAP_NOTICE, text)
            self.assertLessEqual(len((text + "\n").encode("utf-8")), 120)
            self.assertEqual(sr.render(db, hits, "", max_tokens=1), "...")
            self.assertEqual(sr.render(db, [], "", max_tokens=30), "No matches.")
            db.execute("UPDATE chunks SET text='one' || char(10) || 'two' || char(10) WHERE id=1")
            self.assertTrue(sr.render(db, hits, "").endswith("\n   12  "))

    def test_cli_range_only_and_budget_validation(self):
        command = [*CLI, "search", "--lexical", "--ranges-only", "--max-tokens"]
        result = subprocess.run([*command, "30", "refresh_token"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertRegex(result.stdout, r"^\[1\] auth\.py:\d+-\d+\n")
        self.assertNotIn("def refresh_token", result.stdout)
        result = subprocess.run([*command, "0", "token"], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn("--max-tokens must be positive", result.stderr)

    def test_ranked_path_is_exact_bounded_and_respects_filter(self):
        folder = self.root / "a directory"
        folder.mkdir()
        (folder / "x.py").write_text("def show():\n    return 42\n")
        (self.root / "decoy.py").write_text("# a directory/x.py\n")
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            for query in ("a directory/x.py", "./a directory/x.py", str(folder / "x.py")):
                with self.subTest(query=query):
                    hits, note = sr.search(db, self.root, query, None, 1, False)
                    self.assertIn("[1] a directory/x.py:", sr.render(db, hits, note))
            self.assertEqual(sr.lexical_boosts(db, "a directory/x.py", "models/", []), {})
            with patch.object(sr, "CANDIDATES", 1):
                self.assertEqual(len(sr.lexical_boosts(db, "auth.py", None, [])), 1)

    def test_partial_path_prefers_the_closest_suffix_and_respects_filter(self):
        folder = self.root / "other"
        folder.mkdir()
        (folder / "test_auth.py").write_text("# aut h.py\n# uth.py\n")
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            for path, expected in ((None, "auth.py"), ("other/", "other/test_auth.py")):
                hits, _ = sr.search(db, self.root, "uth.py", path, 1, False)
                self.assertEqual(hits[0].path, expected)
            (self.root / "auth.py").rename(self.root / "login.py")
            hits, _ = sr.search(db, self.root, "uth.py", None, 1, False)
            self.assertEqual(hits[0].path, "other/test_auth.py")
            other = self.root / "a_longer_dir"
            other.mkdir()
            (other / "test_auth.py").write_text("x = 1\n")
            sr.refresh(db, self.root)
            self.assertEqual(sr.lexical_boosts(db, "test_auth.py", None, []), {})

    def test_partial_definition_ranks_above_repeated_mentions_without_overriding_exact(self):
        (self.root / "auth.py").write_text("def split_identifiers():\n    return 1\n")
        (self.root / "noise.py").write_text("# " + "dentifier " * 20 + "\n")
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            hits, _ = sr.search(db, self.root, "dentifier", None, 1, False)
            self.assertEqual(hits[0].path, "auth.py")
            (self.root / "noise.py").write_text("def dentifier():\n    return 2\n")
            hits, _ = sr.search(db, self.root, "dentifier", None, 1, False)
            self.assertEqual(hits[0].path, "noise.py")

    def test_fts_ties_and_quoted_reserved_terms(self):
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            db.executemany("INSERT INTO chunks(id,path) VALUES(?,?)", [(2, "z.py"), (1, "a.py")])
            for table in ("lex", "tri"):
                db.executemany(f"INSERT INTO {table}(rowid,body) VALUES(?,?)", [(2, "tie_token"), (1, "tie_token")])
            for rank in (sr.lexical, sr.trigram):
                self.assertEqual(rank(db, '"tie_token" OR ("...")', None), [1, 2])
                self.assertEqual(rank(db, ' "" ... ', None), [])

    def test_unfiltered_fts_backfills_if_a_posting_has_no_chunk(self):
        with contextlib.closing(sr.connect(self.root, memory=True)) as db, patch.object(sr, "CANDIDATES", 1):
            db.execute("INSERT INTO chunks(id,path) VALUES(2,'a.py')")
            db.executemany("INSERT INTO tri(rowid,body) VALUES(?,?)", [(1, "same_word"), (2, "same_word")])
            self.assertEqual(sr.trigram(db, "same_word", None), [2])
            self.assertEqual(sr.trigram(db, "same_word", "missing/"), [])

    def test_lexical_query_shapes(self):
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            for query, expected in (
                ("refresh_token", "auth.py"),
                ("refreshToken", "auth.py"),
                ("acebook_spen", "models/spend.sql"),
                ("models/spend.sql", "models/spend.sql"),
            ):
                with self.subTest(query=query):
                    hits, _ = sr.search(db, self.root, query, None, 1, use_dense=False)
                    self.assertEqual(hits[0].path, expected)

    def test_refresh_indexes_new_files_and_removes_deleted_but_skips_ignored(self):
        (self.root / ".gitignore").write_text("local_only.py\n")
        (self.root / "local_only.py").write_text("ignoredmarker = 1\n")
        with contextlib.closing(sr.connect(self.root, memory=True)) as db:
            sr.refresh(db, self.root)
            (self.root / "fresh.py").write_text("freshmarker = 1\n")
            (self.root / "auth.py").unlink()
            self.assertEqual(sr.refresh(db, self.root), 1)
            self.assertEqual(sr.lexical(db, "ignoredmarker refresh_token", None), [])
            self.assertEqual(sr.trigram(db, "ignoredmarker refresh_token", None), [])
            self.assertTrue(sr.lexical(db, "freshmarker", None))

    def test_outline_lists_symbol_ranges(self):
        text = sr.outline(self.root / "auth.py")
        self.assertTrue(text.startswith(f"{self.root / 'auth.py'} ({len(PYTHON.splitlines())} lines)\n"))
        self.assertIn("def refresh_token", text)
        self.assertIn("class TokenStore", text)

    def test_outline_uses_ast_grep_and_keeps_inclusive_ranges(self):
        file = self.root / "-sample.ts"
        file.write_text("class Example {\n    work() {}\n}\n\nconst other = 1;\n")
        member = {"signature": "work()", "range": {"start": {"line": 1}, "end": {"line": 1, "column": 13}}}
        item = {"signature": "class Example", "range": {"start": {"line": 0}, "end": {"line": 3, "column": 0}},
                "members": [member]}
        with patch.object(sr.subprocess, "run", return_value=SimpleNamespace(
                stdout=json.dumps([{"items": [item]}]))) as run:
            text = sr.outline(file)
        command, = run.call_args.args
        self.assertEqual(command[:2], ["ast-grep", "outline"])
        self.assertEqual(command[-2:], ["--", str(file)])
        self.assertIn("1-3     class Example", text)
        self.assertIn("2-2     work()", text)

    def test_outline_falls_back_for_missing_ast_grep_and_python_decorators(self):
        file = self.root / "auth.py"
        with patch.object(sr.subprocess, "run", side_effect=FileNotFoundError) as run:
            self.assertIn("def refresh_token", sr.outline(file))
            run.assert_called_once()
            run.reset_mock()
            file.write_text("@cached\ndef get():\n    return 1\n")
            self.assertIn("1-3     def get", sr.outline(file))
            run.assert_not_called()

    def test_search_never_embeds_pending_chunks_or_starts_workers(self):
        for extra in (0, 201):
            with self.subTest(extra=extra), contextlib.closing(sr.connect(self.root)) as db:
                sr.refresh(db, self.root)
                db.executemany("INSERT INTO chunks(path, text) VALUES('extra.py', 'pending')", [()] * extra)
                pending = db.execute("SELECT count(*) FROM chunks WHERE vec IS NULL").fetchone()[0]
                popen = sr.subprocess.Popen

                def foreground_only(*args, **kwargs):
                    if kwargs.get("start_new_session"):
                        raise AssertionError("search spawned a worker")
                    return popen(*args, **kwargs)

                with patch.object(sr, "embedder", side_effect=AssertionError("search loaded a model")), \
                     patch.object(sr.subprocess, "Popen", side_effect=foreground_only):
                    hits, note = sr.search(db, self.root, "renew token", None, 3)
                self.assertTrue(hits)
                self.assertIn("smart-read index", note)
                self.assertEqual(db.execute("SELECT count(*) FROM chunks WHERE vec IS NULL").fetchone()[0], pending)

    def test_search_uses_existing_vectors_and_lexical_fallback(self):
        import numpy as np

        with contextlib.closing(sr.connect(self.root)) as db:
            sr.refresh(db, self.root)
            cid, symbol, content, parser = db.execute(
                "SELECT c.id,c.symbol,c.content_id,f.parser FROM chunks c JOIN files f USING(path) "
                "WHERE c.path='models/spend.sql' LIMIT 1"
            ).fetchone()
            blob = np.array([1, 0], dtype="<f4").tobytes()
            key = sr.vector_key("test-model", "models/spend.sql", symbol, content, parser, blob)
            db.execute("UPDATE chunks SET vec=?,vec_key=? WHERE id=?", (blob, key, cid))
            db.commit()

            def no_index(*args, **kwargs):
                self.fail("search tried to embed chunks")

            model = SimpleNamespace(query_embed=lambda queries: iter([[1, 0]]), embed=no_index)
            with patch.object(sr, "embedder", return_value=(model, "test-model", 2)) as load:
                hits, note = sr.search(db, self.root, "renew token", None, 50)
                load.assert_called_once_with(local_files_only=True)
            self.assertIn(cid, [hit.cid for hit in hits])
            self.assertTrue(any(hit.path == "auth.py" for hit in hits))
            self.assertIn("smart-read index", note)

    def test_cli_rejects_parent_directory_without_creating_cache(self):
        cache = self.root / "unused-cache"
        for command in (["search", "token", "--lexical"], ["index", "--root", str(self.root.parent)]):
            result = subprocess.run([*CLI, *command], cwd=self.root.parent,
                                    env=os.environ | {"SMART_READ_CACHE": str(cache)}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("Git repository", result.stderr)
        self.assertFalse(cache.exists())
        self.assertEqual(sr.repo_root(self.root / "models"), self.root)

    def test_embedding_reads_only_one_batch_at_a_time_and_saves_progress(self):
        with contextlib.closing(sr.connect(self.root)) as db:
            db.executemany("INSERT INTO chunks(path, symbol, text) VALUES('x.py', 'x', 'text')", [()] * 130)
            db.commit()
            loaded, sizes = [], []

            def row_factory(cursor, row):
                if "text" in [column[0] for column in cursor.description]:
                    loaded.append(row)
                return row

            def embed(texts, batch_size):
                self.assertLessEqual(len(loaded), 64)
                loaded.clear()
                sizes.append(len(texts))
                return ([1, 0] for _ in texts)

            db.row_factory = row_factory
            output = io.StringIO()
            with patch.object(sr, "embedder", return_value=(SimpleNamespace(embed=embed), "test-model", 2)), \
                 contextlib.redirect_stderr(output):
                self.assertEqual(sr.embed_pending(db), 130)
            self.assertEqual(sizes, [64, 64, 2])
            self.assertIn("130/130", output.getvalue())
            self.assertEqual(db.execute("SELECT count(*) FROM chunks WHERE vec IS NOT NULL").fetchone()[0], 130)

    def test_interrupted_batch_preserves_committed_vectors_for_resume(self):
        with contextlib.closing(sr.connect(self.root)) as db:
            db.executemany("INSERT INTO chunks(path, symbol, text) VALUES('x.py', 'x', 'text')", [()] * 65)
            db.commit()

            def embed(texts, batch_size):
                if len(texts) == 1:
                    raise KeyboardInterrupt
                return ([1, 0] for _ in texts)

            with patch.object(sr, "embedder", return_value=(SimpleNamespace(embed=embed), "test-model", 2)), \
                 contextlib.redirect_stderr(io.StringIO()), self.assertRaises(KeyboardInterrupt):
                sr.embed_pending(db)
        with contextlib.closing(sr.connect(self.root)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM chunks WHERE vec IS NOT NULL").fetchone()[0], 64)
            model = SimpleNamespace(embed=lambda texts, batch_size: ([1, 0] for _ in texts))
            with patch.object(sr, "embedder", return_value=(model, "test-model", 2)), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(sr.embed_pending(db), 1)

    def test_cli_lock_prevents_overlap_and_survives_stale_timestamp(self):
        sr.CACHE.mkdir(parents=True, exist_ok=True)
        lock_path = sr.CACHE / f"{sr.cache_key(self.root)}.indexing"
        with lock_path.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            os.utime(lock_path, (0, 0))
            for command in (["index", "--root", str(self.root)], ["search", "token", "--lexical"]):
                result = subprocess.run([*CLI, *command], cwd=self.root,
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 1)
                self.assertIn("in use", result.stderr)
        result = subprocess.run([*CLI, "search", "token", "--lexical"], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("auth.py", result.stdout)

    def test_interrupted_index_releases_lock_and_can_resume(self):
        argv = ["smart-read", "index", "--root", str(self.root)]
        with patch.object(sys, "argv", argv), patch.object(sr, "embedder", side_effect=KeyboardInterrupt), \
             contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            try:
                result = sr.main()
            except KeyboardInterrupt:
                result = None
            self.assertEqual(result, 130)
        model = SimpleNamespace(embed=lambda texts, batch_size: ([1, 0] for _ in texts))
        with patch.object(sys, "argv", argv), \
             patch.object(sr, "embedder", return_value=(model, "test-model", 2)), \
             contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(sr.main(), 0)
        with contextlib.closing(sr.connect(self.root)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM chunks WHERE vec IS NULL").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
