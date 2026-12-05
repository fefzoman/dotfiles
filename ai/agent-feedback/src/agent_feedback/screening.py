"""Compact presentation of existing diagnostic findings and coverage."""

from collections import defaultdict

from .diagnosis import ACCOUNT
from .storage import RETENTION_DAYS

EXCLUSIONS = ("files_before_cutoff", "duplicate_calls", "calls_before_cutoff", "calls_without_timestamp")
GAPS = ("invalid_records", "uninspected_lines", "unhandled_records", "invalid_call_ids", "invalid_arguments",
        "unmatched_results", "calls_without_result", "calls_without_turn", "calls_without_session")


def count(value):
    return "unknown" if value is None else f"{value:,}"


def compact(findings, stats, labels, *, since=None, repository=None, source="transcripts", denominator=None):
    coverage = stats.get("coverage")
    by_repo = defaultdict(list)
    for finding in findings:
        if finding["repository_id"] != ACCOUNT:
            by_repo[finding["repository_id"]].append(finding)
    scope = f"repository {repository[:12]}" if repository else "account-wide"
    if source == "export":
        scope = "saved export (repository unknown)"
    window = (f"from {since} (no fixed end)" if since else "no cutoff")
    if source == "hooks":
        window = f"retained hook events (up to {RETENTION_DAYS} days)"
    elif source == "export":
        window = "supplied saved export"
    lines = ["# Operational screening", f"Scope: {scope}; window: {window}."]
    if coverage is not None:
        lines.append(f"Account transcript coverage: {coverage['discovered_files']:,} discovered, "
                     f"{coverage['admitted_files']:,} admitted; sessions: {coverage['recognized_sessions']:,} recognized, "
                     f"{coverage['contributing_sessions']:,} contributing"
                     + ("." if repository else f", {coverage['sessions_with_findings']:,} with findings."))
        lines.append(f"Account eligible calls: {stats['tool_calls']:,}; recorded reply tokens: {count(stats['tokens'])} "
                     f"({stats['measured_replies']:,} measured replies); recorded tool-step seconds: {count(stats['seconds'])}.")
        observed = [f"{field.replace('_', ' ')}: {coverage[field]:,}"
                    for field in EXCLUSIONS + GAPS if coverage.get(field)]
        observed.extend(f"normalization {reason.replace('_', ' ')}: {total:,}"
                        for reason, total in sorted(coverage["normalization_gaps"].items()))
        lines.append("Account exclusions/gaps: " + ("; ".join(observed) or "none observed") + ".")
        if unlinked := coverage["unlinked_finding_sessions"]:
            lines.append(f"Unlinked finding session buckets in scope: {unlinked:,}.")
    elif source == "export":
        lines.append(f"Export: {stats['transcripts']:,} recognized threads; {stats['tool_calls']:,} completed items; "
                     f"{stats['completed_turns']:,} completed turns; recorded tokens: {count(stats['tokens'])}.")
        lines.append("Native transcript coverage is unknown for saved exports.")
    else:
        lines.append("Transcript coverage, eligible calls and recorded reply usage are unknown for retained hooks.")

    repos = coverage["repositories"] if coverage is not None else {}
    selected = [repository] if repository else dict.fromkeys((*by_repo, *repos))
    if denominator:
        lines.append(f"Rate denominator: {denominator['tool_calls']:,} {denominator['scope']} tool calls.")
    divisor = denominator["tool_calls"] if denominator else 0
    if threshold := next((row["output_threshold"] for row in findings if "output_threshold" in row), None):
        lines.append(f"Oversized results exceed {threshold['value']:,} {threshold['unit']}.")
    for repo in selected:
        label = labels.get(repo, repo[:12])
        totals = repos.get(repo)
        summary = (f" — {totals['eligible_calls']:,} eligible calls; {totals['contributing_sessions']:,} contributing "
                   f"sessions, {totals['sessions_with_findings']:,} with findings") if totals else ""
        lines.extend(["", f"## {label if label.isprintable() else ascii(label)}{summary}"])
        for row in by_repo[repo]:
            sessions = "session buckets" if row["rule"] == "collection_gap" else "affected sessions"
            missing = row["evidence_without_turn"]
            turns = count(row["affected_turns"]) + (f" ({missing:,} events without turn identity)" if missing else "")
            cost = row["cost"]
            rate = f"; {row['incidents'] * 1000 / divisor:.1f}/1k" if divisor else ""
            lines.append(f"- {row['issue_id']} {row['rule']} [{row['classification']}]: "
                         f"{row['incidents']:,} flagged {row['incident_unit']}; "
                         f"{row['sessions']:,} {sessions}; affected turns: {turns}; "
                         f"associated tokens: {count(cost['tokens'])}; tool-step seconds: {count(cost['seconds'])}{rate}.")
            for group in row["suggestions"]:
                if example := group.get("example"):
                    ref = f"{example['provider']}/{example['session_id'][:12]}/{example.get('trace_item', example['event_id'][:12])}"
                    group_label = group["group"]
                    lines.append(f"  - {group_label if group_label.isprintable() else ascii(group_label)} "
                                 f"({group['incidents']:,}): private ref {ref}")
        if not by_repo[repo]:
            lines.append("No supported findings.")
    if not selected:
        lines.append("No supported findings.")
    lines.extend(["", "Flags can overlap; account rollups are omitted. Missing telemetry does not establish success.",
                  "Associated tokens are issuance-reply usage (first call in a batch), not output size, later cost, or savings.",
                  "Locate the issue ID in detailed Markdown or JSON for full evidence. Keep private reference prefixes local."])
    return "\n".join(lines) + "\n"
