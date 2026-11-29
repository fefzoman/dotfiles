"""Compare frozen and contract-bound M3 with synthetic fixtures and no model turns."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from queue import Empty
import subprocess
import sys
from tempfile import TemporaryDirectory

import benchmark
import strict_m0_smoke as lab
import strict_m2 as strict
import strict_m3 as pilot


def exercise(task, op, args, bound, budget_only):
    from statistics import median
    from urllib.request import Request, urlopen

    def rpc(method, params, ident=1):
        request = json.dumps({"jsonrpc": "2.0", "id": ident, "method": method, "params": params}).encode()
        assert len(request) <= 4096
        begin = perf_counter()
        with urlopen(Request("http://127.0.0.1:18762/mcp", data=request,
                             headers={"Content-Type": "application/json"}), timeout=15) as response:
            payload = response.read()
        return json.loads(payload), len(payload), (perf_counter() - begin) * 1000

    tools = rpc("tools/list", {})[0]["result"]["tools"]
    offered = {tool["name"]: tool for tool in tools}
    follow = task in {"behavior", "syntax-ambiguous", "alias-ambiguous"}
    assert set(offered) == ({op, "read_range"} if follow else {op})
    assert all(tool["annotations"]["readOnlyHint"] for tool in tools)
    assert offered[op]["inputSchema"] == {"type": "object", "required": [] if bound else list(args),
                                         "properties": {} if bound else
                                         {key: {"type": "string" if type(val) is str else "integer"}
                                          for key, val in args.items()}, "additionalProperties": False}
    required = (op, {} if bound else args)

    def call(name, values, status="ok"):
        reply, size, elapsed = rpc("tools/call", {"name": name, "arguments": values})
        result = reply["result"]
        value = json.loads(result["content"][0]["text"])
        assert value["status"] == status and result["isError"] == (status != "ok"), value
        if status != "ok":
            assert value == {"status": status}
        return (value.get("evidence", []), len(json.dumps(result["content"]).encode()), size, elapsed)

    if budget_only:
        reply, size, _ = rpc("tools/call", {"name": required[0], "arguments": required[1]}, "x" * 3830)
        assert size <= 4096 and reply["error"]["message"] == "output budget exceeded", reply
        call("read_range", {"path": "launch.py", "start": 1, "end": 1}, "out_of_contract")
        call(*required)
        call("read_range", {"path": "launch.py", "start": 1, "end": 1})
        print("{}")
        return

    rejected = 0

    def reject(name, values):
        nonlocal rejected
        call(name, values, "out_of_contract")
        rejected += 1

    reject("index", {})
    reject(op, None)
    reject(op, {**required[1], "flags": ["unexpected"]})
    for key, value in args.items():
        reject(op, {**args, key: "unexpected" if type(value) is str else value + 1})
    if bound:
        reject(op, args)
    if follow:
        reject("read_range", {"path": "launch.py" if task == "syntax-ambiguous" else "worker.py", "start": 1, "end": 1})

    first = call(*required)
    rows = first[0]
    seq, measured = [required], [first]
    if task == "range":
        answer = "base: " + rows[1]["text"].split("return ", 1)[1].split(" ** ", 1)[0]
    elif task == "identifier":
        assert len(rows) == 1
        answer = rows[0]["path"]
    else:
        # Structural context is chosen from the hit; worker.py is the existing preflight's sample.
        hit = rows[0] if task == "syntax-ambiguous" else next(row for row in rows if row["path"] == "worker.py")
        end = hit["line"] if task == "syntax-ambiguous" else 1
        start = max(1, end - 3)
        read = {"path": hit["path"], "start": start, "end": end}
        seq.append(("read_range", read))
        measured.append(call(*seq[-1]))
        context = measured[-1][0]
        assert [row["line"] for row in context] == list(range(start, end + 1))
        function = next(row["text"].split("def ", 1)[1].split("(", 1)[0]
                        for row in context if row["text"].startswith("def "))
        answer = {"behavior": f"{hit['path']} {function}", "alias-ambiguous": f"worker.{function}",
                  "syntax-ambiguous": function}[task]
        reject("read_range", {**read, "path": "../" + hit["path"]})
        for a, b in ((True, 1), (0, 1), (2, 1), (1, 21)):
            reject("read_range", {**read, "start": a, "end": b})
        if task == "syntax-ambiguous":
            assert len(rows) == 1 and end == 4 and hit["path"] == "launch.py", rows
            reject("read_range", {**read, "path": "decoy.py"})
            full = call("read_range", {**read, "start": 1, "end": 19})[0]
            assert len(full) == 19 and full[-1]["text"] == "        return None\n"
            for a, b in ((1, 20), (20, 20)):
                reject("read_range", {**read, "start": a, "end": b})

    warm = [sum(call(*args)[3] for args in seq) for _ in range(15)]
    source = sum(len(row.get("text", "").encode()) for result in measured for row in result[0])
    print(json.dumps({"schema": json.dumps(tools), "answer": answer, "source_bytes": source,
                      "content_bytes": sum(x[1] for x in measured), "wire_bytes": sum(x[2] for x in measured),
                      "cold_http_ms": sum(x[3] for x in measured), "warm_http_ms": median(warm),
                      "rejected": rejected, "sequence_length": len(seq)}))


def probe(task, bound, profile, encoding, *, budget_only=False):
    op, args = strict.PILOT_CASE[task]
    with lab.container(["--network", "none"], strict.backend_command(task, pilot=True, specialized=bound, audit=True),
                       backend_checkout=True) as (name, _, private):
        state = private.get(timeout=10)
        options = ["--network", "container:" + name, *profile]
        code = pilot.inline(exercise) + "\nexercise(*json.loads(sys.argv[1]))"
        result = subprocess.check_output([*lab.DOCKER, *options, lab.IMAGE, "python", "-B", "-c", code,
                                          json.dumps([task, op, args, bound, budget_only])], timeout=45)
        row = json.loads(result)
        ledger, predicates = [], set()
        while True:
            try:
                record = private.get(timeout=0.25)
            except Empty:
                break
            if "rejected_predicate" in record:
                predicates.add(record["rejected_predicate"])
            else:
                ledger.append(record)
        if budget_only:
            assert predicates == {"undelivered_path"} and len(ledger) == 2
            assert ledger[0]["cached"] and not ledger[1]["cached"]
            return

        assert {"operation", "argument_keys"} <= predicates
        assert ("fixed_arguments" in predicates) == (not bound)
        count = row["sequence_length"]
        sequence = ledger[:count]
        answer = row.pop("answer")
        assert pilot.completion(task, state, sequence, answer) == (True, count), task
        assert not pilot.completion(task, state, [], answer)[0]
        assert not pilot.completion(task, state, sequence, "wrong")[0]
        for override in ({"contract_id": "forged"}, {"backend": "unexpected"}, {"output_bytes": strict.BUDGET + 1},
                         {"revision": "changed"}, {"argument_fingerprint": "forged"}):
            assert not pilot.completion(task, state, [{**sequence[0], **override}, *sequence[1:]], answer)[0]
        if task == "syntax-ambiguous":
            assert {"undelivered_path", "argument_types", "range_bounds", "range_past_eof"} <= predicates
            assert [record["status"] for record in ledger[count:count + 3]] == ["ok", "out_of_contract", "out_of_contract"]
            assert not pilot.completion(task, state, ledger, answer)[0]
            assert all(record["backend"] == "reader" for record in ledger[count:count + 3])
        extra = 3 if task == "syntax-ambiguous" else 0
        assert len(ledger) == count * 16 + extra
        assert all(record["cached"] and record["status"] == "ok" for record in ledger[count + extra:])
        assert all(not record["cached"] for record in sequence)
        row.update(schema_tokens=len(encoding.encode(row.pop("schema"))), predicates=sorted(predicates),
                   backend_invocations=count, backend_ms=sum(record["backend_ms"] for record in sequence))
        _, _, text, tools, _ = json.loads(pilot.trial_command("strict", task, specialized=bound)[-2])
        base = (benchmark.TASKS | benchmark.VARIANTS)[task][0] + " " + pilot.FORM[task]
        assert text.startswith(base)
        row.update(task_text_tokens=len(encoding.encode(base)), prompt_tokens=len(encoding.encode(text)),
                   contract_suffix_tokens=len(encoding.encode(text[len(base):])))
        def native(tool, _):
            response = tool(op, {} if bound else args)["result"]
            assert response["isError"] is False

        lab.app_checks(options, lab.PORT, Path(state["root"]), None, exercise=native,
                       tools=tools, protected="worker.py", config=state["config"])
        return row


def main():
    import tiktoken

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--encoding-cache", type=Path, required=True)
    args = parser.parse_args()
    if (args.encoding_cache.name != pilot.ENCODING_KEY
            or sha256(args.encoding_cache.read_bytes()).hexdigest() != pilot.ENCODING_SHA):
        parser.error("encoding cache must match the pinned o200k_base filename and checksum")
    os.environ["TIKTOKEN_CACHE_DIR"] = str(args.encoding_cache.resolve().parent)
    encoding = tiktoken.get_encoding("o200k_base")
    with TemporaryDirectory() as tmp:
        fixture = benchmark.live_fixture(Path(tmp), "range")
    print(json.dumps({"control_policy_tokens": len(encoding.encode(benchmark.policy("C").decode())),
                      "control_repo_instructions_tokens": len(encoding.encode(fixture["AGENTS.md"].decode()))}),
          flush=True)
    profile = lab.scoped_profile()
    for task in strict.PILOT_CASE:
        for bound in (False, True):
            row = probe(task, bound, profile, encoding)
            print(json.dumps({"task": task, "specialized": bound, **row}), flush=True)
    for bound in (False, True):
        probe("syntax-ambiguous", bound, profile, encoding, budget_only=True)
    print("Offline specialization: PASS; oversized responses did not unlock follow-up reads")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("offline checks require Python assertions")
    main()
