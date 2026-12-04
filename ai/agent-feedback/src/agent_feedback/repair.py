"""Advisory interpreter-form comparisons on explicit Codex exec exports."""

from contextlib import closing
from hashlib import file_digest
import re

from .exec_trace import trace_paths
from .hooks import fingerprint
from .scan import records

FORMS = {"python", "python3", ".venv/bin/python", ".venv/bin/python3"}
SHELL = re.compile(r"(/bin/(?:bash|sh|zsh) -l?c) (['\"])([A-Za-z0-9_./ -]+)\2")
TARGET = re.compile(r"[A-Za-z_]\w*(?:[./][A-Za-z_]\w*)*", re.ASCII)
TESTS = re.compile(r"(?m)^-{70}\r?\nRan ([1-9]\d{0,4}) tests? in \d+\.\d+s\s*\nOK\s*\Z")
RUN_SUMMARY = re.compile(r"(?m)^-{70}\r?\nRan \d+ tests? in ")
TRUNCATED = re.compile(r"(?im)^\s*(?:\[?\s*(?:output\s+)?truncated\b|….*truncat)")
VERIFY = "Verify both forms on unchanged inputs in a known worktree and environment; confirm the same tests ran."
EVENT_KEYS = {"turn.started": {"type"}, "turn.completed": {"type", "usage"},
              **{kind: {"type", "item"} for kind in ("item.started", "item.completed", "item.updated")}}


def invocation(raw):
    if not isinstance(raw, str) or len(raw) > 8192:
        return None
    wrapper = SHELL.fullmatch(raw)
    body = wrapper[3] if wrapper else raw
    if not re.fullmatch(r"[A-Za-z0-9_./ -]+", body):
        return None
    words = body.split()
    if (len(words) >= 3 and words[0] in FORMS and words[1:3] == ["-m", "unittest"]
            and all(arg in {"-q", "-v", "-b", "-f"} or TARGET.fullmatch(arg) for arg in words[3:])):
        return words[0], (wrapper[1] if wrapper else "", *words[3:])


def observed_pairs(stream, session):
    pairs, seen = [], set()
    turn = None
    for row in stream:
        kind = row.get("type")
        if not isinstance(kind, str) or row.keys() != EVENT_KEYS.get(kind):
            return []
        if kind == "turn.started":
            if turn is not None:
                return []
            turn, pending, prior = [], None, None
        elif kind == "turn.completed":
            if turn is None:
                return []
            if turn is not False and pending is None:
                pairs.extend(turn)
            turn = None
        elif turn is None:
            return []
        elif turn is not False:
            item = row["item"]
            if not isinstance(item, dict):
                return []
            if (item.get("type") in ("agent_message", "reasoning", "todo_list")
                    and item.keys() <= {"id", "type", "text", "items"}):
                continue
            ident = item.get("id")
            if (item.get("type") != "command_execution" or not isinstance(ident, str)
                    or not re.fullmatch(r"item_\d{1,10}", ident)
                    or item.keys() != {"type", "id", "command", "status", "exit_code", "aggregated_output"}):
                turn = False
                continue
            raw, code, status = item["command"], item["exit_code"], item["status"]
            if kind == "item.started":
                if ident in seen:
                    return []
                seen.add(ident)
                if pending is not None or code is not None or status != "in_progress":
                    turn = False
                else:
                    pending = (ident, raw)
                continue
            if (kind != "item.completed" or pending != (ident, raw) or type(code) is not int
                    or not 0 <= code <= 255 or status != ("failed" if code else "completed")):
                turn = False
                continue
            pending = None
            form = invocation(raw)
            output = item["aggregated_output"]
            summary = (TESTS.search(output) if isinstance(output, str) and len(output) < 16384
                       and not TRUNCATED.search(output) else None)
            if summary and RUN_SUMMARY.search(output, 0, summary.start()):
                turn = False
                continue
            if (not code and summary and form and prior and form[0] != prior[1][0]
                    and form[1] == prior[1][1]):
                turn.append({"detector": "python-unittest-form", "classification": "observed_unverified",
                             "session_id": session, "operation_equivalence": "syntactic_only",
                             "worktree": "unknown", "environment": "unknown", "causality": "unknown",
                             "failure": {"item": prior[0], "form": prior[1][0], "exit_code": prior[2]},
                             "alternative": {"item": ident, "form": form[0], "exit_code": code},
                             "reported_tests": int(summary[1]), "verification_required": VERIFY})
            prior = (ident, form, code) if code and form and not summary else None
    return pairs


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").digest()


def candidates(paths):
    sessions = {}
    for path in dict.fromkeys(trace_paths(paths)):
        with closing(records(path, markers=None)) as stream:
            first = next(stream, {})
            ident = first.get("thread_id")
            if first.get("type") != "thread.started" or not isinstance(ident, str) or not ident:
                continue
            if ident in sessions:
                original, matches = sessions[ident]
                if matches and digest(original) != digest(path):
                    sessions[ident] = (original, [])
            else:
                sessions[ident] = (path, observed_pairs(stream, fingerprint(ident)) if len(first) == 2 else [])
    return [pair for _, matches in sessions.values() for pair in matches]


def markdown(pairs):
    lines = ["\nObserved command-form repair candidates (unverified):"]
    for pair in pairs:
        a, b = pair["failure"], pair["alternative"]
        lines.append(f"- `{pair['detector']}` · session `{pair['session_id']}`: "
                     f"`{a['item']}` `{a['form']}` exited {a['exit_code']}; "
                     f"`{b['item']}` `{b['form']}` exited 0 and reported {pair['reported_tests']} tests. "
                     f"Syntactic match only; worktree, environment and causality unknown. {VERIFY}")
    return "\n".join(lines if pairs else [*lines, "- None supported by the selected exports."])
