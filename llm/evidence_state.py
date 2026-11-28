"""Private local sessions and working-tree fingerprints."""

from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import time
import uuid


RETENTION_SECONDS = 14 * 24 * 60 * 60
SESSION_ID = re.compile(r"[0-9a-f]{32}")


class StateError(Exception):
    def __init__(self, message, code=3):
        super().__init__(message)
        self.code = code


def git(root, runner, *args):
    result = runner(["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args], root, limit=16 * 1024 * 1024)
    if result.problem or result.code != 0 or result.clipped:
        raise StateError(f"Git {args[0]} could not capture the working tree.")
    return os.fsdecode(result.stdout)


def file_hash(root, name):
    relative = Path(name)
    path = root / relative
    if relative.is_absolute() or any(part in (".git", "..") for part in relative.parts):
        raise StateError("Git returned an invalid source path.")
    try:
        if path.parent.resolve() != path.parent:
            return "outside"
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode):
            return "link:" + hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
        if not stat.S_ISREG(info.st_mode):
            return "unsupported"
        with open(path, "rb", opener=lambda p, flags: os.open(p, flags | os.O_NOFOLLOW | os.O_NONBLOCK)) as stream:
            opened = os.fstat(stream.fileno())
            if not stat.S_ISREG(opened.st_mode):
                raise StateError("A source path changed while fingerprinting; retry.")
            signature = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
            if signature(info) != signature(opened):
                raise StateError("A source path changed while fingerprinting; retry.")
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if signature(opened) != signature(os.fstat(stream.fileno())):
                raise StateError("A source path changed while fingerprinting; retry.")
            return f"{stat.S_IMODE(opened.st_mode):o}:{digest}"
    except FileNotFoundError:
        return "missing"
    except OSError:
        raise StateError(f"Cannot fingerprint {name}.") from None


def index_records(text):
    for record in text.split("\0"):
        if record:
            metadata, path = record.split("\t", 1)
            yield path, metadata


def status_records(text):
    records = iter(text.split("\0"))
    for record in records:
        if not record:
            break
        code, path = record[:2], record[3:]
        yield path, code, next(records) if "R" in code or "C" in code else None


def snapshot(root, runner):
    index = git(root, runner, "ls-files", "--stage", "-z")
    status = git(root, runner, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--renames",
                 "--ignore-submodules=all")
    head = runner(["git", "rev-parse", "--verify", "--quiet", "HEAD"], root, limit=1024)
    if head.code not in (0, 1) or head.problem or head.clipped:
        raise StateError("Cannot read the current Git HEAD.")
    names = {path for path, _ in index_records(index)} | {
        path for path, code, _ in status_records(status) if code == "??"
    }
    files = {name: file_hash(root, name) for name in sorted(names)}
    state = {"files": files, "index": index, "status": status, "head": os.fsdecode(head.stdout).strip()}
    return {**state, "fingerprint": hashlib.sha256(json.dumps(state, ensure_ascii=True).encode()).hexdigest()}


def private(path, directory):
    info = path.lstat()
    type_check = stat.S_ISDIR if directory else stat.S_ISREG
    if not type_check(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise StateError("Engine state must be private, owned by you, and not symlinked.")
    return info


def write_json(path, value):
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=True, separators=(",", ":"))
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


@contextmanager
def lock(directory, *, nonblocking=False):
    path = directory / "lock"
    fd = os.open(path, os.O_CREAT | os.O_NOFOLLOW | os.O_RDWR | os.O_NONBLOCK, 0o600)
    try:
        private(path, False)
        fcntl.flock(fd, fcntl.LOCK_EX | (fcntl.LOCK_NB if nonblocking else 0))
        yield
    finally:
        os.close(fd)


def prune(home):
    cutoff = time.time() - RETENTION_SECONDS
    for entry in home.iterdir():
        if not SESSION_ID.fullmatch(entry.name):
            continue
        try:
            if private(entry, True).st_mtime >= cutoff:
                continue
            with lock(entry, nonblocking=True):
                if (entry / "state.json").stat(follow_symlinks=False).st_mtime < cutoff:
                    shutil.rmtree(entry)
        except FileNotFoundError:
            # An interrupted creation has no state document.
            try:
                with lock(entry, nonblocking=True):
                    if not (entry / "state.json").exists():
                        shutil.rmtree(entry)
            except (OSError, StateError):
                pass
        except (OSError, StateError):
            continue


def state_home():
    return Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "engineering-evidence"


@contextmanager
def session(root, session_id=None, *, initial=None, write=True):
    home = state_home()
    if home.resolve().is_relative_to(root):
        raise StateError("Engine state must be outside the worktree.")
    creating = initial is not None
    if creating:
        session_id = uuid.uuid4().hex
    if not session_id or not SESSION_ID.fullmatch(session_id):
        raise StateError("Invalid evidence session ID.", 2)
    directory = home / session_id
    path = directory / "state.json"
    try:
        if creating:
            home.mkdir(parents=True, mode=0o700, exist_ok=True)
        elif not directory.exists():
            raise StateError("Evidence session not found (it may have expired).", 2)
        private(home, True)
        if creating:
            prune(home)
            directory.mkdir(mode=0o700)
        private(directory, True)
        with lock(directory):
            if creating:
                state = {"version": 1, "id": session_id, "root": str(root), "baseline": initial,
                         "snapshot": initial["fingerprint"], "evidence": {}, "emitted": {}, "runs": {},
                         "relationships": {}, "sequence": 0}
            else:
                private(path, False)
                state = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(state, dict) or state.get("version") != 1 or state.get("id") != session_id:
                    raise StateError("Unsupported or corrupt session state.")
                if state.get("root") != str(root):
                    raise StateError("Session belongs to another worktree; set --repo.", 2)
            yield state
            if write:
                write_json(path, state)
    except (OSError, ValueError) as exc:
        raise StateError(f"Cannot access evidence session state ({type(exc).__name__}).") from None


def store(state, result, snapshot, spec):
    if state["snapshot"] != snapshot["fingerprint"]:
        state["evidence"].clear()
        state["runs"].clear()
        state["relationships"].clear()
    state["sequence"] += 1
    prefix = f'a{state["sequence"]}-'
    for run in result["runs"]:
        run["id"] = prefix + run["id"]
        state["runs"][run["id"]] = run
    for row in result["evidence"]:
        items = [row, *row.get("provenance", []), *row.get("additional_matches", [])]
        for origin in row.get("provenance", []):
            items.extend(origin.get("additional_matches", []))
        for item in items:
            if item.get("raw_ref"):
                item["raw_ref"] = prefix + item["raw_ref"]
        state["evidence"][row["id"]] = {key: value for key, value in row.items() if key != "snippet"}
    for row in [result["target"], *result["candidates"]]:
        if row and row.get("raw_ref"):
            row["raw_ref"] = prefix + row["raw_ref"]
    for edge in result["relationships"]:
        state["relationships"][json.dumps(edge, separators=(",", ":"))] = edge
    current_runs = {run["id"] for run in result["runs"]}
    for row in state["evidence"].values():
        current_runs.update(run_refs(row))
    state["runs"] = {ref: state["runs"][ref] for ref in sorted(current_runs)}
    state.setdefault("query", spec)
    state["snapshot"] = snapshot["fingerprint"]
    state["last"] = {k: result[k] for k in ("status", "target", "scope", "coverage", "gaps", "relationships")}
    if "settings" in result:
        state["last"]["settings"] = result["settings"]


def run_refs(row):
    children = [*row.get("provenance", []), *row.get("additional_matches", [])]
    return ({row["raw_ref"]} if row.get("raw_ref") else set()).union(*(run_refs(child) for child in children))
