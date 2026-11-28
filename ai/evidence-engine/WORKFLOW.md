# Evidence-Gated Workflow

## Phase 0: what the engine already does

The engine already answers “what changed?” and “which checks apply?” The gap is
recording what an engineer concluded from those facts and checking that those
conclusions still apply before progressing.

| Capability | Coverage before implementation | Evidence and decision |
| --- | --- | --- |
| Locate, trace and read | Supported | `Discovery` combines bounded rg, Python AST, ast-grep, the Neovim LSP helper and smart-read lexical ranges. Reuse it; aliases, dynamic dispatch and external wiring are not exhaustively covered. |
| Session, freshness, replay | Supported | `evidence_state.snapshot/session/store` track Git HEAD, index, tracked and untracked file contents; `status`, `expand --replay` and `evidence` recover ranges. Reuse private version-1 sessions; ignored files and submodule contents are outside coverage. |
| Compact retrieval, deduplication | Supported | `merge_ranges`, `evidence_version`, `project`, `fit` and evidence paging preserve references and expose omissions. Reuse evidence IDs and add only compact gate output. |
| Diagnosis, caller assessment and stopping | Partial | The shared navigation skill gives guidance; discovery reports partial coverage. Add a pre-edit record backed by session evidence. |
| Diff, scope and complexity review | Partial | `evidence_verify.changes/impact` compare the task baseline, report overlap and identify Python declarations and potential contract changes. Reuse impact; require a scope reconciliation and rationale for findings. |
| Verification and freshness | Partial | `engine.toml`, `select` and `execute` select mandatory/risk checks and preserve statuses and private logs. Existing status compares worktree and policy fingerprints. Bind gated checks to the selected plan and observable runtime inputs. |
| Lifecycle, completion and checkpoint summaries | Missing | Session state had no semantic assessments or completion decision. Add one session command with three checkpoints, not a second state store. |
| Codex and Claude Code integration | Partial | `install.sh --retrieval-only` installs the shared engine and skill for both clients. Extend those paths; no new hooks. |

Checkout `doctor --json` reported Git, rg, ast-grep, smart-read, Neovim and all
configured language servers available under Python 3.13. This checks
availability, not server correctness in every repository or live client.
Direct search and reads (`rg`, `sed`), Git diff, RTK output filtering and Python
unittest remain sufficient for small tasks. The existing suite covers ambiguous
symbols, untracked callers, stale/delta/replayed evidence, output budgets, dirty
baselines, policy selection, missing checks and empty test selection.

Implementation boundary: one gate module, small changes to engine dispatch and
verification provenance, existing installer and shared skill. Extend the
temporary-Git-repository tests and run the applicable repository policy checks.
The existing benchmark compares discovery commands on a frozen older checkout;
it cannot estimate gate or end-to-end model overhead.

## Efficiency evaluation

The gated and ungated flows use the same discovery, diff and checks. To repeat
the comparison, use the temporary Git fixture in `test_evidence_engine.py`: a
private edit to `target`, the same edit with explicit `shared_contract`
escalation, and a signature change adding an optional argument. Use separate
worktrees and state directories per attempt. In each, investigate once, add
the edit, review impact, replay evidence for shared/contract cases, and verify
once. Use dry-run and status for the ungated flow; for the gated flow record
the three checkpoints (renew pre-edit after replay for shared/contract cases)
and take the commands and policy hash from pre-verify. Time only CLI
subprocesses, sum stdout/stderr bytes, and count retrievals, executed checks
and changed paths. Compare medians across three runs.

| Fixture | CLI calls, ungated → gated | Output bytes, ungated → gated | CLI seconds, ungated → gated | Retrievals / checks in each flow |
| --- | ---: | ---: | ---: | ---: |
| Private fix | 5 → 6 | 5,609 → 6,183 | 7.80 → 7.35 | 1 / 1 |
| Shared risk | 6 → 8 | 8,898 → 9,724 | 11.19 → 12.45 | 2 / 2 |
| Signature change | 6 → 8 | 9,037 → 9,799 | 8.97 → 11.57 | 2 / 2 |

Both flows verified one changed file in each fixture. The gated flow buys a
recorded engineering decision at each checkpoint, not fewer calls than a
well-executed ungated run. Timings were collected alongside test runs and are
noisy. Output bytes exclude agent-authored input and are not model tokens.
These measurements do not establish net token, runtime, or end-to-end
quality gains. Leave the gates opt-in where direct tools suffice.

## Verification commands

```bash
python3 -m unittest discover -s ai/evidence-engine -p test_evidence_engine.py
python3 -m unittest ai.test_llm.AgentInstallationTests ai.test_llm.NavigationLspTests ai.test_llm.IdleCompactTest ai.codex.test_codex.CompactWarningTest ai.codex.test_codex.CodexIdleCompactTest
bash -n ai/install.sh
git diff --cached --check
```
