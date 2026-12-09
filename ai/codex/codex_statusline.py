"""Render the Codex footer from the thread snapshot supplied over MCP stdio."""

import json
import sys

URI = "ui://dotfiles-statusline/footer"
PROMPT_GRAY = "#928374"  # shortcut: Gruvbox bright black until Codex supports ANSI 90.
TOOL = {
    "name": "statusline", "title": "Dotfiles status line",
    "inputSchema": {"type": "object", "properties": {}},
    "_meta": {"openai/ui": {"entrypoints": [{"type": "statusline", "resourceUri": URI}]}},
}


def compact(count):
    for scale, suffix in ((1_000_000, "M"), (1_000, "K")):
        if count >= scale:
            return f"{count / scale:.1f}".removesuffix(".0") + suffix
    return str(count)


def colored(text, color):
    return {"type": "text", "props": {"color": color}, "children": [text]}


def render(state):
    thread = state.get("thread", {})
    model = thread.get("model", {})
    model_label = f"{model.get('display_name') or 'Codex'}/{model.get('reasoning_level') or 'default'}"
    parts = [colored(model_label, PROMPT_GRAY)]
    usage = thread.get("usage", {})
    context = usage.get("context", {})
    size, used = context.get("used_tokens"), context.get("used_percentage")
    window = context.get("context_window_size")
    parts.append(f"Context: {compact(size) if size is not None else '--'}" +
                 (f"/{compact(window)}" if window else "") +
                 (f" - {used}%" if used is not None else ""))
    if total := usage.get("total"):
        fresh = total["total_input_tokens"] - total["cache_read_input_tokens"]
        parts += [colored(f"In: {compact(fresh)}", PROMPT_GRAY),
                  colored(f"Out: {compact(total['output_tokens'])}", "cyan")]
    limits = []
    for limit in state.get("account", {}).get("rate_limits", []):
        if limit.get("limit_id") != "codex":
            continue
        for key in ("primary_limit", "secondary_limit"):
            if quota := limit.get(key):
                minutes = quota.get("window_minutes")
                label = {300: "5h", 10080: "weekly"}.get(minutes, f"{minutes}m" if minutes else key.replace("_", " "))
                remaining = min(100, max(0, 100 - quota["used_percent"]))
                limits.extend([f", {label} " if limits else f"Limit: {label} ", colored(f"{remaining:.0f}%", "#C23E73")])
    if limits:
        parts.append({"type": "text", "children": limits})
    children = [
        part + " ·" if isinstance(part, str) else {"type": "text", "children": [part, " ·"]}
        for part in parts[:-1]
    ] + parts[-1:]
    return {"type": "row", "props": {"gap": 1, "wrap": "wrap"}, "children": children}


def respond(method, params):
    if method == "initialize":
        return {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}, "resources": {}},
                "serverInfo": {"name": "dotfiles-statusline", "version": "1.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "resources/list":
        return {"resources": [{"uri": URI, "name": "footer", "mimeType": "application/json"}]}
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method == "resources/read" and params.get("uri") == URI:
        state = params.get("_meta", {}).get("com.openai/codex-statusline-state", {})
        return {"contents": [{"uri": URI, "mimeType": "application/json", "text": json.dumps(render(state))}]}
    if method == "tools/call" and params.get("name") == TOOL["name"]:
        return {"content": [{"type": "text", "text": f"Read {URI} to render the status line."}]}
    raise ValueError("Unknown method or target")


if __name__ == "__main__":
    for line in sys.stdin.buffer:
        reply = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line)
            if not isinstance(request, dict) or not isinstance(request.get("method"), str):
                raise ValueError("Invalid request")
            if "id" not in request:
                continue
            reply["id"] = request["id"]
            reply["result"] = respond(request["method"], request.get("params", {}))
        except json.JSONDecodeError:
            reply["error"] = {"code": -32700, "message": "Parse error"}
        except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
            reply["error"] = {"code": -32602, "message": "Invalid request or parameters"}
        print(json.dumps(reply), flush=True)
