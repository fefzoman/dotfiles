"""Phase C1: production Claude first-call input, aggregates only (no prompts, paths or session IDs).

Uses the repository Token Profiler's own Claude parser in-process. First-call input is
uncached + cache creation + cache read, as Token Profiler's claude_usage() defines it.
"""
import importlib.machinery
import importlib.util
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "claude-attribution.json"
loader = importlib.machinery.SourceFileLoader("token_profiler", str(ROOT / "ai/token-profiler/token-profiler"))
spec = importlib.util.spec_from_loader("token_profiler", loader)
tp = importlib.util.module_from_spec(spec)
sys.modules["token_profiler"] = tp  # dataclasses resolve their module through sys.modules
loader.exec_module(tp)


def entrypoint(path):
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            if '"entrypoint"' in line:
                try:
                    return str(json.loads(line).get("entrypoint") or "unknown")
                except json.JSONDecodeError:
                    continue
    return "unrecorded"


def quantile(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(q * (len(values) - 1) + 0.5))]


def summary(rows):
    first = [r["first"] for r in rows]
    return {"sessions": len(rows), "first_call_input": {"min": min(first), "p10": quantile(first, 0.1),
                                                         "median": statistics.median(first), "p90": quantile(first, 0.9)},
            "first_call_cache_read_median": statistics.median(r["read"] for r in rows),
            "first_call_cache_creation_median": statistics.median(r["created"] for r in rows),
            "responses_median": statistics.median(r["calls"] for r in rows),
            "input_per_response_median": round(statistics.median(r["total"] / r["calls"] for r in rows))}


profile = tp.profile_for("claude")
rows, failures = [], 0
for path in tp.discover_sessions(profile):
    try:
        report = tp.analyze_profile_session(path, profile)
    except Exception:  # noqa: BLE001 - count unreadable transcripts, never print them
        failures += 1
        continue
    if not report.calls:
        continue
    first = report.calls[0].usage
    rows.append({"version": report.cli_version or "unrecorded", "entry": entrypoint(path), "model": report.model or "unknown",
                 "first": first.input_tokens, "read": first.cached_input_tokens,
                 "created": first.cache_creation_input_tokens, "calls": report.model_calls,
                 "total": report.total.input_tokens})

groups = defaultdict(list)
for r in rows:
    groups[(r["version"], r["entry"], r["model"])].append(r)
by_group = [{"cli_version": v, "entrypoint": e, "model": m, **summary(g)}
            for (v, e, m), g in sorted(groups.items(), key=lambda kv: -len(kv[1])) if len(g) >= 3]
pinned = [r for r in rows if r["version"] == "2.1.332"]
report = {"source": "token-profiler claude (repository copy), in-process; labels: provider (transcript usage)",
          "sessions_with_calls": len(rows), "unreadable": failures, "all": summary(rows) if rows else None,
          "pinned_2_1_332": summary(pinned) if pinned else None, "groups_min3": by_group,
          "entrypoints": dict(sorted(Counter(r["entry"] for r in rows).items()))}
data = json.loads(OUT.read_text()) if OUT.exists() else {}
data["production_first_call"] = report
OUT.write_text(json.dumps(data, indent=2) + "\n")
print(json.dumps({k: report[k] for k in ("sessions_with_calls", "unreadable", "entrypoints", "all", "pinned_2_1_332")}, indent=1))
for g in by_group[:12]:
    print(g["cli_version"], g["entrypoint"], g["model"], g["sessions"], g["first_call_input"], "read", g["first_call_cache_read_median"])
