"""Explicit preview indexing and retrieval. Search never encodes passages."""
import ast
import hashlib
import heapq
import json
import os
import re
import sqlite3
import stat
import sys
from collections import defaultdict
from pathlib import Path
from time import perf_counter

import smart_read as sr
from smart_read_models import (BLINK, JINA, BATCH, FORMATS, QUERY_CHARS, assets, check_assets, encoder, maxsim)
from smart_read_structure import CUES, dbt_refs, metadata, neighbors, python_facts, python_imports

SCHEMA = "-preview1"
STOP = frozenset("a an and are as can does find for from how in is it of on or that the to use what when where which who with".split())
SHELL = re.compile(rb"#![ \t]*(?:/[^\s]+/|/)(?:ba|da|z)?sh(?:[ \t]+[^\r\n]*)?|"
                   rb"#![ \t]*/[^\s]+/env[ \t]+(?:-S[ \t]+)?(?:ba|da|z)?sh(?:[ \t]+[^\r\n]*)?")
LIMIT = {"blink": 25_000, "jina": 4096}
DEPTH = 30
EDGE_LIMIT = 100_000
GRAPH_BYTES = 16 * 1024 * 1024


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def words(text):
    return {w.lower() for w in sr.WORD.findall(sr.split_identifiers(text)) if len(w) > 1 and w.lower() not in STOP}


def discover(root, shell):
    listed = sr.git_files(root, "-co", "--exclude-standard")
    tracked = sr.git_files(root, "-c") if shell else []
    if listed is None or tracked is None:
        raise sr.EmbeddingError("Git discovery failed; refusing to use an unknown preview scope")
    tracked = set(tracked)
    for name in dict.fromkeys(listed):
        p = Path(name)
        standard = p.suffix.lower() in sr.TEXT_SUFFIXES or p.name in sr.TEXT_NAMES
        if not standard and not (name in tracked and p.suffix.lower() in ("", ".bats")):
            continue
        file = root / name
        try:
            info = file.stat(follow_symlinks=False)
        except (FileNotFoundError, NotADirectoryError):
            continue
        if not stat.S_ISREG(info.st_mode) or info.st_size > sr.MAX_FILE_BYTES or file.resolve() != file:
            continue
        sig = sr.file_signature(info)
        if not standard and not p.suffix:
            header = sr.read_current(file, root, sig, header=256)
            if header is None:
                raise sr.EmbeddingError("source changed or is unreadable during preview discovery")
            line, sep, _ = header.partition(b"\n")
            if (not sep and len(header) == 256) or not SHELL.fullmatch(line.rstrip(b"\r")):
                continue
        yield name, sig


def snapshot(root, shell):
    current = {}
    for name, sig in discover(root, shell):
        raw = sr.read_current(root / name, root, sig)
        if raw is None:
            raise sr.EmbeddingError("source changed or is unreadable during preview refresh")
        current[name] = sig, digest(raw)
    return current


def open_preview(db, root):
    db.executescript("""
        BEGIN;
        CREATE TABLE IF NOT EXISTS preview_vectors(
            kind TEXT, cid INTEGER, key TEXT NOT NULL, digest TEXT NOT NULL, data BLOB NOT NULL,
            PRIMARY KEY(kind, cid)) WITHOUT ROWID;
        CREATE TRIGGER IF NOT EXISTS preview_delete AFTER DELETE ON chunks BEGIN
            DELETE FROM preview_vectors WHERE cid=old.id;
            DELETE FROM meta WHERE key IN ('preview-graph', 'preview-graph-key');
        END;
        CREATE VIRTUAL TABLE IF NOT EXISTS preview_signatures USING fts5(
            signature, tokenize='porter unicode61');
        CREATE TRIGGER IF NOT EXISTS preview_signature_delete AFTER DELETE ON chunks BEGIN
            DELETE FROM preview_signatures WHERE rowid=old.id;
        END;
        COMMIT;
    """)
    with db:
        db.execute("INSERT OR IGNORE INTO meta VALUES('preview-root',?)", (str(root),))
        bound, = db.execute("SELECT value FROM meta WHERE key='preview-root'").fetchone()
        if bound != str(root):
            raise sr.EmbeddingError("preview cache belongs to another worktree; move this preview cache aside")


def catalog(db, path=None, *, after=0, limit=-1):
    clause, args = sr.path_clause(path)
    return db.execute(f"""SELECT c.id,c.path,c.start,c.end,c.symbol,c.text,c.segments,
                           c.content_id,f.signature,f.parser FROM chunks c JOIN files f USING(path)
                           WHERE c.id>? {clause} ORDER BY c.id LIMIT ?""", (after, *args, limit))


def metadata_text(row):
    _, path, first, last, symbol, body, parts, *_ = row
    return metadata(path, first, last, symbol, body, json.loads(parts))


def fill_signatures(db):
    with db:
        pending = db.execute("""SELECT c.id,c.path,c.start,c.end,c.symbol,c.text,c.segments FROM chunks c
                                WHERE NOT EXISTS (SELECT 1 FROM preview_signatures WHERE rowid=c.id)""")
        db.executemany("INSERT INTO preview_signatures(rowid,signature) VALUES(?,?)",
                       ((r[0], sr.split_identifiers(metadata_text(r))) for r in pending))


def vector_key(identity, row):
    _, path, first, last, symbol, body, parts, content, source, parser = row
    if digest(body.encode()) != content:
        raise sr.EmbeddingError("preview chunk checksum mismatch; move this preview cache aside")
    return digest(json.dumps([SCHEMA, identity, path, first, last, symbol, parts, content, source, parser],
                             separators=(",", ":")).encode())


def valid_vector(db, kind, cid, key):
    import numpy as np

    dtype, dim, low, high = FORMATS[kind]
    stride = np.dtype(dtype).itemsize * dim
    row = db.execute("""SELECT digest,data FROM preview_vectors
                        WHERE kind=? AND cid=? AND key=? AND length(data) BETWEEN ? AND ?
                        AND length(data)%?=0""", (kind, cid, key, low * stride, high * stride, stride)).fetchone()
    if row is None:
        return None
    seal, data = row
    vec = np.frombuffer(data, dtype=dtype).reshape(-1, dim)
    return vec if digest(data) == seal and np.isfinite(vec).all() else None


def index_vectors(db, kind, count):
    if count > LIMIT[kind]:
        raise sr.EmbeddingError(f"{kind} index limit ({LIMIT[kind]} chunks); no passages encoded")
    verified = assets(kind)
    try:
        import numpy as np
    except ImportError:
        raise sr.EmbeddingError(f"{kind} requires a working NumPy installation") from None
    identity, _, state = verified
    dtype, dim, low, high = FORMATS[kind]
    encode, written = None, 0
    # Keyset pagination avoids keeping a read cursor open across batch commits.
    last = 0
    while True:
        rows = list(catalog(db, after=last, limit=BATCH))
        if not rows:
            break
        last = rows[-1][0]
        missing = [(row, key) for row in rows if valid_vector(db, kind, row[0], key := vector_key(identity, row)) is None]
        if not missing:
            continue
        if encode is None:
            encode = encoder(kind, verified)
        texts = [text for (row, _) in missing for text in (
            (row[5][:2000], metadata_text(row)[:2000]) if kind == "blink"
            else ("\n".join((row[1], row[4], row[5]))[:2000],))]
        values = iter(encode(texts))
        batch = []
        for row, key in missing:
            vec = np.asarray([next(values), next(values)] if kind == "blink" else next(values), dtype=dtype)
            if vec.ndim != 2 or vec.shape[1] != dim or not low <= len(vec) <= high or not np.isfinite(vec).all():
                raise sr.EmbeddingError(f"{kind} unexpected embedding shape or value")
            raw = vec.tobytes()
            batch.append((kind, row[0], key, digest(raw), raw))
        with db:
            db.executemany("INSERT OR REPLACE INTO preview_vectors VALUES(?,?,?,?,?)", batch)
        written += len(batch)
    check_assets(kind, state)
    return written


def graph_key(db):
    files = list(db.execute("SELECT path,signature,parser FROM files ORDER BY path"))
    return digest(json.dumps([SCHEMA, list(sys.version_info[:3]), files]).encode())


def read_source(root, current, path):
    sig, content = current[path]
    raw = sr.read_current(root / path, root, sig)
    if raw is None or digest(raw) != content or (root / path).resolve() != root / path:
        raise sr.EmbeddingError("source changed during preview command; retry")
    return raw.decode("utf-8", "replace")


def edge_table(db):
    db.executescript("""CREATE TEMP TABLE edges(src,dst,type,path,line,dest,dest_line,
                       PRIMARY KEY(src,dst,type,path,line)) WITHOUT ROWID;
                       CREATE INDEX temp.inbound ON edges(dst,src);""")


def build_graph(db, root, current, key):
    sources, by_path = {}, defaultdict(list)
    for cid, path, a, b in db.execute("SELECT id,path,start,end FROM chunks ORDER BY id"):
        by_path[path].append((a, b, cid))
    sql = "dbt_project.yml" in current
    size = 0
    for p in by_path:
        if p.endswith(".py") or (sql and p.startswith("models/") and p.endswith(".sql")):
            size += int(current[p][0].rsplit(":", 1)[1])
            if size > GRAPH_BYTES:
                raise sr.EmbeddingError("preview relationship source limit exceeded")
            sources[p] = read_source(root, current, p)
    from itertools import chain

    imports = python_imports({p: t for p, t in sources.items() if p.endswith(".py")})
    refs = dbt_refs({p: t for p, t in sources.items() if p.endswith(".sql")})
    rows = set()
    for path, line, dest, dest_line, kind in chain(imports, refs):
        for a, b, cid in by_path[path]:
            if not a <= line <= b:
                continue
            for x, y, target in by_path[dest]:
                if x <= dest_line <= y:
                    rows.add((cid, target, kind, path, line, dest, dest_line))
                    if len(rows) > EDGE_LIMIT:
                        raise sr.EmbeddingError("preview relationship edge limit exceeded")
    raw = json.dumps(sorted(rows), separators=(",", ":")).encode()
    if len(raw) > GRAPH_BYTES:
        raise sr.EmbeddingError("preview relationship payload limit exceeded")
    with db:
        db.executemany("INSERT OR REPLACE INTO meta VALUES(?,?)",
                       (("preview-graph", raw), ("preview-graph-key", key + digest(raw))))


def load_graph(db, key):
    db.execute("DROP TABLE IF EXISTS temp.edges")
    row = db.execute("""SELECT a.value,b.value FROM meta a,meta b
                        WHERE a.key='preview-graph-key' AND b.key='preview-graph' AND length(b.value)<=?""",
                     (GRAPH_BYTES,)).fetchone()
    if row is None or not isinstance(row[1], bytes) or row[0] != key + digest(row[1]):
        return False
    edge_table(db)
    db.executemany("INSERT OR IGNORE INTO edges VALUES(?,?,?,?,?,?,?)", json.loads(row[1]))
    # IDs are local handles. Every cached edge must still name both original ranges.
    valid = not db.execute("""SELECT 1 FROM edges e LEFT JOIN chunks a ON a.id=e.src
                  LEFT JOIN chunks b ON b.id=e.dst WHERE a.id IS NULL OR b.id IS NULL OR a.path!=e.path
                  OR b.path!=e.dest OR e.line NOT BETWEEN a.start AND a.end
                  OR e.dest_line NOT BETWEEN b.start AND b.end
                  OR e.type NOT IN ('python-import','dbt-model-ref') LIMIT 1""").fetchone()
    if not valid:
        db.execute("DROP TABLE edges")
    return valid


def blink_rank(db, query, path, total):
    import numpy as np

    if not total or total > LIMIT["blink"]:
        raise sr.EmbeddingError(f"blink scope empty or exceeds {LIMIT['blink']} chunks")
    verified = assets("blink")
    identity, _, state = verified
    q, = encoder("blink", verified)([query[:QUERY_CHARS]])
    if q.shape != (FORMATS["blink"][1],) or not np.isfinite(q).all():
        raise sr.EmbeddingError("invalid blink query vector")
    best = []
    for row in catalog(db, path):
        value = valid_vector(db, "blink", row[0], vector_key(identity, row))
        if value is None:
            raise sr.EmbeddingError("blink vectors missing, stale or corrupt; run explicit index")
        score = float((value @ q).max())
        if score > 0:
            item = score, -row[0]
            if len(best) < 50:
                heapq.heappush(best, item)
            else:
                heapq.heappushpop(best, item)
    check_assets("blink", state)
    return [-i for _, i in sorted(best, reverse=True)]


def quality_rank(db, query, base, boosts, *, depth=DEPTH):
    import numpy as np

    verified = assets("jina")
    identity, _, state = verified
    head = base[:depth]
    rows = db.execute(f"""SELECT c.id,c.path,c.start,c.end,c.symbol,c.text,c.segments,c.content_id,f.signature,f.parser
                          FROM chunks c JOIN files f USING(path) WHERE c.id IN ({','.join('?' * len(head))})""", head)
    vectors = {}
    for row in rows:
        value = valid_vector(db, "jina", row[0], vector_key(identity, row))
        if value is None:
            raise sr.EmbeddingError(f"Jina vectors missing, stale or corrupt in depth-{depth} head; run explicit index --profile quality")
        vectors[row[0]] = value.astype("float32")
    q, = encoder("jina", verified)([query[:QUERY_CHARS]])
    if q.ndim != 2 or q.shape[1] != FORMATS["jina"][1] or len(q) > FORMATS["jina"][3] or not np.isfinite(q).all():
        raise sr.EmbeddingError("invalid Jina query vectors")
    # A unique direct match is already separated by the boost tier. Do not lock ambiguous names.
    scores = {c: 2 * bool(boosts.get(c)) + .5 * maxsim(q, vectors[c]) + .5 / (1 + i / depth)
              for i, c in enumerate(head)}
    check_assets("jina", state)
    return sorted(head, key=lambda c: (-scores[c], c)) + base[depth:]


def candidates(db, root, query, path, blink, graph, provenance=None, *, shell=False):
    lex, tri = sr.lexical(db, query, path), sr.trigram(db, query, path)
    relative = query.strip().removeprefix(f"{root}/")
    boosts = sr.lexical_boosts(db, relative, path, [lex, tri])
    if shell and not boosts:
        clause, args = sr.path_clause(path)
        boosts = {i: sr.PATH_BOOST for i, in db.execute(f"SELECT c.id FROM chunks c WHERE c.path=? {clause} "
                  "ORDER BY c.start,c.id LIMIT 50", (relative.removeprefix("./"), *args))}
    baseline = sr.rrf([lex, tri], boosts=boosts)
    if blink is None:
        return baseline, boosts
    free = len(words(query)) >= 3 and not (sr.DEFINITION_QUERY.fullmatch(query.strip()) or query.startswith('"'))
    related, signature = [], []
    if free:
        clause, args = sr.path_clause(path)
        terms = " OR ".join(f'"{t}"' for t in sorted(words(query)))
        signature = [i for i, in db.execute(f"""SELECT c.id FROM preview_signatures s JOIN chunks c ON c.id=s.rowid
                    WHERE preview_signatures MATCH ? {clause} ORDER BY bm25(preview_signatures),c.id LIMIT 50""",
                                           (terms, *args))]
        # The measured directional edges are a bounded discovery vote only for prose.
        if graph and not path:
            related = list(neighbors(db, baseline[:4], 1))
            if related and provenance is not None:
                seeds = (baseline[:4] + [None] * 4)[:4]
                scope = ",".join("?" * len(related))
                provenance.extend(db.execute(f"""SELECT type,path,line,dest,dest_line FROM edges
                       WHERE (src IN (?,?,?,?) AND dst IN ({scope})) OR (dst IN (?,?,?,?) AND src IN ({scope}))
                       ORDER BY src,dst,type,path,line LIMIT 3""", (*seeds, *related, *seeds, *related)))
    front = baseline if tri and sr.DEFINITION_QUERY.fullmatch(query.strip()) else sr.rrf(
        [lex, tri, blink, related], (.7, .3, .7, .4), boosts)
    fused = sr.rrf([lex, tri, blink, signature, related], (.7, .3, .7, .45, .4), boosts)
    return list(dict.fromkeys([*front[:5], *fused])), boosts


def evidence(db, root, current, query, base):
    """Try one linked pair. An import plus syntax is not verified dispatch."""
    roles = {role for role in ("caller", "consumer", "verification") if re.search(CUES[role], query, re.I)}
    if not roles:
        return base, None
    query_words = words(query)
    for anchor in base[:3]:
        parts, = db.execute("SELECT segments FROM chunks WHERE id=?", (anchor,)).fetchone()
        names = {p["start"]: p["name"] for p in json.loads(parts)
                 if p["kind"] == "definition" and (terms := words(p["name"])) and terms <= query_words}
        if not names:
            continue
        for path, line, dest, dest_line in db.execute("""SELECT DISTINCT path,line,dest,dest_line FROM edges
                WHERE dst=? AND type='python-import' ORDER BY path,line LIMIT 8""", (anchor,)):
            if dest_line not in names or int(current[path][0].rsplit(":", 1)[1]) > 128_000:
                continue
            try:
                tree = ast.parse(read_source(root, current, path))
                facts = python_facts(tree, qualified_reads=True)
            except (SyntaxError, ValueError, RecursionError):
                continue
            bindings = {a.asname or a.name for node in tree.body if isinstance(node, ast.ImportFrom)
                        and node.lineno == line for a in node.names if a.name == names[dest_line]}
            bindings.difference_update(n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load))
            bindings.difference_update(n.arg for n in ast.walk(tree) if isinstance(n, ast.arg))
            if not bindings:
                continue
            calls = [(a, b) for _, kind, name, a, b, _, _ in facts
                     if kind == "call-syntax" and name.split('.')[0] in bindings]
            for role, kind, symbol, first, last, prefix, end in facts:
                if role not in roles or (symbol.split('.')[0] not in bindings and role != "verification"):
                    continue
                if role == "verification" and not any(first <= a <= b <= last for a, b in calls):
                    continue
                candidate = db.execute("""SELECT id FROM chunks WHERE path=? AND start<=? AND end>=?
                    AND ?-start<? ORDER BY start DESC,id LIMIT 1""",
                                       (path, prefix or first, end or last, last, sr.HIT_LINES)).fetchone()
                if candidate and candidate[0] not in base[:3]:
                    cid, = candidate
                    return list(dict.fromkeys([*base[:3], cid, *base[3:]])), (dest, dest_line, path, line, role, first, last, cid not in base)
    return base, None


def status(db, current, profile):
    total, = db.execute("SELECT count(*) FROM chunks").fetchone()
    graph = load_graph(db, graph_key(db))
    enabled = ["blink"] if profile == "balanced" else ["blink", "jina"]
    fields = [f"profile={profile}", f"chunks={total}", f"files={len(current)}", f"graph={'ready' if graph else 'stale/missing'}"]
    for kind in enabled:
        try:
            identity, _, state = assets(kind)
            ready = sum(valid_vector(db, kind, r[0], vector_key(identity, r)) is not None for r in catalog(db))
            check_assets(kind, state)
            revision = BLINK if kind == "blink" else JINA
            fields.append(f"{kind}={ready}/{total} revision={revision[:12]} identity={identity[:12]}")
        except (sr.EmbeddingError, ImportError) as exc:
            fields.append(f"{kind}=unavailable ({exc})")
    return " ".join(fields)


def verify_hits(db, root, current, hits):
    sources = {}
    for hit in hits:
        if hit.path not in sources:
            sources[hit.path] = read_source(root, current, hit.path).splitlines()
        a, b, body = db.execute("SELECT start,end,text FROM chunks WHERE id=?", (hit.cid,)).fetchone()
        if "\n".join(sources[hit.path][a - 1:b]) != body:
            raise sr.EmbeddingError("preview source differs from indexed excerpt; move this preview cache aside")


def run(db, root, args):
    started = perf_counter()
    open_preview(db, root)
    current = snapshot(root, args.shell_scope)
    changed = sr.refresh(db, root, snapshot=current)
    profile = args.profile
    if profile:
        fill_signatures(db)
    refreshed = perf_counter()
    if args.command == "index":
        print(f"{root}: {changed} files re-chunked", file=sys.stderr, flush=True)
        if profile:
            total, = db.execute("SELECT count(*) FROM chunks").fetchone()
            if total > LIMIT["blink"]:
                raise sr.EmbeddingError(f"preview corpus exceeds {LIMIT['blink']} chunks")
            key = graph_key(db)
            try:
                if not load_graph(db, key):
                    build_graph(db, root, current, key)
            except sr.EmbeddingError as exc:
                print(f"smart-read: graph unavailable: {exc}", file=sys.stderr)
            print(f"blink: {index_vectors(db, 'blink', total)} passages indexed", flush=True)
            if profile == "quality":
                print(f"jina: {index_vectors(db, 'jina', total)} passages indexed")
        return 0
    if args.command == "status":
        print(status(db, current, profile) if profile else f"semantic disabled ({len(current)} files)")
        return 0
    path = args.path
    if path and Path(path).is_absolute():
        path = os.path.relpath(path, root)
    clause, params = sr.path_clause(path)
    total, = db.execute(f"SELECT count(*) FROM chunks c WHERE 1 {clause}", params).fetchone()
    blink, graph, effective, fallback = None, False, "lexical", []
    provenance = [] if args.diagnostics else None
    if profile and total:
        try:
            import numpy  # Fail before touching the advanced cache if the extra is absent.

            blink = blink_rank(db, args.query, path, total)
        except (sr.EmbeddingError, ImportError) as exc:
            fallback.append(str(exc))
        else:
            effective = "balanced"
            graph = load_graph(db, graph_key(db))
            if not graph:
                fallback.append("graph stale or missing; run explicit index")
    dense_end = perf_counter()
    base, boosts = candidates(db, root, args.query, path, blink, graph, provenance, shell=args.shell_scope)
    candidate_end = perf_counter()
    if profile == "quality" and blink is not None and base:
        try:
            base = quality_rank(db, args.query, base, boosts)
        except (sr.EmbeddingError, ImportError) as exc:
            fallback.append(str(exc))
        else:
            effective = "quality"
    if args.evidence and graph and not path:
        base, trace = evidence(db, root, current, args.query, base)
        if trace and args.diagnostics:
            dest, dest_line, source, line, role, first, last, added = trace
            print(f"smart-read: experimental {role} syntax {source!r}:{first}-{last}; "
                  f"python-import {source!r}:{line} -> {dest!r}:{dest_line}; new_candidate={added}", file=sys.stderr)
    if fallback or args.diagnostics:
        print(f"smart-read: requested={profile or 'lexical'} effective={effective} chunks={total}"
              f" candidates={len(base)} graph={'ready' if graph else 'unused'}"
              + ("; " + "; ".join(fallback) if fallback else ""), file=sys.stderr)
    hits = sr.unique_hits(db, base, args.k)
    if dict(discover(root, args.shell_scope)) != {p: sig for p, (sig, _) in current.items()}:
        raise sr.EmbeddingError("source or Git scope changed during preview search; retry")
    verify_hits(db, root, current, hits)
    rendered = perf_counter()
    output = sr.found(db, hits, "", max_tokens=args.max_tokens, ranges_only=args.ranges_only)
    if args.diagnostics:
        print(f"smart-read: stages_ms refresh={(refreshed-started)*1e3:.2f} "
              f"blink_graph={(dense_end-refreshed)*1e3:.2f} candidates={(candidate_end-dense_end)*1e3:.2f} "
              f"rerank_verify={(rendered-candidate_end)*1e3:.2f} render={(perf_counter()-rendered)*1e3:.2f}", file=sys.stderr)
        for kind, source, line, dest, target in provenance:
            print(f"smart-read: {kind} {source!r}:{line} -> {dest!r}:{target}", file=sys.stderr)
    print(output)
    return 0
