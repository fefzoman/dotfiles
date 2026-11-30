"""Phase 0 preflight: environment, Git refs and archive integrity. Emits pass/fail only for archives."""
import importlib.util
import json
import platform
import shutil
import subprocess as sp
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "preflight.json"
ARCHIVE = Path.home() / ".local/share/dotfiles-retrieval-research"
MANIFESTS = ("research-7/SHA256SUMS", "research-7/LIVE-SHA256SUMS", "2026-11-30/SHA256SUMS",
             "configuration-c-plus/corrected-pilot/SHA256SUMS",
             "configuration-c-plus/corrected-pilot/V2-RESULTS-SHA256SUMS")
REFS = {"research-7": ("6d2941b3be48019f84a200cd51774832fd3d1024", "research/07-native-effort"),
        "research-7-v2-launchers": ("c0a4f64089559701f05f3f9749151c046d88ec5b", None),
        "strict-m3-runner": ("1d3d9f6", "ai/hooks/strict_m3.py"),
        "strict-m3-frozen": ("04059b4", "ai/hooks/strict_m3.py"),
        "strict-m3-report": ("4d4bf27", "ai/STRICT-RETRIEVAL-M3.md"),
        "strict-bound-runner": ("5ce1d8d", "ai/hooks/strict_m3.py"),
        "strict-bound-report": ("5d9dbf7", "ai/STRICT-RETRIEVAL-M3-BOUND.md"),
        "launch-evidence": ("4552a46258aada76f3ae37e51654a38927171520", "ai/LAUNCH-EVIDENCE.md"),
        "launch-fixture": ("4ccf11e1a767a0b49e9cdd763d6d71a9495c96a7", None),
        "research-7-c-tree": ("73597ac5d3ed21c46f1b75c297708168bcdc9f10", "ai/__AGENTS.md")}


def run(*argv, cwd=ROOT):
    try:
        res = sp.run(argv, cwd=cwd, capture_output=True, text=True, timeout=30)
    except (OSError, sp.TimeoutExpired) as error:
        return None, type(error).__name__
    return res.returncode, res.stdout.strip()


def ref(rev, path):
    code, _ = run("git", "cat-file", "-e", f"{rev}^{{commit}}")
    if code:
        return {"rev": rev, "exists": False}
    row = {"rev": rev, "exists": True}
    if path:
        _, files = run("git", "ls-tree", "-r", "--name-only", rev, "--", path)
        row["files"] = files.splitlines()
    return row


def integrity(manifest):
    path = ARCHIVE / manifest
    if not path.is_file():
        return "missing"
    tool = ["sha256sum", "-c", "--quiet"] if shutil.which("sha256sum") else ["shasum", "-a", "256", "-c", "--quiet"]
    res = sp.run([*tool, path.name], cwd=path.parent, stdout=sp.DEVNULL, stderr=sp.DEVNULL, timeout=120)
    return "pass" if res.returncode == 0 else "fail"


def mentions(rev, path, needle):
    return run("git", "grep", "-q", "-F", needle, rev, "--", path)[0] == 0


status = run("git", "status", "--short")[1].splitlines()
report = {
    "head": run("git", "rev-parse", "HEAD")[1],
    "status_entries": len(status), "status_untracked": sum(line.startswith("??") for line in status),
    "codex": run("codex", "--version")[1], "claude": run("claude", "--version")[1],
    "os": f"{platform.system()} {platform.mac_ver()[0] or platform.release()} {platform.machine()}",
    "shell": run("bash", "--version")[1].splitlines()[0], "python": sys.version.split()[0],
    "tools": {name: bool(shutil.which(name)) for name in ("hyperfine", "uv", "sha256sum", "shasum")},
    "tiktoken_importable": importlib.util.find_spec("tiktoken") is not None,
    "archive_root_exists": ARCHIVE.is_dir(),
    "archive_dirs": sorted(p.name for p in ARCHIVE.iterdir() if p.is_dir()) if ARCHIVE.is_dir() else [],
    "integrity": {m: integrity(m) for m in MANIFESTS},
    "refs": {name: ref(*spec) for name, spec in REFS.items()},
    "archive_tags": run("git", "tag", "--list", "archive/*")[1].splitlines(),
    # Phase 0.4: where per-response usage is recorded, from public sources only.
    "per_response_usage": {
        "strict_m3_runner_records_it": mentions("04059b4", "ai/hooks/strict_m3.py", "response_usage"),
        "strict_bound_runner_records_it": mentions("5ce1d8d", "ai/hooks/strict_m3.py", "response_usage"),
        "strict_bound_report_table": mentions("5d9dbf7", "ai/STRICT-RETRIEVAL-M3-BOUND.md", "### Per-response usage"),
        "research_7_pilot_records_it": mentions("6d2941b3be48019f84a200cd51774832fd3d1024",
                                                "research/07-native-effort/live_pilot.py.patch", "response_usage="),
        "private_projections_available": ARCHIVE.joinpath("research-7").is_dir(),
    },
}
OUT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps({k: v for k, v in report.items() if k != "refs"} |
                 {"refs": {k: v["exists"] for k, v in report["refs"].items()}}, indent=1))
