import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import smart_read as sr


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


if __name__ == "__main__":
    unittest.main()
