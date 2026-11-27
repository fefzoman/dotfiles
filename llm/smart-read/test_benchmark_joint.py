import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace

from benchmark_joint import round_robin
from benchmark_joint_selection import fusion, matched_text, pack, snippet
from benchmark_oracle import oracle
from benchmark_relationships import neighbors
from benchmark_v3 import common_output


class JointRetrievalTest(unittest.TestCase):
    def test_fusion_retains_graph_only_candidates_without_a_relation_cue(self):
        sr = SimpleNamespace(RRF_K=60)
        lists = {"lex": [1], "tri": [], "blink": [2, 1], "signature": [1, 3], "graph": [4]}
        weights = dict.fromkeys(lists, 1)
        self.assertEqual(round_robin(lists.values()), [1, 2, 4, 3])
        self.assertEqual(fusion(sr, lists, {}, weights, "behavior", "conditioned"), [1, 2, 3, 4])
        self.assertEqual(fusion(sr, lists, {}, weights, "trace callers", "conditioned"), [1, 2, 4, 3])

    def test_bounded_cycle_and_fanout(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE edges (src, dst)")
            db.executemany("INSERT INTO edges VALUES (?,?)", [(1, i) for i in range(2, 32)] +
                           [(2, 3), (3, 1), *((i, i + 100) for i in range(2, 10))])
            ids = list(neighbors(db, [1], 2))
        self.assertEqual(ids[:8], list(range(2, 10)))
        self.assertNotIn(1, ids)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertLessEqual(len(ids), 24)

    def test_oracle_requires_complete_alternative_roles(self):
        targets = [("src", 1, 1), ("long", 1, 1), ("alt", 1, 1)]
        case = {"targets": targets, "required": True, "roles": {"producer": [0], "consumer": [1, 2]}}
        value = oracle(targets, case, {"src": ["yes"], "long": ["ø" * 5000], "alt": ["yes"]},
                       include_roles=True)
        self.assertTrue(value["ranked_complete5"])
        self.assertTrue(value["matched_complete5"][256])
        self.assertEqual(value["matched_recall5"][256], 2 / 3)


class PackingTest(unittest.TestCase):
    def test_utf8_budget_with_overlap_and_long_line(self):
        lines = {"café": ["é" * 500, "yes", "end"], "q": ["😀"]}
        a, b, c, d = ("café", 2, 3), ("café", 3, 3), ("q", 1, 1), ("café", 1, 1)
        cap = len((snippet(a, lines, 1) + "\n" + snippet(c, lines, 2)).encode())
        options = [(11, [a]), (12, [b]), (13, [c]), (14, [d])]
        spans, output, ids = pack(options, lines, cap, "rank")
        self.assertEqual((spans, ids), ([a, c], [11, 13]))
        self.assertEqual(len(output.encode()), cap)
        self.assertEqual(pack(options, lines, 1, "density"), ([], "", []))

    def test_matched_renderer_keeps_historical_prefix(self):
        lines = {"ở.py": ["á" * 505, "continues"], "b": ["🙂"] * 42}
        ranges = [("ở.py", 1, 2), ("b", 1, 42)]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for path, content in lines.items():
                (root / path).write_bytes(("\r\n".join(content) + "\r\n").encode())
            for n in (1, 256, 512, 1024):
                spans, out = matched_text(ranges, lines, n * 4)
                self.assertEqual(spans, common_output(root, ranges, n))
                self.assertEqual(spans, common_output(root, ranges, n, source=lines))
                self.assertLessEqual(len(out.encode()), n * 4)
