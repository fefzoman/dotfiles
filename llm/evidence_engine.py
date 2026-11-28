"""Gather and verify engineering evidence in a local Git worktree."""

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path


HERE = Path(__file__).resolve().parent
LSP = HERE / "skills/navigation-retrieval/scripts/lsp.lua"
SERVERS = {".py": "basedpyright-langserver", ".pyi": "basedpyright-langserver",
           ".sh": "bash-language-server", ".bash": "bash-language-server",
           ".c": "clangd", ".h": "clangd", ".cpp": "clangd", ".cc": "clangd",
           ".hpp": "clangd", ".sql": "sqllens-language-server"}
SOURCE_LIMIT = 1024 * 1024
SYMBOLS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
CONFIG_SUFFIXES = (".toml", ".json", ".yaml", ".yml", ".ini")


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


def run(argv, cwd, *, timeout=25, limit=2 * SOURCE_LIMIT):
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        try:
            with subprocess.Popen(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                  start_new_session=True) as process:
                try:
                    process.wait(timeout)
                    problem = ""
                except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    process.wait()
                    if isinstance(exc, KeyboardInterrupt):
                        raise
                    problem = f"timed out after {timeout}s"
        except OSError as exc:
            return Run(None, problem=f"unavailable: {exc.strerror}")
        stdout.seek(0)
        stderr.seek(0)
        out, err = stdout.read(limit + 1), stderr.read(limit + 1)
        return Run(process.returncode, out[:limit], err[:limit], problem, max(len(out), len(err)) > limit)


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


def report(budget, result, machine):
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
            result.setdefault("coverage", {})["truncated"] = True
            result["omitted_evidence"] = omitted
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
    def __init__(self, root):
        self.root = root
        self.runs = []
        self.gaps = []
        self.files = {}
        self.truncated = False

    def tool(self, argv, name, normal=(0,), **kwargs):
        result = run(argv, self.root, **kwargs)
        record = {"id": f"run-{len(self.runs) + 1}", "tool": name, "exit_code": result.code}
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
        if name not in self.files:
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
                    hits.add((data["path"]["text"].removeprefix("./"), data["line_number"]))
            except (ValueError, KeyError):
                self.gaps.append("rg: match omitted (incomplete JSON or non-UTF-8 path).")
                self.truncated = True
        return sorted(hits), ref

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
        local = HERE / "smart-read/smart_read.py"
        command = [os.sys.executable, str(local)] if local.is_file() else ["smart-read"]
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
        helper = LSP if LSP.is_file() else Path.home() / ".codex/skills/navigation-retrieval/scripts/lsp.lua"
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
                    locations[key] = ref
                except (EngineError, ValueError):
                    self.gaps.append("Language server returned a location outside supported worktree scope.")
        return locations, ref

    def collect(self, target, scope):
        name, first, last, symbol = (target[key] for key in ("path", "start_line", "end_line", "symbol"))
        rows = []
        self.add(rows, "definition" if symbol else "reference", name, first, last, target["method"], target["raw_ref"])
        if not symbol:
            self.gaps.append("No exact symbol resolved; this range does not establish callers or tests.")
            return rows
        ref_scope = scope if (self.root / scope).is_dir() else "."
        locations, _ = self.lsp(target)
        lexical, ref = self.matches(symbol, ref_scope)
        config, config_ref = self.matches(Path(name).name, ref_scope, ["*" + suffix for suffix in CONFIG_SUFFIXES])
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
            if is_test(path):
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
        rank = {"definition": 0, "caller": 1, "test": 2, "config": 3, "dependency": 4, "reference": 5}
        return sorted(rows, key=lambda row: (rank[row["kind"]], row["path"], row["start_line"]))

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


def discover(root, target, path, investigate):
    if not target.strip() or len(target) > 1024 or any(ord(c) < 32 for c in target):
        raise EngineError("Target must be non-empty single-line text (up to 1024 characters).")
    scope = scoped(root, path or ".")
    if not scope.is_dir() and not scope.is_file():
        raise EngineError("--path must be an existing directory or regular file.")
    scope = scope.relative_to(root).as_posix()
    match = re.fullmatch(r"(.+):(\d+)", target)
    discoverer = Discovery(root)
    candidates = discoverer.locate(match[1] if match else target, scope, int(match[2]) if match else None)
    exact = [item for item in candidates if item["symbol"] or item["method"] == "file"]
    rows = []
    if len(exact) > 1:
        status, chosen = "needs_disambiguation", None
    elif exact:
        status, chosen = "located", exact[0]
    else:
        status, chosen = ("needs_disambiguation" if candidates else "not_found"), None
    if investigate and chosen:
        rows = discoverer.collect(chosen, scope)
        status = "partial"
        discoverer.gaps.append("Dynamic dispatch and indirect tests are not established; review scoped results.")
    if not candidates:
        discoverer.gaps.append("No candidate in the searched scope; absence is not established.")
        if any(r["tool"] == "rg" and r["exit_code"] not in (0, 1) for r in discoverer.runs):
            status = "blocked"
    if len(candidates) > 30:
        discoverer.truncated = True
        discoverer.gaps.append(f"Showing 30 of {len(candidates)} candidates; narrow the path or use file:line.")
    coverage = {"static_references": "partial" if rows else "not_checked", "dynamic_references": "unknown",
                "tests": "partial" if rows else "not_checked", "truncated": discoverer.truncated}
    relationships = [{"source": row["id"], "target": rows[0]["id"], "kind": row["kind"], "method": row["method"]}
                     for row in rows[1:] if row["kind"] in ("caller", "test") or "lsp" in row["method"]]
    return envelope(status, target=chosen, scope=scope, candidates=candidates[:30] if not chosen else [],
                    evidence=rows, relationships=relationships, coverage=coverage,
                    gaps=list(dict.fromkeys(discoverer.gaps)), runs=discoverer.runs)


def doctor():
    tools = {name: bool(shutil.which(name)) for name in
             ("git", "rg", "ast-grep", "smart-read", "nvim", *sorted(set(SERVERS.values())))}
    tools["checkout_smart_read"] = (HERE / "smart-read/smart_read.py").is_file()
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


def cli():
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
    args = parser.parse_args()
    budget = getattr(args, "max_output_bytes", 12000)
    try:
        if budget < 1:
            raise EngineError("--max-output-bytes must be positive.")
        if args.command == "doctor":
            result, code = doctor()
        else:
            root = worktree(getattr(args, "repo", "."))
            result = discover(root, args.target, args.path, args.command == "investigate")
            code = 3 if result["status"] == "blocked" else 0
    except EngineError as exc:
        result, code = envelope("invalid" if exc.code == 2 else "blocked", gaps=[str(exc)]), exc.code
    except KeyboardInterrupt:
        result, code = envelope("interrupted", gaps=["Interrupted."]), 130
    report(budget, result, getattr(args, "json", False))
    return code


if __name__ == "__main__":
    raise SystemExit(cli())
