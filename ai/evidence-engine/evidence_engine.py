"""Gather and verify engineering evidence in a local Git worktree."""

import argparse
import ast
import hashlib
import json
import os
import re
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

if sys.version_info < (3, 11):
    raise SystemExit(
        f"Evidence Engine requires Python 3.11+; got {sys.version.split()[0]} at {sys.executable}. "
        "Use a compatible interpreter (dotfiles: $HOME/.local/bin/python3)."
    )

import evidence_state
import evidence_verify
import evidence_workflow


HERE = Path(__file__).resolve().parent
TOOLCHAIN = HERE.parent if HERE.name == "evidence-engine" else HERE
LSP = TOOLCHAIN / "skills/navigation-retrieval/scripts/lsp.lua"
SMART_READ = TOOLCHAIN / "smart-read/smart_read.py"
INSTALLED_LSP = HERE / "evidence_lsp.lua"
SERVERS = {".py": "basedpyright-langserver", ".pyi": "basedpyright-langserver",
           ".sh": "bash-language-server", ".bash": "bash-language-server",
           ".c": "clangd", ".h": "clangd", ".cpp": "clangd", ".cc": "clangd",
           ".hpp": "clangd", ".sql": "sqllens-language-server"}
SOURCE_LIMIT = 1024 * 1024
SOURCE_FILES_LIMIT = 128
SYMBOLS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
CONFIG_SUFFIXES = (".toml", ".json", ".yaml", ".yml", ".ini")
RANK = {kind: index for index, kind in enumerate(("definition", "caller", "test", "config", "dependency", "reference"))}
PROFILES = {"local": 1, "shared": 2, "integration": 2, "unknown": 1}
TRANSPORT_LIMIT = 256 * 1024


class EngineError(Exception):
    def __init__(self, message, code=2):
        super().__init__(message)
        self.code = code


@dataclass
class Run:
    code: int | None
    stdout: bytes = b""
    stderr: bytes = b""
    problem: str = ""
    clipped: bool = False


def run(argv, cwd, *, timeout=25, limit=2 * SOURCE_LIMIT, env=None):
    try:
        process = subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    except OSError as exc:
        return Run(None, problem=f"unavailable: {exc.strerror}")
    buffers = [bytearray(), bytearray()]
    deadline = time.monotonic() + timeout
    problem = ""
    clipped = False
    with process, selectors.DefaultSelector() as selector:
        try:
            for stream, buffer in zip((process.stdout, process.stderr), buffers):
                selector.register(stream, selectors.EVENT_READ, buffer)
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(argv, timeout)
                for event, _ in selector.select(remaining):
                    data = os.read(event.fd, 65536)
                    if not data:
                        selector.unregister(event.fileobj)
                    else:
                        space = limit - len(event.data)
                        event.data.extend(data[:space])
                        clipped |= len(data) > space
            process.wait(max(0, deadline - time.monotonic()))
        except (subprocess.TimeoutExpired, KeyboardInterrupt, OSError) as exc:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait()
            if isinstance(exc, KeyboardInterrupt):
                raise
            problem = f"timed out after {timeout}s" if isinstance(exc, subprocess.TimeoutExpired) else "could not capture output"
    return Run(process.returncode, bytes(buffers[0]), bytes(buffers[1]), problem, clipped)


def worktree(path):
    # Ignore inherited Git directory/index overrides: commands describe this worktree.
    if any(os.environ.get(key) for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR")):
        raise EngineError("Unset Git directory, worktree, or index overrides before running the engine.")
    result = run(["git", "rev-parse", "--show-toplevel"], path, limit=32768)
    if result.problem:
        raise EngineError(f"Git {result.problem}", 3)
    if result.code != 0 or result.clipped:
        raise EngineError("Choose a directory within a Git worktree.")
    return Path(os.fsdecode(result.stdout.removesuffix(b"\n"))).resolve()


def scoped(root, name):
    path = root / name
    if ".." in path.parts or path.absolute() != path.resolve() or not path.is_relative_to(root):
        raise EngineError("Use a non-symlink path inside the Git worktree.")
    if ".git" in path.relative_to(root).parts:
        raise EngineError("Git metadata is not a source path.")
    return path


def read_source(path):
    try:
        with open(path, "rb", opener=lambda p, flags: os.open(p, flags | os.O_NOFOLLOW | os.O_NONBLOCK)) as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                return None
            raw = stream.read(SOURCE_LIMIT + 1)
        if len(raw) <= SOURCE_LIMIT and b"\0" not in raw:
            return raw.decode("utf-8")
    except (OSError, UnicodeError):
        pass
    return None


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def envelope(status="ok", **fields):
    return {"schema_version": 1, "status": status, **fields}


def fit(budget, result):
    budget = min(budget, TRANSPORT_LIMIT)
    evidence = result.get("evidence", [])
    if evidence:
        result["evidence"] = []
        result["omitted_evidence_count"] = len(evidence)
        used = len(encode(result).encode())
        omitted = []
        for row in evidence:
            size = len(encode(row).encode()) + 1
            if used + size > budget:
                omitted.append({k: row[k] for k in ("id", "kind", "path", "start_line", "end_line")})
                continue
            used += size
            result["evidence"].append(row)
            result["omitted_evidence_count"] -= 1
        if omitted:
            result["coverage"] = {**result.get("coverage", {}), "truncated": True}
            result["omitted_evidence"] = omitted[:30]
    if len(encode(result)) + 1 > TRANSPORT_LIMIT:
        keep = {key: result[key] for key in ("session_id", "scope", "settings", "target", "fresh") if key in result}
        gaps = result.get("gaps", [])
        result = envelope(result["status"], **keep, coverage={**result.get("coverage", {}), "truncated": True},
                          omitted_evidence_count=len(evidence), omitted_gap_count=max(0, len(gaps) - 10),
                          omitted_relationship_count=len(result.get("relationships", [])),
                          gaps=["Transport limit exceeded. Narrow the query or page stored evidence.",
                                *(gap[:300] for gap in gaps[:10])])
    return result


def project(result, view):
    if view == "diagnostic":
        return result
    if "runs" in result:
        result["runs"] = [{key: value for key, value in row.items() if key != "elapsed_ms"}
                          for row in result["runs"]]
    if view != "compact":
        return result
    result.pop("runs", None)  # Tool problems are already in gaps.
    if "target" in result and result["target"]:
        result["target"] = {key: value for key, value in result["target"].items() if key != "raw_ref"}
    if "candidates" in result:
        result["candidates"] = [{key: value for key, value in row.items() if key != "raw_ref"}
                                for row in result["candidates"]]
    if "evidence" in result:
        def compact(row):
            return {key: ([compact(item) for item in value] if key in ("provenance", "additional_matches") else value)
                    for key, value in row.items() if key not in ("raw_ref", "content_hash", "source_evidence_hash")}

        target = result.get("target")
        selected = {row["id"] for row in result["evidence"] if target and row["path"] == target["path"]
                    and row["start_line"] <= target["start_line"] <= target["end_line"] <= row["end_line"]}
        priorities = dict.fromkeys(selected, 0)
        for edge in result.get("relationships", []):
            if edge["target"] in selected and edge["kind"] in ("caller", "test"):
                ident, rank = edge["source"], RANK[edge["kind"]]
                priorities[ident] = min(priorities.get(ident, rank), rank)

        result["evidence"] = [compact(row) for row in sorted(
            result["evidence"], key=lambda row: (priorities.get(row["id"], 3), order(row)))]
    return result


def report(result, machine):
    if machine:
        print(encode(result))
    else:
        print(result["status"] + (f"  session: {result['session_id']}" if "session_id" in result else ""))
        for row in result.get("evidence", []) + result.get("omitted_evidence", []) + result.get("candidates", []):
            print(f"  {row.get('id') or row.get('symbol') or row.get('method', '')} {row.get('kind', '')}: "
                  f"{row['path']}:{row['start_line']}-{row['end_line']}")
        for gap in result.get("gaps", []):
            print(f"  gap: {gap}")
        for key in sorted(result.keys() - {"status", "schema_version", "session_id", "evidence", "omitted_evidence",
                                           "candidates", "gaps", "runs", "coverage", "relationships"}):
            print(f"  {key}: {encode(result[key])}")


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"))


class Discovery:
    def __init__(self, root, visible=None):
        self.root = root
        self.visible = visible
        self.runs = []
        self.gaps = []
        self.files = {}
        self.searches = {}
        self.truncated = False

    def searchable(self, name):
        if self.visible is None or name in self.visible:
            return True
        gap = "Skipped locations outside the fingerprinted regular files (such as ignored files or submodule contents)."
        if gap not in self.gaps:
            self.gaps.append(gap)
        return False

    def tool(self, argv, name, normal=(0,), **kwargs):
        start = time.monotonic()
        result = run(argv, self.root, **kwargs)
        record = {"id": f"run-{len(self.runs) + 1}", "tool": name, "exit_code": result.code,
                  "stdout_bytes": len(result.stdout), "stderr_bytes": len(result.stderr),
                  "elapsed_ms": round((time.monotonic() - start) * 1000, 3)}
        if result.clipped:
            self.truncated = True
            self.gaps.append(f"{name}: output limit reached.")
        if result.problem or result.code not in normal or result.stderr:
            message = result.problem or result.stderr.decode(errors="replace").strip()[:300] or f"exit {result.code}"
            record["diagnostic"] = message
            self.gaps.append(f"{name}: {message}")
        self.runs.append(record)
        return result, record["id"]

    def source(self, name):
        if not self.searchable(name):
            return [], None
        if name not in self.files:
            if len(self.files) >= SOURCE_FILES_LIMIT:
                self.truncated = True
                message = f"Source analysis reached {SOURCE_FILES_LIMIT} files; narrow the scope."
                if message not in self.gaps:
                    self.gaps.append(message)
                return [], None
            try:
                text = read_source(scoped(self.root, name))
            except EngineError:
                text = None
            if text is None:
                self.gaps.append(f"Source unavailable or outside supported UTF-8/size scope: {name}")
                self.files[name] = [], None
            else:
                tree = None
                if Path(name).suffix in (".py", ".pyi"):
                    try:
                        tree = ast.parse(text)
                    except (SyntaxError, RecursionError):
                        self.gaps.append(f"Python syntax could not be parsed: {name}")
                normalized = text.replace("\r\n", "\n").replace("\r", "\n")
                self.files[name] = normalized.removesuffix("\n").split("\n") if normalized else [], tree
        return self.files[name]

    def matches(self, symbol, scope, globs=()):
        key = (symbol, scope, tuple(globs))
        if key in self.searches:
            return self.searches[key]
        result, ref = self.tool(["rg", "--no-config", "--json", "--hidden", "-g", "!.git",
                                 *(arg for glob in globs for arg in ("-g", glob)),
                                 "-w", "-F", "-e", symbol, "--", scope], "rg", (0, 1))
        hits = set()
        for raw in result.stdout.split(b"\n"):
            if not raw:
                continue
            try:
                event = json.loads(raw)
                if event["type"] == "match":
                    data = event["data"]
                    name = data["path"]["text"].removeprefix("./")
                    if self.searchable(name):
                        hits.add((name, data["line_number"]))
            except (ValueError, KeyError):
                self.gaps.append("rg: match omitted (incomplete JSON or non-UTF-8 path).")
                self.truncated = True
        self.searches[key] = sorted(hits), ref
        return self.searches[key]

    def definitions(self, name, symbol):
        lines, tree = self.source(name)
        if tree is not None:
            return [(start(node), node.end_lineno, node.name, "python-ast", None, node.lineno)
                    for node in ast.walk(tree) if isinstance(node, SYMBOLS) and (not symbol or node.name == symbol)]
        suffix = Path(name).suffix.lower()
        if not lines or suffix in (".py", ".pyi") or symbol and suffix in (
            ".md", ".txt", ".toml", ".json", ".yaml", ".yml", ".ini"
        ):
            return []
        result, ref = self.tool(["ast-grep", "outline", "--config", os.devnull, "--view", "expanded",
                                 "--json=compact", "--", name], "ast-grep outline")
        if result.code != 0:
            return []
        try:
            return [(item["range"]["start"]["line"] + 1,
                     item["range"]["end"]["line"] + bool(item["range"]["end"]["column"]),
                     item["name"], "ast-grep outline", ref, item["range"]["start"]["line"] + 1)
                    for doc in json.loads(result.stdout) for top in doc["items"]
                    for item in (top, *top.get("members", [])) if not item.get("isImport")
                    and item.get("name") and (not symbol or item["name"] == symbol)]
        except (ValueError, KeyError, TypeError):
            self.gaps.append("ast-grep outline: structured ranges unavailable.")
            return []

    def ranked(self, target, scope):
        command = [os.sys.executable, str(SMART_READ)] if SMART_READ.is_file() else ["smart-read"]
        help_result, _ = self.tool(command + ["search", "--help"], "smart-read help")
        if help_result.code != 0 or b"--ranges-only" not in help_result.stdout:
            self.gaps.append("Compatible smart-read ranges-only search unavailable.")
            return []
        result, ref = self.tool(command + ["search", "--lexical", "--ranges-only", "-k", "5",
                                          "--path", scope if scope != "." else "*", "--", target], "smart-read search")
        candidates = []
        for line in result.stdout.decode(errors="replace").splitlines():
            match = re.fullmatch(r"\[\d+\] (.+):(\d+)-(\d+)", line)
            if match:
                name, first, last = match.groups()
                candidates.append(candidate(name, int(first), int(last), None, "smart-read search", ref))
        return [row for row in candidates if 1 <= row["start_line"] <= row["end_line"] <= len(self.source(row["path"])[0])]

    def locate(self, target, scope, line=None):
        target_path = scoped(self.root, target) if line is not None or "/" in target or "." in target else None
        if target_path and target_path.is_file():
            name = target_path.relative_to(self.root).as_posix()
            if not target_path.is_relative_to(self.root / scope):
                raise EngineError("Target file is outside --path.")
            lines, _ = self.source(name)
            if line is not None and not 1 <= line <= len(lines):
                raise EngineError("Target line is outside the readable file.")
            definitions = self.definitions(name, None)
            definitions = [d for d in definitions if line is None or d[0] <= line <= d[1]]
            if line is not None and definitions:
                definitions = [min(definitions, key=lambda d: (d[1] - d[0], d[0]))]
            if not definitions and lines:
                return [candidate(name, line or 1, line or len(lines), None, "file")]
            return [candidate(name, first, last, symbol, method, ref, declaration)
                    for first, last, symbol, method, ref, declaration in sorted(definitions)]
        if line is not None:
            raise EngineError("Target file does not exist.")
        hits, ref = (self.matches(target, scope) if "\n" not in target else ([], None))
        definitions = [
            candidate(name, first, last, symbol, method, source_ref or ref, declaration)
            for name in sorted({name for name, _ in hits})
            for first, last, symbol, method, source_ref, declaration in sorted(self.definitions(name, target))
        ]
        return definitions or (
            [candidate(name, row, row, None, "rg", ref) for name, row in hits] or self.ranked(target, scope)
        )

    def lsp(self, target):
        name, line, symbol = target["path"], target["declaration_line"], target["symbol"]
        server = SERVERS.get(Path(name).suffix)
        helper = LSP if LSP.is_file() else INSTALLED_LSP
        if not server or not shutil.which(server) or not shutil.which("nvim") or not helper.is_file():
            self.gaps.append(f"Semantic references unavailable for {Path(name).suffix or 'this file type'}.")
            return {}, None
        lines, _ = self.source(name)
        if not 1 <= line <= len(lines):
            self.gaps.append("Semantic reference position is outside the file.")
            return {}, None
        declaration = lines[line - 1]
        token = re.search(rf"(?<!\w){re.escape(symbol)}(?!\w)", declaration)
        if not token:
            self.gaps.append("Semantic reference position could not be resolved.")
            return {}, None
        byte_column = len(declaration[:token.start()].encode()) + 1
        result, ref = self.tool(["nvim", "--headless", "-u", "NONE", "-i", "NONE", "-n", "-l", str(helper),
                                 "references", name, str(line), str(byte_column)], f"LSP ({server})")
        locations = {}
        for value in result.stdout.decode(errors="replace").splitlines() if result.code == 0 else ():
            if value == "More locations omitted":
                self.truncated = True
                self.gaps.append("Language server returned more locations than the helper prints.")
            elif value == "No locations returned":
                self.gaps.append("Language server returned no locations; lexical references are still checked.")
            else:
                path, _, row = value.rpartition(":")
                try:
                    key = scoped(self.root, path).relative_to(self.root).as_posix(), int(row)
                    if self.searchable(key[0]):
                        locations[key] = ref
                except (EngineError, ValueError):
                    self.gaps.append("Language server returned a location outside supported worktree scope.")
        return locations, ref

    def collect(self, target, ref_scope, config_leads=True):
        name, first, last, symbol = (target[key] for key in ("path", "start_line", "end_line", "symbol"))
        rows = []
        self.add(rows, "definition" if symbol else "reference", name, first, last, target["method"], target["raw_ref"])
        if not symbol:
            self.gaps.append("No exact symbol resolved; this range does not establish callers or tests.")
            return rows
        locations, _ = self.lsp(target)
        lexical, ref = self.matches(symbol, ref_scope)
        config, config_ref = self.matches(Path(name).name, ref_scope, ["*" + suffix for suffix in CONFIG_SUFFIXES]) if config_leads else ([], None)
        config = set(config)
        in_scope = {key for key in locations if (self.root / key[0]).is_relative_to(self.root / ref_scope)}
        if len(in_scope) < len(locations):
            self.gaps.append("Some language-server references are outside the requested directory scope.")
        keys = sorted(set(lexical) | in_scope | config)
        syntax_by_path = {}
        for path, line in keys:
            if path == name and first <= line <= last:
                continue
            lines, tree = self.source(path)
            if not 1 <= line <= len(lines):
                continue
            kind = "reference"
            if tree is not None:
                if path not in syntax_by_path:
                    syntax_by_path[path] = {
                        row for node in ast.walk(tree) if isinstance(node, ast.Call) and python_name(node.func) == symbol
                        for row in range(node.func.lineno, node.func.end_lineno + 1)
                    }
            syntax = line in syntax_by_path.get(path, ())
            if is_test(path) and (syntax or (path, line) in locations):
                kind = "test"
            elif syntax:
                kind = "caller"
            elif Path(path).suffix in CONFIG_SUFFIXES:
                kind = "config"
            method = "lsp+python-ast" if (path, line) in locations and syntax else (
                "lsp" if (path, line) in locations else "rg+python-ast" if syntax else "rg")
            enclosing = min((node for node in ast.walk(tree) if isinstance(node, SYMBOLS[:2])
                             and start(node) <= line <= node.end_lineno),
                            key=lambda node: node.end_lineno - start(node), default=None) if syntax else None
            begin, end = max(1, line - 1), min(len(lines), line + 1)
            if enclosing is not None and enclosing.end_lineno - start(enclosing) < 36:
                begin, end = start(enclosing), enclosing.end_lineno
            self.add(rows, kind, path, begin, end, method, locations.get((path, line), config_ref if (path, line) in config else ref),
                     match_line=line, **({"enclosing": f"{path}:{enclosing.lineno}"} if enclosing else {}))
        lines, tree = self.source(name)
        if tree is not None:
            names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name) and first <= node.lineno <= last}
            for node in ast.walk(tree):
                if not isinstance(node, (ast.Import, ast.ImportFrom)) or first <= node.lineno <= last:
                    continue
                if names.intersection(alias.asname or alias.name.split(".")[0] for alias in node.names):
                    self.add(rows, "dependency", name, node.lineno, node.end_lineno, "python-ast", None)
        return sorted(rows, key=order)

    def add(self, rows, kind, path, first, last, method, ref, **extra):
        lines, _ = self.source(path)
        if not 1 <= first <= last <= len(lines):
            self.gaps.append(f"Range unavailable: {path}:{first}-{last}")
            return
        snippet = "\n".join(lines[first - 1:last])
        identity = digest(encode([kind, path, first, last, snippet]))[:20]
        for row in rows:
            if row["id"] == identity:
                match = extra.get("match_line")
                if match is not None:
                    row.setdefault("additional_matches", []).append({"line": match, "method": method, "raw_ref": ref})
                return
        rows.append({"id": identity, "kind": kind, "path": path, "start_line": first, "end_line": last,
                     "content_hash": "sha256:" + digest(snippet), "method": method, "raw_ref": ref,
                     "snippet": snippet, **extra})


def start(node):
    return min([node.lineno, *(d.lineno for d in node.decorator_list)])


def python_name(node):
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else None


def is_test(path):
    file = Path(path)
    return file.name.startswith(("test_", "test-")) or file.stem.endswith(("_test", ".test")) or "tests" in file.parts


def candidate(path, first, last, symbol, method, ref=None, declaration=None):
    return {"path": path, "start_line": first, "end_line": last, "symbol": symbol,
            "method": method, "raw_ref": ref, "declaration_line": declaration}


def order(row):
    return RANK[row["kind"]], row["path"], row["start_line"], row["end_line"], row["id"]


def merge_ranges(rows, discovery):
    merged, aliases = [], {}
    groups = []
    for row in sorted(rows, key=lambda r: (r["path"], r["start_line"], r["end_line"], r["id"])):
        if groups and row["path"] == groups[-1][0]["path"] and row["start_line"] <= end:
            groups[-1].append(row)
            end = max(end, row["end_line"])
        else:
            groups.append([row])
            end = row["end_line"]
    for group in groups:
        preferred = min(group, key=order)
        start_line, end_line = group[0]["start_line"], max(row["end_line"] for row in group)
        if len(group) == 1:
            merged.append(preferred)
        else:
            provenance = [{key: value for key, value in row.items() if key not in ("id", "path", "snippet", "content_hash")}
                          for row in group]
            discovery.add(merged, preferred["kind"], preferred["path"], start_line, end_line,
                          preferred["method"], preferred["raw_ref"], provenance=provenance)
        for row in group:
            aliases[row["id"]] = merged[-1]["id"]
    return sorted(merged, key=order), aliases


def discover(root, target, path, investigate, depth=None, *, route=None, snapshot=None):
    if not target.strip() or len(target) > 1024 or any(ord(c) < 32 for c in target):
        raise EngineError("Target must be non-empty single-line text (up to 1024 characters).")
    route = route or {}
    profile = route.get("profile", "unknown")
    depth = depth if depth is not None else PROFILES[profile]
    scope = scoped(root, route.get("definition_scope", path) or ".")
    if not scope.is_dir() and not scope.is_file():
        raise EngineError("--path must be an existing directory or regular file.")
    scope = scope.relative_to(root).as_posix()
    requested_ref = route.get("reference_scope")
    ref_scope = scope if path is not None and (root / scope).is_dir() else "."
    if requested_ref is not None:
        refs = scoped(root, "." if requested_ref == "repository" else requested_ref)
        if not refs.is_dir():
            raise EngineError("--reference-scope must be repository or an existing directory.")
        ref_scope = refs.relative_to(root).as_posix()
    config_leads = profile in ("unknown", "integration")
    match = re.fullmatch(r"(.+):(\d+)", target)
    visible = {name for name, value in snapshot["files"].items() if value[:1].isdigit()} if route else None
    discoverer = Discovery(root, visible)
    settings = {}
    if route:
        settings["settings"] = {"requested": {"path": path, **route}, "definition_scope": scope,
                                "reference_scope": ref_scope, "profile": profile, "caller_depth": depth,
                                "filename_config_search": config_leads}
        if ref_scope != ".":
            discoverer.gaps.append(f"References and tests are bounded to {ref_scope}; callers elsewhere are not checked.")
        discoverer.gaps.append("Ignored inputs, nested submodule contents and external LSP configuration are outside snapshot coverage.")
    candidates = discoverer.locate(match[1] if match else target, scope, int(match[2]) if match else None)
    exact = [item for item in candidates if item["symbol"] or item["method"] == "file"]
    rows = []
    if len(exact) > 1 or exact and discoverer.truncated and match is None:
        status, chosen = "needs_disambiguation", None
    elif exact:
        status, chosen = "located", exact[0]
    else:
        status, chosen = ("needs_disambiguation" if candidates else "not_found"), None
    relationships = []
    if investigate and chosen:
        queue, seen = [(chosen, 1)], set()
        while queue and len(seen) < 8:
            current, level = queue.pop(0)
            key = current["path"], current["declaration_line"]
            if key in seen:
                continue
            seen.add(key)
            batch = discoverer.collect(current, ref_scope, config_leads)
            rows.extend(batch)
            relationships.extend(
                {"source": row["id"], "target": batch[0]["id"], "kind": row["kind"], "method": row["method"]}
                for row in batch[1:] if row["kind"] in ("caller", "test") or "lsp" in row["method"]
            )
            if level < depth:
                for row in batch[1:]:
                    if row["kind"] == "caller" and row.get("enclosing"):
                        file, line = row["enclosing"].rsplit(":", 1)
                        queue.extend((item, level + 1) for item in discoverer.locate(file, ".", int(line))
                                     if item["symbol"])
        if queue:
            discoverer.truncated = True
            discoverer.gaps.append("Caller traversal stopped after 8 definitions; expand specific callers.")
        rows, aliases = merge_ranges(rows, discoverer)
        relationships = list({encode(edge): edge for row in relationships
                              if aliases[row["source"]] != aliases[row["target"]]
                              for edge in [{**row, "source": aliases[row["source"]], "target": aliases[row["target"]]}]}.values())
        status = "partial"
        discoverer.gaps.append("Dynamic dispatch and indirect tests are not established; review scoped results.")
        if not config_leads:
            discoverer.gaps.append("Filename-only configuration leads not checked; use integration or inspect runtime wiring directly.")
    if not candidates:
        discoverer.gaps.append("No candidate in the searched scope; absence is not established.")
        if any(r["tool"] == "rg" and r["exit_code"] not in (0, 1) for r in discoverer.runs):
            status = "blocked"
    if len(candidates) > 30:
        discoverer.truncated = True
        discoverer.gaps.append(f"Showing 30 of {len(candidates)} candidates; narrow the path or use file:line.")
    coverage = {"static_references": "partial" if rows else "not_checked", "dynamic_references": "unknown",
                "tests": "partial" if rows else "not_checked", "truncated": discoverer.truncated,
                "caller_depth": depth if investigate else 0}
    return envelope(status, target=chosen, scope=scope, candidates=candidates[:30] if not chosen else [],
                    evidence=rows, relationships=relationships, coverage=coverage,
                    gaps=list(dict.fromkeys(discoverer.gaps)), runs=discoverer.runs, **settings)


def doctor():
    tools = {name: bool(shutil.which(name)) for name in
             ("git", "rg", "ast-grep", "smart-read", "nvim", *sorted(set(SERVERS.values())))}
    tools["checkout_smart_read"] = SMART_READ.is_file()
    tools["lsp_helper"] = LSP.is_file() or INSTALLED_LSP.is_file()
    gaps = [f"Missing required discovery tool: {name}" for name in ("git", "rg") if not tools[name]]
    blocked = bool(gaps)
    if not tools["checkout_smart_read"] and tools["smart-read"]:
        result = run(["smart-read", "search", "--help"], HERE)
        tools["smart_read_ranges"] = result.code == 0 and b"--ranges-only" in result.stdout
    else:
        tools["smart_read_ranges"] = tools["checkout_smart_read"]
    if not tools["smart_read_ranges"]:
        gaps.append("Ranked model-free range discovery is unavailable.")
    return envelope("blocked" if blocked else "partial" if gaps else "ok", tools=tools, gaps=gaps), 3 if blocked else 0


def evidence_version(row, edges):
    def without_run_ids(value):
        if isinstance(value, dict):
            return {key: without_run_ids(item) for key, item in value.items() if key not in ("raw_ref", "snippet")}
        if isinstance(value, list):
            return [without_run_ids(item) for item in value]
        return value
    return digest(encode([without_run_ids(row), edges]))


def session_command(args, root, budget):
    requested = {key: getattr(args, key) for key in ("definition_scope", "reference_scope", "profile")
                 if getattr(args, key, None) is not None}
    if getattr(args, "path", None) is not None and requested.keys() & {"definition_scope", "reference_scope"}:
        raise EngineError("--path cannot be combined with --definition-scope or --reference-scope.")

    def capture():
        return evidence_state.snapshot(root, run)

    def stable(before):
        if before["fingerprint"] != capture()["fingerprint"]:
            raise EngineError("Worktree changed while gathering evidence; retry.", 3)

    def save_collection(state, result, snapshot, spec, route=None):
        evidence_state.store(state, result, snapshot, spec)
        if route:
            state.setdefault("route", route)
        result["session_id"] = state["id"]
        rows = result["evidence"]
        if getattr(args, "include", None):
            kinds = args.include.split(",")
            if set(kinds) - RANK.keys():
                raise EngineError("--include takes comma-separated evidence kinds.")
            rows = [row for row in rows if row["kind"] in kinds]
        edges = {}
        for edge in result["relationships"]:
            edges.setdefault(edge["source"], []).append(edge)
        versions = {row["id"]: evidence_version(row, edges.get(row["id"], [])) for row in rows}
        if isinstance(state["emitted"], list):
            state["emitted"] = dict.fromkeys(state["emitted"])
        if not getattr(args, "replay", False):
            rows = [row for row in rows if state["emitted"].get(row["id"]) != versions[row["id"]]]
        result["evidence"] = rows
        visible = {row["id"] for row in rows}
        result["relationships"] = [edge for edge in result["relationships"] if edge["source"] in visible]
        output = fit(budget, project(result, args.view))
        state["emitted"].update({row["id"]: versions[row["id"]] for row in output.get("evidence", [])})
        return output, 3 if result["status"] == "blocked" else 0

    if args.command == "investigate":
        before = capture()
        result = discover(root, args.target, args.path, True, args.caller_depth, route=requested, snapshot=before)
        stable(before)
        with evidence_state.session(root, initial=before) as state:
            return save_collection(state, result, before,
                                   [args.target, args.path, args.caller_depth if requested else args.caller_depth or 1],
                                   requested)
    write = (args.command in ("expand", "impact") or args.command == "verify" and not args.dry_run
             or args.command == "gate" and args.record is not None)
    with evidence_state.session(root, session_id=args.session, write=write) as state:
        before = capture()
        fresh = state["snapshot"] == before["fingerprint"]
        if args.command == "status":
            last = state["last"]
            summary = {key: last[key] for key in ("target", "scope", "gaps", "coverage")}
            if workflow := state.get("workflow"):
                summary["workflow"] = {"kind": workflow["pre-edit"]["assessment"]["kind"],
                                       "recorded": [stage for stage in evidence_workflow.STAGES if stage in workflow]}
            if "settings" in last:
                summary["settings"] = last["settings"]
            if args.view == "diagnostic":
                summary["stored_fingerprint"] = state["snapshot"]
                summary["current_fingerprint"] = before["fingerprint"]
                prefix = f"a{state['sequence']}-"
                summary["runs"] = [run for ref, run in state["runs"].items() if ref.startswith(prefix)]
            if not fresh:
                summary["gaps"] = ["Worktree changed; rerun expand before using stored evidence.", *summary["gaps"]]
            status = last["status"] if fresh else "stale"
            if state.get("impact"):
                previous = state["impact"]
                summary["impact"] = {**previous, "stale": previous["fingerprint"] != before["fingerprint"]}
                if not summary["impact"]["stale"]:
                    status = "impacted"
            if state.get("verification"):
                previous = state["verification"]
                try:
                    policy_text = read_source(scoped(root, previous["policy"]))
                except EngineError:
                    policy_text = None
                stale = previous.get("stale", False) or previous["fingerprint"] != before["fingerprint"] or (
                    policy_text is None or digest(policy_text) != previous["policy_hash"])
                summary["verification"] = {**previous, "stale": stale}
                status = "stale" if stale else previous["status"]
            result = envelope(status, session_id=state["id"], fresh=fresh, query=state["query"],
                              evidence_count=len(state["evidence"]), **summary)
            return fit(budget, project(result, args.view)), 0
        if args.command in ("impact", "verify"):
            return verification_command(args, root, state, before, capture, stable, budget)
        if args.command == "gate":
            return workflow_command(args, root, state, before, stable, budget)
        if args.command == "evidence":
            if not fresh:
                raise EngineError("Stored evidence is stale; refresh with expand.", 3)
            rows = state["evidence"]
            if args.id is None:
                if args.lines is not None:
                    raise EngineError("--lines requires an evidence ID.")
                refs = [{k: row[k] for k in ("id", "kind", "path", "start_line", "end_line")} for row in rows.values()]
                refs.sort(key=order)
                return fit(budget, envelope(session_id=state["id"], references=refs[args.offset:args.offset + 30],
                                            count=len(refs), offset=args.offset)), 0
            if args.id not in rows:
                raise EngineError("Evidence ID not found in the current session.")
            row = rows[args.id]
            source = Discovery(root)
            lines, _ = source.source(row["path"])
            snippet = "\n".join(lines[row["start_line"] - 1:row["end_line"]])
            if not lines or "sha256:" + digest(snippet) != row["content_hash"]:
                raise EngineError("Evidence source no longer matches the recorded range.", 3)
            if args.lines is not None:
                match = re.fullmatch(r"(\d{1,9}):(\d{1,9})", args.lines)
                if not match:
                    raise EngineError("--lines takes START:END, in source line numbers.")
                first, last = map(int, match.groups())
                if not row["start_line"] <= first <= last <= row["end_line"]:
                    raise EngineError("--lines must be within the recorded evidence range.")
                snippet = "\n".join(lines[first - 1:last])
                row = {**row, "start_line": first, "end_line": last, "source_evidence_hash": row["content_hash"],
                       "content_hash": "sha256:" + digest(snippet)}
            related = [edge for edge in state["relationships"].values() if args.id in (edge["source"], edge["target"])]
            result = envelope(session_id=state["id"], evidence=[{**row, "snippet": snippet}], relationships=related,
                              runs=[state["runs"][ref] for ref in sorted(evidence_state.run_refs(row))])
            return fit(budget, project(result, args.view)), 0
        old_target, old_path, old_depth = state["query"]
        route = {**state.get("route", {}), **requested}
        path = args.path if args.path is not None else old_path
        if args.path is not None:
            for key in ("definition_scope", "reference_scope"):
                route.pop(key, None)
        elif requested.keys() & {"definition_scope", "reference_scope"} and path is not None:
            route.setdefault("definition_scope", path)
            path = None
        depth = args.caller_depth if "profile" in requested or args.caller_depth is not None else old_depth
        spec = [args.target or old_target, path, depth]
        result = discover(root, spec[0], spec[1], True, spec[2], route=route, snapshot=before)
        stable(before)
        return save_collection(state, result, before, spec)


def impact_for(root, state, before, escalations, *, cache=False):
    key = [before["fingerprint"], sorted(set(escalations)), sys.version, os.environ.get("PATH"),
           shutil.which("rg")]
    cached = state.get("impact_analysis", {})
    if cached.get("key") == key:
        return cached["info"]
    info = evidence_verify.impact(root, state["baseline"], before, Discovery(root), run, key[1])
    if cache:
        state["impact_analysis"] = {"key": key, "info": info}
    return info


def verification_plan(root, state, before, info, policy_name, *, gated=False):
    policy = scoped(root, policy_name)
    scope = lambda name: scoped(root, name)
    config, definitions, policy_hash = evidence_verify.load_policy(policy, read_source, scope)
    checks, gaps = evidence_verify.select(root, info, config, definitions, is_test, scope)
    details = {"session_id": state["id"], "checks": checks, "policy": policy.relative_to(root).as_posix(),
               "policy_hash": policy_hash, "fingerprint": before["fingerprint"], "escalations": info["escalations"],
               "gaps": [*info["gaps"], *gaps]}
    runtime = evidence_verify.runtime(root, checks) if gated else None
    if gated:
        details["plan_id"] = digest(encode([details, runtime]))
    return details, gaps, runtime


def workflow_command(args, root, state, before, stable, budget):
    workflow = state.get("workflow", {})
    name = args.policy or workflow.get("policy", "engine.toml")
    if args.record is not None and args.stage != "pre-verify" and (args.policy or args.escalate):
        raise EngineError("--policy and --escalate are only valid when recording pre-verify.")
    if args.record is None and (args.policy or args.escalate):
        raise EngineError("Record pre-verify to change policy or escalation inputs.")
    escalations = sorted(set(workflow.get("escalations", [])) | set(args.escalate))
    if args.record is not None and args.stage == "pre-verify" and workflow.get("pre-edit"):
        if name != "engine.toml" and ("engine.toml" in state["baseline"]["files"] or (root / "engine.toml").exists()):
            raise EngineError("Gated sessions must use the repository's engine.toml when present.")
        workflow.update(policy=name, escalations=escalations)
    return evidence_workflow.gate(
        args, state, before, stable=stable, budget=budget, encode=encode,
        impact=lambda: impact_for(root, state, before, escalations, cache=args.record is not None),
        plan=lambda info: verification_plan(root, state, before, info, name, gated=True)[:2],
    )


def verification_command(args, root, state, before, capture, stable, budget):
    session_id = state["id"]
    fingerprint = before["fingerprint"]
    workflow = state.get("workflow", {})
    escalations = sorted(set(args.escalate) | set(workflow.get("escalations", [])))
    info = (impact_for(root, state, before, escalations, cache=args.command == "impact") if workflow else
            evidence_verify.impact(root, state["baseline"], before, Discovery(root), run, escalations))
    stable(before)
    changed = {"fingerprint": fingerprint, "change_count": len(info["changes"]), "escalations": info["escalations"]}
    if args.command == "impact":
        state["impact"] = changed
        return fit(budget, envelope("impacted", session_id=session_id, **info)), 0
    name = args.policy or workflow.get("policy", "engine.toml")
    details, gaps, runtime = verification_plan(root, state, before, info, name, gated=bool(workflow))
    checks, policy_hash = details["checks"], details["policy_hash"]
    required = [row for row in checks if row["required"]]
    if args.dry_run:
        blocked = bool(gaps or any(row["status"] != "planned" for row in required))
        return fit(budget, envelope("blocked" if blocked else "planned", **details)), 3 if blocked else 0
    if args.approve_policy != policy_hash:
        details["gaps"].append("No checks ran. Review the dry-run plan and pass --approve-policy with this policy hash.")
        return fit(budget, envelope("blocked", **details)), 3
    if workflow:
        gate_args = argparse.Namespace(stage="pre-verify", record=None, offset=0)
        gate, code = evidence_workflow.gate(gate_args, state, before, stable=stable, budget=budget, encode=encode,
                                           impact=lambda: info, plan=lambda _: (details, gaps))
        if code or gate["status"] != "ready" or name != workflow.get("policy", "engine.toml"):
            details["gaps"].append("Run gate pre-verify for the actual diff, policy and checks before executing verification.")
            return fit(budget, envelope("blocked", **details)), 3
    stable(before)
    policy = scoped(root, name)
    policy_text = read_source(policy)
    if policy_text is None or digest(policy_text) != policy_hash:
        raise EngineError("Verification policy changed after selection; rerun dry-run.", 3)
    evidence_verify.execute(checks, root, session_id, run)
    policy_text = read_source(policy)
    stale = (capture()["fingerprint"] != fingerprint or policy_text is None or digest(policy_text) != policy_hash
             or bool(workflow) and runtime != evidence_verify.runtime(root, checks))
    if stale:
        details["gaps"].append("Verification inputs changed during the run; results cannot verify current content.")
    failed = any(row["status"] == "failed" for row in required)
    blocked = stale or bool(gaps or any(row["status"] != "passed" for row in required))
    code, status = (1, "verification_failed") if failed else (3, "blocked") if blocked else (0, "verified")
    state["impact"] = changed
    state["verification"] = {"status": status, "fingerprint": fingerprint, "policy": details["policy"], "policy_hash": policy_hash,
                             **({"plan_id": details["plan_id"], "stale": stale} if workflow else {}),
                             "checks": [{k: row[k] for k in ("id", "status", "required", "exit_code", "raw_log", "gap",
                                                            "tests_run", "tests_skipped") if k in row}
                                        for row in checks]}
    return fit(budget, envelope(status, **details)), code


def cli():
    def view_option(sub):
        sub.add_argument("--view", choices=("compact", "full", "diagnostic"), default="full")

    def discovery_options(sub):
        sub.add_argument("--definition-scope")
        sub.add_argument("--reference-scope")
        sub.add_argument("--profile", choices=PROFILES)
        sub.add_argument("--caller-depth", type=int, choices=(1, 2, 3))

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--repo", default=argparse.SUPPRESS)
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
    common.add_argument("--max-output-bytes", type=int, default=argparse.SUPPRESS)
    parser = argparse.ArgumentParser(prog="engine", description=__doc__, parents=[common])
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", parents=[common])
    for command, flag in (("locate", "--query"), ("investigate", "--target")):
        sub = commands.add_parser(command, parents=[common])
        sub.add_argument(flag, dest="target", required=True)
        sub.add_argument("--path")
        view_option(sub)
        if command == "investigate":
            discovery_options(sub)
    expand = commands.add_parser("expand", parents=[common])
    view_option(expand)
    expand.add_argument("session")
    expand.add_argument("--target")
    expand.add_argument("--path")
    expand.add_argument("--include")
    discovery_options(expand)
    expand.add_argument("--replay", "--full", action="store_true")
    status = commands.add_parser("status", parents=[common])
    view_option(status)
    status.add_argument("session")
    evidence = commands.add_parser("evidence", parents=[common])
    view_option(evidence)
    evidence.add_argument("session")
    evidence.add_argument("id", nargs="?")
    evidence.add_argument("--offset", type=int, default=0)
    evidence.add_argument("--lines")
    gate = commands.add_parser("gate", parents=[common])
    gate.add_argument("session")
    gate.add_argument("stage", choices=evidence_workflow.STAGES)
    gate.add_argument("--record", metavar="JSON")
    gate.add_argument("--offset", type=int, default=0)
    gate.add_argument("--policy")
    gate.add_argument("--escalate", action="append", default=[], choices=sorted(evidence_verify.RISKS))
    for command in ("impact", "verify"):
        sub = commands.add_parser(command, parents=[common])
        sub.add_argument("--session", required=True)
        sub.add_argument("--escalate", action="append", default=[], choices=sorted(evidence_verify.RISKS))
        if command == "verify":
            sub.add_argument("--dry-run", action="store_true")
            sub.add_argument("--policy")
            sub.add_argument("--approve-policy")
    args = parser.parse_args()
    budget = getattr(args, "max_output_bytes", 12000)
    try:
        if budget < 1:
            raise EngineError("--max-output-bytes must be positive.")
        if getattr(args, "offset", 0) < 0:
            raise EngineError("--offset must be nonnegative.")
        if args.command == "doctor":
            result, code = doctor()
        else:
            root = worktree(getattr(args, "repo", "."))
            if args.command == "locate":
                result = fit(budget, project(discover(root, args.target, args.path, False), args.view))
                code = 3 if result["status"] == "blocked" else 0
            else:
                result, code = session_command(args, root, budget)
    except (EngineError, evidence_state.StateError) as exc:
        result, code = envelope("invalid" if exc.code == 2 else "blocked", gaps=[str(exc)]), exc.code
    except KeyboardInterrupt:
        result, code = envelope("interrupted", gaps=["Interrupted."]), 130
    report(result, getattr(args, "json", False) or getattr(args, "view", "full") != "full")
    return code


if __name__ == "__main__":
    raise SystemExit(cli())
