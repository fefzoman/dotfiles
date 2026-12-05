"""Resolve one private transcript reference without running a findings scan."""

from contextlib import ExitStack, contextmanager
import json
import os
import re
import stat

from . import scan
from .hooks import PROVIDERS, identifier, normalize, repository_id, span_event_id
from .install_hooks import decode_config

MAX_TRANSCRIPT_BYTES = 96 * 1024 * 1024
DIGEST = r"[0-9a-f]{64}"
UUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
FILENAMES = {"claude": re.compile(rf"({UUID})\.jsonl"),
             "codex": re.compile(rf"rollout-.+-({UUID})\.jsonl")}
RESULT_HOOKS = ("PostToolUse", "PostToolUseFailure")


class LocateError(ValueError):
    pass


def reference(value):
    if value.lstrip().startswith("{"):
        try:
            ref = decode_config(value)
        except (ValueError, RecursionError):
            raise LocateError("Malformed evidence reference.") from None
        if ref.get("installation_id") != scan.INSTALLATION or "trace_item" in ref:
            raise LocateError("Unsupported evidence source; locate requires a native transcript reference.")
        if ref.get("provider") in PROVIDERS and all(
                isinstance(ref.get(key), str) and re.fullmatch(DIGEST, ref[key])
                for key in ("session_id", "event_id", "repository_id")):
            return ref["provider"], ref["session_id"], ref["event_id"], ref["repository_id"]
    else:
        match = re.fullmatch(r"(claude|codex)/([0-9a-f]{1,64})/([0-9a-f]{1,64})", value)
        if match:
            return *match.groups(), None
    raise LocateError("Expected provider/session/event or a full transcript evidence JSON object.")


def discover(home, provider, session):
    path, examined = None, 0
    for _, candidate in scan.transcripts(home, only=provider):
        examined += 1
        if (match := FILENAMES[provider].fullmatch(candidate.name)) and identifier(match[1]).startswith(session):
            if path is not None:
                raise LocateError("Ambiguous session prefix or multiple transcript filenames; supply --transcript.")
            path = candidate
    if path is None:
        raise LocateError("No matching transcript filename; supply --transcript if the file is available.")
    return path, examined


class NativeRecords:
    def __init__(self, stream, event_prefix):
        self.stream = stream
        self.event_prefix = event_prefix
        self.bytes_read = 0
        self.line = 0
        self.offset = 0
        self.recognized = False
        self.sessions = set()
        self.hits = {}

    def lines(self):
        while raw := self.stream.readline(MAX_TRANSCRIPT_BYTES - self.bytes_read + 1):
            self.line += 1
            self.offset = self.bytes_read
            self.bytes_read += len(raw)
            if self.bytes_read > MAX_TRANSCRIPT_BYTES:
                raise LocateError("Transcript exceeds the locator read limit (96 MiB).")
            try:
                yield raw.decode("utf-8")
            except UnicodeError:
                self.malformed()

    def malformed(self):
        raise LocateError(f"Malformed transcript JSONL at line {self.line}.")

    def identify(self, session):
        self.recognized = True
        if session is not None:
            try:
                self.sessions.add(identifier(session))
            except ValueError:
                self.malformed()

    def note(self, ident, phase, record, name=None, *, index=None, status=None, output=None):
        try:
            span = identifier(ident)
        except ValueError:
            return False
        if not any(span_event_id(hook, span).startswith(self.event_prefix) for hook in RESULT_HOOKS):
            return False
        if index is None and record.get("type") != "response_item":
            self.malformed()
        at = record.get("timestamp")
        position = {"line": self.line, "byte_offset": self.offset,
                    "timestamp": at if scan.stamp(at) is not None else None}
        if index is not None:
            position["block_index"] = index
        else:
            position["kind"] = record["payload"]["type"]
        if phase == "call":
            position["tool"] = name if isinstance(name, str) and re.fullmatch(r"[\w.:-]{1,128}", name, re.ASCII) else None
        else:
            position["status"] = status if type(status) is bool else None
            position["has_text_measurement"] = isinstance(output, (str, list))
        self.hits.setdefault(ident, {"call": [], "result": []})[phase].append(position)
        return True


def file_state(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


@contextmanager
def read(path, provider, event):
    if path.suffix != ".jsonl":
        raise LocateError("Unsupported transcript format; expected a regular native JSONL file.")
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        raise LocateError("Transcript file is missing.") from None
    except OSError:
        raise LocateError("Cannot open transcript; check permissions and pass a regular, non-symlink file.") from None
    with ExitStack() as stack:
        stack.callback(os.close, fd)
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise LocateError("Unsupported transcript format; expected a regular native JSONL file.")
        if info.st_size > MAX_TRANSCRIPT_BYTES:
            raise LocateError("Transcript exceeds the locator read limit (96 MiB).")
        stream = stack.enter_context(os.fdopen(fd, "rb", closefd=False))
        native = NativeRecords(stream, event)
        try:
            parser = scan.codex if provider == "codex" else scan.claude
            calls = parser(path, {"tokens": None, "measured_replies": 0}, set(), None, None, None, native=native)
            yield native, calls
        finally:
            try:
                unchanged = file_state(info) == file_state(os.fstat(fd)) == file_state(path.lstat())
            except OSError:
                unchanged = False
            if not unchanged:
                raise LocateError("Transcript changed during lookup; retry when it is stable.") from None


def locate(value, path, home):
    provider, session, event, expected_repo = reference(value)
    automatic = path is None
    path, examined = discover(home, provider, session) if automatic else (path.expanduser(), 0)
    path = path.absolute()
    with read(path, provider, event) as (native, calls):
        return resolve(path, examined, provider, session, event, expected_repo, automatic, native, calls)


def resolve(path, examined, provider, session, event, expected_repo, automatic, native, calls):
    if not native.recognized:
        raise LocateError(f"Unsupported {provider} transcript format.")
    if not native.sessions:
        raise LocateError("Native session metadata is unavailable; cannot verify the reference.")
    if len(native.sessions) != 1:
        raise LocateError("Ambiguous transcript: multiple native session identities.")
    native_session = next(iter(native.sessions))
    if not native_session.startswith(session):
        raise LocateError("Native session identity does not match the reference.")
    if automatic and identifier(FILENAMES[provider].fullmatch(path.name)[1]) != native_session:
        raise LocateError("Native session identity does not match the transcript filename.")

    candidates = []
    for ident, positions in native.hits.items():
        results = positions["result"]
        hooks = {"PostToolUseFailure" if row["status"] is True else "PostToolUse" for row in results}
        if any(span_event_id(hook, identifier(ident)).startswith(event) for hook in hooks or RESULT_HOOKS):
            candidates.append(ident)
    if len(candidates) > 1:
        raise LocateError("Ambiguous event prefix; use the full evidence identity.")
    if not candidates:
        raise LocateError("Evidence event was not found in the current transcript.")
    ident = candidates[0]
    starts, results = (native.hits[ident][key] for key in ("call", "result"))
    if len(starts) > 1 or len(results) > 1:
        raise LocateError("Ambiguous evidence: duplicate native call or result records.")
    if not starts or not results or starts[0]["line"] >= results[0]["line"]:
        raise LocateError("Evidence is missing an ordered native call/result pair.")
    if provider == "codex" and starts[0]["kind"] + "_output" != results[0]["kind"]:
        raise LocateError("Malformed transcript: native call and result record types do not match.")

    call = next(row for row in calls if row["id"] == ident and "end" in row)
    if not call["session"]:
        raise LocateError("Native call session metadata is unavailable.")
    attribution = scan.repository(call["cwd"])
    repo = repository_id(attribution)
    if expected_repo and attribution != "path:unknown" and expected_repo != repo:
        raise LocateError("Current repository attribution does not match the evidence identity.")
    _, payload = scan.payloads(call)
    normalized = normalize(json.dumps(payload).encode(), provider, "sha256:" + repo, scan.INSTALLATION)
    if (normalized["event_type"] == "collector.gap" or normalized["session_id"] != native_session
            or not normalized["event_id"].startswith(event)):
        raise LocateError("Unsupported or malformed native tool record; cannot verify the event identity.")

    start, result = starts[0], results[0]
    tool = {"name": start.pop("tool"), "family": scan.local(call, False)["family"]}
    status, measurable = result.pop("status"), result.pop("has_text_measurement")
    outcome = ("failure" if status else "success") if status is not None else normalized["tool"]["outcome"]
    return {
        "provider": provider, "transcript": str(path), "session_id": call["session"],
        "event_id": normalized["event_id"], "repository_id": repo if attribution != "path:unknown" else None,
        "repository_verified": expected_repo == repo if expected_repo and attribution != "path:unknown" else None,
        "call": start, "result": result, "tool": tool,
        "result_length": {"value": call["output_bytes"], "unit": scan.OUTPUT_UNIT} if measurable else None,
        "terminal": {"outcome": outcome, "exit_code": normalized["tool"].get("exit_code")},
        "lookup": {"filenames_examined": examined, "transcript_files_read": 1, "transcript_bytes_read": native.bytes_read},
        "scope": "Current retained record, not an immutable historical snapshot.",
    }
