"""Native discovery and Claude tool dispatch against a loopback scripted endpoint (no model)."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from threading import Thread

import install_guard as install


TOOLS = [
    ("Read", {"file_path": "marker.txt"}),
    ("Grep", {"pattern": "retrieval fixture", "path": "marker.txt", "output_mode": "content"}),
    ("Bash", {"command": "smart-read search 'fixture --semantic'"}),
    ("Bash", {"command": "smart-read search fixture --profile balanced"}),
    ("Bash", {"command": "smart-read index --lexical"}),
    ("Bash", {"command": "smart-read search native-denied"}),
    ("Bash", {"command": "smart-read search no-rule-matches"}),
    ("Bash", {"command": "smart-read index --lexical"}),
    ("Bash", {"command": "smart-read search fixture --lexical -k 5 --max-tokens 1024"}),
]


def codex_hooks(binary, cwd, env):
    messages = [
        {"id": 1, "method": "initialize", "params": {
            "clientInfo": {"name": "retrieval-fixture", "version": "1"}, "capabilities": {"experimentalApi": True}}},
        {"method": "initialized"},
        {"id": 2, "method": "hooks/list", "params": {"cwds": [str(cwd)]}},
    ]
    with subprocess.Popen([binary, "app-server", "--listen", "stdio://"], cwd=cwd, env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as process:
        def query():
            for item in messages:
                process.stdin.write(json.dumps(item) + "\n")
            process.stdin.flush()
            for line in process.stdout:
                result = json.loads(line)
                if result.get("id") == 2:
                    replies.append(result)
                    return

        replies = []
        request = Thread(target=query, daemon=True)
        request.start()
        try:
            request.join(timeout=10)
        finally:
            process.terminate()
            process.wait(timeout=5)
    assert replies, "Codex did not return hooks/list"
    entries = replies[0]["result"]["data"]
    assert len(entries) == 1 and not entries[0]["errors"], entries
    return [h for h in entries[0]["hooks"] if h.get("statusMessage") == install.MARKER]


def claude(binary, directory, cwd, env, *, removed=False):
    requests = []
    policy = directory / "retrieval-policy.json"
    good_policy = policy.read_bytes()
    tools = [TOOLS[4]] if removed else TOOLS

    class Endpoint(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_POST(self):
            if self.path.split("?")[0] != "/v1/messages":
                self.send_error(404)
                return
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append(request)
            step = len(requests) - 1
            if step == 7:
                policy.write_bytes(b"{invalid fixture policy")
            elif step == 8:
                policy.write_bytes(good_policy)
            index = f"fixture_{step}"
            event = lambda kind, **data: {"type": kind, **data}
            messages = [event("message_start", message={
                "id": f"msg_{index}", "role": "assistant", "type": "message", "model": request["model"],
                "content": [], "stop_reason": None, "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 0},
            })]
            if step < len(tools):
                name, inp = tools[step]
                block = {"type": "tool_use", "id": f"toolu_{index}", "name": name, "input": {}}
                delta = {"type": "input_json_delta", "partial_json": json.dumps(inp)}
                reason = "tool_use"
            else:
                block = {"type": "text", "text": ""}
                delta = {"type": "text_delta", "text": "fixture done"}
                reason = "end_turn"
            messages.extend([
                event("content_block_start", index=0, content_block=block),
                event("content_block_delta", index=0, delta=delta),
                event("content_block_stop", index=0),
                event("message_delta", delta={"stop_reason": reason, "stop_sequence": None}, usage={"output_tokens": 1}),
                event("message_stop"),
            ])
            raw = "".join(f"event: {item['type']}\ndata: {json.dumps(item)}\n\n" for item in messages).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

    with HTTPServer(("127.0.0.1", 0), Endpoint) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = subprocess.run([binary, "-p", "--output-format", "json", "--max-turns", "12",
                                     "Native retrieval fixture"], cwd=cwd, capture_output=True, text=True, timeout=55,
                                    env={**env, "ANTHROPIC_API_KEY": "fixture-not-a-key",
                                         "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}"})
        finally:
            server.shutdown()
            thread.join(timeout=5)
    assert result.returncode == 0, (result.returncode, result.stdout, result.stderr)
    assert len(requests) == len(tools) + 1, len(requests)
    outputs = {item["tool_use_id"]: item for message in requests[-1]["messages"]
               for item in message["content"] if isinstance(item, dict) and item.get("type") == "tool_result"}
    if removed:
        assert "fixture stdout: index --lexical" in json.dumps(outputs["toolu_fixture_0"]), outputs
        print("Claude rollback: native allow executes the fixture again after unregistering and restarting.")
        return
    grep_available = True
    for i in range(len(TOOLS)):
        result = outputs[f"toolu_fixture_{i}"]
        output = json.dumps(result)
        if i == 1 and "No such tool available: Grep" in output:
            grep_available = False
            continue
        assert (install.guard.DENIAL in output) == (i == 4), output
        assert bool(result.get("is_error")) == (4 <= i < 7), output
        if i < 2:
            assert "retrieval fixture" in output, output
        elif i < 4 or i >= 7:
            assert "fixture stdout:" in output, output
    assert (cwd / "calls.txt").read_text().splitlines() == [
        "search fixture --semantic", "search fixture --profile balanced", "index --lexical",
        "search fixture --lexical -k 5 --max-tokens 1024"]
    assert not (directory / "retrieval-events.jsonl").exists()
    assert (directory / "retrieval-unhealthy").is_file()
    print(f"Claude: native Read, unchanged searches, hook index denial, native deny/headless ask, no telemetry; "
          f"malformed policy failed open; Grep {'exercised' if grep_available else 'not exposed by this native session'}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=install.guard.SUPPORTED)
    args = parser.parse_args()
    binary, version, _ = install.installed_agent(args.agent)
    required = install.guard.SUPPORTED[args.agent]
    if version != required:
        parser.error(f"legacy fixture requires {args.agent} {required}; found {version or 'none'}")
    with tempfile.TemporaryDirectory(prefix="retrieval-native-") as tmp:
        home = Path(tmp).resolve()
        cwd, bins = home / "repo", home / ".local/bin"
        cwd.mkdir()
        bins.mkdir(parents=True)
        (cwd / "marker.txt").write_text("retrieval fixture\n")
        fake = bins / "smart-read"
        fake.write_text("#!/bin/sh\nprintf '%s\\n' \"$*\" >> calls.txt\nprintf 'fixture stdout: %s\\n' \"$*\"\n")
        fake.chmod(0o700)
        env = {
            "HOME": str(home), "PATH": f"{bins}:{os.environ['PATH']}", "TMPDIR": str(home),
            "USER": os.environ.get("USER", "fixture"), "SHELL": "/bin/bash",
            "DISABLE_TELEMETRY": "1", "DISABLE_AUTOUPDATER": "1", "DISABLE_NON_ESSENTIAL_MODEL_CALLS": "1",
            "NO_PROXY": "127.0.0.1,localhost", "HTTP_PROXY": "http://127.0.0.1:1", "HTTPS_PROXY": "http://127.0.0.1:1",
        }
        profile = home / f"{args.agent} user profile"
        profile.mkdir()
        env["CODEX_HOME" if args.agent == "codex" else "CLAUDE_CONFIG_DIR"] = str(profile)
        if args.agent == "claude":
            (profile / "settings.json").write_text(json.dumps({
                "permissions": {"allow": ["Read", "Grep", "Bash(smart-read search fixture --profile balanced)",
                                          "Bash(smart-read search 'fixture --semantic')", "Bash(smart-read index --lexical)",
                                          "Bash(smart-read search fixture --lexical -k 5 --max-tokens 1024)"],
                                "deny": ["Bash(smart-read search native-denied)"]},
            }))
        sub = [sys.executable, install.__file__]
        def configure(action):
            subprocess.run([*sub, action, "--agent", args.agent], env=env, cwd=cwd, check=True, timeout=15)
        directory = home / ".config/dotfiles/retrieval-guard"
        directory.mkdir(parents=True, mode=0o700)
        p = directory / "retrieval-policy.json"
        p.touch(mode=0o600)
        default = json.loads((install.SOURCE / p.name).read_text())
        p.write_text(json.dumps(default | {"mode": "off"}))
        configure("install")
        if args.agent == "codex":
            assert codex_hooks(binary, cwd, env) == []
        p.write_text(json.dumps(json.loads(p.read_text()) | {"mode": "enforce"}))
        configure("install")
        if args.agent == "codex":
            [hook] = codex_hooks(binary, cwd, env)
            assert (hook["eventName"], hook["matcher"], hook["trustStatus"]) == ("preToolUse", "Bash", "untrusted")
            print("Codex: one Bash PreToolUse hook discovered; still untrusted. No trust bypass.")
        else:
            claude(binary, directory, cwd, env)
        configure("remove")
        if args.agent == "codex":
            assert codex_hooks(binary, cwd, env) == []
            print("Codex rollback: native discovery no longer lists the hook.")
        else:
            claude(binary, directory, cwd, env, removed=True)


if __name__ == "__main__":
    main()
