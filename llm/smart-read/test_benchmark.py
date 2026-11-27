import math
import tempfile
import unittest
from pathlib import Path


class BenchmarkTest(unittest.TestCase):
    def test_semantic_benchmark_rejects_unpinned_snapshot_before_loading_model(self):
        from benchmark_semantic import local_model

        with tempfile.TemporaryDirectory() as folder:
            for mode in ("jina", "static"):
                with self.subTest(mode=mode), self.assertRaisesRegex(ValueError, "expected the local"):
                    local_model(mode, Path(folder))

    def test_ranked_overlap_and_truncated_evidence(self):
        from benchmark import duplicates, judgments, quality, snippet_spans

        targets = judgments("a.py:2;b.py:51-52")
        ranked = [("a.py", 1, 2), ("a.py", 2, 4), ("b.py", 11, 60)]
        output = "[1] a.py:1-2  first\n    1  # comment\n    2  code\n\n[2] a.py:2-4  second\n    2  code"
        output += ("\n\n[3] b.py:11-60  third\n   50  last shown line\n   51  cut"
                   "\n… output capped; narrow with --path or -k\n")
        shown = snippet_spans(output)
        self.assertEqual(shown, [("a.py", 1, 2), ("a.py", 2, 2), ("b.py", 50, 50)])
        self.assertEqual(duplicates(ranked), 1)
        self.assertEqual(quality(ranked, targets)["recall5"], 1)
        self.assertAlmostEqual(quality(ranked, targets)["ndcg10"], 1.5 / (1 + 1 / math.log2(3)))
        self.assertEqual(quality(shown, targets)["recall10"], 0.5)
        self.assertEqual(quality(ranked, []), {})
