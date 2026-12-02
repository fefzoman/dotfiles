#!/usr/bin/env python3
"""Hybrid code search for agents: symbol-aware chunks, BM25 + trigram + embeddings, weighted RRF."""

from __future__ import annotations

import argparse
import ast
import fcntl
import hashlib
import json
import os
import re
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass
from functools import cache
from importlib.metadata import version as package_version
from pathlib import Path

EMBED_MODEL = os.environ.get("SMART_READ_EMBED", "jinaai/jina-embeddings-v2-base-code")
CACHE = Path(os.environ.get("SMART_READ_CACHE") or Path.home() / ".cache" / "smart-read")
USAGE = CACHE / "usage.jsonl"
CHARS_PER_TOKEN = 4
WINDOW, OVERLAP, MAX_SEGMENT = 60, 10, 80
MAX_FILE_BYTES = 512_000
RRF_K, CANDIDATES = 60, 50
# BM25, trigram, dense; tuned on the README eval (trigram only helps partial identifiers, so it weighs least).
RRF_WEIGHTS = (0.7, 0.3, 1.0)
PATH_BOOST, DEFINITION_BOOST, NORMALIZED_DEFINITION_BOOST = 0.02, 0.01, 0.006
PARTIAL_DEFINITION_BOOST = 0.02
HIT_LINES, OUTPUT_CAP = 40, 9000
DEFAULT_RESULTS, DEFAULT_TOKENS = 5, 1024
CAP_NOTICE = "… output capped; narrow scope or raise --max-tokens (up to 2250)"
EMBED_CHARS = 2000
INDEX_VERSION = 2
TEXT_SUFFIXES = {
    ".py", ".pyi", ".sql", ".j2", ".jinja", ".tf", ".hcl", ".tfvars", ".yaml", ".yml", ".json", ".toml", ".ini", ".cfg",
    ".md", ".rst", ".txt", ".sh", ".bash", ".zsh", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs", ".java", ".kt", ".scala",
    ".rb", ".php", ".c", ".h", ".cc", ".cpp", ".hpp", ".cs", ".swift", ".lua", ".r", ".html", ".css", ".scss", ".xml",
    ".dockerfile", ".mk", ".graphql", ".proto",
}
TEXT_NAMES = {"Dockerfile", "Makefile", "Justfile", "Procfile", ".gitignore"}
# Lines that open a new definition, per file family; chunk boundaries snap to them.
STARTS = {
    "sql": r"^\s*(create|alter|insert|merge|update|delete|with|select|grant|\{%-?\s*(macro|test|snapshot|materialization)|\{\{\s*config)\b",
    "hcl": r"^(resource|data|module|variable|output|locals|provider|terraform)\b",
    "yaml": r"^([A-Za-z_][\w.-]*:|\s{0,4}- name:)",
    "md": r"^#{1,6} ",
    "code": r"^\s*(export\s+)?(default\s+)?(async\s+)?(pub(\(\w+\))?\s+)?(function|class|def|func|fn|interface|struct|enum|trait|impl|type|module|object)\b"
            r"|^\s*[\w.]+\s*\(\)\s*\{",
}
FAMILY = {".sql": "sql", ".j2": "sql", ".jinja": "sql", ".tf": "hcl", ".hcl": "hcl", ".tfvars": "hcl",
          ".yaml": "yaml", ".yml": "yaml", ".md": "md", ".rst": "md"}
WORD = re.compile(r"[A-Za-z0-9]+")
CAMEL = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")
DEFINITION_QUERY = re.compile(r"(?:def )?([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)(?: definition)?")
PATH_SUFFIX_QUERY = re.compile(r"[\w./-]+")
LANGUAGE = {**FAMILY, ".py": "python", ".pyi": "python", ".j2": "jinja", ".jinja": "jinja",
            ".md": "markdown", ".rst": "rst"}


@dataclass(frozen=True)
class Segment:
    start: int
    end: int
    label: str
    kind: str | None = None
    name: str | None = None
    qualified: str | None = None
    members: tuple[Segment, ...] = ()


@dataclass
class Chunk:
    path: str
    start: int
    end: int
    symbol: str
    text: str
    segments: list[Segment]


@dataclass
class Hit:
    cid: int
    path: str
    start: int
    end: int
    score: float


def split_identifiers(text: str) -> str:
    """Append camelCase/snake_case parts so BM25 matches `refresh` inside `refreshToken`."""
    extra = []
    for word in set(re.findall(r"[A-Za-z][A-Za-z0-9_]*", text)):
        parts = [p for piece in word.split("_") for p in CAMEL.findall(piece)]
        if len(parts) > 1:
            extra.extend(parts)
    return text + "\n" + " ".join(extra)


def windows(path: str, lines: list[str], start: int, end: int, segments: list[Segment]) -> list[Chunk]:
    """Lines start..end (1-based, inclusive), split into overlapping windows when longer than MAX_SEGMENT."""
    symbol = label([segment.label for segment in segments])
    if end - start + 1 <= MAX_SEGMENT:
        return [Chunk(path, start, end, symbol, "\n".join(lines[start - 1:end]), segments)]
    out = []
    for first in range(start, end + 1, WINDOW - OVERLAP):
        last = min(end, first + WINDOW - 1)
        out.append(Chunk(path, first, last, symbol, "\n".join(lines[first - 1:last]), segments))
        if last == end:
            break
    return out


def python_segments(text: str) -> list[Segment] | None:
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return None
    def visit(nodes: list[ast.stmt], prefix: str) -> list[Segment]:
        segments = []
        for node in nodes:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            first = min([node.lineno, *(d.lineno for d in node.decorator_list)])
            name = prefix + node.name
            methods = [n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
            if isinstance(node, ast.ClassDef) and methods and node.end_lineno - first + 1 > MAX_SEGMENT:
                header_end = min(m.lineno for m in methods) - 1
                segments.append(Segment(first, max(first, header_end), f"class {name}", "definition", node.name, name))
                segments.extend(visit(node.body, name + "."))
            else:
                kind = "class" if isinstance(node, ast.ClassDef) else "def"
                members = tuple(visit(methods, name + ".")) if isinstance(node, ast.ClassDef) else ()
                segments.append(Segment(first, node.end_lineno, f"{kind} {name}", "definition", node.name, name, members))
        return segments

    return visit(tree.body, "")


def boundary_segments(lines: list[str], family: str) -> list[Segment]:
    pattern = re.compile(STARTS[family], re.I)
    starts = [i for i, line in enumerate(lines, 1) if pattern.search(line)]
    if not starts or starts[0] != 1:
        starts.insert(0, 1)
    bounds = [*starts, len(lines) + 1]
    kind = {"md": "section", "yaml": "config", "hcl": "config"}.get(family)
    return [Segment(a, b - 1, lines[a - 1].strip()[:80], kind) for a, b in zip(bounds, bounds[1:]) if b > a]


@cache
def sql_parser():
    try:
        from tree_sitter import Language, Parser
        from tree_sitter_sql import language

        identity = f"sql-tree-sitter-v1/{package_version('tree-sitter')}/{package_version('tree-sitter-sql')}"
        return Parser(Language(language())), identity
    except (ImportError, OSError, AttributeError, TypeError, ValueError):
        return None, "sql-regex-v1"


def sql_parser_identity() -> str:
    return "sql-regex-v1" if os.environ.get("SMART_READ_SQL_PARSER") == "regex" else sql_parser()[1]


def sql_tree_segments(root, lines: list[str]) -> list[Segment]:
    statements = []
    previous_end = 0
    for node in root.named_children:
        if node.type == "comment":
            continue
        start = node.start_point.row + 1
        if start > previous_end:
            statements.append((start, node))
        previous_end = node.end_point.row + bool(node.end_point.column)
    ends = [first - 1 for first, _ in statements[1:]] + [len(lines)]
    segments = []
    for (first, node), last in zip(statements, ends):
        title = lines[first - 1].strip()[:80]
        body = next((n for n in node.named_children if n.type.startswith("create_")), node)
        relation = next((n.text.decode() for n in body.named_children if n.type == "object_reference"), None)
        query = next((n for n in body.named_children if n.type == "create_query"), body)
        members = []
        for cte in (n for n in query.named_children if n.type == "cte"):
            name = next((n.text.decode() for n in cte.named_children if n.type == "identifier"), None)
            if name:
                members.append(Segment(cte.start_point.row + 1, cte.end_point.row + bool(cte.end_point.column),
                                       f"CTE {name}", "section", name, f"{relation}.{name}" if relation else None))
        segments.append(Segment(first if segments else 1, last, title, "section", members=tuple(members)))
    return segments


def sql_segments(path: str, lines: list[str]) -> list[Segment]:
    parser = None if os.environ.get("SMART_READ_SQL_PARSER") == "regex" else sql_parser()[0]
    reason = "parser disabled or unavailable"
    if parser is not None:
        source = "\n".join(lines).encode()
        if len(source) <= MAX_FILE_BYTES:
            root = parser.parse(source).root_node
            if not root.has_error and (segments := sql_tree_segments(root, lines)):
                return segments
            reason = "no complete SQL syntax tree"
        else:
            reason = "file exceeds parser size limit"
    if os.environ.get("SMART_READ_SQL_DIAGNOSTICS") == "1":
        print(f"smart-read: {path}: SQL regex fallback ({reason})", file=sys.stderr)
    return boundary_segments(lines, "sql")


def sql_chunk_segments(segment: Segment):
    if segment.end - segment.start + 1 <= MAX_SEGMENT or not segment.members:
        yield segment
        return
    cursor = segment.start
    for member in segment.members:
        start = max(cursor, member.start)
        if start > member.end:
            continue
        if start > cursor:
            yield Segment(cursor, start - 1, segment.label, segment.kind)
        yield Segment(start, member.end, f"{member.label} ({segment.label})", member.kind, member.name, member.qualified)
        cursor = member.end + 1
    if cursor <= segment.end:
        yield Segment(cursor, segment.end, segment.label, segment.kind)


def label(symbols: list[str]) -> str:
    named = [s for s in dict.fromkeys(symbols) if s != "module"] or ["module"]
    return ", ".join(named[:3]) + (f" +{len(named) - 3}" if len(named) > 3 else "")


def segments_of(path: str, lines: list[str]) -> list[Segment]:
    suffix = Path(path).suffix.lower()
    if suffix == ".sql":
        return sql_segments(path, lines)
    segments = python_segments("\n".join(lines)) if suffix in (".py", ".pyi") else None
    if segments is not None:
        # Module-level code between definitions becomes its own segments.
        covered, gaps, cursor = sorted(segments, key=lambda s: s.start), [], 1
        for segment in covered:
            if segment.start > cursor:
                gaps.append(Segment(cursor, segment.start - 1, "module", "body"))
            cursor = max(cursor, segment.end + 1)
        if cursor <= len(lines):
            gaps.append(Segment(cursor, len(lines), "module", "body"))
        return sorted(covered + [g for g in gaps if any(line.strip() for line in lines[g.start - 1:g.end])],
                      key=lambda s: s.start)
    return boundary_segments(lines, FAMILY.get(suffix, "code"))


def chunk_file(path: str, text: str) -> list[Chunk]:
    lines = text.splitlines()
    if not lines:
        return []
    # Merge small neighbours so one chunk holds about WINDOW lines.
    merged: list[list] = []
    segments = segments_of(path, lines)
    if Path(path).suffix.lower() == ".sql":
        segments = [part for segment in segments for part in sql_chunk_segments(segment)]
    for segment in segments:
        first, last = segment.start, segment.end
        if merged and last - merged[-1][0] + 1 <= WINDOW and merged[-1][1] - merged[-1][0] < WINDOW // 2:
            merged[-1][1] = last
            merged[-1][2].append(segment)
        else:
            merged.append([first, last, [segment]])
    return [c for first, last, segments in merged for c in windows(path, lines, first, last, segments)]


def repo_root(start: Path) -> Path:
    found = subprocess.run(["git", "-C", str(start), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if found.returncode:
        raise ValueError(f"{start} is not inside a Git repository; cd into the target repository first")
    return Path(found.stdout.strip()).resolve()


def git_files(root: Path, *flags: str) -> list[str] | None:
    listed = subprocess.run(["git", "-C", str(root), "ls-files", *flags, "-z"], capture_output=True)
    if listed.returncode == 0:
        return [n for n in listed.stdout.decode("utf-8", "replace").split("\0") if n]
    return None


def repo_files(root: Path) -> list[str]:
    names = git_files(root, "-co", "--exclude-standard")
    if names is None:
        names = [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and ".git" not in p.parts]
    return [n for n in names if Path(n).suffix.lower() in TEXT_SUFFIXES or Path(n).name in TEXT_NAMES]


def cache_key(root: Path) -> str:
    return hashlib.sha1(str(root).encode()).hexdigest()[:16]


def segment_metadata(segments: list[Segment] | tuple[Segment, ...], first: int, last: int):
    for segment in segments:
        if segment.start <= last and segment.end >= first:
            yield dict(start=segment.start, end=segment.end, kind=segment.kind, name=segment.name,
                       qualified=segment.qualified)
            yield from segment_metadata(segment.members, first, last)


def connect(root: Path, memory: bool = False, *, namespace: str = "") -> sqlite3.Connection:
    if not memory:
        CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{cache_key(root)}-v{INDEX_VERSION}{namespace}.db"
    if namespace and not memory:
        try:
            os.close(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
        except FileExistsError:
            if not stat.S_ISREG(path.stat(follow_symlinks=False).st_mode):
                raise sqlite3.DatabaseError("preview cache is not a regular file") from None
    db = sqlite3.connect(":memory:" if memory else path)
    try:
        version, = db.execute("PRAGMA user_version").fetchone()
        if version not in (0, INDEX_VERSION) or (not version and db.execute("SELECT 1 FROM sqlite_schema LIMIT 1").fetchone()):
            raise sqlite3.DatabaseError("incompatible index schema; move this version's cache aside and retry")
        if not version:
            db.executescript(f"""
        PRAGMA journal_mode=WAL;
        BEGIN;
        CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS files(path TEXT PRIMARY KEY, signature TEXT, size INTEGER, parser TEXT);
        CREATE TABLE IF NOT EXISTS chunks(id INTEGER PRIMARY KEY, path TEXT, start INTEGER, end INTEGER,
                                          symbol TEXT, text TEXT, vec BLOB, language TEXT,
                                          content_id TEXT, segments TEXT, vec_key TEXT);
        CREATE INDEX IF NOT EXISTS chunks_path ON chunks(path);
        CREATE VIRTUAL TABLE IF NOT EXISTS lex USING fts5(symbol, path, body, tokenize='porter unicode61');
        CREATE VIRTUAL TABLE IF NOT EXISTS tri USING fts5(body, tokenize='trigram');
        PRAGMA user_version={INDEX_VERSION};
        COMMIT;
            """)
    except BaseException:
        db.close()
        raise
    return db


def file_signature(info: os.stat_result) -> str:
    return f"{info.st_dev}:{info.st_ino}:{info.st_mtime_ns}:{info.st_ctime_ns}:{info.st_size}"


def read_current(file: Path, root: Path, signature: str, *, header: int | None = None) -> bytes | None:
    try:
        if not file.resolve().is_relative_to(root.resolve()):
            return None
        with open(file, "rb", opener=lambda path, flags: os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK)) as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or file_signature(info) != signature:
                return None
            raw = stream.read(MAX_FILE_BYTES + 1 if header is None else header)
            if (file_signature(os.fstat(stream.fileno())) == signature
                    and file_signature(file.stat(follow_symlinks=False)) == signature
                    and len(raw) == (info.st_size if header is None else min(header, info.st_size))):
                return raw
    except OSError:
        return None
    return None


def refresh(db: sqlite3.Connection, root: Path, *, snapshot=None) -> int:
    """Re-chunk changed files; publish lexical rows and vector invalidation together."""
    known = {p: (signature, size, parser) for p, signature, size, parser in db.execute(
        "SELECT path, signature, size, parser FROM files")}
    current = {}
    sql_parser = None
    for name in repo_files(root) if snapshot is None else snapshot:
        try:
            info = (root / name).stat(follow_symlinks=False)
        except OSError:
            if snapshot is not None:
                raise EmbeddingError("source changed during preview refresh; retry") from None
            continue
        if snapshot is not None and snapshot[name][0] != file_signature(info):
            raise EmbeddingError("source changed during preview refresh; retry")
        if stat.S_ISREG(info.st_mode) and info.st_size <= MAX_FILE_BYTES:
            parser = ""
            if name.lower().endswith(".sql"):
                if sql_parser is None:
                    sql_parser = sql_parser_identity()
                parser = sql_parser
            elif snapshot is not None and name.lower().endswith((".py", ".pyi")):
                parser = "python-ast/" + sys.version.split()[0]
            signature = file_signature(info)
            if snapshot is not None:
                signature = snapshot[name][1]
            current[name] = (signature, info.st_size, parser)
    changed = [n for n, sig in current.items() if known.get(n) != sig]
    with db:
        for name in [*changed, *(set(known) - set(current))]:
            ids = [r[0] for r in db.execute("SELECT id FROM chunks WHERE path=?", (name,))]
            db.executemany("DELETE FROM lex WHERE rowid=?", [(i,) for i in ids])
            db.executemany("DELETE FROM tri WHERE rowid=?", [(i,) for i in ids])
            db.execute("DELETE FROM chunks WHERE path=?", (name,))
            db.execute("DELETE FROM files WHERE path=?", (name,))
        for name in changed:
            raw = read_current(root / name, root, current[name][0] if snapshot is None else snapshot[name][0])
            if snapshot is not None and (raw is None or hashlib.sha256(raw).hexdigest() != current[name][0]):
                raise EmbeddingError("source changed during preview refresh; retry")
            if raw is None:
                continue
            if b"\0" not in raw[:4096]:
                language = LANGUAGE.get(Path(name).suffix.lower())
                for chunk in chunk_file(name, raw.decode("utf-8", "replace")):
                    segments = json.dumps(list(segment_metadata(chunk.segments, chunk.start, chunk.end)))
                    cur = db.execute("INSERT INTO chunks(path,start,end,symbol,text,language,content_id,segments) VALUES(?,?,?,?,?,?,?,?)",
                                     (name, chunk.start, chunk.end, chunk.symbol, chunk.text, language,
                                      hashlib.sha256(chunk.text.encode()).hexdigest(), segments))
                    db.execute("INSERT INTO lex(rowid, symbol, path, body) VALUES(?,?,?,?)",
                               (cur.lastrowid, split_identifiers(chunk.symbol), split_identifiers(name), split_identifiers(chunk.text)))
                    db.execute("INSERT INTO tri(rowid, body) VALUES(?,?)", (cur.lastrowid, chunk.text))
            db.execute("INSERT INTO files VALUES(?,?,?,?)", (name, *current[name]))
    return len(changed)


def path_clause(path: str | None) -> tuple[str, tuple]:
    return ("AND c.path GLOB ?", (path if any(ch in path for ch in "*?[") else path + "*",)) if path else ("", ())


def fts(db: sqlite3.Connection, table: str, rank: str, terms: set[str], path: str | None) -> list[int]:
    if not terms:
        return []
    clause, args = path_clause(path)
    match = " OR ".join('"' + t.replace('"', '""') + '"' for t in sorted(terms))
    if not clause:
        rows = db.execute(
            f"SELECT best.id,c.id FROM (SELECT rowid AS id,{rank} AS score FROM {table} "
            f"WHERE {table} MATCH ? ORDER BY score,id LIMIT {CANDIDATES}) best "
            "LEFT JOIN chunks c ON c.id=best.id ORDER BY best.score,best.id", (match,)).fetchall()
        if all(live is not None for _, live in rows):
            return [cid for cid, _ in rows]
    return [r[0] for r in db.execute(
        f"SELECT c.id FROM {table} JOIN chunks c ON c.id = {table}.rowid WHERE {table} MATCH ? {clause} "
        f"ORDER BY {rank}, c.id LIMIT {CANDIDATES}", (match, *args))]


def lexical(db: sqlite3.Connection, query: str, path: str | None) -> list[int]:
    words = {w.lower() for w in WORD.findall(split_identifiers(query)) if len(w) > 1}
    return fts(db, "lex", "bm25(lex, 5.0, 2.0, 1.0)", words, path)


def trigram(db: sqlite3.Connection, query: str, path: str | None) -> list[int]:
    return fts(db, "tri", "bm25(tri)", set(re.findall(r"[\w./-]{3,}", query)), path)


class EmbeddingError(RuntimeError):
    pass


def embedder(*, local_files_only: bool):
    from fastembed import TextEmbedding

    model = TextEmbedding(EMBED_MODEL, threads=os.cpu_count(), cache_dir=str(CACHE / "models"),
                          local_files_only=local_files_only, lazy_load=True)
    # FastEmbed 0.9.x does not expose the resolved artifacts through its public API.
    directory = Path(model.model._model_dir)
    files = [(str(path.relative_to(directory)), file_signature(info))
             for path in sorted(directory.rglob("*"))
             if stat.S_ISREG((info := path.stat()).st_mode)]
    dimension = model.embedding_size
    if not files or dimension < 1:
        raise EmbeddingError("cannot verify the local model artifacts")
    identity = json.dumps(["fastembed", package_version("fastembed"), EMBED_MODEL, directory.name, files,
                           dimension, INDEX_VERSION, EMBED_CHARS, "path-symbol-text/l2-unit/little-endian-f32-v1"])
    return model, hashlib.sha256(identity.encode()).hexdigest(), dimension


def vector_key(identity: str, path: str, symbol: str, content: str, parser: str, vector: bytes) -> str:
    digest = hashlib.sha256(json.dumps([identity, path, symbol, content, parser]).encode())
    digest.update(vector)
    return digest.hexdigest()


def unit_vector(value, dimension: int):
    import numpy as np

    vector = np.asarray(value, dtype="<f4")
    if vector.shape != (dimension,) or not np.isfinite(vector).all():
        raise EmbeddingError("model returned an incompatible vector")
    norm = np.linalg.norm(vector.astype(np.float64))
    if not norm or not np.isfinite(norm):
        raise EmbeddingError("model returned a zero or non-finite vector")
    return (vector / norm).astype("<f4")


def keyed_vectors(db: sqlite3.Connection, identity: str, dimension: int, path: str | None):
    clause, args = path_clause(path)
    for cid, name, symbol, content, parser, vector, key in db.execute(
        "SELECT c.id,c.path,c.symbol,c.content_id,f.parser,c.vec,c.vec_key "
        f"FROM chunks c LEFT JOIN files f ON c.path=f.path WHERE c.vec IS NOT NULL {clause}", args
    ):
        if (isinstance(vector, bytes) and len(vector) == 4 * dimension
                and key == vector_key(identity, name, symbol, content, parser, vector)):
            yield cid, vector


def normalized(matrix):
    import numpy as np

    return np.isfinite(matrix).all(axis=-1) & np.isclose(np.linalg.norm(matrix, axis=-1), 1, atol=1e-4)


def valid_vectors(db: sqlite3.Connection, identity: str, dimension: int, path: str | None):
    import numpy as np

    rows = list(keyed_vectors(db, identity, dimension, path))
    matrix = np.frombuffer(b"".join(vector for _, vector in rows), dtype="<f4").reshape(len(rows), dimension)
    valid = normalized(matrix)
    return [cid for (cid, _), keep in zip(rows, valid) if keep], matrix[valid]


def embed_pending(db: sqlite3.Connection) -> int:
    count, = db.execute("SELECT count(*) FROM chunks").fetchone()
    if not count:
        return 0
    print(f"Loading {EMBED_MODEL} for indexing (Ctrl-C to stop)", file=sys.stderr, flush=True)
    try:
        import numpy as np

        model, identity, dimension = embedder(local_files_only=False)
    except Exception:
        raise EmbeddingError("cannot load the embedding model; check FastEmbed and the local model cache") from None
    ready = {cid for cid, blob in keyed_vectors(db, identity, dimension, None)
             if normalized(np.frombuffer(blob, dtype="<f4"))}
    total = count - len(ready)
    if not total:
        return 0
    completed, last_id = 0, 0
    while batch := db.execute(
        "SELECT c.id,c.path,c.symbol,c.text,c.content_id,f.parser FROM chunks c "
        "LEFT JOIN files f ON c.path=f.path WHERE c.id > ? ORDER BY c.id LIMIT 64", (last_id,)
    ).fetchall():
        last_id = batch[-1][0]
        pending = [row for row in batch if row[0] not in ready]
        if not pending:
            continue
        texts = [f"{p}\n{s}\n{t}"[:EMBED_CHARS] for _, p, s, t, _, _ in pending]
        try:
            vectors = list(model.embed(texts, batch_size=64))
            if len(vectors) != len(pending):
                raise EmbeddingError("model returned an incomplete embedding batch")
            updates = []
            for (cid, name, symbol, _, content, parser), value in zip(pending, vectors):
                vector = unit_vector(value, dimension).tobytes()
                updates.append((vector, vector_key(identity, name, symbol, content, parser, vector), cid))
        except Exception:
            raise EmbeddingError("could not embed a complete, valid batch; previous batches were kept") from None
        with db:
            db.executemany("UPDATE chunks SET vec=?,vec_key=? WHERE id=?", updates)
            db.execute("INSERT OR IGNORE INTO meta VALUES('indexed_vectors','1')")
        completed += len(updates)
        print(f"Embedded {completed}/{total} chunks", file=sys.stderr, flush=True)
    return completed


def semantic(db: sqlite3.Connection, query: str | None, path: str | None, *, enabled: bool = True):
    clause, args = path_clause(path)
    total, stored = db.execute(f"SELECT count(*),count(c.vec) FROM chunks c WHERE 1 {clause}", args).fetchone()
    if not enabled:
        return [], "disabled", 0, total
    if not stored:
        state = "stale" if total and db.execute("SELECT 1 FROM meta WHERE key='indexed_vectors'").fetchone() else "missing"
        return [], state, 0, total
    try:
        model, identity, dimension = embedder(local_files_only=True)
        ids, matrix = valid_vectors(db, identity, dimension, path)
    except ImportError:
        return [], "disabled", 0, total
    except sqlite3.DatabaseError:
        raise
    except Exception:
        return [], "stale", 0, total
    ready = len(ids)
    state = "ready" if ready == total else "partial" if ready else "stale"
    if not ready or query is None:
        return [], state, ready, total
    try:
        vector = unit_vector(next(iter(model.query_embed([query]))), dimension)
    except Exception:
        return [], "stale", 0, total
    scores = matrix @ vector
    return [ids[i] for i in (-scores).argsort(kind="stable")[:CANDIDATES]], state, ready, total


def rrf(rankings: list[list[int]], weights: tuple[float, ...] = RRF_WEIGHTS,
        boosts: dict[int, float] | None = None) -> list[int]:
    scores = dict(boosts or {})
    for ranking, weight in zip(rankings, weights):
        for rank, item in enumerate(ranking):
            scores[item] = scores.get(item, 0.0) + weight / (RRF_K + rank + 1)
    return sorted(scores, key=lambda i: (-scores[i], i))


def lexical_boosts(db: sqlite3.Connection, query: str, path: str | None, rankings: list[list[int]]) -> dict[int, float]:
    query = query.strip()
    if "/" in query or query in TEXT_NAMES or Path(query).suffix.lower() in TEXT_SUFFIXES:
        clause, args = path_clause(path)
        rows = db.execute(f"SELECT c.id FROM chunks c WHERE c.path=? {clause} ORDER BY c.id LIMIT ?",
                          (query.removeprefix("./"), *args, CANDIDATES))
        exact_path = {i: PATH_BOOST for i, in rows}
        if exact_path:
            return exact_path
        if PATH_SUFFIX_QUERY.fullmatch(query) and Path(query).suffix.lower() in TEXT_SUFFIXES:
            rows = db.execute(
                f"SELECT c.path, substr(c.path,-length(?)-1,1)='/' AS boundary FROM files c "
                f"WHERE substr(c.path,-length(?))=? {clause} "
                "ORDER BY boundary DESC,length(c.path),c.path LIMIT 2", (query, query, query, *args)).fetchall()
            if rows and (len(rows) == 1 or rows[0][1] > rows[1][1] or
                         (not rows[0][1] and len(rows[0][0]) < len(rows[1][0]))):
                return {i: PATH_BOOST for i, in db.execute(
                    "SELECT id FROM chunks WHERE path=? ORDER BY start,id LIMIT ?", (rows[0][0], CANDIDATES))}
    match = DEFINITION_QUERY.fullmatch(query)
    candidates = set().union(*rankings)
    if not match or not candidates:
        return {}
    name = match[1]
    normalized = name.replace("_", "").casefold()
    rows = db.execute(f"SELECT id,start,end,segments FROM chunks WHERE id IN ({','.join('?' * len(candidates))})",
                      sorted(candidates))
    boosts = {}
    partial = {}
    folded = name.casefold()
    for cid, start, end, segments in rows:
        for part in json.loads(segments or "[]"):
            if part["kind"] != "definition" or not start <= part["start"] <= min(end, start + HIT_LINES - 1):
                continue
            names = (part["name"], part["qualified"])
            if name in names:
                boosts[cid] = DEFINITION_BOOST
                break
            if any(normalized == value.replace("_", "").casefold() for value in names):
                boosts[cid] = NORMALIZED_DEFINITION_BOOST
            if len(folded) >= 3:
                for value in names:
                    value = value.casefold()
                    if folded in value:
                        fit = (not value.startswith(folded), not value.endswith(folded), len(value))
                        partial[cid] = min(partial.get(cid, fit), fit)
    if boosts or not partial:
        return boosts
    best = min(partial.values())
    return {cid: PARTIAL_DEFINITION_BOOST for cid, fit in partial.items() if fit == best}


def uncovered(first: int, last: int, shown: list[tuple[int, int]]):
    for start, end in sorted(shown):
        if start > last:
            break
        if first < start:
            yield first, start - 1
        first = max(first, end + 1)
    if first <= last:
        yield first, last


def unique_hits(db: sqlite3.Connection, ranked: list[int], k: int) -> list[Hit]:
    if not ranked or k == 0:
        return []
    spans = {cid: (path, start, end) for cid, path, start, end in db.execute(
        f"SELECT id,path,start,end FROM chunks WHERE id IN ({','.join('?' * len(ranked))})", ranked)}
    seen = set()
    shown = defaultdict(list)
    hits = []
    for cid in ranked:
        span = spans[cid]
        if span in seen:
            continue
        seen.add(span)
        path, start, end = span
        for first, last in uncovered(start, end, shown[path]):
            hits.append(Hit(cid, path, first, last, 1 / (len(hits) + 1)))
            shown[path].append((first, min(last, first + HIT_LINES - 1)))
            if len(hits) == k:
                break
        if len(hits) == k:
            break
    hits = hits[:k]
    next_start = {}
    # A hidden tail must not claim lines displayed by another result.
    for hit in sorted(hits, key=lambda h: -h.start):
        hit.end = min(hit.end, next_start.get(hit.path, hit.end + 1) - 1)
        next_start[hit.path] = hit.start
    return hits


def search(db: sqlite3.Connection, root: Path, query: str, path: str | None, k: int,
           use_dense: bool = True, *, semantic_only: bool = False, diagnostics: bool = False) -> tuple[list[Hit], str]:
    refresh(db, root)
    note = ""
    requested = "semantic" if semantic_only else "hybrid" if use_dense else "lexical"
    effective = requested
    coverage = ""
    if use_dense or semantic_only:
        ids, state, ready, total = semantic(db, query, path)
        coverage = f" semantic={state} ready={ready}/{total}"
        if not ids:
            effective = "none" if semantic_only else "lexical"
        if semantic_only and not ids:
            note = f"No semantic matches: {state} ({ready}/{total} ready). Use `smart-read status` to check coverage."
        elif total and state != "ready":
            note = f"note: semantic {state} ({ready}/{total} ready); run `smart-read index` explicitly to refresh vectors"
    if diagnostics:
        print(f"smart-read: requested={requested} effective={effective}{coverage}", file=sys.stderr)
    if semantic_only:
        return unique_hits(db, ids, k), note
    rankings = [lexical(db, query, path), trigram(db, query, path)]
    boosts = lexical_boosts(db, query.removeprefix(f"{root}/"), path, rankings)
    if use_dense:
        rankings.append(ids)
    return unique_hits(db, rrf(rankings, boosts=boosts), k), note


def render(db: sqlite3.Connection, hits: list[Hit], note: str, *,
           max_tokens: int | None = None, ranges_only: bool = False, top_default: bool = False) -> str:
    out = [note] if note else []
    for n, hit in enumerate(hits, 1):
        path, start, end = hit.path, hit.start, hit.end
        header = f"[{n}] {path}:{start}-{end}"
        if ranges_only:
            out.append(header)
            continue
        origin, symbol, text = db.execute("SELECT start,symbol,text FROM chunks WHERE id=?", (hit.cid,)).fetchone()
        lines = text.split("\n")[start - origin:end - origin + 1]
        shown = lines[:HIT_LINES]
        body = "\n".join(f"{start + i:>5}  {line}" for i, line in enumerate(shown))
        more = f"\n      … {len(lines) - len(shown)} more lines (read {path} lines {start + len(shown)}-{end})" \
            if len(lines) > len(shown) else ""
        out.append(f"{header}  {symbol}  ({hit.score:.2f})\n{body}{more}")
    if top_default and len(hits) == DEFAULT_RESULTS:
        out.append(f"Top {DEFAULT_RESULTS} shown; use -k to inspect more candidates.")
    text = ("\n" if ranges_only else "\n\n").join(out) or "No matches."
    if max_tokens is None and not ranges_only:
        return text if len(text) <= OUTPUT_CAP else text[:OUTPUT_CAP] + "\n" + CAP_NOTICE
    limit = min(OUTPUT_CAP, max_tokens * CHARS_PER_TOKEN if max_tokens is not None else OUTPUT_CAP) - 1
    encoded = text.encode("utf-8")
    if len(encoded) <= limit:
        return text
    notice = CAP_NOTICE.encode("utf-8")
    if len(notice) >= limit:
        return "..."
    kept = encoded[:limit - len(notice)].rpartition(b"\n")[0].rstrip(b"\n")
    return kept.decode("utf-8") + "\n" + CAP_NOTICE if kept else CAP_NOTICE


def found(db: sqlite3.Connection, hits: list[Hit], note: str, *,
          max_tokens: int | None = None, ranges_only: bool = False, top_default: bool = False) -> str:
    text = render(db, hits, note, max_tokens=max_tokens, ranges_only=ranges_only, top_default=top_default)
    paths = sorted({hit.path for hit in hits})
    files, size = db.execute(
        f"SELECT count(*), coalesce(sum(size), 0) FROM files WHERE path IN ({','.join('?' * len(paths))})", paths).fetchone()
    record("search", len(hits), files, size, text)
    return text


def sandbox_usage() -> Path:
    return Path(tempfile.gettempdir()) / "smart-read-usage.jsonl"


def record(command: str, hits: int, files: int, baseline: int, output: str) -> None:
    """Log one call; baseline is the size of every file shown, i.e. reading those files whole."""
    agent = "codex" if os.environ.get("CODEX_THREAD_ID") or os.environ.get("CODEX_SANDBOX") else \
        "claude" if os.environ.get("CLAUDECODE") else "other"
    entry = {"ts": int(time.time()), "agent": agent, "command": command, "hits": hits, "files": files,
             "baseline": baseline, "output": len(output)}
    for use_fallback in (False, True):
        try:
            target = sandbox_usage() if use_fallback else USAGE
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("a") as log:
                log.write(json.dumps(entry) + "\n")
            return
        except OSError:
            continue


def gain() -> str:
    totals: dict[tuple[str, str], list[int]] = {}
    try:
        fallback = sandbox_usage()
    except FileNotFoundError:
        fallback = None
    if fallback is not None and fallback.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        with USAGE.open("a") as log:
            log.write(fallback.read_text())
        fallback.unlink()
    try:
        lines = USAGE.read_text().splitlines()
    except FileNotFoundError:
        lines = []
    for line in lines:
        try:
            e = json.loads(line)
            row = totals.setdefault((e["agent"], e["command"]), [0] * 5)
            for i, n in enumerate((1, e["hits"], e["files"], e["output"], e["baseline"])):
                row[i] += n
        except (ValueError, KeyError, TypeError):
            continue
    if not totals:
        return "No smart-read calls recorded yet."
    totals[("total", "")] = [sum(col) for col in zip(*totals.values())]

    def tok(chars: int) -> str:
        n = chars / CHARS_PER_TOKEN
        return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.1f}K" if n >= 1e3 else f"{n:.0f}"
    out = [f"{'agent':<7} {'command':<8} {'calls':>6} {'ranges':>7} {'files':>6} {'shown':>8} {'whole':>8} "
           f"{'saved':>8} {'saved%':>7}"]
    for (agent, command), (calls, hits, files, shown, whole) in totals.items():
        pct = f"{(whole - shown) / whole:.0%}" if whole else "-"
        out.append(f"{agent:<7} {command:<8} {calls:>6} {hits:>7} {files:>6} {tok(shown):>8} {tok(whole):>8} "
                   f"{tok(whole - shown):>8} {pct:>7}")
    return "\n".join(out) + (f"\n\nTokens ≈ chars/{CHARS_PER_TOKEN}. 'whole' = reading every file shown in full; "
                             "follow-up range reads are not subtracted.")


def ast_grep_outline(file: Path, lines: list[str]) -> list[tuple[int, int, str]]:
    # shortcut: keep Python's decorator ranges until ast-grep includes them.
    if file.suffix.lower() in (".py", ".pyi") and any(line.lstrip().startswith("@") for line in lines):
        return []
    try:
        result = subprocess.run(["ast-grep", "outline", "--config", os.devnull, "--items", "all",
                                 "--view", "expanded", "--json=compact", "--", str(file.absolute())],
                                capture_output=True, encoding="utf-8", check=True, timeout=5)
        document, = json.loads(result.stdout)
        rows = []
        for item in document["items"]:
            for entry in (item, *item.get("members", [])):
                start, end = entry["range"]["start"], entry["range"]["end"]
                first, last = start["line"] + 1, end["line"] + bool(end["column"])
                if 1 <= first <= last <= len(lines):
                    rows.append((first, last, " ".join(entry["signature"].split())[:80]))
        return rows
    except (OSError, subprocess.SubprocessError, ValueError, LookupError, TypeError, AttributeError):
        return []


def outline(file: Path) -> str:
    lines = file.read_text(encoding="utf-8", errors="replace").splitlines()
    rows = []
    if lines:
        is_sql = file.suffix.lower() == ".sql"
        rows = [] if is_sql else ast_grep_outline(file, lines)
        if not rows:
            segments = segments_of(file.name, lines)
            rows = [(s.start, s.end, s.label) for segment in segments
                    for s in ((segment, *segment.members) if is_sql else (segment,))]
    return f"{file} ({len(lines)} lines)\n" + "\n".join(f"{a:>5}-{b:<5} {s}" for a, b, s in rows)


def main() -> int:
    parser = argparse.ArgumentParser(prog="smart-read", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("search", help="find the code relevant to a question or identifier")
    find.add_argument("query")
    find.add_argument("--path", help="limit to a file, directory prefix or glob (repo-relative)")
    find.add_argument("-k", type=int, help=f"maximum results (default: {DEFAULT_RESULTS})")
    mode = find.add_mutually_exclusive_group()
    mode.add_argument("--lexical", dest="mode", action="store_const", const="lexical", help="BM25 + trigram only, no models (default)")
    mode.add_argument("--hybrid", dest="mode", action="store_const", const="hybrid", help="lexical plus valid local vectors")
    mode.add_argument("--semantic", dest="mode", action="store_const", const="semantic", help="valid local vectors only")
    find.add_argument("--diagnostics", action="store_true", help="report requested and effective modes on stderr")
    find.add_argument("--max-tokens", type=int, help=f"estimated output budget (implicit lexical snippets: {DEFAULT_TOKENS})")
    find.add_argument("--ranges-only", action="store_true", help="print path/range headers without source lines")
    show = commands.add_parser("outline", help="symbols of a file with line ranges")
    show.add_argument("file")
    build = commands.add_parser("index", help="refresh and embed pending chunks in the foreground (Ctrl-C to stop)")
    build.add_argument("--root")
    status = commands.add_parser("status", help="refresh lexical rows and report semantic coverage without downloads")
    status.add_argument("--root")
    status.add_argument("--lexical", action="store_true", help="report disabled without loading a model")
    build.add_argument("--lexical", action="store_true", help="refresh chunks without loading a model")
    for command in (find, build, status):
        command.add_argument("--profile", choices=("balanced", "quality"), help="opt in to a local hybrid preview")
        command.add_argument("--shell-scope", action="store_true", help="also include tracked shell shebangs and Bats files")
    find.add_argument("--evidence", action="store_true", help="experimental related evidence expansion (preview only)")
    commands.add_parser("gain", help="usage and estimated token savings of search and outline calls")
    args = parser.parse_args()
    if args.command == "search" and args.max_tokens is not None and args.max_tokens < 1:
        find.error("--max-tokens must be positive")
    if args.command == "gain":
        print(gain())
        return 0
    if args.command == "outline":
        text = outline(Path(args.file))
        record("outline", 1, 1, Path(args.file).stat().st_size, text)
        print(text)
        return 0
    command = dict(search=find, index=build, status=status)[args.command]
    if args.command == "search":
        if args.mode is None:
            args.mode = "hybrid" if args.profile else "lexical"
        args.top_default = args.k is None and args.mode == "lexical" and not args.ranges_only
        if args.top_default and args.max_tokens is None:
            args.max_tokens = DEFAULT_TOKENS
        if args.k is None:
            args.k = DEFAULT_RESULTS
    model_free = getattr(args, "mode", None) == "lexical" or getattr(args, "lexical", False)
    if args.profile and (model_free or getattr(args, "mode", None) == "semantic"):
        command.error("--profile requires hybrid retrieval; omit it for --lexical or --semantic")
    if args.shell_scope and not (args.profile or model_free):
        command.error("--shell-scope requires --lexical or --profile")
    if getattr(args, "evidence", False) and not args.profile:
        command.error("--evidence requires --profile")
    namespace = ""
    if args.profile or args.shell_scope:
        import smart_read_preview as preview

        namespace = preview.SCHEMA + ("-shell" if args.shell_scope else "")
    try:
        root = repo_root(Path(getattr(args, "root", None) or os.getcwd()))
    except ValueError as exc:
        parser.error(str(exc))
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        with (CACHE / f"{cache_key(root)}{namespace}.indexing").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                print(f"{root}: index in use by another smart-read command; retry after it finishes", file=sys.stderr)
                return 1
            with closing(connect(root, namespace=namespace) if namespace else connect(root)) as db:
                if namespace:
                    return preview.run(db, root, args)
                if args.command == "index":
                    files = refresh(db, root)
                    print(f"{root}: {files} files re-chunked", file=sys.stderr, flush=True)
                    if not args.lexical:
                        print(f"{root}: {embed_pending(db)} chunks embedded")
                elif args.command == "status":
                    refresh(db, root)
                    _, state, ready, total = semantic(db, None, None, enabled=not args.lexical)
                    print(f"semantic {state} ({ready}/{total} ready)")
                else:
                    path = args.path
                    if path and Path(path).is_absolute():
                        path = os.path.relpath(path, root)
                    hits, note = search(db, root, args.query, path, args.k, use_dense=args.mode != "lexical",
                                        semantic_only=args.mode == "semantic", diagnostics=args.diagnostics)
                    print(found(db, hits, note, max_tokens=args.max_tokens, ranges_only=args.ranges_only,
                                top_default=args.top_default))
    except PermissionError:
        if namespace:
            print(f"{root}: cannot access smart-read preview source or cache", file=sys.stderr)
            return 1
        if args.command != "search" or args.mode != "lexical":
            raise
        with closing(connect(root, memory=True)) as db:
            path = os.path.relpath(args.path, root) if args.path and Path(args.path).is_absolute() else args.path
            hits, note = search(db, root, args.query, path, args.k, use_dense=False, diagnostics=args.diagnostics)
            print(found(db, hits, note, max_tokens=args.max_tokens, ranges_only=args.ranges_only,
                        top_default=args.top_default))
    except KeyboardInterrupt:
        print("Index/search interrupted; completed embedding batches are saved.", file=sys.stderr)
        return 130
    except sqlite3.DatabaseError as exc:
        print(f"{root}: cannot use smart-read cache: {exc}", file=sys.stderr)
        return 1
    except EmbeddingError as exc:
        print(f"{root}: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.modules.setdefault("smart_read", sys.modules[__name__])
    sys.exit(main())
