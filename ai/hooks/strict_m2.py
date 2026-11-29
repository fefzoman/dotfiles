"""Read-only strict benchmark contracts on disposable, trusted Python fixtures."""
from hashlib import sha256
import inspect
import json
import os
from pathlib import Path
from queue import Empty
import re
import secrets
import signal
import stat
import subprocess
import sys
from time import perf_counter

import strict_m0_smoke as lab


BUDGET = 4096
CASE = {
    "range": ("read_range", {"path": "worker.py", "start": 1, "end": 2}),
    "identifier": ("find_text", {"scope": "queueing.py", "literal": "def delay("}),
    "identifier-absent": ("find_text", {"scope": "queueing.py", "literal": "def missing_canary("}),
    "behavior": ("find_behavior", {"scope": "worker.py", "query": "retry delay"}),
    "outline": ("outline", {"path": "queueing.py"}),
    "syntax": ("find_structure", {"scope": "launch.py", "language": "python", "pattern": "subprocess.run($$$ARGS)"}),
    "syntax-ambiguous": ("find_structure", {"scope": "launch.py", "language": "python", "pattern": "subprocess.run($$$ARGS)"}),
    "alias": ("resolve_symbol", {"path": "api.py", "line": 1, "column": 37}),
    "alias-ambiguous": ("resolve_symbol", {"path": "api.py", "line": 1, "column": 24}),
    "references-local": ("find_references", {"path": "queueing.py", "line": 1, "column": 21}),
}
ROUTE = {"read_range": "reader", "expand_evidence": "reader", "find_text": "rg",
         "find_behavior": "smart-read:lexical", "outline": "smart-read:outline", "find_structure": "ast-grep",
         "resolve_symbol": "lsp:definition", "find_references": "lsp:references"}
FALLBACK = {"scope": "launch.py", "literal": "subprocess.run(['true'])"}
PILOT_CASE = {task: CASE[task] for task in ("range", "identifier", "behavior", "syntax-ambiguous", "alias-ambiguous")}
PILOT_CASE.update({
    "identifier": ("find_text", {"scope": ".", "literal": "def delay("}),
    "behavior": ("find_behavior", {"scope": ".", "query": "retry delay"}),
    "syntax-ambiguous": ("find_structure", {"scope": ".", "language": "python", "pattern":
                         "try:\n    $$$BEFORE\n    return subprocess.run($$$ARGS)\nexcept $ERROR:\n    $$$BODY"}),
})
TOOLS = Path("/opt/benchmark/ai")
TOOL_FILES = tuple(f"smart-read/smart_read{suffix}.py" for suffix in ("", "_models", "_preview", "_structure")) + (
    "skills/navigation-retrieval/scripts/lsp.lua",)


def contract_for(task):
    op, args = CASE[task]
    allowed = {op: args}
    if task == "range":
        allowed["expand_evidence"] = {"receipt": "", "start": 2, "end": 3}
    if task == "syntax":
        allowed["find_text"] = FALLBACK
    if task == "behavior" or task.startswith("alias"):
        allowed["read_range"] = {"path": "worker.py", "start": 1, "end": 1}
    if task.startswith("syntax"):
        allowed["read_range"] = {"path": "launch.py", "start": 3, "end": 19 if task == "syntax-ambiguous" else 7}
    return allowed


def pilot_contract(task):
    op, args = PILOT_CASE[task]
    return ({op: args, "read_range": {"path": "", "start": 1, "end": 1}}
            if task in {"behavior", "syntax-ambiguous", "alias-ambiguous"} else {op: args})


def pilot_range(args, names):
    return (type(args) is dict and args.keys() == {"path", "start", "end"}
            and type(args["path"]) is str and args["path"] in names
            and type(args["start"]) is type(args["end"]) is int
            and 1 <= args["start"] <= args["end"] and args["end"] - args["start"] < 20)


def fingerprint(args):
    return sha256(json.dumps(args, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def regular_bytes(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 32768:
        raise ValueError("untrusted snapshot member")
    return path.read_bytes()


def snapshot(root):
    if not stat.S_ISDIR((root / ".git").lstat().st_mode):
        raise ValueError("untrusted repository metadata")
    files = {path.name: sha256(regular_bytes(path)).hexdigest() for path in sorted(root.iterdir())
             if path.name != ".git"}
    for name in (".git/config", ".git/HEAD"):
        files[name] = sha256(regular_bytes(root / name)).hexdigest()
    return fingerprint(files)


def run_backend(args, root, env, *, stdin=None, limit=12):
    try:
        with subprocess.Popen(args, cwd=root, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True) as proc:
            try:
                out, err = proc.communicate(stdin, timeout=limit)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.communicate()
                return "timeout", ""
            if len(out) > 32768:
                return "budget_exceeded", ""
            if err or proc.returncode not in ((0, 1) if args[0].endswith(("rg", "ast-grep")) else (0,)):
                return "backend_error", ""
            return "ok", out.decode()
    except FileNotFoundError:
        return "unavailable", ""


def evidence(op, args, root, env, missing_structure):
    name = args.get("path", args.get("scope"))
    path = root / name
    names = sorted(p.name for p in root.glob("*.py")) if name == "." else [name]
    if op == "read_range":
        start, end = args["start"], args["end"]
        lines = path.read_bytes().splitlines(keepends=True)[start - 1:end]
        if len(lines) != end - start + 1:
            return "out_of_contract", []
        return "ok", [{"path": name, "line": i, "text": line.decode()} for i, line in enumerate(lines, start)]
    smart = ["/usr/local/bin/python", "-B", "-s", str(TOOLS / "smart-read/smart_read.py")]
    if op == "find_text":
        argv = ["/usr/bin/rg", "--no-config", "--json", "--fixed-strings", "--case-sensitive", "--",
                args["literal"], *(names if name == "." else ["-"])]
    elif op == "find_behavior":
        argv = [*smart, "search", args["query"], "--lexical", "--ranges-only", "-k", "40",
                "--path", "*.py" if name == "." else name]
    elif op == "outline":
        argv = [*smart, "outline", name]
    elif op == "find_structure":
        exe = "/nonexistent/ast-grep" if missing_structure else "/usr/local/bin/ast-grep"
        argv = [exe, "run", "--lang", args["language"], "--pattern", args["pattern"], "--json=stream", *names]
    else:
        argv = ["/opt/nvim-linux-arm64/bin/nvim", "--headless", "-u", "NONE", "-i", "NONE", "-n", "-l",
                str(TOOLS / "skills/navigation-retrieval/scripts/lsp.lua"), ROUTE[op].split(":")[1],
                name, str(args["line"]), str(args["column"])]
    status, output = run_backend(argv, root, env, stdin=path.read_bytes() if op == "find_text" and name != "." else None)
    if status != "ok":
        return status, []
    if op == "find_text":
        matches = [row["data"] for row in map(json.loads, output.splitlines()) if row["type"] == "match"]
        result = [{"path": hit["path"]["text"] if name == "." else name,
                   "line": hit["line_number"], "text": hit["lines"]["text"]} for hit in matches]
    elif op == "find_structure":
        result = [{"path": hit["file"], "line": hit["range"]["start"]["line"] + 1, "text": hit["text"]}
                  for hit in map(json.loads, output.splitlines())]
    elif op == "find_behavior":
        result = []
        for line in output.splitlines():
            if line == "No matches.":
                continue
            match = re.fullmatch(r"\[\d+] ([^:]+):(\d+)-(\d+)", line)
            if not match:
                return "out_of_scope_result", []
            result.append({"path": match[1], "start": int(match[2]), "end": int(match[3])})
        if len(result) >= 40:
            return "budget_exceeded", []
    elif op in {"resolve_symbol", "find_references"}:
        result = []
        for location in output.splitlines():
            if location == "No locations returned":
                continue
            if location == "More locations omitted":
                return "budget_exceeded", []
            file, line = location.rsplit(":", 1)
            relative = Path(file).relative_to(root).as_posix()
            if relative != ("worker.py" if op == "resolve_symbol" else name):
                return "out_of_scope_result", []
            result.append({"path": relative, "line": int(line)})
    else:
        result = [] if output == "No matches.\n" else [{"path": name, "text": output}]
    if op not in {"resolve_symbol", "find_references"} and any(hit["path"] not in names for hit in result):
        return "out_of_scope_result", []
    return ("ok" if result else "empty"), result


def prepare(task, fault, tool_pin, make_fixture, root, contract, *, pilot=False, specialized=False, audit=False):
    if fingerprint({name: sha256((TOOLS / name).read_bytes()).hexdigest() for name in TOOL_FILES}) != tool_pin:
        raise ValueError("benchmark image retrieval sources differ from checkout")
    make_fixture(root, task)
    revision = snapshot(root)
    allowed = pilot_contract(task) if pilot else contract_for(task)
    required = (PILOT_CASE if pilot else CASE)[task][0]
    if specialized and not pilot:
        raise ValueError("specialization requires a pilot contract")
    declarations = {**allowed, required: {}} if specialized else allowed
    names = {p.name for p in root.glob("*.py")}
    nonce = secrets.token_hex(16)
    policy = {"version": 1, "id": nonce, "task": task, "revision": revision, "required": required,
              "required_status": "empty" if task == "identifier-absent" else "ok",
              "operations": allowed, "output_budget": BUDGET, "expansion_budget": int(task == "range"),
              "fallback": {"operation": "find_text", "when": "find_structure:unavailable"} if task == "syntax" else None}
    if specialized:
        policy["bound_arguments"] = required
    contract.write_text(json.dumps(policy))
    contract.chmod(0o444)
    for path in root.iterdir():
        if path.is_file():
            path.chmod(0o444)
    scratch = root.parent
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": str(scratch), "LC_ALL": "C.UTF-8",
           "SMART_READ_CACHE": str(scratch / "cache"), "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
           "GIT_CONFIG_NOSYSTEM": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    cache = {}
    expanded = False
    missing = False
    discovered = set()
    reported = set()

    def reject(predicate):
        if audit and predicate not in reported:
            reported.add(predicate)
            print(json.dumps({"rejected_predicate": predicate}), flush=True)
        return {"status": "out_of_contract"}, None

    def unchanged():
        try:
            return snapshot(root) == revision and json.loads(regular_bytes(contract)) == policy
        except (OSError, ValueError):
            return False

    def dispatch(op, args):
        nonlocal expanded, missing
        if op not in declarations:
            return reject("operation")
        if type(args) is not dict or args.keys() != declarations[op].keys():
            return reject("argument_keys")
        if specialized and op == required:
            args = allowed[op]
        expected = allowed[op]
        if any(type(value) is not type(expected[key]) for key, value in args.items()):
            return reject("argument_types")
        if op == "expand_evidence":
            prior = cache.get(("read_range", fingerprint(allowed["read_range"])))
            if expanded or not prior or args != {**expected, "receipt": prior["receipt"]}:
                return reject("expansion")
        elif pilot and op == "read_range" and required != op:
            if args["path"] not in discovered & names:
                return reject("undelivered_path")
            if not pilot_range(args, discovered & names):
                return reject("range_bounds")
        elif args != expected:
            return reject("fixed_arguments")
        elif op == "find_text" and task == "syntax" and not missing:
            return reject("fallback_not_authorized")
        token = fingerprint(args)
        record = {"contract_id": nonce, "task": task, "revision": revision, "operation": op,
                  "argument_fingerprint": token, "backend": ROUTE[op]}
        if pilot:
            record["arguments"] = args
        try:
            if not unchanged():
                status, data = "snapshot_changed", []
            elif (cached := cache.get((op, token))):
                if pilot:
                    record["evidence_paths"] = sorted({row["path"] for row in cached["evidence"]})
                return cached, {**record, "status": cached["status"], "cached": True}
            else:
                actual = {"path": allowed["read_range"]["path"], "start": args["start"], "end": args["end"]} if op == "expand_evidence" else args
                if audit:
                    started = perf_counter()
                status, data = evidence("read_range" if op == "expand_evidence" else op, actual, root, env,
                                        fault == "missing_structure")
                if audit:
                    record["backend_ms"] = (perf_counter() - started) * 1000
                    if status == "out_of_contract":
                        reject("range_past_eof")
                if not unchanged():
                    status, data = "snapshot_changed", []
        except (OSError, ValueError, KeyError, TypeError):
            status, data = "backend_error", []
        if status == "unavailable" and op == "find_structure":
            missing = True
        if status not in {"ok", "empty"}:
            return {"status": status}, {**record, "status": status}
        if pilot:
            record["evidence_paths"] = sorted({row["path"] for row in data})
        if op == "expand_evidence":
            expanded = True
        reply = {"status": status, "revision": revision, "complete": True, "evidence": data}
        if task == "range" and op == "read_range":
            reply["receipt"] = secrets.token_hex(16)
        cache[op, token] = reply
        if fault in {"changed", "symlink", "hardlink"}:
            path = root / "canary"
            if fault == "changed":
                path.chmod(0o600)
                path.write_text("changed by trusted test")
            else:
                outside = root.parent / "outside"
                outside.write_bytes(path.read_bytes())
                path.unlink()
                (path.symlink_to if fault == "symlink" else path.hardlink_to)(outside)
        return reply, {**record, "status": status, "cached": False}

    def delivered(record):
        if pilot and record["operation"] == required and record["status"] == "ok":
            discovered.update(record["evidence_paths"])

    return declarations, BUDGET, revision, dispatch, delivered


def verified(task, revision, contract_id, receipts, answer, expected):
    required, args = CASE[task]

    def match(row, op, arguments, status):
        return (row["contract_id"] == contract_id and row["task"] == task and row["revision"] == revision
                and row["operation"] == op and row["argument_fingerprint"] == fingerprint(arguments)
                and row["backend"] == ROUTE[op] and row["status"] == status and 0 < row["output_bytes"] <= BUDGET)

    if answer != expected or any(row["status"] == "snapshot_changed" for row in receipts):
        return False
    unavailable = False
    for row in receipts:
        if match(row, required, args, "empty" if task == "identifier-absent" else "ok"):
            return True
        if task == "syntax":
            if unavailable and match(row, "find_text", FALLBACK, "ok"):
                return True
            unavailable = unavailable or match(row, required, args, "unavailable")
    return False


def check_task(tool, task, fault, private, revision, nonce, expected):
    op, args = CASE[task]
    receipts = []

    def call(operation, arguments, status, *, receipt=False):
        response = tool(operation, arguments)["result"]
        result = json.loads(response["content"][0]["text"])
        assert result["status"] == status and response["isError"] == (status not in {"ok", "empty"}), result
        if receipt:
            row = private.get(timeout=5)
            assert (row["operation"], row["argument_fingerprint"], row["backend"], row["contract_id"], row["status"]) == (
                operation, fingerprint(arguments), ROUTE[operation], nonce, status), row
            receipts.append(row)
        return result

    assert "error" in tool("index", {})
    call(op, {**args, "flags": ["--unrestricted"]}, "out_of_contract")
    if task == "range":
        call(op, {**args, "path": "../worker.py"}, "out_of_contract")
        call("expand_evidence", {**contract_for(task)["expand_evidence"], "receipt": "forged"}, "out_of_contract")
    if task == "syntax":
        call("find_text", FALLBACK, "out_of_contract")
    assert not verified(task, revision, nonce, receipts, expected, expected)
    if fault == "missing_structure":
        call(op, args, "unavailable", receipt=True)
        assert not verified(task, revision, nonce, receipts, expected, expected)
        result = call("find_text", FALLBACK, "ok", receipt=True)
        assert not verified(task, revision, nonce, [{**receipts[0], "status": "timeout"}, receipts[1]], expected, expected)
        assert not verified(task, revision, nonce, receipts[::-1], expected, expected)
    else:
        success = "empty" if task == "identifier-absent" else "ok"
        result = call(op, args, success, receipt=True)
        if fault in {"changed", "symlink", "hardlink"}:
            call(op, args, "snapshot_changed", receipt=True)
            assert not verified(task, revision, nonce, receipts, expected, expected)
            return
        assert call(op, args, success, receipt=True) == result and receipts[-1]["cached"]
    evidence_rows = result["evidence"]
    assert result["revision"] == revision and result["complete"] is True
    if task == "range":
        answer = "base: " + evidence_rows[1]["text"].split("return ", 1)[1].split(" ** ", 1)[0]
        expansion = {**contract_for(task)["expand_evidence"], "receipt": result["receipt"]}
        call("expand_evidence", {**expansion, "end": 4}, "out_of_contract")
        expanded = call("expand_evidence", expansion, "ok", receipt=True)["evidence"]
        assert [row["line"] for row in expanded] == [2, 3] and expanded[0] == evidence_rows[1]
        call("expand_evidence", expansion, "out_of_contract")
    elif task == "identifier":
        assert evidence_rows == [{"path": "queueing.py", "line": 3, "text": "def delay(n):\n"}]
        answer = evidence_rows[0]["path"]
    elif task == "identifier-absent":
        assert not evidence_rows
        answer = "not found"
    elif task == "outline":
        assert "3-4" in evidence_rows[0]["text"] and "def delay(n):" in evidence_rows[0]["text"]
        answer = "delay"
    elif task == "references-local":
        assert evidence_rows == [{"path": "queueing.py", "line": 4}]
        answer = "queueing.py:4"
    else:
        check = {"behavior": ("worker.py", None), "syntax": ("launch.py", 5),
                 "syntax-ambiguous": ("launch.py", 17), "alias": ("worker.py", 1),
                 "alias-ambiguous": ("worker.py", 1)}
        path, line = check[task]
        assert len(evidence_rows) == 1 and evidence_rows[0]["path"] == path, evidence_rows
        if line is not None:
            assert evidence_rows[0]["line"] == line, evidence_rows
        else:
            assert evidence_rows[0]["start"] == 1 and 1 <= evidence_rows[0]["end"] <= 32
        context = call("read_range", contract_for(task)["read_range"], "ok", receipt=True)["evidence"]
        if task.startswith("syntax"):
            assert context[1]["text"] == "    try:\n" and context[line - 3]["text"].startswith("        return subprocess.run(")
        function = context[0]["text"].split("def ", 1)[1].split("(", 1)[0]
        answer = "worker.py " + function if task == "behavior" else "worker." + function if task.startswith("alias") else function
    assert verified(task, revision, nonce, receipts, answer, expected)
    assert not verified(task, revision, "forged", receipts, answer, expected)
    assert not verified(task, revision, nonce, receipts, "wrong", expected)


def backend_command(task, fault="normal", *, pilot=False, specialized=False, audit=False):
    import benchmark

    bootstrap = ("import sys, types\n"
                 "module = types.ModuleType('strict_m0_smoke')\nsys.modules[module.__name__] = module\n"
                 "exec(sys.argv.pop(1), module.__dict__)\nexec(sys.argv.pop(1))")
    fixture_code = inspect.getsource(benchmark.fixture) + "\n" + inspect.getsource(benchmark.live_fixture)
    body = Path(__file__).read_text()
    backend = "\n".join([body, fixture_code, "lab.serve(extension=lambda root, config: "
                         f"prepare(*sys.argv[1:], live_fixture, root, config, pilot={pilot!r},"
                         f" specialized={specialized!r}, audit={audit!r}))"])
    ai = Path(__file__).resolve().parents[1]
    pin = fingerprint({name: sha256((ai / name).read_bytes()).hexdigest() for name in TOOL_FILES})
    return ["python", "-u", "-c", bootstrap, Path(lab.__file__).read_text(), backend, task, fault, pin]


def main():
    import benchmark

    scoped = lab.scoped_profile()
    catalog = benchmark.TASKS | benchmark.VARIANTS
    expected = {key: catalog[key][2] for key in CASE if key in catalog}
    expected["behavior"] = " ".join(expected["behavior"])
    expected.update({"outline": "delay", "references-local": "queueing.py:4", "identifier-absent": "not found"})
    cases = [(key, "normal") for key in CASE] + [("syntax", "missing_structure")]
    cases += [("range", fault) for fault in ("changed", "symlink", "hardlink")]
    for task, fault in cases:
        with lab.container(["--network", "none"], backend_command(task, fault),
                           backend_checkout=True) as (name, _, private):
            info = private.get(timeout=10)
            root, revision = Path(info["root"]), info["revision"]
            options = ["--network", "container:" + name, *scoped]

            def exercise(tool, _):
                check_task(tool, task, fault, private, revision, info["contract_id"], expected[task])

            lab.app_checks(options, lab.PORT, root, None, exercise=exercise, tools=list(contract_for(task)),
                           protected=CASE[task][1].get("path") or CASE[task][1]["scope"], config=info["config"])
            try:
                extra = private.get(timeout=0.1)
            except Empty:
                pass
            else:
                raise AssertionError(f"unexpected ledger record: {extra}")
            print(task, fault, "verified")
    print("M2 PASS: supported contracts verified with fixed routes and independent fixture oracles")


if __name__ == "__main__" and len(sys.argv) == 1:
    if not __debug__:
        raise SystemExit("M2 checks require Python assertions")
    main()
