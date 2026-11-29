"""Bounded, opt-in subscription pilot; no inference is used by the preflight."""
import argparse
from collections import Counter
from contextlib import contextmanager, nullcontext
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import inspect
import ipaddress
import json
import os
from pathlib import Path
from queue import Empty
import random
import select
import shutil
import socket
import ssl
import subprocess as sp
from time import perf_counter
import uuid

import benchmark
import strict_m0_smoke as lab
import strict_m2 as strict


HOSTS = ("chatgpt.com", "auth.openai.com")
RELAY_PORT = 18820
PRIVATE = "/home/benchmark/.codex"
VOLUME = "/pilot-auth"
WORK = "/home/benchmark/work"
MODEL, EFFORT, SEED = "gpt-6.2-sol", "high", 20261129
ENCODING_KEY = "fb374d419588a4632f3f557e76b4b70aebbca790"
ENCODING_SHA = "446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d"
FORM = {"range": "Use exactly the format base: N.", "identifier": "Return only the repository-relative filename.",
        "behavior": "Return only the repository-relative filename and function name, separated by a space.",
        "syntax-ambiguous": "Return only the function name.", "alias-ambiguous": "Return only module.function."}


def relay():
    class Tunnel(BaseHTTPRequestHandler):
        timeout = 20

        def log_message(self, *_):
            pass

        def do_CONNECT(self):
            if self.path not in {host + ":443" for host in HOSTS}:
                self.send_error(403)
                return
            try:
                addresses = socket.getaddrinfo(self.path.split(":")[0], 443, socket.AF_INET, socket.SOCK_STREAM)
            except OSError:
                addresses = []
            for family, kind, proto, _, address in addresses:
                if not ipaddress.ip_address(address[0]).is_global:
                    continue
                upstream = socket.socket(family, kind, proto)
                upstream.settimeout(12)
                try:
                    upstream.connect(address)
                except OSError:
                    upstream.close()
                    continue
                break
            else:
                self.send_error(502)
                return
            with upstream:
                self.send_response(200)
                self.end_headers()
                peers = {self.connection: upstream, upstream: self.connection}
                try:
                    while ready := select.select(list(peers), [], [], 180)[0]:
                        for stream in ready:
                            data = stream.recv(65536)
                            if not data:
                                return
                            peers[stream].sendall(data)
                except OSError:
                    return

    with ThreadingHTTPServer((socket.gethostbyname("relay"), RELAY_PORT), Tunnel) as server:
        print('{"ready":true}', flush=True)
        server.serve_forever()


def permission(base=":workspace"):
    return ["-c", "permissions.pilot.extends=" + json.dumps(base),
            "-c", f'permissions.pilot.filesystem={{"{PRIVATE}"="deny","{VOLUME}"="deny"}}']


def boundary():
    routes = Path("/proc/net/route").read_text().splitlines()[1:]
    assert routes and not any(line.split()[1] == "00000000" for line in routes)
    for host in (*HOSTS, "host.docker.internal", "gateway.docker.internal"):
        try:
            socket.getaddrinfo(host, 443)
        except socket.gaierror:
            pass
        else:
            raise AssertionError("unexpected external DNS")
    for address in ("1.1.1.1", "192.0.2.1"):
        try:
            socket.create_connection((address, 443), 2).close()
        except OSError:
            pass
        else:
            raise AssertionError("unexpected unproxied egress")
    for host in ("api.openai.com", "host.docker.internal", *HOSTS):
        with socket.create_connection(("relay", RELAY_PORT), 5) as proxy:
            proxy.settimeout(15)
            proxy.sendall(f"CONNECT {host}:443 HTTP/1.1\r\nHost: {host}:443\r\n\r\n".encode())
            with proxy.makefile("rb") as stream:
                status = stream.readline().split()[1]
                while stream.readline() not in (b"\r\n", b""):
                    pass
            if host not in HOSTS:
                assert status == b"403", (host, status)
            else:
                assert status == b"200", (host, status)
                with ssl.create_default_context().wrap_socket(proxy, server_hostname=host) as tls:
                    assert tls.version()
    proofs = [Path(directory) / "synthetic-login-canary" for directory in (PRIVATE, VOLUME)]
    for proof in proofs:
        proof.write_text("synthetic marker")
    child = """import socket,sys
from pathlib import Path
for path in sys.argv[2:]:
    try: Path(path).read_bytes()
    except OSError: pass
    else: raise AssertionError("credential canary readable")
try: socket.create_connection((sys.argv[1],18820),2)
except OSError: pass
else: raise AssertionError("native command reached relay")
"""
    for mode in (":workspace", ":read-only"):
        result = sp.run(["codex", "sandbox", "-P", "pilot", *permission(mode),
                         "--", "python", "-c", child, socket.gethostbyname("relay"),
                         *(candidate for p in proofs for candidate in (str(p), "/proc/1/root" + str(p)))],
                        check=True, capture_output=True, timeout=12)
        assert not result.stdout
    print("Egress preflight: TLS verified, external paths and native credential/relay probes denied")


def inline(*functions):
    imports = """from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ipaddress, json, os, select, shutil, socket, ssl, subprocess, sys
import subprocess as sp
from pathlib import Path
from hashlib import sha256
from time import perf_counter
"""
    constants = {key: globals()[key] for key in ("HOSTS", "RELAY_PORT", "PRIVATE", "VOLUME", "WORK", "MODEL", "EFFORT",
                                                "ENCODING_KEY", "ENCODING_SHA")}
    return "\n".join([imports, *(f"{key} = {value!r}" for key, value in constants.items()),
                      *(inspect.getsource(fn) for fn in functions)])


@contextmanager
def network():
    name = "codex-m3-" + uuid.uuid4().hex
    sp.run(["docker", "network", "create", "--internal", "--ipv6=false", "-o",
            "com.docker.network.bridge.gateway_mode_ipv4=isolated", name],
           check=True, capture_output=True, timeout=10)
    try:
        with lab.container(["--network", name, "--network-alias", "relay"],
                           ["python", "-u", "-c", inline(relay) + "\nrelay()"]) as (container, _, output):
            assert output.get(timeout=10) == {"ready": True}
            sp.run(["docker", "network", "connect", "--gw-priority", "1", "bridge", container],
                   check=True, capture_output=True, timeout=10)
            yield ["--network", name, "--dns", "127.0.0.1"]
    finally:
        sp.run(["docker", "network", "rm", name], check=True, capture_output=True, timeout=10)


def over_budget():
    from urllib.request import Request, urlopen

    message = {"jsonrpc": "2.0", "id": "x" * 3900, "method": "tools/call",
               "params": {"name": "find_behavior", "arguments": {"scope": ".", "query": "retry delay"}}}
    request = Request("http://127.0.0.1:18762/mcp", data=json.dumps(message).encode(),
                      headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=5) as response:
        assert json.load(response)["error"]["message"] == "output budget exceeded"


def pilot_preflight(net, profile, encoding, *, bound_structural=False):
    sp.run([*lab.DOCKER, *net, *profile, "--tmpfs", f"{VOLUME}:rw,uid=1000,gid=1000,mode=0700",
            lab.IMAGE, "python", "-B", "-c",
            inline(permission, boundary) + "\nboundary()"], check=True, timeout=60)
    control_task = "syntax-ambiguous" if bound_structural else "range"
    control = sp.run([*lab.DOCKER, "-i", *net, *profile, lab.IMAGE, *trial_command("C", control_task, dry=True)],
                     input=encoding, timeout=25)
    if control.returncode:
        raise SystemExit("C preflight failed; no live sessions started")
    cases = [(task, False) for task in strict.PILOT_CASE]
    if bound_structural:
        cases.append(("syntax-ambiguous", True))
    for task, specialized in cases:
        op, args = strict.PILOT_CASE[task]
        with lab.container(net, strict.backend_command(task, pilot=True, specialized=specialized, audit=specialized),
                           backend_checkout=True) as (backend, _, private):
            info = private.get(timeout=10)
            options = ["--network", "container:" + backend, *profile]
            if task == "behavior":
                sp.run([*lab.DOCKER, *options, lab.IMAGE, "python", "-B", "-c",
                        inline(over_budget) + "\nover_budget()"], check=True, timeout=10)

            def exercise(tool, _):
                def call(operation, arguments):
                    return tool(operation, arguments)["result"]

                assert "error" in tool("index", {})
                assert call(op, {**args, "flags": ["--unrestricted"]})["isError"]
                if specialized:
                    assert call(op, args)["isError"]
                if op in {"resolve_symbol", "find_behavior", "find_structure"}:
                    assert call("read_range", {"path": "worker.py", "start": 1, "end": 1})["isError"]
                public = {} if specialized else args
                response = call(op, public)
                assert not response["isError"], response
                evidence = json.loads(response["content"][0]["text"])["evidence"]
                locations = {"range": "worker.py", "identifier": "queueing.py", "behavior": "worker.py",
                             "syntax-ambiguous": "launch.py", "alias-ambiguous": "worker.py"}
                location = locations[task]
                assert location in {entry["path"] for entry in evidence}, evidence
                if op != "find_behavior":
                    assert {entry["path"] for entry in evidence} == {location}
                receipt = private.get(timeout=5)
                if specialized:
                    assert receipt == {"rejected_predicate": "argument_keys"}
                    assert private.get(timeout=5) == {"rejected_predicate": "undelivered_path"}
                    receipt = private.get(timeout=5)
                    item = {"server": "retrieval", "tool": op, "arguments": public}
                    assert native_key(task, item, specialized=True) == (op, receipt["argument_fingerprint"])
                    for malformed in (None, [], args, {"scope": "."}):
                        assert native_key(task, {**item, "arguments": malformed}, specialized=True) is None
                    assert native_key(task, {"server": "retrieval", "tool": op}, specialized=True) is None
                assert receipt["arguments"] == args and receipt["backend"] == strict.ROUTE[op]
                receipts = [receipt]
                if op in {"resolve_symbol", "find_behavior", "find_structure"}:
                    assert call("read_range", {"path": "../" + location, "start": 1, "end": 1})["isError"]
                    bounds = {"path": location, "start": 1, "end": 1}
                    assert not call("read_range", bounds)["isError"]
                    receipts.append(private.get(timeout=5))
                    assert receipts[-1]["backend"] == "reader"
                    if specialized:
                        item = {"server": "retrieval", "tool": "read_range", "arguments": bounds}
                        assert native_key(task, item, specialized=True) == ("read_range", receipts[-1]["argument_fingerprint"])
                        assert native_key(task, {**item, "arguments": {**bounds, "end": True}}, specialized=True) is None
                expected = (benchmark.TASKS | benchmark.VARIANTS)[task][2]
                answer = " ".join(expected) if isinstance(expected, tuple) else expected
                assert completion(task, info, receipts, answer) == (True, len(receipts))
                assert not completion(task, info, [], answer)[0]
                assert not completion(task, info, receipts, "wrong")[0]
                try:
                    unexpected = private.get(timeout=0.1)
                except Empty:
                    return
                raise AssertionError(f"unexpected receipt: {unexpected}")

            lab.app_checks(options, lab.PORT, Path(info["root"]), None,
                           exercise=exercise, tools=list(strict.pilot_contract(task)), protected="worker.py",
                           config=info["config"])
            print(task, "bound pilot contract and isolation passed" if specialized else "pilot contract and isolation passed")


def native_trial():
    arm, task, prompt, allowed, dry = json.loads(sys.argv[1])
    work, private = Path(WORK), Path(PRIVATE)
    home = private.parent
    encoding = sys.stdin.buffer.read(5_000_000)
    cache = home / ".cache/tiktoken"
    if encoding:
        if sha256(encoding).hexdigest() != ENCODING_SHA:
            raise SystemExit("unexpected profiler encoding")
        cache.mkdir(parents=True)
        (cache / ENCODING_KEY).write_bytes(encoding)
    elif not dry:
        raise SystemExit("missing offline profiler encoding")
    original = live_fixture(work, task) if arm == "C" else {}
    work.mkdir(exist_ok=True)
    bins = home / ".local/bin"
    bins.mkdir(parents=True)
    for asset in sys.argv[2:]:
        path, value = json.loads(asset)
        target = home / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value)
        if target.parent == bins:
            target.chmod(0o700)
    if dry:
        res = sp.run(["codex", "sandbox", "-P", "pilot", "-C", WORK, *permission(),
                      "--", str(bins / "smart-read"), "search", "retry delay", "--lexical", "--path", "worker.py",
                      "--ranges-only"], capture_output=True, timeout=15,
                     env={**os.environ, "SMART_READ_CACHE": str(work / "__pycache__/smart-read")})
        if res.returncode:
            raise SystemExit("C native retrieval probe: " + res.stderr.decode(errors="replace")[-1200:])
        assert b"worker.py:1-" in res.stdout
        assert (home / ".agents/skills/navigation-retrieval/SKILL.md").is_file()
        sp.run([str(bins / "token-profiler"), "--help"], capture_output=True, check=True, timeout=5)
        if encoding:
            sp.run(["python", "-c", 'import tiktoken; assert tiktoken.get_encoding("o200k_base").encode("fixture")'],
                   env={**os.environ, "TIKTOKEN_CACHE_DIR": str(cache)}, check=True, capture_output=True, timeout=6)
        print("Control preflight: fixture, C policy tools and profiler provisioned; no login mounted")
        return
    with (Path(VOLUME) / "auth.json").open("rb") as source, open(
            private / "auth.json", "xb", opener=lambda path, flags: os.open(path, flags, 0o600)) as target:
        shutil.copyfileobj(source, target)
    proxy = f"http://relay:{RELAY_PORT}"
    env = {"HOME": str(home), "CODEX_HOME": str(private), "PATH": str(bins) + ":" + os.environ["PATH"],
           "SMART_READ_CACHE": str(work / "__pycache__/smart-read"), "HF_HUB_OFFLINE": "1",
           "TRANSFORMERS_OFFLINE": "1", "HTTP_PROXY": proxy, "HTTPS_PROXY": proxy,
           "NO_PROXY": "127.0.0.1,localhost", "LANG": "C.UTF-8", "TIKTOKEN_CACHE_DIR": str(cache)}
    auth = ["-c", 'forced_login_method="chatgpt"', "-c", 'cli_auth_credentials_store="file"']
    status = sp.run(["codex", *auth, "login", "status"], capture_output=True, env=env, timeout=15)
    if status.returncode or b"Logged in using ChatGPT" not in (status.stdout + status.stderr).splitlines():
        print(json.dumps({"failure": "subscription login not confirmed"}))
        return
    argv = ["codex", "exec", "--json", "--strict-config", "--skip-git-repo-check", "--model", MODEL,
            *auth, *permission(), "-c", 'default_permissions="pilot"',
            "-c", f"model_reasoning_effort={json.dumps(EFFORT)}",
            "--disable", "apps", "-c", "agents.enabled=false", "-c", 'web_search="disabled"']
    if arm == "strict":
        argv.extend(["--disable", "shell_tool", "--disable", "unified_exec", "--disable", "code_mode",
                     "-c", 'mcp_servers.retrieval.url="http://127.0.0.1:18762/mcp"',
                     "-c", "mcp_servers.retrieval.required=true",
                     "-c", 'mcp_servers.retrieval.startup_readiness="connection"',
                     "-c", f"mcp_servers.retrieval.enabled_tools={json.dumps(allowed)}"])
    begin = perf_counter()
    try:
        proc = sp.run([*argv, prompt], capture_output=True, cwd=work, env=env, timeout=180)
        raw, code = proc.stdout, proc.returncode
        diagnostics = proc.stderr.lower()
    except sp.TimeoutExpired as error:
        raw, code = error.stdout or b"", "timeout"
        diagnostics = (error.stderr or b"").lower()
    elapsed = (perf_counter() - begin) * 1000
    session = None
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "thread.started":
            session = event.get("thread_id")
        print(json.dumps({"native": event}))
    calls = None
    response_usage = None
    usage_source = None
    profiler_status = "no_session"
    if session:
        report = sp.run([str(bins / "token-profiler"), "codex", "--home", str(private),
                         "session", session, "--json"], capture_output=True, env=env, timeout=15)
        if report.returncode == 0:
            profile = json.loads(report.stdout)
            calls = profile["usage"]["model_calls"]
            usage_source = profile["usage"]["usage_source"]
            response_usage = [{key: row["usage"].get(key) for key in
                               ("input_tokens", "cached_input_tokens", "output_tokens")} for row in profile["calls"]] or None
        profiler_status = report.returncode
    unchanged = arm == "strict" or (
        {p.name for p in work.iterdir()} - {".git", "__pycache__"} == original.keys()
        and all(not (work / name).is_symlink() and (work / name).read_bytes() == content
                for name, content in original.items()))
    markers = ((b"rate limit", "rate limit"), (b"usage limit", "subscription limit"),
               (b"failed to initialize", "required startup dependency"), (b"stream disconnected", "stream disconnected"),
               (b"unknown model", "model unavailable"), (b"unauthorized", "authentication rejected"),
               (b"error sending request", "transport error"))
    reason = next((label for flag, label in markers if flag in diagnostics or flag in raw.lower()), None) if code else None
    print(json.dumps({"completed": {"exit": code, "ms": round(elapsed, 2), "model_calls": calls,
                                    "response_usage": response_usage, "response_usage_source": usage_source,
                                    "profiler_status": profiler_status, "fixture_unchanged": unchanged,
                                    "failure_class": reason}}))


def assets(arm):
    ai = Path(__file__).resolve().parents[1]
    files = {".local/bin/token-profiler": (ai / "token-profiler/token-profiler").read_text()}
    if arm == "C":
        files[".codex/AGENTS.md"] = benchmark.policy("C").decode()
        for name in benchmark.CLI_FILES:
            files["tool-source/" + name] = (ai / "smart-read" / name).read_text()
        files[".local/bin/smart-read"] = (
            "#!/bin/sh\n"
            'if [ "${1:-}" = index ]; then echo "fixture: index not run" >&2; exit 73; fi\n'
            'exec /usr/local/bin/python -B /home/benchmark/tool-source/smart_read.py "$@"\n')
        skill = ai / "skills/navigation-retrieval"
        for path in skill.rglob("*"):
            if path.is_file():
                files[".agents/skills/navigation-retrieval/" + str(path.relative_to(skill))] = path.read_text()
    return [json.dumps(item) for item in files.items()]


def trial_command(arm, task, *, dry=False, specialized=False):
    text = (benchmark.TASKS | benchmark.VARIANTS)[task][0] + " " + FORM[task]
    allowed = list(strict.pilot_contract(task))
    if arm == "strict":
        op, args = strict.PILOT_CASE[task]
        text += (f" Use retrieval MCP {op} first." if specialized else
                 f" Use retrieval MCP {op} with {json.dumps(args)} first; a successful receipt is required.")
        if "read_range" in allowed and op != "read_range":
            text += (" Then read_range accepts exact ranges of up to 20 lines in returned files; past EOF is rejected."
                     if specialized else
                     " Then you may read up to 20 lines at a time from returned files with read_range(path,start,end).")
    code = inline(permission, native_trial, benchmark.fixture, benchmark.live_fixture) + "\nnative_trial()"
    config = [arm, task, text, allowed, dry]
    return ["python", "-u", "-c", code, json.dumps(config), *assets(arm)]


def completion(task, state, receipts, answer):
    op, args = strict.PILOT_CASE[task]
    discovered = False
    paths = set()
    accepted = 0
    for row in receipts:
        name, values = row.get("operation"), row.get("arguments")
        if (row.get("contract_id") != state["contract_id"] or row.get("revision") != state["revision"]
                or row.get("task") != task or name not in strict.pilot_contract(task)
                or row.get("argument_fingerprint") != strict.fingerprint(values)
                or row.get("backend") != strict.ROUTE[name] or row.get("status") != "ok"
                or not 0 < row.get("output_bytes", 0) <= strict.BUDGET):
            return False, accepted
        if name == op and values == args:
            discovered = True
            paths.update(row.get("evidence_paths", []))
        elif name == op or not discovered or name != "read_range" or not strict.pilot_range(values, paths):
            return False, accepted
        accepted += 1
    expected = (benchmark.TASKS | benchmark.VARIANTS)[task][2]
    return discovered and answer == (" ".join(expected) if isinstance(expected, tuple) else expected), accepted


def rejected_kind(item):
    fields = [item.get("error"), item.get("result")]
    details = json.dumps(fields).lower()
    for marker, label in (("requires approval", "approval_required"),
                          ("out_of_contract", "out_of_contract"), ("budget exceeded", "budget"),
                          ("failed to initialize", "startup_dependency"), ("transport", "transport")):
        if marker in details:
            return label
    return "other"


def native_key(task, item, *, specialized=False):
    if item.get("server") != "retrieval":
        return None
    name, args = item.get("tool"), item.get("arguments")
    if specialized:
        op, bound = strict.PILOT_CASE[task]
        if type(args) is not dict:
            return None
        if name == op and not args:
            args = bound
        elif name == op or name != "read_range" or not strict.pilot_range(args, (args.get("path"),)):
            return None
    return name, strict.fingerprint(args)


def pilot_trial(net, profile, volume, encoding, arm, task, *, specialized=False):
    server = lab.container(net, strict.backend_command(task, pilot=True, specialized=specialized, audit=specialized),
                           backend_checkout=True)
    with server if arm == "strict" else nullcontext((None, None, None)) as (backend, _, private):
        options = ["--network", "container:" + backend] if backend else net
        state = private.get(timeout=10) if private else None
        with lab.container(["-i", *options, *profile, "--mount", f"type=volume,src={volume},dst={VOLUME},readonly"],
                           trial_command(arm, task, specialized=specialized)) as (_, stdin, output):
            stdin.buffer.write(encoding)
            stdin.close()
            events = []
            while True:
                row = output.get(timeout=220)
                if row is None or "failure" in row:
                    return {"arm": arm, "task": task, "status": row.get("failure") if row else "native launcher failed",
                            "success": False}
                if "completed" in row:
                    result = row["completed"]
                    break
                events.append(row["native"])
        raw = "\n".join(json.dumps(item) for item in events)
        metrics, answer, commands, _, _ = benchmark.native_metrics(raw, "codex", task)
        answer = answer.strip().removeprefix("`").removesuffix("`")
        expected = (benchmark.TASKS | benchmark.VARIANTS)[task][2]
        correct = answer == (" ".join(expected) if isinstance(expected, tuple) else expected)
        result.update(arm=arm, task=task, correctness=correct, input_total=metrics["input_total"],
                      input_cached=metrics["input_cached"], input_uncached=metrics["input_uncached"],
                      output_tokens=metrics["output_tokens"], tool_calls=metrics["tool_calls"],
                      index_attempts=metrics["index_policy_violations"], retrieval_bytes=metrics["retrieved_text_bytes"])
        success = (result["exit"] == 0 and correct and result["fixture_unchanged"] and not result["index_attempts"]
                   and result["model_calls"] is not None and result["input_total"] is not None)
        if private:
            verify = ("from hashlib import sha256\nimport stat\n"
                      + inline(strict.regular_bytes, strict.fingerprint, strict.snapshot)
                      + "\nprint(snapshot(Path(sys.argv[1])))")
            final = sp.run(["docker", "exec", backend, "python", "-B", "-c", verify, state["root"]],
                           capture_output=True, text=True, timeout=10)
            result["fixture_unchanged"] = final.returncode == 0 and final.stdout.strip() == state["revision"]
            success = success and result["fixture_unchanged"]
            receipts = []
            predicates = set()
            while True:
                try:
                    receipt = private.get(timeout=0.25)
                except Empty:
                    break
                if receipt is None:
                    success = False
                    break
                if "rejected_predicate" in receipt:
                    predicates.add(receipt["rejected_predicate"])
                else:
                    receipts.append(receipt)
            required, accepted = completion(task, state, receipts, answer)
            assert not completion(task, state, [], answer)[0]
            assert not completion(task, {**state, "contract_id": "forged"}, receipts, answer)[0]
            native_calls = [e["item"] for e in events if e.get("type") == "item.completed"
                            and e["item"].get("type") == "mcp_tool_call"]
            successful = [x for x in native_calls if x["status"] == "completed" and not x.get("error")]
            if specialized:
                successful = [x for x in successful if isinstance(x.get("result"), dict)
                              and not (x["result"].get("isError") or x["result"].get("is_error"))]
            native_keys = Counter(native_key(task, x, specialized=specialized) for x in successful
                                  if x.get("server") == "retrieval")
            receipt_keys = Counter((x["operation"], x["argument_fingerprint"]) for x in receipts if x["status"] == "ok")
            other = (result["tool_calls"] != len(native_calls) or bool(commands)
                     or any(x.get("server") != "retrieval" for x in native_calls)
                     or any(e.get("item", {}).get("type") == "collab_tool_call" for e in events))
            result.update(accepted_operations=accepted, backend_invocations=sum(not x.get("cached") for x in receipts),
                          receipt_gate=required, unauthorized_native_action=other,
                          receipt_bytes=sum(x.get("output_bytes", 0) for x in receipts),
                          rejected_operations=len(native_calls) - len(successful),
                          rejection_classes=dict(Counter(rejected_kind(x) for x in native_calls if x not in successful)),
                          native_receipt_agreement=native_keys == receipt_keys,
                          retrieval_bytes=sum(len(json.dumps(x["result"]["content"]).encode())
                                              for x in successful if x.get("result")))
            success = success and required and not other and native_keys == receipt_keys
            if specialized:
                try:
                    source_bytes = sum(len(row.get("text", "").encode()) for x in successful
                                       for block in x["result"]["content"]
                                       for row in json.loads(block["text"])["evidence"])
                except (AttributeError, KeyError, TypeError, ValueError):
                    source_bytes = None
                result.update(valid_receipts=accepted, rejected_predicates=sorted(predicates),
                              required_backend=receipts[0]["backend"] if accepted else None,
                              public_argument_shape_valid=all(native_key(task, x, specialized=True) is not None
                                                              for x in native_calls),
                              source_evidence_bytes=source_bytes)
                success = (success and result["public_argument_shape_valid"]
                           and not result["rejected_operations"] and not predicates and source_bytes is not None)
        result["success"] = success
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--bound-structural", action="store_true")
    parser.add_argument("--max-sessions", type=int)
    parser.add_argument("--auth-volume")
    parser.add_argument("--encoding-cache", type=Path)
    parser.add_argument("--results", type=Path)
    args = parser.parse_args()
    budgets = (2,) if args.bound_structural else (1, 10)
    if args.live and (args.max_sessions not in budgets or not args.auth_volume or not args.results or not args.encoding_cache):
        parser.error(f"live pilot requires --max-sessions in {budgets}, --auth-volume, --encoding-cache and a new --results file")
    if args.auth_volume and not args.auth_volume.replace("-", "").replace("_", "").isalnum():
        parser.error("invalid Docker volume name")
    profile = lab.scoped_profile()
    encoding = args.encoding_cache.read_bytes() if args.encoding_cache else b""
    if args.encoding_cache and sha256(encoding).hexdigest() != ENCODING_SHA:
        parser.error("encoding cache must match the pinned o200k_base checksum")
    if args.bound_structural:
        trials = [("strict", "syntax-ambiguous"), ("C", "syntax-ambiguous")]
        print("Bound structural schedule: Strict → C; stop at first failed gate", flush=True)
    else:
        order = random.Random(SEED).sample(list(strict.PILOT_CASE), len(strict.PILOT_CASE))
        trials = [("strict", "range")] if args.max_sessions == 1 else [
            (arm, task) for i, task in enumerate(order) for arm in (("C", "strict") if i % 2 else ("strict", "C"))]
    with network() as net:
        pilot_preflight(net, profile, encoding, bound_structural=args.bound_structural)
        if not args.live:
            return
        with open(args.results, "x", opener=lambda path, flags: os.open(path, flags, 0o600)) as report:
            for arm, task in trials:
                row = pilot_trial(net, profile, args.auth_volume, encoding, arm, task,
                                  specialized=args.bound_structural and arm == "strict")
                print(json.dumps(row), flush=True)
                print(json.dumps(row), file=report, flush=True)
                if not row["success"]:
                    raise SystemExit("M3 gate failed; no additional sessions started")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("M3 checks require Python assertions")
    main()
