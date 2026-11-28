"""Label-free structural evidence traces; reviewed compatibility is evaluation-only."""

import argparse
import ast
import json
import os
import re
import tempfile
from contextlib import closing
from pathlib import Path

from benchmark import DATA, timed
from benchmark_intelligence import inputs, snapshot
from benchmark_joint import file_hash
from benchmark_joint_report import load
from benchmark_relevance import source_tree, tokens
from benchmark_oracle import W9
from benchmark_v3 import corpora_at, engine

CUES = {
    "implementation": r"\b(implement\w*|defin\w*)\b",
    "caller": r"\b(call(?:s|ed|ing|ers?)?|invok\w*)\b",
    "consumer": r"\b(consum\w*|reads?|uses?)\b",
    "execution": r"\b(run\w*|execut\w*|behav\w*|precedence|fallback|handles?)\b",
    "contract": r"\b(config\w*|contract\w*|defaults?|options?)\b",
    "upstream": r"\b(upstream|lineage|inputs?|trace)\b",
    "downstream": r"\b(downstream|outputs?|trace)\b",
    "verification": r"\b(tests?|regressions?|assert\w*|verif\w*)\b",
    "error_origin": r"\b(errors?|raises?|fails?|diagnostics?)\b",
}
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def python_facts(tree):
    """Record syntax, not runtime dispatch or proof of relevance."""
    def walk(node, owner, declaration, prefix_end):
        if isinstance(node, DEFS):
            owner = ".".join(filter(None, (owner, node.name)))
            declaration = min([node.lineno, *(d.lineno for d in node.decorator_list)])
            prefix_end = node.end_lineno
            yield "implementation", "definition", owner, declaration, node.end_lineno, declaration, prefix_end
            for arg in ast.walk(node.args) if not isinstance(node, ast.ClassDef) else ():
                if isinstance(arg, ast.arg):
                    yield "contract", "parameter", arg.arg, arg.lineno, arg.end_lineno, declaration, prefix_end
        if isinstance(node, ast.Call):
            yield "caller", "call-syntax", ast.unparse(node.func), node.lineno, node.end_lineno, declaration, prefix_end
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
            yield "consumer", "attribute-read", node.attr, node.lineno, node.end_lineno, declaration, prefix_end
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                yield "execution", "assignment", ast.unparse(target), node.lineno, node.end_lineno, declaration, prefix_end
        syntax = {ast.If: ("execution", "guard"), ast.Match: ("execution", "match"),
                  ast.Return: ("execution", "return"), ast.Raise: ("error_origin", "raise"),
                  ast.Assert: ("verification", "assert")}
        if type(node) in syntax:
            role, kind = syntax[type(node)]
            yield role, kind, owner, node.lineno, node.end_lineno, declaration, prefix_end
        for child in ast.iter_child_nodes(node):
            end = child.end_lineno if isinstance(node, DEFS) and child in node.body else prefix_end
            yield from walk(child, owner, declaration, end)

    return list(walk(tree, "", None, None))


def candidate_facts(lines, path):
    if not path.endswith((".py", ".pyi")) or (tree := source_tree("\n".join(lines))) is None:
        return None
    return python_facts(tree)


def role_features(sr, query, ids, chunks, facts, edges, limit=5):
    intent = [k for k, pattern in CUES.items() if re.search(pattern, query, re.I)]
    q = set(tokens(sr, query))
    matches = {}
    for cid in ids:
        path, a, b, *_ = chunks[cid]
        observed = facts[path]
        matches[cid] = None if observed is None else [
            [role, kind, symbol, [path, first, last],
             [path, start, end] if start is not None and a <= start <= first <= last <= end <= b else None]
            for role, kind, symbol, first, last, start, end in observed
            if role in intent and a <= first <= last <= b and q.intersection(tokens(sr, symbol))]
    selected = {r: [c for c in ids if any(m[0] == r for m in matches[c] or [])][:limit] for r in intent}
    relationships = {c: [e for e in group if a_contains(chunks[int(c)], e[3], e[4])
                         and (e[2] == "python-import" and "upstream" in intent
                              or e[2] == "dbt-model-ref" and {"upstream", "downstream"}.intersection(intent))]
                     for c, group in edges.items() if int(c) in matches}
    return dict(inferred_roles=intent, matches=matches, in_pool_role_shortlists=selected,
                source_relationships={c: rels for c, rels in relationships.items() if rels})


def a_contains(chunk, path, line):
    return chunk[0] == path and chunk[1] <= line <= chunk[2]


def reviewed_coverage(shown, alternatives):
    """Evaluate against one compatible reviewed alternative at a time, never a role union."""
    results = []
    for alternative in alternatives:
        roles = {
            role for role, needed in alternative["required"].items()
            if all(any(p == s["path"] and a <= s["start"] <= s["end"] <= b for p, a, b in shown) for s in needed)
        }
        if alternative["required"]:
            results.append((len(roles) / len(alternative["required"]), roles == alternative["required"].keys()))
    return max(results, default=(None, False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for k in ("corpus", "control", "output"):
        parser.add_argument(k, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("use a new output path")
    os.environ["SMART_READ_SQL_PARSER"] = "regex"
    control = load(args.control)
    digest = file_hash(args.control)
    if digest != load(DATA / "v3/relevance-intelligence-results.json")["metadata"]["control_sha256"]:
        parser.error("expected pinned W39 controls")
    corpora = dict(corpora_at(args.corpus, "dev", continuation=True))
    rows, build = [], {}
    with tempfile.TemporaryDirectory(prefix="smart-read-w44-") as tmp:
        sr, sha = engine(Path(tmp), W9)
        pinned = inputs(control, {r["id"]: r for _, cases in corpora.values() for r in cases}, corpora, sha)
        for repo, (root, cases) in corpora.items():
            with closing(sr.connect(root)) as db:
                sr.refresh(db, root)
                chunks, source = snapshot(sr, db, root, control["indexing"][repo])
            facts, ms = timed(lambda: {p: candidate_facts(lines, p) for p, lines in source.items()})
            build[repo] = dict(ms=ms, parsed_sources=sum(v is not None for v in facts.values()),
                               unsupported_or_unparsed=sum(v is None for v in facts.values()))
            for case in cases:
                row = pinned[case["id"]]
                ids = row["traces"]["identifier-tier"]["fused"]
                result, ms = timed(role_features, sr, case["query"], ids, chunks, facts, row["graph"])
                rows.append(dict(id=case["id"], ms=ms, **result))
    with args.output.open("x") as stream:
        json.dump(dict(schema="w44-structural-v1", engine_sha256=sha, control_sha256=digest, build=build, rows=rows), stream)


if __name__ == "__main__":
    main()
