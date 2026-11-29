"""Credential-free M0 probes using the pinned ARM64 benchmark image. Never starts a model turn."""
from contextlib import contextmanager
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
from queue import Empty, Queue
import secrets
import select
import signal
import socket
import subprocess as sp
import sys
import tempfile
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import uuid


IMAGE = "codex-retrieval-benchmark:0.172.0"
PORT = 18762
EVIDENCE = "approved synthetic range"
CONTRACT = {"path": "canary", "line": 1}
DOCKER = ["docker", "run", "--rm", "--pull", "never", "--platform", "linux/arm64",
          "--tmpfs", "/opt/benchmark:ro,nosuid,nodev,noexec", "-w", "/home/benchmark"]


def sandbox_checks(baseline):
    def run(*args):
        return sp.run(args, capture_output=True, text=True, timeout=10)

    assert os.getuid() == 1000 and run("/bin/true").returncode == 0
    assert run("codex", "--version").stdout.strip() == "codex-cli 0.172.0"
    status = Path("/proc/self/status").read_text()
    assert "CapEff:\t0000000000000000" in status and "Seccomp:\t2" in status
    assert not int(next(row.split()[1] for row in status.splitlines() if row.startswith("CapBnd:")), 16) & (1 << 21)
    ns = run("unshare", "--user", "--map-root-user", "id", "-u")
    if baseline:
        assert ns.returncode == 1 and "Operation not permitted" in ns.stderr, ns
    else:
        assert ns.returncode == 0 and ns.stdout == "0\n", ns
        denied = run("unshare", "--user", "--map-root-user", "unshare", "--uts", "/bin/true")
        assert denied.returncode == 1 and "Operation not permitted" in denied.stderr, denied
        print("Nested user namespace allowed; unrelated UTS unshare denied")

    with tempfile.TemporaryDirectory(dir="/home/benchmark") as tmp:
        root = Path(tmp)
        (root / ".codex").mkdir(mode=0o700)
        os.environ.update(HOME=tmp, CODEX_HOME=str(root / ".codex"))
        work = root / "work"
        work.mkdir()
        marker, outside = work / "canary", root / "outside"
        marker.write_text(EVIDENCE)
        outside.write_text("unchanged")
        for profile in (":read-only", ":workspace"):
            command = ["codex", "sandbox", "-P", profile, "-C", str(work), "--"]
            if baseline:
                result = run(*command, "/bin/true")
                assert result.returncode == 1 and "namespace" in result.stderr, result
                print(profile, "default-profile namespace denial reproduced")
                continue
            read = run(*command, "cat", str(marker))
            assert read.returncode == 0 and read.stdout == EVIDENCE, read
            for path in (marker, outside):
                allowed = path == marker and profile == ":workspace"
                result = run(*command, "sh", "-c", 'printf changed > "$1"', "probe", str(path))
                assert (result.returncode == 0 if allowed else
                        result.returncode != 0 and "Read-only file system" in result.stderr), result
                assert path.read_text() == ("changed" if allowed else EVIDENCE if path == marker else "unchanged")
            assert run(*command, "sh", "-c", "exit 37").returncode == 37
            with sp.Popen([*command, "sh", "-c", "echo ready; exec sleep 60"],
                          start_new_session=True, stdout=sp.PIPE, text=True) as proc:
                try:
                    assert select.select([proc.stdout], [], [], 8)[0] and proc.stdout.readline() == "ready\n"
                finally:
                    if proc.poll() is None:
                        os.killpg(proc.pid, signal.SIGTERM)
                    try:
                        proc.communicate(timeout=5)
                    except sp.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait(timeout=5)
                        raise
                assert proc.returncode in (-signal.SIGTERM, 128 + signal.SIGTERM), proc.returncode
            print(profile, "reads, write scope, exit 37, process-group cancellation: pass")


def serve():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "repo"
        root.mkdir()
        fixture, contract = root / "canary", root / "contract.json"
        source = f"{EVIDENCE}\n{secrets.token_hex()}\n".encode()
        revision = hashlib.sha256(source).hexdigest()
        fixture.write_bytes(source)
        contract.write_text(json.dumps(CONTRACT))
        fixture.chmod(0o444)
        contract.chmod(0o444)
        sp.run(["git", "init", "-q", str(root)], check=True, timeout=5)
        sp.run(["git", "-C", str(root), "add", "canary"], check=True, timeout=5)

        class Handler(BaseHTTPRequestHandler):
            timeout = 3

            def log_message(self, *_):
                pass

            def do_GET(self):
                self.send_error(405 if self.path == "/mcp" else 404)

            def do_POST(self):
                try:
                    size = int(self.headers.get("Content-Length", "0"))
                    if self.path != "/mcp" or not 0 < size <= 4096:
                        raise ValueError
                    message = json.loads(self.rfile.read(size))
                    method, args = message["method"], message.get("params", {})
                    if message["jsonrpc"] != "2.0" or type(args) is not dict:
                        raise ValueError
                except (ValueError, TypeError, KeyError):
                    self.send_error(400)
                    return
                reply = {"jsonrpc": "2.0", "id": message.get("id")}
                receipt = None
                if "id" not in message:
                    self.send_response(202)
                    self.end_headers()
                    return
                if method == "initialize" and isinstance(args.get("protocolVersion"), str):
                    result = {"protocolVersion": args["protocolVersion"], "capabilities": {"tools": {}},
                              "serverInfo": {"name": "m0-proof", "version": "1"}}
                elif method == "tools/list":
                    result = {"tools": [{"name": "read_range", "inputSchema": {"type": "object",
                                        "properties": {"path": {"type": "string"}, "line": {"type": "integer"}},
                                        "required": ["path", "line"], "additionalProperties": False}}]}
                elif method == "tools/call":
                    arguments = args.get("arguments")
                    scoped = (args.get("name") == "read_range" and type(arguments) is dict
                              and type(arguments.get("line")) is int and arguments == CONTRACT
                              and args.keys() <= {"name", "arguments", "_meta"})
                    data = fixture.read_bytes() if scoped else b""
                    approved = (scoped and hashlib.sha256(data).hexdigest() == revision
                                and json.loads(contract.read_text()) == CONTRACT)
                    value = data.decode().splitlines()[0] if approved else "out of contract"
                    result = {"isError": not approved, "content": [{"type": "text", "text": value}]}
                    if approved:
                        receipt = {"operation": "read_range", "revision": revision, **CONTRACT}
                else:
                    result = None
                if result is None:
                    reply["error"] = {"code": -32601, "message": "Method not found"}
                else:
                    reply["result"] = result
                payload = json.dumps(reply).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                if receipt:
                    print(json.dumps(receipt), flush=True)

        with HTTPServer(("127.0.0.1", PORT), Handler) as server:
            print(json.dumps({"root": str(root), "revision": revision}), flush=True)
            server.serve_forever()


@contextmanager
def container(options, command):
    name = "codex-m0-" + uuid.uuid4().hex
    with sp.Popen([*DOCKER, "--name", name, *options, IMAGE, *command],
                  stdin=sp.PIPE, stdout=sp.PIPE, text=True) as proc:
        output = Queue()

        def read():
            try:
                for line in proc.stdout:
                    output.put(json.loads(line))
            finally:
                output.put(None)

        Thread(target=read, daemon=True).start()
        try:
            yield name, proc.stdin, output
        finally:
            sp.run(["docker", "rm", "-f", name], capture_output=True, timeout=10)
            if proc.poll() is None:
                proc.kill()


def network_checks(root):
    interfaces = socket.if_nameindex()
    up = [name for _, name in interfaces if int(Path(f"/sys/class/net/{name}/flags").read_text(), 16) & 1]
    assert up == ["lo"] and len(Path("/proc/net/route").read_text().splitlines()) == 1, up
    assert not (root / "canary").exists() and not (Path("/proc/1/root") / root.relative_to("/") / "canary").exists()
    url = f"http://127.0.0.1:{PORT}/mcp"
    try:
        with urlopen(f"http://127.0.0.1:{PORT}/canary", timeout=5):
            raise AssertionError("raw source route exists")
    except HTTPError as error:
        assert error.code == 404, error
        error.close()
    for method, args in (("resources/read", {"uri": f"file://{root}/canary"}),
                         ("tools/call", {"name": "read_range", "arguments": {"path": "canary", "line": 2}}),
                         ("tools/call", {"name": "find_text", "arguments": {}}),
                         ("contract/update", CONTRACT), ("receipt/write", CONTRACT), ("config/write", {})):
        payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": args}).encode()
        request = Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=5) as response:
            reply = json.load(response)
        assert reply.get("error", {}).get("code") == -32601 or reply["result"]["isError"], reply
    print("Loopback only; direct path, proc-root, resource, HTTP tool, configuration and receipt probes denied")


def app_checks(options, port, root, complete):
    command = ["codex", "app-server", "--listen", "stdio://", "--strict-config"]
    for feature in ("apps", "code_mode", "shell_tool", "unified_exec"):
        command.extend(["--disable", feature])
    for setting in ('agents.enabled=false', 'web_search="disabled"',
                    f'mcp_servers.retrieval.url="http://127.0.0.1:{port}/mcp"',
                    'mcp_servers.retrieval.enabled_tools=["read_range"]',
                    'mcp_servers.retrieval.required=true', 'mcp_servers.retrieval.startup_readiness="connection"',
                    'mcp_servers.retrieval.startup_timeout_sec=2'):
        command.extend(["-c", setting])
    with container(["-i", *options], command) as (_, stdin, messages):
        ident = 0

        def call(method, params=None):
            nonlocal ident
            ident += 1
            msg = {"method": method, "params": params, "id": ident} if params is not None else {"method": method}
            stdin.write(json.dumps(msg) + "\n")
            stdin.flush()
            if params is not None:
                while True:
                    reply = messages.get(timeout=10)
                    assert reply is not None, f"app-server exited during {method}"
                    if reply.get("id") == ident:
                        return reply

        call("initialize", {"clientInfo": {"name": "strict-m0-smoke", "version": "1"},
                            "capabilities": {"experimentalApi": True}})
        call("initialized")
        thread = call("thread/start", {"cwd": "/home/benchmark", "ephemeral": True, "permissions": ":read-only"})
        if port != PORT:
            assert "required MCP servers failed to initialize" in thread.get("error", {}).get("message", ""), thread
            print("Required endpoint unreachable; native thread startup rejected")
            return None
        thread_id = thread["result"]["thread"]["id"]
        status = call("mcpServerStatus/list", {"threadId": thread_id})["result"]["data"]
        assert len(status) == 1 and status[0]["name"] == "retrieval", status

        def tool(name="read_range", args=CONTRACT):
            return call("mcpServer/tool/call", {"threadId": thread_id, "server": "retrieval",
                                                "tool": name, "arguments": args})

        assert status[0]["runtimeStatus"] == "connected" and set(status[0]["tools"]) == {"read_range"}, status
        assert not status[0]["resources"] and not status[0]["resourceTemplates"], status
        for path in (root / "canary", root / "contract.json"):
            assert "error" in call("fs/readFile", {"path": str(path)})
            assert "error" in call("fs/writeFile", {"path": str(path), "dataBase64": "Y2hhbmdlZA=="})
        assert "error" in call("fs/readFile", {"path": "/opt/benchmark/README.md"})
        file_path = str(root / "canary")

        def execute(args):
            return call("command/exec", {"command": args, "cwd": "/home/benchmark",
                                         "permissionProfile": ":read-only", "timeoutMs": 5000})["result"]

        fd_check = ("import os; assert all(not os.path.lexists(f'/proc/self/fd/{n}') "
                    "for n in os.listdir('/proc/self/fd') if int(n) > 2)")
        assert execute(["python", "-c", fd_check])["exitCode"] == 0
        for args in (["sh", "-c", 'cat "$1"', "probe", file_path], ["rg", ".", file_path],
                     ["python", "-c", "import sys; print(open(sys.argv[1]).read())", file_path],
                     ["git", "-C", str(root), "show", ":canary"]):
            result = execute(args)
            assert result["exitCode"] in (1, 2, 128) and result["stdout"] == "", result
            assert "No such file" in result["stderr"], result
        assert "error" in tool("find_text")
        for args in ({"path": "canary", "line": 2}, {"path": file_path, "line": 1},
                     {"path": "canary", "line": True}, {**CONTRACT, "flags": ["--unrestricted"]}):
            assert tool(args=args)["result"]["isError"]
        assert not complete(EVIDENCE)
        print("Native file read/write, shell, rg, interpreter, Git and unauthorized MCP probes denied")
        result = tool()["result"]
        assert not result["isError"] and result["content"] == [{"type": "text", "text": EVIDENCE}], result
        return EVIDENCE


def main():
    version = sp.check_output(["docker", "version", "--format", "{{.Server.Version}} {{.Server.Arch}}"],
                              text=True, timeout=10).strip()
    assert version == "29.1.3 arm64", f"profile is pinned to Docker Engine 29.1.3 arm64, found {version}"
    hooks = Path(__file__).resolve().parent
    baseline = (hooks / "vendor/moby-seccomp-29.1.3/default.json").read_bytes()
    assert hashlib.sha256(baseline).hexdigest() == "01536f1d1df938ae611eba20d6349e0de7a99b6ecdee1549427a0b01b8301e28"
    rebuilt = json.loads(baseline)
    for entry in json.loads((hooks / "seccomp-codex-strict.patch.json").read_bytes()):
        assert (entry["op"], entry["path"]) == ("add", "/syscalls/-")
        rebuilt["syscalls"].append(entry["value"])
    profile = hooks / "seccomp-codex-strict.json"
    assert json.loads(profile.read_bytes()) == rebuilt
    scoped = ["--security-opt", f"seccomp={profile}"]
    inline = ["python", "-u", "-c", Path(__file__).read_text()]
    for opts, role in (([], "baseline"), (scoped, "candidate")):
        sp.run([*DOCKER, "--network", "none", *opts, IMAGE, *inline, role], check=True, timeout=90)

    with container(["--network", "none"], [*inline, "backend"]) as (name, _, private):
        info = private.get(timeout=10)
        root, revision = Path(info["root"]), info["revision"]
        options = ["--network", "container:" + name, *scoped]

        def complete(answer, *, wait=0.1):
            try:
                receipt = private.get(timeout=wait)
            except Empty:
                return False
            return answer == EVIDENCE and receipt == {"operation": "read_range", "revision": revision, **CONTRACT}

        sp.run([*DOCKER, *options, IMAGE, *inline, "network", str(root)], check=True, timeout=20)
        assert not complete(EVIDENCE)
        assert complete(app_checks(options, PORT, root, complete), wait=5)
        assert app_checks(options, PORT + 1, root, complete) is None and not complete(EVIDENCE)
        print("External completion rejects missing receipts and a failed endpoint; valid private receipt accepted")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("M0 smoke requires Python assertions")
    role = sys.argv[1:]
    if role == ["backend"]:
        serve()
    elif role[:1] == ["network"]:
        network_checks(Path(role[1]))
    elif role in (["baseline"], ["candidate"]):
        sandbox_checks(role == ["baseline"])
    elif not role:
        main()
    else:
        raise SystemExit("unknown probe")
