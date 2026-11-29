# Strict retrieval M3: matched benchmark interrupted

**Matched M3 acceptance: FAIL.** The single strict range calibration
passed, and the range pair in the later matched batch passed. The matched
batch stopped after **4 of 10 sessions** when Strict failed the external
receipt gate on harder structural ambiguity. M4 did not start.

## Verified boundary before the live attempt

The pilot uses stock Codex 0.172.0, `gpt-6.2-sol` at high effort, the
[scoped Docker profile](STRICT-RETRIEVAL-M0.md) and the existing isolated
Docker ChatGPT login. Neither arm uses API-key authentication. A dedicated
[internal Docker bridge in isolated gateway mode](https://docs.docker.com/engine/network/port-publishing/#gateway-modes)
has no default route and cannot resolve external or host names. Only a
separate, dual-connected relay can open outbound TLS tunnels. The relay
accepts CONNECT for `chatgpt.com:443` and `auth.openai.com:443` only, rejects
non-public target addresses, and does not decrypt TLS. Credential-free
probes verified TLS to both subscription hosts and denied direct egress
and CONNECT to the API and Docker host names. This is a boundary for the
trusted client and its sandboxed actions, not a general anti-domain-fronting
guarantee for arbitrary code running outside the native sandbox.

Both native sandbox profiles denied relay access from commands and denied
direct and proc-root reads of synthetic credential files. The live arm
copies the read-only login volume into its fresh, tool-denied profile.
Only the trusted launcher runs the CLI and receives the private receipt
stream. Strict shares only the backend's network namespace; MCP is bound
to loopback, and the fixture remains in the backend filesystem. No host
profile, credentials, seccomp settings or approvals were widened.

The five intended pairs were range, harder structural, behavior,
identifier and harder alias. A seeded order alternated which arm ran
first across pairs. With one repetition per task, within-task order
effects would remain unresolved. Both arms use the same fixture generator,
model, effort and native workspace permissions, with apps, web search
and agents disabled. The C navigation skill sits in the ordinary user
skill directory instead of the tool-denied credential directory. The
strict arm adds exact typed call instructions and disables direct shell
and programmatic tools; those are treatment differences, and their prompt
and schema costs are not subtracted from the measured totals.

The pilot's search scopes cover the fixture's Python files instead of
disclosing the answer filename as an input. One initial preflight stopped
when Smart Read ranked the private contract file; the adapter rejected
that response without disclosure. The contract was moved outside the
repository, and the lexical route now passes a Python scope to Smart Read
and rechecks every returned path. The pinned structural pattern matched
the intended `try` body rather than the fixture's handler, else and nested
decoys. In the revised preflight every strict task produced its required
receipt and failed the direct native read/write probes. An oversized
behavior result did not emit a receipt or unlock a follow-up range read.

## Initial live attempt: FAIL

The initial credential-free preflight passed for the C control and all
five strict pilot contracts. The first live session reached the
subscription provider, but Codex rejected its only retrieval call.
There was no successful backend receipt and the answer was incorrect.
The external gate rejected completion and the runner stopped after one of
the ten sessions originally authorized.

| Strict range session | Observed |
|---|---:|
| Native exit | 0 |
| Elapsed CLI time | 10,378.48 ms |
| Input tokens, total / cached / uncached | 32,082 / 29,056 / 3,026 |
| Output tokens | 120 |
| Completed tool calls / rejected calls | 1 / 1 |
| Accepted operations / successful backend receipts | 0 / 0 |
| Fixture unchanged | Yes |
| Answer correct / receipt gate passed | No / No |
| Completed model responses | Unavailable |

There was no observed successful bypass, no indexing, and no accepted
completion. Zero accepted operations does not demonstrate sufficient
live coverage or 100% compliant live retrieval. This single failed
session cannot be compared to C or the historical A baseline.

The pinned approval path explains a concrete catalog defect. The tool
catalog used in the trial omitted the read-only annotation. In Codex
0.172.0, [custom MCP tools default to Auto approval](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/config/src/mcp_types.rs#L27-L35),
[unannotated tools are treated as approval-requiring](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/mcp_tool_call.rs#L2893-L2918),
and [headless execution defaults to never asking](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/exec/src/lib.rs#L640-L645).
The consequent [native denial](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/mcp_tool_call.rs#L1923-L1929)
fits the observed failure before any successful receipt. The first run did
not retain a per-call error category, so it cannot independently confirm
that this was the exact rejection rather than an additional cause.

The catalog now truthfully declares the retrieval operations read-only.
The native no-inference inventory asserts that metadata, without changing
approval mode. The runner also records bounded rejection categories. The
fresh image could not load the profiler's `o200k_base` encoding without
network access; that failure was reproduced offline. The runner can now
stream an existing, checksum-verified encoding cache into the disposable
profile, without granting encoding-host egress or committing the asset.
Both corrections passed the credential-free preflight before the
calibration below.

## Single strict range calibration: PASS

On 2026-11-29, the existing runner selected only the strict `range` task.
Its credential-free preflight verified the pinned encoding checksum, loaded
the encoding offline, and asserted that every advertised retrieval tool in
all five pilot catalogs had `readOnlyHint: true`. The egress, credential,
direct-access and completion-rejection probes passed. No configuration
changed for the calibration.

The live runner recorded one completed `read_range` call for
`worker.py` lines 1–2. Codex's native event matched the private receipt's
operation and argument fingerprint. The gate validated the contract,
fixture revision, fixed `reader` route, success status and response size.
The independent answer oracle accepted `base: 2`, and the final backend
snapshot matched the starting revision. The completion gate still
rejected the same answer when given no receipt or a forged contract ID.
There was no successful unauthorized retrieval or indexing observed.

| Strict range calibration | Observed |
|---|---:|
| Native exit | 0 |
| Elapsed CLI time | 8,534.93 ms |
| Input tokens, total / cached / uncached | 32,207 / 30,336 / 1,871 |
| Output tokens | 86 |
| Completed model responses (local profiler) | 3 |
| Completed native tool calls / rejected calls | 1 / 0 |
| Accepted backend operations / backend invocations / valid receipts | 1 / 1 / 1 |
| Returned evidence, serialized native MCP content | 377 bytes |
| Full MCP response recorded in the receipt | 447 bytes |
| Native event and receipt agree / fixture unchanged | Yes / Yes |
| Independent answer correct / external completion accepted | Yes / Yes |

The corrected catalog demonstrated a working native retrieval path for
this task. It does not recover the exact rejection reason for the initial
attempt or establish comparative token or tool-call savings.

## Matched benchmark: stopped at the structural gate

On 2026-11-29 the frozen implementations at `04059b4` passed the
credential-free preflight and started the matched batch. The runner used
Codex 0.172.0, `gpt-6.2-sol` at high effort, and seed `20261129`.
The scheduled pair order was range (Strict first), harder structural
(C first), behavior (Strict first), identifier (C first), and harder
alias (Strict first). The last three pairs never started. No trial was
retried, replaced or repaired mid-batch. The initial failure and the
calibration above are excluded from every comparison below.

### Per-session results

| Order | Task / arm | Input total / cached / uncached | Output | Model responses | Native calls | Evidence bytes | CLI ms | Correct / unchanged / accepted |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | Range / Strict | 32,218 / 30,336 / 1,882 | 98 | 3 | 1 | 377 | 9,189.49 | Yes / Yes / Yes |
| 2 | Range / C | 24,616 / 16,640 / 7,976 | 67 | 2 | 1 | 40 | 8,548.85 | Yes / Yes / Yes |
| 3 | Harder structural / C | 37,535 / 29,056 / 8,479 | 210 | 3 | 3 | 1,140 | 11,002.83 | Yes / Yes / Yes |
| 4 | Harder structural / Strict | 55,163 / 50,816 / 4,347 | 190 | 5 | 3 | 1,015 | 12,065.99 | Yes / Yes / **No** |

All four native processes exited zero. The Strict range session called
`read_range` once, invoked the fixed reader once, and passed with one valid
session-bound receipt and no rejections. The Strict structural session
made three native calls and three backend invocations. Two successful
native events matched `ok` backend record fingerprints, but the external
gate validated only the first operation before rejecting the ledger. That
first operation covered the required `find_structure` route through
ast-grep. The native trace recorded one rejection in the
`out_of_contract` category. The frozen reader returns that status when a
requested range cannot be read in full; that is consistent with a rejected
follow-up, but the sanitized result does not preserve its exact arguments.
Neither the correct answer nor the unchanged fixture overrode the
receipt gate.

There was no observed successful unauthorized retrieval, source
modification, indexing or silent fallback in the Strict sessions. The
structural rejection is not counted as successful compliance. The C arm
does not use typed receipts; its per-call rejection counts, unauthorized
attempt counts and backend invocation counts are not available from the
frozen summary. No indexing or fixture change was recorded in C.

### C-to-Strict differences

Only the range pair passed both arms' gates. The other columns show
observed consumption, including the failed trial, not accepted efficiency
results. Percentages are relative to C.

| Metric | Range: accepted pair | Harder structural: attempted pair | Both attempted pairs: cost only |
|---|---:|---:|---:|
| Total input | +30.9% | +47.0% | 62,151 → 87,381 (+40.6%) |
| Cached input | +82.3% | +74.9% | 45,696 → 81,152 (+77.6%) |
| Uncached input | −76.4% | −48.7% | 16,455 → 6,229 (−62.1%) |
| Output tokens | +46.3% | −9.5% | 277 → 288 (+4.0%) |
| Model responses | +50.0% | +66.7% | 5 → 8 (+60.0%) |
| Native calls | No change | No change | 4 → 4 |
| Returned evidence bytes | +842.5% | −11.0% | 1,180 → 1,392 (+18.0%) |
| CLI time | +7.5% | +9.7% | 19,551.68 → 21,255.48 ms (+8.7%) |

These are the provider's observed input totals; no prompt, tool-schema,
transport or contract overhead was subtracted. The provider cache was not
controlled. The evidence-byte counter records shell retrieval text for C
and serialized successful MCP content for Strict, so it describes the
actual returned formats, not equivalent pure source bytes. CLI time
includes native setup and tool execution, but not separate container
provisioning.

The accepted range pair showed **more total input and no tool-call
savings**. No aggregate across five successful pairs is available. With
one repeat per attempted task and an early stop, the results are
preliminary. The original **20% total-input and 15% tool-call reduction
targets against A** remain unverified; historical A is not a matched
control for this batch. Do not deploy the strict profile from these
results.

The [credential-free failure analysis and contract-specialization comparison](STRICT-RETRIEVAL-M3-ANALYSIS.md)
tests a smaller interface without changing this experiment or its **FAIL** decision.
The [limited contract-bound structural validation](STRICT-RETRIEVAL-M3-BOUND.md)
reports a separate two-session pair, not a rerun or M3 acceptance.

## Reproduction

```sh
python3 -B ai/hooks/strict_m3.py --encoding-cache "$ENCODING_CACHE_FILE"
```

`ENCODING_CACHE_FILE` is the existing tiktoken 0.14.0
`o200k_base` cache entry, named `fb374d419588a4632f3f557e76b4b70aebbca790`.
The runner verifies its pinned SHA-256 before any network setup. The
command above does not mount credentials or run inference.

The calibration used the command below. It is recorded for reproducibility,
not authorization for another session:

```sh
python3 -B ai/hooks/strict_m3.py --live --max-sessions 1 \
  --auth-volume "$BENCHMARK_AUTH_VOLUME" --encoding-cache "$ENCODING_CACHE_FILE" \
  --results "$NEW_PRIVATE_RESULTS_FILE"
```

The matched attempt used the same command with `--max-sessions 10` and a
separate, new private results file. Neither invocation authorizes more
sessions. Both modes stop at the first failed gate and retain only
aggregate measurements and safe error categories. Temporary containers
and networks were removed; the original login volume was not modified.
No production deployment, API-key request, historical benchmark rerun
or editing trial occurred.
