"""Silent native retrieval policy hook. No tool execution or permission grants."""
import json
import os
import re
import shlex
import stat
import subprocess
import sys
import time

SUPPORTED = {"codex": "0.172.0", "claude": "2.1.332"}
TASK_SUPPORTED = {"codex": "0.177.4", "claude": "2.1.347"}
TOOLS = {
    "codex": {"Bash", "apply_patch"},
    "claude": {"Bash", "Read", "Grep", "Glob", "Edit", "Write", "NotebookEdit"},
}
MIXED_TOOLS = {"codex": {"Bash"}, "claude": {"Bash", "Read", "Grep", "Glob"}}
MIXED_READ_LINES = 100
MIXED_FULL_BYTES = 4096
EVENTS = {"PreToolUse", "PostToolUse", "PostToolUseFailure"}
RULES = {f"R{i:02}" for i in range(1, 10)}
LIMIT = 1024 * 1024
TAIL = 32 * 1024
DENIAL = "Run smart-read index yourself in a foreground terminal if you want to index this repository."
TASK_DENIAL = "Outside this retrieval task: use the configured lexical search or bounded read."
# A recognizer, not a shell parser: only standalone static words with this grammar qualify.
WORD = re.compile(r"""[a-zA-Z0-9_./:@%+,=-]+|'[^'\r\n\x00-\x1f\x7f]*'|"[^"\x00-\x1f\x7f$\\`!]*" """, re.X)
SOURCE = {".py", ".sh", ".rs", ".js", ".ts", ".tsx", ".go", ".c", ".cpp", ".h", ".lua", ".rb", ".sql"}
DOCUMENTS = SOURCE | {".bash", ".zsh", ".fish", ".md", ".rst", ".txt", ".json", ".toml", ".yaml",
                      ".yml", ".ini", ".cfg", ".xml", ".html", ".css", ".swift", ".java", ".kt", ".vue"}
MODE_FLAGS = {"--lexical", "--hybrid", "--semantic"}
SEARCH_FLAGS = MODE_FLAGS | {"--ranges-only", "--diagnostics", "--shell-scope", "--evidence"}
SEARCH_VALUES = {"-k", "--path", "--max-tokens", "--profile"}
TASK_BUDGETS = (("-k", "search_results"), ("--max-tokens", "snippet_budget"))
TASK_VALUES = {"--path", *(flag for flag, _ in TASK_BUDGETS)}
TASK_FLAGS = {"--lexical", "--diagnostics"}


def static_words(command):
    if not isinstance(command, str) or len(command) > 8192 or command.strip(" \t") == "":
        return [], 0
    words, ends, pos = [], [], 0
    while pos < len(command):
        if command[pos] in " \t":
            pos += 1
            continue
        match = WORD.match(command, pos)
        if match is None or (match.end() < len(command) and command[match.end()] not in " \t"):
            return [], 0
        word = match[0]
        if word.startswith("="):  # zsh expands unquoted =NAME via PATH.
            return [], 0
        words.append(word[1:-1] if word[0] in "'\"" else word)
        pos = match.end()
        ends.append(pos)
    return words, ends[1] if len(ends) >= 2 else 0


def options(args, flags, values):
    found, positional = {}, []
    it = iter(args)
    for arg in it:
        if arg == "--":
            positional.extend(it)
            break
        if not arg.startswith("-"):
            positional.append(arg)
            continue
        option, eq, value = arg.partition("=")
        if option.startswith("-k") and not eq and option != "-k" and "-k" in values:
            option, eq, value = "-k", "=", option[2:]
        if option in values:
            value = value if eq else next(it, None)
            if value is None or (not eq and value.startswith("-")):
                return None, []
        elif option in flags and not eq:
            value = True
        else:
            return None, []
        if option in found:
            return None, []
        found[option] = value
    return found, positional


def normalize(cmd, args, boundary, policy):
    opts, query = options(args, SEARCH_FLAGS, SEARCH_VALUES)
    if opts is None or len(query) != 1 or len(MODE_FLAGS & opts.keys()) > 1:
        return None, []
    mode = next(iter(MODE_FLAGS & opts.keys()), None)
    profile = opts.get("--profile")
    if (profile is not None and (profile not in {"balanced", "quality"} or mode in {"--semantic", "--lexical"})
            or ("--evidence" in opts and profile is None)
            or ("--shell-scope" in opts and profile is None and mode != "--lexical")):
        return None, []
    for name in ("-k", "--max-tokens"):
        if name in opts and not re.fullmatch(r"[+]?\d{1,8}", opts[name]):
            return None, []
    if "--max-tokens" in opts and int(opts["--max-tokens"]) < 1:
        return None, []
    changes = []
    if mode is None and profile is None:
        changes.append(("R01", " --lexical"))
    if "-k" not in opts:
        changes.append(("R02", f" -k {policy['search_results']}"))
    if (profile is None and mode in {None, "--lexical"}
            and not {"--max-tokens", "--ranges-only", "--evidence", "--diagnostics", "-k"} & opts.keys()):
        changes.append(("R03", f" --max-tokens {policy['snippet_budget']}"))
    active = [(rule, text) for rule, text in changes if rule in policy["rules"]]
    rewritten = cmd[:boundary] + "".join(text for _, text in active) + cmd[boundary:]
    return rewritten, [rule for rule, _ in active]


def file_version(cwd, name, *, automatic=False, suffixes=SOURCE):
    from pathlib import Path

    if not isinstance(name, str) or len(name) > 4096 or not os.path.isabs(cwd):
        return None
    path = Path(name)
    if path.is_absolute():
        if not path.is_relative_to(cwd):
            return None
        path = path.relative_to(cwd)
    if path.suffix not in suffixes or not 0 < len(path.parts) <= 24 or ".." in path.parts:
        return None
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_NONBLOCK
    try:
        if not automatic and cwd != os.getcwd():
            return None
        fd = os.open(cwd if automatic else ".", flags)
    except OSError:
        return None
    try:
        device = os.fstat(fd).st_dev
        for part in path.parts[:-1]:
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
            if os.fstat(fd).st_dev != device:
                return None
        info = os.stat(path.name, dir_fd=fd, follow_symlinks=False)
        if info.st_dev == device and stat.S_ISREG(info.st_mode):
            return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
    except (OSError, ValueError):
        pass
    finally:
        os.close(fd)
    return None


def smart_read_name(word):
    return word == "smart-read" or word == os.path.expanduser("~/.local/bin/smart-read")


def index_call(words):
    if len(words) < 2 or words[1] != "index" or not smart_read_name(words[0]):
        return False
    opts, positional = options(words[2:], {"--lexical", "--shell-scope"}, {"--root", "--profile"})
    return (opts is not None and not positional and "--" not in words[2:]
            and opts.get("--profile") in {None, "balanced", "quality"}
            and not {"--lexical", "--profile"} <= opts.keys()
            and ("--shell-scope" not in opts or bool({"--lexical", "--profile"} & opts.keys())))


def classify(tool, inp, cwd, policy):
    cmd = inp.get("command")
    operation, rules, action, proposed, version = "unknown", [], "pass", None, None
    if tool in {"Edit", "Write", "NotebookEdit", "apply_patch"}:
        operation = "edit"
    if tool in {"Read", "Grep", "Glob"}:
        operation = {"Read": "read", "Grep": "search", "Glob": "list"}[tool]
        if tool == "Read" and not {"offset", "limit"} & inp.keys() and "R06" in policy["rules"]:
            version = file_version(cwd, inp.get("file_path"))
        if tool in {"Grep", "Glob"} and not inp.get("path") and not inp.get("head_limit"):
            rules.append("R05")
    if tool == "Bash":
        words, boundary = static_words(cmd)
        if words and smart_read_name(words[0]):
            if len(words) >= 2 and words[1] == "search":
                proposed, rules = normalize(cmd, words[2:], boundary, policy)
                if proposed is not None:
                    operation, action = "smart-search", "rewrite" if rules else "pass"
                    opts, _ = options(words[2:], SEARCH_FLAGS, SEARCH_VALUES)
                    if int(opts.get("-k", 0)) > policy["search_results"]:
                        rules.append("R05")
            elif index_call(words):
                operation = "index"
                if "R04" in policy["rules"]:
                    rules, action = ["R04"], "deny"
            elif len(words) == 3 and words[1] == "outline":
                operation = "outline"
        elif words and words[0] == "rg":
            opts, positional = options(words[1:], {"--files", "-F", "-n", "-l"}, {"-m", "-g", "--glob"})
            if opts is not None:
                operation = "list" if "--files" in opts else "search"
                if len(positional) <= (0 if operation == "list" else 1):
                    rules.append("R05")
        elif len(words) == 2 and words[0] == "cat" and not words[1].startswith("-"):
            operation = "read"
            if "R06" in policy["rules"]:
                version = file_version(cwd, words[1])
        elif words and words[0] == "sed" and "-n" in words:
            operation = "read"
        elif len(words) > 1 and words[0] in {"ast-grep", "sg"} and words[1] in {"run", "scan"}:
            operation = "structural"
        elif words and words[0] == "nvim" and "--headless" in words and "-l" in words:
            pos = words.index("-l") + 1
            if pos < len(words) and words[pos].endswith("/scripts/lsp.lua"):
                operation = "lsp"
    if version and version[2] >= policy["large_read_bytes"]:
        rules.append("R06")
    return operation, action, [r for r in rules if r in policy["rules"]], proposed, version


def strict_json(raw):
    def unique(pairs):
        result = dict(pairs)
        if len(pairs) != len(result):
            raise ValueError("duplicate keys")
        return result

    def reject_constant(_):
        raise ValueError("invalid JSON constant")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=reject_constant)


def private_open(path, flags):
    fd = os.open(path, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_nlink != 1 or info.st_mode & 0o077:
        os.close(fd)
        raise ValueError("not a private regular file")
    return fd


def policy_at(directory):
    with os.fdopen(private_open(os.path.join(directory, "retrieval-policy.json"), os.O_RDONLY), "rb") as stream:
        return parse_policy(stream.read(65537))


def parse_policy(raw):
    if len(raw) > 65536:
        raise ValueError("policy size")
    p = strict_json(raw)
    if (not isinstance(p, dict) or type(p.get("schema")) is not int or p["schema"] != 1
            or p.get("mode") not in ("off", "observe", "enforce", "task", "auto")
            or type(p.get("post_tool_use", False)) is not bool
            or type(p.get("telemetry")) is not bool or not isinstance(p.get("rules"), list)
            or any(not isinstance(r, str) or r not in RULES for r in p["rules"])
            or any(type(p.get(key)) is not int or not 1 <= p[key] <= maximum
                   for key, maximum in (("search_results", 100), ("snippet_budget", 2250),
                                        ("large_read_bytes", LIMIT * 100)))):
        raise ValueError("invalid policy")
    checks = p.get("required_checks", {})
    if (not isinstance(checks, dict) or any(
            not os.path.isabs(cwd) or not isinstance(cmds, list)
            or any(not isinstance(cmd, str) or not static_words(cmd)[0] for cmd in cmds)
            for cwd, cmds in checks.items())):
        raise ValueError("invalid required_checks")
    if p["mode"] in {"auto", "task"}:
        if p["telemetry"] or p.get("post_tool_use", False):
            raise ValueError("retrieval contracts do not collect telemetry")
    if p["mode"] == "task":
        task_commands(p)
    if p["mode"] == "auto":
        repositories = p.get("repositories", {})
        if not isinstance(repositories, dict):
            raise ValueError("invalid repositories")
        for root, entry in repositories.items():
            if (not os.path.isabs(root) or os.path.normpath(root) != root or len(root) > 1024 or not root.isprintable()
                    or not isinstance(entry, dict)
                    or not entry.keys() <= {"path_prefix", "enforce", "read_max_lines", *(key for _, key in TASK_BUDGETS)}
                    or not valid_scope(entry.get("path_prefix", ""), allow_root=True)
                    or type(entry.get("enforce", False)) is not bool
                    or type(entry.get("read_max_lines", 0)) is not int or not 0 <= entry.get("read_max_lines", 0) <= 50
                    or any(type(entry.get(key, p[key])) is not int or not 1 <= entry.get(key, p[key]) <= cap
                           for key, cap in (("search_results", 100), ("snippet_budget", 2250)))):
                raise ValueError("invalid repository contract")
    return p


def task_path(path):
    return (isinstance(path, str) and len(path) <= 1024 and not path.startswith("-")
            and re.fullmatch(r"[\w.-]+(?:/[\w.-]+)*", path, re.ASCII)
            and not {".", ".."} & set(path.split("/")))


def valid_scope(scope, *, allow_root=False):
    return (allow_root and scope == "") or (
        isinstance(scope, str) and scope.endswith("/") and task_path(scope[:-1]))


def task_commands(policy):
    task = policy.get("task")
    common = {"root", "smart_read"}
    if not isinstance(task, dict) or not common <= task.keys():
        raise ValueError("invalid task fields")
    root, binary = (task[key] for key in ("root", "smart_read"))
    if (any(not isinstance(s, str) or not 0 < len(s) <= 1024 or not s.isprintable()
            for s in (root, binary))
            or not os.path.isabs(root) or os.path.normpath(root) != root
            or not os.path.isabs(binary) or os.path.basename(binary) != "smart-read"):
        raise ValueError("invalid task scope")
    if "path_prefix" in task:
        scope, lines = task["path_prefix"], task.get("read_max_lines", 0)
        if (not task.keys() <= common | {"path_prefix", "read_max_lines", "enforce"}
                or not valid_scope(scope)
                or type(task.get("enforce", True)) is not bool
                or type(lines) is not int or not 0 <= lines <= 50):
            raise ValueError("invalid parameterized task scope")
        return []
    required = common | {"path", "query"}
    if not required <= task.keys() <= required | {"read_lines"}:
        raise ValueError("invalid task fields")
    path, query = task["path"], task["query"]
    if (not task_path(path) or os.path.splitext(path)[1] not in SOURCE
            or not isinstance(query, str) or not 0 < len(query) <= 1024 or not query.isprintable() or not query.strip()):
        raise ValueError("invalid exact task scope")
    # Smart Read treats plain paths as prefixes; a singleton glob matches this file only.
    commands = [shlex.join([binary, "search", "--lexical", f"--path={path[:-1]}[{path[-1]}]",
                            "-k", str(policy["search_results"]), "--max-tokens", str(policy["snippet_budget"]),
                            "--diagnostics", "--", query])]
    if "read_lines" in task:
        lines = task["read_lines"]
        if (not isinstance(lines, list) or len(lines) != 2 or any(type(n) is not int for n in lines)
                or not 1 <= lines[0] <= lines[1] < lines[0] + 50 or lines[1] > 999999):
            raise ValueError("invalid task read_lines")
        commands.append(shlex.join(["/usr/bin/sed", "-n", f"{lines[0]},{lines[1]}p", os.path.join(root, path)]))
    return commands


def task_search_syntax(task, limits=None):
    budgets = " ".join(f"{flag} {limits[key] if limits else label}"
                       for (flag, key), label in zip(TASK_BUDGETS, ("RESULTS", "TOKENS")))
    return f"{shlex.quote(task['smart_read'])} search --lexical --path PATH {budgets} -- 'QUERY'"


def task_description(policy, *, automatic=False):
    task = policy["task"]
    caps = ", ".join(f"{flag} 1–{policy[key]}" for flag, key in TASK_BUDGETS)
    lines = task.get("read_max_lines", 0)
    workdir = "Git root" if automatic else "Workdir"
    scope = f"under {task['path_prefix']}" if task["path_prefix"] else "in this repository"
    read_file = "ABSOLUTE_FILE" if automatic else "RELATIVE_FILE"
    return (f"Smart Read lexical invocation (replace placeholders; choose your own query):\n"
            f"{task_search_syntax(task)}\n"
            f"{workdir}: {task['root']}. PATH: existing repo-relative source file or directory with trailing /, "
            f"{scope}; literal prefix filter, no globs, traversal or symlinks.\n"
            f"Both limits required: {caps} (estimated tokens). One nonblank query, at most 1024 characters. "
            "Static shell words only; --diagnostics is optional before --. No duplicate options.\n"
            + (f"Supporting read: /usr/bin/sed -n FIRST,LASTp {read_file}; same scope, at most {lines} lines inclusive."
               if lines else "No supporting read in this contract."))


def task_denial(cwd, command, policy, *, automatic=False, words=None):
    task = policy["task"]
    if "path_prefix" not in task:
        return None if command in task_commands(policy) and file_version(cwd, task["path"]) else TASK_DENIAL
    mixed = words is not None
    if not mixed:
        words, _ = static_words(command)
    if words[1:2] == ["search"] and (words[0] == task["smart_read"] or
                                    mixed and smart_read_name(words[0])):
        hint = task_search_syntax(task)
        opts, query = options(words[2:], TASK_FLAGS, TASK_VALUES)
        if opts is None:
            return f"Smart Read search: unsupported, duplicate or incomplete option. Syntax: {hint}"
        missing = (TASK_VALUES | {"--lexical"}) - opts.keys()
        if missing:
            return f"Smart Read search: missing {', '.join(sorted(missing))}. Syntax: {hint}"
        if len(query) != 1 or not query[0].strip() or len(query[0]) > 1024:
            return f"Smart Read search: expected one nonblank query of at most 1024 characters. Syntax: {hint}"
        for key, limit in TASK_BUDGETS:
            if not re.fullmatch(r"[0-9]{1,4}", opts[key]) or not 1 <= int(opts[key]) <= policy[limit]:
                return f"Smart Read search: {key} must be 1–{policy[limit]}. Syntax: {hint}"
        path = opts["--path"]
        scope = task["path_prefix"] or "the Git root"
        error = f"Smart Read search: --path must select a real source file or a directory ending in / under {scope}."
        if path.endswith("/"):
            directory = os.path.join(cwd, path[:-1])
            if (path.startswith(task["path_prefix"]) and task_path(path[:-1])
                    and (automatic or os.getcwd() == cwd)
                    and os.path.realpath(directory) == directory and os.path.isdir(directory)):
                return None
            return error
    elif len(words) == 4 and words[:2] == ["/usr/bin/sed", "-n"] and task.get("read_max_lines"):
        lines = re.fullmatch(r"([1-9][0-9]{0,5}),([1-9][0-9]{0,5})p", words[2])
        read_file = "ABSOLUTE_FILE" if automatic else "RELATIVE_FILE"
        error = (f"Supporting read: use /usr/bin/sed -n FIRST,LASTp {read_file} "
                 f"under {task['path_prefix'] or cwd} with at most {task['read_max_lines']} lines.")
        if not lines or not 0 <= int(lines[2]) - int(lines[1]) < task["read_max_lines"]:
            return error
        path = words[3]
        if automatic:
            prefix = cwd.rstrip("/") + "/"
            if not path.startswith(prefix):
                return error
            path = path[len(prefix):]
    else:
        return f"Unsupported task command. Lexical syntax: {task_search_syntax(task)}"
    return None if (path.startswith(task["path_prefix"]) and task_path(path)
                    and file_version(cwd, path, automatic=automatic)) else error


def binary_id(path):
    info = os.stat(path)
    return f"{info.st_dev}:{info.st_ino}:{info.st_size}:{info.st_mtime_ns}"


def matches_binary(path, stamp):
    try:
        return bool(stamp) and os.access(path, os.X_OK) and binary_id(path) == stamp
    except OSError:
        return False


def within(path, directory):
    directory = directory.rstrip("/")
    return path == directory or path.startswith(directory + "/")


def repository_root(cwd):
    result = subprocess.run(["/usr/bin/git", "-C", cwd, "rev-parse", "--show-toplevel"],
                            capture_output=True, text=True, timeout=0.5, env=dict(os.environ, LC_ALL="C"))
    if result.returncode and not result.stdout and any(reason in result.stderr for reason in (
            "not a git repository", "this operation must be run in a work tree")):
        return None
    root = result.stdout.rstrip("\n")
    if (result.returncode or not root.isprintable() or len(root) > 1024
            or not os.path.isabs(root) or os.path.realpath(root) != root or not within(cwd, root)):
        raise ValueError("cannot verify Git worktree")
    return root


def mixed_command(words, executable):
    if not words:
        return ""
    program = words[0]
    if program == executable or smart_read_name(program):
        return "smart-read" if words[1:2] in (["search"], ["index"]) and "--help" not in words else ""
    if os.path.dirname(program) in ("", "/usr/bin", "/bin", "/opt/homebrew/bin", "/usr/local/bin"):
        name = os.path.basename(program)
        if name in {"cat", "nl", "sed", "rg"}:
            return name
    return ""


def rg_scope(args):
    flags = {"--files", "--fixed-strings", "--line-number", "--ignore-case", "--hidden", "--no-heading",
             "--files-with-matches", "--count", "--invert-match", "--smart-case", "--no-ignore"}
    values = {"-g", "--glob", "-m", "--max-count", "-e", "--regexp", "-t", "--type",
              "-A", "-B", "-C", "--after-context", "--before-context", "--context"}
    # Short flag clusters do not consume the following operand.
    for arg in args:
        if arg == "--":
            break
        if re.fullmatch(r"-[FinlSciwuv]+", arg):
            flags.add(arg)
    opts, positional = options(args, flags, values)
    if opts is None:
        return None, False
    if "--files" in opts:
        return positional, False
    patterns = [opts[key] for key in ("-e", "--regexp") if key in opts]
    if not patterns:
        if not positional:
            return None, False
        patterns, positional = positional[:1], positional[1:]
    short = "".join(key[1:] for key in opts if key in flags and not key.startswith("--"))
    all_lines = (patterns == ["^"] and not set(short) & set("Flcvw")
                 and not opts.keys() & {"--fixed-strings", "--files-with-matches", "--count",
                                        "--invert-match", "-m", "--max-count"})
    return positional, all_lines


def mixed_denial(tool, inp, cwd, contract, command, words, issue):
    task = contract["task"]
    root = task["root"]
    if command == "smart-read":
        if words[1] == "index":
            return DENIAL
        return issue or task_denial(root, None, contract, automatic=True, words=words)

    targets, all_lines = rg_scope(words[1:]) if command == "rg" else (None, False)
    if tool in {"Grep", "Glob"}:
        targets = [inp.get("path")]
    if targets is not None and any(within(root, os.path.realpath(os.path.join(cwd, path or ".")))
                                   for path in (targets or ["."]) if path is None or isinstance(path, str)):
        return "Search a specific file or subdirectory, not the whole worktree or a parent directory."

    nudge = f"Read at most {MIXED_READ_LINES} lines: use sed -n FIRST,LASTp FILE or Read with offset and limit."
    paths = []
    if tool == "Read":
        limit = inp.get("limit")
        if type(limit) is int and limit > 0:
            return nudge if limit > MIXED_READ_LINES else None
        paths = [inp.get("file_path")]
    elif all_lines:
        paths = targets
    elif command in {"cat", "nl"}:
        args = words[1:]
        if command == "nl" and (args[:1] == ["-ba"] or args[:2] == ["-b", "a"]):
            args = args[1:] if args[0] == "-ba" else args[2:]
        paths = args[1:] if args[:1] == ["--"] else args if all(not s.startswith("-") for s in args) else []
    elif command == "sed" and len(words) == 4 and words[1] == "-n":
        expr = words[2]
        span = re.fullmatch(r"([1-9][0-9]{0,7})(?:,([1-9][0-9]{0,7}))?p", expr)
        if span:
            return nudge if int(span[2] or span[1]) - int(span[1]) >= MIXED_READ_LINES else None
        if re.fullmatch(r"(?:[1-9][0-9]{0,7},\$)?p", expr):
            paths = words[3:]
    size = sum(info[2] for path in paths if isinstance(path, str) and
               (info := file_version(root, os.path.join(cwd, path), automatic=True, suffixes=DOCUMENTS)))
    if size <= MIXED_FULL_BYTES:
        return None
    if tool == "Read":
        return nudge
    name = shlex.quote(paths[0]) if len(paths) == 1 and not paths[0].startswith("-") else "FILE"
    return (f"Read at most {MIXED_READ_LINES} lines: use sed -n '1,{MIXED_READ_LINES}p' {name} "
            f"(adjust the range), or tail -n {MIXED_READ_LINES} {name} for the end.")


def mixed_description(contract, issue):
    task = contract["task"]
    smart = ("Smart Read unavailable: " + issue + "." if issue else
             f"Unknown implementation: {task_search_syntax(task, contract)}\n"
             "Use your own query; PATH is an existing repo-relative source file or subdirectory ending in /. "
             "The displayed -k and --max-tokens are required caps (lower positive values allowed). "
             f"Unclear structure: {shlex.quote(task['smart_read'])} outline FILE.")
    return (f"Retrieval guard for Git root {task['root']}; recheck if cwd changes.\n{smart}\n"
            "Exact text/identifiers: rg -n 'PATTERN' FILE_OR_SUBDIR (or scoped native Grep/Glob); "
            "recognized whole-worktree/parent searches are denied. "
            f"Known location: sed -n FIRST,LASTp FILE or native Read with offset and limit (≤{MIXED_READ_LINES} lines). "
            f"Recognized unrestricted in-tree source/docs reads over {MIXED_FULL_BYTES} bytes are denied. "
            "Run commands separately; keep indexing in a user terminal. Structural navigation, edits and tests remain native.")


def automatic_output(agent, verified, smart, event, policy):
    phase = event.get("hook_event_name")
    startup = phase == "SessionStart"
    if not startup and phase != "PreToolUse":
        return None
    cwd = event.get("cwd")
    if not isinstance(cwd, str) or not os.path.isabs(cwd) or not cwd.isprintable():
        raise ValueError("invalid native working directory")
    cwd = os.path.realpath(cwd)
    repositories = policy.get("repositories", {})
    tool, inp = event.get("tool_name"), event.get("tool_input")
    words, command = [], ""
    if not startup:
        if not isinstance(tool, str) or tool not in TOOLS[agent] or not isinstance(inp, dict):
            return None
        if tool == "Bash":
            words, _ = static_words(inp.get("command"))
            command = mixed_command(words, smart[0])
        if not command and tool not in {"Read", "Grep", "Glob"} and not any(
                entry.get("enforce") and within(cwd, os.path.join(root, entry.get("path_prefix", "")))
                for root, entry in repositories.items()):
            return None
    root = repository_root(cwd)
    entry = repositories.get(root, {})
    scope = entry.get("path_prefix", "")
    component = os.path.join(root, scope).rstrip("/") if root else ""
    stale = scope and (os.path.realpath(component) != component or not os.path.isdir(component))
    strict = root and entry.get("enforce") and within(cwd, component)
    executable, stamp = smart
    issue = ("agent runtime changed; refresh the retrieval hooks" if not verified else
             "Smart Read is missing, changed or incompatible; refresh the retrieval hooks"
             if not matches_binary(executable, stamp) else None)
    task = {"root": root, "smart_read": executable, "path_prefix": scope,
            "read_max_lines": entry.get("read_max_lines", 0)}
    contract = {**policy, **entry, "task": task}
    if startup:
        scope = scope if not stale else ""
        if not root:
            context = "Smart Read unavailable for this workdir: no Git worktree."
        elif strict and not stale:
            context = ("Strict retrieval workdir. " + (issue + "." if issue else
                       task_description(contract, automatic=True)))
        else:
            contract["task"] = {**task, "path_prefix": ""}
            context = mixed_description(contract, issue)
            if scope:
                context += f" Preferred search scope: {scope}"
        if event.get("source") in ("resume", "fork"):
            context = "Current retrieval context (supersedes earlier scope): " + context
        if stale:
            context += " Configured component is stale; its scope is not active. Ask the owner to review the policy."
        return {"hookSpecificOutput": {"hookEventName": phase, "additionalContext": context}}
    denial = None
    if strict and not stale:
        denial = issue or TASK_DENIAL
        if not issue and cwd == os.getcwd() and tool == "Bash" and inp.keys() <= {"command", "description"}:
            denial = task_denial(root, inp.get("command"), contract, automatic=True)
    elif root and verified:
        contract["task"] = {**task, "path_prefix": ""}
        denial = mixed_denial(tool, inp, cwd, contract, command, words, issue)
    if denial:
        return {"hookSpecificOutput": {"hookEventName": phase, "permissionDecision": "deny",
                                       "permissionDecisionReason": denial}}
    return None


def digest(key, *values):
    import hmac

    return hmac.digest(key, json.dumps(values, sort_keys=True).encode("ascii"), "sha256").hex()[:32]


def rows(stream, limit=LIMIT):
    size = stream.seek(0, os.SEEK_END)
    stream.seek(max(0, size - limit))
    if size > limit:
        stream.readline(limit)
    result = []
    for line in stream.read(limit).splitlines():
        try:
            row = json.loads(line)
            if isinstance(row, dict):
                result.append(row)
        except ValueError:
            pass
    return result


def record(directory, row, event, inp, cwd, policy, version, start):
    import fcntl

    with os.fdopen(private_open(os.path.join(directory, "retrieval-key"), os.O_RDONLY), "rb") as stream:
        key = stream.read(33)
    if len(key) != 32:
        raise ValueError("invalid metrics key")
    session, call = event.get("session_id"), event.get("tool_use_id")
    row["session"] = digest(key, row["agent"], session) if isinstance(session, str) and session else None
    row["call"] = digest(key, row["session"], call) if isinstance(call, str) and call else None
    row["scope"] = digest(key, cwd) if cwd else None
    phase, op = row["phase"], row["operation"]
    seen_scope = row["session"], row["scope"]
    check = inp.get("command")
    row["check"] = (digest(key, check) if "R09" in policy["rules"] and isinstance(check, str)
                    and check in policy.get("required_checks", {}).get(cwd, []) else None)
    if phase == "PreToolUse" and op in {"smart-search", "search", "read", "list", "outline"} and "R07" in policy["rules"]:
        identity = static_words(check)[0] if row["tool"] == "Bash" else inp
        row["fingerprint"] = digest(key, op, version, identity)
    if phase == "PostToolUse":
        response = event.get("tool_response")
        if isinstance(response, str):
            row["reported_bytes"] = len(response.encode("utf-8", errors="replace"))
        elif row["tool"] == "Bash" and isinstance(response, dict):
            parts = [response.get(field) for field in ("stdout", "stderr")]
            if all(isinstance(part, str) for part in parts):
                row["reported_bytes"] = sum(len(part.encode("utf-8", errors="replace")) for part in parts)
    with os.fdopen(private_open(os.path.join(directory, "retrieval-events.jsonl"), os.O_RDWR | os.O_CREAT), "r+b") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if all(seen_scope) and (row.get("fingerprint") or (phase == "PreToolUse" and op == "edit" and "R08" in policy["rules"])):
            scoped = [r for r in rows(stream, TAIL) if (r.get("session"), r.get("scope")) == seen_scope]
            investigated = False
            for prior in reversed(scoped):
                if prior.get("phase") == "PreToolUse" and prior.get("operation") in {"edit", "unknown"}:
                    break
                if row.get("fingerprint") and row["fingerprint"] == prior.get("fingerprint"):
                    row["rules"].append("R07")
                    break
                if prior.get("phase") == "PostToolUse" and prior.get("operation") in {"read", "search", "smart-search", "outline"}:
                    investigated = True
            if op == "edit" and not investigated:
                row["rules"].append("R08")
        row["hook_ms"] = round((time.perf_counter() - start) * 1000, 3)
        payload = (json.dumps(row, separators=(",", ":")) + "\n").encode("ascii")
        if stream.seek(0, os.SEEK_END) + len(payload) > LIMIT:
            stream.seek(0)
            stream.truncate()
        stream.write(payload)


def handle(directory, agent, version, binary, stamp, stream, *, task_mode=False, smart=None):
    start = time.perf_counter()
    policy = policy_at(directory)
    payload = stream.read(LIMIT + 1)
    if task_mode != (policy["mode"] == "task"):
        raise ValueError("task mode registration does not match policy")
    if policy["mode"] == "off":
        return None
    if len(payload) > LIMIT:
        raise ValueError("event size")
    event = strict_json(payload)
    if not isinstance(event, dict):
        raise ValueError("invalid event")
    if smart is not None:
        if policy["mode"] != "auto":
            raise ValueError("automatic registration does not match policy")
        verified = version == TASK_SUPPORTED[agent] and matches_binary(binary, stamp)
        return automatic_output(agent, verified, smart, event, policy)
    if policy["mode"] == "auto":
        raise ValueError("automatic policy needs refreshed hooks")
    phase, tool, inp = (event.get(name) for name in ("hook_event_name", "tool_name", "tool_input"))
    cwd = event.get("cwd", "")
    if task_mode and phase == "SessionStart" and "path_prefix" in policy["task"]:
        if cwd == policy["task"]["root"]:
            if version != TASK_SUPPORTED[agent] or stamp != binary_id(binary):
                raise ValueError("unverified task runtime")
            return {"hookSpecificOutput": {"hookEventName": phase, "additionalContext": task_description(policy)}}
        return None
    if (not isinstance(phase, str) or phase not in EVENTS or not isinstance(tool, str)
            or not isinstance(cwd, str) or not isinstance(inp, dict)):
        raise ValueError("invalid event fields")
    if tool not in TOOLS[agent]:
        return None
    command = inp.get("command")
    if tool == "Bash" and not isinstance(command, str):
        raise ValueError("missing Bash command")
    pre = phase == "PreToolUse"
    if task_mode and pre:
        task = policy["task"]
        if not task.get("enforce", True):
            return None
        if (version != TASK_SUPPORTED[agent] or stamp != binary_id(binary)):
            raise ValueError("unverified task runtime")
        denial = TASK_DENIAL
        if tool == "Bash" and inp.keys() <= {"command", "description"} and cwd == task["root"]:
            denial = task_denial(cwd, command, policy)
        if denial is None:
            return None
        return {"hookSpecificOutput": {"hookEventName": phase, "permissionDecision": "deny",
                                       "permissionDecisionReason": denial}}
    telemetry = policy["telemetry"] and (pre or policy.get("post_tool_use", False))
    may_deny = (pre and tool == "Bash" and policy["mode"] == "enforce" and "R04" in policy["rules"]
                and "index" in command and "smart-read" in command)
    if not (telemetry or may_deny):
        return None
    if not telemetry and not index_call(static_words(command)[0]):
        return None
    try:
        supported = SUPPORTED[agent] == version and stamp == binary_id(binary)
    except OSError:
        supported = False
    op, candidate, rules, _, file = (classify(tool, inp, cwd, policy) if telemetry
                                     else ("index", "deny", ["R04"], None, None))
    eligible = pre and supported and op == "index" and "R04" in policy["rules"]
    # Neither release has a verified rewrite preserving original and rewritten permission decisions.
    effect = ("pass" if pre else "observe")
    if pre and rules:
        effect = "deny" if eligible and candidate == "deny" and policy["mode"] == "enforce" else "observe"
    if telemetry:
        row = {"time": int(time.time()), "agent": agent, "version": version, "tool": tool, "operation": op,
               "phase": phase, "coverage": ("unsupported-version" if not supported else
                                             "unclassified" if op == "unknown" else "recognized"),
               "eligible": eligible, "candidate": candidate if pre else "observe", "effective": effect,
               "rules": rules if pre else [], "mode": policy["mode"],
               "outcome": ("blocked" if effect == "deny" else "not-run-yet" if pre else "failure"
                           if phase == "PostToolUseFailure" else "success" if agent == "claude" else "reported"),
               "reason": ("rewrite-permission-unverified" if pre and candidate == "rewrite" else "manual-index"
                          if pre and candidate == "deny" else "heuristic" if pre and rules else "no-intervention")}
        try:
            record(directory, row, event, inp, cwd, policy, file, start)
        except (OSError, ValueError, RecursionError):
            pass
    if effect == "deny":
        return {"hookSpecificOutput": {"hookEventName": phase, "permissionDecision": "deny",
                                       "permissionDecisionReason": DENIAL}}
    return None


def main(args):
    directory = os.path.dirname(os.path.realpath(__file__))
    task_mode = args[4:] == ["task"]
    smart = args[5:] if len(args) == 7 and args[4] == "auto" else None
    if (len(args) != 4 and not task_mode and smart is None) or args[0] not in SUPPORTED:
        return 1
    try:
        result = handle(directory, *args[:4], sys.stdin.buffer, task_mode=task_mode, smart=smart)
    except (OSError, ValueError, RecursionError, TypeError, subprocess.SubprocessError):
        try:
            fd = private_open(os.path.join(directory, "retrieval-unhealthy"), os.O_WRONLY | os.O_CREAT | os.O_EXCL)
            os.close(fd)
        except (OSError, ValueError):
            pass
        if smart is not None:
            print("Automatic retrieval scope unavailable; check the Git worktree and run retrieval guard doctor.",
                  file=sys.stderr)
        elif task_mode:
            print("Retrieval task hook could not verify the policy or tool input.", file=sys.stderr)
        return 2 if task_mode else 1
    if result is not None:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
