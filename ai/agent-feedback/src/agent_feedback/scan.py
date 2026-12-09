"""Backfill tool metadata and cost from local Claude/Codex transcripts in memory; nothing is stored."""

from collections import Counter, defaultdict
from contextlib import nullcontext
from datetime import datetime
import json
from pathlib import Path
import re
import shlex
import subprocess

from .hooks import identifier, normalize, repository_id
from .repository import identity, root

INSTALLATION = "local-scan"
OUTPUT_UNIT = "Unicode code points"
MARKERS = ('"tool_use"', '"tool_result"', '"usage"', '"promptId"', '"session_meta"', '"turn_context"',
           '"task_started"', '"token_count"', '"function_call', '"custom_tool_call')
# Harness-written result headers, not model prose.
EXIT_HEADER = re.compile(r"^(?:Process exited with code|Exit code:) (-?\d+)$", re.M)
TEXT_LIMIT = 64 * 1024
CLAUDE_USAGE = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
IDLE_SECONDS = 300
WRAPPERS = {"sudo", "env", "time", "command", "exec"}
FAMILIES = {
    "read": {"cat", "sed", "head", "tail", "rg", "grep", "find", "fd", "ls", "nl", "wc", "awk", "tree", "less", "jq"},
    "remote": {"aws", "gcloud", "gsutil", "bq", "az", "kubectl", "docker", "terraform", "curl", "ssh", "psql",
               "mysql", "gh", "airflow"},
    "wait": {"until", "while", "sleep", "watch"},
    "run": {"python", "python3", "uv", "pytest", "npm", "npx", "node", "make", "dbt", "ruff", "go", "cargo",
            "bash", "sh", "zsh"},
}
ERRORS = (("permission", r"permission denied|operation not permitted"), ("missing_file", r"no such file or directory"),
          ("timeout", r"timed out|timeout"), ("usage", r"usage:|unrecognized argument|invalid option|unknown option"),
          ("test_failure", r"\bFAILED\b|AssertionError|\b\d+ failed\b"))


def transcripts(home, only=None):
    for provider, pattern in (("claude", ".claude*/projects/**/*.jsonl"), ("codex", ".codex*/sessions/**/*.jsonl"),
                              ("codex", ".codex*/archived_sessions/**/*.jsonl")):
        if only is None or only == provider:
            paths = Path(home).glob(pattern)
            for path in sorted(paths) if only is None else paths:
                yield provider, path


def records(path, markers=MARKERS, counts=None, claude_sessions=None, native=None):
    """With no marker filter, retain malformed lines as empty evidence barriers."""
    if markers is None or native is not None:
        from .install_hooks import decode_config
    source = nullcontext(native.lines()) if native is not None else open(path, encoding="utf-8", errors="replace")
    with source as stream:
        for line in stream:
            selected = native is not None or markers is None or any(marker in line for marker in markers)
            if not selected and (claude_sessions is None or '"sessionId"' not in line):
                if counts is not None:
                    counts["uninspected_lines"] += 1
                continue
            try:
                record = decode_config(line) if markers is None or native is not None else json.loads(line)
            except (ValueError, RecursionError):
                record = None
            if isinstance(record, dict):
                if claude_sessions is not None:
                    observe_session(claude_sessions, "claude", record.get("sessionId"))
                if selected:
                    yield record
                else:
                    counts["identity_only_records"] += 1
            else:
                if native is not None:
                    native.malformed()
                if counts is not None:
                    counts["invalid_records"] += 1
                if markers is None:
                    yield {}


def stamp(value):
    try:
        return datetime.fromisoformat(value).timestamp()
    except (TypeError, ValueError):
        return None


def text_size(content):
    if isinstance(content, str):
        return len(content)
    blocks = content if isinstance(content, list) else ()
    return sum(len(block["text"]) for block in blocks if isinstance(block, dict) and isinstance(block.get("text"), str))


def bill(stats, billed, key, tokens, at, since):
    """Count each model call once; resumed sessions copy earlier records."""
    if key in billed or type(tokens) is not int or (since is not None and (at is None or at < since)):
        return None
    billed.add(key)
    stats["tokens"] = (stats["tokens"] or 0) + tokens
    stats["measured_replies"] += 1
    return tokens


def observe_session(sessions, provider, session):
    if sessions is not None:
        try:
            sessions.add((provider, identifier(session)))
        except ValueError:
            pass


def claude(path, stats, billed, since, counts, sessions, *, native=None, incident_metadata=False):
    calls, cwd, turn = {}, None, None
    for record in records(path, counts=counts, claude_sessions=sessions, native=native):
        session = record.get("sessionId")
        session = session if isinstance(session, str) else None
        if counts is not None and record.get("type") not in ("assistant", "user"):
            counts["unhandled_records"] += 1
        cwd = record.get("cwd") or cwd
        turn = record.get("promptId") or turn
        message = record.get("message")
        if native is not None:
            if record.get("type") not in ("assistant", "user"):
                continue
            if isinstance(message, dict) or "sessionId" in record:
                native.identify(record.get("sessionId"))
        message = message if isinstance(message, dict) else {}
        usage = message.get("usage")
        tokens = None
        if (native is None and record.get("type") == "assistant" and isinstance(usage, dict)
                and isinstance(message.get("id"), str) and message["id"]):
            values = [value for key in CLAUDE_USAGE if type(value := usage.get(key)) is int]
            if values:
                tokens = bill(stats, billed, ("claude", message["id"]), sum(values),
                              stamp(record.get("timestamp")), since)
        content = message.get("content")
        for index, block in enumerate(content if isinstance(content, list) else ()):
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                ident = block.get("id")
                if not isinstance(ident, str) or not ident:
                    if counts is not None:
                        counts["invalid_call_ids"] += 1
                    continue
                if native is not None and not native.note(ident, "call", record, block.get("name"), index=index):
                    continue
                if native is not None and record.get("type") != "assistant":
                    native.malformed()
                calls[ident] = {
                    "session": session, "cwd": cwd, "turn": turn, "id": ident,
                    "name": block.get("name"), "input": block.get("input"),
                    "start": stamp(record.get("timestamp")), "tokens": tokens}
                tokens = None  # parallel calls of one reply share its usage once
            elif block.get("type") == "tool_result":
                ident = block.get("tool_use_id")
                if native is not None and not native.note(
                        ident, "result", record, index=index, status=block.get("is_error"), output=block.get("content")):
                    continue
                if native is not None and record.get("type") != "user":
                    native.malformed()
                if not isinstance(ident, str) or ident not in calls:
                    if counts is not None:
                        counts["unmatched_results"] += 1
                    continue
                call = calls[ident]
                call.update(end=stamp(record.get("timestamp")), failed=block.get("is_error") is True,
                            output_bytes=text_size(block.get("content")))
                if incident_metadata:
                    status = block.get("is_error")
                    call["inspection"] = result_metadata(call, record, block.get("content"),
                                                         is_error=status if type(status) is bool else None)
                if call["failed"] and isinstance(block.get("content"), str):
                    call["error"] = block["content"][:TEXT_LIMIT]
    return list(calls.values())


def exit_code(output, *, header_only=False):
    if not isinstance(output, str):
        return None
    try:
        code = json.loads(output)["metadata"]["exit_code"]  # legacy `shell` tool output
        return code if type(code) is int else None
    except (ValueError, TypeError, KeyError, IndexError, RecursionError):
        header = output[:1024]
        if header_only:
            header = re.split(r"^(?:Final output|Output):", header, maxsplit=1, flags=re.M)[0]
        match = EXIT_HEADER.search(header)
        return int(match.group(1)) if match else None


def codex(path, stats, billed, since, counts, sessions, *, native=None, incident_metadata=False):
    calls, pending, session, cwd, turn = {}, [], None, None, None
    for record in records(path, counts=counts, native=native):
        payload = record.get("payload")
        if native is not None:
            if record.get("type") == "session_meta":
                native.identify(payload.get("id") if isinstance(payload, dict) else None)
            elif record.get("type") in ("response_item", "turn_context") and isinstance(payload, dict):
                native.identify(None)
        if not isinstance(payload, dict):
            if counts is not None:
                counts["unhandled_records"] += 1
            continue
        kind, call_id = payload.get("type"), payload.get("call_id")
        if record.get("type") == "session_meta":
            session, cwd = payload.get("id"), payload.get("cwd")
            session = session if isinstance(session, str) else None
            observe_session(sessions, "codex", session)
        elif record.get("type") == "turn_context" or kind == "task_started":
            turn, cwd = payload.get("turn_id") or turn, payload.get("cwd") or cwd
        elif kind == "token_count":
            if native is not None:
                continue
            info = payload.get("info")
            usage = info.get("last_token_usage") if isinstance(info, dict) else None
            total = usage.get("total_tokens") if isinstance(usage, dict) else None
            tokens = bill(stats, billed, ("codex", session, record.get("timestamp"), total), total,
                          stamp(record.get("timestamp")), since)
            if pending:
                pending[0]["tokens"] = tokens  # usage of the reply that issued these calls
            pending = []
        elif kind in ("function_call", "custom_tool_call"):
            if not isinstance(call_id, str) or not call_id:
                if counts is not None:
                    counts["invalid_call_ids"] += 1
                continue
            if native is not None and not native.note(call_id, "call", record, payload.get("name")):
                continue
            try:
                arguments = json.loads(payload.get("arguments") or "{}")
            except (ValueError, TypeError, RecursionError):
                if native is not None:
                    native.malformed()
                if counts is not None:
                    counts["invalid_arguments"] += 1
                arguments = {}
            command = arguments.get("cmd", arguments.get("command")) if isinstance(arguments, dict) else None
            if isinstance(command, list) and all(isinstance(part, str) for part in command):
                command = shlex.join(command)
            name = payload.get("name")
            calls[call_id] = call = {
                "session": session, "cwd": cwd, "turn": turn, "id": call_id,
                "name": "Bash" if name in ("exec_command", "shell") else name, "input": {"command": command},
                "start": stamp(record.get("timestamp")), "tokens": None}
            if native is None:
                pending.append(call)
        elif kind in ("function_call_output", "custom_tool_call_output"):
            output = payload.get("output")
            if native is not None and not native.note(call_id, "result", record, output=output):
                continue
            if not isinstance(call_id, str) or call_id not in calls:
                if counts is not None:
                    counts["unmatched_results"] += 1
                continue
            code = None
            if native is None or calls[call_id]["name"] in ("Bash", "write_stdin"):
                code = exit_code(output, header_only=native is not None)
            calls[call_id].update(end=stamp(record.get("timestamp")), exit_code=code,
                                  output_bytes=text_size(output))
            if incident_metadata:
                call = calls[call_id]
                recorded = exit_code(output, header_only=True) if call["name"] in ("Bash", "write_stdin") else None
                call["inspection"] = result_metadata(call, record, output, exit_code=recorded)
            if code and isinstance(output, str):
                calls[call_id]["error"] = output[:TEXT_LIMIT]
        elif counts is not None:
            counts["unhandled_records"] += 1
    return list(calls.values())


def result_metadata(call, record, output, **status):
    return {
        "timestamp": datetime.fromisoformat(record["timestamp"]).isoformat() if call["end"] is not None else None,
        "result_length": {"value": call["output_bytes"], "unit": OUTPUT_UNIT}
        if isinstance(output, (str, list)) else None,
        "terminal": status if any(value is not None for value in status.values()) else None,
    }


def time_steps(calls):
    """A call's step lasts until the session's next call, unless the agent went idle after the result."""
    sessions = defaultdict(list)
    for call in calls:
        if call["start"] is not None:
            sessions[call["session"]].append(call)
    for rows in sessions.values():
        rows.sort(key=lambda call: call["start"])
        for call, following in zip(rows, rows[1:] + [None]):
            end = call.get("end")
            if following and (end is None or following["start"] - end <= IDLE_SECONDS):
                call["seconds"] = max(0.0, following["start"] - call["start"])
            elif end is not None:
                call["seconds"] = max(0.0, end - call["start"])


def payloads(call):
    start = {"hook_event_name": "PreToolUse", "session_id": call["session"], "tool_use_id": call["id"],
             "turn_id": call["turn"], "tool_name": call["name"], "tool_input": call["input"]}
    if "end" not in call:
        return start, None
    if call.get("failed"):
        result = {**start, "hook_event_name": "PostToolUseFailure", "error": call.get("error")}
    else:
        response = {"exit_code": call.get("exit_code")}
        if "error" in call:
            response["stderr"] = call["error"]
        result = {**start, "hook_event_name": "PostToolUse", "tool_response": response}
    return start, result


def command_words(command):
    try:
        words = shlex.split(command)
    except ValueError:
        words = command.split()
    while words:
        if words[0] == "rtk":
            # Classify legacy transcript commands without executing them.
            words = words[2:] if words[:2] == ["rtk", "proxy"] else words[1:]
        elif re.fullmatch(r"[A-Za-z_]\w*=.*", words[0]) or words[0] in WRAPPERS:
            words = words[1:]
        elif words[0] == "cd" and "&&" in words:
            words = words[words.index("&&") + 1:]
        else:
            break
    return words


def local(call, details):
    """Fixed-vocabulary labels always; command and path names only with --details, never arguments."""
    arguments = call["input"] if isinstance(call["input"], dict) else {}
    command, path = arguments.get("command"), arguments.get("file_path")
    words = command_words(command) if isinstance(command, str) else []
    name = Path(words[0]).name if words else None
    info = {"family": next((family for family, names in FAMILIES.items() if name in names), None)}
    if isinstance(call.get("error"), str):
        info["error"] = next((kind for kind, pattern in ERRORS if re.search(pattern, call["error"], re.I)), "other")
    if details and name:
        info["executable"] = name if re.fullmatch(r"[\w.+-]{1,64}", name) else "(unusual name)"
        # A second word is shown only when it looks like a subcommand, not an argument.
        sub = words[1] if len(words) > 1 and re.fullmatch(r"[a-z][a-z0-9-]{0,31}", words[1]) else None
        info["command"] = f"{info['executable']} {sub}" if sub else info["executable"]
    if isinstance(path, str) and path:
        cwd = call.get("cwd")
        prefix = (cwd if isinstance(cwd, str) else "").rstrip("/") + "/"
        inside = not path.startswith("/") or (prefix != "/" and path.startswith(prefix))
        info["where"] = ("tool_output" if "/tool-results/" in path
                         else "task_output" if "/tasks/" in path and path.endswith(".output")
                         else "repo" if inside else "outside")
        if details:
            info["path"] = path.removeprefix(prefix) if prefix != "/" else path
    return info


def repository(cwd):
    if not isinstance(cwd, str) or not Path(cwd).is_absolute():
        return "path:unknown"
    try:
        cwd = root(cwd)
        return identity(cwd)
    except (OSError, ValueError, subprocess.SubprocessError):
        return f"path:{cwd}"


def events(home, labels, stats, repo_calls, details=False, since=None, coverage=None, contributors=None, *,
           incident_metadata=False):
    """Yield normalized events; fill labels (repository_id -> identity) and stats as a side effect.

    With since (epoch seconds), only calls and model replies from then on count."""
    cache, seen, billed = {}, set(), set()
    counts = None if coverage is None else Counter(dict.fromkeys((
        "discovered_files", "files_before_cutoff", "invalid_records", "uninspected_lines", "identity_only_records",
        "unhandled_records", "invalid_call_ids", "invalid_arguments", "unmatched_results", "duplicate_calls",
        "calls_before_cutoff", "calls_without_timestamp", "calls_without_result", "calls_without_turn",
        "calls_without_session"), 0))
    sessions = set() if coverage is not None else None
    for provider, path in transcripts(home):
        if counts is not None:
            counts["discovered_files"] += 1
        if since is not None and path.stat().st_mtime < since:
            if counts is not None:
                counts["files_before_cutoff"] += 1
            continue
        stats["transcripts"] += 1
        parsed = (claude if provider == "claude" else codex)(
            path, stats, billed, since, counts, sessions, incident_metadata=incident_metadata)
        calls = [call for call in parsed if (provider, call["id"]) not in seen]
        if counts is not None:
            counts["duplicate_calls"] += len(parsed) - len(calls)
        time_steps(calls)
        for call in calls:
            if since is not None and (call["start"] is None or call["start"] < since):
                if counts is not None:
                    counts["calls_without_timestamp" if call["start"] is None else "calls_before_cutoff"] += 1
                continue
            seen.add((provider, call["id"]))
            cwd = call["cwd"] if isinstance(call["cwd"], str) else None
            if cwd not in cache:
                name = repository(cwd)
                repo = repository_id(name)
                cache[cwd] = repo
                labels[repo] = name
            repo = cache[cwd]
            repo_calls[repo] += 1
            stats["tool_calls"] += 1
            if "seconds" in call:
                stats["seconds"] = (stats["seconds"] or 0) + call["seconds"]
                stats["timed_calls"] += 1
            if counts is not None:
                counts["calls_without_result"] += "end" not in call
                counts["calls_without_turn"] += not call["turn"]
                try:
                    contributors[(provider, identifier(call["session"]))][repo] += 1
                except ValueError:
                    counts["calls_without_session"] += 1
            for payload in payloads(call):
                if payload is None:
                    continue
                event = normalize(json.dumps(payload).encode(), provider, "sha256:" + repo, INSTALLATION)
                if counts is not None and event["event_type"] == "collector.gap":
                    coverage["normalization_gaps"][event["reason"]] += 1
                if payload["hook_event_name"] != "PreToolUse" and event["event_type"] != "collector.gap":
                    event["tool"].update({key: call[key] for key in ("tokens", "seconds", "output_bytes")
                                          if call.get(key) is not None})
                    event["local"] = local(call, details)
                    if incident_metadata:
                        event["inspection"] = call["inspection"]
                yield event
    if counts is not None:
        coverage.update(counts, admitted_files=stats["transcripts"], recognized_sessions=len(sessions),
                        contributing_sessions=len(contributors))
        for key in sessions:
            contributors.setdefault(key, Counter())


def finish_coverage(coverage, contributors, repo_calls, findings, session_rows):
    found = defaultdict(set)
    for finding in findings:
        if finding["repository_id"] not in repo_calls:
            continue
        for row in finding["evidence"]:
            found[row["provider"], row["session_id"]].add(row["repository_id"])
    repositories = {repo: {"eligible_calls": calls, "contributing_sessions": 0, "sessions_with_findings": 0}
                    for repo, calls in repo_calls.items()}
    for key, calls in contributors.items():
        for repo in calls:
            repositories[repo]["contributing_sessions"] += 1
        for repo in found.get(key, ()):
            repositories[repo]["sessions_with_findings"] += 1
    coverage.update(sessions_with_findings=len(found.keys() & contributors.keys()),
                    unlinked_finding_sessions=len(found.keys() - contributors.keys()), repositories=repositories)
    if session_rows:
        coverage["sessions"] = [
            {"provider": provider, "session_id": session, "eligible_calls_by_repository": calls,
             "finding_repositories": sorted(found.get((provider, session), ()))}
            for (provider, session), calls in sorted(contributors.items())
        ]
