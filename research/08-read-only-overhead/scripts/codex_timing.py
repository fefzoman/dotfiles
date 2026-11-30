"""Phase 4: Codex client-side startup and shutdown against the loopback recorder (--network none).

startup  = codex exec process start -> first request byte at the recorder
shutdown = last response end sent -> codex exec process exit
Container monotonic clock; Docker start-up is excluded. No run is discarded.
Key sources: config.schema.json at rust-v0.172.0 (check_for_update_on_startup, features.*), pinned
`codex features list` (plugin_discovery_prefetch: removed; mcp_lazy_stdio_startup, daemon_auto_start: stable),
pinned `codex exec --help` (--remote) and `codex app-server --help` (--listen ws://IP:PORT).
"""
import json
import shlex
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capture as c  # noqa: E402

N = 10
PORT = 4510
OUT = Path(__file__).resolve().parents[1] / "startup-timing.json"
# The remote arm's app server starts before the timed exec and is idle but initialized when exec connects.
WAIT = ("python3 -c 'import socket,time\nfor _ in range(400):\n try: socket.create_connection((\"127.0.0.1\","
        f"{PORT}),0.1).close(); break\n except OSError: time.sleep(0.05)'")
UPDATE_ON = ["-c", "check_for_update_on_startup=true"]
ARMS = {
    "baseline": {"extra": UPDATE_ON},
    "startup-settings": {"extra": ["-c", "check_for_update_on_startup=false", "--disable", "plugin_discovery_prefetch",
                                   "--enable", "mcp_lazy_stdio_startup"]},
    "no-daemon": {"extra": UPDATE_ON + ["--disable", "daemon_auto_start"]},
    # Shutdown diagnostics: otel.metrics_exporter defaults to statsig, which follows analytics.enabled (schema).
    "analytics-off": {"extra": UPDATE_ON + ["-c", "analytics.enabled=false"]},
    "feedback-off": {"extra": UPDATE_ON + ["-c", "feedback.enabled=false"]},
    # Pinned exec rejects agent flags with --remote ("configure the agent on the server").
    "remote": {"extra": [], "remote": True},
}


def remote_spec(argv):
    """Move the R7 agent flags to the app server; exec keeps only --json, --remote and the prompt."""
    flags, tokens = [], iter(argv[2:-1])
    for token in tokens:
        if token == "--model":
            flags += ["-c", f"model={json.dumps(next(tokens))}"]
        elif token == "-c":
            flags += ["-c", next(tokens)]
        elif token != "--json":
            flags.append(token)
    prelude = (f"codex app-server --listen ws://127.0.0.1:{PORT} {shlex.join(flags + UPDATE_ON)} "
               f">/tmp/app-server.log 2>&1 & {WAIT} && ")
    return ["codex", "exec", "--json", "--remote", f"ws://127.0.0.1:{PORT}", "--"], prelude


def stats(values):
    values = sorted(values)
    return {"n": len(values), "median": round(statistics.median(values), 3),
            "p90": round(values[min(len(values) - 1, int(0.9 * (len(values) - 1) + 0.5))], 3)} if values else None


def main():
    arms = sys.argv[1:] or list(ARMS)
    n = 1 if sys.argv[1:] else N  # explicit arms = one smoke run each
    stage = c.prepare("timing")
    argv = c.baseline_argv()
    remote_argv, remote_prelude = remote_spec(argv)
    samples = {arm: [] for arm in arms}
    for i in range(n):
        for arm in arms:
            spec = ARMS[arm]
            remote = spec.get("remote", False)
            path = c.run(stage, arm, "complete", remote_argv if remote else argv, label=f"{arm}-{i:02d}",
                         extra=spec["extra"], prelude=remote_prelude if remote else "", quiet=n > 1)
            run = json.loads(path.read_text()) if path.exists() else {"exit": "missing", "requests": []}
            posts = [r for r in run["requests"] if r["method"] == "POST"]
            ok = run["exit"] == 0 and posts
            samples[arm].append({"exit": run["exit"], "posts": len(posts),
                                 "startup": posts[0]["first_byte"] - run["process_start"] if ok else None,
                                 "shutdown": run["process_exit"] - max(r["response_end"] for r in run["requests"]) if ok else None})
        print(f"round {i + 1}/{n} done")
    report = {"stage": stage.name, "clock": "timing (container monotonic, seconds)", "arms": {}}
    for arm, rows in samples.items():
        good = [r for r in rows if r["startup"] is not None]
        report["arms"][arm] = {"argv_delta": ARMS[arm]["extra"], "remote_app_server": ARMS[arm].get("remote", False),
                               "runs": len(rows), "failed": len(rows) - len(good), "exits": sorted({str(r["exit"]) for r in rows}),
                               "posts": sorted({r["posts"] for r in rows}),
                               "startup": stats([r["startup"] for r in good]), "shutdown": stats([r["shutdown"] for r in good]),
                               "client_side": stats([r["startup"] + r["shutdown"] for r in good])}
    if n > 1:
        base = report["arms"]["baseline"]["client_side"]
        report["rule"] = {"threshold_s": 1.0, "material_cut_s": 0.5, "baseline_client_side_median": base and base["median"],
                          "proceeds": bool(base) and base["median"] >= 1.0,
                          "control_cut_vs_baseline": {a: round(base["median"] - v["client_side"]["median"], 3)
                                                      for a, v in report["arms"].items()
                                                      if a != "baseline" and base and v["client_side"]}}
        OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({a: {k: v[k] for k in ("failed", "exits", "posts", "startup", "shutdown", "client_side")}
                      for a, v in report["arms"].items()}, indent=1))
    print(json.dumps(report.get("rule")))


if __name__ == "__main__":
    main()
