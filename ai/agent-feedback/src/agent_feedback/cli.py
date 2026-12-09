"""Local transcript diagnosis and opt-in hook collection."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

from . import diagnosis, exec_trace, inspection, scan, screening
from .hooks import MAX_MESSAGE_BYTES, PROVIDERS, normalize, repository_id
from .remediation import ProposalError, propose
from .report import markdown, summarize
from .repository import identity, in_scope, root
from .storage import Store


def parser():
    root = argparse.ArgumentParser(prog="agent-feedback")
    root.add_argument("--state-dir", type=Path, default=Path.home() / ".local/state/agent-feedback")
    commands = root.add_subparsers(dest="command", required=True)
    for name in ("collect", "ingest"):
        command = commands.add_parser(name)
        command.add_argument("--provider", choices=PROVIDERS, required=True)
        command.add_argument("--repository", required=True, help="canonical remote plus owner scope; stored as a hash")
        command.add_argument("--mode", choices=("off", "metadata"), default="off")
        if name == "collect":
            command.add_argument("--cursor", help="stable delivery ID if supplied by the source")
            command.add_argument("--scope-root", type=Path, help="ignore hooks outside this opted-in Git worktree")
        else:
            command.add_argument("--source-id", required=True, help="stable unique ID for this immutable hook JSONL export")
    commands.add_parser("report").add_argument("--format", choices=("markdown", "json"), default="markdown")
    evidence = commands.add_parser("locate", help="locate one private native transcript evidence reference")
    evidence.add_argument("ref", metavar="REF", help="provider/session/event or a full evidence JSON object")
    evidence.add_argument("--transcript", type=Path, metavar="PATH", help="read only this native JSONL transcript")
    show = commands.add_parser("show", help="inspect one exact transcript issue")
    show.set_defaults(hooks=False, details=False)
    show.add_argument("issue", metavar="ISSUE-ID")
    show.add_argument("--incidents", action="store_true", help="list every flagged incident")
    show.add_argument("--format", choices=("compact", "json"), default="compact")
    show.add_argument("--color", choices=("auto", "always", "never"), default="auto")
    show.add_argument("--repo", type=Path, help="limit native analysis to this Git repository")
    source = show.add_mutually_exclusive_group()
    source.add_argument("--since", type=datetime.fromisoformat, metavar="DATE", help="native transcript lower cutoff")
    source.add_argument("--from-report", type=Path, metavar="PATH", help="read existing native transcript scan/analyze JSON")
    for name in ("scan", "analyze", "propose"):
        command = commands.add_parser(name)
        if name == "scan":
            command.set_defaults(hooks=False, repo=None, repository=None)
            command.add_argument("--exec-trace", action="append", type=Path, metavar="PATH",
                                 help="scan a saved Codex exec --json file or directory instead of local profiles")
            command.add_argument("--repair-candidates", action="store_true",
                                 help="show unverified interpreter-form candidates from --exec-trace")
            command.add_argument("--coverage-sessions", action="store_true",
                                 help="include private session reconciliation rows (transcript JSON only)")
            source = command
        else:
            command.add_argument("--repo", type=Path, help="limit to this Git repository; required for transcript patches")
            command.add_argument("--repository", help="explicit identity used during hook collection (requires --hooks)")
            source = command.add_mutually_exclusive_group()
            source.add_argument("--hooks", action="store_true", help="use retained hook data for one repository instead")
        source.add_argument("--since", type=datetime.fromisoformat, metavar="DATE",
                            help="only transcript calls from this ISO date or time on (local time unless an offset is given)")
        command.add_argument("--details", action="store_true",
                             help="name executables, subcommands and file paths in transcript suggestions; never stored")
        if name == "propose":
            command.add_argument("--issue", required=True)
            command.add_argument("--format", choices=("patch", "json"), help="default: advisory text or repository patch")
        else:
            command.add_argument("--format", choices=("markdown", "json", "compact"), default="markdown")
            command.add_argument("--color", choices=("auto", "always", "never"), default="auto",
                                 help="compact output styling (auto: supported terminal without NO_COLOR)")
    return root


def bounded_lines(stream):
    while True:
        raw = stream.readline(MAX_MESSAGE_BYTES + 1)
        if not raw:
            return
        oversized = len(raw) > MAX_MESSAGE_BYTES
        if oversized:
            while raw and not raw.endswith(b"\n"):
                raw = stream.readline(MAX_MESSAGE_BYTES + 1)
            yield b" " * (MAX_MESSAGE_BYTES + 1)
        else:
            yield raw


def workflow(args):
    show = args.command == "show"
    if show and args.from_report is not None:
        finding, window = inspection.load(args.from_report, args.issue)
        return inspection.display(args, finding, window, source="report")
    repo = root(args.repo or Path.cwd()) if args.repo or args.hooks else None
    exports = getattr(args, "exec_trace", None)
    coverage = contributors = selected = denominator = None
    compact = not show and args.format == "compact"
    if exports:
        labels, stats = {}, dict(source=exec_trace.SOURCE, transcripts=0, tool_calls=0, seconds=None,
                                 command_executions=0, completed_turns=0,
                                 usage_coverage=dict.fromkeys(exec_trace.COST_FIELDS, 0),
                                 **dict.fromkeys(exec_trace.COST_FIELDS, 0))
        findings = diagnosis.analyze(exec_trace.events(exports, labels, stats), output_unit="UTF-8 bytes",
                                     group_examples=compact)
        for finding in findings:
            finding["eligible_for_draft"] = False
        for key, count in stats["usage_coverage"].items():
            if not count or count != stats["completed_turns"]:
                stats[key] = None
        total, cached, output = (stats[key] for key in exec_trace.COST_FIELDS)
        stats["tokens"] = total + output if total is not None and output is not None else None
        stats["uncached_input_tokens"] = total - cached if total is not None and cached is not None and cached <= total else None
    elif args.hooks:
        labels, stats = {}, {}
        selected = repository_id(identity(repo, args.repository))
        store = Store(args.state_dir)
        try:
            findings = diagnosis.analyze((event for event in store.events() if event["repository_id"] == selected),
                                         group_examples=compact)
        finally:
            store.close()
    else:
        labels, stats = {}, dict(transcripts=0, tool_calls=0, tokens=None, seconds=None,
                                 measured_replies=0, timed_calls=0)
        repo_calls = Counter()
        if args.command == "scan" or compact:
            coverage, contributors = {"normalization_gaps": Counter()}, defaultdict(Counter)
        since = args.since.timestamp() if args.since else None
        incident_issue = args.issue if show and args.incidents else None
        events = scan.events(Path.home(), labels, stats, repo_calls, args.details, since, coverage, contributors,
                             incident_metadata=incident_issue is not None)
        if repo is not None:
            selected = repository_id(scan.repository(str(repo)))
            events = (event for event in events if event["repository_id"] == selected)
        findings = diagnosis.analyze(events, account=repo is None, output_unit=scan.OUTPUT_UNIT,
                                     group_examples=compact or show, incident_issue=incident_issue)

    if not args.hooks and args.command in ("scan", "analyze", "show"):
        scope, total = ("saved-export", stats["tool_calls"]) if exports else (
            ("repository", repo_calls[selected]) if repo is not None else ("account-wide", stats["tool_calls"]))
        denominator = {"scope": scope, "tool_calls": total}
        for finding in findings:
            finding["rate_denominator"] = denominator
    if show:
        return inspection.display(args, inspection.select(findings, args.issue),
                                  {"since": args.since.isoformat() if args.since else None})

    if coverage is not None:
        scan.finish_coverage(coverage, contributors, repo_calls, findings, getattr(args, "coverage_sessions", False))
        if stats["seconds"] is not None:
            stats["seconds"] = round(stats["seconds"], 1)
        stats.update(since=args.since.isoformat() if args.since else None, coverage=coverage)

    if args.command == "scan" and args.repair_candidates:
        from . import repair
        stats["repair_candidates"] = repair.candidates(exports)
    if compact:
        print(screening.compact(findings, stats, labels if args.command == "scan" else {},
                                since=stats.get("since"), repository=selected,
                                source="hooks" if args.hooks else "export" if exports else "transcripts",
                                denominator=denominator, color=screening.use_color(args.color, sys.stdout),
                                width=screening.terminal_width(sys.stdout)), end="")
        if getattr(args, "repair_candidates", False):
            print(repair.markdown(stats["repair_candidates"]))
    elif args.command == "scan":
        if args.format == "json":
            print(json.dumps({**stats, "repositories": labels, "findings": findings}, indent=2))
        else:
            window = f" since {stats['since']}" if args.since else ""
            usage = ("Reported usage unknown" if stats["tokens"] is None else
                     f"{stats['tokens']:,} reported {'completed-turn' if exports else 'reply'} tokens")
            duration = ("tool-step time unknown" if stats["seconds"] is None else
                        f"{stats['seconds'] / 3600:.1f} h of recorded tool steps")
            files = (f"Recognized export threads: {stats['transcripts']}" if exports else
                     f"Admitted transcript files: {coverage['admitted_files']} of {coverage['discovered_files']} discovered{window}")
            sessions = ("" if exports else
                        f"\nSession coverage: {coverage['recognized_sessions']} recognized, "
                        f"{coverage['contributing_sessions']} with eligible calls, "
                        f"{coverage['sessions_with_findings']} with findings. See JSON for coverage gaps.\n")
            print(diagnosis.markdown(findings, None if exports else stats["tokens"], transcript=not exports)
                  + f"\n{files}. {'Recognized completed items' if exports else 'Eligible calls'}: {stats['tool_calls']:,}. "
                  f"{usage}; {duration}.\n{sessions}\nRepositories:\n"
                  + "".join(f"- {key[:12]}: {value}\n" for key, value in sorted(labels.items(), key=lambda item: item[1])),
                  end="")
            if args.repair_candidates:
                print(repair.markdown(stats["repair_candidates"]))
    elif args.command == "analyze":
        print(json.dumps(findings, indent=2) if args.format == "json" else diagnosis.markdown(findings, transcript=not args.hooks))
    else:
        finding = next((row for row in findings if row["issue_id"] == args.issue), None)
        if finding is None:
            raise ProposalError("Issue not found in the selected evidence; check the issue ID, source, cutoff and repository.")
        if finding["repository_id"] == diagnosis.ACCOUNT:
            if args.format == "patch":
                raise ProposalError("Account-wide recommendations do not produce patches.")
            print(json.dumps(finding, indent=2) if args.format == "json" else diagnosis.markdown([finding], transcript=True).rstrip())
        else:
            if repo is None:
                raise ProposalError("Pass --repo to target a Git repository for this patch.")
            proposal = propose(repo, finding)
            print(json.dumps(proposal, indent=2) if args.format == "json" else proposal["patch"], end="\n" if args.format == "json" else "")
    return 0


def main(argv=None):
    command_line = parser()
    args = command_line.parse_args(argv)
    if args.command == "show" and args.from_report is not None and args.repo is not None:
        command_line.error("--from-report does not support --repo")
    if getattr(args, "exec_trace", None) and (args.since or args.details):
        command_line.error("--exec-trace does not support --since or --details")
    if args.command == "scan" and args.repair_candidates and not args.exec_trace:
        command_line.error("--repair-candidates requires --exec-trace")
    if args.command == "scan" and args.coverage_sessions and (args.exec_trace or args.format != "json"):
        command_line.error("--coverage-sessions requires transcript scan --format json")
    if args.command in ("scan", "analyze", "propose"):
        if args.repository and not args.hooks:
            command_line.error("--repository requires --hooks")
        if args.details and args.hooks:
            command_line.error("--details is only available for transcripts")
    if args.command in ("collect", "ingest") and args.mode == "off":
        return 0
    if args.command == "locate":
        from .locate import LocateError, locate
        try:
            print(json.dumps(locate(args.ref, args.transcript, Path.home()), indent=2))
            return 0
        except LocateError as error:
            print(f"agent-feedback: {error}", file=sys.stderr)
        except (OSError, ValueError, RecursionError):
            print("agent-feedback: cannot read or validate the native transcript.", file=sys.stderr)
        return 1
    store = None
    try:
        if args.command == "collect":
            raw = sys.stdin.buffer.read(MAX_MESSAGE_BYTES + 1)
            if args.scope_root and (len(raw) > MAX_MESSAGE_BYTES or not in_scope(raw, args.scope_root)):
                return 0
        elif args.command in ("scan", "analyze", "propose", "show"):
            return workflow(args)
        store = Store(args.state_dir)
        if args.command == "report":
            rows = summarize(store.events())
            print(json.dumps(rows, indent=2) if args.format == "json" else markdown(rows), end="\n")
        elif args.command == "collect":
            event = normalize(raw, args.provider, args.repository, store.installation_id, args.cursor)
            store.append(event)
        else:
            for offset, raw in enumerate(bounded_lines(sys.stdin.buffer)):
                cursor = f"{args.source_id}:{offset}"
                store.append(normalize(raw, args.provider, args.repository, store.installation_id, cursor))
        return 0
    except (ProposalError, inspection.InspectionError) as error:
        print(f"agent-feedback: {error}", file=sys.stderr)
        return 1
    except (OSError, sqlite3.Error, ValueError, RecursionError, subprocess.SubprocessError):
        print("agent-feedback: local command failed; telemetry may be missing. "
              "Check state permissions and repository identity (--repository if origin is unavailable).", file=sys.stderr)
        return 0 if args.command == "collect" else 1
    finally:
        if store is not None:
            store.close()
