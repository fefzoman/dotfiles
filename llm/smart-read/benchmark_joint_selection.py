"""Fixed-pool ranking and byte-feasible source packing for the joint benchmark."""

import re

RELATION = re.compile(r"\b(where else|which files|trace|consumer\w*|callers?|imports?|setup|tests?|regression)\b", re.I)


def fusion(sr, lists, boost, weights, query, variant):
    """Reuse the exact union; change only votes and tie ordering."""
    scores = dict(boost)
    family = {}
    for name, ids in lists.items():
        for rank, cid in enumerate(ids, 1):
            scores.setdefault(cid, 0.0)
            vote = weights[name] / (sr.RRF_K + rank)
            if variant == "conditioned" and name == "graph" and not RELATION.search(query):
                continue
            if name in ("lex", "signature"):
                family[cid] = max(family.get(cid, 0.0), vote)
            else:
                scores[cid] += vote
    return sorted(scores, key=lambda c: (-(scores[c] + family.get(c, 0.0)), c))


def evidence_options(pool, chunks, terms, words, segments):
    for cid in pool[:20]:
        p, a, b, _, body, parts = chunks[cid]
        head = p, a, min(b, a + 39)
        options = [head]
        if segments:
            lines = body.split("\n")
            choices = [(p, part["start"], part["end"]) for part in parts
                       if part["kind"] in ("function", "method", "class", "section", "config")
                       and a <= part["start"] <= part["end"] <= b and part["end"] - part["start"] < 40]
            if choices:
                def merit(s):
                    _, start, end = s
                    return len(terms & words("\n".join(lines[start - a:end - a]))), start == a, -(end - start), -start

                alternate = max(choices, key=merit)
                if alternate != head and merit(alternate)[0] > 0:
                    options.append(alternate)
        yield cid, options


def snippet(span, lines, rank):
    p, a, b = span
    if not 1 <= a <= b <= len(lines[p]):
        raise ValueError(f"invalid source span {span}")
    return f"[{rank}] {p}:{a}-{b}\n" + "".join(
        f"{i:>5}  {lines[p][i - 1]}\n" for i in range(a, b + 1))


def matched_text(spans, lines, cap):
    """Materialize the historical common renderer's complete-line prefix."""
    out, shown, used = [], [], 0
    for rank, (p, a, b) in enumerate(spans, 1):
        if not 1 <= a <= b <= len(lines[p]):
            raise ValueError(f"invalid source span {(p, a, b)}")
        body = (f"{i:>5}  {lines[p][i - 1]}\n" for i in range(a, min(b, a + 39) + 1))
        parts = (f"[{rank}] {p}:{a}-{b}\n", *body)
        last = a - 1
        for i, line in enumerate(parts):
            cost = len(line.encode())
            if used + cost > cap:
                shown.append((p, a, last))
                return shown, "".join(out)
            out.append(line)
            used += cost
            if i:
                last += 1
        shown.append((p, a, last))
        if used < cap and rank < len(spans):
            out.append("\n")
        used += 1
    return shown, "".join(out)


def pack(options, lines, cap, variant, edges=frozenset()):
    """Choose at most five source excerpts; only original, complete UTF-8 lines."""
    costs = {span: len(snippet(span, lines, 1).encode()) for _, spans in options for span in spans}
    out, used, chosen, selected = [], 0, set(), []
    while len(out) < 5:
        best = None
        for rank, (cid, spans) in enumerate(options, 1):
            if cid in chosen:
                continue
            for option, span in enumerate(spans):
                p, a, b = span
                cost = costs[span] + bool(out)
                if used + cost > cap or any(p == path and a <= end and start <= b for path, start, end in out):
                    continue
                connected = bool(out and p != out[0][0] and frozenset((cid, selected[0])) in edges)
                if not out or variant == "rank":
                    priority = (0, -rank, -option)
                else:
                    priority = (int(connected), 1 / (rank * cost), -rank, -option)
                if best is None or priority > best[0]:
                    best = priority, cid, span, cost
        if best is None:
            break
        _, cid, span, cost = best
        out.append(span)
        chosen.add(cid)
        selected.append(cid)
        used += cost
    output = "\n".join(snippet(span, lines, rank) for rank, span in enumerate(out, 1))
    assert len(output.encode()) == used <= cap
    return out, output, selected
