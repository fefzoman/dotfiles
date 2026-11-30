"""Phase 1: reconstruct effective launch inputs per harness from pinned Git sources (static, never executed)."""
import ast
import hashlib
import json
import re
import shlex
import subprocess as sp
from pathlib import Path

import tiktoken

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "archive-attribution.json"
R7 = "6d2941b3be48019f84a200cd51774832fd3d1024"
R7_TREE = "73597ac5d3ed21c46f1b75c297708168bcdc9f10"
ENC = tiktoken.get_encoding("o200k_base")
VALUE_OPTS = {"-c", "--disable", "--enable", "--model", "-m", "--sandbox", "-s", "--profile", "-p"}


def show(spec):
    return sp.check_output(["git", "show", spec], cwd=ROOT)


def size(blob):
    text = blob.decode() if isinstance(blob, bytes) else blob
    blob = text.encode()
    return {"sha256": hashlib.sha256(blob).hexdigest(), "bytes": len(blob), "o200k_tokens": len(ENC.encode(text))}


def value(node, scope):
    match node:
        case ast.Constant():
            return node.value
        case ast.Name():
            return scope[node.id]
        case ast.JoinedStr():
            return "".join(value(part, scope) for part in node.values)
        case ast.FormattedValue():
            return str(value(node.value, scope))
        case ast.BinOp(op=ast.Add()):
            return value(node.left, scope) + value(node.right, scope)
        case ast.Call(func=ast.Attribute(value=ast.Name(id="json"), attr="dumps")):
            return json.dumps(value(node.args[0], scope))
        case ast.Call(func=ast.Name(id=name)) if not node.args:
            return scope[name]()
        case ast.List() | ast.Tuple():
            return [item for element in node.elts for item in
                    (value(element.value, scope) if isinstance(element, ast.Starred) else [value(element, scope)])]
    raise ValueError("unsupported expression: " + ast.unparse(node))


def strict_c_arm(rev):
    tree = ast.parse(show(f"{rev}:ai/hooks/strict_m3.py"))
    scope = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            try:
                literal = ast.literal_eval(node.value)
            except ValueError:
                continue
            target = node.targets[0]
            names = [t.id for t in target.elts] if isinstance(target, ast.Tuple) else [target.id]
            scope.update(zip(names, literal if len(names) > 1 else [literal]))
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    perm = funcs["permission"]
    defaults = {a.arg: ast.literal_eval(d) for a, d in zip(perm.args.args[-len(perm.args.defaults):], perm.args.defaults)}
    ret = next(n for n in ast.walk(perm) if isinstance(n, ast.Return))
    scope["permission"] = lambda: value(ret.value, scope | defaults)
    trial = funcs["native_trial"]
    assigns = {n.targets[0].id: n.value for n in ast.walk(trial)
               if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
    scope["auth"] = value(assigns["auth"], scope)
    argv = value(assigns["argv"], scope)
    env = [k.value for k in assigns["env"].keys]
    form = scope["FORM"]
    tasks = {}
    bench = ast.parse(show(f"{rev}:ai/hooks/benchmark.py"))
    for node in bench.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") in {"TASKS", "VARIANTS"}:
            tasks.update(ast.literal_eval(node.value))
    prompts = {t: size(tasks[t][0] + " " + form[t]) for t in ("range", "syntax-ambiguous")}
    return {"argv": argv, "env_names": env, "prompts": prompts, "rev": rev,
            "policy": size(show(f"{rev}:ai/__AGENTS.md")),
            "policy_install": "$CODEX_HOME/AGENTS.md via assets() (benchmark.policy('C'))",
            "skill": skill(rev), "skill_install": "$HOME/.agents/skills/navigation-retrieval (assets())",
            "image": "codex-retrieval-benchmark:0.172.0 (strict_m0_smoke.IMAGE)",
            "dockerfile_blob": sp.check_output(["git", "rev-parse", f"{rev}:ai/hooks/benchmark.Dockerfile"],
                                               cwd=ROOT, text=True).strip(),
            "project_agents_md": project_doc(rev)}


def skill(rev):
    text = show(f"{rev}:ai/skills/navigation-retrieval/SKILL.md").decode()
    front = text.split("---", 2)[1]
    return {"skill_md": size(text), "front_matter": size(front)}


def project_doc(rev):
    found = re.search(r'"AGENTS\.md": "([^"]*)"', show(f"{rev}:ai/hooks/benchmark.py").decode())
    return size(found.group(1).encode().decode("unicode_escape")) if found else None


def research_7():
    readme = show(f"{R7}:research/07-native-effort/README.md").decode()
    block = readme.split("the exact common native invocation is:", 1)[1].split("```bash\n", 1)[1].split("```", 1)[0]
    tokens = shlex.split(block.replace("\\\n", " "))
    assert tokens[-2:] == ["--", "$prompt"]
    argv = tokens[:-1]
    manifest = json.loads(show(f"{R7}:research/07-native-effort/manifest.json"))
    high = next(r for r in manifest if r["effort"] == "high")
    # The manifest pins sha256(json.dumps(argv)); a match proves the README argv is the exact template.
    assert hashlib.sha256(json.dumps(argv).encode()).hexdigest() == high["argv_template_sha256"]
    policy = size(show(f"{R7_TREE}:ai/__AGENTS.md"))
    assert policy["sha256"] == high["policy_sha256"]
    prompts = {}
    for r in manifest:
        assert hashlib.sha256(r["prompt"].encode()).hexdigest() == r["prompt_sha256"]
        prompts[r["task"]] = size(r["prompt"])
    patch = show(f"{R7}:research/07-native-effort/live_pilot.py.patch").decode()
    env_extra = re.findall(r"(\w+)=str\(", re.search(r"env\.update\(([^\n]+\n[^\n]+)", patch).group(1))
    bench_env = re.search(r"def benchmark_env\(home\):\n(.+?)\n\n", show(f"{R7_TREE}:ai/hooks/benchmark.py").decode(), re.S)
    env = re.findall(r'"([A-Z_]+)":', bench_env.group(1)) + env_extra
    return {"argv": argv, "argv_template_verified": True, "env_names": env,
            "env_note": "benchmark_env from 73597ac; launcher imports it from the unavailable c0a4f64 observer copy",
            "prompts": prompts, "policy": policy, "policy_install": "$CODEX_HOME/AGENTS.md (live_pilot assertion)",
            "skill": skill(R7_TREE), "skill_install": "unavailable (V2 launch.py is private)",
            "image": "sha256:f336d01d84fa2da8496ea69f80b2881e7f52e799666f8af886b020bd947890d3 (README)",
            "dockerfile_blob": sp.check_output(["git", "rev-parse", f"{R7_TREE}:ai/hooks/benchmark.Dockerfile"],
                                               cwd=ROOT, text=True).strip(),
            "project_agents_md": project_doc(R7_TREE), "service_tier": "unset (offline-evidence.json)"}


def options(argv):
    flags, config = [], {}
    tokens = iter(argv[2:])
    for token in tokens:
        if token in VALUE_OPTS:
            arg = next(tokens)
            if token == "-c":
                key, _, val = arg.partition("=")
                config[key] = val
            elif token in {"--disable", "--enable"}:
                config[f"features.{arg}"] = str(token == "--enable").lower()
            else:
                config[token.lstrip("-")] = arg
        elif token != "--":
            flags.append(token)
    return {"flags": flags, "config": config}


m3, bound, r7 = strict_c_arm("04059b4"), strict_c_arm("5ce1d8d"), research_7()
assert m3["argv"] == bound["argv"] and m3["env_names"] == bound["env_names"]
harnesses = {"strict-m3-C": m3, "strict-bound-C": bound, "research-7-C": r7}
for h in harnesses.values():
    h.update(options(h["argv"]))
    h["env_names"] = sorted(set(h["env_names"]))  # names only; values are never recorded
harnesses["launch-C"] = {"unavailable": "launcher not in public Git (4552a46 missing; 2026-11-30/ absent)",
                         "known": {"client": "0.172.0", "model": "gpt-6.2-sol", "effort": "high",
                                   "image": "sha256:f336d01d84fa2da8496ea69f80b2881e7f52e799666f8af886b020bd947890d3",
                                   "source": "9f8c51a:ai/RETRIEVAL-RESEARCH.md"}}
a, b = m3["config"], r7["config"]
diff = {"flags_only_strict": sorted(set(m3["flags"]) - set(r7["flags"])),
        "flags_only_research_7": sorted(set(r7["flags"]) - set(m3["flags"])),
        "config_only_strict": {k: a[k] for k in sorted(a.keys() - b.keys())},
        "config_only_research_7": {k: b[k] for k in sorted(b.keys() - a.keys())},
        "config_changed": {k: [a[k], b[k]] for k in sorted(a.keys() & b.keys()) if a[k] != b[k]},
        "policy_same": m3["policy"]["sha256"] == r7["policy"]["sha256"],
        "skill_md_same": m3["skill"]["skill_md"]["sha256"] == r7["skill"]["skill_md"]["sha256"],
        "project_agents_md_same": m3["project_agents_md"] == r7["project_agents_md"],
        "dockerfile_same": m3["dockerfile_blob"] == r7["dockerfile_blob"],
        "env_only_strict": sorted(set(m3["env_names"]) - set(r7["env_names"])),
        "env_only_research_7": sorted(set(r7["env_names"]) - set(m3["env_names"]))}
data = json.loads(OUT.read_text()) if OUT.exists() else {}
data["launch_inputs"] = {"tokenizer": f"tiktoken {tiktoken.__version__} o200k_base (local-estimate)",
                         "harnesses": {k: {x: y for x, y in v.items() if x != "argv"} for k, v in harnesses.items()},
                         "strict_vs_research_7": diff}
OUT.write_text(json.dumps(data, indent=2) + "\n")
print(json.dumps(diff, indent=1))
for name in ("strict-m3-C", "research-7-C"):
    h = harnesses[name]
    print(name, "policy", h["policy"], "skill", h["skill"], "prompts",
          {k: v["o200k_tokens"] for k, v in h["prompts"].items()})
