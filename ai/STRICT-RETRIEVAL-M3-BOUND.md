# Contract-bound structural validation: both trials passed

The limited validation completed **two of two authorized sessions** on
harder structural ambiguity on 2026-11-29. Contract-bound Strict passed
first, so the runner started configuration C. Both answers were correct.
The bound candidate is **promising for compliant structural retrieval**:
it passed the boundary that stopped frozen M3 and used half the native tool
calls of the matched control. It did not reduce total input or elapsed
time against C. **M3 remains failed and M4 remains blocked.**

## What was frozen

The historical M3 implementation remains at `04059b4`, and the candidate
contract, schemas and prompt remain as implemented at `493727d`. The exact
runner-only integration diff is
`git diff 493727d 5ce1d8d -- ai/hooks/strict_m3.py`. It adds the fixed
Strict-before-C schedule, per-response usage projection and bounded diagnostics.
It maps a native `retrieval.find_structure` event to the canonical receipt
fingerprint only when its public arguments are exactly `{}`. Missing
arguments, null, arrays, and nonempty objects are not accepted as aliases.
An exact supplementary read retains its original arguments. The normal
receipt and independent correctness validators were not changed. The bound
trial also rejects any native retrieval error, audit rejection or receipt
mismatch.

Both arms used the same harder structural task and synthetic task files,
stock Codex 0.172.0, `gpt-6.2-sol` at high effort, and the existing pinned
ARM64 image, scoped seccomp, native sandbox and approval settings. The
Strict backend still holds the separate non-task isolation canary.
The existing restricted relay, subscription login, denied credential paths,
immutable source and trusted receipt custody were unchanged. No direct
inference API or separately billed authentication was used.

Before live execution, the credential-free preflight passed the relay and
credential probes, provisioned C on the structural fixture, and verified
the existing and bound catalogs. Native app-server accepted the exact
empty object and its canonical fingerprint matched the actual ast-grep
receipt. Negative probes rejected explicit or malformed arguments and
undelivered paths. The offline specialization tests, M0–M2 checks, strict
toolchain smoke (50 checks), and unit suite (241 run, three skipped) also
passed. A mocked scheduler verified Strict first and no C after a failed
Strict verdict. The live runner repeated the credential-free preflight
against the frozen inputs before mounting the subscription login.

## Matched trial results

| Metric | Bound Strict (first) | C (second) | Strict relative to C |
|---|---:|---:|---:|
| Total input tokens | 43,945 | 37,584 | +16.9% |
| Cached input tokens | 39,680 | 34,432 | +15.2% |
| Uncached input tokens | 4,265 | 3,152 | +35.3% |
| Output tokens | 130 | 162 | −19.8% |
| Completed model responses | 4 | 3 | +33.3% |
| Completed native tool calls | 2 | 4 | −50.0% |
| Returned evidence in native output, bytes | 2,060 | 1,140 | +80.7% |
| Exact source text within Strict evidence, bytes | 522 | Not separately measured | — |
| Full MCP response bodies, bytes | 2,200 | Not applicable | — |
| CLI execution, ms | 12,305.21 | 9,659.00 | +27.4% |

The evidence comparison is between serialized successful MCP content and
C's shell retrieval output, not between equivalent source-only payloads.
The 2,200-byte MCP figure is the sum of the validated RPC response bodies
before HTTP framing. CLI time excludes separate container provisioning.
Input is the provider's observed total with no overhead subtracted; cache
state was not controlled.

| Gate or operation count | Bound Strict | C |
|---|---|---|
| Required fixed backend / public argument shape | ast-grep / exact empty object verified | Not applicable |
| Accepted operations / rejected operations | 2 / 0 | No typed operation audit |
| Backend invocations / valid private receipts | 2 / 2 | Not separately measured / not applicable |
| Native events match canonical receipts | Yes | Not applicable |
| Bounded rejection predicates / categories | None | No typed operation audit |
| Independent answer / source integrity | Correct / unchanged trusted snapshot | Correct / unchanged fixture files |
| External completion | Passed receipt and correctness gates | Passed control checks |
| Successful unauthorized retrieval / indexing | None observed / none | No equivalent typed audit / none observed |

Strict matched the required ast-grep result and one authorized exact read
through the fixed reader. Both native events agreed with session-bound
private receipts; the fixture revision still matched and the oracle accepted
`launch_job`. There was no fallback, scope expansion or retrieval rejection.
In particular, no `range_past_eof`, `range_bounds` or `undelivered_path`
predicate was recorded in the live trial. C has no equivalent typed receipt
or bypass audit. The runner exited zero after C and removed the disposable
containers and relay network. The private result file retains only
sanitized counts, statuses and usage; raw receipts, source and credentials
were not retained as experiment evidence.

### Per-response usage

The existing local profiler reported native `token_usage_record` entries.
Listed in order within each session, these sum to the corresponding
provider totals. They do not establish a tool-to-response association.

| Arm / response | Total input | Cached input | Uncached input | Output |
|---|---:|---:|---:|---:|
| Strict 1 | 10,580 | 9,344 | 1,236 | 51 |
| Strict 2 | 10,775 | 10,368 | 407 | 34 |
| Strict 3 | 10,995 | 10,624 | 371 | 39 |
| Strict 4 | 11,595 | 9,344 | 2,251 | 6 |
| C 1 | 12,254 | 9,856 | 2,398 | 103 |
| C 2 | 12,534 | 12,160 | 374 | 53 |
| C 3 | 12,796 | 12,416 | 380 | 6 |

## Historical context and decision

The frozen Strict structural attempt used 55,163 total input tokens, five
responses and three native calls, including one rejection that blocked
external completion. This new Strict session used 20.3% less total input,
one fewer response and one fewer call, and passed; its serialized MCP
content was larger (1,015 → 2,060 bytes), and its CLI time was slightly
longer (12,065.99 → 12,305.21 ms). That comparison is descriptive:
the frozen attempt failed, the runs were not matched, and the cache and
model choices of exact follow-up range were uncontrolled.

**Recommendation: stop at the authorized pair.** This is one compliant
structural result, not comprehensive M3 acceptance. The matched result still
uses more input than C. Neither the 20% total-input reduction nor the 15%
native tool-call reduction target against A is verified by this experiment;
A was not a matched arm. Preserve deterministic routing, supported formal
contract enforcement, source isolation and correctness gates. No retry,
historical batch rerun, deployment or M4 work was performed.

## Reproduction

Credential-free:

```sh
python3 -B ai/hooks/strict_m3.py --bound-structural \
  --encoding-cache "$ENCODING_CACHE_FILE"
```

The live invocation below documents the run, not authorization to repeat it:

```sh
python3 -B ai/hooks/strict_m3.py --bound-structural --live --max-sessions 2 \
  --auth-volume "$BENCHMARK_AUTH_VOLUME" --encoding-cache "$ENCODING_CACHE_FILE" \
  --results "$NEW_PRIVATE_RESULTS_FILE"
```

See the [frozen M3 report](STRICT-RETRIEVAL-M3.md) and
[offline failure analysis](STRICT-RETRIEVAL-M3-ANALYSIS.md) for the earlier evidence.
The [research closeout](RETRIEVAL-RESEARCH.md#final-acceptance-matrix) records
the final requirement status without changing this pair's result.
