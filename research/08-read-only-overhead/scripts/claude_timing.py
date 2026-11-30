"""Phase C4: Claude client-side startup and shutdown against the loopback recorder (--network none).

startup  = child process start -> first request byte at the recorder
shutdown = last response end sent -> child process exit
Monotonic clock inside the container; Docker start-up is excluded. No run is discarded.
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claude_capture as cc  # noqa: E402

ARMS = ["baseline", "traffic-on", "bare"]
N = 10
OUT = Path(__file__).resolve().parents[1] / "claude-startup-timing.json"


def stats(values):
    values = sorted(values)
    return {"n": len(values), "median": round(statistics.median(values), 3),
            "p90": round(values[min(len(values) - 1, int(0.9 * (len(values) - 1) + 0.5))], 3)} if values else None


def main():
    stage = cc.prepare("timing", ARMS, "complete")
    samples = {arm: [] for arm in ARMS}
    for i in range(N):
        for arm in ARMS:
            run = json.loads(cc.run(stage, arm, "complete", label=f"{arm}-{i:02d}", quiet=True).read_text())
            posts = [r for r in run["requests"] if r["method"] == "POST"]
            ok = run["exit"] == 0 and posts
            samples[arm].append({
                "exit": run["exit"], "posts": len(posts),
                "startup": posts[0]["first_byte"] - run["process_start"] if ok else None,
                "shutdown": run["process_exit"] - max(r["response_end"] for r in run["requests"]) if ok else None,
                "total": run["process_exit"] - run["process_start"]})
        print(f"round {i + 1}/{N} done")
    report = {"stage": stage.name, "clock": "timing (container monotonic, seconds)", "arms": {}}
    for arm, rows in samples.items():
        good = [r for r in rows if r["startup"] is not None]
        report["arms"][arm] = {
            "argv_delta": cc.ARMS[arm], "runs": len(rows), "failed": len(rows) - len(good),
            "posts": sorted({r["posts"] for r in rows}),
            "startup": stats([r["startup"] for r in good]), "shutdown": stats([r["shutdown"] for r in good]),
            "client_side": stats([r["startup"] + r["shutdown"] for r in good]),
            "process_total": stats([r["total"] for r in rows])}
    base = report["arms"]["baseline"]["client_side"]
    report["rule"] = {"threshold_s": 1.0, "baseline_client_side_median": base and base["median"],
                      "proceeds": bool(base) and base["median"] >= 1.0,
                      "control_cut_vs_baseline": {a: round(base["median"] - report["arms"][a]["client_side"]["median"], 3)
                                                  for a in ARMS[1:] if base and report["arms"][a]["client_side"]}}
    OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({a: {k: v[k] for k in ("failed", "posts", "startup", "shutdown", "client_side")}
                      for a, v in report["arms"].items()}, indent=1))
    print(json.dumps(report["rule"]))


if __name__ == "__main__":
    main()
