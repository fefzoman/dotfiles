import tempfile
import unittest
from pathlib import Path

import smart_read as sr
from benchmark_compare import summarize
from benchmark_retrieval import cte_segments, identifier_score
from benchmark_v3 import budget_spans, common_output, loss, scores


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

    def test_explicit_renderer_does_not_drop_a_complete_last_line(self):
        text = "[1] a.py:1-3  module  (1.00)\n    1  x = 1\n" + sr.CAP_NOTICE
        self.assertEqual(budget_spans(text, sr.CAP_NOTICE), [("a.py", 1, 1)])

    def test_prototypes_scope_short_identifiers_and_preserve_cte_lines(self):
        self.assertEqual(identifier_score("fê", "Fête"), 3)
        self.assertEqual(identifier_score("êt", "Fête"), 0)
        lines = ["with", "  first as (", "    select 1", "  ),", "  second as (", "    select 2", "  )"]
        segments = cte_segments(sr, "a.sql", lines, sr.segments_of)
        self.assertEqual([(s.start, s.end, s.name) for s in segments],
                         [(1, 1, "statement"), (2, 4, "first"), (5, 7, "second")])

    def test_comparison_rejects_mismatched_judgments(self):
        row = {"id": "r1", "query": "x", "targets": [["x", 1, 1]], "grades": [3], "required": False,
               "repo": "r", "category": "exact", "ranked": {"recall5": 1.0}}
        v2 = {"rows": [row]}
        compared = summarize({"v2": v2, "candidate": v2, "semble": v2})
        self.assertEqual(compared["all"]["ranked_r5"]["repo_ci95"], [0, 0])
        with self.assertRaisesRegex(ValueError, "mismatched qrels"):
            summarize({"v2": v2, "candidate": v2, "semble": {"rows": [row | {"query": "y"}]}})
