"""Source-boundary alternatives and bounded, budget-feasible evidence sets (W35–W36)."""

import ast
from dataclasses import dataclass

from benchmark_joint_selection import snippet


def syntax_boundaries(trees):
    return {
        path: [(min([node.lineno, *(d.lineno for d in node.decorator_list)]), node.end_lineno,
                tuple(stmt.end_lineno for stmt in node.body))
               for node in ast.walk(tree)
               if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
        for path, tree in trees.items() if tree is not None
    }


def alternatives(span, source, boundaries, query_terms, terms):
    path, start, end = span
    prefix = (path, start, min(end, start + 39))
    choices = []
    for a, b, statements in boundaries.get(path, ()):
        if not start <= a <= b <= end:
            continue
        limit = min(b, a + 39)
        ends = [line for line in statements if line <= limit]
        if not ends:
            continue
        # Prefix through a whole statement: never excise guards or earlier definitions.
        useful = [line for line in ends if query_terms & terms("\n".join(source[path][a - 1:line]))]
        if useful:
            choices.extend([(path, a, min(useful)), (path, a, max(ends))])
    if not choices:
        return prefix, prefix
    best = max(choices, key=lambda s: (len(query_terms & terms("\n".join(source[path][s[1] - 1:s[2]]))),
                                       s[1] == start, s[2] == end, -s[1], -s[2]))
    return prefix, best


@dataclass(frozen=True)
class Option:
    cid: int
    span: tuple
    cost: int
    quality: float
    coverage: frozenset


def options(pool, spans, spans_by_id, signals, source, query_terms, terms, *, protect=()):
    for rank, cid in enumerate(pool, 1):
        # Keep a protected first hit on its original display prefix.
        variants = spans_by_id[cid][:1] if cid in protect else spans_by_id[cid]
        for span in dict.fromkeys(variants):
            p, a, b = span
            if not spans[cid][1] <= a <= b <= spans[cid][2]:
                raise ValueError("span is outside its candidate")
            covered = query_terms & terms("\n".join(source[p][a - 1:b]))
            local = frozenset(("term", token) for token in covered)
            roles = frozenset(("role", role) for role in signals[cid]["roles"]) if covered else frozenset()
            yield Option(cid, span, len(snippet(span, source, 1).encode()) + 1, 1 / rank, local | roles)


def select_set(choices, cap, mode, *, protected=None):
    """Optimize an additive rank prior plus marginal distinct terms/roles, or coverage alone."""
    # Record the separator for each option and credit the initial separator once.
    def extend(state, index):
        score, used, covered, picked = state
        option = choices[index]
        if used + option.cost > cap + 1:
            return
        p, a, b = option.span
        if any(option.cid == choices[j].cid or (p == other[0] and a <= other[2] and other[1] <= b)
               for j in picked if (other := choices[j].span)):
            return
        gain = sum(1 if kind == "role" else .5 for kind, _ in option.coverage - covered)
        return score + gain + (0 if mode == "coverage" else option.quality), used + option.cost, \
            covered | option.coverage, (*picked, index)

    initial = (0.0, 0, frozenset(), ())
    if protected is not None and (first := next((i for i, o in enumerate(choices) if o.cid == protected), None)) is not None:
        initial = extend(initial, first)
        if initial is None:
            return ()
    states = [initial]
    best = initial

    def key(state):
        return state[0], -state[1], tuple(-i for i in state[3])

    for _ in range(5 - len(initial[3])):
        candidates = (new for state in states for i in range(
            state[3][-1] + 1 if state[3] and mode in ("beam", "exact") else 0, len(choices))
                      if (new := extend(state, i)) is not None)
        if mode == "exact":
            states = list(candidates)
        elif mode == "beam":
            states = sorted(candidates, key=key, reverse=True)[:16]
        else:
            top = max(candidates, key=lambda s: ((s[0] - best[0]) / (s[1] - best[1]), key(s)), default=None)
            states = [top] if top and top[0] > best[0] else []
        if not states:
            break
        best = max(best, max(states, key=key), key=key)
    return tuple(choices[i] for i in sorted(best[3]))


def render_set(selected, source, cap):
    output = "\n".join(snippet(option.span, source, rank) for rank, option in enumerate(selected, 1))
    if len(output.encode()) > cap:
        raise ValueError("evidence set exceeds its byte cap")
    return output
