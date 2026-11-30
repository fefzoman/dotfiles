"""Pilot Stage 0, check C3: offline capture of `??` arms A and B (no model calls).

`??` argv from ai/install.sh, plus analytics.enabled=false (proposal §6). The home is Phase 2's Research 7
home (policy and navigation skill), not the installed production profile. A is captured twice so that
date/time drift in environment_context can be told apart from real differences.
"""
import json
import subprocess as sp
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capture as c  # noqa: E402

QQ = ["codex", "--ask-for-approval", "never", "exec", "--model", "gpt-6-sol", "-c", 'model_reasoning_effort="medium"',
      "--sandbox", "read-only", "--skip-git-repo-check", "--output-last-message", "/tmp/answer",
      "-c", "analytics.enabled=false", "--"]
B = ["-c", "agents.enabled=false", "--disable", "goals", "--disable", "apps"]
ARMS = {"baseline": [], "baseline-repeat": [], "B": B}
OUT = Path(__file__).resolve().parents[1] / "stage0-c3-inventory.json"
EXPECTED = ("tool:collaboration", "multi_agent", "tool:functions/exec")  # agents tools/guidance; goals live in exec
VOLATILE = {"environment_context"}

stage = c.prepare("stage0-c3")
(stage / "matrix.json").write_text(json.dumps({"image": c.IMAGE, "prompt_sha256": c.hashlib.sha256(c.PROMPT.encode()).hexdigest(),
                                               "baseline_argv": QQ, "arms": ARMS, "mode": "capture"}, indent=2) + "\n")
for arm, extra in ARMS.items():
    c.run(stage, arm, "capture", QQ, extra=extra)
sp.run([sys.executable, "-I", "-B", str(c.SCRIPTS / "inventory.py"), stage.name, "--root", str(c.PRIVATE / "stage0-c3"),
        "--out", str(OUT)], check=True, stdout=sp.DEVNULL)
data = json.loads(OUT.read_text())
b = data["arms"]["B"]
noise = set(data["baseline_repeat_diff"])
diff = {**{f"removed {k}": v for k, v in b["removed"].items()}, **{f"added {k}": v for k, v in b["added"].items()},
        **{f"changed {k}": v for k, v in b["changed"].items() if k not in noise | VOLATILE}}
unexpected = sorted(k for k in diff if not any(e in k for e in EXPECTED))
s_local = -(b["delta_tokens"] - sum(v for k, v in b["changed"].items() if k in noise | VOLATILE))
apps = sum(v for k, v in diff.items() if "app" in k.lower())
data["c3"] = {"diff_excluding_time_drift": diff, "unexpected_components": unexpected,
              "S_B_local": s_local, "apps_share_local": apps, "time_drift_components": sorted(noise | VOLATILE),
              "stop": bool(unexpected) or s_local < 2000,
              "limitation": "custom-provider path; apps and catalog-driven tool mode for gpt-6-sol may differ on the ChatGPT backend"}
OUT.write_text(json.dumps(data, indent=2) + "\n")
print(json.dumps({"A_total": data["arms"]["baseline"]["total_tokens"], "B_total": b["total_tokens"],
                  "posts": {a: v["posts"] for a, v in data["arms"].items()}, "repeat_diff": data["baseline_repeat_diff"],
                  **data["c3"]}, indent=1))
