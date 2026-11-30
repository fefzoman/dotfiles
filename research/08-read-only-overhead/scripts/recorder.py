"""Loopback-only Responses recorder that runs one child command, then stops. Opens no outbound sockets.

capture:  record each request, reply with a non-retryable HTTP 400.
complete: record each request, reply with the minimal stream from codex-rs/core/tests/common/responses.rs
          (response.created, one assistant message, response.completed) at rust-v0.172.0.
"""
import argparse
import itertools
import json
import subprocess as sp
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

KEPT_HEADERS = {"content-type", "content-encoding", "accept", "openai-beta", "user-agent", "originator", "version",
                "anthropic-version", "anthropic-beta", "x-app"}


def sse(events):
    return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()


COMPLETE = sse([{"type": "response.created", "response": {"id": "resp_r8"}},
                {"type": "response.output_item.done", "item": {"type": "message", "role": "assistant", "id": "msg_r8",
                                                               "content": [{"type": "output_text", "text": "ok"}]}},
                {"type": "response.completed", "response": {"id": "resp_r8", "usage": {
                    "input_tokens": 0, "input_tokens_details": None, "output_tokens": 0,
                    "output_tokens_details": None, "total_tokens": 0}}}])
REJECT = json.dumps({"error": {"message": "research-8 recorder: capture only", "type": "invalid_request_error",
                               "code": "research_8_capture"}}).encode()
# Anthropic Messages streaming and error shapes, from the public Messages API documentation.
MESSAGES_COMPLETE = sse([
    {"type": "message_start", "message": {"id": "msg_r8", "type": "message", "role": "assistant", "model": "recorder",
                                          "content": [], "stop_reason": None, "stop_sequence": None,
                                          "usage": {"input_tokens": 0, "output_tokens": 0}}},
    {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}},
    {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": "ok"}},
    {"type": "content_block_stop", "index": 0},
    {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 1}},
    {"type": "message_stop"}])
MESSAGES_REJECT = json.dumps({"type": "error", "error": {"type": "invalid_request_error",
                                                         "message": "research-8 recorder: capture only"}}).encode()


def serve(mode, out, port):
    log = []
    counter = itertools.count()

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_):
            pass

        def handle_one(self, body):
            index = next(counter)
            start = time.monotonic()
            (out / f"{index:03d}.body").write_bytes(body)
            route = self.path.split("?", 1)[0].rstrip("/")
            is_responses = self.command == "POST" and route.endswith("/responses")
            is_messages = self.command == "POST" and route.endswith("/v1/messages")
            if is_responses and mode == "complete":
                status, kind, payload = 200, "text/event-stream", COMPLETE
            elif is_responses:
                status, kind, payload = 400, "application/json", REJECT
            elif is_messages and mode == "complete":
                status, kind, payload = 200, "text/event-stream", MESSAGES_COMPLETE
            elif is_messages:
                status, kind, payload = 400, "application/json", MESSAGES_REJECT
            else:
                status, kind, payload = 404, "application/json", b"{}"
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            self.wfile.flush()
            log.append({"index": index, "method": self.command, "path": self.path, "status": status,
                        "bytes": len(body), "first_byte": start, "response_end": time.monotonic(),
                        "headers": {k.lower(): v for k, v in self.headers.items() if k.lower() in KEPT_HEADERS},
                        "header_names": sorted(k.lower() for k in self.headers)})

        def do_POST(self):
            self.handle_one(self.rfile.read(int(self.headers.get("Content-Length") or 0)))

        def do_GET(self):
            self.handle_one(b"")

    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, log


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("capture", "complete"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--port", type=int, default=18080)
    parser.add_argument("--timeout", type=float, default=90)
    parser.add_argument("command", nargs="+")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    server, log = serve(args.mode, args.out, args.port)
    began = time.monotonic()
    with open(args.out / "stdout", "wb") as stdout, open(args.out / "stderr", "wb") as stderr:
        try:
            code = sp.run(args.command, stdout=stdout, stderr=stderr, timeout=args.timeout).returncode
        except sp.TimeoutExpired:
            code = "timeout"
    ended = time.monotonic()
    server.shutdown()
    (args.out / "run.json").write_text(json.dumps({"mode": args.mode, "exit": code, "process_start": began,
                                                   "process_exit": ended, "requests": log}, indent=2) + "\n")
    print(json.dumps({"exit": code, "requests": [(r["method"], r["path"], r["status"]) for r in log]}))


if __name__ == "__main__":
    main()
