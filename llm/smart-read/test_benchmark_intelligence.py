"""Targeted checks for label-free W30–W38 research evaluation."""

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import smart_read
from benchmark_evidence import Option, alternatives, render_set, select_set, syntax_boundaries
from benchmark_intelligence import inputs, review_items, snapshot
from benchmark_relevance import alignment_tokens, features, fusion, ordered_alignment, overlap, source_tree, tokens


class ResearchRankingTest(unittest.TestCase):
    def test_family_votes_ignore_identical_representation_and_do_not_use_graph_membership(self):
        ranks = dict(lex={1: 1, 2: 2}, tri={}, signature={}, blink={2: 1}, graph={3: 1})
        for variant in ("family-max", "family-rrf", "saturated", "conditional", "percentile"):
            baseline = fusion([1, 2, 3], ranks, {}, 60, variant, False)
            self.assertEqual(baseline, fusion([1, 2, 3], ranks | {"signature": dict(ranks["lex"])}, {}, 60,
                                              variant, False))
            self.assertEqual(baseline[3], 0)
        self.assertGreater(fusion([1, 2, 3], ranks, {}, 60, "flat", False)[3], 0)
        self.assertEqual(overlap(ranks | {"signature": {2: 1, 1: 2}})["lex:signature"]["spearman"], -1)

    def test_role_requires_specific_intent_and_relevant_endpoints(self):
        chunks = {i: (f"{i}.sql", 1, 1, "", "buyer", []) for i in (1, 2, 3)}
        data = {i: (["buyer"], {"buyer"}, set(), [], None) for i in (1, 2)}
        data[3] = (["wrong"], {"wrong"}, set(), [], None)
        edges = {1: [(1, 2, "dbt-model-ref", "1.sql", 1), (1, 3, "dbt-model-ref", "1.sql", 1)]}
        args = (chunks, data, {}, [1, 2, 3], {}, {}, {}, {}, edges)
        _, f = features(smart_read, "trace buyer lineage", *args)
        self.assertEqual([f[i]["roles"] for i in (1, 2, 3)], [["lineage:consumer"], ["lineage:dependency"], []])
        _, f = features(smart_read, "find buyer", *args)
        self.assertEqual(f[1]["roles"], [])
        self.assertIsNone(f[1]["semantic"])
        self.assertEqual(alignment_tokens(smart_read, "buyerTotal buyer_total"), ["buyer", "total", "buyer", "total"])
        self.assertGreater(ordered_alignment(["buyer", "total"], ["buyer", "total"], {"buyer": 1, "total": 1}),
                           ordered_alignment(["buyer", "total"], ["total", "buyer"], {"buyer": 1, "total": 1}))


class EvidenceSetTest(unittest.TestCase):
    def test_ast_variant_preserves_decorator_signature_and_guard(self):
        prefix = ["# unrelated"] * 35
        lines = prefix + ["@decorate", "def lookup(value):", "    if not value:", "        return None",
                          "    prepared = normalize(value)", "    return fetch(prepared)"]
        source = {"x.py": lines}
        bounds = syntax_boundaries({"x.py": source_tree("\n".join(lines)), "bad.py": source_tree("def :")})
        a, b = alternatives(("x.py", 1, 41), source, bounds, {"fetch"}, lambda s: set(tokens(smart_read, s)))
        self.assertEqual(a, ("x.py", 1, 40))
        self.assertEqual(b, ("x.py", 36, 41))
        self.assertNotIn("bad.py", bounds)

    def test_exact_beats_density_and_honors_cap_unique_identity_and_overlap(self):
        a, b, c = ("ñ.py", 1, 1), ("ñ.py", 1, 2), ("z.py", 1, 1)
        source = {"ñ.py": ["é", "🦉"], "z.py": ["line"]}
        from benchmark_joint_selection import snippet

        def option(cid, span, quality, terms):
            return Option(cid, span, len(snippet(span, source, 1).encode()) + 1, quality,
                          frozenset(("term", t) for t in terms))

        x, y, z = option(1, a, 1, "a"), option(1, b, 0, "abcde"), option(2, c, .5, "f")
        conflict = option(3, a, 0, "a")
        cap = y.cost + z.cost - 1
        selected = select_set([x, y, z, conflict], cap, "exact")
        self.assertEqual(selected, (y, z))
        self.assertEqual(len(render_set(selected, source, cap).encode()), cap)
        self.assertEqual(select_set([x, y, z], cap, "exact", protected=1), (x, z))
        self.assertEqual(select_set([x, y], 1, "exact", protected=1), ())

    def test_blind_queue_deduplicates_and_hides_rank_and_sentinels(self):
        spans = [("a.py", 1, 1), ("b.py", 1, 2)]
        indexing = {"dev": {"chunk_ids": {"1": spans[0], "2": spans[1]},
                            "source_hashes": {"a.py": "1", "b.py": "2"}}}
        row = dict(repo="dev", id="q", query="find function", arms={"named": dict(ranges=spans[:1], ids=[1])},
                   packing={1024: {"named": {"spans": spans[:1]}}})
        pool, audit = review_items([row], indexing, {})
        self.assertEqual(len(pool), 2)
        self.assertEqual(pool, review_items([row], indexing, {})[0])
        self.assertEqual(set(pool[0]), {"schema", "item", "query_id", "query", "repo", "path",
                                       "start", "end", "source_sha256"})
        self.assertIn(["unpooled-sample"], audit.values())

    def test_snapshot_digest_rejects_changed_bytes(self):
        from unittest.mock import Mock

        db = Mock()
        db.execute.side_effect = [[], []]
        sr = SimpleNamespace(file_signature=lambda _: None, read_current=lambda *_: b"changed")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "x.py").touch()
            with self.assertRaisesRegex(ValueError, "snapshot changed"):
                snapshot(sr, db, root, dict(chunk_ids={}, source_hashes={"x.py": "before"}))

    def test_control_trace_rejects_extra_query(self):
        from benchmark import DATA
        from benchmark_joint import file_hash

        manifest = {p: file_hash(DATA / "v3" / p) for p in ("repos.json", "qrels.jsonl", "continuation-dev.jsonl")}
        with self.assertRaisesRegex(ValueError, "only the pinned"):
            inputs(dict(engine_sha256="hash", manifest=manifest, rows=[{"id": "not-dev"}], indexing={}),
                   {"dev-only": {}}, {}, "hash")
