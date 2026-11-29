# Strict retrieval M3: range calibration passed

**Single strict range calibration: PASS.** Stock subscription-authenticated
Codex accepted the typed range call, the backend issued one valid receipt,
and the independent correctness and completion gates passed. The broader
M3 matched gate remains incomplete: its first session failed, and the
subsequent calibration was authorized for one strict session only. No
matched pair or efficiency comparison was completed. M4 did not start.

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

Use `--max-sessions 10` only for a separately approved matched batch.
Each mode stops at the first failed gate and retains only aggregate
measurements and safe error categories. Temporary containers and network
are removed; the original login volume is not modified. No production
deployment, matched benchmark, API-key request or editing trial occurred.
The runner stopped after the single newly authorized calibration, with
no retries.
