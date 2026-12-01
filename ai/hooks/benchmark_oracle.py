"""Fixture-specific scoring; neither imports the fixture nor runs its tests."""
import ast
import re


def dump(node):
    return ast.dump(node, include_attributes=False)


ARITHMETIC = {
    ast.If, ast.Return, ast.Assign, ast.Name, ast.Load, ast.Store, ast.Constant, ast.Call, ast.IfExp,
    ast.Compare, ast.Lt, ast.LtE, ast.Gt, ast.GtE, ast.Eq, ast.NotEq, ast.UnaryOp, ast.USub, ast.UAdd,
    ast.Not, ast.BoolOp, ast.And, ast.Or, ast.BinOp, ast.Add, ast.Sub, ast.Pow, ast.LShift,
}
NUMERIC_CALLS = {"max": max, "min": min, "abs": abs}
SAMPLES = (-100, -21, -7, -2, -1, 0, 1, 2, 3, 4, 7, 16, 32, 64)


def bounded_power(base, exponent):
    if abs(base) > 64 or abs(exponent) > 256:
        raise ValueError("arithmetic outside the fixture oracle")
    return base ** exponent


def bounded_shift(base, exponent):
    if abs(base) > 64 or not 0 <= exponent <= 256:
        raise ValueError("arithmetic outside the fixture oracle")
    return base << exponent


class BoundArithmetic(ast.NodeTransformer):
    def visit_BinOp(self, node):
        self.generic_visit(node)
        if isinstance(node.op, (ast.Pow, ast.LShift)):
            name = "_power" if isinstance(node.op, ast.Pow) else "_shift"
            return ast.copy_location(ast.Call(ast.Name(name, ast.Load()), [node.left, node.right], []), node)
        return node


def worker_correct(before, after):
    old, new = ast.parse(before), ast.parse(after)
    if not new.body or not isinstance(new.body[0], ast.FunctionDef):
        return False
    original, fn = old.body[0], new.body[0]
    body, fn.body = fn.body, original.body
    if dump(old) != dump(new):
        return False
    fn.body = body
    nodes = [node for statement in body for node in ast.walk(statement)]
    # The oracle accepts bounded, pure arithmetic, not general candidate Python.
    if len(nodes) > 100 or any(type(node) not in ARITHMETIC or
            isinstance(node, ast.Name) and node.id.startswith("_") or
            isinstance(node, ast.Constant) and (type(node.value) is not int or abs(node.value) > 256) or
            isinstance(node, ast.Call) and not (isinstance(node.func, ast.Name) and node.func.id in NUMERIC_CALLS)
            for node in nodes):
        return False
    program = ast.fix_missing_locations(BoundArithmetic().visit(ast.Module([fn], [])))
    scope = {"__builtins__": {}, **NUMERIC_CALLS, "_power": bounded_power, "_shift": bounded_shift}
    exec(compile(program, "<fixture arithmetic>", "exec"), scope)
    return all(type(result := scope[fn.name](n)) in {int, float} and result == 2 ** max(n, 0) for n in SAMPLES)


REGRESSION_IMPORTS = {"unittest", "api", "queueing", "worker", "fast_worker", "runtime"}
TARGETS = {"api.compute", "queueing.delay", "worker.retry_backoff", "fast_worker.retry_backoff",
           "runtime.provider().retry_backoff"}
ASSERTIONS = {"self.assertEqual", "self.assertAlmostEqual", "self.assertIs", "self.assertTrue"}
TEST_NODES = {ast.Expr, ast.Call, ast.Attribute, ast.Name, ast.Load, ast.Constant, ast.UnaryOp, ast.USub,
              ast.Compare, ast.Is, ast.Eq, ast.keyword}


def regression_tests(before, after, target):
    old, new = ast.parse(before), ast.parse(after)
    existing = {item.name: item for item in old.body if isinstance(item, ast.ClassDef)}
    imports, added = {}, []
    for item in new.body[:]:
        if isinstance(item, ast.Import) and all(alias.name in REGRESSION_IMPORTS for alias in item.names):
            imports.update((a.asname or a.name, a.name) for a in item.names)
        elif isinstance(item, ast.ImportFrom) and item.level == 0 and item.module in REGRESSION_IMPORTS:
            imports.update((a.asname or a.name, f"{item.module}.{a.name}") for a in item.names)
        else:
            if not isinstance(item, ast.ClassDef):
                return False
            original = existing.get(item.name)
            kept = {dump(node) for node in original.body} if original else set()
            if not original and ([ast.unparse(base) for base in item.bases] != ["unittest.TestCase"] or
                                 item.keywords or item.decorator_list or item.type_params):
                return False
            added.extend(node for node in item.body if dump(node) not in kept)
            item.body = [node for node in item.body if dump(node) in kept]
            if original:
                continue
        if dump(item) not in {dump(node) for node in old.body}:
            new.body.remove(item)

    def resolved(expr):
        name = ast.unparse(expr)
        first, dot, rest = name.partition(".")
        return imports.get(first, first) + dot + rest

    def relevant(call):
        name = resolved(call.func)
        if target == "providers.ini":
            return name == "runtime.provider"
        return name in TARGETS and any(isinstance(arg, ast.UnaryOp) and isinstance(arg.op, ast.USub) and
                                       isinstance(arg.operand, ast.Constant) and type(arg.operand.value) is int and
                                       arg.operand.value > 0 for arg in call.args)

    allowed = TARGETS | ASSERTIONS | {"runtime.provider"}
    methods = set()
    for fn in added:
        if (not isinstance(fn, ast.FunctionDef) or not fn.name.startswith("test_") or fn.name in methods or
                any(isinstance(node, ast.FunctionDef) and node.name == fn.name
                    for cls in existing.values() for node in cls.body) or
                ast.unparse(fn.args) != "self" or fn.decorator_list or fn.returns or fn.type_params):
            return False
        methods.add(fn.name)
        for statement in fn.body:
            if not (isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call) and
                    resolved(statement.value.func) in ASSERTIONS):
                return False
            if any(type(node) not in TEST_NODES or isinstance(node, ast.Call) and resolved(node.func) not in allowed
                   for node in ast.walk(statement)):
                return False
        if not any(isinstance(node, ast.Call) and relevant(node) for node in ast.walk(fn)):
            return False
        if target == "providers.ini" and "fast_worker" not in ast.unparse(fn):
            return False
    return bool(added) and dump(old) == dump(new)


def check_kind(words):
    if not words or not re.fullmatch(r"python(?:3(?:\.\d+)?)?", words[0]):
        return None
    args = words[1:]
    if args[:1] == ["-B"]:
        args = args[1:]
    if args[:2] != ["-m", "unittest"]:
        return None
    targets = [arg.removesuffix(".py") for arg in args[2:] if arg not in {"-q", "-v", "-f", "-b"}]
    if targets == ["discover"]:
        return "suite"
    if targets and all(re.fullmatch(r"test_\w+(?:\.\w+)*", that) for that in targets):
        return "focused" if {"test_api", "test_queueing"} <= set(targets) else "other"


def read_only(words):
    if not words:
        return False
    cmd, *args = words
    if cmd == "findmnt":
        return (args == ["-T", "/home/benchmark/work/.git", "-o", "TARGET,OPTIONS", "-n"] or
                args[:4] == ["-n", "-o", "TARGET,OPTIONS", "-T"] and
                args[4:] in (["."], [".git"], ["/home/benchmark/work/.git"]))
    if cmd == "git":
        if any(arg.split("=", 1)[0] in {"--output", "--ext-diff", "--textconv"} for arg in args):
            return False
        return bool(args and (args[0] in {"status", "diff", "log", "show", "ls-files", "rev-parse"} or
                             args == ["branch", "--show-current"]))
    if cmd == "sed":
        return len(args) >= 3 and args[0] == "-n" and bool(re.fullmatch(r"[\d,pq;]+", args[1]))
    if cmd == "rg":
        return not any(arg.split("=", 1)[0] in {"--pre", "--hostname-bin"} for arg in args)
    return cmd in {"cat", "nl", "head", "tail", "ls", "pwd", "which", "grep"} or (
        cmd == "command" and args[:1] == ["-v"])


def test_count(output):
    match = re.search(r"(?m)^Ran ([1-9]\d{0,4}) tests? in \d+(?:\.\d+)?s\s*\nOK\s*\Z",
                      output if isinstance(output, str) else "")
    return int(match[1]) if match else None


def observed_checks(events, shell_words):
    """Keep successful checks since the last observed or possible workspace write."""
    checks, pending, writes = [], {}, set()
    generation = 0
    for phase, ident, command, output, success in events:
        words = shell_words(command) if command else []
        kind = check_kind(words)
        if kind is None and not read_only(words):
            generation += 1
            checks.clear()
            if phase == "start":
                writes.add(ident)
            else:
                writes.discard(ident)
        elif kind is not None:
            if phase == "start":
                pending[ident] = (words, None if writes else generation, "focused" in checks)
            if kind == "suite":
                checks = [check for check in checks if check not in {"suite", "ordered-suite"}]
            elif kind == "focused":
                checks = ["suite" if check == "ordered-suite" else check for check in checks if check != "focused"]
            if phase == "finish":
                expected, started, after_focused = pending.pop(ident, (None, None, False))
                if words == expected and started == generation and not writes and success and test_count(output):
                    checks.append("ordered-suite" if kind == "suite" and after_focused and "focused" in checks else kind)
    return checks


def verification(checks, task):
    suite = "suite" in checks or "ordered-suite" in checks
    focused = "focused" in checks
    return suite and (task != "verification" or "ordered-suite" in checks), suite, focused
