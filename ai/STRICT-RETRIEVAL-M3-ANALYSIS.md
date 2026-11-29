# M3 failure analysis and offline contract specialization

M3 is still **FAIL**. The [matched experiment](STRICT-RETRIEVAL-M3.md) stopped on
session four: Strict found the correct function, but the external gate rejected
its retrieval ledger. The accepted range pair also used more total input than
C. This follow-up preserves the frozen benchmark at `04059b4` and does not change
what its live runner selects. No model turns ran.

## What the structural failure establishes

The retained trial records three native MCP calls and three backend invocations.
Two successful native events matched `ok` private records, the validated prefix
was one operation (required `find_structure`, fixed to ast-grep), and the native
rejection class was `out_of_contract`. That combination points to a request
that reached the exact reader, rather than an early rejection that created no
receipt. The rejected arguments and the full event sequence were not retained.

| Frozen predicate | Result in the structural contract |
|---|---|
| Exposed operation and argument shape | Only `find_structure` and `read_range`; the object must have the exact keys and value types. Unknown operations, extra flags and Boolean line numbers are rejected before routing. |
| Required search | The pattern, language and scope must exactly match the trusted contract; there is no structural fallback in the pilot. |
| Follow-up scope | Only a Python path returned by a successful, delivered required result. A known fixture path, guessed path, traversal or decoy is not authorization. There is no standalone expansion operation in this pilot contract. |
| Exact range | Integers with `1 <= start <= end`, at most 20 lines, all present in the file. A short slice returns `out_of_contract` with a failed reader record and no source, not a partial success. |
| Output budget | The full serialized MCP reply must fit 4,096 bytes. The transport gives `output budget exceeded`, suppresses the receipt and does not unlock follow-up scope. Backend output limits also have a distinct budget status. |
| Completion | The external gate checks session, task, revision, canonical argument fingerprint, fixed backend, evidence scope, output bounds and status, then the independent answer. A failed backend record rejects the ledger even when the answer is right. Early denials do not authorize anything or create a success receipt. |

The structural hit begins at line 4 of `launch.py` and spans the try statement.
The call within it is on line 17; the file ends on line 19. Credential-free
probes reproduced all of these cases: lines 1–19 succeed; 1–20 and 20–20 reach
the reader but fail at EOF; 1–21 fails before routing because it is too wide.
A direct read before any delivered match, and a read of `decoy.py` after the
match, both fail. The original prompt specified a maximum width but did not
say that reads must be complete at EOF. This is a confirmed interface
shortcoming, not proof of which range was used live. A past-EOF follow-up is
the strongest explanation consistent with the retained record; a missing
required operation, oversized response, or invalid path alone does not fit
that record as well.

Offline audit mode records each distinct failing contract predicate at most
once, separately from the ledger, using fixed labels such as
`undelivered_path`, `range_bounds` and `range_past_eof`. It does not include
arguments, paths, request IDs, source, or authentication data in these
diagnostics. Transport budget failure remains a separate fixed error. Future
live collection should retain those bounded labels, not raw model requests
or private receipts.

## What the provider measurements can tell us

| Pair | C → Strict total input | Completed responses | Mean input per completed response |
|---|---:|---:|---:|
| Range (both accepted) | 24,616 → 32,218 (+30.9%) | 2 → 3 | 12,308 → 10,739 |
| Structural (Strict rejected) | 37,535 → 55,163 (+47.0%) | 3 → 5 | 12,512 → 11,033 |

These means are session arithmetic, not per-response observations. The
frozen runner retained provider turn totals and the profiler's response
counts, not individual response usage, provider prompt composition, or
tool-to-response associations. Final native tool counts were the same within
each pair (one and three respectively). The extra responses and lower
mean coexist; the records do not establish what triggered any particular
response or how much of its input came from a given tool. Strict consumed
less uncached input in both pairs but more total input. Cache was uncontrolled.

The launcher lets us measure known static pieces separately. C's installed
policy file is 1,000 `o200k_base` tokens; the fixture's repository instruction
file is 10. Those are local file counts, not proof of inclusion or repeated
contribution. Strict does not provision those policy or repository instruction
files in the agent environment. The common task text, Strict contract suffix
and MCP catalog are measurable below. Native base context, provider schema
framing, current history and all other provider composition are unmeasured.
We did not subtract any estimated piece from live usage.

Response formats explain some visible byte overhead, not the live token gap.
In the accepted range pair, C returned 40 bytes of shell text and Strict
returned 377 bytes of serialized MCP content; the full Strict response body
was 447 bytes. The offline Strict replay reproduces those byte counts and
identifies 40 bytes as exact source text. In the failed structural pair,
C returned 1,140 bytes of shell text and Strict returned 1,015 bytes of
successful MCP content; the Structural Strict ledger covered 1,287 response
bytes including the failure. Only the range payload can be decomposed with
a corresponding offline replay. Per-line location metadata, status and
revision, text JSON nested inside MCP content, and the RPC wrapper make up
the difference in that replay. The current evidence format duplicates some
path/line framing. It was not changed here; compaction would require proving
that exact source, source locations, budget enforcement and native handling
remain intact.

## Candidate and safety checks

The candidate binds the required operation's arguments to the existing trusted
contract. The same tool name takes an empty object; supplying even the original
fixed arguments is a shape error. The already-permitted supplementary
`read_range(path,start,end)` still takes exact arguments on delivered paths
only. The shorter instruction names the required tool and makes EOF rejection
explicit. The backend checks the immutable policy and source snapshot, routes
the same canonical operation, and emits the same kind of private receipt.
No query comes from the answer oracle. There is no clamping, automatic
expansion, new router or new backend.

Returning an ancestor or a pre-match window with the first structural result
could save a call in this fixture, where line 3 names the function. It would
authorize source before the existing delivered-result condition and would need
a new explicit contract rule, an audited selection rule for multiple matches,
and a full-payload budget proof. Handles could instead replace path selection
with references to delivered evidence, but would not by themselves prevent EOF
or width errors and would introduce handle lifetime and replay rules. Neither
change is needed to bind fixed predicates; neither was implemented. The
candidate still allows invalid optional ranges to be attempted and rejects them.

Native Codex app-server discovered the same per-task read-only inventory and
accepted the required tool in both modes. The offline gate accepted all five
correct representative sequences in both modes with fixed routes; it rejected
wrong answers, missing receipts, forged identifiers or fingerprints, wrong
routes, stale revisions and oversized records. The real budget rejection did
not authorize subsequent reads until a successful in-budget reply was
delivered. Direct native filesystem, Git, shell, interpreter and raw MCP
checks used the existing isolated synthetic harness. Native checks here do
not exercise a model turn or establish live headless tool selection.

The existing M0 and M1 smoke tests, all 14 M2 cases, the credential-free
frozen M3 preflight and the strict toolchain smoke (50 checks) passed.
The unit suite ran 241 tests with three skips after fixing its import path
and removing inherited agent-identification variables from the test
subprocesses. Codex used its bundled Bubblewrap, as in M0 verification.
No installed profiles were modified.

## Offline measurements

Frozen configuration and candidate ran in the same ARM64 benchmark image and
scoped Docker profile, against fresh synthetic fixtures. Instrumentation
does not alter schemas, responses or gate decisions in frozen mode. Token
counts use the checksum-pinned `o200k_base` cache. Schema tokens count the
serialized MCP tool list (without the RPC wrapper), not the provider's
registered schema rendering.

| Task | Common task text tokens | Contract suffix tokens, frozen → bound | Tool list tokens, frozen → bound | Source / MCP content / RPC body bytes, unchanged | Backend invocations, unchanged | Rejected probes, frozen → bound |
|---|---:|---:|---:|---:|---:|---:|
| Range | 27 | 33 → 7 | 78 → 43 | 40 / 377 / 447 | 1 | 6 → 7 |
| Identifier | 22 | 26 → 7 | 66 → 43 | 14 / 244 / 314 | 1 | 5 → 6 |
| Behavior | 29 | 47 → 28 | 142 → 119 | 22 / 865 / 1,005 | 2 | 11 → 12 |
| Harder structural | 37 | 76 → 28 | 154 → 119 | 286 / 944 / 1,084 | 2 | 15 → 16 |
| Harder alias | 27 | 55 → 28 | 154 → 119 | 22 / 460 / 600 | 2 | 12 → 13 |

The 49 shared negative cases were rejected by both configurations. The five
extra bound probes supplied the formerly valid explicit argument objects; all
were rejected instead of being silently ignored. The oversized-response test
is separate. Source bytes count exact returned text fields, not locator data;
MCP content includes the text wrapper and nested evidence JSON, while RPC body
bytes additionally include the JSON-RPC framing, excluding HTTP headers.
The structural sequence is one required match and one exact contextual read;
it is not a reconstruction of the failed live trial. Across the five local
catalogs and suffixes, those measured components went from 831 to 541 tokens
(−290 tokens, 34.9%). This is not a prediction of total provider input.

| Task | Cold HTTP sequence ms | Backend execution ms within cold sequence | Warm HTTP sequence median ms |
|---|---:|---:|---:|
| Range | 0.61 → 0.69 | 0.02 → 0.02 | 0.41 → 0.46 |
| Identifier | 3.82 → 3.78 | 3.04 → 2.96 | 0.44 → 0.44 |
| Behavior | 48.32 → 48.74 | 46.48 → 47.03 | 0.75 → 0.79 |
| Harder structural | 4.68 → 5.61 | 3.28 → 4.05 | 0.83 → 0.78 |
| Harder alias | 340.34 → 348.59 | 338.55 → 344.90 | 0.81 → 1.34 |

Cold numbers are one uncached sequence per configuration; warm numbers use
15 repeats against cached evidence. Backend execution includes the fixed
retrieval implementation and result parsing, not the outer snapshot or
HTTP checks. There is no demonstrated latency gain; the backend, response
sizes and valid sequence lengths did not change.

```sh
python3 -B ai/hooks/strict_m3_offline.py --encoding-cache "$ENCODING_CACHE_FILE"
```

The runner has no live option. It uses only the pinned encoding cache and
disposable containers, with no authentication volume or network egress.

## Recommendation

Keep M3 failed and stop before M4. The candidate removes one demonstrable
source of overhead and invalid argument combinations, but the harder task
still depends on the model choosing a permitted follow-up range. The
original targets remain **at least 20% less total input and 15% fewer native
tool calls against A**, with 100% supported formal compliance, deterministic
routing, zero successful bypasses and no correctness or verification
regressions. The historical A evidence is not a matched control and the
offline candidate proves neither live efficiency target.

If separately authorized, run at most **two new sessions** on harder structural
ambiguity: the frozen C arm and the bound Strict candidate, starting with
Strict and stopping if any gate fails. First wire native empty-object events
to the existing canonical receipt comparison while still requiring the exact
public shape; retain only bounded rejection predicates and per-response usage
when available, with no raw transcripts. Freeze both arms, run the existing
credential-free preflight, and leave the safeguards, model and reasoning
effort unchanged. The pair would test the candidate at the failed boundary
and provide a fresh incremental comparison, not reopen the ten-session study
or accept M3.
