"""Phase 5: shell cost on the Codex exec path, timed with hyperfine v2.0.0 (n=30, 3 warm-ups).

Source (rust-v0.172.0 codex-rs/core/src/tools/runtimes/mod.rs, maybe_wrap_shell_lc_with_snapshot): with
a session shell snapshot, `shell -lc S` becomes `user_shell -c ". SNAPSHOT; exec shell -c S"`; without
one, or when the command cwd differs from the snapshot cwd, `shell -lc S` runs (allow_login_shell
defaults to true and omitted `login` means a login shell, config.schema.json).
Codex deletes its snapshots, so the snapshot cost uses the current Claude snapshot of the same account
as a labeled proxy. Raw hyperfine exports stay private; only summaries are written here.
"""
import json
import subprocess as sp
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capture as c  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "shell-timing.json"
RAW = c.PRIVATE / "timings"
TOOLS_DIR = c.PRIVATE / "tools"
HOST_HF = TOOLS_DIR / "darwin/hyperfine-v2.0.0-aarch64-apple-darwin/hyperfine"
SHELL = sp.run(["dscl", ".", "-read", str(Path.home()), "UserShell"], capture_output=True, text=True,
               ).stdout.split(":", 1)[-1].strip() or "/bin/bash"
SNAPSHOT = max((Path.home() / ".claude/shell-snapshots").glob("snapshot-bash-*.sh"), key=lambda p: p.stat().st_mtime)
TOOLS = ("smart-read", "rg", "ast-grep", "nvim", "token-profiler")


def summarize(export, names=("non_login", "login", "snapshot_path")):
    rows = {}
    for result, name in zip(export["results"], names):
        # hyperfine 2.0 export: per-run values under measurements, statistics under summary (seconds).
        wall = result["summary"]["time_wall_clock"]
        times = sorted(m["time_wall_clock"]["value"] * 1000 for m in result["measurements"])
        assert all(m["exit_code"] == 0 for m in result["measurements"])
        rows[name] = {"n": len(times), "median_ms": round(wall["median"] * 1000, 2),
                      "p90_ms": round(times[int(0.9 * (len(times) - 1) + 0.5)], 2),
                      "mean_ms": round(wall["mean"] * 1000, 2), "stddev_ms": round(wall["stddev"] * 1000, 2)}
    return rows


def host():
    raw = RAW / "host-shell.json"
    snapshot_cmd = f"{SHELL} -c '. {SNAPSHOT} >/dev/null 2>&1; exec {SHELL} -c true'"
    sp.run([str(HOST_HF), "-N", "--runs", "30", "--warmup", "3", "--style", "none", "--export-json", str(raw),
            f"{SHELL} -c true", f"{SHELL} -lc true", snapshot_cmd], check=True, stdout=sp.DEVNULL)
    return summarize(json.loads(raw.read_text()))


def container():
    raw = RAW / "container-shell.json"
    sp.run(["docker", "run", "--rm", "--network", "none", "--user", "1000:1000",
            "--tmpfs", "/home/benchmark:rw,exec,uid=1000,gid=1000,mode=0700", "-e", "HOME=/home/benchmark",
            "-v", f"{TOOLS_DIR / 'linux/hyperfine-v2.0.0-aarch64-unknown-linux-musl'}:/opt/hf:ro", "-v", f"{RAW}:/out",
            c.IMAGE, "/opt/hf/hyperfine", "-N", "--runs", "30", "--warmup", "3", "--style", "none",
            "--export-json", "/out/container-shell.json", "/bin/bash -c true", "/bin/bash -lc true",
            "/bin/bash -c 'exec /bin/bash -c true'"], check=True, stdout=sp.DEVNULL)
    # No snapshot exists in the empty container home, so the third command times only Codex's extra exec hop.
    return summarize(json.loads(raw.read_text()), ("non_login", "login", "double_shell_hop"))


def resolution():
    script = "; ".join(f"command -v {t} || echo MISSING" for t in TOOLS)
    modes = {"non_login": [SHELL, "-c", script], "login": [SHELL, "-lc", script],
             "snapshot_path": [SHELL, "-c", f". {SNAPSHOT} >/dev/null 2>&1; exec {SHELL} -c {json.dumps(script)}"]}
    found = {m: dict(zip(TOOLS, sp.run(a, capture_output=True, text=True, timeout=30).stdout.splitlines())) for m, a in modes.items()}
    return {t: {"resolved_in": [m for m in modes if found[m].get(t, "MISSING") != "MISSING"],
                "same_path_everywhere": len({found[m].get(t) for m in modes}) == 1} for t in TOOLS}


RAW.mkdir(parents=True, exist_ok=True)
h, k = host(), container()
report = {
    "tool": "hyperfine 2.0.0 (-N, 30 runs, 3 warm-ups); labels: timing (ms)",
    "shell": Path(SHELL).name, "shell_version": sp.run([SHELL, "--version"], capture_output=True, text=True).stdout.splitlines()[0],
    "codex_semantics": {"source": "rust-v0.172.0 codex-rs/core/src/tools/runtimes/mod.rs; config.schema.json allow_login_shell",
                        "default_login": True, "snapshot_rewrite": "user_shell -c '. SNAPSHOT; exec shell -c S'",
                        "fallback": "shell -lc S when no snapshot or cwd differs from the snapshot cwd",
                        "snapshot_cost_proxy": "current Claude snapshot of the same account (Codex deletes its own)"},
    "host_real_home": h, "benchmark_container_empty_home": k,
    "host_login_minus_non_login_ms": round(h["login"]["median_ms"] - h["non_login"]["median_ms"], 2),
    "host_snapshot_path_minus_non_login_ms": round(h["snapshot_path"]["median_ms"] - h["non_login"]["median_ms"], 2),
    "container_login_minus_non_login_ms": round(k["login"]["median_ms"] - k["non_login"]["median_ms"], 2),
    "resolution": resolution(),
}
worst = max(report["host_login_minus_non_login_ms"], report["host_snapshot_path_minus_non_login_ms"])
report["rule"] = {"threshold_ms": 100, "worst_codex_path_delta_ms": worst, "proceeds": worst >= 100}
OUT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k2: report[k2] for k2 in ("shell", "host_real_home", "benchmark_container_empty_home",
                                             "host_login_minus_non_login_ms", "host_snapshot_path_minus_non_login_ms",
                                             "container_login_minus_non_login_ms", "resolution", "rule")}, indent=1))
