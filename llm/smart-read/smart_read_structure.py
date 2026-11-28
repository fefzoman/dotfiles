"""Source-derived metadata, typed relationships, and Python evidence facts."""

import ast
import re
from collections import defaultdict
from pathlib import Path

DBT_REF = re.compile(r"""\{\{[-+]?\s*ref\(\s*(['"])([A-Za-z_]\w*)\1\s*\)\s*[-+]?\}\}""")


def python_modules(paths):
    modules = defaultdict(list)
    for path in sorted(paths):
        parts = Path(path).with_suffix("").parts
        if parts[0] == "src":
            parts = parts[1:]
        if parts and parts[-1] == "__init__":
            parts = parts[:-1]
        if parts and all(p.isidentifier() for p in parts):
            modules[parts].append(path)
    return modules


def python_imports(sources):
    modules = python_modules(sources)
    packages = {path: module if Path(path).stem == "__init__" else module[:-1]
                for module, paths in modules.items() for path in paths}
    declarations, imports = {}, {}
    for path, source in sources.items():
        try:
            tree = ast.parse(source)
        except (SyntaxError, ValueError, RecursionError):
            continue
        declarations[path] = defaultdict(list)
        for node in tree.body:
            if isinstance(node, DEFS):
                declarations[path][node.name].append(node.lineno)
        imports[path] = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
    for path, nodes in imports.items():
        package = packages.get(path, ())
        for node in nodes:
            if isinstance(node, ast.Import):
                imports = [(tuple(alias.name.split(".")), None) for alias in node.names]
            else:
                if node.level and node.level > len(package):
                    continue
                prefix = package[:len(package) - node.level + 1] if node.level else ()
                module = prefix + tuple(node.module.split(".") if node.module else ())
                imports = [(module, alias.name) for alias in node.names if alias.name != "*"]
            for module, name in imports:
                # Resolve a declared binding or a uniquely named submodule, not a runtime call.
                destinations = []
                if name and len(modules.get(module, ())) == 1:
                    dest = modules[module][0]
                    destinations.extend((dest, line) for line in declarations.get(dest, {}).get(name, ()))
                submodule = module + (name,) if name else module
                destinations.extend((dest, 1) for dest in modules.get(submodule, ()))
                if len(destinations) == 1:
                    dest, line = destinations[0]
                    if dest != path:
                        yield path, node.lineno, dest, line, "python-import"


def dbt_refs(sources):
    models = defaultdict(list)
    for path in sources:
        models[Path(path).stem].append(path)
    for path, source in sources.items():
        # Do not turn Jinja/SQL comments, packages or dynamic expressions into edges.
        mask = lambda m: "".join("\n" if c == "\n" else " " for c in m[0])
        code = re.sub(r"\{#.*?#\}|/\*.*?\*/|--[^\n]*", mask, source, flags=re.S)
        for match in DBT_REF.finditer(code):
            if len(models[match[2]]) == 1:
                dest = models[match[2]][0]
                if path != dest:
                    yield path, source.count("\n", 0, match.start()) + 1, dest, 1, "dbt-model-ref"


def metadata(path, start, end, symbol, body, parts):
    names = " ".join(p["qualified"] or p["name"] or "" for p in parts)
    lines = body.split("\n")
    signatures = [lines[p["start"] - start].strip() for p in parts if start <= p["start"] <= end]
    return f"{path}\n{symbol}\n{names}\n" + "\n".join(signatures)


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


def python_facts(tree, *, qualified_reads=False):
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
            name = ast.unparse(node) if qualified_reads else node.attr
            yield "consumer", "attribute-read", name, node.lineno, node.end_lineno, declaration, prefix_end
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


def neighbors(db, seeds, depth):
    seen = set(seeds)
    frontier = seeds
    for _ in range(depth):
        new = []
        for cid in frontier:
            for other, in db.execute("SELECT dst FROM edges WHERE src=? UNION SELECT src FROM edges WHERE dst=? ORDER BY 1 LIMIT 8",
                                     (cid, cid)):
                if other not in seen:
                    seen.add(other)
                    new.append(other)
        frontier = new[:16]
        yield from frontier
