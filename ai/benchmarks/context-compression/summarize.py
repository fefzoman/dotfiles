"""Summarize private run traces without publishing source, commands or paths."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
from statistics import median

import tiktoken

from tasks import FIXTURE, MODULE, answer_ok

ENCODING = tiktoken.get_encoding("o200k_base")
SKILL = "ai/skills/navigation-retrieval/SKILL.md"
ANCHORS = {
    "cache": "def sql_parser(",
    "guard": "def read_current(",
    "decorated": "def resolve",
    "oversized": "def oversized",
    "small": "Feature parity",
}


def tokens(value):
    return len(ENCODING.encode(value, disallowed_special=()))


def read_trial(path):
    row = json.loads(path.read_text())
    events = [json.loads(line) for line in path.with_name("events.jsonl").read_text().splitlines()]
    times_path = path.with_name("completion-times.json")
    times = json.loads(times_path.read_text()) if times_path.exists() else {}
    completed = [e["item"] for e in events if e["type"] == "item.completed"]
    commands = [i for i in completed if i["type"] == "command_execution"]
    task = row["task"]
    source = MODULE if task in ("cache", "guard") else "ai/AGENTS.md" if task == "small" else FIXTURE
    retrieved = []
    instructions = []
    for item in commands:
        command, output = item["command"], item["aggregated_output"]
        if SKILL in command or ("AGENTS.md" in command and "# Agent Policy" in output):
            instructions.append(output)
        elif (source in command or ANCHORS[task] in output) and not re.search(r"\b(?:unittest|git diff)\b", command):
            retrieved.append(item)
    first = next((times.get(i["id"]) for i in retrieved if ANCHORS[task] in i["aggregated_output"]), None)
    extracts = [i for i in commands if re.search(r"\bsmart-read extract\b", i["command"])]
    counts = Counter(i["command"] for i in retrieved)
    row.update(
        first_evidence_seconds=first,
        shell_events=len(commands),
        command_result_tokens_est=sum(tokens(i["aggregated_output"]) for i in commands),
        retrieval_tokens_est=sum(tokens(i["aggregated_output"]) for i in retrieved),
        instruction_read_tokens_est=sum(map(tokens, instructions)),
        exact_repeated_retrieval_commands=sum(count - 1 for count in counts.values()),
        extract_commands=len(extracts),
        extraction_errors=sum(i["exit_code"] != 0 for i in extracts),
    )
    if task in ("small", "decorated", "oversized"):
        answer = "\n".join(i["text"] for i in completed if i["type"] == "agent_message")
        row["accepted"] = row["exit"] == 0 and not row["changed"] and answer_ok(task, answer)
    return row


METRICS = {
    "input": lambda r: r["usage"]["input_tokens"],
    "cached": lambda r: r["usage"]["cached_input_tokens"],
    "output": lambda r: r["usage"]["output_tokens"],
    "reasoning": lambda r: r["usage"]["reasoning_output_tokens"],
    **{k: (lambda r, k=k: r[k]) for k in (
        "visible_calls", "shell_events", "command_result_tokens_est", "retrieval_tokens_est",
        "instruction_read_tokens_est", "first_evidence_seconds", "seconds",
        "exact_repeated_retrieval_commands", "extract_commands", "extraction_errors")},
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--rows", action="store_true", help="print redacted per-trial JSONL")
    args = parser.parse_args()
    rows = [read_trial(p) for p in sorted(args.directory.glob("*/metrics.json"))]
    if args.rows:
        for row in rows:
            print(json.dumps(row, separators=(",", ":")))
        return
    for name, subset in (("all", rows), *((task, [r for r in rows if r["task"] == task])
                                          for task in sorted({r["task"] for r in rows})),
                         ("eligible", [r for r in rows if r["task"] != "small"])):
        print(name)
        for arm in "ABC":
            samples = [r for r in subset if r["arm"] == arm]
            usable = [r for r in samples if r["usage"] is not None]
            print(arm, f'{sum(r["accepted"] for r in samples)}/{len(samples)}', end=" ")
            for metric, value in METRICS.items():
                values = sorted(value(r) for r in usable if value(r) is not None)
                if values:
                    print(f"{metric}={median(values):g}/{values[math.ceil(.9 * len(values)) - 1]:g}", end=" ")
            print()
    indexed = {(r["task"], r["repeat"], r["arm"]): r for r in rows}
    for (task, repeat, arm), candidate in sorted(indexed.items()):
        if arm != "C" or candidate["usage"] is None:
            continue
        for baseline in "AB":
            other = indexed.get((task, repeat, baseline))
            if not other or other["usage"] is None:
                continue
            delta = {k: round(value(other) - value(candidate), 3) for k, value in METRICS.items()
                     if value(other) is not None and value(candidate) is not None}
            print("paired baseline minus C", task, repeat, baseline, json.dumps(delta, separators=(",", ":")))


if __name__ == "__main__":
    main()
