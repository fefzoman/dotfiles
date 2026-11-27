import tempfile
import unittest
from pathlib import Path

from benchmark_v3 import common_output, loss, scores


class BenchmarkV3Test(unittest.TestCase):
    def test_hit_recall_and_required_set_are_distinct(self):
        case = {"targets": [("x", 1, 2), ("y", 1, 1)], "grades": [3, 2], "required": True}
        result = scores([("x", 1, 2), ("x", 1, 2)], case)
        self.assertEqual((result["hit5"], result["recall5"], result["required5"]), (1, 0.5, 0))
        self.assertTrue(0 < result["graded_ndcg10"] < 1)
        self.assertEqual(scores([("x", 1, 1)], case)["hit5"], 0)

    def test_loss_does_not_misclassify_backfill(self):
        stages = {"indexed": True, "in_scope": True, "fusion_rank": 6, "selected_rank": 5,
                  "snippet_rank": 5, "display_rank": 5}
        self.assertEqual(loss(stages), "displayed")
        self.assertEqual(loss(stages | {"display_rank": None}), "output_cap")
        self.assertEqual(loss(stages | {"display_rank": None, "snippet_rank": None}), "snippet_limit")

    def test_comparator_counts_only_complete_utf8_source_lines(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "x").write_text("a\n" + "é" * 100 + "\n")
            self.assertEqual(common_output(root, [("x", 1, 2)], 12), [("x", 1, 1)])
