"""Compact presentation of existing diagnostic findings and coverage."""

from collections import Counter, defaultdict
import os
import re
import unicodedata

from .diagnosis import ACCOUNT
from .storage import RETENTION_DAYS

EXCLUSIONS = ("files_before_cutoff", "duplicate_calls", "calls_before_cutoff", "calls_without_timestamp")
GAPS = ("invalid_records", "uninspected_lines", "unhandled_records", "invalid_call_ids", "invalid_arguments",
        "unmatched_results", "calls_without_result", "calls_without_turn", "calls_without_session")
STYLES = {"heading": "1;36", "observation": "34", "suspected_waste": "33", "unverifiable_outcome": "33",
          "suspected_cause": "31", "number": "1", "secondary": "2"}
SGR = re.compile(r"\x1b\[[0-9;]*m")
DEFAULT_WIDTH = 100


def use_color(mode, stream):
    if mode != "auto":
        return mode == "always"
    term = os.environ.get("TERM")
    if not stream.isatty() or os.environ.get("NO_COLOR") or not term or term == "dumb":
        return False
    try:
        import curses
    except ImportError:
        return False
    try:
        curses.setupterm(term, stream.fileno())
        return curses.tigetnum("colors") >= 8
    except (curses.error, OSError, ValueError):
        return False


def terminal_width(stream):
    try:
        return os.get_terminal_size(stream.fileno()).columns or DEFAULT_WIDTH
    except (OSError, ValueError):
        return DEFAULT_WIDTH


def safe(text):
    if text.isprintable():
        return text
    return "".join(char if char.isprintable() else ascii(char)[1:-1] for char in text)


def cells(text):
    # shortcut: Unicode cell widths approximate grapheme clusters; use a terminal-width library if exact layout is needed.
    return sum(2 if unicodedata.east_asian_width(char) in ("W", "F") else 1
               for char in SGR.sub("", text) if not unicodedata.combining(char))


def paint_style(style, text, color):
    return f"\x1b[{STYLES[style]}m{text}\x1b[0m" if color and style else text


def compact(findings, stats, labels, *, since=None, repository=None, source="transcripts", denominator=None,
            color=False, width=DEFAULT_WIDTH):
    def paint(style, text):
        return paint_style(style, text, color)

    def number(value):
        return paint("secondary", "unknown") if value is None else paint("number", f"{value:,}")

    lines = []

    def flow(parts, *, indent="", gap=" ", columns=(), style=None):
        line = ""
        size = 0
        for index, part in enumerate(parts):
            length = cells(part)
            if line and len(indent) + size + len(gap) + length > width:
                lines.append(indent + paint(style, line.rstrip()))
                line, size = "", 0
            if line:
                line += gap
                size += len(gap)
            pad = max(0, columns[index] - length) if index < len(columns) else 0
            line += part + " " * pad
            size += length + pad
        if line:
            lines.append(indent + paint(style, line.rstrip()))

    coverage = stats.get("coverage")
    by_repo = defaultdict(list)
    for finding in findings:
        if finding["repository_id"] != ACCOUNT:
            by_repo[finding["repository_id"]].append(finding)
    repos = coverage["repositories"] if coverage is not None else {}
    known = dict.fromkeys((*by_repo, *repos))
    selected = [repository] if repository else known
    prefixes = Counter(repo[:12] for repo in known)

    def repo_label(repo):
        ident = safe(repo if prefixes[repo[:12]] > 1 else repo[:12])
        label = labels.get(repo, "")
        if label.startswith("origin:"):
            remote = label.removeprefix("origin:")
            label = (remote.rsplit("/", 1)[-1] if "/" in remote else remote.rsplit(":", 1)[-1]).removesuffix(".git")
        elif label.startswith("path:"):
            label = label.removeprefix("path:").rstrip("/").rsplit("/", 1)[-1]
        label = safe(label)
        limit = max(12, width // 3)
        if cells(label) > limit:
            label = label[:limit]
            while cells(label) >= limit:
                label = label[:-1]
            label += "…"
        return f"{label} [{ident}]" if label else ident

    scope = f"repository {repo_label(repository)}" if repository else "account-wide"
    window = f"from {safe(str(since))} (no fixed end)" if since else "no cutoff"
    if source == "export":
        scope, window = "saved export (repository unknown)", "supplied saved export"
    elif source == "hooks":
        window = f"retained hook events (up to {RETENTION_DAYS} days)"
    lines.append(paint("heading", "# Operational screening"))
    flow([f"Scope: {scope};", f"window: {window}."])
    if coverage is not None:
        flow(["Account coverage:", f"files {number(coverage['admitted_files'])}/{number(coverage['discovered_files'])}"
              " admitted/discovered;",
              f"sessions {number(coverage['recognized_sessions'])} recognized,",
              f"{number(coverage['contributing_sessions'])} contributing"
              + ("," if not repository else "."),
              *([f"{number(coverage['sessions_with_findings'])} with findings."] if not repository else [])])
        flow(["Account usage:", f"{number(stats['tool_calls'])} eligible calls;",
              f"{number(stats['tokens'])} recorded reply tokens ({number(stats['measured_replies'])} measured replies);",
              f"{number(stats['seconds'])} recorded tool-step seconds."])
        observed = [f"{field.replace('_', ' ')}: {number(coverage[field])}"
                    for field in EXCLUSIONS + GAPS if coverage.get(field)]
        observed.extend(f"normalization {safe(reason.replace('_', ' '))}: {number(total)}"
                        for reason, total in sorted(coverage["normalization_gaps"].items()))
        if unlinked := coverage["unlinked_finding_sessions"]:
            observed.append(f"unlinked finding session buckets in scope: {number(unlinked)}")
        gapped = unlinked or coverage["normalization_gaps"] or any(coverage.get(field) for field in GAPS)
        flow([paint("unverifiable_outcome" if gapped else "secondary", "Account exclusions/gaps:"),
              *(part + (";" if i < len(observed) - 1 else ".") for i, part in enumerate(observed or ["none observed"]))])
    elif source == "export":
        flow(["Export:", f"{number(stats['transcripts'])} recognized threads;",
              f"{number(stats['tool_calls'])} completed items;", f"{number(stats['completed_turns'])} completed turns;",
              f"recorded tokens: {number(stats['tokens'])}."])
        flow("Native transcript coverage is unknown for saved exports.".split(), style="unverifiable_outcome")
    else:
        flow("Transcript coverage, eligible calls and recorded reply usage are unknown for retained hooks.".split(),
             style="unverifiable_outcome")

    settings = []
    if denominator:
        settings.extend(["Rate denominator:",
                         f"{number(denominator['tool_calls'])} {safe(denominator['scope'])} tool calls."])
    divisor = denominator["tool_calls"] if denominator else 0
    if threshold := next((row["output_threshold"] for row in findings if "output_threshold" in row), None):
        settings.extend(["Oversized results exceed", f"{number(threshold['value'])} {safe(threshold['unit'])}."])
    flow(settings)

    def repo_summary(repo):
        if totals := repos.get(repo):
            return [f"{number(totals['eligible_calls'])} eligible calls;",
                    f"sessions: {number(totals['contributing_sessions'])} contributing,",
                    f"{number(totals['sessions_with_findings'])} with findings"]
        return []

    for repo in selected:
        rows = by_repo.get(repo)
        if not rows and not repository:
            continue
        lines.append("")
        summary = repo_summary(repo)
        flow([paint("heading", f"## {repo_label(repo)}"), *(["—", *summary] if summary else [])])
        if not rows:
            lines.append("No supported findings.")
        for row in rows or ():
            rule, classification = row["rule"], row["classification"]
            name = safe(rule.replace("_", " ").capitalize())
            signal = safe(classification.replace("_", " "))
            title = ["- " + paint(classification, f"{name} [{signal}]"), paint("secondary", safe(row["issue_id"]))]
            if missing := row["evidence_without_turn"]:
                title.append(paint("secondary", f"({missing:,} events without turn identity)"))
            flow(title)
            cost = row["cost"]
            sessions = "session buckets" if rule == "collection_gap" else "sessions"
            metrics = [f"{number(row['incidents'])} flagged {safe(row['incident_unit'])}",
                       f"turns: {number(row['affected_turns'])}", f"{sessions}: {number(row['sessions'])}",
                       f"tokens: {number(cost['tokens'])}", f"step s: {number(cost['seconds'])}"]
            if divisor:
                metrics.append(f"{paint('number', f'{row["incidents"] * 1000 / divisor:.1f}')}/1k")
            flow(metrics, indent="  ", gap="  ", columns=(18, 14, 11, 15, 13) if width >= 94 else ())
            for group in row["suggestions"]:
                if example := group.get("example"):
                    ref = f"{example['provider']}/{example['session_id'][:12]}/{example.get('trace_item', example['event_id'][:12])}"
                    flow([paint("secondary", safe(group["group"])), f"({number(group['incidents'])}):",
                          paint("secondary", "private ref"), paint("secondary", safe(ref))], indent="    ")

    quiet = [repo for repo in selected if repo not in by_repo]
    if not selected:
        lines.extend(["", paint("heading", "No supported findings.")])
    elif quiet and not repository:
        lines.extend(["", paint("heading", "## Repositories without supported findings")])
        for repo in quiet:
            flow([paint("heading", repo_label(repo)), *repo_summary(repo)], indent="  ")
    lines.append("")
    evidence_help = ("Use agent-feedback show ISSUE-ID --incidents for full native evidence." if source == "transcripts"
                     else "Locate the issue ID in detailed Markdown or JSON for full evidence.")
    caveats = ("Flags can overlap; account rollups are omitted. Missing telemetry does not establish success. "
               "Turns and sessions are affected; step s means recorded tool-step seconds. "
               "Finding tokens are associated issuance-reply usage (first call in a batch), not output size, later cost, or savings. "
               f"{evidence_help} Keep private references local.")
    flow(caveats.split(), style="secondary")
    return "\n".join(lines) + "\n"
