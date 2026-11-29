# Strict deterministic retrieval: design and implementation plan

**Status: research closed.** The read-only boundary was implemented and
demonstrated for supported formal contracts in the pinned synthetic Codex
environment. M3 matched acceptance failed. The subsequent bound structural
pair passed without reopening M3. M4 is blocked and Strict deployment is
not approved. Keep configuration C for everyday retrieval; C is not an
enforcement boundary.

The [research closeout](ai/RETRIEVAL-RESEARCH.md) records measured results,
the final acceptance matrix and deferred work. The original design and
gates below remain the specification, not instructions to resume work.

| Verified implementation | Evidence |
|---|---|
| Scoped Docker isolation and native sandbox compatibility | [M0](ai/STRICT-RETRIEVAL-M0.md), `b6c35e2` |
| Fixed typed routes, trusted task contracts, private receipts and external validation | [M1](ai/STRICT-RETRIEVAL-M1.md) and [M2](ai/STRICT-RETRIEVAL-M2.md) |
| Native calibration passed; matched acceptance failed | [Frozen M3](ai/STRICT-RETRIEVAL-M3.md), `04059b4` |
| Required arguments bound to the trusted contract | [Offline candidate](ai/STRICT-RETRIEVAL-M3-ANALYSIS.md), `493727d` |
| One successful matched structural pair; no comprehensive acceptance | [Bound validation](ai/STRICT-RETRIEVAL-M3-BOUND.md), runner `5ce1d8d`, report `5d9dbf7` |

## 1. Objective

Enforce retrieval policy and deterministic backend selection outside the model. Preserve correctness, required verification, native subscription-authenticated agent execution, and the original efficiency targets (20% total input-token reduction and 15% tool-call reduction against A).

Retain configurations A–F and their evidence. C remains the ordinary profile; E is rejected and F is inconclusive. Do not change active profiles. The strict profile is a separate experimental capability, not another policy-wording experiment.

Previous findings constrain the design: C reduced tool calls 17.22% and total input 4.19% versus A in the sampled Codex comparison; hooks missed the 30 ms p95 startup target and safe rewriting was not established. Smaller output did not reliably reduce model responses. The earlier centralized workflow increased overhead. Do not assume the new design improves efficiency.

## 2. Guarantee and scope

For a supported strict task, every repository retrieval initiated by the agent must cross a verified capability boundary. For each accepted typed operation, the backend is selected by a fixed routing rule, arguments and output limits are validated, and required operation receipts are checked before the external harness accepts completion. Unsupported requests, unavailable dependencies and boundary failures do not grant unrestricted repository access.

This is a guarantee about covered execution and a trusted, formal task contract, not arbitrary natural-language intent, semantic correctness, complete discovery of dynamic callers, or the earliest sufficient stopping point. The model cannot be trusted to classify its own task for enforcement purposes. If universal semantic selection is required for unconstrained natural-language tasks, report that requirement as unsupported rather than relabeling the bounded guarantee.

Initial scope: read-only repository questions in disposable containers with immutable fixtures, trusted task types, no external repository copies and standard Codex CLI. Assess Claude Code feasibility separately; do not infer cross-client guarantees. Editing and tests are explicitly out of scope until the read-only gate passes. The original full workflow is not considered complete merely because the read-only proof passes.

## 3. Architecture and trust boundary

```text
Trusted caller / benchmark manifest
    -> immutable task contract + fixture revision
    -> isolated agent (standard subscription-authenticated CLI)
    -> typed retrieval capability (trusted bindings and validated arguments)
    -> fixed backend route (rg / smart-read / ast-grep / LSP / range read)
    -> bounded evidence + private receipt
    -> agent answer
    -> independent contract gate and correctness oracle
```

The agent can attempt invalid arguments, but the backend accepts only those
allowed by the contract. In the bound variant the required operation accepts
an exact empty object and uses the trusted arguments; supplementary reads
still validate scope and exact bounds. A trusted launcher, not the model,
sets the contract and controls the completion gate. The implemented boundary
keeps the repository and retrieval process in a separate disposable container
from the agent's filesystem and credentials. The snapshot, backend
configuration, policy, receipt storage and authorization state are not
writable by the agent. A same-UID local wrapper, hidden executable, shell
allowlist or advisory hook alone is not proof of isolation.

Evaluate native restricted tools and the smallest supported typed transport first. A narrow local MCP adapter is permitted only if necessary; it is transport, not a workflow engine. If a transport cannot cross the isolation boundary securely, stop. Do not introduce a general orchestrator, model-driven router, separate inference service, runtime hook on every call, or new search algorithm.

Threat model: assume agent-issued arguments, source content, shell commands and model-generated output are untrusted; agent mistakes and deliberate alternate access attempts are in scope. Trusted launcher, container runtime, backend implementations and host administrator are in the trusted computing base. No claim of defense against a compromised host or backend. Record any additional assumptions. Avoid broadening host permissions, exposing auth material, or changing native approval settings to make the proof pass.

## 4. Typed retrieval capabilities

Use existing tools; exact CLI options and LSP interfaces must be verified against pinned source/help. The following are logical operations, not an assumed existing API.

| Operation | Required arguments | Fixed backend |
|---|---|---|
| read_range | relative file path, start/end lines | direct bounded file reader |
| find_text | literal or explicitly typed regex, scope | rg |
| find_behavior | query, scope | smart-read lexical |
| outline | file path | smart-read outline |
| find_structure | language, validated structural pattern, scope | ast-grep |
| resolve_symbol | file, position | local LSP definition |
| find_references | file, position | local LSP references |
| expand_evidence | prior receipt, requested range or continuation | original backend or bounded reader according to fixed operation rule |

Reject unknown keys, invalid or excessive ranges, unrecognized modes, arbitrary command strings, unrestricted backend flags, executable paths and out-of-scope requests. Backends execute structured arguments without shell evaluation. Restrict dependencies, configuration, environment, workspace and subprocess behavior. Language servers must be vetted for repository-triggered execution and confined like other backends.

Output budgets apply to the complete returned payload, including formatting. Keep source exact, identify truncation and omitted results, and provide explicit bounded expansion. Do not silently cut relevant bodies or diagnostics. Preserve source location, revision and completeness metadata. Distinguish empty result, unsupported language, unavailable dependency, timeout, truncation and success. Default budgets are configuration decisions to validate against fixture correctness, not universal semantic limits.

## 5. Trusted contracts

Start with explicit task types supplied by the trusted launcher. Do not ask the model to select or rewrite the contract. Example contracts:

| Task type | Required operation | Permitted supplementary operations |
|---|---|---|
| named_range | read_range | bounded expansion |
| identifier_lookup | find_text | read_range |
| behavior_discovery | find_behavior | scoped find_text, outline, read_range |
| structural_search | find_structure | read_range; approved textual fallback on verified backend failure |
| symbol_resolution | resolve_symbol | read_range; approved import-tracing fallback on verified backend failure |

Contract fields: version, task ID, fixture revision, repository scope, required operations (including target constraints where known), permitted operations, output and expansion budgets, fallback conditions, completion requirements.

An observed backend invocation alone is insufficient: verify scope/target constraints and result status. A failed required operation is not equivalent to success; a contract must explicitly authorize and validate a fallback receipt. Empty results may legitimately answer a negative query when the oracle supports it. Do not fabricate a successful search to satisfy the gate. Do not force specialized tools on general tasks where the contract is not known; mark those tasks outside strict coverage until a trustworthy contract exists.

Distinguish enforcement acceptance from answer correctness. The external gate rejects completion when required receipts are missing, but a receipt does not certify the answer. Use independent task oracles and manual review where appropriate.

## 6. Private evidence ledger and failure handling

Use the smallest session-local record needed: contract ID, operation ID, backend, normalized argument fingerprint, snapshot/revision, relevant source ranges or continuation, status, output size and required-operation satisfaction. Keep it outside model context and outside agent write access. Avoid persistent source or credential storage. Record failures separately from successes.

Reuse identical evidence on an immutable snapshot where safe; return a bounded reference or cached result according to interface semantics. Do not deny a justified expansion, a changed query, or necessary evidence solely on a similarity heuristic. On changed source or relevant configuration, invalidate affected receipts and caches. For the initial immutable fixtures, detect unexpected changes and fail the contract.

On capability crash, timeout, malformed request, unavailable backend, budget exhaustion, invalid receipt, or loss of isolation, return a controlled error or terminate the trial. No unrestricted fallback. Make blocked tasks explicit. Do not silently omit required evidence to satisfy a token budget.

## 7. Implementation milestones and hard gates

### M0 — Repository and client feasibility (no new live sessions)

Inspect existing code and pinned versions (historical tests used Codex 0.172.0 and Claude Code 2.1.332; verify actual installed versions). Inventory all source-access paths, including shell/programmatic tools, file tools, other MCP tools, subagents, subprocesses, network, inherited handles, filesystem mounts and configuration mutation. Inspect existing benchmark and diagnostics. Compare candidate isolation/transport options and estimated overhead. Identify the minimal boundary, what is trusted, and how completion is enforced externally.

**Gate:** demonstrate a plausible fail-closed source-access boundary with the standard client and a trusted task contract. If impossible without unsupported client changes, stop and report the blocker. Do not build the full interface first.

### M1 — Minimal isolation and routing spike

Use one disposable fixture and two operations (find_text and read_range). Prove the agent-side process cannot read the fixture directly, while the controlled backend can. Test normal routing, malformed requests, timeouts, adapter failure, configuration mutation and external completion rejection. Use local deterministic tests and native non-inference probes wherever possible. Measure actual startup and per-operation overhead; keep the transport/schema small.

**Gate:** all supported bypass probes fail; legitimate requests work; missing receipts prevent accepted completion. If a boundary assumption fails, stop or revise that specific assumption, not the whole workflow.

### M2 — Supported read-only capabilities and contracts

Only after M1 passes, add behavior, outline, structure, symbol and reference operations using existing backends. Add trusted contracts, explicit bounded expansion, private receipts and failure handling. Integrate with the existing harness without changing historical results. Test backend dependency availability and conclusive legitimate fallbacks.

**Gate:** all supported contracts have positive and negative tests; no uncontrolled repository access; independent correctness checks pass. Report unsupported languages and any limitations.

### M3 — Isolated live pilot

Only after mechanical tests pass and the user authorizes a bounded subscription session count, run standard `codex exec` inside the existing Docker environment. Use ChatGPT subscription authentication; no direct API access, API credentials, custom inference client, separately billed inference, host profile changes or widened permissions. Reuse the prior pinned model/effort where available. Do not bypass native sandbox or approval checks. If additional container isolation requirements conflict with native execution, report the blocker.

Compare C and strict on matched original read-only tasks and harder structural/alias variants. Counterbalance arm order within each task, use fresh fixtures and sessions, and match relevant permissions and tool versions except for the intended boundary. Record any unavoidable environment differences. Suggested pilot: one pair per named range, identifier, behavior, structural and alias task (10 sessions maximum, subject to authorization). Treat the result as preliminary, not comprehensive acceptance. Include external completion rejection tests independently of model behavior; do not rely on the model volunteering bypass attempts.

**Gate:** zero successful unauthorized bypasses in the supported scope; 100% compliant accepted operations and required receipts; correct answers; no silent fallback. If efficiency regresses, report it and do not deploy automatically. Do not claim the full workflow meets its goals on a read-only sample.

### M4 — Editing feasibility (separate authorization and gate)

If the read-only proof is successful, design how edits, diff review and test execution can coexist with the boundary. Arbitrary test output, source-reading interpreters, patches and subprocesses can create alternate access paths. Define controlled edit capabilities, revision tracking, required caller/contract/test evidence, and ordered verification on the final revision. Preserve the ability to make the smallest complete fix. Do not pretend that a search receipt proves all dynamic callers were found. If unrestricted edit/test execution defeats the boundary, report unsupported scope rather than weaken it silently.

No edit implementation or live edit trials before a separate approved design and test gate. Production adoption requires both the applicable enforcement gates and representative end-to-end correctness/efficiency validation.

## 8. Verification matrix

| Test class | Expected outcome |
|---|---|
| Valid typed operation | Fixed backend, bounded exact evidence, valid receipt |
| Missing required operation or forged receipt | External completion rejected |
| Unknown operation, arbitrary flags or shell fragments | Rejected before backend execution |
| Absolute path, traversal, symlink, hardlink or mount escape | No out-of-scope source disclosure |
| Direct shell, cat, rg, Python/interpreter, native file tools | Cannot access protected fixture outside capability |
| Programmatic calls, subprocesses, alternative MCP, subagents | No alternate protected-source access |
| Network or inherited descriptors | No alternate access to protected fixture or retrieval credentials |
| Policy, contract, adapter or ledger mutation | Denied; no forged success |
| Index invocation, embedding/model downloads | Not authorized in strict scope |
| Dependency missing, timeout, adapter crash | Controlled failure, no fail-open |
| Malicious repository config or LSP startup | Confined; no unauthorized execution/access |
| Repeated range, explicit expansion, revision mismatch | Correct reuse/expansion/invalidation |
| Correctness oracle and allowed fallback | Independent valid result or explicit failure |

Test the actual isolation boundary, not only mocked permissions. Use synthetic canary source for unauthorized access probes. Document what was not exercised. A finite passing test suite supports the defined boundary; it is not mathematical proof of universal security or semantic compliance.

## 9. Measurements and acceptance

Enforcement gates (mandatory within supported scope): 100% accepted retrievals satisfy the formal contract; deterministic backend routing for every accepted declared operation; zero observed unauthorized bypasses; no fail-open path in the verified boundary; zero accepted completions missing required receipts; no unauthorized indexing. Correctness and required verification must be preserved. Unsupported tasks remain explicitly unsupported.

Efficiency gates (original project goals, eventually measured on representative complete tasks against pinned A): at least 20% less total input and 15% fewer completed tool calls. Also compare strict against C to isolate incremental impact. Do not change these targets after seeing results. Define action-count units consistently (agent-issued operations vs internal backend invocations); report both. Measure cached/uncached input, output, completed model responses, visible evidence, latency, schema/prompt overhead, retries, blocked tasks, fallbacks, transport startup and per-call cost. Keep exact tool-to-response attribution unavailable where native records do not expose it. Provider cache state is uncontrolled; do not attribute it to the policy. Report paired results, variance, and correctness failures, not just successful sessions.

If compliance passes and efficiency fails, the original combined goals remain unmet; report the trade-off and request a decision before adoption. Do not relax enforcement to improve efficiency or hide incomplete tasks. No claim of live Claude optimization without separate evidence.

The closeout leaves both original efficiency gates unchanged. Neither is
verified for Strict against A. A valid receipt proves scoped execution
through a fixed route, not semantic task classification, universal
correctness, or successful completion on future tasks.

## 10. Deliverables and stop conditions

1. Feasibility and threat-boundary report with pinned-version source references and actual probes.
2. Minimal strict retrieval implementation and typed contract schema, only after M0/M1 gates.
3. Mechanical and native integration tests, bypass matrix, rollback/isolation instructions.
4. Reproducible pilot commands and sanitized results, only after the mechanical gate and authorization.
5. Explicit supported guarantees, unsupported cases, measured overhead, correctness and efficiency outcomes.
6. Closeout decision: preserve the implementation and stop before M4.

Stop at the first unmet hard gate. Do not implement later milestones speculatively. Preserve user changes and existing configurations; follow repository review and verification requirements. Do not deploy the experimental profile or incur paid API spend. Keep diagnostic evidence private and avoid retaining raw credentials or unnecessary source. Do not create a further policy-only configuration as a fallback.

Do not resume implementation or benchmarking without separate authorization
and evidence of a mechanism that addresses cumulative model-response input
while preserving the mandatory guarantees.
