"""Snapshot-bound engineering checkpoints for an opted-in evidence session."""

import hashlib
import json
from pathlib import PurePosixPath

from evidence_state import StateError
from evidence_verify import EXPLICIT_ESCALATION


STAGES = ("pre-edit", "pre-verify", "complete")
KINDS = ("bugfix", "feature", "refactor", "read-only")
FIELDS = {
    "pre-edit": ("kind objective acceptance claim coverage unresolved evidence callers targets rationale preserves verification",
                 "acceptance unresolved evidence callers targets"),
    "pre-verify": ("scope verification findings unresolved", "unresolved"),
    "complete": ("acceptance limitations unresolved", "limitations unresolved"),
}


def assessment(stage, raw):
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError):
        raise StateError("Expected a JSON assessment object in --record.", 2) from None
    if not isinstance(data, dict):
        raise StateError("Expected a JSON assessment object in --record.", 2)
    fields, lists = map(str.split, FIELDS[stage])
    if stage == "pre-edit" and data.get("kind") == "read-only":
        fields = [field for field in fields if field not in ("targets", "rationale", "preserves", "verification")]

    def prose(value):
        return isinstance(value, str) and bool(value.strip()) and "\0" not in value

    if set(data) != set(fields):
        raise StateError("Assessment fields: " + ", ".join(fields), 2)
    for key, value in data.items():
        if key in lists:
            valid = isinstance(value, list) and all(prose(item) for item in value)
        elif key == "findings":
            valid = isinstance(value, dict) and all(prose(item) for item in value.values())
        elif key == "kind":
            valid = value in KINDS
        else:
            valid = prose(value)
        if not valid:
            raise StateError(f"Invalid assessment field: {key}.", 2)
    for name in data.get("targets", []):
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or name == "." or name != path.as_posix():
            raise StateError("Targets must be exact worktree-relative Git paths.", 2)
    return data


def findings(info):
    return ({f"path:{row['path']}" for row in info["changes"]
             if row["kind"] in ("added", "untracked", "renamed", "deleted") or row["attribution"] == "overlap"}
            | {f"risk:{risk}" for risk in info["escalations"]})


def evidence_context(state):
    last = state["last"]
    context = [sorted(state["evidence"]), sorted(state["relationships"]), last["coverage"], last["gaps"]]
    return [state["snapshot"], hashlib.sha256(json.dumps(context, sort_keys=True).encode()).hexdigest()]


def gate(args, state, before, *, plan, impact, stable, budget, encode):
    stage, raw = args.stage, args.record
    workflow = state.setdefault("workflow", {})
    fingerprint = before["fingerprint"]
    discovery = workflow.get("pre-edit", {})
    start = discovery.get("assessment", {})
    kind = start.get("kind")
    blockers, summary = [], {}

    def block(code, action, ref=None):
        row = {"code": code, "action": action}
        if ref is not None:
            row["ref"] = ref[:1000]
            if len(ref) > 1000:
                row["truncated"] = True
        blockers.append(row)

    def record(basis, data):
        entry = {"basis": basis, "assessment": data, "provenance": "agent"}
        old = workflow.get(stage, {})
        if any(old.get(key) != value for key, value in entry.items()):
            for downstream in STAGES[STAGES.index(stage) + 1:]:
                workflow.pop(downstream, None)
            workflow[stage] = entry
        return workflow[stage]

    data = assessment(stage, raw) if raw is not None else workflow.get(stage, {}).get("assessment")
    if stage == "pre-edit" and data is not None:
        if kind is not None and kind != data["kind"]:
            raise StateError("Task kind is fixed for an enrolled session.", 2)
        kind = data["kind"]

    if stage == "pre-edit" or kind == "read-only":
        evidence = state["evidence"]
        context = evidence_context(state)
        if stage == "pre-edit" and raw is not None:
            discovery = record(context, data)
            start = data
        if not start:
            block("ASSESSMENT_MISSING", "Record the task, source evidence and caller assessment at pre-edit.")
        else:
            if state["snapshot"] != fingerprint or discovery["basis"] != context:
                block("EVIDENCE_STALE", "Refresh evidence with expand if stale, then record pre-edit again.")
            refs = set(start["evidence"])
            callers = set(start["callers"])
            if not start["acceptance"] or not refs or (kind != "read-only" and not start["targets"]):
                block("PREREQUISITES_MISSING", "Record acceptance criteria, implementation evidence and applicable targets.")
            for ident in sorted((refs | callers) - evidence.keys()):
                block("EVIDENCE_UNKNOWN", "Use a current evidence ID from this session.", ident)
            covered = {ident for ident in (refs | callers) & evidence.keys()
                       if before["files"].get(evidence[ident]["path"], "")[:1].isdigit()}
            for ident in sorted(((refs | callers) & evidence.keys()) - covered):
                block("EVIDENCE_UNTRACKED_INPUT", "Cite evidence from a fingerprinted file; assess external inputs separately.", ident)
            if not any(evidence[ident]["kind"] in ("definition", "reference") for ident in refs & covered):
                block("SOURCE_MISSING", "Cite the implementation range supporting the claim.")
            linked = {edge["source"] for edge in state["relationships"].values() if edge["target"] in refs
                      and edge["kind"] != "test"}
            linked = {ident for ident in linked
                      if before["files"].get(evidence[ident]["path"], "")[:1].isdigit()}
            if linked and not (callers & linked):
                block("CALLERS_UNREVIEWED", "Cite material caller/reference evidence and assess its coverage.", min(linked))
            if start["unresolved"]:
                block("INVESTIGATION_OPEN", "Resolve material gaps or contradictions and update pre-edit.")
                summary["unresolved"] = start["unresolved"]
            summary.update(objective=start["objective"], claim=start["claim"], evidence=sorted(refs))
        if not workflow.get("started") and state["baseline"]["fingerprint"] != fingerprint:
            block("BASELINE_CHANGED", "The initial checkpoint must precede edits; establish task attribution before starting again.")
        if kind == "read-only" and state["baseline"]["fingerprint"] != fingerprint:
            block("READ_ONLY_CHANGED", "A read-only task cannot account for worktree changes.")
        if kind == "read-only" and stage != "pre-edit" and not discovery.get("ready"):
            block("PRE_EDIT_REQUIRED", "Record the read-only investigation checkpoint first.")
        if stage == "pre-edit" and raw is None and not blockers and not discovery.get("ready"):
            block("PRE_EDIT_REQUIRED", "Record pre-edit on the current evidence snapshot before implementing.")
        if stage == "pre-edit" and raw is not None:
            discovery["ready"] = not blockers
            if not blockers:
                discovery["caller_files"] = {
                    evidence[ident]["path"]: before["files"][evidence[ident]["path"]] for ident in callers | linked
                }
                workflow["started"] = True

    if stage in ("pre-verify", "complete") and kind != "read-only":
        review = workflow.get("pre-verify", {})
        if not discovery.get("ready"):
            block("PRE_EDIT_REQUIRED", "Resolve pre-edit prerequisites before reviewing changes.")
        elif (stage != "pre-verify" or raw is None) and review.get("basis") != fingerprint:
            block("DIFF_REVIEW_REQUIRED", "Review current task-relative impact and record pre-verify.")
        else:
            info = impact()
            actual = {row[key] for row in info["changes"] for key in ("path", "from_path") if key in row}
            for path in sorted(actual - set(start["targets"])):
                block("SCOPE_UNPLANNED", "Justify this path in a renewed pre-edit assessment or remove the task change.", path)
            assessed_snapshot = discovery["basis"][0]
            contract_reasons = info["escalations"].get("shared_contract", [])
            caller_files = discovery.get("caller_files")
            caller_changed = any(before["files"].get(path) != previous
                                 for path, previous in (caller_files or {}).items())
            contract_changed = any(reason != EXPLICIT_ESCALATION for reason in contract_reasons)
            if contract_reasons and (caller_files is None or any(row["attribution"] == "overlap" for row in info["changes"])):
                contract_changed = True
            if (assessed_snapshot == fingerprint and discovery["basis"] != evidence_context(state)
                    or assessed_snapshot != fingerprint and (contract_changed or caller_changed)):
                action = ("Refresh affected contract/caller evidence with expand, then renew pre-edit."
                          if state["snapshot"] != fingerprint else
                          "Review the current contract/caller evidence and renew pre-edit.")
                block("DIAGNOSIS_REVIEW_REQUIRED", action)
            if not actual:
                block("NO_CHANGES", "Implement the planned change before verification.")
            if stage == "pre-verify" and raw is not None:
                review = record(fingerprint, data)
            reviewed = review["assessment"]
            if reviewed["unresolved"]:
                block("DIFF_REVIEW_OPEN", "Resolve recorded scope, contract or complexity concerns.")
                summary["unresolved"] = reviewed["unresolved"]
            for ident in sorted(findings(info) - reviewed["findings"].keys()):
                block("FINDING_UNREVIEWED", "Review and justify this impact finding or change the diff.", ident)
            summary["change_count"] = len(info["changes"])
            if stage == "complete":
                summary.update(claim=start["claim"], evidence=start["evidence"], scope=reviewed["scope"])
            elif raw is None:
                summary["scope"] = reviewed["scope"]
            selection = None
            if not blockers:
                try:
                    selection, policy_gaps = plan(info)
                except StateError as exc:
                    block("POLICY_UNAVAILABLE", str(exc))
            if selection is not None:
                summary.update(policy=selection["policy"], policy_hash=selection["policy_hash"],
                               plan_id=selection["plan_id"])
                summary["impact_gap"] = info["gaps"]
                for gap in policy_gaps:
                    block("POLICY_COVERAGE_MISSING", gap)
                for check in selection["checks"]:
                    if check["required"] and check["status"] != "planned":
                        block("CHECK_NOT_RUNNABLE", check["gap"], check["id"])
                if stage == "pre-verify" and raw is not None:
                    review["plan_id"] = selection["plan_id"] if not blockers else None
                if review.get("plan_id") != selection["plan_id"] and not blockers:
                    block("PLAN_REVIEW_REQUIRED", "Record pre-verify for the current policy, checks and runtime.")
                if stage == "complete" and not blockers:
                    result = state.get("verification", {})
                    if result.get("plan_id") != selection["plan_id"] or result.get("stale"):
                        block("VERIFICATION_MISSING_OR_STALE", "Run verify for the current reviewed plan.")
                    else:
                        outcomes = {check["id"]: check for check in result["checks"]}
                        summary["checks"] = [{k: row[k] for k in ("id", "status", "tests_run", "tests_skipped") if k in row}
                                             for row in outcomes.values()]
                        for check in selection["checks"]:
                            outcome = outcomes.get(check["id"], {}).get("status", "missing")
                            if check["required"] and outcome != "passed":
                                block("REQUIRED_CHECK_NOT_PASSED", f"Resolve {outcome} check; see status for the result.", check["id"])
                        if result["status"] != "verified" and not blockers:
                            block("VERIFICATION_BLOCKED", "Inspect verification results and resolve blockers.")
                elif stage == "pre-verify":
                    summary["checks"] = []
                    for row in selection["checks"]:
                        check = {key: row[key] for key in ("id", "required", "status")}
                        command = {key: row[key] for key in ("argv", "cwd", "timeout_seconds")}
                        check.update(command if len(encode(command)) <= 1000 else {"command_omitted": True})
                        summary["checks"].append(check)

    if stage == "complete" and not blockers:
        basis = [fingerprint, summary.get("plan_id")]
        if raw is not None:
            record(basis, data)
        final = workflow.get("complete", {})
        if final.get("basis") != basis:
            block("ACCEPTANCE_MISSING", "Record the final evidence-backed acceptance assessment and limitations.")
        elif final["assessment"]["unresolved"]:
            block("ACCEPTANCE_OPEN", "Resolve material acceptance blockers before completing.")
            summary["unresolved"] = final["assessment"]["unresolved"]
        else:
            summary.update(acceptance=data["acceptance"], limitations=data["limitations"])
    elif stage == "complete" and raw is not None and start:
        record(None, data)

    status = "blocked" if blockers else (
        "not_applicable" if kind == "read-only" and stage != "complete" else "ready")
    next_action = "resolve_blockers" if blockers else (
        "complete" if status == "not_applicable" else
        {"pre-edit": "implement", "pre-verify": "verify", "complete": "stop"}[stage])
    if raw is not None:
        stable(before)
    result = {"schema_version": 1, "status": status, "gate": stage, "session_id": state["id"],
              "next_action": next_action, "snapshot": fingerprint}
    rows = [{"blocker": row} for row in blockers]
    for key, value in summary.items():
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, str) and len(item) > 1000:
                rows.append({"summary": key, "value": item[:1000], "truncated": True})
            else:
                rows.append({"summary": key, "value": item})
    page = []
    for row in rows[args.offset:]:
        # One row must fit so even very small budgets can page results.
        if page and len(encode(page + [row])) > min(budget, 12000):
            break
        page.append(row)
    return {**result, "items": page, "total": len(rows), "returned": len(page),
            "omitted": len(rows) - len(page), "offset": args.offset,
            "next_offset": args.offset + len(page) if args.offset + len(page) < len(rows) else None}, 3 if blockers else 0
