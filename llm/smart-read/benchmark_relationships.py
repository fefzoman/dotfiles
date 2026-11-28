"""SQLite snapshot graph used by the historical benchmark runners."""

import sqlite3
from collections import defaultdict

from smart_read_structure import dbt_refs, neighbors, python_imports, python_modules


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
