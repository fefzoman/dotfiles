"""Phase 3: provider-reported first-response input for 3 arms x 2 repeats (6 user-approved calls).

--offline runs the same launcher and observer against the loopback recorder (--network none, no login).
Live runs copy login from the read-only r8-pilot-auth volume into the disposable container profile, as
Research 7's launcher did; the native sandbox denies both credential paths. Login is never read here.
"""
import argparse
import json
import os
import subprocess as sp
import sys
import time
from collections import Counter
from pathlib import Path

KEYS = ("input_tokens", "cached_input_tokens", "output_tokens", "reasoning_output_tokens")


def observe(out, stdout):
    events = [json.loads(line) for line in Path(stdout).read_text().splitlines() if line.startswith("{")]
    turn = next((e.get("usage") for e in events if e.get("type") == "turn.completed"), None)
    items = Counter(e["item"].get("type") for e in events if e.get("type") == "item.completed")
    rollouts = list(Path(os.environ["CODEX_HOME"], "sessions").rglob("rollout-*.jsonl"))
    usage, conflicts, contexts = {}, 0, set()
    for line in (rollouts[0].read_text().splitlines() if len(rollouts) == 1 else []):
        record = json.loads(line)
        payload = record.get("payload") or {}
        if record.get("type") == "turn_context":
            contexts.add((payload.get("model"), payload.get("reasoning_effort") or payload.get("effort"),
                          payload.get("service_tier")))
        if record.get("type") == "token_usage_record":
            amounts = {k: payload.get("usage", {}).get(k) for k in KEYS}
            conflicts += usage.setdefault(payload.get("response_id"), amounts) != amounts
    rows = list(usage.values())
    total = sum(r["input_tokens"] for r in rows)
    cached = sum(r["cached_input_tokens"] for r in rows)
    result = {"rollouts": len(rollouts), "responses": len(rows), "conflicting_ids": conflicts,
              "first_response_input": rows[0]["input_tokens"] if rows else None,
              "first_response_cached": rows[0]["cached_input_tokens"] if rows else None,
              "total_input": total, "total_cached": cached, "turn_total": turn,
              "reconciled": bool(turn) and not conflicts and turn.get("input_tokens") == total
                            and turn.get("cached_input_tokens") == cached,
              "turn_context": sorted(contexts), "items": dict(items)}
    (Path(out) / "usage.json").write_text(json.dumps(result, indent=2) + "\n")


# In-container observer entry point; everything below needs the host repository.
if __name__ == "__main__" and len(sys.argv) == 4 and sys.argv[1] == "--observe":
    observe(sys.argv[2], sys.argv[3])
    sys.exit(0)

sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I omits the script directory
import capture as c  # noqa: E402

APPROVED_CALLS = 6
VOLUME = "r8-pilot-auth"
PROMPT = "Reply with exactly the word ok. Do not use any tools."
GOALS = ["--disable", "goals"]
ARMS = {"baseline": [], "candidate": c.AGENTS + GOALS, "candidate-plus": c.AGENTS + GOALS + c.APPS + c.WEB}
SCHEDULE = ["baseline", "candidate", "candidate-plus", "candidate-plus", "candidate", "baseline"]
OUT = Path(__file__).resolve().parents[1] / "provider-confirmation.json"


def run(stage, label, arm, offline, argv):
    out = f"/captures/{label}"
    cmd = [*argv[:-1], *ARMS[arm], "--", PROMPT]
    if offline:
        launch = ('python3 -I /r8/recorder.py --mode complete --out "$out/recorder" -- "$@";'
                  ' python3 -I /r8/confirm.py --observe "$out" "$out/recorder/stdout"')
        network, auth = ["--network", "none"], []
    else:
        launch = ('install -m 600 /pilot-auth/auth.json /home/benchmark/.codex/auth.json && mkdir "$out"'
                  ' && { "$@" >"$out/stdout" 2>"$out/stderr"; echo $? >"$out/exit"; };'
                  ' python3 -I /r8/confirm.py --observe "$out" "$out/stdout"')
        network, auth = [], ["--mount", f"type=volume,src={VOLUME},dst=/pilot-auth,readonly"]
    docker = ["docker", "run", "--rm", *network, *auth, "--user", "1000:1000",
              "--security-opt", f"seccomp={stage / 'seccomp.json'}",
              "--tmpfs", "/home/benchmark:rw,exec,uid=1000,gid=1000,mode=0700",
              "-v", f"{c.CLIENT}:/opt/codex:ro", "-v", f"{c.SCRIPTS}:/r8:ro", "-v", f"{stage / 'fixture'}:/fixture:ro",
              "-v", f"{stage / 'home'}:/skeleton:ro", "-v", f"{stage / 'captures'}:/captures",
              "-e", "HOME=/home/benchmark", "-e", "CODEX_HOME=/home/benchmark/.codex", "-e", "R8_DUMMY_KEY=dummy",
              "-e", "SHELL=/bin/bash", "-e", "PATH=/opt/codex/package/vendor/aarch64-unknown-linux-musl/bin:/usr/bin:/bin",
              "-w", "/home/benchmark", c.IMAGE, "sh", "-c",
              'out=$1; shift; cp -a /skeleton/. /home/benchmark/ && cp -a /fixture /home/benchmark/work'
              ' && cd /home/benchmark/work && ' + launch, "sh", out, *cmd]
    res = sp.run(docker, capture_output=True, text=True, timeout=300)
    path = stage / "captures" / label / "usage.json"
    usage = json.loads(path.read_text()) if path.exists() else None
    ok = res.returncode == 0 and usage and usage["reconciled"] and usage["responses"] >= 1
    print(f"{label}: docker={res.returncode} responses={usage and usage['responses']} "
          f"first={usage and usage['first_response_input']} reconciled={usage and usage['reconciled']} "
          f"context={usage and usage['turn_context']} items={usage and usage['items']}")
    if not ok:
        print("  docker stderr tail:", res.stderr[-800:])
    return ok, usage


def login_ok(stage):
    res = sp.run(["docker", "run", "--rm", "--mount", f"type=volume,src={VOLUME},dst=/pilot-auth,readonly",
                  "--user", "1000:1000", "-v", f"{c.CLIENT}:/opt/codex:ro", "-e", "CODEX_HOME=/pilot-auth", "-e", "HOME=/tmp",
                  c.IMAGE, "/opt/codex/package/vendor/aarch64-unknown-linux-musl/bin/codex",
                  "-c", 'forced_login_method="chatgpt"', "-c", 'cli_auth_credentials_store="file"', "login", "status"],
                 capture_output=True, text=True, timeout=60)
    return res.returncode == 0 and "Logged in using ChatGPT" in (res.stdout + res.stderr).splitlines()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    stage = c.PRIVATE / ("confirm-offline" if args.offline else "confirm") / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    ledger = c.PRIVATE / "confirm-ledger.json"
    spent = json.loads(ledger.read_text())["attempted"] if ledger.exists() else 0
    if not args.offline and spent + len(SCHEDULE) > APPROVED_CALLS:
        raise SystemExit(f"approval covers {APPROVED_CALLS} calls; {spent} already attempted")
    stage.mkdir(parents=True)
    c.build_fixture(stage / "fixture")
    c.build_home(stage / "home")
    if not args.offline:
        (stage / "home/.codex/config.toml").write_text("check_for_update_on_startup = false\n")
    seccomp = c.git("show", c.SECCOMP[0])
    assert c.hashlib.sha256(seccomp).hexdigest() == c.SECCOMP[1]
    (stage / "seccomp.json").write_bytes(seccomp)
    (stage / "captures").mkdir()
    if not args.offline and not login_ok(stage):
        raise SystemExit("isolated ChatGPT login not confirmed; no calls attempted")
    argv, runs = c.baseline_argv(), []
    for i, arm in enumerate(SCHEDULE, 1):
        if not args.offline:
            spent += 1
            ledger.write_text(json.dumps({"attempted": spent, "approved": APPROVED_CALLS}) + "\n")
        ok, usage = run(stage, f"{i}-{arm}", arm, args.offline, argv)
        runs.append({"order": i, "arm": arm, "argv_delta": ARMS[arm], "usage": usage, "accepted": bool(ok)})
        if not ok:
            print("stopping at first failed gate; no retry")
            break
    first = {a: [r["usage"]["first_response_input"] for r in runs if r["arm"] == a and r["accepted"]] for a in ARMS}
    complete = all(len(v) == 2 for v in first.values())
    spread = {a: (max(v) - min(v)) / min(v) for a, v in first.items() if len(v) == 2 and min(v)}
    mean = {a: sum(v) / len(v) for a, v in first.items() if v}
    drop = {a: round(mean["baseline"] - mean[a]) for a in mean if "baseline" in mean and a != "baseline"}
    report = {"stage": stage.name, "offline": args.offline, "prompt_sha256": c.hashlib.sha256(PROMPT.encode()).hexdigest(),
              "approved_calls": APPROVED_CALLS, "attempted_calls": 0 if args.offline else len(runs), "runs": runs,
              "first_response_mean": mean, "repeat_spread": spread, "first_response_drop_vs_baseline": drop,
              "rule": {"threshold": 1500, "repeats_within_1pct": complete and all(s <= 0.01 for s in spread.values()),
                       "candidate_passes": complete and drop.get("candidate", 0) >= 1500}}
    (stage / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    if not args.offline:
        OUT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("first_response_mean", "repeat_spread", "first_response_drop_vs_baseline", "rule")}))


if __name__ == "__main__":
    main()
