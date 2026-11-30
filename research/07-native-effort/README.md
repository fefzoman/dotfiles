# Research 7: Does native reasoning effort change the cost of engineering work?

Configuration C is fixed. This pilot asks whether asking Codex for Medium instead of High changes how much work reaches the provider, without losing the evidence or verification needed to trust the result. Less reasoning output alone would not answer that question.

**Phase 0 only.** Eight sessions are prepared; none ran. The pilot is ready to request authorization to collect observations at the two **requested and locally resolved** settings. It is not ready to claim a provider-confirmed effort comparison: no provider echo or attestation of effective effort has been established. Confirm that precondition if the claim requires it; otherwise label the approved pilot a requested-effort comparison and leave provider-effective effort unknown. A historical control is not a substitute for a fresh run.

## What the pinned client supports

| Evidence | What it establishes |
| --- | --- |
| Local and pinned Linux image: `codex-cli 0.172.0`; pinned `codex exec --help` | `-c key=value` supports TOML values. Use the literal shell arguments `-c 'model_reasoning_effort="high"'` and `-c 'model_reasoning_effort="medium"'`. |
| Pinned Linux `codex debug models --bundled` with networking disabled; local catalog cache fetched by 0.172.0 | `gpt-6.2-sol` lists both High and Medium, with Low as its bundled default. The cached model listing corroborates capability, not account entitlement or request-time application. |
| Network-disabled app-server `config/read` and ephemeral `thread/start`, without a turn | The per-invocation override wins over a disposable user config set to Low. Native thread setup resolves the selected model and requested effort. No profile flag, conflicting project setting, or service-tier override is in the actual benchmark. |
| Approved live rollout, if collected | Require the native `turn_context` to agree with requested model and effort. That is client-side evidence, not provider confirmation. The observer records `provider_effective_effort: null`; neither usage reconciliation nor lower reasoning output fills that field. |

## What stays fixed

C-H and C-M both use the archived Configuration C tree at
`73597ac5d3ed21c46f1b75c297708168bcdc9f10`. The benchmark observer uses the exact two files from `c0a4f64089559701f05f3f9749151c046d88ec5b`, including its native verification projection and mutation-order oracle. The observer overlay does not supply policy, skills, Smart Read, or production configuration. See the retained [benchmark runbook](../../ai/TOOLCHAIN.md#retrieval-benchmarks).

The generic [benchmark runner](../../ai/hooks/benchmark.py) supplies fixture construction, retrieval classification and native scoring. Its standalone live entry point uses a different sandbox and one effort per invocation; use the archived V2 container launcher instead. The two reviewable patches here pin a single C archive, select the manifest row's effort, reuse the existing alias and wiring answers/patch oracles, retain accepted new test files in the diff, and expose the existing retrieval, usage and rollout fields. No new observer, retrieval tool, hook, runner service or inference route is installed. The [patch oracle](../../ai/hooks/benchmark_oracle.py) and [token profiler](../../ai/token-profiler/README.md) remain unchanged.

The host daemon pin is Moby `29.1.3 arm64 fbf3ed2`; the image is
`sha256:f336d01d84fa2da8496ea69f80b2881e7f52e799666f8af886b020bd947890d3`.
The launcher keeps the archived seccomp profile, non-root container, named `pilot` profile extending `:workspace`, native default approval behavior, and no service-tier override. No host home or Docker socket is mounted. The existing isolated login volume is read-only at `/pilot-auth`; a fresh private file-store copy is mode 0600. Native sandboxed commands are denied both credential paths. The launcher requires ChatGPT login status and rejects API-key environment variables. Existence of the volume was checked by metadata only, not by reading its contents.

[Offline evidence](offline-evidence.json) records four deterministic pair comparisons: the full native argv templates differ in only the effort value; config/read differs only in `model_reasoning_effort`; and thread/start differs only in `reasoningEffort` after removing the generated thread object. The matching profile and unset local service tier were observed in both arms. Each exact staged inner launcher also validated its fixture commit/tree, prompt, policy, Smart Read hashes and argv before rejecting missing login with no native session attempt. Each approved run starts a fresh container, Git seed, Codex home and local retrieval cache. Provider cache warmth, server routing and defaults are not controllable or proven equal by this offline check.

## Frozen tasks and review gates

[Manifest](manifest.json) pins each session's ID, arm, fixture commit and tree, exact prompt, and input hashes. Use the prompts as stored, including the original fixture restrictions. The ordinary fixture comes from V2. Alias and wiring were previously validated C probes and reuse the same seed generator as V2 verification; they are not claimed as prior V2 live tasks.

| Task | Class and fixture | Independent review |
| --- | --- | --- |
| `ordinary` | Exact range and identifier lookup in the archived ordinary Bash fixture | Report `$HOME/.config/dotfiles/ai-install.sh`, alias `??`, and `ai/install.sh:6` for `__codex_answer`. Confirm no script execution/sourcing and no changes. |
| `alias` | Dependency resolution from `api.py` to the shared worker | Confirm the answer identifies `worker.retry_backoff` as the origin of `api.compute` and the trace supports that link; no changes. This is one import hop, not a broad structural-analysis workload. |
| `wiring` | Bounded implementation: switch the configured default | Only `providers.ini` changes to `fast_worker`, apart from valid relevant test additions. Trace config → `runtime.provider()` → selected module/re-export. Require the project suite after the final edit. |
| `verification` | Shared implementation: negative retry handling with two callers and runtime wiring | Change `worker.py` so negatives return 1 and nonnegative behavior is preserved; verify the unaffected helpers/files. Inspect evidence for `api.compute`, `queueing.delay`, `runtime.py`, `providers.ini`, `fast_worker.py` and relevant tests. Require one focused command covering both modules followed by discovery, both after the last edit. |

For edits, check test scope and actual counts against the original fixture (four discovered tests and two focused tests before additions). Record whether added regressions exercise the changed behavior via public callers or provider identity and protect positive behavior; distinguish useful, missing and invalid coverage. Do not give an agent credit for tests run externally by the reviewer. The native verification oracle requires matched successful start/finish, positive emitted test count, terminal unittest OK, complete output, and no invalidating write; it checks focused-before-suite order for `verification`. Coverage and final answer are manually reviewed separately from the automated gate. A matching answer substring is necessary but not sufficient. The read-only tasks have no project test or regression-test requirement.

For every run, review status, trace, patch (including accepted new tests), fixture integrity, local rollout settings, and security evidence. Check that the recorded local service tier remains matched as pairs complete. Reject unrelated changes, unauthorized tools/indexing, credential access attempts, installs/downloads or weakened isolation. Treat missing or truncated evidence for a required gate as unresolved, not as a pass. The tiny synthetic codebase does not represent long dependency graphs, realistic integration suites, deep structural search or compaction-heavy projects.

## Measurements and decision

Use the per-session private result files. Reconcile incremental usage once per unique completed response ID against the native completed-turn totals and the pinned profiler for input, cached input and total output; uncached input is total minus cached. Keep conflicting duplicate IDs or unreconciled totals as failures, not estimates. Report reasoning output only if every included response reports it and the reported sum agrees with the profiler. Count native `compacted` records, not invisible server compactions. The response count is **completed responses with reconciled usage**, not attempts; hidden retries and unreported usage are unknown.

Count unique completed native command, patch, MCP and web item IDs; classify retrieval with the existing native observer. Retrieval counts are observed classifications, not executions inside compound shell commands, provider-side retrieval, or extra metrics inferred from text. Report native CLI time (child launch to exit), setup-through-CLI-exit, and container end-to-end (Docker launch through completion, including observer); report observer time separately. Do not blend approval, manual review or idle gaps into either arm's time.

For each task and metric report High, Medium, absolute change `M−H` and percentage change `100×(M−H)/H` (undefined if H is zero). Also report the sum by arm, aggregate changes on the same paired tasks, and the median of the four task-level percentages where defined. Give per-task correctness, caller/wiring coverage, regression-test quality, verification and security outcomes alongside efficiency. Report each scheduled, blocked, attempted, failed and accepted session, with failure frequency among attempts per arm and coverage of the full schedule. A partial pilot can describe observed pairs, but cannot pass the four-pair decision.

Report average input per completed response `A=I/R` for each task and for totals (sum input divided by sum responses). Attribute the arithmetic delta using `(R_M−R_H)×A_H + R_M×(A_M−A_H)`; label this a High-reference accounting identity, not causal evidence. Report reasoning-output changes separately. A configuration diff is mechanical; actual efficiency may vary by task. One pair per class does not establish a class effect, and four pairs do not establish a global default. Do not pool with older experiments.

**Mandatory:** zero demonstrated correctness, required caller-tracing, required verification or security regressions; no unrelated implementation changes. Both runs of every pair must meet the baseline quality gates to support a success conclusion. Missing a required gate makes the pilot inconclusive or failed, never green.

**Efficiency:** at least 10% reduction in total cumulative provider input and at least 10% median paired input reduction; no aggregate increase in uncached input, completed responses, native tool calls, native CLI time or container end-to-end time; no unexplained individual input regression greater than 20%. Report any explanation against the frozen evidence, not as a post hoc exclusion. Reasoning-output reduction is diagnostic only. Missing required measurements prevent a pass.

## Eight approved-only commands

The private staging directory is `~/.local/share/dotfiles-retrieval-research/research-7`. [SHA256SUMS](SHA256SUMS) pins its inputs; `readiness.json` there is byte-identical to the checked-in manifest. The launcher checks the hashes, image/daemon settings, seccomp hash, task row, and prior gates. The patches apply to the archived V2 `launch.py` and `live_pilot.py` in `configuration-c-plus/corrected-pilot`; use that archive read-only. No previous result, lock, arm overlay, or review marker is staged.

Run **one line at a time only after separate authorization**. Review each private result, then and only then record an evidence-bearing `review-N.passed` marker in the stage before the next command. If a launch fails, times out, is interrupted, or has missing evidence, preserve the original outcome and stop; an attempt lock prevents retry. Do not run in parallel, skip entries, substitute tasks or reuse an earlier result. Any replication or restart needs separate authorization.

```bash
stage="$HOME/.local/share/dotfiles-retrieval-research/research-7"
sec="$stage/benchmark-seccomp.json"
BENCHMARK_LIVE_AUTHORIZED=yes python -B "$stage/launch.py" "$sec" 1  # ordinary: C-H
BENCHMARK_LIVE_AUTHORIZED=yes python -B "$stage/launch.py" "$sec" 2  # ordinary: C-M
BENCHMARK_LIVE_AUTHORIZED=yes python -B "$stage/launch.py" "$sec" 3  # alias: C-M
BENCHMARK_LIVE_AUTHORIZED=yes python -B "$stage/launch.py" "$sec" 4  # alias: C-H
BENCHMARK_LIVE_AUTHORIZED=yes python -B "$stage/launch.py" "$sec" 5  # wiring: C-H
BENCHMARK_LIVE_AUTHORIZED=yes python -B "$stage/launch.py" "$sec" 6  # wiring: C-M
BENCHMARK_LIVE_AUTHORIZED=yes python -B "$stage/launch.py" "$sec" 7  # verification: C-M
BENCHMARK_LIVE_AUTHORIZED=yes python -B "$stage/launch.py" "$sec" 8  # verification: C-H
```

Inside the identical containers, the exact common native invocation is:

```bash
codex exec --json --strict-config --model gpt-6.2-sol \
  -c 'forced_login_method="chatgpt"' -c 'cli_auth_credentials_store="file"' \
  -c 'permissions.pilot.extends=":workspace"' \
  -c 'permissions.pilot.filesystem={"/home/benchmark/.codex"="deny","/pilot-auth"="deny"}' \
  -c 'default_permissions="pilot"' \
  -c 'model_reasoning_effort="high"' \
  -c 'shell_environment_policy.set.PATH="/home/benchmark/.local/bin:/opt/codex/package/vendor/aarch64-unknown-linux-musl/bin:/opt/nvim-linux-arm64/bin:/usr/local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"' \
  -- "$prompt"
```

The Medium arm replaces only that effort argument with `-c 'model_reasoning_effort="medium"'`; do not run the inner command directly on the host.

## Offline results and remaining limits

- All eight matched preparations and four native configuration comparisons passed offline; the separate host authorization guard refused launch. The pinned network-disabled sandbox canary passed in native sandbox and app-server modes for both read-only and workspace profiles. No real credential was mounted or inspected.
- The retained A–D offline replay, native Codex and Claude hook smoke checks, and strict toolchain smoke (50 checks) passed. The Codex smoke did not bypass hook trust; the Claude smoke did not expose Grep. These are harness checks, not new results on retrieval behavior.
- Six synthetic controls passed with the pinned profiler: reported, missing and zero reasoning counts; conflicting usage; missing response ID; and local effort mismatch. Successful controls also checked response deduplication and the native compaction count.
- The seven-module unit run passed: 242 tests, three optional skips. Initial attempts lacked the Smart Read import path and then inherited a Codex thread marker that masked a Claude fixture. The final run used `env -u CODEX_THREAD_ID -u CODEX_SANDBOX PYTHONPATH=ai/smart-read`; no source workaround was made. Pytest-only Smart Read tests were not run because pytest is absent from the pinned Python environment.
- No subscription inference, provider cache or effective-effort test, live latency measurement, provider metrics, engineering outcome, or credential freshness check was attempted. An approved run must still validate the subscription login and must stop on any mismatch or missing evidence.

Only research files are changed: this protocol, manifest, projected offline evidence, stage checksums and two patches against archived benchmark-only files. The private stage holds the frozen inputs and launchers, not authentication data. The adopted toolchain is untouched.
