"""Phase C5: shell cost on the Claude Bash path, host with real HOME (read-only use of dotfiles).

Observed on production 2.1.332: each Bash call is a non-login `$SHELL -c` that sources a session shell
snapshot, then evals the command. Login semantics run once, when the snapshot is taken.
hyperfine is not installed; timing uses perf_counter around subprocess.run (n=30 per mode, interleaved).
Emits timings and booleans only: no snapshot path, no resolved tool paths.
"""
import json
import os
import statistics
import subprocess as sp
import time
from pathlib import Path

N = 30
OUT = Path(__file__).resolve().parents[1] / "claude-shell-timing.json"
TOOLS = ("smart-read", "rg", "ast-grep", "nvim", "token-profiler")
SHELL = os.environ.get("SHELL", "/bin/bash")
SNAPSHOT = max((Path.home() / ".claude/shell-snapshots").glob("snapshot-bash-*.sh"), key=lambda p: p.stat().st_mtime)


def claude_call(body):
    return [SHELL, "-c", f"source {SNAPSHOT} 2>/dev/null || true && eval {json.dumps(body)} < /dev/null"]


MODES = {"non_login": lambda body: [SHELL, "-c", body], "login": lambda body: [SHELL, "-lc", body],
         "claude_call": claude_call}


def timed(argv):
    start = time.perf_counter()
    sp.run(argv, stdin=sp.DEVNULL, stdout=sp.DEVNULL, stderr=sp.DEVNULL, timeout=30)
    return (time.perf_counter() - start) * 1000


def stats(values):
    values = sorted(values)
    return {"n": len(values), "median_ms": round(statistics.median(values), 2),
            "p90_ms": round(values[int(0.9 * (len(values) - 1) + 0.5)], 2)}


samples = {mode: [] for mode in MODES}
for mode, build in MODES.items():
    timed(build("true"))  # one discarded warm-up per mode for filesystem caches, recorded below
for _ in range(N):
    for mode, build in MODES.items():
        samples[mode].append(timed(build("true")))
resolved = {}
for mode, build in MODES.items():
    script = "; ".join(f"command -v {t} || echo MISSING" for t in TOOLS)
    lines = sp.run(build(script), capture_output=True, text=True, timeout=30).stdout.splitlines()
    resolved[mode] = dict(zip(TOOLS, lines))
summary = {mode: stats(v) for mode, v in samples.items()}
report = {
    "clock": "timing (perf_counter around subprocess.run, ms)", "shell": os.path.basename(SHELL),
    "shell_version": sp.run([SHELL, "--version"], capture_output=True, text=True).stdout.splitlines()[0],
    "warmup_runs_discarded_per_mode": 1, "modes": summary,
    "login_minus_non_login_ms": round(summary["login"]["median_ms"] - summary["non_login"]["median_ms"], 2),
    "claude_call_minus_non_login_ms": round(summary["claude_call"]["median_ms"] - summary["non_login"]["median_ms"], 2),
    "resolution": {t: {"resolved_in": [m for m in MODES if resolved[m].get(t, "MISSING") != "MISSING"],
                       "same_path_everywhere": len({resolved[m].get(t) for m in MODES}) == 1} for t in TOOLS},
}
report["rule"] = {"threshold_ms": 100, "per_call_path": "claude_call",
                  "proceeds": report["claude_call_minus_non_login_ms"] >= 100,
                  "login_cost_applies": "once per session (snapshot creation), see C4"}
OUT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k: report[k] for k in ("shell", "modes", "login_minus_non_login_ms",
                                          "claude_call_minus_non_login_ms", "resolution", "rule")}, indent=1))
