"""In-memory evidence checks on standard Codex exec JSONL exports."""

import json
from pathlib import PurePosixPath
import re
import shlex

from .hooks import fingerprint, normalize
from .scan import records

SOURCE = "codex-exec-export"
ITEMS = {"command_execution", "file_change", "mcp_tool_call", "dynamic_tool_call", "web_search"}
FILE = r"(?:\./)?(?:[\w.-]+/)*[\w.-]+\.[\w-]+"
GREP_LINE = re.compile(rf"({FILE})[:-](\d+)[:-](.*)")
HIT = re.compile(rf"\[\d+\] ({FILE}):\d+-\d+(?:\s.*)?")
HIT_LINE = re.compile(r"\s*(\d+)  (.*)")
RANGE = re.compile(r"(\d+)(?:,(\d+))?p(?:;\d+q)?")
COST_FIELDS = ("input_tokens", "cached_input_tokens", "output_tokens")


def command(item):
    raw = item.get("command")
    if not isinstance(raw, str) or len(raw) > 8192:
        return []
    try:
        words = shlex.split(raw)
        if len(words) == 3 and PurePosixPath(words[0]).name in {"bash", "sh", "zsh"} and words[1] in {"-c", "-lc"}:
            words = simple(words[2])
        else:
            words = simple(raw)
        if words:
            words[0] = PurePosixPath(words[0]).name
        return words
    except ValueError:
        return []


def simple(raw):
    parser = shlex.shlex(raw, posix=True, punctuation_chars=True)
    parser.whitespace_split = True
    parser.commenters = ""
    words = list(parser)
    return [] if "\n" in raw or any(re.fullmatch(r"[();<>|&]+", word) for word in words) else words


def scope(words):
    if not words:
        return None
    cmd, *args = words
    if cmd == "rg" and not any(arg.split("=", 1)[0] == "--pre" for arg in args):
        return "inventory" if "--files" in args else "search"
    if cmd == "smart-read" and args[:1] == ["search"]:
        return "smart"
    if cmd == "sed" and len(args) == 3 and args[0] == "-n" and RANGE.fullmatch(args[1]):
        return "range"
    if cmd in {"cat", "nl"} and full_files(words):
        return "full"
    if cmd == "git" and args and all(not a.startswith(("--output", "--ext-diff", "--textconv")) for a in args):
        if args[0] == "ls-files":
            return "inventory"
        if args[0] in {"status", "log", "rev-parse"} or args == ["branch", "--show-current"]:
            return "git"
        if args[0] == "diff":
            return "read"
    if (cmd == "which" or words[:2] == ["command", "-v"] or
            cmd in {"python", "python3"} and args == ["--version"]):
        return "read"
    return None


def full_files(words):
    args = words[1:]
    if args[:1] == (["-n"] if words[0] == "cat" else ["-ba"]):
        args = args[1:]
    return {str(PurePosixPath(arg)) for arg in args} if args and all(re.fullmatch(FILE, arg) for arg in args) else set()


def source_rows(kind, words, output):
    if kind == "full" and len(files := full_files(words)) == 1:
        path = next(iter(files))
        if words[0] == "cat" and words[1] != "-n":
            yield from ((path, index, line) for index, line in enumerate(output.splitlines(), 1))
        else:
            for line in output.splitlines():
                if match := re.fullmatch(r"\s*(\d+)\t(.*)", line):
                    yield path, int(match[1]), match[2]
    if kind == "range" and re.fullmatch(FILE, words[-1]):
        start, end = RANGE.fullmatch(words[2]).groups()
        lines = output.splitlines()
        if len(lines) <= int(end or start) - int(start) + 1:
            yield from ((words[-1], index, line) for index, line in enumerate(lines, int(start)))
    if (kind == "search" and {"-n", "--line-number"} & set(words) and
            not any(arg.split("=", 1)[0] in {"-o", "-I", "-N", "-r", "--only-matching", "--no-filename",
                                             "--no-line-number", "--replace"} for arg in words)):
        for line in output.splitlines():
            if match := GREP_LINE.fullmatch(line):
                path, number, content = match.groups()
                yield path, int(number), content
    if kind == "smart":
        path = None
        for line in output.splitlines():
            if match := HIT.fullmatch(line):
                path = match[1]
            elif path and (match := HIT_LINE.fullmatch(line)):
                yield path, int(match[1]), match[2]
            else:
                path = None


class Evidence:
    def __init__(self):
        self.reset()
        self.writes = set()

    def reset(self):
        self.lines, self.targeted, self.inventories, self.git = set(), set(), set(), set()

    def observe(self, phase, item):
        ident = item.get("id")
        words = command(item)
        kind = scope(words) if item.get("type") == "command_execution" else None
        if kind is None:
            self.reset()
            if phase == "item.started":
                self.writes.add(ident)
            else:
                self.writes.discard(ident)
        output = item.get("aggregated_output")
        if (phase != "item.completed" or self.writes or type(item.get("exit_code")) is not int or
                item["exit_code"] != 0 or not isinstance(output, str) or len(output) > 64 * 1024):
            return []
        signals = []
        rows = {(str(PurePosixPath(path)), number, fingerprint(text.strip()))
                for path, number, text in source_rows(kind, words, output) if text.strip()}
        common = rows & self.lines
        if kind == "range" and rows and rows == common:
            signals.append("repeated_source_range")
        if kind in {"search", "smart"} and len(common) >= 2 and 2 * len(common) >= len(rows):
            signals.append("overlapping_source_results")
        if kind == "full" and output and self.targeted & full_files(words):
            signals.append("full_read_after_targeted")
        self.lines.update(rows)
        if kind != "full":
            self.targeted.update(path for path, _, _ in rows)
        if kind == "inventory" and output.strip():
            listing = frozenset(fingerprint(line) for line in output.splitlines() if line)
            if any(listing <= previous or previous <= listing for previous in self.inventories):
                signals.append("overlapping_inventories")
            self.inventories.add(listing)
        if kind == "git":
            key = fingerprint(words[1] + "\n" + output.strip())
            if key in self.git:
                signals.append("repeated_git_probe")
            self.git.add(key)
        return signals


def trace_paths(paths):
    for source in paths:
        yield from sorted(source.glob("*.jsonl")) if source.is_dir() else [source]


def events(paths, labels, stats):
    sessions = set()
    for source in paths:
        for path in trace_paths([source]):
            session = None
            for record in records(path, ('"thread.started"', '"turn.started"', '"turn.completed"', '"item.')):
                kind = record.get("type")
                if kind == "thread.started":
                    session = record.get("thread_id")
                    if not isinstance(session, str) or not session or session in sessions:
                        break
                    items, evidence = set(), Evidence()
                    stats["transcripts"] += 1
                    sessions.add(session)
                if not session:
                    continue
                if kind == "turn.started":
                    evidence.reset()
                if kind == "turn.completed":
                    stats["completed_turns"] += 1
                    usage = record.get("usage")
                    if not isinstance(usage, dict):
                        continue
                    for key in COST_FIELDS:
                        if type(usage.get(key)) is int and usage[key] >= 0:
                            stats[key] += usage[key]
                            stats["usage_coverage"][key] += 1
                    continue
                item = record.get("item")
                if (kind not in {"item.started", "item.completed"} or not isinstance(item, dict) or
                        item.get("type") not in ITEMS or not isinstance(ident := item.get("id"), str) or ident in items):
                    continue
                signals = evidence.observe(kind, item)
                if kind == "item.started":
                    continue
                items.add(ident)
                stats["tool_calls"] += 1
                shell = item["type"] == "command_execution"
                stats["command_executions"] += shell
                payload = {"hook_event_name": "PostToolUse", "session_id": session, "tool_use_id": ident,
                           "tool_name": "Bash" if shell else item["type"],
                           "tool_response": {"exit_code": item.get("exit_code")}}
                event = normalize(json.dumps(payload).encode(), "codex", SOURCE, "local-scan")
                labels[event["repository_id"]] = SOURCE
                if event["event_type"] == "tool.completed":
                    event["local"] = {"retrieval_signals": signals}
                    if re.fullmatch(r"item_\d{1,10}", ident):
                        event["local"]["trace_item"] = ident
                    output = item.get("aggregated_output")
                    if isinstance(output, str):
                        event["tool"]["output_bytes"] = len(output.encode("utf-8", errors="replace"))
                yield event
