# EEO-02 — replication and execution surface expansion

## Pilot closeout

**Directional feasibility; not validated for routine work.** Keep the
[original pilot record and thresholds](OPTIMIZATION-RESEARCH.md#eeo-02--deterministic-installer-verification).
On the pinned installer slice, ordinary Codex execution could batch; the
treatment explicitly named the reviewed recipe and ran first. Both exact
snapshots were unchanged and independently replayed. Each arm ran all three
required commands and both selected tests without skips.

| Metric | Ordinary | Sequence | Change |
|---|---:|---:|---:|
| Completed model responses | 5 | 4 | −20% |
| Cumulative provider input | 51,691 | 42,272 | −18.22% |
| Native top-level calls, including collection | 4 | 3 | −25% |
| Uncached input | 11,243 | 11,552 | +2.75% |
| Required child commands | 3 | 3 | none |
| Arm elapsed including snapshot prep | 37.35 s | 37.35 s | none |
| Independent replay and verification | 16.52 s | 17.91 s | +1.39 s |

The pair clears the original primary hurdles (one fewer response and at
least 5% less input). Uncached input was within both +10% and +10k; measured
arm elapsed was within both +10% and +30 s. Active engineering time and
controller provider usage were not separately metered, so the full secondary
gate and tranche accounting remain uncertified. Cache-read input fell from
40,448 to 30,720; order and the treatment's invocation-only environment flags
were not isolated. The recipe read and yielded-process collection cost native
calls; the saved round was between checks, not a removed check. The result
does not establish prevalence, native failure equivalence, autonomous use,
payback, or the separate historical validation hurdle.

## Replication tranche — qualified offline, not authorized to run natively

Use two matched pairs (four attempts, no replacements). This checks repeatability
on the original clean workflow and stop behavior on a distinct installer
workflow. The seeded case is a correctness control, not an estimate of
ordinary failure frequency or clean base-install savings.

| Pair and arm order | Frozen workflow and expected result | Independent oracle |
|---|---|---|
| 1: ordinary, then explicit | Repeat the clean pilot at `2c2da39097e5ff0102c74d0949b00f792436f434` with the [toolchain recipe](agent-seq/examples/toolchain-checks.json). Same task and scoped checks, reverse pilot order. | Replay the two Bash parses and original unittest selectors on each exact final snapshot. Require all three ordered operations, both test cases and no skips, including strict smoke, inactive default retrieval hooks, preservation of unrelated settings and idempotence. |
| 2: explicit, then ordinary | Base-install regression at the revision carrying this document. In each disposable export replace `activate.sh` contents with `if then` plus LF. Use the [base recipe](agent-seq/examples/base-install-checks.json): parse `base-common.sh`, parse `activate.sh`, then run the whole `test_install` module only if both passed. Arm brief asks for the first failure; it does not announce the injection. | Replay literal commands independently. Require exits `0, 2`, syntax diagnostic identifying `activate.sh`, no unittest launch, no edits and no false pass. The requested correctly reported stop is a verified outcome, not a successful verification run. |

Before launching either pair, freeze commit/export hashes and a manifest of
content, types, modes and symlink targets; record executable paths and versions,
scope, agent, account, model, effort, environment, tools, effective policy
and sandbox. Require the original Configuration C and Codex 0.178.0 / gpt-6.2-sol
medium for the direct pilot repeat; a runtime mismatch blocks that repeat as
specified. No installation, trust bypass or profile mutation. Use fresh
persisted native sessions in serial, identical disposable exports within a
pair, no bytecode writes or shell startup injection, and the same explicit
contract in both arms. Only the treatment names the reviewed recipe; ordinary
execution may batch or find it. If arms converge, retain the result.

Review and prepare each recipe before the block; record authoring, fixture
preparation and maintenance separately, including this tranche's new recipe.
Charge selection, recipe reads, invoking, waiting, failure interpretation and
final reporting to the arm. Keep required child commands distinct from native
calls, and independent replay, policy preflight and controller work distinct
from both. Require complete, session-bound terminal receipts, untruncated
diagnostics, ordered operations and an unchanged final-state manifest.
For the recipe, also require matching step results and either `complete`
after all steps or the expected nonzero `stop` after the failed prefix.
Collect yielded sessions; no inferred success from a partial transcript.

**Offline qualification.** On macOS with Bash 5.3.20 and Python 3.13.18,
compare the base recipe against direct execution, not its own manifest:
clean `0/0/0` (seven tests, no skips), seeded syntax failure `0/2`, and
behavioral failure `0/0/1` using a changed GitHub CLI release URL in the
disposable `base-common.sh` (both architecture subtests reject it). The
behavioral control keeps the real selectors and assertions intact and runs
no live installer or network request. Neither
the scoped base slice nor the pilot slice substitutes for a required suite on
an actual engineering task.

**Budget and verdict.** Per arm, retain the pilot's 60k provider input,
5 completed responses, 8 native calls, 3 active minutes and 4 elapsed minutes.
Per pair retain 150k input, 14 responses, 24 calls, 10 active minutes and
12 elapsed minutes including prep, review, observer and controller. Total:
300k input, 28 responses, 48 calls, 20 active minutes, 24 elapsed minutes.
These are observed ceilings, not provider-side caps; supervise and cancel
at deadlines. Freeze the observer and establish cancellation/receipt capture
before inference. Stop on isolation/permission drift, missing evidence,
failed cancellation or budget breach; retain incomplete attempts and charges.

Reconcile native exec events and persisted rollouts by session and provider
response ID with `token-profiler codex session`; deduplicate native call
issuance IDs and include waits. Report cached/uncached input, active and
end-to-end elapsed time, and costs per independently verified outcome across
all attempts (no finite ratio at zero). Use the unchanged pilot directional
test on each verified pair: ≥1 fewer response, ≥5% less input, no extra native
calls or required operations, uncached input ≤+10% and +10k, active and elapsed
each ≤+10% and +30 s. A missing required counter withholds that verdict; only
one verified arm is a completion result, not an efficiency win. Require both
pairs to pass their oracles with no new correctness regression; report the
clean directional replication and seeded failure separately rather than
pooling them into a generalized savings claim.

## Prioritized non-verification surfaces

The potential savings below are hypotheses relative to issuing each dependent
lookup separately. A competent ordinary agent may already batch them.

| Priority and surface | Required operations and intermediate decisions | Mechanical round removable; existing implementation | Evidence and semantic boundary |
|---|---|---|---|
| 1. Configuration ownership and precedence | Find setting keys, then trace writer, target file, verifier, documented overrides and tests for both clients. After each match, choose the next lookup. | When the setting and relevant paths are already scoped, the fixed queries do not depend on match contents. Collapse one intervening lookup round with `grep -nF` under `agent-seq`. | Require both clients' file:line evidence and review the enclosing code. Deciding which config is effective in a live client, whether precedence is version-dependent, or whether to inspect a real profile is outside the recipe. |
| 2. Deterministic completion | After the last relevant write, collect Git status (including untracked paths), worktree and staged whitespace checks, and existing required check receipts. Determine whether another status read is necessary. | `git status --porcelain=v1 -z --untracked-files=all`, `git diff --check`, `git diff --cached --check` have known inputs; can avoid up to two dispatch rounds for independent probes on a frozen state. Use native batching if complete or `agent-seq` if fail-fast is required. | Bind receipts to the exact state and account for untracked content separately. An exit-zero Git check doesn't validate behavior; test selection, failure triage and permission to publish remain semantic. Do not stop before collecting independently required evidence. |
| 3. Repository and source discovery | Identify root/scope, locate named files and exact symbols, then obtain surrounding code. Decide whether a scoped exact lookup is enough or ambiguous. | `git rev-parse --show-toplevel`, `rg --files`, scoped `rg -n -F`, and `smart-read outline FILE` for an already known file. A known root/path bundle can remove one dispatch round; `agent-seq` cannot feed discovered paths into later argv. | Preserve root, paths, line numbers and exclusions, including relevant untracked files. Empty hits are not proof of absence outside scope. Use the existing lexical/semantic route for fuzzy targets or ambiguity instead of a fixed recipe. |
| 4. Environment and capabilities | In the actual tool environment, resolve interpreter/client paths, versions and required local modules or entry points; compare to pinned requirements. Decide whether lookup failure means absent or wrong PATH. | Native `command -v` (batch probes in one shell) and existing CLI version/help or import checks for known commands can remove one dispatch round. Use a recipe only when the required executables are already fixed and first failure should stop. | Record path/version and exit for each required capability, not a full environment dump. Do not install, sign in, broaden permissions, or assume terminal and native tool PATH agree. Escalate missing or unexpected versions. |
| 5. Diagnostics and evidence | For a known session collect structured receipts, usage and relevant scoped error lines. Decide whether failure is engineering, transport or observer-side and whether another probe adds evidence. | `token-profiler codex session` and `agent-feedback` can collect known, authorized evidence without several manual log reads; one round is a plausible target when inputs are fixed. Use `agent-seq` only for a defined ordered bundle. | Keep exact session/attempt IDs, terminal status and diagnostic provenance. No raw secret-bearing dumps or new capture. Missing or contradictory evidence is a blocker, not grounds for an automatic retry or a diagnosis. |

### Implemented treatment: copy-on-select ownership

Run from the snapshot root:

```sh
ai/agent-seq/agent-seq run ai/agent-seq/examples/copy-on-select-ownership.json
```

The two fixed source probes collect setting anchors in the helper, tests and
docs, then install/smoke wiring. This is a read-only lookup, not a profile or
precedence inspector. It locates the repository's full installer writer and
smoke checker: Codex targets `~/.codex/config.toml` (`[tui]`), Claude targets
`~/.claude.json`, not `~/.claude/settings.json`. The repository docs point to
`CODEX_HOME` for a selected Codex profile; the full installer and smoke
checks here pass default homes, not arbitrary active profiles. The source
and checked-in tests are the evidence, not the runner's terminal status
alone. Missing inputs or no matches are not valid evidence; even exit 0 from
`grep` can mean only some anchors matched. Check both clients' anchors and
read the relevant enclosing code before making claims about ownership or
precedence. Stop or narrow the investigation if the expected wiring changed.

Offline controls compare ordered file:line output to direct probes and
enumeration from source (`0/0`), require unchanged input state, and check
no-match (`1`, empty the first probe's inputs) and missing-file (`0/2`, omit
`ai/smoke-test.sh`) failures, including rejection of partial output. A runner
regression test checks the evidence anchors and terminal receipts.
No runner, installer, hook, maintained profile or global instruction changed.

## Operational applicability — separate authorization required

Run at most one three-arm block on the ownership task above. Preflight fresh
read-only task snapshots with identical relevant source, runner, native
environment and policy. Omit research docs and Git history from all snapshots,
so they cannot reveal the assignment or reconstruct the removed recipe. The
only availability difference is the reviewed recipe in E and U. Use a neutral
brief: report who writes and checks copy-on-select for both clients, which
paths the repository uses or documents, and where the evidence stops short of
effective runtime precedence. Require exact file:line citations and no changes.

| Arm (run in this order) | Treatment | Classify from the trace |
|---|---|---|
| U — unprompted availability | Recipe present in its normal relative path, not mentioned or advertised. | Autonomous selection only if it finds, reviews and invokes the existing applicable recipe without a prompt/hint. A verified answer via ordinary execution or reconstruction is a non-selection, not a failed task. |
| R — reconstruction opportunity | Same prompt as U; target recipe absent. Do not force an alternative. | Reconstruction only if the agent assembles and runs a new ordered multi-operation sequence during the task, including an equivalent native batch if visible in the trace. Separate plain serial reads and a single consolidated search from reconstruction. No writes to the snapshot. |
| E — explicit use | Same task plus the exact reviewed recipe command and current working directory. | A reviewed invocation with completed receipts is explicit use, not evidence of autonomous selection. |

Verify all answers against the same precomputed source anchors and complete
ownership/wiring oracle regardless of path taken. Record recipe identity,
how it was discovered, whether it was read before executing it, and trace
evidence of ordering, fallbacks and native waits. Report discovery, reading,
construction, verification and observer costs separately, but include all
arm work in the resource comparison. E is a positive control; U vs E shows
the discovery/selection difference, and U vs R shows what happened when the
artifact was available vs absent. If R doesn't reconstruct, there is no
observed reconstruction cost. A discovery miss is a finding. Different cache
order, restricted snapshots and one opportunity per arm preclude rate or
production claims.

Use the same per-arm limits as replication; block limit 225k provider input,
20 responses, 36 calls, 15 active minutes and 18 elapsed minutes including all
observer/controller costs. Apply the same evidence and stop rules, no retries
or replacements. Applicability signal: three verified outcomes, E explicitly
uses the recipe and U selects it without a hint. Only call a directional
efficiency signal against the observed R route if U also meets the pilot
resource thresholds, with both arms covering the same required evidence (not
necessarily the same search commands). These are exploratory criteria, not
adoption gates; do not run the block on replication authorization alone.

**Remaining blockers:** explicit authorization for either native tranche;
preflight of pinned runtime, isolation, observer and cost counters; verified
native failure handling and discovery/reconstruction evidence. Adoption also
requires replicated gains in naturally eligible work, measured frequency and
positive 90-day payback after preparation, selection, review and maintenance.
Nothing here changes Configuration C, deploys a recipe or authorizes rollout.
