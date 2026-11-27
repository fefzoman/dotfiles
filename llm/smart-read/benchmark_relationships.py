"""Static, snapshot-local typed retrieval edges for the continuation benchmark."""

import ast
import re
import sqlite3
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
    trees = {}
    for path, source in sources.items():
        try:
            trees[path] = ast.parse(source)
        except (SyntaxError, ValueError):
            continue
    for path, tree in trees.items():
        package = packages.get(path, ())
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Import, ast.ImportFrom)):
                continue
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
                    if dest in trees:
                        destinations.extend((dest, decl.lineno) for decl in trees[dest].body
                                            if isinstance(decl, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                                            and decl.name == name)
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


def relationship_index(chunks, sources, *, dbt=False):
    by_path = defaultdict(list)
    for cid, (path, a, b, *_) in chunks.items():
        by_path[path].append((a, b, cid))
    imports = python_imports({p: t for p, t in sources.items() if p.endswith(".py")})
    models = dbt_refs({p: t for p, t in sources.items() if p.startswith("models/") and p.endswith(".sql")}) if dbt else ()
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE edges (src, dst, type, path, line, PRIMARY KEY(src,dst,type,path,line)) WITHOUT ROWID")
    db.execute("CREATE INDEX inbound ON edges(dst,src)")
    for path, line, dest, dest_line, kind in (*imports, *models):
        left = [cid for a, b, cid in by_path[path] if a <= line <= b]
        right = [cid for a, b, cid in by_path[dest] if a <= dest_line <= b]
        db.executemany("INSERT OR IGNORE INTO edges VALUES (?,?,?,?,?)",
                       ((a, b, kind, path, line) for a in left for b in right))
    return db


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
