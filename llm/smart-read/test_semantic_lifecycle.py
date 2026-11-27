import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing, redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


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
            self.assertEqual(self.sr.dense(self.db, "oldword", None), [])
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
        self.assertEqual(self.sr.dense(self.db, "oldword", "query.sql"), [])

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


if __name__ == "__main__":
    unittest.main()
