# Strict retrieval M1: two fixed routes

**M1 PASS for the pinned, credential-free synthetic spike.** The standard
Codex app-server recovered the one authorized line through two independently
checked routes. The client container had no direct access to the fixture,
and the host rejected completion without a matching private receipt from
each route.

```sh
python3 -B ai/hooks/strict_m0_smoke.py --m1
```

The spike reuses the [M0 container boundary](STRICT-RETRIEVAL-M0.md).
The backend alone creates the fixture, including a random, unauthorized
second line. The trusted contract permits only `read_range(canary, 1, 1)`
and `find_text(canary, "synthetic range")`. The first route slices exact
source lines; the second runs pinned ripgrep 13.0.0 in literal, case-sensitive
JSON mode against snapshot bytes on stdin. Neither accepts caller-controlled
flags or executes a shell. Success includes the location and revision;
the full MCP JSON response is capped at 1,024 bytes. The private receipt
records the operation, normalized arguments, route, status, revision and
response size. The host separately checks the exact expected answer.

The native client could not access the fixture through file RPCs, shell,
ripgrep, Python or Git, and could not write the fixture or contract. Direct
HTTP, proc-root, alternate resources and private receipt mutation probes
also failed. Malformed or duplicate JSON keys, invalid types, traversal,
absolute scope, excessive range, extra flags, shell-like literals and
unsupported operations were rejected. The gate rejected either missing
receipt, changed route, stale revision and wrong answer. Killing the
adapter after successful calls made the next native call fail. The
subprocess deadline was exercised with a fixed sleeping test command;
an absent executable exercised dependency failure. Neither emitted a
successful receipt or fell back.

## Measured overhead

Three fresh agent/backend pairs ran ten successful calls per route each.
Times include Docker startup where marked. Native RPC time is the full
host-to-client round trip; backend time excludes MCP serialization. These
are local timings, not model latency or token savings.

| Measurement | Samples | Median ms | Max ms |
|---|---:|---:|---:|
| Backend launch to ready | 3 | 225.049 | 290.294 |
| Agent launch to MCP catalog | 3 | 283.188 | 333.738 |
| Range, native RPC | 30 | 0.697 | 5.072 |
| Range, backend | 30 | 0.035 | 0.120 |
| Search, native RPC | 30 | 1.882 | 11.994 |
| Search, backend | 30 | 1.140 | 6.018 |

This proves the tested routes for a single synthetic contract, not arbitrary
repository searches, provider dispatch, or the efficiency targets. No model
turn, credential access, historical benchmark rerun or deployment occurred.
