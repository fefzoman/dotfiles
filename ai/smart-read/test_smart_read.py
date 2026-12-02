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
from contextlib import closing, redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import smart_read as sr
import smart_read_preview as p

try:
    import pytest
except ModuleNotFoundError as exc:
    if exc.name != "pytest":
        raise
    pytest = None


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
    def test_cli_when_no_temporary_directory_is_available(self):
        script = ("from unittest.mock import patch\n"
                  "with patch('tempfile.gettempdir', side_effect=FileNotFoundError):\n"
                  f"    {CLI[2]}")
        for args, expected in ((["search", "--help"], "usage: smart-read search"),
                               (["search", "refresh_token", "--path", "auth.py"], "def refresh_token"),
                               (["outline", "auth.py"], "def refresh_token"),
                               (["status", "--lexical"], "semantic disabled"),
                               (["gain"], "total")):
            with self.subTest(args=args):
                result = subprocess.run([*CLI[:2], script, *args], cwd=self.root, capture_output=True, text=True)
                self.assertEqual((result.returncode, result.stderr), (0, ""))
                self.assertIn(expected, result.stdout)
        self.assertEqual([json.loads(line)["command"] for line in sr.USAGE.read_text().splitlines()],
                         ["search", "outline"])

    def test_cli_modes_are_exclusive_and_lexical_is_the_default(self):
        def search(*flags):
            return subprocess.run([*CLI, "search", "refresh_token", *flags], cwd=self.root,
                                  capture_output=True, text=True)

        default, hybrid = search(), search("--hybrid", "--diagnostics")
        self.assertEqual((default.returncode, hybrid.returncode), (0, 0))
        self.assertEqual(default.stdout, search("--lexical").stdout)
        self.assertEqual(default.stderr, "")
        self.assertIn("requested=lexical effective=lexical", search("--diagnostics").stderr)
        self.assertIn("requested=hybrid effective=lexical semantic=missing", hybrid.stderr)
        semantic = search("--semantic", "--diagnostics")
        self.assertEqual(semantic.returncode, 0)
        self.assertIn("No semantic matches: missing", semantic.stdout)
        self.assertNotIn("[1]", semantic.stdout)
        self.assertIn("requested=semantic effective=none", semantic.stderr)
        self.assertEqual(search("--lexical", "--semantic").returncode, 2)

    def test_default_snippet_budget_and_explicit_expansion(self):
        (self.root / "budget.py").write_text("def budget():\n" +
                                           "    # budget " + "🙂" * 850 + "\n" +
                                           "    # budget " + "é" * 850 + "\n")
        def output(*flags):
            return subprocess.check_output([*CLI, "search", "budget", "--path", "budget.py", *flags], cwd=self.root)

        default = output("--diagnostics")
        self.assertLessEqual(len(default), sr.DEFAULT_TOKENS * 4)
        self.assertIn(sr.CAP_NOTICE.encode(), default)
        for flags in (("-k", "8"), ("--max-tokens", "2250"), ("--hybrid",), ("--profile", "balanced")):
            self.assertIn(("é" * 850).encode(), output(*flags))
        self.assertNotIn(b"# budget", output("--ranges-only"))

    def test_default_result_limit_is_reported_without_changing_range_only_records(self):
        for i in range(7):
            (self.root / f"match_{i}.py").write_text("def distinct_target():\n    return 1\n")
        command = [*CLI, "search", "distinct_target", "--path", "match_*.py"]
        default = subprocess.check_output(command, cwd=self.root, text=True)
        self.assertIn("Top 5 shown", default)
        ranges = subprocess.check_output([*command, "--ranges-only"], cwd=self.root, text=True)
        expanded = subprocess.check_output([*command, "--ranges-only", "-k", "7"], cwd=self.root, text=True)
        self.assertEqual(len(ranges.splitlines()), 5)
        self.assertEqual(len(expanded.splitlines()), 7)
        self.assertEqual(ranges, "\n".join(expanded.splitlines()[:5]) + "\n")

    def test_lexical_search_works_when_cache_is_not_writable(self):
        with patch.object(sr, "CACHE", Path("/unwritable/cache")), \
                patch.object(Path, "mkdir", side_effect=PermissionError("sandbox")), \
                patch.object(sr, "sandbox_usage", side_effect=FileNotFoundError), \
                patch.object(sys, "argv", ["smart-read", "search", "renew token", "--lexical"]), \
                patch.object(sr, "repo_root", return_value=self.root), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(sr.main(), 0)
        self.assertIn("auth.py", output.getvalue())

    def test_search_does_not_embed_pending_chunks_or_build_graphs(self):
        for flags in ([], ["--lexical"], ["--hybrid"], ["--semantic"],
                      ["--profile", "balanced"], ["--profile", "quality"]):
            with self.subTest(flags=flags), patch.object(sr, "repo_root", return_value=self.root), \
                    patch.object(sys, "argv", ["smart-read", "search", "refresh token", *flags]), \
                    patch.multiple(sr, embed_pending=Mock(side_effect=AssertionError("unexpected indexing")),
                                   embedder=Mock(side_effect=AssertionError("unexpected model download"))), \
                    patch.multiple(p, index_vectors=Mock(side_effect=AssertionError("unexpected preview indexing")),
                                   build_graph=Mock(side_effect=AssertionError("unexpected graph build"))), \
                    redirect_stdout(io.StringIO()) as output:
                self.assertEqual(sr.main(), 0)
                self.assertIn("No semantic matches" if "--semantic" in flags else "auth.py", output.getvalue())

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        work = Path(directory.name).resolve()
        cache = work / "cache"
        cache.mkdir()
        self.enterContext(patch.multiple(sr, CACHE=cache, USAGE=cache / "usage.jsonl"))
        self.enterContext(patch.object(sr, "sandbox_usage", return_value=work / "fallback.jsonl"))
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
        with patch.object(sr, "USAGE", usage), patch.object(sr, "sandbox_usage", return_value=fallback), \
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
            with patch.object(sr, "sandbox_usage", side_effect=FileNotFoundError):
                self.assertEqual(sr.gain(), report)
        self.assertFalse(fallback.exists())
        size = (self.root / "auth.py").stat().st_size
        self.assertEqual([json.loads(line)["baseline"] for line in usage.read_text().splitlines()], [size, size])
        self.assertRegex(report, r"claude\s+search\s+1\s+1\s+1")
        self.assertRegex(report, r"total\s+2\s+2\s+2")

    def test_log_io_failure_is_best_effort_but_gain_leaves_fallback_on_failed_merge(self):
        fallback = sr.sandbox_usage()
        sr.USAGE.mkdir()
        sr.record("outline", 1, 1, 10, "output")
        saved = fallback.read_text()
        self.assertEqual(json.loads(saved)["command"], "outline")
        with self.assertRaises(IsADirectoryError):
            sr.gain()
        self.assertEqual(fallback.read_text(), saved)
        fallback.unlink()
        fallback.mkdir()
        sr.record("outline", 1, 1, 10, "output")
        self.assertEqual(list(fallback.iterdir()), [])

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


class SemanticLifecycleTest(unittest.TestCase):
    def setUp(self):
        import smart_read

        self.sr = smart_read
        work = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = work / "repo"
        self.git("init", "-q", str(self.root), cwd=work)
        self.file = self.root / "needle.py"
        self.file.write_text("def oldword(): return 1\n")
        self.enterContext(patch.object(self.sr, "CACHE", work / "cache"))
        self.db = self.enterContext(closing(self.sr.connect(self.root)))
        self.sr.refresh(self.db, self.root)
        self.model = SimpleNamespace(embed=lambda texts, batch_size: ([3, 4] for _ in texts),
                                     query_embed=lambda texts: iter([[3, 4]]))
        self.actual_embedder = self.sr.embedder
        self.load = self.enterContext(patch.object(self.sr, "embedder", return_value=(self.model, "revision-A", 2)))
        self.enterContext(redirect_stderr(io.StringIO()))

    def git(self, *args, cwd=None):
        subprocess.run(["git", *args], cwd=cwd or self.root, check=True, capture_output=True)

    def status(self):
        return self.sr.semantic(self.db, None, None)[1:]

    def test_stat_preserving_edit_rename_and_delete_do_not_keep_vectors(self):
        self.assertEqual(self.status(), ("missing", 0, 1))
        self.load.assert_not_called()
        self.assertEqual(self.sr.embed_pending(self.db), 1)
        self.assertEqual(self.status(), ("ready", 1, 1))
        info = self.file.stat()
        self.file.write_text("def newword(): return 2\n")
        os.utime(self.file, ns=(info.st_atime_ns, info.st_mtime_ns))
        hits, note = self.sr.search(self.db, self.root, "oldword", None, 5)
        self.assertFalse(hits)
        self.assertIn("semantic stale (0/1 ready)", note)
        self.assertTrue(self.sr.lexical(self.db, "newword", None))
        self.assertEqual(self.sr.embed_pending(self.db), 1)
        self.file = self.file.rename(self.root / "renamed.py")
        self.assertEqual(self.sr.refresh(self.db, self.root), 1)
        self.assertEqual(self.status(), ("stale", 0, 1))
        self.file.unlink()
        self.sr.refresh(self.db, self.root)
        self.assertEqual(self.status(), ("missing", 0, 0))

    def test_incompatible_and_corrupt_vectors_fall_back_and_can_be_repaired(self):
        self.sr.embed_pending(self.db)
        for identity, dimension in (("revision-B", 2), ("revision-A", 3)):
            self.load.return_value = (self.model, identity, dimension)
            self.assertEqual(self.sr.semantic(self.db, "oldword", None), ([], "stale", 0, 1))
            self.assertEqual(self.status(), ("stale", 0, 1))
        self.load.return_value = (self.model, "revision-A", 2)
        self.db.execute("UPDATE chunks SET vec=X'0000803F00000000'")
        self.db.commit()
        self.assertEqual(self.status(), ("stale", 0, 1))
        self.assertEqual(self.sr.embed_pending(self.db), 1)
        self.assertEqual(self.status(), ("ready", 1, 1))
        self.model.query_embed = lambda texts: iter([[0, float("nan")]])
        self.assertEqual(self.sr.semantic(self.db, "oldword", None)[1:], ("stale", 0, 1))

    def test_failed_batch_does_not_publish_invalid_vectors(self):
        self.model.embed = lambda texts, batch_size: iter([[0, 0]])
        with self.assertRaisesRegex(self.sr.EmbeddingError, "complete, valid batch"):
            self.sr.embed_pending(self.db)
        self.assertEqual(self.status(), ("missing", 0, 1))
        self.model.embed = lambda texts, batch_size: iter([])
        with self.assertRaisesRegex(self.sr.EmbeddingError, "complete, valid batch"):
            self.sr.embed_pending(self.db)
        self.assertEqual(self.status(), ("missing", 0, 1))

    def test_missing_model_and_explicit_lexical_mode_without_dependencies(self):
        self.sr.embed_pending(self.db)
        self.load.reset_mock()
        with patch.dict(sys.modules, {"numpy": None, "fastembed": None}):
            hits, note = self.sr.search(self.db, self.root, "oldword", None, 5, use_dense=False)
            self.assertTrue(hits)
            self.assertEqual(note, "")
            self.assertEqual(self.sr.semantic(self.db, None, None, enabled=False)[1:], ("disabled", 0, 1))
        self.load.assert_not_called()
        self.load.side_effect = ImportError
        self.assertEqual(self.status(), ("disabled", 0, 1))
        self.load.side_effect = ValueError("model not cached")
        hits, note = self.sr.search(self.db, self.root, "oldword", None, 5)
        self.assertTrue(hits)
        self.assertIn("semantic stale (0/1 ready)", note)
        self.assertNotIn("model not cached", note)

    def test_cli_status_can_report_disabled_without_a_model(self):
        output = io.StringIO()
        argv = ["smart-read", "status", "--root", str(self.root), "--lexical"]
        with patch.object(sys, "argv", argv), redirect_stdout(output):
            self.assertEqual(self.sr.main(), 0)
        self.load.assert_not_called()
        self.assertEqual(output.getvalue(), "semantic disabled (0/1 ready)\n")

    def test_semantic_only_uses_valid_vectors_without_lexical_substitution(self):
        (self.root / "fresh.py").write_text("def freshword(): return 2\n")
        self.sr.embed_pending(self.db)
        for state, error, identity, expected in (
            ("partial", None, "revision-A", True),
            ("stale", None, "revision-B", False),
            ("disabled", ImportError, "revision-A", False),
        ):
            with self.subTest(state=state):
                self.load.side_effect = error
                self.load.return_value = (self.model, identity, 2)
                with patch.object(self.sr, "lexical", side_effect=AssertionError("semantic ran lexical search")), \
                     patch.object(self.sr, "trigram", side_effect=AssertionError("semantic ran trigram search")):
                    hits, note = self.sr.search(self.db, self.root, "freshword", None, 5, semantic_only=True)
                self.assertEqual([hit.path for hit in hits], ["needle.py"] if expected else [])
                self.assertIn(state, note)

    def test_branch_switch_preserves_the_unchanged_worktree_cache_only(self):
        self.git("add", "needle.py")
        commit = ("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm")
        self.git(*commit, "original")
        self.git("branch", "alternate")
        self.sr.embed_pending(self.db)
        self.file.write_text("def newword(): return 2\n")
        self.git("add", "needle.py")
        self.git(*commit, "update")
        sibling = self.root.parent / "sibling"
        self.git("worktree", "add", "--quiet", str(sibling), "alternate")
        self.assertNotEqual(self.sr.cache_key(self.root), self.sr.cache_key(sibling))
        with closing(self.sr.connect(sibling)) as other:
            self.sr.refresh(other, sibling)
            self.assertEqual(self.sr.semantic(other, None, None)[1:], ("missing", 0, 1))
        self.git("checkout", "--detach", "alternate")
        self.sr.refresh(self.db, self.root)
        self.assertEqual(self.status(), ("stale", 0, 1))

    def test_parser_change_rebuilds_sql_without_rechunking_python(self):
        (self.root / "query.sql").write_text("SELECT 1;\n")
        self.sr.refresh(self.db, self.root)
        self.sr.embed_pending(self.db)
        with patch.object(self.sr, "sql_parser_identity", return_value="different-parser"):
            self.assertEqual(self.sr.refresh(self.db, self.root), 1)
        self.assertEqual(self.status(), ("partial", 1, 2))
        self.assertEqual(self.sr.semantic(self.db, "oldword", "query.sql"), ([], "stale", 0, 1))

    def test_model_identity_changes_when_a_local_artifact_is_replaced(self):
        directory = self.root.parent / "revision-1"
        directory.mkdir()
        artifact = directory / "model.onnx"
        artifact.write_bytes(b"first")
        backend = SimpleNamespace(model=SimpleNamespace(_model_dir=directory), embedding_size=2)
        constructor = Mock(return_value=backend)
        with patch.dict(sys.modules, {"fastembed": SimpleNamespace(TextEmbedding=constructor)}), \
             patch.object(self.sr, "package_version", return_value="0.9.1"):
            first = self.actual_embedder(local_files_only=True)[1]
            artifact.write_bytes(b"other")
            self.assertNotEqual(first, self.actual_embedder(local_files_only=True)[1])
        self.assertTrue(constructor.call_args.kwargs["local_files_only"])
        self.assertTrue(constructor.call_args.kwargs["lazy_load"])

    def test_non_regular_or_external_paths_are_not_indexed(self):
        outside = self.root.parent / "outside"
        outside.mkdir()
        (outside / "secret.py").write_text("externalword = 1\n")
        (self.root / "link.py").symlink_to(outside / "secret.py")
        os.mkfifo(self.root / "fifo.py")
        (self.root / "linked-dir").mkdir()
        (self.root / "linked-dir" / "secret.py").touch()
        self.git("add", "linked-dir/secret.py")
        (self.root / "linked-dir" / "secret.py").unlink()
        (self.root / "linked-dir").rmdir()
        (self.root / "linked-dir").symlink_to(outside, target_is_directory=True)
        self.sr.refresh(self.db, self.root)
        self.assertFalse(self.sr.lexical(self.db, "externalword", None))
        self.assertEqual(self.status(), ("missing", 0, 1))


class SQLParserTest(unittest.TestCase):
    def setUp(self):
        patcher = patch.dict(sr.os.environ, {"SMART_READ_SQL_PARSER": "", "SMART_READ_SQL_DIAGNOSTICS": "0"})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_absent_or_disabled_parser_uses_existing_regex(self):
        lines = ["SELECT 1;", "SELECT 2;"]
        with patch.object(sr, "sql_parser", return_value=(None, "sql-regex-v1")):
            self.assertEqual(sr.sql_parser_identity(), "sql-regex-v1")
            self.assertEqual(sr.segments_of("report.sql", lines), sr.boundary_segments(lines, "sql"))
        with patch.dict(sr.os.environ, {"SMART_READ_SQL_PARSER": "regex"}), patch.object(sr, "sql_parser") as parser:
            self.assertEqual(sr.segments_of("report.sql", lines), sr.boundary_segments(lines, "sql"))
            parser.assert_not_called()

    def require_parser(self):
        if sr.sql_parser_identity() == "sql-regex-v1":
            self.skipTest("SQL parser extra not installed")

    def test_long_cte_chunks_and_outline_share_source_boundaries(self):
        self.require_parser()
        lines = ["-- 東京", "CREATE VIEW sales.report AS", "WITH orders AS (", "  SELECT 1 AS n"]
        lines += ["  UNION ALL SELECT 2"] * 83 + [")", "SELECT n FROM orders;", "", "SELECT 3; SELECT 4;"]
        definition, next_statement = sr.segments_of("report.SQL", lines)
        cte, = definition.members
        self.assertEqual((definition.start, definition.end), (1, 90))
        self.assertEqual((cte.start, cte.end, cte.qualified), (3, 88, "sales.report.orders"))
        self.assertEqual((next_statement.start, next_statement.end), (91, 91))
        chunks = sr.chunk_file("report.SQL", "\n".join(lines))
        self.assertEqual([chunk.start for chunk in chunks[:3]], [1, 3, 53])
        self.assertIn("CTE orders (CREATE VIEW sales.report AS)", chunks[2].symbol)
        for chunk in chunks:
            self.assertEqual(chunk.text, "\n".join(lines[chunk.start - 1:chunk.end]))
        with tempfile.TemporaryDirectory() as folder, patch.object(sr, "ast_grep_outline") as other_parser:
            file = Path(folder) / "report.SQL"
            file.write_text("\n".join(lines))
            self.assertIn("    3-88    CTE orders", sr.outline(file))
            other_parser.assert_not_called()

    def test_malformed_or_jinja_sql_falls_back_with_optional_diagnostic(self):
        self.require_parser()
        for lines in (["WITH unfinished AS (", "  SELECT 1"], ['SELECT * FROM {{ ref("source") }};']):
            with self.subTest(lines=lines), patch.dict(sr.os.environ, {"SMART_READ_SQL_DIAGNOSTICS": "1"}), \
                    contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(sr.segments_of("report.sql", lines), sr.boundary_segments(lines, "sql"))
                self.assertIn("SQL regex fallback (no complete SQL syntax tree)", err.getvalue())

    def test_switching_parser_refreshes_sql_not_other_files(self):
        self.require_parser()
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "report.sql").write_text("WITH orders AS (\nSELECT 1\n)\nSELECT * FROM orders;\n")
            (root / "note.md").write_text("# Note\n")
            with contextlib.closing(sr.connect(root, memory=True)) as db:
                self.assertEqual(sr.refresh(db, root), 2)
                self.assertEqual(sr.refresh(db, root), 0)
                with patch.dict(sr.os.environ, {"SMART_READ_SQL_PARSER": "regex"}):
                    self.assertEqual(sr.refresh(db, root), 1)
                    self.assertEqual(sr.refresh(db, root), 0)
                self.assertEqual(sr.refresh(db, root), 1)


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args], text=True).strip()


def repo(tmp_path, monkeypatch):
    root = tmp_path.resolve() / "repo"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Test")
    git(root, "config", "user.email", "test@example.invalid")
    monkeypatch.setattr(sr, "CACHE", tmp_path / "cache")
    return root


def fake_models(monkeypatch):
    import numpy as np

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


def test_incompatible_mode_fails_before_discovery(repo, mode):
    cmd = [sys.executable, sr.__file__, "search", "query", "--profile", "balanced", mode]
    out = subprocess.run(cmd, cwd=repo, capture_output=True, text=True)
    assert out.returncode == 2 and "--profile requires hybrid" in out.stderr


if pytest is not None:
    repo = pytest.fixture(repo)
    fake_models = pytest.fixture(fake_models)
    test_incompatible_mode_fails_before_discovery = pytest.mark.parametrize(
        "mode", ["--lexical", "--semantic"])(test_incompatible_mode_fails_before_discovery)


if __name__ == "__main__":
    unittest.main()
