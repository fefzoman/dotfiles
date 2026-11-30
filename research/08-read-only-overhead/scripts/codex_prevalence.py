"""Phase 6: prevalence of `??` sessions among local Codex sessions, aggregates only.

`??` (ai/install.sh) runs `codex --ask-for-approval never exec --model gpt-6-sol
-c model_reasoning_effort="medium" --sandbox read-only --skip-git-repo-check`.
Markers read from rollouts: session_meta originator and the first turn_context's model, effort, sandbox
and approval policy (enums only). No prompts, paths or session IDs are emitted.
"""
import importlib.machinery
import importlib.util
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "prevalence.json"
loader = importlib.machinery.SourceFileLoader("token_profiler", str(ROOT / "ai/token-profiler/token-profiler"))
tp = importlib.util.module_from_spec(importlib.util.spec_from_loader("token_profiler", loader))
sys.modules["token_profiler"] = tp  # dataclasses resolve their module through sys.modules
loader.exec_module(tp)


def sandbox_mode(policy):
    if isinstance(policy, dict):
        return str(policy.get("type") or policy.get("mode") or "other")
    return str(policy) if policy else "unrecorded"


def markers(path):
    meta, context = {}, None
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if '"session_meta"' not in line and '"turn_context"' not in line:
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            payload = record.get("payload") or {}
            if record.get("type") == "session_meta" and not meta:
                meta = {"originator": str(payload.get("originator") or "unrecorded")}
            elif record.get("type") == "turn_context" and context is None:
                context = {"model": str(payload.get("model") or "unrecorded"),
                           "effort": str(payload.get("reasoning_effort") or payload.get("effort") or "unrecorded"),
                           "sandbox": sandbox_mode(payload.get("sandbox_policy") or payload.get("sandbox")),
                           "approval": str(payload.get("approval_policy") or "unrecorded")}
            if meta and context:
                break
    return {**{"originator": "unrecorded"}, **meta, **(context or {"model": "unrecorded", "effort": "unrecorded",
                                                                  "sandbox": "unrecorded", "approval": "unrecorded"})}


def is_qq(m):
    return (m["originator"] == "codex_exec" and m["sandbox"] == "read-only" and m["model"] == "gpt-6-sol"
            and m["effort"] == "medium")


def summary(group, total):
    if not group:
        return None
    return {"sessions": len(group), "responses_median": statistics.median(r["calls"] for r in group),
            "input_per_response_median": round(statistics.median(r["input"] / r["calls"] for r in group)),
            "share_of_total_input": round(sum(r["input"] for r in group) / total, 4)}


profile = tp.profile_for("codex")
rows = []
for path in tp.discover_sessions(profile, include_archived=True):
    try:
        report = tp.analyze_profile_session(path, profile, keep_calls=False)
    except Exception:  # noqa: BLE001 - count unreadable rollouts, never print them
        rows.append({"unreadable": True})
        continue
    if report.model_calls:
        rows.append({**markers(path), "calls": report.model_calls, "input": report.total.input_tokens})
good = [r for r in rows if "unreadable" not in r]
total = sum(r["input"] for r in good)
qq = [r for r in good if is_qq(r)]
exec_read_only = [r for r in good if r["originator"] == "codex_exec" and r["sandbox"] == "read-only"]
report = {"source": "token-profiler codex (repository copy, sessions + archived) + rollout enums",
          "sessions": len(good), "unreadable": len(rows) - len(good),
          "originators": dict(Counter(r["originator"] for r in good)), "sandboxes": dict(Counter(r["sandbox"] for r in good)),
          "qq_markers": "originator codex_exec + sandbox read-only + model gpt-6-sol + effort medium",
          "qq": summary(qq, total), "exec_read_only_any_model": summary(exec_read_only, total),
          "all": summary(good, total)}
report["observable"] = bool(qq)
OUT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=1))
