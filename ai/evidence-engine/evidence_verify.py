"""Task-relative Git impact and explicitly approved verification policies."""

import ast
from collections import defaultdict
from fnmatch import fnmatchcase
import hashlib
import os
from pathlib import Path
import re
import shutil
import tomllib
import uuid

from evidence_state import StateError, index_records, state_home, status_records


RISKS = {"shared_contract", "unknown_impact"}
EXPLICIT_ESCALATION = "Explicit escalation requested."
PLACEHOLDERS = {"{changed_paths}", "{changed_python_files}", "{related_test_paths}"}
POLICY_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}")
EXEC_ENV = ("PATH", "HOME", "USER", "LOGNAME", "TMPDIR", "LANG", "LC_ALL", "LC_CTYPE", "TERM", "TZ")
HUNK = re.compile(rb"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", re.M)
DEFINITIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def index_map(text):
    entries = defaultdict(list)
    for path, metadata in index_records(text):
        entries[path].append(metadata)
    return entries


def status_map(text):
    entries = defaultdict(list)
    for path, code, old in status_records(text):
        entries[path].append((code, old))
    return entries


def changes(baseline, current):
    old, new = baseline["files"], current["files"]
    old_index, index = index_map(baseline["index"]), index_map(current["index"])
    dirty, observed = status_map(baseline["status"]), status_map(current["status"])
    paths = {path for path in old.keys() | new.keys() | old_index.keys() | index.keys() | dirty.keys() | observed.keys()
             if old.get(path) != new.get(path) or old_index.get(path) != index.get(path)
             or dirty.get(path) != observed.get(path)}
    deleted = {p for p in paths if new.get(p, "missing") == "missing" and old.get(p, "missing") != "missing"}
    added = {p for p in paths if old.get(p, "missing") == "missing" and new.get(p, "missing") != "missing"}
    renames = {path: origin for path in paths for code, origin in observed.get(path, []) if "R" in code and origin}
    for path in sorted(added - renames.keys()):
        matches = [p for p in deleted if old[p] == new[path] and p not in renames.values()]
        if len(matches) == 1 and sum(new[p] == new[path] for p in added) == 1:
            renames[path] = matches[0]
    rows = []
    for path in sorted(paths - set(renames.values())):
        original = renames.get(path)
        states = [code for code, _ in observed.get(path, [])]
        overlap = path in dirty or original in dirty
        kind = ("renamed" if original else "deleted" if path in deleted else
                "untracked" if "??" in states and path not in index else "added" if path in added else "modified")
        rows.append({"path": path, "kind": kind, "git_status": states,
                     "staged": index.get(path) != old_index.get(path) or bool(original and old_index.get(original) != index.get(original)),
                     "unstaged": any(code == "??" or code[1] != " " for code in states),
                     "attribution": "overlap" if overlap else "task_relative",
                     **({"from_path": original} if original else {})})
    return rows, sorted(set(dirty) - paths)


def signatures(tree):
    rows = []
    for node in ast.walk(tree):
        if isinstance(node, DEFINITIONS):
            parts = ([node.args, node.returns] if isinstance(node, DEFINITIONS[:2])
                     else [*node.bases, *node.keywords])
            rows.append((type(node).__name__, node.name, tuple(ast.dump(part) if part is not None else ""
                         for part in [*parts, *node.decorator_list, *getattr(node, "type_params", [])])))
    return sorted(rows)


def impact(root, baseline, current, discovery, run, forced):
    changed, preexisting = changes(baseline, current)
    reasons = {key: [EXPLICIT_ESCALATION] for key in forced}
    gaps, related, symbols = [], set(), set()

    def flag(kind, reason):
        reasons.setdefault(kind, []).append(reason)

    for row in changed:
        name = row["path"]
        path = Path(name)
        suffix = path.suffix.lower()
        if row["attribution"] == "overlap":
            flag("unknown_impact", f"{name}: task and pre-existing edits overlap.")
        if row["kind"] in ("renamed", "deleted") or suffix in (".toml", ".json", ".yaml", ".yml", ".lock") or any(
            part in path.name.lower() for part in ("schema", "requirements", "lockfile")
        ):
            flag("shared_contract", f"{name}: a path, configuration, dependency or schema contract may have changed.")
        if current["files"].get(name) in ("unsupported", "outside"):
            flag("unknown_impact", f"{name}: outside regular-file fingerprint coverage.")
        if not suffix in (".py", ".pyi") or row["kind"] in ("deleted", "renamed") or row["attribution"] == "overlap":
            if suffix not in (".md", ".txt") and suffix not in (".toml", ".json", ".yaml", ".yml", ".lock"):
                flag("unknown_impact", f"{name}: no trustworthy symbol-level mapping.")
            continue
        lines, tree = discovery.source(name)
        if tree is None:
            flag("unknown_impact", f"{name}: current Python source is unavailable or does not parse.")
            continue
        head = baseline.get("head", "")
        if name not in baseline["files"] or baseline["files"][name] == "missing":
            before_tree = ast.parse("")
            hunks = [(1, len(lines))] if lines else []
        elif head:
            old = run(["git", "show", f"{head}:{name}"], root)
            diff = run(["git", "--literal-pathspecs", "diff", "--no-ext-diff", "--no-textconv",
                        "--no-renames", "--unified=0", head, "--", name], root)
            if old.problem or old.code or old.clipped or diff.problem or diff.code or diff.clipped:
                flag("unknown_impact", f"{name}: baseline source or diff unavailable.")
                continue
            try:
                before_tree = ast.parse(old.stdout.decode("utf-8"))
            except (SyntaxError, UnicodeError, RecursionError):
                flag("unknown_impact", f"{name}: baseline Python source could not be parsed.")
                continue
            hunks = [(int(line), int(count) if count else 1) for line, count in HUNK.findall(diff.stdout)]
        else:
            flag("unknown_impact", f"{name}: no committed comparison point.")
            continue
        nodes = [node for node in ast.walk(tree) if isinstance(node, DEFINITIONS)]
        row["hunks"] = [{"line": first, "count": count} for first, count in hunks]
        touched = {node.name for node in nodes for first, count in hunks
                   if node.lineno <= max(1, first + count - 1) and node.end_lineno >= max(1, first)}
        row["symbols"] = sorted(touched)
        symbols.update(touched)
        if signatures(before_tree) != signatures(tree):
            flag("shared_contract", f"{name}: Python declarations, signatures or decorators changed.")
        if not hunks or any(not any(node.lineno <= max(1, first) and node.end_lineno >= max(1, first + count - 1)
                                   for node in nodes) for first, count in hunks):
            flag("unknown_impact", f"{name}: an edit is outside resolved definitions or only in the index.")
        if any(re.search(r"\b(threading|asyncio|multiprocessing|concurrent\.futures|Lock|Semaphore)\b", line)
               for first, count in hunks for line in lines[max(0, first - 1):first + count - 1]):
            flag("shared_contract", f"{name}: an edited line mentions a concurrency primitive.")
    for symbol in sorted(symbols)[:10]:
        hits, _ = discovery.matches(symbol, ".", ("*.py", "*.pyi", "*.toml", "*.json", "*.yaml", "*.yml", "*.sh", "*.bash"))
        related.update((path, line, symbol) for path, line in hits)
    if len(symbols) > 10 or len(related) > 30 or discovery.gaps:
        flag("unknown_impact", "Reference reporting was limited or failed; review broader coverage.")
    if baseline.get("head") != current["head"]:
        flag("unknown_impact", "Git HEAD changed during the task.")
    if any(value in ("unsupported", "outside") for value in current["files"].values()):
        flag("unknown_impact", "The worktree includes paths not covered by regular-file fingerprints.")
    if not changed:
        gaps.append("No task-relative changes detected.")
    return {"changes": changed, "preexisting_unchanged": preexisting, "escalations": reasons, "gaps": gaps + discovery.gaps,
            "references": [{"path": p, "line": line, "symbol": s, "method": "rg"} for p, line, s in sorted(related)[:30]],
            "reference_coverage": "lexical_only; dynamic and indirect effects require review"}


def configuration_error(message):
    raise StateError("Invalid verification policy: " + message, 2)


def strings(value):
    return isinstance(value, list) and all(isinstance(item, str) and item and "\0" not in item for item in value)


def load_policy(path, read, scope):
    if not path.is_file():
        raise StateError("No verification policy. Provide a reviewed TOML file with --policy.")
    text = read(path)
    if text is None:
        configuration_error("policy must be readable UTF-8.")
    try:
        data = tomllib.loads(text)
    except (tomllib.TOMLDecodeError, RecursionError):
        configuration_error("invalid TOML.")
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1 or set(data) - {
        "schema_version", "rules", "checks", "mandatory", "escalation"
    }:
        configuration_error("unsupported version or fields.")
    checks, rules, escalation = (data.get("checks", []), data.get("rules", []), data.get("escalation", {}))
    if not isinstance(checks, list) or not isinstance(rules, list) or not isinstance(escalation, dict):
        configuration_error("checks/rules must be arrays and escalation a table.")
    by_id = {}
    for check in checks:
        if not isinstance(check, dict) or set(check) - {"id", "argv", "required", "timeout_seconds", "cwd"}:
            configuration_error("invalid check fields.")
        key, argv, timeout = check.get("id"), check.get("argv"), check.get("timeout_seconds", 120)
        cwd = check.get("cwd", ".")
        if (not isinstance(key, str) or not POLICY_ID.fullmatch(key) or key in by_id
                or not strings(argv) or not argv or argv[0] in PLACEHOLDERS
                or type(check.get("required")) is not bool or type(timeout) is not int or not 1 <= timeout <= 1800
                or not isinstance(cwd, str) or not cwd or "\0" in cwd or not scope(cwd).is_dir()):
            configuration_error("invalid or duplicate check ID, argv, cwd, required flag or timeout.")
        if any(re.fullmatch(r"\{\w+\}", arg) and arg not in PLACEHOLDERS for arg in argv):
            configuration_error(f"{key}: unknown argv placeholder.")
        by_id[key] = {**check, "timeout_seconds": timeout, "cwd": cwd}
    mandatory = data.get("mandatory", [])
    rule_ids = set()
    for rule in rules:
        if (not isinstance(rule, dict) or set(rule) != {"id", "paths", "checks"}
                or not isinstance(rule["id"], str) or not POLICY_ID.fullmatch(rule["id"]) or rule["id"] in rule_ids
                or not strings(rule["paths"]) or not rule["paths"] or not strings(rule["checks"]) or not rule["checks"]):
            configuration_error("invalid or duplicate rule.")
        rule_ids.add(rule["id"])
    referenced = [mandatory, *escalation.values(), *(rule["checks"] for rule in rules)]
    if escalation.keys() - RISKS or any(not strings(names) or set(names) - by_id.keys() for names in referenced):
        configuration_error("unknown check or escalation identifier.")
    if any(not by_id[key]["required"] for key in mandatory):
        configuration_error("mandatory checks must be required.")
    return data, by_id, hashlib.sha256(text.encode()).hexdigest()


def select(root, info, config, by_id, test_path, scope):
    paths = sorted({row[key] for row in info["changes"] for key in ("path", "from_path") if key in row})
    gaps = []
    applicable = defaultdict(list)
    for key in config.get("mandatory", []):
        applicable[key].append("mandatory")
    risks = set(info["escalations"])
    for path in paths:
        rules = [rule for rule in config.get("rules", []) if any(fnmatchcase(path, glob) for glob in rule["paths"])]
        if not rules:
            risks.add("unknown_impact")
        for rule in rules:
            for key in rule["checks"]:
                applicable[key].append(f"{rule['id']}: {path}")
    for risk in sorted(risks):
        keys = config.get("escalation", {}).get(risk, [])
        if not any(by_id[key]["required"] for key in keys):
            gaps.append(f"No required check covers escalation: {risk}.")
        for key in keys:
            applicable[key].append(f"escalation: {risk}")
    def files(names):
        found = []
        for name in sorted(set(names)):
            path = root / name
            if path.is_relative_to(root) and path == path.resolve() and path.is_file():
                found.append("./" + path.relative_to(root).as_posix())
        return found
    placeholders = {"{changed_paths}": files(paths), "{changed_python_files}": files(
        p for p in paths if p.endswith((".py", ".pyi"))), "{related_test_paths}": files(
        [row["path"] for row in info["references"] if test_path(row["path"])] + [p for p in paths if test_path(p)])}
    checks = []
    for key, check in by_id.items():
        if key not in applicable:
            continue
        empty = [arg for arg in check["argv"] if arg in placeholders and not placeholders[arg]]
        argv = [value for arg in check["argv"] for value in placeholders.get(arg, [arg])]
        if check["cwd"] != "." and any(arg in placeholders for arg in check["argv"]):
            configuration_error(f"{key}: path placeholders require worktree-root cwd.")
        available = executable(scope(check["cwd"]), argv[0]) is not None
        disposition = "skipped" if empty else "planned" if available else "unavailable"
        checks.append({**check, "argv": argv, "reasons": sorted(set(applicable[key])), "status": disposition,
                       **({"gap": "Empty selection: " + ", ".join(empty)} if empty else
                          {"gap": "Check executable is unavailable."} if not available else {})})
    if not any(check["required"] for check in checks):
        gaps.append("No applicable required checks selected.")
    if not paths:
        gaps.append("No task-relative changes to verify.")
    return checks, gaps


def executable(cwd, command):
    if os.sep in command:
        return shutil.which(str(cwd / command))
    path = os.pathsep.join(str(cwd / entry) for entry in os.get_exec_path())
    return shutil.which(command, path=path)


def execution_env():
    return {**{key: os.environ[key] for key in EXEC_ENV if key in os.environ}, "PYTHONDONTWRITEBYTECODE": "1"}


def runtime(root, checks):
    commands = []
    for check in checks:
        command = executable(root / check["cwd"], check["argv"][0])
        try:
            info = os.stat(command) if command else None
        except OSError:
            info = None
        commands.append([os.path.realpath(command), info.st_dev, info.st_ino, info.st_size,
                         info.st_mtime_ns, info.st_ctime_ns] if info else None)
    return execution_env(), commands


def test_counts(argv, output):
    pytest = Path(argv[0]).name in ("pytest", "py.test") or argv[1:3] == ["-m", "pytest"]
    if pytest:
        clean = re.sub(rb"\x1b\[[0-9;]*m", b"", output)
        summaries = re.findall(rb"(?m)^\s*=* *(\d[^\n]*?) in [\d.]+s(?:[ =()]|$)", clean)
        counts = dict((kind, int(count)) for count, kind in re.findall(
            rb"(\d+) (passed|failed|skipped|xfailed|xpassed)\b", summaries[-1])) if summaries else {}
        if counts:
            run = sum(counts.values())
            return run, counts.get(b"skipped", 0), counts.get(b"passed", 0) > 0
        return None, None, False
    summary = re.search(rb"(?m)^Ran (\d+) tests? in ", output)
    skipped = re.search(rb"(?m)^OK \(skipped=(\d+)\)", output)
    return (int(summary[1]) if summary else None, int(skipped[1]) if skipped else None,
            int(summary[1]) > (int(skipped[1]) if skipped else 0) if summary else argv[1:3] != ["-m", "unittest"])


def execute(checks, root, session_id, run):
    env = execution_env()
    directory = state_home() / session_id
    attempt = uuid.uuid4().hex[:12]
    for check in checks:
        if check["status"] != "planned":
            continue
        result = run(check["argv"], root / check["cwd"], timeout=check["timeout_seconds"], limit=128 * 1024, env=env)
        check.update(exit_code=result.code, log_truncated=result.clipped)
        total, skipped, exercised = test_counts(check["argv"], result.stderr + b"\n" + result.stdout)
        if total is not None:
            check["tests_run"] = total
        if skipped is not None:
            check["tests_skipped"] = skipped
        if result.problem:
            check.update(status="timeout" if result.problem.startswith("timed out") else "unavailable", gap=result.problem)
        elif result.code in (0, 5) and not exercised:
            check.update(status="skipped", gap="No tests collected." if total == 0 or result.code == 5 else
                         "No passing tests established by the retained test summary.")
        else:
            check["status"] = "passed" if result.code == 0 else "failed"
        log = directory / f"verify-{attempt}-{check['id']}.log"
        with os.fdopen(os.open(log, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), "wb") as stream:
            stream.write(b"=== stdout ===\n" + result.stdout + b"\n=== stderr ===\n" + result.stderr)
        check["raw_log"] = str(log)
        if check["status"] == "failed":
            check["diagnostic"] = (result.stderr or result.stdout)[-600:].decode(errors="replace")
