"""Phase 2: split captured request bodies into components and count o200k_base tokens (local-estimate).

Emits component names, token counts and hashes only, never component text.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path

import tiktoken

PRIVATE = Path.home() / ".local/share/dotfiles-retrieval-research/research-8/captures"
OUT = Path(__file__).resolve().parents[1] / "prefix-inventory.json"
ENC = tiktoken.get_encoding("o200k_base")
VOLATILE = {"prompt_cache_key", "client_metadata"}


def tokens(text):
    return len(ENC.encode(text))


def label(item, part):
    text = part.get("text", "")
    tag = re.match(r"\s*<([\w -]+)>", text)
    if tag:
        return tag.group(1)
    if text.startswith("# AGENTS.md instructions"):
        return "agents_md"
    # The pinned client sends base instructions as the untagged developer message.
    return "base_instructions" if item.get("role") == "developer" else f"{item.get('role')}_text"


def components(body):
    found = {}

    def add(name, text):
        name = name if name not in found else f"{name}#{sum(k.split('#')[0] == name for k in found) + 1}"
        found[name] = {"tokens": tokens(text), "sha256": hashlib.sha256(text.encode()).hexdigest()[:16]}

    for item in body["input"]:
        if item.get("type") == "additional_tools":
            for tool in item["tools"]:
                name = "tool:" + (tool.get("name") or tool.get("namespace") or tool.get("type"))
                shell = {k: v for k, v in tool.items() if k != "tools"}
                add(name, json.dumps(shell, separators=(",", ":")))
                for child in tool.get("tools") or []:
                    add(f"{name}/{child.get('name') or child.get('type')}", json.dumps(child, separators=(",", ":")))
            continue
        parts = item.get("content") if isinstance(item.get("content"), list) else []
        for part in parts:
            add(label(item, part), part.get("text", ""))
        if not parts:
            add(f"item:{item.get('type')}", json.dumps(item, separators=(",", ":")))
    params = {k: v for k, v in body.items() if k != "input" and k not in VOLATILE}
    add("request_params", json.dumps(params, separators=(",", ":")))
    return found


def messages_components(body):
    """Anthropic Messages body: system blocks by position, tools by name, message blocks by role/position/tag."""
    found = {}

    def add(name, text):
        found[name] = {"tokens": tokens(text), "sha256": hashlib.sha256(text.encode()).hexdigest()[:16]}

    system = body.get("system") or []
    for i, block in enumerate([{"text": system}] if isinstance(system, str) else system):
        add(f"system[{i}]", block.get("text", ""))
    for tool in body.get("tools") or []:
        add("tool:" + str(tool.get("name") or tool.get("type")), json.dumps(tool, separators=(",", ":")))
    for i, message in enumerate(body.get("messages") or []):
        blocks = message["content"] if isinstance(message["content"], list) else [{"type": "text", "text": message["content"]}]
        for j, block in enumerate(blocks):
            text = block.get("text", "") if block.get("type") == "text" else json.dumps(block, separators=(",", ":"))
            tag = re.match(r"\s*<([\w-]+)>", text)
            add(f"msg{i}.{message['role']}[{j}]" + (f"<{tag.group(1)}>" if tag else ""), text)
    params = {k: v for k, v in body.items() if k not in {"system", "tools", "messages", "metadata"}}
    add("request_params", json.dumps(params, separators=(",", ":")))
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", help="capture stage directory name under --root")
    parser.add_argument("--root", type=Path, default=PRIVATE)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    root = args.root / args.stage / "captures"
    matrix = json.loads((args.root / args.stage / "matrix.json").read_text())
    arms = {}
    for arm in matrix["arms"]:
        run = json.loads((root / arm / "run.json").read_text())
        posts = [r for r in run["requests"] if r["method"] == "POST"]
        assert posts, f"{arm}: no request captured"
        # The first request is the production shape; later ones are client fallbacks after the capture 400.
        body = json.loads((root / arm / f"{posts[0]['index']:03d}.body").read_bytes())
        parts = messages_components(body) if "messages" in body else components(body)
        arms[arm] = {"argv_delta": matrix["arms"][arm], "body_bytes": posts[0]["bytes"], "posts": len(posts),
                     "total_tokens": sum(p["tokens"] for p in parts.values()), "components": parts}
    base = arms["baseline"]["components"]
    for arm, data in arms.items():
        comp = data["components"]
        data["delta_tokens"] = data["total_tokens"] - arms["baseline"]["total_tokens"]
        data["removed"] = {k: base[k]["tokens"] for k in base.keys() - comp.keys()}
        data["added"] = {k: comp[k]["tokens"] for k in comp.keys() - base.keys()}
        data["changed"] = {k: comp[k]["tokens"] - base[k]["tokens"] for k in base.keys() & comp.keys()
                           if comp[k]["sha256"] != base[k]["sha256"]}
    repeat = arms["baseline-repeat"]
    report = {"stage": args.stage, "tokenizer": f"tiktoken {tiktoken.__version__} o200k_base (local-estimate)",
              "image": matrix["image"], "prompt_sha256": matrix["prompt_sha256"],
              "baseline_repeat_diff": {**repeat["removed"], **repeat["added"], **repeat["changed"]},
              "arms": arms}
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"baseline total {arms['baseline']['total_tokens']}; repeat diff: {report['baseline_repeat_diff']}")
    for name, part in sorted(base.items(), key=lambda kv: -kv[1]["tokens"]):
        print(f"  {part['tokens']:>6}  {name}")
    for arm, data in arms.items():
        print(f"{arm:24} total={data['total_tokens']:>6} delta={data['delta_tokens']:>6} "
              f"removed={data['removed']} added={data['added']} changed={data['changed']}")


if __name__ == "__main__":
    main()
