"""Phase 1: per-session first-response and total input, from pinned public reports only.

Private projections (research-7/, 2026-11-30/, corrected-pilot/) were unavailable on this host,
so first-response input is provider-measured only where a public report kept per-response usage.
"""
import json
import re
import subprocess as sp
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "archive-attribution.json"
SOURCES = {
    "strict-m3": "4d4bf27:ai/STRICT-RETRIEVAL-M3.md",
    "strict-bound": "5d9dbf7:ai/STRICT-RETRIEVAL-M3-BOUND.md",
    "launch": "9f8c51a8858896513e0bef7bf36866d998e86a18:ai/RETRIEVAL-RESEARCH.md",
    "research-7": "898bd0fa11f08074bc81a4036cb42fd22df4addf:ai/RETRIEVAL-RESEARCH.md",
    "research-7-client": "6d2941b3be48019f84a200cd51774832fd3d1024:research/07-native-effort/README.md",
}
N = r"([\d,]+)"


def show(name):
    return sp.check_output(["git", "show", SOURCES[name]], cwd=ROOT, text=True)


def num(text):
    return int(text.replace(",", ""))


def version(name, after=None):
    text = show(name)
    found = re.search(r"[Cc]odex(?:-cli| CLI)? (0\.\d+\.\d+)", text.split(after, 1)[1] if after else text)
    return found.group(1) if found else None


def row(harness, task, arm, responses, total, cached, first=None, per_response=None, client=None):
    label = lambda value: "provider" if value is not None else "unavailable"
    return {"harness": harness, "task": task, "arm": arm, "responses": responses,
            "first_response_input": first, "total_input": total, "cached_input": cached,
            "per_response_input": per_response, "client_version": client, "source": SOURCES[harness],
            "labels": {"responses": label(responses), "first_response_input": label(first),
                       "total_input": label(total), "cached_input": label(cached),
                       "client_version": "config" if client else "unavailable"}}


rows = []

text = show("strict-bound")
per = [(num(a), num(b)) for a, b in re.findall(rf"^\| C \d \| {N} \| {N} \|", text, re.M)]
total = num(re.search(rf"^\| Total input tokens \| {N} \| {N} \|", text, re.M).group(2))
cached = num(re.search(rf"^\| Cached input tokens \| {N} \| {N} \|", text, re.M).group(2))
count = int(re.search(r"^\| Completed model responses \| (\d+) \| (\d+) \|", text, re.M).group(2))
assert len(per) == count and sum(p[0] for p in per) == total and sum(p[1] for p in per) == cached
rows.append(row("strict-bound", "syntax-ambiguous", "C", count, total, cached, per[0][0],
                [p[0] for p in per], version("strict-bound")))

m3 = re.findall(rf"^\| (\d) \| (Range|Harder structural) / C \| {N} / {N} / [\d,]+ \| [\d,]+ \| (\d+) \|",
                show("strict-m3"), re.M)
assert len(m3) == 2
for order, task, total, cached, responses in m3:
    rows.append(row("strict-m3", task.lower(), "C", int(responses), num(total), num(cached),
                    client=version("strict-m3")))

text = show("launch")
launch = re.findall(rf"^\| (\d) \| C (range|identifier) \| (\d+) \| {N} / {N} / [\d,]+ \|", text, re.M)
assert sum(num(t) for *_, t, _ in launch) == num(re.search(rf"^\| Total provider input \| {N} \|", text, re.M).group(1))
assert sum(int(r) for _, _, r, _, _ in launch) == 9
for order, task, responses, total, cached in launch:
    rows.append(row("launch", f"{task} (session {order})", "C", int(responses), num(total), num(cached),
                    client=version("launch", "### Experiment 01 — matched live pilot")))

text = show("research-7").split("#### Per-task comparisons", 1)[1].split("#### Subtotals", 1)[0]
cells = {name: [tuple(map(num, re.match(rf"{N} → {N}", c.strip()).groups())) for c in rest.split("|")[:3]]
         for name, rest in re.findall(r"^\| (Provider input|Cached input|Completed responses) \|(.+)\|$", text, re.M)}
assert cells["Provider input"][0][0] + cells["Provider input"][1][0] == 145_465  # accepted High subtotal
for i, task in enumerate(("ordinary", "alias", "wiring")):
    for j, arm in enumerate(("C-H", "C-M")):
        rows.append(row("research-7", task, arm, cells["Completed responses"][i][j], cells["Provider input"][i][j],
                        cells["Cached input"][i][j], client=version("research-7-client")))

# Arithmetic only: P = I/n - (n-1)*g/2 for the linear model P + (i-1)*g.
slope = (per[-1][0] - per[0][0]) / (len(per) - 1)
for r in rows:
    mean = r["total_input"] / r["responses"]
    r["fit"] = {"mean_input_per_response": round(mean),
                **{f"P_at_g{round(g)}": round(mean - (r["responses"] - 1) * g / 2) for g in (slope, 600)}}

data = json.loads(OUT.read_text()) if OUT.exists() else {}
data["first_response"] = {"rows": rows, "g_measured_bound_c": round(slope), "g_plan_fit": 600,
                          "labels_note": "fit = arithmetic on provider totals; not observation"}
OUT.write_text(json.dumps(data, indent=2) + "\n")
for r in rows:
    print(f'{r["harness"]:13} {r["task"]:24} {r["arm"]:4} n={r["responses"]} total={r["total_input"]:>7} '
          f'first={r["first_response_input"]} mean={r["fit"]["mean_input_per_response"]} '
          f'P@g{round(slope)}={r["fit"][f"P_at_g{round(slope)}"]} P@g600={r["fit"]["P_at_g600"]} v={r["client_version"]}')
