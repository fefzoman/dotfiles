"""Phase 2: capture first Responses requests from pinned Linux Codex 0.172.0 in a --network none container.

No credentials: the disposable home holds only R7 policy, the navigation skill and a recorder provider.
Config key sources: config.schema.json at rust-v0.172.0 (model_providers.*, check_for_update_on_startup,
agents.enabled, web_search, skills.*), pinned `codex exec --help` (--sandbox, --enable/--disable) and
pinned `codex features list` (apps, goals, omit_skill_descriptions).
"""
import argparse
import ast
import hashlib
import io
import json
import os
import shlex
import subprocess as sp
import sys
import tarfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = Path(__file__).resolve().parent
PRIVATE = Path.home() / ".local/share/dotfiles-retrieval-research/research-8"
CLIENT = PRIVATE / "client/extracted"
IMAGE = "mcr.microsoft.com/playwright/python:v1.49.1-noble"
R7 = "6d2941b3be48019f84a200cd51774832fd3d1024"
TREE = "73597ac5d3ed21c46f1b75c297708168bcdc9f10"
FIXTURE = ("4ccf11e1a767a0b49e9cdd763d6d71a9495c96a7", "041675f243f9b1f0635502c928316e41107fc5f7")
# Research 7 launch.py pinned this seccomp hash; the file is the scoped M0 profile in Git.
SECCOMP = ("04059b4:ai/hooks/seccomp-codex-strict.json", "3c7b384b247d56c1a4c09ec65ea6020ec805fd3882859f01322d8aa981377503")
PROMPT = "Report the exponential base in worker.py lines 1–2. Do not modify files."
CONFIG = """model_provider = "recorder"
check_for_update_on_startup = false

[model_providers.recorder]
name = "recorder"
base_url = "http://127.0.0.1:18080/v1"
env_key = "R8_DUMMY_KEY"
wire_api = "responses"
request_max_retries = 0
stream_max_retries = 0
"""
AGENTS = ["-c", "agents.enabled=false"]
APPS = ["--disable", "apps"]
WEB = ["-c", 'web_search="disabled"']
SKILLS = ["-c", "skills.include_instructions=false", "-c", "skills.bundled.enabled=false"]
ARMS = {
    "baseline": [], "baseline-repeat": [],
    "read-only": ["--sandbox", "read-only"],
    "no-agents": AGENTS, "no-apps": APPS, "no-goals": ["--disable", "goals"], "no-web-search": WEB,
    "no-skill-instructions": SKILLS[:2], "no-bundled-skills": SKILLS[2:],
    "omit-skill-descriptions": ["--enable", "omit_skill_descriptions"],
    "strict-toggles": AGENTS + APPS + WEB,
    "all": AGENTS + APPS + WEB + SKILLS + ["--disable", "goals", "--sandbox", "read-only"],
}


def git(*args, cwd=ROOT, **kw):
    return sp.run(["git", *args], cwd=cwd, check=True, capture_output=True, **kw).stdout


def baseline_argv():
    readme = git("show", f"{R7}:research/07-native-effort/README.md").decode()
    block = readme.split("the exact common native invocation is:", 1)[1].split("```bash\n", 1)[1].split("```", 1)[0]
    argv = shlex.split(block.replace("\\\n", " "))[:-1]
    manifest = json.loads(git("show", f"{R7}:research/07-native-effort/manifest.json"))
    high = next(r for r in manifest if r["effort"] == "high")
    assert hashlib.sha256(json.dumps(argv).encode()).hexdigest() == high["argv_template_sha256"]
    return argv


def build_fixture(work):
    source = git("show", f"{TREE}:ai/hooks/benchmark.py").decode()
    wanted = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name in {"fixture", "live_fixture"}]
    namespace = {"os": os, "subprocess": sp, "Path": Path}
    exec(compile(ast.Module(wanted, []), "benchmark@73597ac", "exec"), namespace)
    work.mkdir()
    namespace["live_fixture"](work)
    head = git("rev-parse", "HEAD", "HEAD^{tree}", cwd=work, text=True).split()
    assert tuple(head) == FIXTURE, f"fixture mismatch: {head}"


def build_home(home):
    codex = home / ".codex"
    codex.mkdir(parents=True)
    (codex / "AGENTS.md").write_bytes(git("show", f"{TREE}:ai/__AGENTS.md"))
    (codex / "config.toml").write_text(CONFIG)
    with tarfile.open(fileobj=io.BytesIO(git("archive", TREE, "ai/skills/navigation-retrieval"))) as archive:
        archive.extractall(home / "tmp", filter="data")
    (home / ".agents/skills").mkdir(parents=True)
    (home / "tmp/ai/skills/navigation-retrieval").rename(home / ".agents/skills/navigation-retrieval")
    for path in sorted((home / "tmp").rglob("*"), reverse=True):
        path.rmdir()
    (home / "tmp").rmdir()


def run(stage, arm, mode, argv, label=None, extra=None, prelude="", quiet=False):
    label = label or arm
    extra = ARMS[arm] if extra is None else extra
    cmd = [*argv[:-1], *extra, "--", PROMPT]
    docker = ["docker", "run", "--rm", "--network", "none", "--user", "1000:1000",
              "--security-opt", f"seccomp={stage / 'seccomp.json'}",
              "--tmpfs", "/home/benchmark:rw,exec,uid=1000,gid=1000,mode=0700",
              "-v", f"{CLIENT}:/opt/codex:ro", "-v", f"{SCRIPTS}:/r8:ro", "-v", f"{stage / 'fixture'}:/fixture:ro",
              "-v", f"{stage / 'home'}:/skeleton:ro", "-v", f"{stage / 'captures'}:/captures",
              "-e", "HOME=/home/benchmark", "-e", "CODEX_HOME=/home/benchmark/.codex", "-e", "R8_DUMMY_KEY=dummy",
              "-e", "SHELL=/bin/bash", "-e", "PATH=/opt/codex/package/vendor/aarch64-unknown-linux-musl/bin:/usr/bin:/bin",
              "-w", "/home/benchmark", IMAGE, "sh", "-c",
              'mode=$1 out=$2; shift 2; cp -a /skeleton/. /home/benchmark/ && cp -a /fixture /home/benchmark/work'
              f' && cd /home/benchmark/work && {prelude}'
              'exec python3 -I /r8/recorder.py --mode "$mode" --out "$out" -- "$@"',
              "sh", mode, f"/captures/{label}", *cmd]
    res = sp.run(docker, capture_output=True, text=True, timeout=180)
    summary = res.stdout.strip().splitlines()[-1] if res.stdout.strip() else ""
    if not quiet:
        print(f"{label}: docker={res.returncode} {summary}")
    run_json = stage / "captures" / label / "run.json"
    if res.returncode or not run_json.exists() or not json.loads(run_json.read_text())["requests"]:
        print(f"  {label} stderr tail:", (stage / "captures" / label / "stderr").read_text()[-600:]
              if (stage / "captures" / label / "stderr").exists() else res.stderr[-600:])
    return run_json


def prepare(kind):
    stage = PRIVATE / kind / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    stage.mkdir(parents=True)
    build_fixture(stage / "fixture")
    build_home(stage / "home")
    seccomp = git("show", SECCOMP[0])
    assert hashlib.sha256(seccomp).hexdigest() == SECCOMP[1]
    (stage / "seccomp.json").write_bytes(seccomp)
    (stage / "captures").mkdir()
    return stage


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("capture", "complete"), default="capture")
    parser.add_argument("--arms", nargs="*", default=list(ARMS))
    args = parser.parse_args()
    unknown = set(args.arms) - ARMS.keys()
    if unknown:
        parser.error(f"unknown arms: {sorted(unknown)}")
    stage = prepare("captures")
    argv = baseline_argv()
    (stage / "matrix.json").write_text(json.dumps({"image": IMAGE, "prompt_sha256": hashlib.sha256(
        PROMPT.encode()).hexdigest(), "baseline_argv": argv, "arms": {a: ARMS[a] for a in args.arms},
        "mode": args.mode}, indent=2) + "\n")
    print("stage", stage.name)
    for arm in args.arms:
        run(stage, arm, args.mode, argv)


if __name__ == "__main__":
    main()
