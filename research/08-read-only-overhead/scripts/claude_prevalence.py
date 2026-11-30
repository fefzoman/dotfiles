"""Phase C6: prevalence of read-only Claude sessions, aggregates only (no prompts, paths or session IDs).

Markers read from transcripts: the first recorded `permissionMode` (an enum) and `entrypoint`.
Allowed-tool restrictions are not recorded in transcripts and are reported as not observable.
"""
import importlib.machinery
import importlib.util
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "claude-prevalence.json"
loader = importlib.machinery.SourceFileLoader("token_profiler", str(ROOT / "ai/token-profiler/token-profiler"))
tp = importlib.util.module_from_spec(importlib.util.spec_from_loader("token_profiler", loader))
sys.modules["token_profiler"] = tp  # dataclasses resolve their module through sys.modules
loader.exec_module(tp)
profile = tp.profile_for("claude")


def markers(path):
    found = {}
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            for key in ("permissionMode", "entrypoint"):
                if key not in found and f'"{key}"' in line:
                    try:
                        value = json.loads(line).get(key)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(value, str):
                        found[key] = value
            if len(found) == 2:
                break
    return found.get("permissionMode", "unrecorded"), found.get("entrypoint", "unrecorded")


rows = []
for path in tp.discover_sessions(profile):
    report = tp.analyze_profile_session(path, profile, keep_calls=False)
    if report.model_calls:
        mode, entry = markers(path)
        rows.append({"mode": mode, "entry": entry, "calls": report.model_calls, "input": report.total.input_tokens})
total = sum(r["input"] for r in rows)
groups = defaultdict(list)
for r in rows:
    groups[(r["mode"], r["entry"])].append(r)


def summary(group):
    return {"sessions": len(group), "responses_median": statistics.median(r["calls"] for r in group),
            "input_per_response_median": round(statistics.median(r["input"] / r["calls"] for r in group)),
            "share_of_total_input": round(sum(r["input"] for r in group) / total, 4)}


plan = [r for r in rows if r["mode"] == "plan"]
report = {"source": "token-profiler claude (repository copy) + transcript permissionMode/entrypoint enums",
          "sessions": len(rows), "by_initial_mode_and_entrypoint": {f"{m} | {e}": summary(g) for (m, e), g in sorted(groups.items())},
          "initial_modes": dict(Counter(r["mode"] for r in rows)),
          "read_only_candidates": {"plan_mode_start": summary(plan) if plan else None,
                                   "allowed_tool_restrictions": "not observable (not recorded in transcripts)",
                                   "dedicated_read_only_helper": "none exists for Claude (no ?? equivalent)"}}
OUT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=1))
