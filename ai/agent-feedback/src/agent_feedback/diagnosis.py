"""Evidence-linked rules, not assertions about agent intent or task correctness."""

from collections import defaultdict

from .hooks import fingerprint
from .suggest import suggest

OVERSIZED_LIMIT = 20_000
LONG_TURN_CALLS = 50
EVIDENCE_LINES = 10
SUGGESTION_LINES = 15
ACCOUNT = "account-wide"
LIMITATIONS = ("Signals do not establish an instruction defect or avoidable waste.",
               "Ordering, policy/environment versions and task intent may be missing.",
               "No correctness, regression or causal improvement has been established.")
RULES = {
    "missing_executable": {
        "category": "environment", "classification": "suspected_cause",
        "description": "Shell results indicate an unavailable executable or exit status 127.",
        "recommendation": "Check the repository's documented runtime and dependency setup; "
                          "confirm the supported command before retrying. A subprocess can also exit 127.",
        "instruction": "Before running project tools, use the repository's documented runtime and "
                       "dependency setup. If a command reports an unavailable executable, check the "
                       "documented command and active environment before retrying it unchanged. "
                       "Do not install dependencies or change permissions without authorization.",
    },
    "repeated_command_failure": {
        "category": "unknown", "classification": "suspected_waste",
        "description": "The same command has at least three failed attempts without observed recovery in a session.",
        "recommendation": "Inspect the first failure and verify prerequisites before retrying the same command. "
                          "Confirm that retries were not an intentional experiment or flaky-test investigation.",
        "instruction": "After repeated failures of an unchanged command, inspect the first failure and "
                       "verify the documented prerequisites before retrying. Prefer a targeted diagnostic "
                       "check; keep deliberate retry experiments explicit and never hide failing checks.",
    },
    "permission_friction": {
        "category": "permissions", "classification": "observation",
        "description": "At least three approval requests were observed in a session; denials are not inferred.",
        "recommendation": "Review task scope with the user. Do not bypass approvals, relax sandbox rules, "
                          "or treat a denied request as agent incompetence.",
    },
    "repeated_read": {
        "category": "context", "classification": "suspected_waste",
        "description": "The same file range was read again in a session without an edit to that file in between.",
        "recommendation": "Keep the first read's content in view instead of re-reading it. "
                          "A re-read after context compaction or an outside change is legitimate.",
        "instruction": "Reuse file contents already read in this session; re-read a file only after it changed "
                       "or after the context was compacted.",
    },
    "oversized_output": {
        "category": "context", "classification": "suspected_waste",
        "description": "A recorded tool result exceeded the source's size threshold. Later requests may include it.",
        "recommendation": "Narrow searches, page through large files and filter or summarize command output "
                          "before it reaches the context.",
        "instruction": "Keep tool output small: bound searches and reads to the needed range and filter noisy "
                       "command output; save large logs to a file and read only the relevant part.",
    },
    "long_turn": {
        "category": "workflow", "classification": "observation",
        "description": f"A single user turn needed more than {LONG_TURN_CALLS} tool calls.",
        "recommendation": "Check whether the task was underspecified, the agent explored too broadly, "
                          "or a loop went unnoticed. Large legitimate tasks also produce long turns.",
    },
    "collection_gap": {
        "category": "tooling", "classification": "unverifiable_outcome",
        "description": "The collector recorded rejected or missing telemetry.",
        "recommendation": "Check adapter compatibility, message limits and local storage health. "
                          "Do not infer task failure or successful validation from missing telemetry.",
    },
}
EXPORT_RULES = {
    "repeated_source_range": ("A bounded read returned only nonblank source lines returned earlier in this turn.",
                              "Check whether prior output was still available before re-reading the range."),
    "overlapping_source_results": ("At least two, and at least half, of a search result's visible source lines matched earlier output.",
                                   "Check what new information the search supplied; overlap alone does not show waste."),
    "full_read_after_targeted": ("A whole-file read included a path already seen in a targeted read or search.",
                                 "Check whether a missing implementation boundary or caller warranted expanding the read."),
    "overlapping_inventories": ("One visible file inventory contained all paths from another in the same turn.",
                                "Check whether broadening or narrowing the inventory answered an open question."),
    "repeated_git_probe": ("The same Git subcommand returned identical visible output again.",
                           "Check whether different flags established something new; a post-edit check is different."),
}
RULES.update({rule: {"category": "context", "classification": "observation", "description": description,
                     "recommendation": recommendation} for rule, (description, recommendation) in EXPORT_RULES.items()})


def reference(event):
    result = {key: event[key] for key in ("installation_id", "provider", "repository_id", "session_id", "event_id")}
    if item := event.get("local", {}).get("trace_item"):
        result["trace_item"] = item
    return result


def issue_id(repo, rule, command):
    return "ISSUE-" + fingerprint(f"{repo}:{rule}:{command}")[:16]


def incident_unit(rule):
    return ("results" if rule == "oversized_output" else "events"
            if rule in ("permission_friction", "collection_gap") else "calls")


def analyze(events, *, account=False, output_unit=None, group_examples=False, incident_issue=None):
    calls, terminal, auxiliary = {}, {}, defaultdict(list)
    for event in events:
        key = tuple(event.get(field) for field in ("installation_id", "provider", "repository_id", "session_id"))
        call = (*key, event.get("span_id", event["event_id"]))
        kind = event["event_type"]
        if kind == "tool.started":
            calls[call] = event.get("tool", {})
        elif kind in ("tool.completed", "tool.failed"):
            terminal[call] = {**event, "tool": {**calls.get(call, {}), **event.get("tool", {})}}
        elif kind in ("permission.requested", "collector.gap"):
            auxiliary[(kind, key)].append(event)
    groups, attempts, reads, turns = defaultdict(list), defaultdict(list), defaultdict(set), defaultdict(list)
    for event in terminal.values():
        tool = event.get("tool", {})
        repo = event["repository_id"]
        session = (event["installation_id"], event["provider"], event["session_id"])
        command = tool.get("command_fingerprint")
        failed = event["event_type"] == "tool.failed" or tool.get("outcome") == "failure"
        missing = tool.get("error_family") == "missing_executable" or (tool.get("name") == "Bash" and tool.get("exit_code") == 127)
        if missing and (failed or tool.get("outcome") == "unknown"):
            groups[(repo, "missing_executable", command)].append(event)
        if command:
            attempts[(repo, session, command)].append(event)
        path, target = (repo, session, tool.get("path_fingerprint")), tool.get("target_fingerprint")
        if tool.get("name") in ("Edit", "Write"):
            reads.pop(path, None)
        elif target and not failed:
            if target in reads[path]:
                groups[(repo, "repeated_read", None)].append(event)
            reads[path].add(target)
        if tool.get("output_bytes", 0) > OVERSIZED_LIMIT:
            groups[(repo, "oversized_output", None)].append(event)
        for rule in event.get("local", {}).get("retrieval_signals", ()):
            if rule in EXPORT_RULES:
                groups[(repo, rule, None)].append(event)
        if event.get("turn_id"):
            turns[(repo, session, event["turn_id"])].append(event)
    for (repo, _, _), calls in turns.items():
        if len(calls) > LONG_TURN_CALLS:
            groups[(repo, "long_turn", None)].extend(calls)
    for (repo, _, command), history in attempts.items():
        failures = []
        for event in history:
            if event["tool"].get("outcome") == "success":
                failures = []
            elif event["event_type"] == "tool.failed" or event["tool"].get("outcome") == "failure":
                failures.append(event)
        if len(failures) >= 3:
            groups[(repo, "repeated_command_failure", command)].extend(failures)
    for (kind, key), evidence in auxiliary.items():
        if kind == "collector.gap" or len(evidence) >= 3:
            rule = "collection_gap" if kind == "collector.gap" else "permission_friction"
            groups[(key[2], rule, None)].extend(evidence)
    if account:
        by_rule = defaultdict(dict)
        for (repo, rule, _), evidence in groups.items():
            by_rule[rule].setdefault(repo, []).extend(evidence)
        for rule, workspaces in by_rule.items():
            if len(workspaces) > 1:
                groups[(ACCOUNT, rule, None)] = [row for evidence in workspaces.values() for row in evidence]
    findings = []
    for (repo, rule, command), evidence in sorted(groups.items(), key=lambda item: str(item[0])):
        spec = RULES[rule]
        sessions = {(row["installation_id"], row["provider"], row["session_id"]) for row in evidence}
        identified_turns = {(row["installation_id"], row["provider"], row["session_id"], row["turn_id"])
                            for row in evidence if row.get("turn_id")}
        issue = issue_id(repo, rule, command)
        measured = cost(evidence)
        suggestions = ([{"target": "account", "change": spec["recommendation"], "incidents": len(evidence),
                         "tokens": measured["tokens"]}] if repo == ACCOUNT else suggest(rule, evidence))
        if repo != ACCOUNT:
            for suggestion in suggestions:
                label, event = suggestion.pop("_group")
                if group_examples:
                    suggestion.update(group=label, example=reference(event))
        findings.append({
            "issue_id": issue, "repository_id": repo, "rule": rule,
            **{key: spec[key] for key in ("category", "classification", "description", "recommendation")},
            "command_fingerprint": command, "incidents": len(evidence), "sessions": len(sessions),
            "incident_unit": incident_unit(rule), "affected_turns": len(identified_turns) if identified_turns else None,
            "evidence_without_turn": sum(not row.get("turn_id") for row in evidence),
            **({"output_threshold": {"value": OVERSIZED_LIMIT, "unit": output_unit}} if rule == "oversized_output" else {}),
            "cost": measured,
            "providers": sorted({row["provider"] for row in evidence}),
            "suggestions": suggestions,
            "evidence": [reference(row) for row in evidence],
            "task_outcome": "unknown", "coverage": "metadata_only",
            "eligible_for_draft": repo != ACCOUNT and "instruction" in spec and len(evidence) >= 3 and len(sessions) >= 2,
            "limitations": list(LIMITATIONS),
        })
        if issue == incident_issue:
            findings[-1]["incident_details"] = [{
                "reference": reference(row), "turn_id": row.get("turn_id"),
                "tool": {"name": row["tool"]["name"], "family": row["local"]["family"]},
                **row["inspection"],
            } for row in evidence]
    return sorted(findings, key=lambda row: -(row["cost"]["tokens"] or 0))


def cost(evidence):
    """Tokens of the replies that issued these calls and time until the next call; None when unmeasured."""
    totals = {}
    for key in ("tokens", "seconds"):
        values = [row["tool"][key] for row in evidence if key in row.get("tool", {})]
        totals[key] = round(sum(values), 1) if values else None
    return totals


def usage(tokens):
    return "associated usage unknown" if tokens is None else f"{tokens:,} associated reply tokens"


def markdown(findings, total_tokens=None, *, transcript=False):
    lines = ["# Diagnosis and recommendations", "", "Local deterministic signals; task correctness remains unknown.", ""]
    if findings:
        lines.extend(["Rules can overlap; account-wide rollups repeat repository evidence. Do not add these counts.", ""])
        if transcript:
            lines.extend(["Associated reply usage is assigned once, to the first call of a batch. "
                          "It is not output size, downstream context cost, or recoverable savings. "
                          "Usage and tool-step times sum recorded measurements only.", ""])
    ranked = sorted(((row, finding) for finding in findings for row in finding["suggestions"]),
                    key=lambda pair: (-(pair[0]["tokens"] or 0), -pair[0]["incidents"]))
    if ranked:
        lines.extend(["## Suggested fixes", ""])
        lines.extend(f"- [{row['target']}] {row['change']} ({usage(row['tokens'])}, "
                     f"flagged {finding['incident_unit']}: {row['incidents']}"
                     + (f" in {row['turns']} long turn{'s' * (row['turns'] != 1)}" if "turns" in row else "")
                     + f"; {finding['rule']}, {scope(finding)})"
                     for row, finding in ranked[:SUGGESTION_LINES])
        if len(ranked) > SUGGESTION_LINES:
            lines.append(f"- and {len(ranked) - SUGGESTION_LINES} more (use --format json)")
        lines.append("")
    for finding in findings:
        threshold = finding.get("output_threshold")
        description = finding["description"]
        if threshold and threshold["unit"]:
            description = (f"A recorded tool result exceeded {threshold['value']:,} {threshold['unit']}. "
                           "Later requests may include it.")
        turns = finding["affected_turns"]
        missing = finding["evidence_without_turn"]
        session_label = "session buckets (may include unknown)" if finding["rule"] == "collection_gap" else "affected sessions"
        lines.extend([f"## {finding['issue_id']}: {finding['rule']}", "",
                      description, "", finding["recommendation"], "",
                      f"Evidence scope: {scope(finding)}. "
                      f"Flagged {finding['incident_unit']}: {finding['incidents']}; {session_label}: {finding['sessions']}; "
                      f"identified affected turns: {'unknown' if turns is None else turns}"
                      + (f" (evidence events without turn identity: {missing})" if missing else "") + ". "
                      f"Classification: {finding['classification']}. Draft eligible: {finding['eligible_for_draft']}.", ""])
        tokens, seconds = finding["cost"]["tokens"], finding["cost"]["seconds"]
        share = f" ({tokens / total_tokens:.1%} of reported scan usage)" if tokens is not None and total_tokens else ""
        duration = "tool-step time unknown" if seconds is None else f"{seconds / 60:.1f} min of tool steps"
        lines.extend([f"Measurements: {usage(tokens)}{share}; {duration}.", ""])
        if (denominator := finding.get("rate_denominator")) and denominator["tool_calls"]:
            rate = finding["incidents"] * 1000 / denominator["tool_calls"]
            lines.extend([f"Rate: {rate:.1f} flagged {finding['incident_unit']} per 1k {denominator['scope']} "
                          f"tool calls (denominator: {denominator['tool_calls']:,}).", ""])
        lines.append("Evidence:")
        evidence = finding["evidence"]
        lines.extend(f"- {row['provider']}/{row['session_id']}/{row.get('trace_item', row['event_id'])}"
                     for row in evidence[:EVIDENCE_LINES])
        if len(evidence) > EVIDENCE_LINES:
            lines.append(f"- and {len(evidence) - EVIDENCE_LINES} more (use --format json)")
        lines.extend(["", *finding["limitations"], ""])
    if not findings:
        lines.append("No supported signals found. Missing telemetry is not proof of success.")
    return "\n".join(lines) + "\n"


def scope(finding):
    repo = finding["repository_id"]
    if finding.get("rate_denominator", {}).get("scope") == "saved-export":
        return "saved export (repository unknown)"
    return ACCOUNT if repo == ACCOUNT else f"repository {repo[:12]}"
