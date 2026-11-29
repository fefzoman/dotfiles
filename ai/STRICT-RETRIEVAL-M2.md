# Strict retrieval M2: supported read-only contracts

**M2 PASS for the pinned, synthetic Python benchmark contracts.** The
launcher fixes the task, fixture revision and allowed arguments before
Codex starts. The backend and host acceptance gate then check different
things: the backend enforces the declared route and scope; the host still
requires the right answer and the matching private execution record.

```sh
python3 -B ai/hooks/strict_m2.py
```

This mode reuses the [M0 isolation boundary](STRICT-RETRIEVAL-M0.md),
[M1 transport](STRICT-RETRIEVAL-M1.md), and the [existing benchmark's
fixture generator and expected answers](hooks/benchmark.py). It does not
change historical trials, settings or results. The only fixture is generated
inside the backend container. Its tools are the benchmark image's ripgrep
13.0.0, ast-grep 0.51.3, Smart Read 0.2.0.dev0, Neovim 0.12.6 and BasedPyright
1.40.2. The launcher checks the baked Smart Read and LSP script hashes
against the checkout before serving a contract.

| Contract | Required route | Independent check |
|---|---|---|
| Named range | Bounded reader | Exact two source lines yield `base: 2` |
| Identifier, including a known absence | Literal ripgrep | Exact definition location, or explicit empty result for the negative contract |
| Behavior discovery | Smart Read lexical | Scoped range includes the worker definition; a bounded follow-up confirms its name |
| Outline | Smart Read outline | Exact fixture symbol and span |
| Structural search, original and harder | ast-grep | Exact matched call location and bounded surrounding `try` context |
| Alias resolution, original and harder | Local Python LSP definition | Exact definition location and a bounded confirming read |
| Local references | Local Python LSP references | The import binding in `queueing.py` refers to the expected local use |

The 14 native cases include ten normal contracts, one dependency-failure
case and three revision invalidation cases. Every contract rejected an
extra backend flag and an unlisted index operation. Native file RPCs,
shell, ripgrep, Python and Git could not access the task fixture directly;
write probes could not modify the fixture or contract. Separate M0/M1
regressions cover raw HTTP, network, inherited descriptors, malformed
requests, timeouts and adapter death.

The range contract permits one follow-up range tied to its earlier
evidence handle. Forged handles, larger ranges and a second expansion
are rejected. Repeated identical requests return cached evidence; changed
bytes, symlink and hardlink replacements invalidate old records and prevent
completion. The complete MCP result has a 4,096-byte cap. Results over a
backend or response limit fail explicitly rather than returning a silently
cut success.

The only fallback is a literal ripgrep search for the known structural
call in the original fixture. It is denied until ast-grep reports a
verified missing executable, and the host requires an ordered failure
record followed by the successful fallback record and the correct answer.
The test rejects a timeout substituted for that failure and reversed
record order. There is no fallback for the harder structural case or for
LSP. The positive contracts never accept an empty result.

## Supported scope and what comes next

These are explicit fixture contracts, not a generic repository service.
They do not accept arbitrary scopes, structural patterns, regexes,
languages, repository configuration or free-form tasks. The harder
structural contract scopes its search to the declared file; it does not
claim to discover the correct scope from an untyped question. The existing
LSP helper found local references but returned no locations when queried
at the worker definition despite known imports. Repository-wide Python
reference completeness, other languages and arbitrary LSP configuration
are unsupported. Editing and tests remain out of scope.

No live model, credentials, active profile or historical experiment was
used. M3 requires explicit authorization for a bounded number of
subscription-authenticated Codex sessions and a verified egress setup that
preserves the isolation boundary. This gate establishes neither live
correctness nor the original efficiency targets.
