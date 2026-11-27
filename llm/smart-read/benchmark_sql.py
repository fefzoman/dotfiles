"""Compare SQL range accuracy and initial indexing on the W4 fixtures."""

import json
import statistics
import subprocess
import tempfile
from contextlib import closing
from pathlib import Path
from time import perf_counter
from unittest.mock import patch

import smart_read as sr


FIXTURES = Path(__file__).resolve().parent / "benchmark/w4-fixtures"
JUDGMENTS = {
    "order_rollup.sql": {(1, 14), (15, 17), (2, 6), (7, 11)},
    "current_rates.sql": {(1, 9), (10, 11), (2, 6)},
}


def main():
    with tempfile.TemporaryDirectory(prefix="smart-read-sql-") as folder:
        root = Path(folder)
        subprocess.run(["git", "init", "-q", root], check=True)
        for file in sorted(FIXTURES.glob("*.sql")):
            for copy in range(40):
                (root / f"{copy:02d}_{file.name}").write_bytes(file.read_bytes())
        report = {"judgments": {name: sorted(spans) for name, spans in JUDGMENTS.items()}, "files": 80, "runs": 7}
        for mode in ("regex", ""):
            with patch.dict(sr.os.environ, {"SMART_READ_SQL_PARSER": mode, "SMART_READ_SQL_DIAGNOSTICS": "0"}):
                identity = sr.sql_parser_identity()
                if not mode and identity == "sql-regex-v1":
                    raise SystemExit("install the optional SQL parser extra before comparing")
                matches = {}
                for name, expected in JUDGMENTS.items():
                    lines = (FIXTURES / name).read_text().splitlines()
                    regions = {(part.start, part.end) for segment in sr.segments_of(name, lines)
                               for part in (segment, *segment.members)}
                    matches[name] = {"matched": sorted(expected & regions), "extra": sorted(regions - expected)}
                timings = []
                for _ in range(report["runs"]):
                    with closing(sr.connect(root, memory=True)) as db:
                        start = perf_counter()
                        assert sr.refresh(db, root) == report["files"]
                        timings.append((perf_counter() - start) * 1e3)
                report[identity] = {"boundaries": matches, "median_initial_ms": statistics.median(timings)}
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
