"""Select and present one native-transcript finding without opening its evidence."""

from datetime import datetime
import json
from math import isfinite
import os
import re
import stat
import sys

from . import diagnosis, scan, screening
from .hooks import PROVIDERS
from .install_hooks import decode_config
from .locate import DIGEST
from .suggest import RULES as NATIVE_RULES

FRESH = "Fresh analysis reflects current retained records, not an immutable historical snapshot."
SAVED = "Saved report values are not revalidated against current transcripts."
MEASUREMENTS = ("Usage and tool-step time sum recorded measurements only. Usage is associated reply usage "
                "(first call in a batch), not result size, downstream input cost or recoverable savings.")
OVERLAP = "Rules can overlap; account-wide rollups repeat repository flags. Missing telemetry does not establish success."
ORDER = "provider, session ID, event ID"


class InspectionError(ValueError):
    pass


def select(findings, issue):
    matches = [row for row in findings if row["issue_id"] == issue]
    if not matches:
        raise InspectionError("Issue not found in the selected evidence; check the exact ID, source, cutoff and repository.")
    if len(matches) != 1:
        raise InspectionError("Ambiguous issue ID in the selected evidence; more than one finding matches.")
    return matches[0]


def require(condition):
    if not condition:
        raise ValueError("incompatible report")


def count(value):
    require(type(value) is int and value >= 0)
    return value


def measurement(value):
    require(value is None or type(value) is int or (type(value) is float and isfinite(value)))
    return value


def digest(value):
    require(isinstance(value, str) and re.fullmatch(DIGEST, value))
    return value


def report_finding(row):
    # Reuse typed counts and native references, not free-form labels from a supplied report.
    rule, repo = row["rule"], row["repository_id"]
    require(rule in NATIVE_RULES)
    if repo != diagnosis.ACCOUNT:
        digest(repo)
    command = row["command_fingerprint"]
    require(row["issue_id"] == diagnosis.issue_id(repo, rule, digest(command) if command is not None else None))
    denominator = row["rate_denominator"]
    scope = denominator["scope"]
    require(scope in ("account-wide", "repository") and (repo != diagnosis.ACCOUNT or scope == diagnosis.ACCOUNT))
    unit = diagnosis.incident_unit(rule)
    require(row["incident_unit"] == unit and row["task_outcome"] == "unknown"
            and type(row["eligible_for_draft"]) is bool and row["coverage"] == "metadata_only")
    require(isinstance(row["evidence"], list) and isinstance(row["suggestions"], list))
    evidence = []
    for ref in row["evidence"]:
        provider = ref["provider"]
        require(provider in PROVIDERS and ref["installation_id"] == scan.INSTALLATION and "trace_item" not in ref)
        ids = {key: digest(ref[key]) for key in ("session_id", "event_id", "repository_id")}
        require(repo == diagnosis.ACCOUNT or ids["repository_id"] == repo)
        evidence.append({"provider": provider, "installation_id": scan.INSTALLATION, **ids})
    require(len(evidence) == count(row["incidents"]))
    suggestions = []
    for group in row["suggestions"]:
        require(group["target"] in ("account", "environment", "instructions", "request"))
        suggestions.append({"target": group["target"], "incidents": count(group["incidents"]),
                            "tokens": measurement(group["tokens"]),
                            **({"turns": count(group["turns"])} if "turns" in group else {})})
    turns = row["affected_turns"]
    spec = diagnosis.RULES[rule]
    require(row["classification"] == spec["classification"] and row["category"] == spec["category"])
    finding = dict(issue_id=row["issue_id"], repository_id=repo, rule=rule, classification=spec["classification"],
                   category=spec["category"], incidents=len(evidence), incident_unit=unit,
                   sessions=count(row["sessions"]), affected_turns=count(turns) if turns is not None else None,
                   evidence_without_turn=count(row["evidence_without_turn"]), eligible_for_draft=row["eligible_for_draft"],
                   task_outcome="unknown", coverage="metadata_only", suggestions=suggestions, evidence=evidence,
                   cost={key: measurement(row["cost"][key]) for key in ("tokens", "seconds")},
                   rate_denominator={"scope": scope, "tool_calls": count(denominator["tool_calls"])})
    if unit == "results":
        threshold = row["output_threshold"]
        require(threshold["unit"] == scan.OUTPUT_UNIT)
        finding["output_threshold"] = {"unit": scan.OUTPUT_UNIT, "value": count(threshold["value"])}
    return finding


def load(path, issue):
    try:
        with open(path, encoding="utf-8", opener=lambda name, flags: os.open(name, flags | os.O_NONBLOCK)) as stream:
            require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode))
            report = decode_config(stream.read())
        window = None
        if isinstance(report, list):
            findings = report
        else:
            require(isinstance(report.get("coverage"), dict) and "source" not in report)
            since = report["since"]
            window = {"since": datetime.fromisoformat(since).isoformat() if since is not None else None}
            findings = report["findings"]
        require(isinstance(findings, list) and all(isinstance(row, dict) and
                isinstance(row.get("rate_denominator"), dict) and
                row["rate_denominator"].get("scope") in ("account-wide", "repository") and
                isinstance(row.get("issue_id"), str) and re.fullmatch(r"ISSUE-[0-9a-f]{16}", row["issue_id"])
                for row in findings))
        return report_finding(select(findings, issue)), window
    except InspectionError:
        raise
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
        raise InspectionError("Cannot read a compatible detailed native transcript scan or analyze JSON report.") from None


def display(args, row, window, *, source="transcripts"):
    keys = ("issue_id", "repository_id", "rule", "category", "classification", "incidents", "incident_unit",
            "sessions", "affected_turns", "evidence_without_turn", "cost", "rate_denominator", "output_threshold",
            "eligible_for_draft", "task_outcome", "coverage")
    result = {key: row[key] for key in keys if key in row}
    divisor = row["rate_denominator"]["tool_calls"]
    rate = row["incidents"] * 1000 / divisor if divisor else None
    result.update(source=source, window=window, rate_per_1000_tool_calls=rate,
                  suggestions=[{key: value for key, value in group.items()
                                if key in ("target", "group", "incidents", "tokens", "turns")}
                               for group in row["suggestions"]],
                  limitations=[FRESH if source == "transcripts" else SAVED, MEASUREMENTS, OVERLAP,
                               *diagnosis.LIMITATIONS])
    if args.incidents:
        details = row.get("incident_details")
        if details is None:
            details = [dict(reference=ref, turn_id=None, timestamp=None, tool=None, result_length=None, terminal=None)
                       for ref in row["evidence"]]
            result["limitations"].append("Saved reports retain evidence references, not per-incident metadata.")
        result.update(incident_order=ORDER, incident_limit=None, incident_details=sorted(
            details, key=lambda item: tuple(item["reference"][key] for key in ("provider", "session_id", "event_id"))))
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(compact(result, screening.use_color(args.color, sys.stdout)))
    return 0


def compact(row, color):
    def paint(style, value):
        return screening.paint_style(style, value, color)

    def number(value):
        return paint("secondary", "unknown") if value is None else paint("number", f"{value:,}")

    window = row["window"]
    since = window["since"] if window is not None else None
    timing = "unknown" if window is None else f"from {since} (no fixed end)" if since else "no cutoff"
    rule = row["rule"].replace("_", " ").capitalize()
    classification = row["classification"]
    signal = classification.replace("_", " ")
    cost, denominator, rate = row["cost"], row["rate_denominator"], row["rate_per_1000_tool_calls"]
    lines = [
        paint("heading", f"# {row['issue_id']}"),
        f"Repository: {row['repository_id']}; window: {timing}.",
        paint(classification, f"{rule} [{signal}]") + f" · {row['category']}",
        f"{number(row['incidents'])} flagged {row['incident_unit']} · turns: {number(row['affected_turns'])}"
        f" · sessions: {number(row['sessions'])} · without turn: {number(row['evidence_without_turn'])}",
        f"Reply tokens: {number(cost['tokens'])} · tool-step seconds: {number(cost['seconds'])}",
        f"Rate: {number(round(rate, 1) if rate is not None else None)}/1k {denominator['scope']} tool calls"
        f" (denominator: {number(denominator['tool_calls'])}).",
        f"Draft eligible: {'yes' if row['eligible_for_draft'] else 'no'} · task outcome: {row['task_outcome']}",
    ]
    if threshold := row.get("output_threshold"):
        lines.append(f"Oversized results exceed {number(threshold['value'])} {threshold['unit']}.")
    if row["suggestions"]:
        lines.append(paint("heading", "Suggestion groups"))
        for group in row["suggestions"]:
            label = f"{screening.safe(group['group'])} [{group['target']}]" if "group" in group else group["target"]
            turns = f" · turns: {number(group['turns'])}" if "turns" in group else ""
            lines.append(f"  {label}: {number(group['incidents'])} flagged {row['incident_unit']}{turns}"
                         f" · reply tokens: {number(group['tokens'])}")
    if "incident_details" in row:
        lines.append(paint("heading", f"Incidents (all {row['incidents']}; ordered by {ORDER}; no limit)"))
        for incident in row["incident_details"]:
            ref = incident["reference"]
            lines.append("  " + "/".join(ref[key] for key in ("provider", "session_id", "event_id")))
            tool = incident["tool"] or {}
            length = incident["result_length"]
            terminal = incident["terminal"]
            status = ", ".join(f"{k}={json.dumps(v)}" for k, v in terminal.items()) if terminal else "unknown"
            lines.append(f"    turn: {incident['turn_id'] or 'unknown'} · result timestamp: "
                         f"{incident['timestamp'] or 'unknown'}")
            lines.append(f"    tool: {tool.get('name', 'unknown')} · operation: {tool.get('family') or 'unknown'}"
                         f" · length: {number(length['value']) + ' ' + length['unit'] if length else 'unknown'}"
                         f" · status: {status}")
    lines.extend(paint("secondary", text) for text in row["limitations"])
    return "\n".join(lines)
