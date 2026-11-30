"""Pilot Stage 0, check C2: Phase 3 cache sequence, numbers only.

Times come from the private run files on macOS: stdout birth time (session start, the launcher creates it
just before codex runs) and the exit file's mtime (written right after codex exits).
"""
import json
import time
from pathlib import Path

PRIVATE = Path.home() / ".local/share/dotfiles-retrieval-research/research-8/confirm"
OUT = Path(__file__).resolve().parents[1] / "stage0-c2.json"
TOGGLED = {"candidate", "candidate-plus"}

stage = max(p for p in PRIVATE.iterdir() if p.is_dir())
rows, previous_end = [], None
for run_dir in sorted((stage / "captures").iterdir(), key=lambda p: int(p.name.split("-", 1)[0])):
    usage = json.loads((run_dir / "usage.json").read_text())
    start = (run_dir / "stdout").stat().st_birthtime
    end = (run_dir / "exit").stat().st_mtime
    first, cached = usage["first_response_input"], usage["first_response_cached"]
    rows.append({"order": int(run_dir.name.split("-", 1)[0]), "arm": run_dir.name.split("-", 1)[1],
                 "start_utc": time.strftime("%H:%M:%S", time.gmtime(start)), "duration_s": round(end - start, 1),
                 "gap_since_previous_s": round(start - previous_end, 1) if previous_end else None,
                 "first_response_input": first, "first_response_cached": cached,
                 "first_response_uncached": first - cached,
                 "cached_share": round(cached / first, 4) if first else None})
    previous_end = end
toggled = [r for r in rows if r["arm"] in TOGGLED]
repeats = [r for r in toggled if any(o["arm"] == r["arm"] and o["order"] < r["order"] for o in toggled)]
baseline = [r for r in rows if r["arm"] == "baseline"]
if toggled and all(r["first_response_cached"] == 0 for r in toggled):
    outcome = "Cold"
elif any(r["first_response_cached"] for r in repeats):
    outcome = "Warm"
else:
    outcome = "Ambiguous"
report = {"source": "private Phase 3 records (provider usage; times from run-file metadata)", "stage": stage.name,
          "calls": rows, "outcome": outcome,
          "toggled_second_repeats_cached": [r["first_response_cached"] for r in repeats],
          "baseline_cached_across_sessions": [r["first_response_cached"] for r in baseline],
          "default_prefix_warm_across_sessions": all(r["first_response_cached"] > 0 for r in baseline)}
OUT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=1))
