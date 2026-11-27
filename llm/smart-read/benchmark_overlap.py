"""Compare W2 and current default snippets on parser-generated overlaps."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from benchmark import HERE, duplicates, quality, snippet_spans

CONTROL = "633dd2c82485eba9110489f88b15d4497fabb635"
MARKERS = ("quarterledger", "rollupinvoice", "warehousecarry")
TOP_K = 5


def main():
    with tempfile.TemporaryDirectory(prefix="smart-read-overlap-") as folder:
        work = Path(folder).resolve()
        root = work / "corpus"
        subprocess.run(["git", "init", "-q", root], check=True)
        old = work / "w2.py"
        old.write_bytes(subprocess.check_output(
            ["git", "-C", HERE, "show", f"{CONTROL}:llm/smart-read/smart_read.py"]))
        for marker in MARKERS:
            # A large class header and its decorated method share source lines.
            (root / f"{marker}.py").write_text(
                "class Report:\n" + f'    @tag("{marker} requires review before manual posting")\n' * 58
                + "    def prepare(self):\n        return None\n"
                + f'    def finish(self):\n        result = "{marker}"\n'
                + "        result = result.strip()\n" * 23 + "        return result\n")

        results = {}
        for label, cli in (("w2", old), ("w3", HERE / "smart_read.py")):
            rows = []
            for marker in MARKERS:
                path = f"{marker}.py"
                targets = [(path, 1, 2), (path, 63, 63)]
                out = subprocess.check_output(
                    [sys.executable, cli, "search", "--lexical", "-k", str(TOP_K), marker],
                    cwd=root, env={**os.environ, "SMART_READ_CACHE": str(work / label)},
                ).decode("utf-8")
                spans = snippet_spans(out)
                rows.append({"query": marker, "targets": targets, "snippets": spans,
                             "duplicates": duplicates(spans), "recall": quality(spans, targets)["recall5"],
                             "bytes": len(out.encode()), "estimated_tokens": len(out) / 4})
            results[label] = rows
        print(json.dumps({"control": CONTROL, "k": TOP_K, "estimate": "Unicode characters / 4", **results},
                         indent=2))


if __name__ == "__main__":
    main()
