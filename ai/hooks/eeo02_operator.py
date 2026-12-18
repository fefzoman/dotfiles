"""EEO-02 offline operator qualification; deliberately has no native launch path."""
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ARM = (60_000, 5, 8)
PAIR = (250_000, 14, 24)
TRANCHE = (500_000, 28, 48)
LIMITS = dict(arm=(*ARM, 180, 240), pair=(*PAIR, 600, 720), tranche=(*TRANCHE, 1200, 1440))
ORDER = ("1A", "1B", "2B", "2A")
POLICY = dict(version="codex-cli 0.178.0", model="gpt-6.2-sol", effort="medium",
              sandbox="workspaceWrite", configuration_c=True, same_account=True,
              frozen_tools_and_permissions=True)


def save(path, report):
    pending = path.with_suffix(".tmp")
    pending.write_text(json.dumps(report, separators=(",", ":")) + "\n")
    pending.replace(path)


def admission(policy, prep, reserve):
    if any(policy.get(key) != value for key, value in POLICY.items()):
        return "policy_mismatch"
    for scope, arms in (("pair", 2), ("tranche", 4)):
        if any(cost + held + arms * arm > limit for cost, held, arm, limit
               in zip(prep, reserve, LIMITS["arm"], LIMITS[scope], strict=True)):
            return "insufficient_budget"
    return None


def cleanup(child):
    # Same isolated process-group kill pattern as the benchmark timeout path.
    try:
        os.killpg(child.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        # An exiting group may reject the signal; still reap and prove it is gone.
        pass
    child.wait(timeout=2)
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        try:
            os.killpg(child.pid, 0)
        except ProcessLookupError:
            return
        except PermissionError:
            pass
        time.sleep(.01)
    raise RuntimeError("process group still exists after cancellation")


def attempt(root, mode, *, seconds, silence, cancelled):
    started = time.monotonic()
    work = root / "snapshot"
    work.mkdir(parents=True)
    target = work / "expected"
    target.write_bytes(b"unchanged\n")
    target.chmod(0o600)
    report = root / "result.json"
    responses, calls = {}, set()
    state = dict(status="running", responses=0, input=0, cached=0, uncached=0,
                 calls=0, verified=False, terminal=False, usage_complete=False, cleanup="pending")
    save(report, state)
    last_usage = started
    with (root / "events.jsonl").open("wb") as out, (root / "stderr").open("wb") as err, (
        root / "events.jsonl"
    ).open("rb") as reader:
        child = subprocess.Popen([sys.executable, "-B", __file__, "_fixture", mode], cwd=work,
                                 stdin=subprocess.DEVNULL, stdout=out, stderr=err, start_new_session=True)
        try:
            while True:
                now = time.monotonic()
                if cancelled():
                    state["status"] = "cancelled"
                    break
                if now >= started + seconds:
                    state["status"] = "elapsed_exhausted"
                    break
                if now - last_usage >= silence:
                    state["status"] = "telemetry_timeout"
                    break
                line = reader.readline()
                if not line.endswith(b"\n"):
                    reader.seek(-len(line), os.SEEK_CUR)
                    if child.poll() is not None:
                        state["status"] = ("complete" if not line and child.returncode == 0
                                           and state["terminal"] else "missing_telemetry")
                        break
                    time.sleep(.005)
                    continue
                try:
                    event = json.loads(line)
                    kind, session = event["kind"], event["session"]
                    if session != mode or state["terminal"]:
                        raise ValueError
                    if kind == "usage":
                        identity, total, cached = (event[k] for k in ("id", "input", "cached"))
                        if (not isinstance(identity, str) or not identity or type(total) is not int
                                or type(cached) is not int or not 0 <= cached <= total or total == 0):
                            raise ValueError
                        if identity not in responses:
                            responses[identity] = (total, cached)
                            state["input"] += total
                            state["cached"] += cached
                            state["uncached"] += total - cached
                            last_usage = now
                        elif responses[identity] != (total, cached):
                            raise ValueError
                    elif kind == "call" and isinstance(event["id"], str) and event["id"]:
                        calls.add(event["id"])
                    elif (kind == "terminal" and responses and type(event["input"]) is int
                          and event["input"] == state["input"]):
                        state["terminal"] = True
                    else:
                        raise ValueError
                except (ValueError, KeyError, TypeError):
                    state["status"] = "invalid_telemetry"
                    break
                usage = state["input"], len(responses), len(calls)
                state.update(responses=usage[1], calls=usage[2])
                save(report, state)
                if any(used >= cap for used, cap in zip(usage, ARM, strict=True)):
                    state["status"] = "budget_exhausted"
                    break
        finally:
            try:
                cleanup(child)
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
                state.update(status="cleanup_failed", cleanup="failed", cleanup_error=str(error))
            else:
                state["cleanup"] = "group_gone"
            state.update(exit=child.returncode, elapsed_seconds=round(time.monotonic() - started, 3))
            state["usage_complete"] = state["status"] == "complete"
            save(report, state)
    if state["status"] == "complete":
        verified = list(work.iterdir()) == [target] and not target.is_symlink() and target.is_file()
        verified = verified and target.stat().st_mode & 0o777 == 0o600 and target.read_bytes() == b"unchanged\n"
        state.update(verified=verified, status="verified" if verified else "verification_failed")
        save(report, state)
    return state


def fixture(mode):
    def event(kind, **fields):
        print(json.dumps(dict(kind=kind, session=mode, **fields)), flush=True)

    if mode == "missing":
        return
    if mode == "late":
        time.sleep(5)
    total = ARM[0] + 1 if mode == "budget" else 11
    for _ in range(2):
        event("usage", id="r1", input=total, cached=3)
        event("call", id="exec1")
    if mode in {"budget", "elapsed", "cancel"}:
        if mode == "cancel":
            # Keep the grandchild in the controlled group; it exits on group kill.
            subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
            print("grandchild started", file=sys.stderr, flush=True)
        time.sleep(30)
    if mode == "delayed":
        time.sleep(.06)
        event("usage", id="r2", input=4, cached=1)
        total += 4
    if mode == "invalid":
        event("usage", id="r1", input=total + 1, cached=3)
    if mode == "oracle":
        Path("expected").write_bytes(b"changed\n")
    event("terminal", input=total)


def inspect_child(root):
    """Read only projected startup config from a disposable, credential-free child."""
    home = root / "probe-home"
    home.mkdir()
    version = subprocess.check_output(["codex", "--version"], text=True, timeout=5).strip()
    if version != POLICY["version"]:
        return {"version": version, "status": "policy_mismatch"}
    env = {"HOME": str(home), "CODEX_HOME": str(home), "PATH": os.environ["PATH"]}
    with (root / "probe.jsonl").open("w+b") as out, (root / "probe.stderr").open("wb") as err, (
        root / "probe.jsonl"
    ).open("rb") as reader:
        child = subprocess.Popen(["codex", "app-server", "--listen", "stdio://"], cwd=home, env=env,
                                 stdin=subprocess.PIPE, stdout=out, stderr=err, start_new_session=True)
        try:
            deadline = time.monotonic() + 5

            def request(method, params, identity=None):
                message = dict(method=method, params=params)
                if identity is not None:
                    message["id"] = identity
                child.stdin.write((json.dumps(message) + "\n").encode())
                child.stdin.flush()
                while identity is not None and time.monotonic() < deadline:
                    line = reader.readline()
                    if not line.endswith(b"\n"):
                        reader.seek(-len(line), os.SEEK_CUR)
                        if child.poll() is not None:
                            break
                        time.sleep(.01)
                        continue
                    reply = json.loads(line)
                    if reply.get("id") == identity:
                        return reply["result"]
                if identity is not None:
                    raise RuntimeError(f"no reply to {method}")

            request("initialize", {"clientInfo": {"name": "eeo02-offline", "version": "1"},
                                   "capabilities": {"experimentalApi": True}}, 1)
            request("initialized", {})
            config = request("config/read", {"cwd": str(home)}, 2)["config"]
            hooks = request("hooks/list", {"cwds": [str(home)]}, 3)["data"]
            [entry] = hooks
            effective = request("thread/start", {"cwd": str(home), "ephemeral": True}, 4)
        finally:
            try:
                child.stdin.close()
            finally:
                cleanup(child)
    return dict(version=version, model=effective["model"], effort=effective["reasoningEffort"],
                sandbox=effective["sandbox"]["type"], approval=effective["approvalPolicy"],
                configured_model=config.get("model"), instruction_sources=len(effective["instructionSources"]),
                hooks=len(entry["hooks"]), hook_errors=len(entry["errors"]),
                configuration_c=False, same_account=False, frozen_tools_and_permissions=False,
                status="policy_mismatch")


def qualify(root, cancelled):
    report = dict(verdict="BLOCKED", mode="offline", native_attempts=0, provider_input=0,
                  arm_order=ORDER, limits=LIMITS, checks={}, qualification="incomplete",
                  blockers=["frozen effective child policy unverified", "native metering and cancellation unqualified",
                            "fresh explicit authorization required"])
    root.mkdir(mode=0o700)
    path = root / "report.json"
    save(path, report)
    started = time.monotonic()
    try:
        report["child_probe"] = inspect_child(root)
        save(path, report)
        zero = (0, 0, 0, 0, 0)
        report["checks"].update(
            policy_mismatch=admission(report["child_probe"], zero, zero),
            insufficient_budget=admission(POLICY, (208_746, 4, 4, 0, 75), zero),
            exact_budget=admission(POLICY, (130_000, 4, 8, 240, 240), zero),
            over_budget=admission(POLICY, (130_001, 4, 8, 240, 240), zero),
        )
        expected = {"policy_mismatch": "policy_mismatch", "exact_budget": None,
                    "insufficient_budget": "insufficient_budget", "over_budget": "insufficient_budget"}
        if report["checks"] != expected:
            raise RuntimeError("admission control mismatch")
        for mode, status in (("success", "verified"), ("delayed", "verified"),
                             ("budget", "budget_exhausted"), ("elapsed", "elapsed_exhausted"),
                             ("cancel", "cancelled"), ("missing", "missing_telemetry"),
                             ("late", "telemetry_timeout"), ("invalid", "invalid_telemetry"),
                             ("oracle", "verification_failed")):
            if cancelled():
                raise InterruptedError("qualification cancelled")
            receipt = root / mode
            row = attempt(receipt, mode, seconds=.5 if mode == "elapsed" else 3,
                          silence=.5 if mode == "late" else 2,
                          cancelled=lambda: cancelled() or (mode == "cancel" and
                              (receipt / "stderr").read_bytes() == b"grandchild started\n"))
            report["checks"][mode] = row
            if cancelled() or row["status"] != status or row["cleanup"] != "group_gone":
                raise RuntimeError(f"{mode}: expected {status}; got {row['status']}")
            if mode == "delayed" and (row["input"], row["cached"], row["responses"], row["calls"]) != (15, 4, 2, 1):
                raise RuntimeError("deduplicated usage mismatch")
            save(path, report)
        report["qualification"] = "passed"
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
        report["error"] = str(error)
        raise
    finally:
        report["offline_seconds"] = round(time.monotonic() - started, 3)
        save(path, report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="new private output directory")
    args = parser.parse_args()
    stopped = False

    def stop(*_):
        nonlocal stopped
        stopped = True

    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, stop)
    try:
        qualify(args.results.absolute(), lambda: stopped)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
        parser.exit(1, f"EEO-02 offline qualification stopped: {error}\n")
    print(args.results / "report.json")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "_fixture":
        fixture(sys.argv[2])
    else:
        main()
