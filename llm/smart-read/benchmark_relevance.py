"""Development-only, label-free ranking features for W31–W34."""

import ast
import math
import re
from collections import Counter
from itertools import combinations
from pathlib import PurePosixPath
from statistics import mean

from benchmark_continuation import STOP
from benchmark_joint import WEIGHTS

OPERATIONS = {
    "call": {"call", "invoke", "dispatch"},
    "write": {"assign", "mutate", "update", "write", "store", "set"},
    "return": {"return", "yield"},
    "guard": {"guard", "check", "validate", "reject", "filter"},
    "raise": {"raise", "throw", "fail", "error", "exception"},
    "join": {"join", "merge"},
    "aggregate": {"aggregate", "group", "sum", "count"},
}
PY_OPERATIONS = {ast.Call: "call", ast.Assign: "write", ast.AugAssign: "write", ast.AnnAssign: "write",
                 ast.Return: "return", ast.Yield: "return", ast.If: "guard", ast.Assert: "guard",
                 ast.Raise: "raise", ast.ExceptHandler: "raise"}
INTENT = {
    "import": r"\b(import\w*|modules?|dependenc\w*)\b",
    "lineage": r"\b(upstream|downstream|lineage|sources?|models?|pipeline)\b",
    "test": r"\b(tests?|regression|fixtures?)\b",
    "config": r"\b(config\w*|settings?|options?)\b",
    "trace": r"\b(trace|consum\w*|callers?|where else)\b",
}


def tokens(sr, value):
    return [w.lower() for w in sr.WORD.findall(sr.split_identifiers(value))
            if len(w) > 1 and w.lower() not in STOP]


def alignment_tokens(sr, value):
    # BM25 appends unordered identifier aliases; proximity must follow source order.
    return [part.lower() for word in sr.WORD.findall(value) for part in sr.CAMEL.findall(word)
            if len(part) > 1 and part.lower() not in STOP]


def source_tree(text):
    try:
        return ast.parse(text)
    except (SyntaxError, ValueError):
        return None


def prepare(sr, chunks, source):
    trees = {p: source_tree("\n".join(lines)) for p, lines in source.items() if p.endswith(".py")}
    operations = {p: [(n.lineno, PY_OPERATIONS[type(n)]) for n in ast.walk(tree) if type(n) in PY_OPERATIONS]
                  for p, tree in trees.items() if tree is not None}
    data = {}
    df = Counter()
    for cid, (path, start, end, symbol, body, segments) in chunks.items():
        body_tokens = alignment_tokens(sr, body)
        names = sorted({v for s in segments if start <= s["start"] <= end
                        for v in (s["name"], s["qualified"]) if v})
        metadata = set(tokens(sr, " ".join([path, symbol, *names])))
        behavior = {op for line, op in operations[path] if start <= line <= end} if path in operations else None
        if path.endswith(".sql"):
            # SQL keyword cues, not a dialect-aware operation parser.
            behavior = ({"join"} if re.search(r"\bjoin\b", body, re.I) else set()) | (
                {"aggregate"} if re.search(r"\b(group\s+by|sum\s*\(|count\s*\()", body, re.I) else set())
        vocab = set(tokens(sr, body))
        data[cid] = (body_tokens, vocab, metadata, names, behavior)
        df.update(vocab | metadata)
    return data, {t: 1 + math.log((len(data) + 1) / (n + 1)) for t, n in df.items()}, trees


def ordered_alignment(query, body, weights):
    """Best ordered alignment in a bounded token neighborhood, including exact phrases."""
    if not query:
        return 0.0
    longest = 0.0
    for i, token in enumerate(query):
        for j, candidate in enumerate(body):
            if token != candidate:
                continue
            score, at = weights[token], j
            for term in query[i + 1:]:
                # Search near the previous match rather than across the whole chunk.
                try:
                    at = body.index(term, at + 1, at + 9)
                except ValueError:
                    continue
                score += weights[term] / (1 + (at - j) / 8)
            longest = max(longest, score)
    return longest / sum(weights[t] for t in query)


def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]


def features(sr, query, chunks, data, idf, pool, ranks, boosts, blink, signature, edges):
    intent = {k for k, pattern in INTENT.items() if re.search(pattern, query, re.I)}
    seq = alignment_tokens(sr, query)
    q = set(tokens(sr, query))
    rarity = {t: idf.get(t, 1 + math.log(len(data) + 1)) for t in q}
    weight = math.fsum(rarity.values()) or 1
    op_query = {k for k, terms in OPERATIONS.items() if q & terms}
    identifier = sr.DEFINITION_QUERY.fullmatch(query.strip())
    name = identifier[1].casefold() if identifier else ""
    rows = {}
    for cid in pool:
        path, _, _, _, _, segments = chunks[cid]
        body, vocab, metadata, names, behavior = data[cid]
        folded = [value.casefold() for value in names]
        coverage = math.fsum(rarity[t] for t in q & vocab) / weight
        meta = math.fsum(rarity[t] for t in q & metadata) / weight
        semantic = blink.get(cid)
        rows[cid] = dict(
            body=coverage, metadata=meta, matching_terms=sorted(q & (vocab | metadata)),
            alignment=ordered_alignment(seq, body, rarity), exact=bool(name and name in folded),
            prefix=bool(len(name) >= 3 and any(n.startswith(name) for n in folded)),
            identifier_distance=min((edit_distance(name, n) for n in folded if len(n) <= 64), default=None)
            if 0 < len(name) <= 64 else None,
            normalized_identifier=bool(name and name.replace("_", "") in {n.replace("_", "") for n in folded}),
            path_match=query.strip().removeprefix("./") in (path, PurePosixPath(path).name),
            kinds=sorted({s["kind"] for s in segments if s["kind"]}),
            operations=sorted(behavior) if behavior is not None else None,
            behavior=len(behavior & op_query) / len(op_query) if behavior is not None and op_query else None,
            semantic=semantic, signature=signature.get(cid), ranks={k: r.get(cid) for k, r in ranks.items()},
            boost=boosts.get(cid, 0), edges=edges.get(cid, []), roles=[])
        if coverage or meta:
            if "test" in intent and re.search(r"(^|/)(test[s_]|fixtures?/)", path):
                rows[cid]["roles"].append("test-like")
            if "config" in intent and PurePosixPath(path).suffix in (".json", ".yml", ".yaml", ".toml", ".ini"):
                rows[cid]["roles"].append("config-like")
    for src, dst, kind, path, line in sorted({tuple(edge) for group in edges.values() for edge in group}):
        cue = "lineage" if kind == "dbt-model-ref" else "import"
        if not intent.intersection((cue, "trace")) or not all(
            c in rows and (rows[c]["body"] or rows[c]["metadata"]) for c in (src, dst)
        ):
            continue
        rows[src]["roles"].append(f"{cue}:consumer")
        rows[dst]["roles"].append(f"{cue}:dependency")
    for f in rows.values():
        f["roles"] = sorted(set(f["roles"]))
    return sorted(intent), rows


def fusion(pool, ranks, boosts, k, variant, identifier):
    def vote(channel, cid):
        rank = ranks[channel].get(cid)
        return WEIGHTS[channel] / (k + rank) if rank is not None else 0.0

    lexical = ("lex", "tri", "signature")
    # Identical rankings carry no extra evidence, even in the capped variant.
    unique = {tuple(ranks[c].items()): c for c in sorted(lexical, key=WEIGHTS.get)}
    votes = {cid: sorted((vote(c, cid) for c in unique.values()), reverse=True) for cid in pool}
    family = {cid: i for i, cid in enumerate(sorted(pool, key=lambda c: (-votes[c][0], c)), 1)}
    result = {}
    for cid in pool:
        v = votes[cid]
        semantic = vote("blink", cid)
        match variant:
            case "flat":
                value = sum(vote(c, cid) for c in WEIGHTS)
            case "family-rrf":
                value = (.7 / (k + family[cid]) if v[0] else 0) + semantic
            case "saturated":
                value = v[0] + min(v[0] / 4, sum(v[1:]) / 4) + semantic
            case "conditional":
                value = v[0] + semantic * (.5 if identifier else 1)
            case "percentile":
                value = max((1 - (ranks[c][cid] - 1) / len(ranks[c])
                             for c in lexical if cid in ranks[c]), default=0)
                rank = ranks["blink"].get(cid)
                value = (value + (1 - (rank - 1) / len(ranks["blink"]) if rank else 0)) / k
            case "family-max":
                value = v[0] + semantic
            case _:
                raise ValueError(variant)
        result[cid] = boosts.get(cid, 0) + value
    return result


def rank_scores(rows, omit=None):
    result = {}
    for cid, f in rows.items():
        semantic = max(0, *f["semantic"]) if f["semantic"] is not None else 0
        signals = dict(lexical=f["body"], structure=f["metadata"], semantic=semantic,
                       behavior=f["behavior"] or 0)
        prior = 2 * bool(f["boost"] or f["exact"] or f["path_match"])
        result[cid] = prior + mean(v for k, v in signals.items() if k != omit)
    return result


def ordered(scores):
    return sorted(scores, key=lambda c: (-scores[c], c))


def overlap(ranks):
    result = {}
    for a, b in combinations(ranks, 2):
        common = ranks[a].keys() & ranks[b].keys()
        n = len(common)
        x, y = ({c: i for i, c in enumerate(sorted(common, key=ranks[k].get))} for k in (a, b))
        result[a + ":" + b] = dict(shared=n, union=len(ranks[a].keys() | ranks[b].keys()),
                                    spearman=1 - 6 * sum((x[c] - y[c])**2 for c in common) /
                                    (n * (n**2 - 1)) if n > 1 else None)
    return result
