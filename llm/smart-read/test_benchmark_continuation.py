import unittest

from benchmark_continuation import select
from benchmark_oracle import oracle
from benchmark_relationships import dbt_refs, neighbors, python_imports, relationship_index
from benchmark_v3 import scores


class OracleTest(unittest.TestCase):
    def test_duplicate_ranges_and_split_targets(self):
        a, b = ("p", 1, 1), ("q", 2, 2)
        source = {"p": ["ü" * 600], "q": ["x" * 300, "b"]}
        value = oracle([a, a, b], {"targets": [a, b, ("q", 1, 2)]}, source)
        self.assertEqual(value["recall5"], 2 / 3)
        self.assertEqual(value["matched_recall5"][256], 1 / 3)
        self.assertEqual(value["matched_recall5"][512], 2 / 3)

    def test_multi_span_evidence_and_full_cost_before_next_hit(self):
        a, b = ("p", 1, 1), ("q", 1, 1)
        source = {"p": ["a", "x" * 5000], "q": ["b", "x" * 5000]}
        value = oracle([("p", 1, 2), ("q", 1, 2)], {"targets": [a, b]}, source)
        self.assertEqual(value["recall5"], 1)
        self.assertEqual(value["matched_recall5"][1024], .5)


class RelationshipTest(unittest.TestCase):
    def test_qualified_alias_ignores_same_basename_and_dynamic_calls(self):
        source = {"src/pkg/client.py": "from .core import run as go\ngo()\ngetattr(obj, 'run')()\n",
                  "src/pkg/core.py": "\ndef run(): pass\n", "src/other/core.py": "def run(): pass\n"}
        self.assertEqual(list(python_imports(source)), [("src/pkg/client.py", 1, "src/pkg/core.py", 2, "python-import")])
        chunks = {1: ("src/pkg/client.py", 1, 3), 2: ("src/pkg/core.py", 1, 2)}
        db = relationship_index(chunks, source)
        try:
            self.assertEqual(list(neighbors(db, [2], 2)), [1])
        finally:
            db.close()
        del source["src/pkg/core.py"]
        self.assertEqual(list(python_imports(source)), [])

    def test_ambiguous_import_and_dbt_refs(self):
        source = {"src/pkg/client.py": "from .core import run\n",
                  "src/pkg/core.py": "def run(): pass\ndef run(): pass\n"}
        self.assertEqual(list(python_imports(source)), [])
        source = {"models/a.sql": "-- {{ ref('b') }}\nselect * from {{ ref('b') }}\n"
                                  "select * from {{ ref('pkg', 'b') }}\n", "models/b.sql": "select 1\n"}
        self.assertEqual(list(dbt_refs(source)), [("models/a.sql", 2, "models/b.sql", 1, "dbt-model-ref")])
        source["models/other/b.sql"] = ""
        self.assertEqual(list(dbt_refs(source)), [])


class SelectionTest(unittest.TestCase):
    def test_required_roles_accept_alternatives_not_optional_support(self):
        primary, consumer_a, consumer_b, support = ((p, 1, 1) for p in ("impl", "a", "b", "doc"))
        case = {"targets": [primary, consumer_a, consumer_b, support], "required": True,
                "roles": {"implementation": [0], "consumer": [1, 2]}}
        self.assertEqual(scores([primary, consumer_b], case)["required5"], 1)
        self.assertEqual(scores([primary, support], case)["required5"], 0)

    def test_cost_never_displaces_first_result(self):
        chunks = {1: ("a", 1, 1, "", "one", []), 2: ("b", 1, 1, "", "ü" * 4000, []),
                  3: ("c", 1, 1, "", "three", [])}
        self.assertEqual(select([1, 2, 3], chunks, {}, "cost", set(), depth=2), [1, 3, 2])
