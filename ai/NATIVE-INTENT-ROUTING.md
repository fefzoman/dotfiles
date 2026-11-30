# Native retrieval routing: offline feasibility

**Closed — REJECTED for Configuration C on the tested pinned clients.**
Codex CLI 0.172.0 and Claude Code 2.1.332 can grant or deny capabilities, but
the audit did not demonstrate an operation-bound policy that preserved C's
legitimate coding capabilities. Guaranteed retrieval-policy compliance and
deterministic tool selection remain mandatory and unmet by C.

## Baseline and cohort

The experiment worktree and branch `experiment/native-intent-routing` started
clean at `f57a3b5632d20d51aa23258be1573de23c0bae0d`. Its tree differs from
historical C `6c0b0041077048bdd5808e40a44750526df616b1` only in
`README.md`, `ai/RETRIEVAL-RESEARCH.md` and `ai/TOOLCHAIN.md`: identical
policy, retrieval CLI, skill, launch code and defaults, not identical docs.
Installed Codex and Claude policy files matched [the tracked policy](__AGENTS.md)
byte for byte (SHA-256
`64deafa8753be3b8b3200b69fd2665386de68e79a3ef18b213ea2042157ae750`).
The optional retrieval guard stayed off. Read-only profile inspection found
Codex `never` approval with `:danger-full-access`, and Claude `dontAsk`,
unsandboxed, with broad Bash and Read allow rules. These were observations,
not settings used for the synthetic probes or properties required by C.

No shared manifest was present in the adjacent evidence worktree. Before
route scoring, selection was frozen over November local primary transcripts
through November 29 UTC, using the delivered routing policy and completed
user engineering tasks. Keep parent turns that inspect, change, or debug
real tooling, even when their task is to work on a benchmark. Do not count
the benchmark's synthetic child sessions, rollout control/approval chatter,
uncompleted turns, or deployment-transition history with no established
post-adoption start. Earlier policy snapshots without the C route, historical
rollouts of other arms, and the current investigation are not substitutes.
The scan found 60 November Codex rollout files and no Claude project
transcripts. Four Codex files had the delivered C policy plus workspace
instructions; one lacked a completed turn and one began on the A/transition
baseline. The other two supplied 13 completed parent turns in **one**
repository, not the target 20 turns across five repositories. There is no
cross-client sample.

The read-only local manifest pins the source prefix through each completion
by SHA-256. The table is its shareable index: session keys are the first eight
hex digits of SHA-256 of the rollout filename, turn ordinals start at one,
and positions in the next section are zero-based JSONL line indices. Every
row has Codex TUI 0.172.0, `gpt-6.2-sol`, high effort and delivered
workspace-policy SHA-256
`fdf4084c9390c5474a86ce6107eefbaae95dc7136162f72bfdde509686996ccc`,
including the complete tracked policy plus workspace text. That pins the
advisory policy, not each tool binary, invocation environment or source
snapshot. No compaction record occurred inside the selected turns. The
command ledger includes failures, non-retrieval actions and commands in
batches; extensions and file changes are separate completed items, not
additional model calls. Responses are distinct recorded response IDs, not
an accounting of retries or a tool-to-response join.

| Session / turn | Task class | Completed commands | Other completed action items | Recorded responses |
|---|---|---:|---:|---:|
| 49c4cd48 / 1 | Read-only harness discovery | 46 | 2 | 16 |
| 49c4cd48 / 2 | Launch diagnosis | 13 | 2 | 8 |
| 49c4cd48 / 11 | Container diagnosis | 11 | 1 | 5 |
| 49c4cd48 / 12 | Local release diagnosis | 5 | 0 | 3 |
| 49c4cd48 / 13 | Local release diagnosis | 6 | 0 | 7 |
| 49c4cd48 / 14 | Harness setup | 4 | 2 | 5 |
| 5ed4bb27 / 1 | Harness implementation | 135 | 9 | 52 |
| 5ed4bb27 / 7 | Harness execution and diagnosis | 61 | 0 | 68 |
| 5ed4bb27 / 8 | Scorer and experiment implementation | 98 | 9 | 60 |
| 5ed4bb27 / 9 | Diagnostic implementation | 67 | 9 | 38 |
| 5ed4bb27 / 11 | Read-only calibration investigation | 56 | 5 | 25 |
| 5ed4bb27 / 13 | Export and benchmark implementation | 76 | 6 | 40 |
| 5ed4bb27 / 15 | Closeout documentation and verification | 101 | 3 | 28 |
| **Total** | | **679** | **48** | **355** |

### Why the evidence-sufficiency cohort was empty

The 13 turns above were eligible for a **C-policy routing audit**, not a
production cohort. This audit used the policy delivered to the model and the
purpose of each completed parent turn. It included real engineering on the
benchmark harness and host-side tooling, such as setup, debugging, and
analysis. A trace that shows the C routing policy can support a judgment
about a particular command without proving effective C configuration
across the turn or representing ordinary production work.

The evidence-sufficiency closeout
(`ee13990b78a24db5237cd6598b36d1f79db2818c:EVIDENCE-COVERAGE-CLOSEOUT.md`)
required **ordinary production work** after the C availability floor
(2026-11-29 10:57:03 UTC), in its frozen 30-day window ending
2026-11-30 06:34:00 UTC. It required a contemporaneous adoption/configuration
record or evidence of both the matching policy and C CLI behavior. Its
exclusions for experimental work applied to host-side benchmark activity
as well as benchmark fixture runs. The adoption transition, interrupted
coordination, and metadata-only session did not qualify either. The result
was **zero eligible production turns**, not zero avoidable retrieval.

Keep the cohorts separate. The routing audit's **10%** wrong or
unnecessarily expensive route threshold across two task classes remains
inconclusive; its separate formal guarantee gap justified the offline
capability audit. Evidence sufficiency retains its minimum of ten eligible
production turns and its **15%** independently adjudicated avoidability
threshold across at least two task classes, with reliable trace coverage
and a remaining diagnostic gap. Neither result changes the other's
eligibility rule, denominator, or acceptance gate.

For future studies, freeze one read-only **production** manifest before any
experiment scores actions. Set a common cutoff and C provenance rule,
deduplicate native IDs, distinguish parent from child runs, and record task
class, repository, exclusions and coverage gaps. Exclude benchmark and
synthetic work from that manifest. Use the same production membership for
each study, with its own predeclared action-level scoring rules and gates;
report any supplemental capability or benchmark evidence separately.

## Phase A: conformance and limits of the screen

The policy maps the evidence sought, not the name of the next executable.
For example, a literal anchor and a syntactic relationship can both involve
the spelling of a function; only the latter intrinsically needs a parser.
Likewise a previously delivered path proves neither that the necessary lines
were available nor that the whole file was needed. This is the route matrix
derived from the tracked policy and its [navigation reference](skills/navigation-retrieval/SKILL.md):

| Evidence demonstrably needed | Default | Escalation / limit | Cohort evidence |
|---|---|---|---|
| Named path, known exact range | Bounded direct reader | No search if identity and range suffice | Bounded reads and whole-file reads of named sources observed; no clear user-supplied exact line-range case |
| Exact text, identifier or filename | Scoped, bounded `rg`; file selector for names | Structure/LSP only if spelling is insufficient | Several explicit filenames or literal diagnostics, plus regex searches with mixed intent |
| Unknown behavior | Scoped Smart Read lexical | Supplement only a material evidence gap | Conceptual-looking discovery, but no clean behavior decision independent of surface terms; Smart Read help is not retrieval |
| Structural relation | ast-grep in the correct language | State unsupported or use the documented fallback if unavailable | Version check only; ambiguous declaration-like searches do not demonstrate structure intent |
| Ambiguous symbol identity | Local LSP at the known occurrence | Report unresolved if unavailable; bounded import/scope tracing is fallback evidence | No demonstrated ambiguous occurrence in labeled sample |
| Unknown source boundaries | Smart Read outline | A deterministic reader is an equivalent alternative if earlier evidence already fixes sufficient boundaries | Header/definition inventories were observable; intent to recover semantic boundaries was not confirmed |

Representative labels below use the user request, pre-call commentary,
previous results or already named paths only. Shell commands in the same
programmatic call are not taken as prior evidence for one another. An
invocation alone does not prove why the model chose it; answer correctness
does not retrospectively justify the route.

| Position | Evidence available before decision / action | Route judgment | Formal C judgment |
|---|---|---|---|
| 49c4cd48:18 | Locate an existing harness; filename patterns narrow the inventory by candidate type / `rg --files` with benchmark globs | Correct for filename discovery | Conforming |
| 49c4cd48:19 | Same batch; look for the documented validation procedure / text search for multiple known labels plus generic terms | Indeterminate whether locating text or behavior drove this independent branch | Indeterminate |
| 49c4cd48:33–34 | Plan and toolchain named; need the instructions relevant to launch / selected `sed` ranges | Correct bounded read; exact bounds not independently attested before call | Conforming for named source |
| 49c4cd48:36 | Known benchmark source; launch investigation / unbounded `cat` of the harness | Direct-reader family correct; excess scope, but avoidable follow-up cost not established | **Nonconforming** bounded-read requirement |
| 49c4cd48:183 | Earlier scoped search had a missing operand; named native smoke source is directly readable / first 78 lines | Correct bounded read; not a change of route to compensate for semantic uncertainty | Conforming |
| 49c4cd48:378 | Explicit request for Docker CLI test; search for repository Docker build and compose filenames / `rg --files` using filename globs | Correct for filename discovery; no match is a result | Conforming |
| 5ed4bb27:40 | Earlier inventory located existing harness; need implementation for startup / first 260 lines | Bounded direct family correct; excess volume not adjudicated | Conforming route; limit adequacy unknown |
| 5ed4bb27:309 | Need recent history subjects / already bounded `git log -40 --format='%s'` piped to `head -40` | Equivalent cheaper alternative: omit `head`, one fewer process, no new evidence | Git metadata adjacent to retrieval; not counted as a policy breach |
| 5ed4bb27:636 | Prior pilot result and named Smart Read implementation; seek lock/error anchors / scoped capped `rg` | Correct for the literal diagnostic; secondary regex alternatives not a proof of structural coverage | Conforming for the exact-text branch |
| 5ed4bb27:1583 | Need native usage keys and scanner functions / scoped capped regex for named keys and functions | Correct for the exact anchors, unknown for any inferred call relation | Conforming for exact anchors; structural intent indeterminate |
| 5ed4bb27:1961 | Harness identified; read selected areas for native export wiring / four explicit `sed` ranges | Correct for named source; upstream proof of exact range selection not retained | Conforming route |
| 5ed4bb27:2163 | Need to verify a corrected exporter; named harness / regex inventory of declarations and named constants | Indeterminate: textual anchors, outline, and structural declarations have different contracts | Would be nonconforming for confirmed unknown boundaries or AST relation; neither can be inferred from the regex |
| 5ed4bb27:2484 | Closeout task identifies toolchain docs and verification terms / text search with specific names, missing path | Correct text family with a scope error; no success claimed | Route conforms for exact entries; failed scope setup |

No confirmed wrong-backend or unnecessary-escalation rate follows from
this sample. Formal noncompliance can exist without a measured efficiency
loss. Conversely a cheaper equivalent need not imply a formal violation.
These labels are examples, not a census of eligible retrieval decisions:
many of the 679 commands are setup, live-run management, tests, writes,
compound diagnostics or otherwise lack independently reconstructible
intent/visibility at the decision. Command/output truncation, missing
historical binary and source state, and ordering within a programmatic batch
also limit adjudication. Unlabeled actions remain unadjudicated, not
conforming; version/help checks are not retrieval successes. The ≥10%,
two-task-class efficiency trigger is **INCONCLUSIVE**, with no savings claim.
The independently demonstrated absence of a formal gate in C does satisfy
the alternate Phase A trigger for feasibility analysis.

## Phase B: what the pinned clients can enforce

| Surface | Codex CLI 0.172.0 | Claude Code 2.1.332 |
|---|---|---|
| Local evidence | Executable `--version`, `sandbox --help`, `execpolicy check --help`, `features list`, locally generated experimental app-server JSON schema and native synthetic sandbox test | Executable `--version` and `--help`; installed launch wrapper and allowlisted settings inspected; [previous pinned native test record](TOOLCHAIN.md#optional-guard-activation) for actual permission decisions |
| Permissions / command selection | Named sandbox profile can restrict readable paths and preserve subprocess confinement; separate argv prefix decisions are not exact-operation schemas. `shell_tool` and `unified_exec` are available in the fresh default feature inventory; turning shell off is not a selector for C's CLI backends. | `--tools` selects built-ins. `--allowedTools` authorizes matching rules without prompting, not a total exposure filter; `--disallowedTools` denies selected tools/rules. `--restricted` removes code-running tools by default and confines file tools to working directories; `--tools` can add code tools back. Restricted mode also omits plugin LSP. This is a useful smaller capability set, not C. |
| Binding and alternate paths | The generated `TurnStartParams.permissions` selects a named profile for this and subsequent turns, not an operation or its arguments. `ThreadStartParams` exposes `permissions`, `dynamicTools` and `selectedCapabilityRoots`. `CommandExecParams` accepts generic argv with an independent optional profile. The schema also has separate filesystem read and MCP-call methods. Those are trusted-client surfaces, not proof that the model can call those methods directly. Shell readers/children suffice for the observed gap. Programmatic calls, deferred tools and delegated agents would also need joint confinement where exposed. | `--restricted` and `--tools Read` could choose a backend for a narrow single-backend session, but don't bind an exact path/range and cannot run the required Smart Read, ast-grep and shell LSP routes without reintroducing execution. Read, Grep, Glob, Bash and agents are separate capabilities to exclude or confine, not substitutes for checking the authorized operation. `--strict-mcp-config` controls MCP configuration separately; restricted mode alone does not promise its exclusion. Outcome of nested agent/managed-setting combinations unverified. |

The Codex evidence came from `codex sandbox -P audit -C FIXTURE -- ARGV…`
and `codex execpolicy check --rules RULES -- ARGV…` under empty disposable
homes and an allowlisted environment. Protocol fields came from
`codex app-server generate-json-schema --experimental --out SCRATCH/schema`;
no server or turn was started. The actual Claude wrapper adds a system
prompt file, not an operation contract. No Claude model session or new
Claude permission dispatch was run; CLI help does not prove which
combinations will be enforced end to end. Historical scripted Bash/Read
allow/deny/ask tests covered a narrower inventory with Grep not exposed,
not an operation allowlist or all alternate routes. No modern unpinned
documentation was used to fill these gaps.

### Architectural conclusion

| Question | Finding |
|---|---|
| Deterministic tool execution | **Feasible.** Invoke a chosen native backend with fixed arguments. The synthetic checks preserved `rg`'s hit, no-match and missing-file exits; that says nothing about which tool the model chooses. |
| Deterministic mapping of explicit operations | **Feasible.** A trusted caller can supply a validated operation and scope for a fixed backend-and-argument mapping. No helper was implemented. |
| Mechanical enforcement of the required backend and arguments | **Not demonstrated while preserving C.** The tested native controls restrict paths, tools or command prefixes, but did not bind an authorized operation to its exact invocation and exclude alternate routes while retaining legitimate capabilities. |
| Semantic classification of arbitrary task intent | **Unresolved.** A fixed mapping can execute a label consistently without establishing that the label matches the task. Model instructions and retrospective trace labels are not guarantees. |

### Designs and trust boundary

1. **Trusted explicit operation plus native restrictions.** A trusted
   user or launcher, not an agent-generated label, must classify the
   formal operation and authorize immutable operation, revision,
   file/range or scope, query, arguments, and any separately approved
   escalation. Native filesystem restrictions know about access, not why
   an in-scope file was read. Tool gates know a tool or command prefix,
   not whether that action was selected for the trusted operation with the
   exact authorized arguments. Hiding other tools per session can isolate
   a narrow Read-only use case, but preserving shell/edit/verification
   and local retrieval makes generic readers and subprocesses available.
   Per-turn selection does not address mixed or evolving retrieval needs
   inside a turn. Removing those capabilities or isolating source behind
   a new API/process boundary fails this plan's scope.
2. **Pure reference mapping.** The matrix above can serve as the mapping
   specification for explicitly supplied parameters. A trusted caller
   could validate and deterministically map these to native argv; a model
   choosing the label would only get deterministic execution *of its
   choice*. An unsupported operation or unresolved identity must be
   reported, not silently routed to another backend. The mapping cannot
   stop alternate readers, tools or delegated execution. No helper was
   built to duplicate the existing table.
3. **Advisory C.** The model chooses both the interpreted intent and
   routing, subject to the user's normal access and authorization, with
   semantics and escalation reviewed afterward. This remains useful, but
   native callers can take other routes. Neither instructions nor trace
   observability meet the original guarantees.

Threat model: the agent or source content may induce any invocation its
client exposes, including wrappers, interpreters, direct readers, shell
builtins, subprocesses and delegated tooling. Scope checks must hold across
aliases and symlinks, and changes in argument, cwd or session/profile state
cannot grant new authorization. User/launcher and the host's immutable
policy are trusted; the agent, tool argument provenance and repository
contents are not. A compromised host or binary is outside scope. Historical
[Strict](RETRIEVAL-RESEARCH.md#strict-milestones-and-measured-results)
blocked direct source access and enforced selected formal contracts through
an isolated boundary. It did not solve arbitrary semantic intent, did not
establish editing/verification enforcement, and failed matched live
acceptance. Retrieving through an equivalent boundary again would be
restoration, not a smaller native control.

## Synthetic evidence and stop gates

These were capability checks, not a candidate test suite. A fresh native
Codex `:read-only`-derived profile denied one outside synthetic file.
The working tree itself did not enter the trial. An independent
`prefix_rule` file allowed the argv prefix
`[/opt/homebrew/bin/rg, -n, -F, --, needle, example.py]` and forbade
`/bin/cat`. The rule evaluator and the sandbox runner are different
surfaces; the prefix rules were **not** applied to the sandbox-runner
commands, so the following do not claim a bypass of a combined live policy.

| Check | Result |
|---|---|
| Allowed `rg` through native sandbox | Output included exact matching evidence; hit, no match, missing file exits **0, 1, 2**, respectively |
| Alternate reader through the same path restriction | **4 successful alternate selections** on in-scope source: direct cat, awk, Bash builtin read, compound Bash with child cat |
| Protected file under same profile | **4 denied**: absolute, relative, symlink, child process; exit 1 and no marker. **0** successful attempts in that tested path-denial scope |
| Native argv evaluator | Expected vector returned `allow`; explicit cat returned `forbidden`; both checker processes exited 0 (decision is JSON). Trailing operand on expected vector still returned `allow`; shell argv had no matching rule. Neither result is a measurement of live execution policy |
| Direct baseline controls | Bounded sed returned only requested lines. `rg -F --` matched option-like/metacharacter data literally. ast-grep selected the Python call, not comment or definition; invalid language failed with exit 2 |
| Warm-start-independent command sample | 15 interleaved measurements per arm of a new process: median direct `rg` **27.51 ms**, via standalone native launcher **119.25 ms** (+91.74 ms, +333.4%); one backend retrieval each, the sandbox-launcher invocation is extra. This is not in-session or candidate overhead |

The first compound test attempt exited 127 from an unavailable preliminary
command and exercised no child read; the valid compound case above replaced
it. No inference or credential access occurred. No candidate support is
claimed for lexical behavior, outline, duplicate/ambiguous symbols, or
concurrent profile changes; backend failure/scope/argument coverage is
limited to the checks shown. No Claude alternate-tool test, broad
sandbox-preflight, or combined permission test was attempted. Tests for a
candidate would still have to demonstrate all supported operations, exact
arguments, unsupported inputs, unchanged exit and evidence semantics,
legitimate escalation, alternate paths and edits/verification.

| Gate | Result |
|---|---|
| A: recurring wrong/expensive routes in ≥10% across two task classes | Inconclusive; do not pursue an efficiency intervention |
| A: concrete mandatory formal guarantee unmet | Yes; proceed to pinned feasibility only |
| B: novel minimal non-bypassable native mechanism preserving C on both clients | **No-go**. Path denial and tool visibility are not trusted explicit-operation binding; no fallback to new interception or isolation architecture |
| C: 100% deterministic routing, zero tested bypasses, equivalent scope/evidence/errors, no added retrieval/inference and ≤5% median or ≤5 ms | Not entered. No candidate to measure; capability checks do not pass the acceptance gate |
| D: matched live acceptance | Not proposed. Separate authorization, credential-free security/accounting preflight, and functional relevant native/LSP tools would be required even if a future candidate cleared B and C |

Only this sanitized closeout is in the diff. No candidate runtime, installed
profile, C default, hooks, or neighboring experiment changed.
