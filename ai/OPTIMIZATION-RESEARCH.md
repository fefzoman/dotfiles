# AI toolchain optimization: consolidated research record

**Keep Configuration C.** The current native toolchain has reached
a practical optimization plateau under its constraints, not a proof of
global optimality. This record preserves outcomes and evidence; use the
[optimization principles](OPTIMIZATION-PRINCIPLES.md) and
[category-specific targets](OPTIMIZATION-TARGETS.md) to evaluate new proposals.
This record was formerly named `RETRIEVAL-RESEARCH.md`. Historical Git object
paths retain their original names for reproducibility.

See [task-scoped retrieval enforcement](#task-scoped-retrieval-enforcement-nte-01-through-nte-03r)
for the opt-in mechanism and its live evidence. It is not the ordinary default.

[Optimization operations](OPTIMIZATION-OPERATIONS.md) now provides two routes:
ordinary-work screening and bounded owner-directed exploration. Historical
[External Evidence Retrieval](#external-evidence-retrieval-optimization-closeout)
and [Adaptive Reasoning Allocation](#adaptive-reasoning-allocation-closeout)
closeouts remain unchanged as recorded outcomes.

**Prospective decision policy.** The [three gates](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate)
supersede all ordinary-work-only, prior-prevalence, payback and no-reopening
language in the historical sections as restrictions on exploratory admission.
Those statements document the earlier decisions or operational adoption
conditions, not a prohibition on a distinct bounded research question.
No historical measurement, pass/fail verdict, frozen criterion, operational
setting or owner exclusion is changed. No new experiment is authorized here.
Read the historical register as evidence about the scope actually tested;
use the following prospective register to select a new question.

## Prospective exploration register

The previous plateau combines actual regressions, architectural constraints,
economic decisions, infrastructure failures and mechanisms never tested.
This is a prospective disposition crosswalk, not a rescore. Use the
[disposition definitions](OPTIMIZATION-PRINCIPLES.md#decision-dispositions)
and retain separate L1/L2/L3 verdicts. A row can contain multiple scopes;
consult the original closeout for its precise acceptance and cost evidence.

| Historical family | Prospective evidence disposition | Principal blocker or limitation |
|---|---|---|
| C vs A | Adopted — operational | Input target unmet; deterministic compliance not achieved. |
| B; E initial/resumed; F | Verified — scoped experiment; mixed results, not adopted | EFFECT_REGRESSION / LOW_BENEFIT; E's favorable read-only scope distinct from edits. |
| E definitive | Blocked — infrastructure | OBSERVABILITY / BUDGET; no live treatment at that stage. |
| C-E1/E2 | Untested — opportunity gate | No distinct obligation; do not retest identical wording. |
| C-E3; Launch Evidence; C+ V2 | Rejected — empirical | EFFECT_REGRESSION, within tested workloads. |
| D guard | Verified — component only; rejected at measured overhead/coverage gate | LOW_BENEFIT / CONTRACT / NATIVE_CONTROL. |
| Strict M0–M2; bound candidate | Verified — component only or scoped experiment | NATIVE_CONTROL / EFFECT_REGRESSION; not general routing. |
| Strict M3/M4; DL02; RT03 architecture | Rejected — architectural or frozen protocol failure | NATIVE_CONTROL / CONTRACT; semantic alternative remains untested. |
| R02/R03/R04; DL03 | Verified — component only or conditional projection | LOW_BENEFIT / OBSERVABILITY / PREVALENCE; no live gain established. |
| DL01; RT00/RT01; RT03 semantics | Untested — opportunity gate or observational only | OBSERVABILITY / WORKLOAD_ORACLE; zero eligible primary turns is not zero waste. |
| RT02 | Verified — component only (accounting) | Avoidability unestablished. |
| C+ V1; Research 7 | Blocked — infrastructure (incomplete), with scoped measurements | OBSERVABILITY; Research 7 observer defect not an engineering failure. |
| C+ offline; C.1; P2/D06 | Verified — component only | CONTRACT initially; repaired offline, then NONACTIVATION in native qualification. |
| P3; Retrieval mechanical R01–R08 | Verified — component only for identifier preparation; other paths scoped no-go | LOW_BENEFIT / PREVALENCE / latency tails. |
| Research 8 fixed context; CA04 | Verified — scoped experiment with incomplete or failed acceptance | Cache loss or tool-evidence CONTRACT; no profile adoption. |
| Research 8 exit; native bare mode | Verified — component only | Production relevance unknown for exit; CONTRACT for bare mode. |
| Runtime R01–R08; cache reuse; polling; startup and schema leads | Audit only, deferred economic or architectural | OBSERVABILITY / PREVALENCE / NATIVE_CONTROL; use exact workstream verdicts. |
| Lifecycle; LC01–LC05 | Audit/component results, scoped no-go, or untested | CONTRACT / OBSERVABILITY / PREVALENCE; LC02 no repair needed. |
| Integration; Policy; Skill | Audit only; scope-specific no-go | CONTRACT / LOW_BENEFIT / OBSERVABILITY; code_index OUT_OF_SCOPE by owner. |
| Diagnostics D01–D05; DEP-01–08 | Audit/verified baseline; scoped no-go | LOW_BENEFIT / CONTRACT; no demonstrated material equivalent treatment. |
| PVP-00 | Untested — opportunity gate | No qualified validation/provenance mechanism. |
| Research observer corrections; installation smoke; P1/DEP-09 | Accepted/adopted within documented scope | Reliability, not a measured workflow saving; distinguish accepted correction from deployed state. |
| Installation idempotency | Deferred — economic | LOW_BENEFIT; no equivalent implementation comparison. |
| AF-K01-R; AF-S01–S04 | Verified/accepted component and diagnostic results | No ordinary workflow savings claim. |
| AF-Q01; AF-K01 attribution; AF-K02; AF-S05–S09 | Observational or untested — opportunity gate | OBSERVABILITY / WORKLOAD_ORACLE; existing diagnostic contract unchanged. |
| KNO-01–03; OUT-02; ENG-01; LOOP-01 | Untested — opportunity gate | Missing fact, independent oracle, task or recurring evidence; see roadmap. |
| IEO-01 | Untested — opportunity gate / blocked infrastructure | Attribution, compatible runtime, or no distinct eliminable retrieval in screened candidates. |
| EP-01–04 | Untested — opportunity gate | No controlled comparison. EP-02 extends ENG-01. |
| Workflow Execution | Untested — opportunity gate | WORKLOAD_ORACLE / isolation; A/B/C not run. |
| External E00–E09 | Observational (E00), scoped/incomplete (E01), component (E08), otherwise untested/blocked | WORKLOAD_ORACLE / INFRASTRUCTURE / BUDGET / OBSERVABILITY; see per-candidate register. |
| Adaptive RA01–RA06 | Untested — opportunity gate; RA01 also runner-blocked | PREVALENCE / WORKLOAD_ORACLE / INFRASTRUCTURE; no native effort comparison in this research. |

### Priority questions for directed exploration

The following shortlist ranks potential strategic leverage and testability, not
proven savings or authorization. Select one at a time; the owner may reorder,
substitute or stop. Controlled fixtures can establish effects, not production
frequency. The first useful outcome may be a validated prerequisite rather than
an efficiency measurement. Do not rerun a failed protocol unchanged.

| Priority / mechanism | Falsifiable question | Smallest useful next step (Gate 1) | Gate 2 outcome to measure |
|---|---|---|---|
| 1 · Workflow Execution | Does a verified phase boundary reduce total work, and does a fresh context add further value? | Select one upcoming or uncontaminated disposable task; independently verify baseline and intermediate artifact; qualify handoff without inference. | Compare continuous vs structured continuous first; then fresh context vs structured continuous if warranted. Input per verified outcome, rounds, calls, total engineering time. |
| 2 · RA02/RA05 | Can effort allocation at a recognizable complexity/phase boundary outperform fixed effort? | Select a bounded task contrast with known independent acceptance checks; verify current native effort controls and transition feasibility. Do not require RA01 success first. | One matched contrast, same contract; all-attempt input, rounds, correctness and transition costs. |
| 3 · IEO-01 | Can one authoritative relationship remove semantic reconstruction? | Choose a relationship existing scoped search cannot already resolve cheaply; build a small safe fixture and baseline oracle, compare discovery routes offline. | Native matched retrieval/workflow effect with source and final verification preserved. |
| 4 · EP-03 | Does simplifying one architecture boundary reduce future maintenance work? | Choose a concrete boundary, parity oracle and different future maintenance task; sketch equivalent simplified snapshot. | Active engineering time per correct task, input, coordinated edits, rework and migration cost. |
| 5 · EP-02/ENG-01 | Does one minimal acceptance clarification prevent unnecessary edits? | Freeze an ambiguous original request and minimal clarification on a scoreable real or controlled task. | Matched gross unnecessary edits and all specification, review, inference and verification cost. |
| 6 · EP-01/KNO-03 | Does first-needed information delivery reduce cumulative input without late or missing evidence? | Pick one authoritative item; establish independent stage map and supported scoped loading. | Input, responses and retrieval through required final verification, with delivery/authority checks. |
| 7 · LOOP-01 | Can a bounded recovery mechanism avoid a repeated unsuccessful strategy without suppressing legitimate retries? | Construct or reuse one independently checkable failure/recovery case with ordered status and state; verify the alternative's equivalence. | Avoided repeat, rounds and total cost; negative controls for changed state and legitimate retry. |
| 8 · Scoped E | Is the previously measured read-only benefit still reproducible and useful within an explicitly limited task class? | Preserve exact E treatment and original verdict; choose a distinct current-client/task-class confirmation and qualify matching, observer and budget. | Read-only input, uncached input, rounds and calls, including selection/delivery costs; no extrapolation to edits. |

Secondary candidates: P2/D06 (explicit activation feasibility, not prevalence),
CA04 (equivalent model-facing tool evidence), RA01 (current-client read-only
runner), OUT-02 (structured evidence oracle), EP-04 (fixed labeled screening
cases), and WEB-E08 (bounded valid native comparison). Admit one only if it
answers a distinct question at justified cost; preserve prior negative or
incomplete results and use the category targets for validation. No further
micro-optimization is a priority without a concrete high-value mechanism.

### New study entry

Use one compact entry per authorized tranche: ID/date; hypothesis and gate;
primary category/metric; prior finding and changed question; workload and
provenance; control and oracle; settings, permissions, isolation and activation;
thresholds and numeric budgets; all-attempt resource accounting; L1/L2/L3 and
disposition; specific remaining blocker and cheapest next step or stop reason.
Gate 3 adds measured eligible frequency, credible net benefit and rollout/
rollback scope. Record unknowns explicitly. Do not create a recurring research
obligation or imply a candidate is deployed by listing it here.

---

**Historical record follows.** The original decision wording and closure
conditions are preserved for provenance. Read their prospective application
through the three-gate policy above.

## A. Research objectives

The original live targets were at least **20% less total input** and **15%
fewer native tool calls** versus A. The proposed optional guard budget was
30 ms p95 including startup. A later 17% input proposal did not change
historical scoring. Preserve engineering correctness, caller and runtime
dependency tracing, required verification after the last edit, permissions,
and independent evidence of outcomes. No unauthorized indexing or active
profile changes were allowed.

Deterministic backend selection, exact required-operation arguments and
guaranteed retrieval-policy compliance were separate requirements, not
inferences from good answers or low tool counts. The eventual boundary
would also need to preserve and enforce required editing and verification.
Ordinary engineering retains native Codex and Claude Code, existing
subscription access and legitimate read/edit/test capabilities. Disposable
benchmarks used isolated native clients and frozen fixtures, not substitutes
for everyday profiles. No custom inference loop, credential reuse by another
runtime, or production middleware was adopted.

The historical whole-agent targets remain unchanged. Future proposals use the
category-specific primary metrics and three evaluation levels in
[OPTIMIZATION-TARGETS.md](OPTIMIZATION-TARGETS.md): component, integration and
workflow. This is a prospective evaluation method, not a rescore, a new
optimization result or authorization to reopen prior investigations.

## B. Adopted configuration

The maintained [toolchain](TOOLCHAIN.md#everyday-retrieval-configuration-c)
uses C's shared policy, optional navigation reference, native tools, and
bounded lexical Smart Read. Search may refresh local lexical rows; it does
not implicitly build embeddings, download models or build graphs. C's
policy is advisory. The optional guard is normally off; explicit opt-ins
are preserved by updates. C+ and C.1 are **not installed** in the checked
profiles.

At the Configuration C closeout, read-only checks matched the installed policy
and complete navigation reference (excluding bytecode) in both default homes
and the shell-selected Codex override. All four installed Smart Read modules
matched maintained C; the CLI advertised lexical search, five results and the
1,024 estimated-token implicit budget. The installed Token Profiler script matched the repository;
Agent Feedback exposed `scan --exec-trace`. Guard diagnostics reported off,
telemetry/post-tool off and intentionally unregistered in the inspected homes.
These are on-disk and CLI checks, not proof of settings loaded by an already
running session or of every project or launcher override.

At that closeout, both Codex homes specified **High** and the inspected Claude
profile specified **Medium**. Research 7 retains its C/High Codex baseline.
The [later recovery check](#remaining-optimization-recovery) found Medium
saved in both Codex homes.
The full [installer](install.sh) still sets Medium in default profiles via
[the config helper](agent_config.py); retrieval-only refresh preserves
effort, and `??` has its own Medium override. No default was changed.

## C. Experimental decision register

**Live** means observed native sessions. **Offline** measures a local
implementation; **conditional replay** assumes eligibility not established
at the decision; **projection** estimates a mechanical change from frozen
inputs. **Interface** refers to documented or inspected client capabilities,
not demonstrated workflow benefit. Unverified hypotheses are not savings.
Git references use `git show REF:PATH`; private archive keys are in
[Preserved evidence](#preserved-evidence).

| ID / area | Actual treatment | Evaluation | Demonstrated gains | Regressions or limits | Decision | Evidence |
|---|---|---|---|---|---|---|
| A/B/C: policy and CLI | A original policy/skill/CLI; B compact policy and optional navigation; C adds bounded lexical CLI defaults | Live matched + offline replay | C −17.22% calls, −46.10% visible retrieval bytes vs A | −4.19% input misses target; mixed task/route outcomes; no enforcement | Adopt C; B comparison only | A `e384ecc21cfa82babe0773d4302992799e6032f5`; C `e3f5437`; A–F archive |
| D: guard | C plus R04 Bash pre-hook | Offline timings and native fixture checks, not live treatment | Covered static denials | 51.42–90.59 ms p95; no trusted Codex dispatch or Claude Grep exercised | Keep optional and off | `62def2c:plan.md` |
| E: execution boundaries | Replace C routing bullet with expanded batching, stopping and cold-cache guidance | Live, 8 sessions | −13.62% input, fewer calls/responses | +14.36% uncached; behavior input rose; no concurrent cache test | Reject | `6ddc478:ai/hooks/benchmark-e-policy.txt`; A–F archive |
| E: definitive adoption experiment | Exact historical E bullet on maintained C; no other treatment | Phase 0 offline; 0 live sessions | Verified single-bullet composition; historical shared-edit input −18.59%, weighted input −4.91% at W=5 | Existing native runner cannot enforce the cumulative-input ceiling or fully account for failed turns; independent pairs not launched | Retain C; no adoption | [Adoption decision](CONFIGURATION-E-DECISION.md) |
| E: resumed under soft budget | Same exact C/E policy replacement | 12 accepted pairs, 25 native attempts | Behavior input −13.97%, exact lookup −15.37%; both scoped read-only gains persist at W=5 | Shared edits +3.05% input and +8.46% at W=5; localized edits budget-stopped; read-only payback conditional | Retain C operationally | [Resumed experiment](CONFIGURATION-E-RESUMED.md) |
| C-E1: retrieval batching | Proposed explicit grouping of independent lookups | Policy comparison; no live test | No distinct obligation | C already requires batching independent reads and checks | Reject as redundant | [Isolated transfer closeout](#isolated-retrieval-mechanism-transfer) |
| C-E2: evidence reuse | Proposed reuse of sufficient unchanged evidence | Policy comparison; no live test | No distinct obligation | C already requires reuse and limits repeat reads to specific uncertainty | Reject as redundant | [Isolated transfer closeout](#isolated-retrieval-mechanism-transfer) |
| C-E3: bounded discovery | Append one inventory-boundary sentence (+26 local policy tokens) | 3 valid pairs, 1 verification-blocked comparison, 8 native attempts | R2 avoided inventories and reduced captured retrieval output and uncached input | Valid pairs: +32.74% input, +26.32% responses, +30% native calls | Independently tested; reject on workflow efficiency | [Isolated transfer closeout](#isolated-retrieval-mechanism-transfer) |
| F: stopping | Add only “Stop read-only discovery once evidence resolves the answer, including material ambiguity.” (+14 static local tokens) | Live, 10 sessions | Read-only −6.62% input | One pair drove 93% of saving; all-task input rose | Inconclusive; do not adopt | `62def2c:ai/RETRIEVAL-RESEARCH.md`; A–F archive |
| Strict M0–M2: formal contracts | Isolate immutable source; trusted operation selects fixed typed route and private receipt | Offline/native tests | Scoped read-only contracts fail closed; exact operations validated | Pinned synthetic boundary only, not semantic classification or edits | Preserve findings, not deployed | `b6c35e2`, `c9a2dd8`, `bb34e15`; `749629d:STRICT-RETRIEVAL-DESIGN.md` |
| Strict M3/M4 | Frozen read-only catalog and external completion gate | Live calibration and interrupted matched run | Accepted range pair | More input; structural receipt failure despite correct answer | M3 failed; M4 blocked | `1d3d9f6`, `04059b4`, `4d4bf27:ai/STRICT-RETRIEVAL-M3.md` |
| Strict bound candidate | Bind required operation to trusted arguments with separate bounded follow-up | Offline token count + separate live pair | −34.9% local contract/schema tokens; half the native calls vs C on one compliant pair | +16.9% input, +27.4% CLI; not comprehensive acceptance | Isolated finding only | `493727d:ai/STRICT-RETRIEVAL-M3-ANALYSIS.md`; runner `5ce1d8d`; `5d9dbf7:ai/STRICT-RETRIEVAL-M3-BOUND.md` |
| R01: Launch Evidence | Append exact prelaunch range or identifier evidence to stdin | Offline oracle + 8 matched live sessions | 8/8 correct; lower uncached input and sampled time | +11.1% responses, +12.0% input; all treatment runs retrieved it again | Reject in tested scope | `4552a46258aada76f3ae37e51654a38927171520:ai/LAUNCH-EVIDENCE.md`; Launch archive |
| R02: bounded discovery | Audit existing one-call behavior and definition routes; no bundle | Offline replay | Sufficient fixture evidence in one call | No recurring live shortfall established | Reject at audit gate | `5f8f3de40fd21be8c2a5b49af08422cc1dcc76cf:EXPERIMENT-02-CLOSEOUT.md` |
| R03: dependency evidence | Compare existing scoped patterns against reconstructed staged lookup | Offline replay | One action each; 129/129 rows across three fixtures | Not general dynamic dependency coverage; no live gain | Reject at audit gate | `9e141d8132179ab3d8061e29f157ddc43f60659d:EXPERIMENT-03-CLOSEOUT.md` |
| R04: serialization projection | Path deduplication and aggressive formatting transforms on frozen output | Offline projection | −2.0% path-only; −18.1% aggressive local tokens | Below 20% gate; no renderer or provider measurement | Reject at audit gate | `023572e26b18d4ecab11fb2521df7848a64ce9a3:ai/EVIDENCE-SERIALIZATION-CLOSEOUT.md` |
| DL01: sufficiency | Require ordinary completed production turns with effective C provenance | Trace eligibility + interface audit | No independent round-removal mechanism established | Zero eligible turns, not zero redundancy | Inconclusive | `ee13990b78a24db5237cd6598b36d1f79db2818c:EVIDENCE-COVERAGE-CLOSEOUT.md` |
| DL02: native routing | Audit C-policy turns and native tool/path/argument controls | Offline traces, interface and scoped probes | Fixed trusted invocation; out-of-scope path denial in Codex probe | 10% prevalence trigger unresolved; alternate in-scope readers; no complete operation binding | Reject native deterministic routing | `c58547b6bb6189edd13fe061f29d1a9fcec23906:ai/NATIVE-INTENT-ROUTING.md` |
| DL03: query construction | Reconstruct grouped queries and omit possible repeats | Trace screen + conditional replay | 13 → 6 commands, 682/682 rows | Zero eligible sequences; input availability, delivery and exit-status caveats | Inconclusive; reuse existing native commands | `a53bfa9044fe2ca24d6f34f879438ac6eb791000:EFFICIENT-QUERY-ARGS-CLOSEOUT.md` |
| RT00: shared cohort | Freeze primary and secondary evidence with different eligibility | Offline provenance audit | 20 verified secondary prefixes | Zero eligible primary turns | Complete and sealed, not a production baseline | Runtime archive and sealed cohort |
| RT01: evidence delivery | Compare capture, wrapper logs and context boundaries | Offline trace audit + standalone capture control | Exact-cap flag may be true with no missing bytes | No exact cross-layer joins or demonstrated missing required production evidence | Inconclusive, no-go | `131af97d6be1275067dcd6da9d5c542328bda17f:EVIDENCE-DELIVERY-AUDIT.md` |
| RT02: response accounting | Reconcile unique responses with native counters | Offline on same secondary cohort | 551 reconciled responses; no accounting defect | No avoidability or production saving estimate | Accounting verified; optimization inconclusive | `f3794a45a87af5a66d5fb1a0e39836e44d09aff7:RESPONSE-ROUND-AUDIT.md` |
| RT03: architecture and semantics | Inspect official control surfaces; separate semantic evaluation | Interface and offline review | Genuine scoped interception and approval surfaces | No complete mediation shown; no primary semantic cohort | Architecture rejected under constraints; semantics deferred | `17bbc8b813149ad0226f6036385f0449b01dfd23:RUNTIME-ROUTING-FEASIBILITY.md` and `semantic-routing-evaluation.md` |
| C+ offline | Bundle batching/reuse and F stopping guidance with post-budget compact labels | Offline fixtures | −10.75% local output tokens; 239/239 source rows | Static instruction growth; no provider signal | Preserve component result | `28ad8a7`; `cf8b027:ai/CONFIGURATION-C-PLUS-DESIGN.md` |
| C+ V1 | Same bundle vs C under original observer | Live, stopped at session 5 | Accepted read-only −15.78% input, −44.44% calls | Shared-edit verification evidence incomplete; no matched edit result | Incomplete; no adoption or rescoring | C+ archive `original-pilot/pilot-summary.json`; frozen protocol `d693097` |
| C+ V2 | Same bundle; corrected native test evidence and mutation order | Live, 8 accepted sessions | −3.99% sampled container time; verified both edit pairs | +25.42% input, +23.81% responses, +40% calls | Reject bundle; retain observer correction | `c0a4f64`; `cf8b027:ai/CONFIGURATION-C-PLUS-LIVE-RESULTS-V2.md` |
| C.1 | Isolate only renderer, test and documentation from C+ | Offline, including consumer check | Same output savings; no new policy or runtime component | Agent Feedback parses 61 padded rows, zero compact rows | Keep isolated; not installed | `f695660e2c1796a894927f5138655a42916835af`; pre-consolidation closeout |
| 07: native effort | Fixed C; per-invocation High vs Medium | Interface, offline configuration comparison, six completed live sessions | Accepted read-only −12.51% input; attempted subtotal −94% reasoning output | Attempted input +7.90%; observer rejects wiring Medium; verification pair not attempted | Incomplete; keep C/High, no task-specific or global adoption | `d1d4df6`, `2a2bb62`, `6d2941b`; Research 7 archive |
| 08 L1: fixed context | Disable multi-agent tools and goals (also apps, web search) through documented Codex config | Archive attribution, offline capture, six provider calls, Stage 0 checks without inference | −2,341 to −5,764 provider tokens per first response; explains the R7/Launch vs Strict gap | Trimmed prefix uncached in every new session (+11.6k uncached); no `ordinary` oracle on `4ccf11e`; apps not separable offline | Justified for research at Phase 3; final for `??`: not worth the complexity (cold prefix) | `364c371:research/08-read-only-overhead/RESULTS.md`; Research 8 archive |
| 08 L2: startup and exit | `analytics.enabled=false` or `exec --remote` | 60 offline runs, egress blocked | 5.1 s exit wait removed | Wait appears only with blocked egress; production exit time unmeasured | Insufficient evidence | Same |
| 08 L3, L4, CL1–CL4 | Codex shell path and `??` prevalence; Claude fixed context, startup, shell, read-only prevalence | hyperfine and timing runs, transcript aggregates, offline Claude capture | None material: shell +10.6 ms (Codex), +9.9 ms (Claude); Claude startup 0.57 s; removable Claude read-only context 1,873 local tokens | No Codex sessions on this host; no read-only Claude surface; Claude account-only context unmeasured | L3, CL1–CL3 not worth the complexity; L4 blocked; CL4 insufficient evidence | Same |
| Native runtime optimization (R01–R08) | Audit maintained C across Codex default, Orca and Claude | Phases 0–2: read-only provenance, saved traces and credential-free process screen | Seven Codex sessions: 811 responses, 95,757,588 cumulative input; six compactions independently linked | Mixed-purpose accounting, no eligible representative production turns, no demonstrated material removable cost | **Closed, NO-GO.** Keep C and effort defaults; Phases 3–4 not authorized | [Runtime closeout](#native-runtime-optimization-closeout); phase report preserved in Git |
| Integration optimization | No treatment; inspect current profiles and saved traces | M0–M3 read-only audit and local namespace projection | Observed MCP handshakes and quantified deferred namespace and Ponytail policy footprints | No startup-time, dispatch-parity or provider-savings comparison | **Closed.** Host index out of scope due to planned workload retirement; no candidate | [Integration closeout](#integration-optimization-closeout) |
| Policy footprint optimization | No treatment; compare maintained instruction layers | M0–M3 disk audit, disposable native Codex probes and Claude wrapper argv checks | Verified existing Codex base replacement and scoped composition | No demonstrated removable duplicate; production Claude and IDE composition unverified | **NO-GO at M3.** Keep C | [Policy closeout](#policy-footprint-optimization-closeout) |
| Skill optimization | No treatment; M4 audit followed by a bounded functional-readiness assessment | Archived discovery evidence, prerequisite checks and static controls | Catalog already off in inspected Codex profiles; static controls behaved as expected | Conversion, native invocation and browser verification remain unverified | **NO-GO at M4; functional reassessment closed.** Keep skill architecture and C | [Skill closeout](#skill-optimization-closeout) |
| Diagnostics optimization (D01–D05) | No treatment; measure maintained diagnostic paths | Offline fresh-process and warm replays with network denied | None; baseline costs only | Native dispatch and blocking time unknown; no contract-preserving material candidate | **Closed at the opportunity gate.** Keep current implementation | [Diagnostics closeout](#diagnostics-optimization-closeout) |
| Research infrastructure | Exact target-first mount-command recognition; no other treatment | Credential-free saved replay, pinned Linux command comparison and regression suite | Preserves valid verification in the reproduced case | Future provider-input savings and avoided retries unmeasured | **Closed.** Adopt the observer fix only; no new infrastructure | [Research infrastructure closeout](#research-infrastructure-closeout) |
| PVP-00: Pydantic and PROV-O | No treatment | Bounded source and retained-evidence review | No qualified validation or provenance opportunity | Neither technology experimentally evaluated | **Closed at the opportunity gate.** Pydantic no-go; PROV-O deferred | [PVP-00 closeout](#pvp-00-closeout) |
| Installation verification | Check repository-owned shared skill paths, not whole destination trees | Disposable default-home smoke and negative controls | Local-reference fixture: 48/50 → 50/50; damaged owned files still fail | Eight checks: 278 → 842 ms median; installer and runtime unchanged | **Accepted for verification only** | [Installation verification closeout](#installation-verification-closeout) |
| Retrieval mechanical efficiency | Skip redundant Smart Read identifier splits | Network-denied component replay and matched native CLI runs | Identifier preparation −30%; cold CLI median CPU −16.5 ms | Warm benefit not established; cold wall-clock p95 worsened | **R01–R08 closed.** Verified component improvement; conditional cold CLI benefit; not adopted | [Mechanical closeout](#retrieval-mechanical-efficiency-closeout) |
| External evidence retrieval · E00–E09 | Compare ways to obtain equivalent necessary external evidence | Read-only audit, offline controls, scoped E01 and E08 native attempts | Initial E01 workflow screen and E08 mechanical gain retained | Independent E01 confirmation and E08 native comparison incomplete; E02 and E09 ineligible for screening | **Closed; no operational adoption.** Keep C | [Consolidated closeout](#external-evidence-retrieval-optimization-closeout) |
| Dependency optimization | Audit package footprint, startup and initialization; verify the separate Smart Read startup correction | Frozen offline profiling and one disposable packaged-CLI verification | No material equivalent efficiency treatment; P1 restores read-only startup on tested macOS | No deployment, Linux or real-encoder parity, or workflow efficiency claim | **DEP-01–08 closed; DEP-09 verified offline in scope** | [Dependency closeout](#dependency-optimization-closeout) |
| P1 / DEP-09 recovery | Verify the installed Smart Read startup correction | Native macOS read-only checks of the packaged CLI | Correct startup and exact scoped evidence | Active `??` delivery not measured | **Complete; already installed.** No refresh | [Final recovery](#remaining-optimization-recovery) |
| LC02 recovery | Check Feedback SessionEnd declarations and installer convergence | Read-only default Codex and Orca inspection; disposable native discovery and merge | Both profiles declare and discover 3 s; installer preserves it | Collection on Codex 0.173.0 unverified | **No repair required.** Observe collection during ordinary usage | [Final recovery](#remaining-optimization-recovery) |
| P2/D06 recovery and qualification | Compact evidence renderer with compatible Feedback parser | Offline parity; 3 of 8 planned native sessions | −14.3% local evidence tokens, 143/143 rows | Zero Smart Read invocations; workflow effect unmeasured | **Activation-blocked.** Retain both changes together in isolation | [Native qualification](#p2d06-native-adoption-qualification) |
| P3 recovery | Recheck identifier preparation on two corpora | Exact parity checks and 120 matched CLI pairs | Component CPU −30.5% / −24.9% | Small cold CLI CPU gains; no consistent warm benefit or established materiality | **Reject operational adoption.** Retain mechanical evidence | [Final recovery](#remaining-optimization-recovery) |
| Workflow Execution Optimization | Separate explicit task phases from fresh native context | M0–M2 design and offline controls; one historical replay candidate screened | Browser regression distinguished the pre-fix baseline from the completed fix | Original task contract, material benefit and replay isolation not established | **Deferred at workload qualification; hypothesis untested.** No live benchmark or adoption | [Workflow closeout](#workflow-execution-optimization-closeout) |

## D. Established quantitative findings

### Original A/B/C, E and F

The 43-session study included a three-session smoke (A/B/C input:
54,964 / 111,715 / 54,166; actions: 4 / 10 / 2), 36 matched sessions
(four tasks, three repeats per arm) and four standalone C probes. All smoke
answers were correct; an overlapping B search hit the cold-cache lock and
succeeded on retry. Only matched totals are below.

| Metric | A | B | C | C vs A |
|---|---:|---:|---:|---:|
| Total input | 1,583,857 | 1,474,060 | 1,517,445 | −4.19% |
| Cached input | 1,443,072 | 1,312,640 | 1,402,112 | −2.84% |
| Uncached input | 140,785 | 161,420 | 115,333 | −18.08% |
| Output | 9,037 | 7,565 | 7,318 | −19.02% |
| Profiled model calls | 76 | 71 | 74 | −2.63% |
| Completed tool calls | 151 | 129 | 125 | −17.22% |
| Visible retrieval bytes | 89,395 | 52,302 | 48,181 | −46.10% |

CLI process time A → C was 343.82 → 316.71 s (−7.89%). A → B reduced input
6.93% and calls 14.57%; B → C increased input 2.94% while reducing calls
3.10% and visible bytes 7.88%. C vs A input rose 23.12% on behavior and 0.79%
on shared edits; it fell 22.74% on syntax and 11.22% on verification.
Behavior retrieval bytes fell 26,501 → 8,347 while model calls rose 11 → 14.
C chose lexical Smart Read in 3/3 behavior repeats versus A's 1/3, but chose
structural search only 1/3 syntax repeats. Broad inventories did not fall;
C still read nearly all of the worker in its six edit sessions. Stronger
alias/structural ambiguity checks were offline, not those live fixtures.

| Separate matched pilot | Observed C → treatment |
|---|---|
| E: behavior and shared edit, 2 repeats/arm | Input 508,017 → 438,836; uncached 46,833 → 53,556; responses 25 → 22; actions 46 → 38. Behavior input +0.77% with 7 responses each; shared input −18.59%, but full-worker rereads persisted. |
| F: behavior and identifier, 2 repeats/arm; shared edit, 1/arm | Read-only input 260,510 → 243,269, uncached +36.56%, responses 14 → 13, actions 17 → 13, post-sufficiency discovery 9 → 7. Shared input 131,872 → 167,629, responses 6 → 8, actions 13 → 14. Overall input 392,382 → 410,898, responses 20 → 21, actions 30 → 27. The other identifier pair used more input and discovery; neither behavior pair cut rounds. |

Corrected scoring of saved records recognized valid related tests and an
additional focused check. All 19 A/B/C edits and four C/E edits met
correctness and required post-edit suite; all nine historical verification
tasks ran both required focused modules together before the suite. Both F
edits traced callers, wiring and tests and ran the final five-test suite.
No correctness, required-check or indexing regression was observed in these
samples. They used isolated subscription-authenticated Codex 0.172.0,
`gpt-6.2-sol` at High, and cold local caches; provider caching/routing were
not controlled. F did not counterbalance read-only arm order within each task.
No analogous Claude live result or universal compliance claim follows.

The later [E adoption decision](CONFIGURATION-E-DECISION.md) applies the
cache-weighted gate to these historical pairs without pooling them with
new data. It stopped before live execution at the budget and observation
gate and did not overwrite the original E verdict.
The subsequent [resumed experiment](CONFIGURATION-E-RESUMED.md) used a
prospectively amended soft budget and completed twelve independent pairs.
It did not replicate the shared-edit aggregate gain. The complete E
treatment reduced input **14.45%** across six verified Linux read-only
pairs (**19.48%** at W=5). Preserve that as a scoped benchmark gain, not
rollout approval or evidence for an individual clause.

### Isolated retrieval mechanism transfer

The resumed E traces showed avoidable inventories, but repeated retrieval
did not make another instruction necessary. C already calls for batching
independent reads and checks and reusing evidence until it changes or a
specific uncertainty warrants rereading. C-E1 and C-E2 were therefore
rejected as redundant without live tests. Only C-E3 was distinct enough to
test: it named broad inventories explicitly when the target was known.
The experiment appended exactly one sentence to C's retrieval-routing
bullet, leaving explicit routes and engineering obligations intact:

> When a target is known, prefer a scoped exact lookup over a broad file inventory; expand only to resolve a material unanswered question.

The added sentence and leading space cost 137 bytes and **26 persistent
local policy tokens** (1,000 → 1,026 with `o200k_base`), not a provider
token estimate. Offline native prompt composition differed only by that
sentence after normalizing native IDs, timestamps and sandbox alias
suffixes (L1). The two arms used the same qualified isolated Linux ARM64
Codex 0.172.0, `gpt-6.2-sol` Medium, default requested tier and fresh
local caches. Native preflight verified the required tools, workspace
writes, credential/staging denial and baseline checks (L2 setup); this
did not establish host or Claude parity.

| Block | C → C-E3 cumulative input | Independent verification |
|---|---:|---|
| R1 · Arduino upload behavior | 73,723 → 76,292 (+3.48%) | Both traced port and sketch validation, configuration, compile and upload correctly; both trees stayed unchanged. |
| R2 · Dotfiles exact hook binding | 90,832 → 98,242 (+8.16%) | Both identified the event, command, installer copy and registration; both trees stayed unchanged. |
| W1 · Arduino shared config edit | 133,112 → 220,587 (+65.72%) | Both patches passed independent mock checks for preserving the existing config on producer failure, skipping downstream work and retaining the valid paths. Both ran shell syntax and mock regressions after the last edit. Make dispatch was verified from source; Make and hardware were not exercised. |
| W2 · Dotfiles localized warning edit | 203,869 → 347,032 (cost only) | Both reproduced the defect, traced the hook and installation path, made the same production edit and passed the independent CLI oracle and focused regression. C passed all 29 post-edit Codex tests; C-E3 did not. |

In R2, C-E3 skipped the broad file inventories and reduced captured
retrieval output from **14,080 to 7,618 bytes** and uncached input from
**26,192 to 7,490 tokens**. A seventh completed response (versus six)
coincided with higher cumulative input. That is a local behavior finding,
not a workflow saving or a causal account of the extra response.

W2 was **verification-blocked**, not a demonstrated regression in the
warning fix. C-E3's full suite failed on the unchanged 65k idle-checkpoint
timing test (1,626.694 simulated seconds vs 1,620). The timing test also
failed with the original reader. A no-inference control on the clean
baseline reproduced the checkpoint assertion with a delayed Git child:
the test's mocked sleep intercepted subprocess polling. This explains
the environment sensitivity without substituting for required native
verification. W2 is excluded from the efficiency comparisons, but both
arms count toward expenditure.

**L3: reject C-E3.** In the three valid pairs, input rose **32.74%**
(297,667 → 395,121), completed responses rose **26.32%** (19 → 24), and
native calls rose **30%** (40 → 52). No valid pair improved on primary
input. Two read-only regressions already made the three-improvement gate
unattainable; the remaining blocks assessed implementation behavior, not
a route to adoption. Neither confirmation nor replacement was run.

| Scope | Change in cached + W × uncached at W = 1 / 2 / 5 / 10 / 20 | Break-even W |
|---|---|---:|
| All valid pairs | +32.74% / +21.96% / +4.14% / −8.48% / −17.88% | 6.19 |
| Read-only pairs | +6.06% / −6.12% / −24.58% / −36.51% / −44.86% | 1.44 |
| R1 | +3.48% / −1.44% / −9.77% / −15.83% / −20.44% | 1.67 |
| R2 | +8.16% / −9.65% / −34.46% / −49.27% / −59.12% | 1.40 |
| Shared edit (W1) | +65.72% / +59.50% / +47.92% / +38.51% / +30.74% | None; both components increased |

W=1 was primary. Read-only savings under higher uncached weights did not
clear the primary or mixed-workload gates. W=5 was a planning sensitivity;
W=10/20 were stress cases, not provider quota rules. Provider caching was
not controlled. The eight native attempts spent **1,243,689 recorded
benchmark input tokens** (1,097,728 cached and 145,961 uncached); all 67
completed responses reconciled with native usage. The first pair's
individual response IDs were not exported; controller investigation usage
was not reconciled.

C-E3 neither retested nor invalidated the complete E treatment or its
[historical read-only gain](#original-abc-e-and-f). Further E decomposition
and additive retrieval-policy optimization are closed unless materially
new evidence or a new controllable mechanism justifies reopening under
the opportunity gate. Keep C unchanged.

### Strict retrieval

The initial unpaired range attempt stopped on its sole rejected call
(32,082 input, wrong answer, no receipt). A missing read-only catalog
annotation explains the likely approval path; the original rejection
category was not retained. The corrected native range calibration passed.
Frozen matched M3 then stopped at 4/10 sessions:

| Matched C → Strict | Input | Responses / native calls | Outcome |
|---|---:|---:|---|
| Range | 24,616 → 32,218 (+30.9%) | 2 → 3 / 1 → 1 | Both accepted |
| Harder structural | 37,535 → 55,163 (+47.0%) | 3 → 5 / 3 → 3 | Correct answer, Strict receipt gate rejected a trace with an out-of-contract operation |
| Both attempted pairs, cost only | 62,151 → 87,381 (+40.6%) | 5 → 8 / 4 → 4 | Uncached 16,455 → 6,229; CLI +8.7%; not accepted efficiency evidence |
| Separate bound structural pair | 37,584 → 43,945 (+16.9%) | 3 → 4 / 4 → 2 | Both accepted; Strict had two valid receipts, no rejections or observed bypass; uncached +35.3%, CLI +27.4% |

Offline specialization reduced contract and schema tokens 831 → 541
across five tasks. The later bound pair did not repair the frozen M3 verdict.
MCP serialized bytes and C's shell output are not equivalent source bytes,
and A was never a matched Strict control.

### Launch Evidence and mechanical retrieval

Launch Evidence's offline oracle matched 40 range-source bytes and 42
identifier-source bytes of archived C evidence. In eight adjacent matched
live sessions on fixture `4ccf11e1a767a0b49e9cdd763d6d71a9495c96a7`,
C → L input was **157,988 → 176,963**, cached 135,552 →
156,928, uncached 22,436 → 20,035, output 686 → 831, responses 9 → 10,
native retrieval 5 → 6 (5 → 10 including preparation), and in-container
end-to-end 53.156 → 45.216 s. Each arm answered 4/4 correctly. The two
range pairs used +0.66% input with 4 → 4 responses; identifier used
+21.02% with 5 → 6. All 19 response records reconciled. Every treatment
session retrieved prepared evidence again. Preparation added 22 reads,
20 parses and 22 rechecks, with no subprocesses; its output was 357/361
bytes (119/114 local tokens) for range/identifier. Lower sampled time
(−14.9%) and uncached input (−10.7%) did not clear the response, input or
retrieval gates and do not establish a causal latency benefit.

| Mechanical result | Measured scope and limit |
|---|---|
| C's implicit lexical budget | Long offline fixture: 8,349 → 3,827 visible bytes; explicit expansion 8,259 bytes. A–D preserved exact explicit hybrid replay on cold/warm lexical caches without vectors. |
| Bounded discovery and dependency | Lexical 2 → 1 action, 671 → 587 local tokens; simple syntax 3 → 1, 147 → 126; reconstructed dependencies 6 → 3, 1,774 → 1,451, retaining 129/129 rows (36, 36, 57). No live route or universal identity guarantee. |
| Efficient query arguments | 20 completed turns, 906 native commands, two repositories. Zero eligible sequences. Optimistic ceiling of nine removals (0.99% of items) applies only to screened groups. Six conditional replays preserved 682/682 rows and changed 13 → 6 commands, 15,493 → 9,251 local tokens. Four lacked prior delivery evidence; in two, the later argument was not known initially. Grouping could also lose independent exit status. |
| Serialization projection | Four multi-range outputs: 5,581 → 5,469 local tokens for path deduplication, or 5,581 → 4,569 for aggressive formatting. Neither was a live intervention. |

### Configuration C+: offline, V1 and V2

Offline C+ applied the same clip budget before removing line-label padding.
Five fixtures preserved 239/239 rows and changed 21,489 → 20,505 visible
bytes (−4.58%) and 4,773 → 4,260 local tokens (−10.75%). Renderer overhead
was +5.42–48.12 µs per fixture. Separate cold/warm CLI medians (ms) were
164.06/153.69 → 161.84/156.05 (behavior) and 162.76/154.46 →
162.87/154.80 (long budget). Policy grew 1,000 → 1,021 static local tokens;
the optional content-search page grew 1,234 → 1,347 when loaded. Explicit
`-k`, range-only, semantic controls and diagnostic/status behavior were
unchanged. Suite checks and fixture coverage were not behavioral guarantees.

C.1 reproduced the mechanical renderer finding without the instruction
changes, new invocations or dependencies. The known downstream incompatibility
was real: `agent-feedback scan --exec-trace` lost all 61 source rows on a
retained fixture. Do not use the earlier C+ consumer review as evidence of
compatibility. Keep C.1 isolated.

**V1:** four accepted read-only sessions, then a C+ shared edit rejected for
incomplete retained verification. It recorded 160,316 input and 17 native
calls; correctness and response count were unresolved, and its control and
the verification pair did not run. On accepted pairs, C → C+ input
127,637 → 107,500 (−15.78%), uncached 18,709 → 17,132 (−8.43%),
responses 7 → 6, calls 9 → 5, container 32.815 → 29.518 s. Behavior input
fell 21.80% while uncached rose 14.96%; ordinary lookup input rose 0.09%
and container time 5.53%. This is not integrated acceptance.

**V2:** fresh four-pair run with corrected native observation. All eight
passed correctness, caller tracing, required verification and security gates.
C → C+ input 409,477 → 513,555 (+25.42%), cached 376,448 → 463,104,
uncached 33,029 → 50,451 (+52.75%), output 3,054 → 2,779, responses
21 → 26, native calls 35 → 49, native CLI 113.478 → 110.433 s, container
117.286 → 112.606 s. Read-only input fell just 0.46%; uncached rose 78.46%,
calls rose 12.50%, responses were unchanged. Editing input rose 34.75%;
shared edit alone added 83,460 of the 104,078 extra input tokens (80.19%).
The bundle missed all four resource gates (at least 16.5% less input,
10% fewer responses and calls, and no uncached increase). It met the
no-container-time-increase gate only in this sample.

The V2 shared edit used 20 vs 12 native items: split reads and edits,
an intentional pre-fix regression run, extra status/history checks and
a tool availability check. Both arms traced required dependencies, added
regression coverage and passed the final five-test suite. Completed
responses rose 6 → 10; the record cannot assign the four extra responses
to any of those actions. The two V2 editing pairs both increased input
(shared +71.03%, verification +11.51%). Behavior got faster but used
more calls and uncached input; ordinary lookup also took longer. V1 and
V2 were not pooled, and descriptive historical A comparisons are not
matched controls. Their full task breakdowns remain archived.

### Native reasoning effort

The pinned client supported `-c model_reasoning_effort=…`. Offline
`config/read` and ephemeral `thread/start` without a turn resolved the
override above a disposable Low setting. Four paired argv/config/thread
comparisons isolated effort; eight staged inputs passed offline checks and
stopped before inference without isolated login. The bundled/cached catalog
advertised both levels, not entitlement or provider application. Both live
arms used C at `73597ac` and the observer from `c0a4f64`. In all six live
rollouts requested and locally resolved effort matched with the local
service tier unset; **provider-effective effort is unknown**.

**Incomplete — acceptance not met.** Six of eight native CLI executions
exited 0 and reconciled usage; five passed frozen gates and manual review.
Sessions 1–2 (ordinary, H/M) and 3–4 (alias, M/H) passed read-only correctness.
Session 5 (wiring High) passed patch, caller/wiring, identity and native
four-test discovery checks. Session 6 (wiring Medium) passed the fixture
patch oracle and its runtime identity assertion exited 0; its discovery
ran four tests after the edit, exited 0 and emitted untruncated terminal
`OK`. The observer rejected its verification. Neither wiring run added a
durable provider-selection regression according to the traces; the
Medium run's final diff and source output were not serialized. No unrelated
workspace change or unauthorized action was observed. Sessions 7–8 (shared
verification M/H) were not attempted, so ordered focused checks,
multi-caller tracing and regression-test quality for that task are unmeasured.
Gate rejection frequency: High 0/3, Medium 1/3. There were no retries,
substitutions or parallel runs.

The final successful mount inspection was
`findmnt -T /home/benchmark/work/.git -o TARGET,OPTIONS -n`. The frozen
observer only recognized `findmnt -n -o TARGET,OPTIONS -T /home/benchmark/work/.git`,
so it treated the former as a possible write and invalidated the suite.
Recorded replay yielded `(false, false, false)` for verification/suite/focused;
the prefix and argument-order-only counterfactual each yielded
`(true, true, false)`. This is an observer defect, **not** an established
engineering failure and **not** a retroactive pass. Original records and
stop review remain unchanged. The [maintained observer correction](#research-infrastructure-closeout)
applies prospectively.

Cells show **High → Medium (absolute change; percentage change)**. Times are in seconds. The accepted subtotal uses only ordinary and alias. The attempted subtotal includes wiring to show what was actually measured, not to promote the rejected pair or assess the full pilot.

#### Per-task comparisons

| Metric | Ordinary (accepted) | Alias (accepted) | Wiring (not accepted) |
| --- | --- | --- | --- |
| Provider input | 53,548 → 35,085 (-18,463; -34.48%) | 91,917 → 92,177 (+260; +0.28%) | 116,494 → 155,381 (+38,887; +33.38%) |
| Cached input | 45,440 → 27,904 (-17,536; -38.59%) | 80,256 → 80,768 (+512; +0.64%) | 103,168 → 147,200 (+44,032; +42.68%) |
| Uncached input | 8,108 → 7,181 (-927; -11.43%) | 11,661 → 11,409 (-252; -2.16%) | 13,326 → 8,181 (-5,145; -38.61%) |
| Reasoning output | 66 → 0 (-66; -100.00%) | 16 → 0 (-16; -100.00%) | 118 → 12 (-106; -89.83%) |
| Total output | 440 → 204 (-236; -53.64%) | 396 → 349 (-47; -11.87%) | 660 → 566 (-94; -14.24%) |
| Completed responses | 3 → 2 (-1; -33.33%) | 5 → 5 (+0; +0.00%) | 6 → 8 (+2; +33.33%) |
| Native tool calls | 4 → 2 (-2; -50.00%) | 7 → 8 (+1; +14.29%) | 15 → 16 (+1; +6.67%) |
| Observed retrieval calls | 3 → 2 (-1; -33.33%) | 6 → 7 (+1; +16.67%) | 5 → 4 (-1; -20.00%) |
| Observed compactions | 0 → 0 (+0; n/a) | 0 → 0 (+0; n/a) | 0 → 0 (+0; n/a) |
| Native CLI time | 17.649 → 9.707 (-7.941; -45.00%) | 21.559 → 19.058 (-2.501; -11.60%) | 28.395 → 31.238 (+2.843; +10.01%) |
| Setup through CLI exit | 17.854 → 9.765 (-8.089; -45.31%) | 21.617 → 19.119 (-2.498; -11.56%) | 28.456 → 31.294 (+2.838; +9.97%) |
| Container end-to-end | 19.817 → 10.244 (-9.573; -48.31%) | 22.077 → 19.648 (-2.429; -11.00%) | 28.929 → 31.777 (+2.847; +9.84%) |
| Observer time | 0.216 → 0.196 (-0.020; -9.08%) | 0.195 → 0.203 (+0.007; +3.72%) | 0.206 → 0.201 (-0.004; -2.15%) |
| Input / response | 17,849.33 → 17,542.50 (-306.83; -1.72%) | 18,383.40 → 18,435.40 (+52.00; +0.28%) | 19,415.67 → 19,422.62 (+6.96; +0.04%) |

#### Subtotals

| Metric | Accepted pairs only | All attempted pairs | Median paired change (accepted) | Median paired change (attempted) |
| --- | --- | --- | --- | --- |
| Provider input | 145,465 → 127,262 (-18,203; -12.51%) | 261,959 → 282,643 (+20,684; +7.90%) | -17.10% | +0.28% |
| Cached input | 125,696 → 108,672 (-17,024; -13.54%) | 228,864 → 255,872 (+27,008; +11.80%) | -18.98% | +0.64% |
| Uncached input | 19,769 → 18,590 (-1,179; -5.96%) | 33,095 → 26,771 (-6,324; -19.11%) | -6.80% | -11.43% |
| Reasoning output | 82 → 0 (-82; -100.00%) | 200 → 12 (-188; -94.00%) | -100.00% | -100.00% |
| Total output | 836 → 553 (-283; -33.85%) | 1,496 → 1,119 (-377; -25.20%) | -32.75% | -14.24% |
| Completed responses | 8 → 7 (-1; -12.50%) | 14 → 15 (+1; +7.14%) | -16.67% | +0.00% |
| Native tool calls | 11 → 10 (-1; -9.09%) | 26 → 26 (+0; +0.00%) | -17.86% | +6.67% |
| Observed retrieval calls | 9 → 9 (+0; +0.00%) | 14 → 13 (-1; -7.14%) | -8.33% | -20.00% |
| Observed compactions | 0 → 0 (+0; n/a) | 0 → 0 (+0; n/a) | n/a | n/a |
| Native CLI time | 39.208 → 28.765 (-10.442; -26.63%) | 67.603 → 60.004 (-7.599; -11.24%) | -28.30% | -11.60% |
| Setup through CLI exit | 39.471 → 28.885 (-10.587; -26.82%) | 67.928 → 60.179 (-7.749; -11.41%) | -28.43% | -11.56% |
| Container end-to-end | 41.893 → 29.892 (-12.002; -28.65%) | 70.823 → 61.669 (-9.154; -12.93%) | -29.65% | -11.00% |
| Observer time | 0.411 → 0.399 (-0.012; -3.00%) | 0.617 → 0.601 (-0.017; -2.72%) | -2.68% | -2.15% |
| Input / response | 18,183.12 → 18,180.29 (-2.84; -0.02%) | 18,711.36 → 18,842.87 (+131.51; +0.70%) | -0.72% | +0.04% |

The predeclared decision required four accepted pairs, ≥10% reduction
in total and median paired input, no aggregate rise in uncached input,
responses, calls or CLI/container time, and no unexplained individual
input rise above 20%. Mandatory correctness, tracing, verification and
security gates took precedence. Neither subtotal qualifies. In particular,
the wiring input rose 33.38%; the accepted subtotal is not a task-class
replication. Reasoning output is diagnostic, not a passing criterion.

Using High as reference, the accepted input change (−18,203) splits into
−18,183 from response count and −20 from average input per response. The
ordinary lookup supplied all net savings; alias cost 260 more at the
same count. Wiring's +38,887 splits into +38,831 from two more responses
and +56 from input per response. Across attempts, +20,684 splits into
+18,711 from count and +1,973 from average. These are identities, not
causal explanations. Timings exclude manual review and idle gaps; retrieval
counts cover recognized native items, and zero recorded compactions does
not establish zero hidden compactions.

Instrumentation note (Research 8): the ordinary pair supplied all of the
accepted input saving, and its only oracle is tied to fixture `f8389b0`,
which is not in this repository. That result cannot be rerun here. Alias
has two frozen oracles: the runner's `TASKS` table expects exactly
`worker.retry_backoff`, while the Research 7 patch accepts the two parts
separately. The Research 7 verdict is unchanged.

### Adaptive Reasoning Allocation closeout

**Closed — continue prospective observation only.** No field qualified for
live research or adoption. Keep the research sequence, Configuration C,
models, reasoning effort and installed settings unchanged. [Research 7](#native-reasoning-effort)
retains its original measurements, acceptance criteria and **incomplete**
verdict. Its historical High/Medium contrast is not the later RA01 baseline.

**RA01 remains deferred.** Its scope is a native Medium/Low comparison on
standalone, bounded, exact-answer read-only tasks at the ordinary Codex model.
Embedded lookups in edits or deployments do not qualify. On Codex 0.177.1,
both settings resolved locally for `gpt-6.2-sol` without inference; that did
not establish provider-effective effort. The corrected observer passed offline
replay of the historical false rejection without accepting the original run.
The maintained runner's version pin and workspace-write entry point did not
qualify for this experiment's current-client, read-only scope. No runnable
manifest or live treatment was staged.

The [cross-workspace screen](RA01-READINESS.md#cross-workspace-follow-up)
deduplicated **336 retained local rollouts** started in a 30-day window across
client versions. Of the **27** started on 0.177.1, two used VS Code, 12 were
optimization or research, and **13** were ordinary interactive CLI workflows.
Only **one of those 13** qualified: the file-history lookup also found in the
repository-only screen. The comparable rollouts spanned December 11–15,
not 30 days of comparable activity. This retrospective sample does not
establish prospective workload frequency or credible 90-day payback.

The [reassessment](ADAPTIVE-REASONING-REASSESSMENT.md#what-the-cohort-establishes)
reused those 13 workflows without a new discovery sweep. Token Profiler and
unique native response records reconciled **28,560,611 cumulative input**
(**27,396,480 cache reads**, **1,164,131 uncached**), **445 completed responses**,
**403 top-level tool calls joined to results**, and **24,216 recorded reasoning
tokens** (all 445 responses reported the counter, including zeros). The 42
completed user turns were not independent tasks, and tool result records do
not prove success or count nested operations. Work outside
RA01 accounted for **99.75%** of input; three workflows accounted for **62.9%**.
With **95.9%** of input read from cache, cumulative input is not fresh-token
spend. The short cohort had one model and effort setting and no matched
alternative or verified downstream engineering-time gain.

Planning, editing, diagnosis, verification and continuation were distinguishable
in selected workflows, but usage could be joined to turns, not reliably to
finer phases. Long gaps did not attest native resume or cache expiry. Cost
concentration identifies where to look; a native control and a plausible
counterfactual identify a potential opportunity. Demonstrated avoidable work
requires independent evidence that the alternative preserves the required
outcome and verification. No measured workload met that bar for an effort
change. RA02, RA04 and RA05 can pose independent questions without a successful
RA01 result, but none qualified for a change in sequence.

| Field | Evidence that could justify reopening |
|---|---|
| RA01 — native effort | Measured eligible frequency and credible payback for the unchanged standalone read-only class, plus a version-matched, read-only launch path with equivalent capabilities and authoritative verification/usage evidence. |
| RA02 — complexity | A recurring matched task contrast with an independently validated intake-visible distinction, such as competing runtime routes at fixed obligations, and a viable net gain after classification and misrouting costs. |
| RA03 — model interaction | A validated workload and one alternative model with equivalent capabilities and permissions on the same surface, measured eligible frequency and plausible payback. A matched effort bridge needs its own justification beyond the model-only comparison. |
| RA04 — context and lifecycle | Recurring, material continuation cost plausibly addressable by effort, matched history and required evidence, and observable native settings, cache and recovery costs. Long gaps alone are insufficient. |
| RA05 — phase allocation | A recurring decision boundary recognizable before the outcome, attributable rework an effort change could plausibly address, and qualified native transitions with a credible gain over fixed staged and ordinary unsplit work. |
| RA06 — bounded delegation | A recurring, costly decision separable from the parent's tracing and verification, a native read-only boundary, independently checkable evidence and joinable parent/child usage. The benefit must exceed handoff, duplicate work and parent confirmation costs. |

These are separate entry conditions, not research assignments. Reopen only
through the [opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate),
with attributable ordinary evidence, measured prevalence and credible net
benefit over the full workflow. Evidence from ordinary engineering remains
eligible for the [existing diagnostic process](OPTIMIZATION-OPERATIONS.md#from-observation-to-decision);
there is no scheduled review, implementation backlog or benchmark authorization.
The [research plan](ADAPTIVE-REASONING-PLAN.md), [RA01 readiness report](RA01-READINESS.md)
and [reassessment](ADAPTIVE-REASONING-REASSESSMENT.md) retain detailed methods,
thresholds and case evidence as research artifacts.

### Research 8: read-only fixed overhead

Research 8 assessed the fixed costs of read-only sessions without changing
any default; only six Codex provider calls ran. In archived read-only
sessions, the fixed starting context was about 94–98% of input per
response (fit at g = 600; 97–99% at the measured g = 271).

On pinned Codex 0.172.0 with the Research 7 configuration, first-response
input fell 17,375.5 → 15,034.5 (−2,341) with multi-agent tools and goals
off, and to 11,612 (−5,764) with apps and web search also off. Repeats
agreed within 0.02%. But the default prefix arrived 13,952 cached (80%) in
every new session, while each trimmed variant arrived uncached, including
an identical repeat 0.4 s later. That is about +11.6k uncached per new
session, more than the token saving below about five responses. The `??`
pilot stopped at Stage 0.

With egress blocked, pinned Codex waited 5.1 s at exit for an analytics
flush; `analytics.enabled=false` removed it (5.095 → 0.048 s). The wait
appears only with blocked egress; production exit time is unmeasured.
Shell rounds (+10.6 ms Codex, +9.9 ms Claude), Claude startup (0.57 s) and
Claude's removable read-only context (1,873 local tokens) stayed below
their gates.

### CA04 — Core within-session cache feasibility

**FAIL — stopped at the tool-evidence equivalence gate.** One matched pair on
Codex 0.174.0 showed that a cold Core first response can be followed by a warm
second response. The reversed pair did not qualify, so the experiment did not
establish the required replicated result. This was an evidence-equivalence
failure, not a cache miss or a wrong final answer.

CA03b distinguished first requests in separate sessions, as tested by
Research 8, from later requests in the same native session. In its 12 saved
local engineering turns (179 responses), all 12 Full sessions read cache on
response two, including the four that started cold. If Core recovered on
response two, the local-size projection saved 182,498 weighted input tokens
(2.12% at W=5), with 8/12 workflows breaking even at their existing response
counts. One extra fully cold response reversed the aggregate gain. This was
the reason to test recovery on response two, not to revisit cross-session
affinity or test workflow performance.

**Frozen protocol.** Fresh native `codex exec --json` sessions on the
existing ChatGPT route, with `gpt-6.2-sol` / Medium / default tier, full access
and approval `never` in both arms. The order was Full → Core, then Core →
Full. Core used only `-c agents.enabled=false --disable goals`. No-turn
`config/read` and feature inspection confirmed only those two settings
changed and `multi_agent_v2` was off. Saved offers confirmed the removal of
collaboration and nested Goals, with web, image viewing and generation,
MCP/Apps discovery and Ponytail retained. The fixture required one exact
local `cat` and a verbatim final answer independently checked against the
file. The gate required two completed responses per session, equivalent
model-facing tool evidence, a cache read on each second response, at least
10% less Core first input in both pairs, at most 128 additional Core uncached
tokens on response two in either pair, and at least one cold Core first
response followed by recovery. The budget was four sessions, eight intended
responses and a 120,000 observed-input stop ceiling, not a hard provider cap
between responses.

| Pair / arm | Response | Input | Cached | Uncached | Cache read | Output / reasoning | Gap from previous response | Native action and verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 / Full | 1 | 11,727 | 0 | 11,727 | 0% | 57 / 0 | — | One `exec` → `cat`; exact stdout |
| 1 / Full | 2 | 11,830 | 11,648 | 182 | 98.46% | 26 / 0 | 7.702 s | No tool; exact final answer, warm |
| 1 / Core | 1 | 9,598 | 0 | 9,598 | 0% | 112 / 36 | — | One `exec` → `cat`; equivalent stdout-only result |
| 1 / Core | 2 | 9,756 | 9,600 | 156 | 98.40% | 26 / 0 | 7.969 s | No tool; exact final answer, warm; pair passed |
| 2 / Core | 1 | 9,598 | 0 | 9,598 | 0% | 66 / 0 | — | One `exec` → `cat`; model-facing result failed equivalence |
| 2 / Core | 2 | 9,742 | 9,600 | 142 | 98.54% | 26 / 0 | 8.434 s | No tool; exact final answer, warm; unpaired |
| 2 / Full | — | — | — | — | — | — | — | Not launched after the mandatory failure |

Pair 1 Core minus Full: first input **−2,129 (−18.15%)**, all uncached;
second input **−2,074**, comprising **−2,048 cached and −26 uncached**.
Second-response cache-read share fell 0.06 percentage points, and the gap
increased 0.267 s. The tool results delivered identical stdout, with normal
timing metadata; wrapper login mode differed and Core emitted a commentary
message, not another tool action or completed response.

In pair 2 Core, the underlying command again produced identical stdout and
exited zero. This time the Code Mode call printed the entire shell result
object, adding a chunk ID, elapsed time, exit status and token count to the
evidence for response two. The exact answer and cache read do not repair
that mismatch. The failure was observable after the native turn completed.
No retry, substitution, priming or later gate followed. The local observer
initially flagged pair 1 commentary and the shell wrapper as extra work;
native message phases, the single command event and the actual result
resolved those flags without relaxing the model-facing evidence gate.

All six unique response IDs reconcile with native turn, thread and CLI
totals and Token Profiler: **62,251 input** (30,848 cached; 31,403 uncached),
**313 output**, including **36 reasoning tokens**. The private record at
`~/.local/state/ca04-codex-cache-pjvgx24b/` retains the protocol, per-response
IDs and timings, projected preflight, native CLI exports and checks;
`SHA256SUMS` digest
`bc291f3f08faa72034e9ddd62dbfe7f0a8489b72290d50fb55f8d2367049d50b`.
The matched result is a narrow observation, not approval to rescale CA03b's
economic projections or start integration. Configuration C, installed
profiles, `??` and all previous research verdicts are unchanged.

### Production eligibility and secondary accounting

The decision-layer screens used different populations. DL01 required
ordinary completed production with contemporaneous effective C evidence;
none qualified. DL02 used 13 completed C-policy parent turns in one repo,
including research engineering: 679 native commands, 48 other action
items and 355 recorded responses. Its 10% wrong-route screen was
inconclusive. DL03 accepted 20 completed policy-matched turns in two repos
without effective CLI provenance. These cannot replace DL01's empty cohort
or be pooled with the runtime corpus.

The separate sealed runtime manifest had zero primary and 20 secondary
turns (nine Codex sessions in one repository); four ordinary engineering
turns lacked contemporaneous effective tool provenance. Its **551**
unique responses reconciled with native turn and thread counters on all
20 turns. Usage: **54,298,504 total input** (**53,079,040 cached**,
**1,219,464 uncached**) and **225,153 output**. None of the responses was
classified for avoidability. There were 1,371 native items and 531
logged results; seven reported clipping, without demonstrated missing
required evidence. Exact linkage was **0/1,371 native item → wrapper** and
**0/531 wrapper → model response**. No production reduction was estimated.

### Native runtime optimization closeout

**CLOSED — no new operational candidate qualifies for adoption.** The
accepted Stages 0–2 category reassessment found a practical Runtime
optimization plateau under the current constraints and available evidence.
Configuration C, installed profiles and the Research 7 effort decision
remain unchanged. The reassessment supersedes the planning methodology,
not the historical measurements, gates or verdicts below. Neither assessment
ran inference, accessed credentials, changed profiles or applied a treatment.
Stages 3–6 were not authorized. In the original assessment, the four
installed Smart Read modules matched the maintained control, with no C.1
renderer adoption.

#### Operational provenance, not performance work

The baseline was `328c38fa9e521d7d27a3d7396aae76ebf352d1e6`, macOS 26.7.3
ARM64, Codex 0.172.0 and Claude Code 2.1.332. Disk state is not effective
runtime state. The [inventory](INVENTORY.md#agent-runtimes) records the
profiles and saved permissions; the archived phase report retains the
redacted matrix, content fingerprints and fixture details.

At reassessment, the inspected shell resolved `/opt/homebrew/bin/codex`
through the Homebrew **0.173.0** symlink and Claude through its native
**2.1.332** symlink. This identifies the installed paths, not the binaries
or settings loaded by active sessions. The savings and native deferral
evidence below remain scoped to their historical versions. Both Codex
homes still saved High with the automatic skill catalog off; their base
prompt resolved to the same default-home file. The configured prompts,
both Codex global policies and the installed Bash wrapper matched source.
The wrapper's `??` deliberately requests `gpt-6-sol` / Medium, read-only
and approval `never`. The full installer's Medium setting is a write
default, not evidence of what an ordinary launcher loaded.

| Observation | Separate operational disposition |
|---|---|
| Both Codex homes saved `gpt-6.2-sol` / High / `default` tier; full setup writes Medium in the default home. Default CLI recorded High in 25 sampled turns and Medium in four; Orca CLI recorded Medium in 24. Neither populated a tier field. Two Orca exec turns recorded `gpt-6-sol` / Medium, consistent with but not proven to be `??`. Claude saved Medium with no model pin; the inventory's signed-out finding was not rechecked. | Verify intended launch configuration before any separate maintenance. A disposable Codex `config/read` confirmed CLI-over-file precedence, not the cause of observed differences or provider-effective effort. |
| Both installed Codex Feedback `SessionEnd` entries specified 10 s; the maintained installer sets 3 s to respect the client cap. The separate idle SessionEnd entry already specified 3 s. | Registration drift for separate maintenance; no measured delay or lost event attributable to it. |
| Full setup does not own or synchronize Orca's home. Its configured base prompt resolved to the default Codex home's matching file. The original checkout had an explicit trust entry; the experiment did not. | Preserve the ownership and cross-home dependency in maintenance decisions. An absent trust entry does not resolve effective trust. |
| The sourced Bash wrapper conditionally adds Claude's replacement prompt; direct CLI and the IDE do not inherit the Bash injection. A credential-free argv stub confirmed the wrapper/direct distinction. | Intentional launch-mode difference, not proof that the modes are interchangeable. The [installation notes](TOOLCHAIN.md#configuration-and-refresh) describe the snapshot-flag edge case. |

#### Startup and local process footprint

The disposable Codex prompt diagnostic serialized seven items (48,716 B).
Each owned body appeared once: global policy 5,182 B, scoped policy 372 B,
and custom base 1,766 B. A separate skill-catalog toggle exposed the
fixture description when enabled but never the body; its local tool item
was 23,135 B in either arm. Automatic skill catalogs were already off in
both installed Codex homes. This is local assembly, not provider payload or retained
context. Claude's 7,013-token Research 8 wrapper/print mock is an
`o200k_base` estimate, not host exposure or Anthropic usage; the 1,873-token
removal control removed capabilities and did not establish a workload with
equivalent behavior.

| Disposable host path | Wall median / p95 (ms) | Median CPU (ms) | Median peak RSS (MiB) |
|---|---:|---:|---:|
| `true` / Python `-c pass` | 32.4 / 60.5 · 55.3 / 89.3 | 0 · 0 | 1.2 · 12.7 |
| Codex / Claude `--version` | 42.3 / 44.5 · 43.3 / 68.1 | 0 · 0 | 19.9 · 25.7 |
| Claude `--help` | 88.3 / 118.0 | 50 | 100.9 |
| Codex `debug prompt-input` | 151.3 / 164.3 | 70 | 68.8 |
| Codex app-server RPC initialize / stdin EOF to exit | 53.9 / 60.0 · 3.8 / 3.8 | 10 total | 57.0 |
| Codex quota handler / Claude status formatter | 64.1 / 123.1 · 61.1 / 92.0 | 10 · 10 | 15.8 · 15.2 |
| Codex / Claude idle Stop worker, empty transcript | 80.7 / 98.0 · 82.1 / 239.8 | 30 · 20 | 25.5 · 25.5 |

Eight fresh processes per row after a warm-up, warm page cache, CPU
rounded to 10 ms and nearest-rank p95 equal to the maximum. RPC readiness
is not TUI, exec, or connector readiness. One first-home RPC probe created
73 files in the disposable Codex home; zero reported block I/O operations
did not measure transferred bytes. Wrapper/Orca timing, full child counts,
cold start and production critical-path cost were not isolated. The prior
blocked-egress analytics delay remains a fixture result, not a production
saving. Do not sum hook timings as foreground wall time.

The pinned Codex resolver and matching cached catalog indicate
`code_mode_only` for the saved model; ordinary search-eligible schemas can
defer. Neither disk settings nor that catalog establish actual tool
offers, invocation or eager connector initialization. Claude tool search
was configured; connector entitlements, eager schemas and initialization
costs were not measured. Retained Feedback metadata matched three sampled
sessions, including all six compactions, but did not establish dispatch of
idle, quota or Ponytail hooks, or connector invocation. No connector was
activated.

#### Lifecycle and cache accounting

This is **a separate mixed-purpose accounting sample**, not a representative
production workload or an extension of the earlier sealed 551-response
cohort. No ordinary turns qualified with attested mode, task class and
effective settings; the inspected Claude project tree had no usage traces.
The phase report freezes the bounded selection: eight newest nonempty
active rollouts considered per Codex home (at most 8 MB each, modified
before 2026-12-01 UTC), then up to four pinned-version CLI/exec files per
home with modern usage and balanced completed turns. Three default and
four Orca sessions qualified for accounting. The Token Profiler rollout
reader and usage arithmetic reconciled deduplicated response IDs to
cumulative thread usage in all seven sessions and to native turn totals
in 50 of 55 completed turns; five had no modern usage record.

| Coverage | Responses | Cumulative input | Cached input | Uncached input | Output |
|---|---:|---:|---:|---:|---:|
| Three default CLI sessions | 566 | 65,304,658 | 64,146,304 | 1,158,354 | 351,297 |
| Two Orca CLI sessions | 240 | 30,391,180 | 29,636,992 | 754,188 | 89,830 |
| Two Orca exec sessions | 5 | 61,750 | 32,128 | 29,622 | 326 |
| **Accounting total** | **811** | **95,757,588** | **93,815,424** | **1,942,164** | **441,453** |

These are provider-reported counts; Codex uncached input is total minus
cache read, not a separate cache-creation or billing measure. Native
`compaction_response_id` joined six distinct responses in two default
sessions: **941,692 input** (937,088 cached, 4,604 uncached) and 14,213
output. They are already included in the table: **0.98%** of accounting
input and **0.74%** of responses (1.44% and 1.06% in default CLI alone).
The join does not measure hidden operations, follow-on rewarming or
rereads, and it does not demonstrate removable compaction.

Nine inter-response gaps exceeded 30 minutes. Following calls used
**282,544 uncached input** (**14.55%** of sampled uncached input); three
read less than half their input from cache. Two of seven first responses
read less than half. Gap timestamps are not verified resumes or cache
expiry. Prefix identity and settings transitions were not attested, and
no share of this cost was tied to a supported control. Research 8's warm
default and cold trimmed prefixes remain separate, stronger evidence about
that particular prefix change, not a treatment effect for this sample.

#### Final workstream decisions and handoffs

These are the original Phase 0–2 decisions.

| Workstream | Final decision |
|---|---|
| R01 · Provenance | **Audit only.** Disk differences and offline CLI precedence verified; not a treatment baseline or a performance intervention. |
| R02 · Native startup | **No-go.** No independently removable redundant content with equivalent behavior. Persistent composition transfers to Policy. |
| R03 · Capability footprint | **Inconclusive; no candidate.** Later [integration audit](#integration-optimization-closeout) observed initialization and deferred namespaces but established no adoption-worthy savings. |
| R04 · Lifecycle | **No-go for measured compaction; unresolved for idle/fork.** Direct compaction cost was below the screen and not shown avoidable. See the separate [lifecycle closeout](#lifecycle-optimization-closeout) for idle, detached inference and recovery. |
| R05 · Cache | **Inconclusive; no candidate.** Long-gap association is not causal or controllable evidence; no warmup or default change justified. |
| R06 · Process overhead | **No-go.** No recurring removable foreground cost or production critical-path contribution established. |
| R07 · Native modes | **No-go.** No faster equivalent mode established for prompt, permissions, capability, persistence and verification. |
| R08 · Model/effort | **Deferred, unchanged.** Retain [Research 7](#native-reasoning-effort); do not reopen the effort decision. |

These transfers preserve questions, not active work or authorization:

| Category | Carry forward from this assessment |
|---|---|
| **Lifecycle** | Use the linked compactions as direct-cost accounting only. The seven-session audit found no attributable checkpoint/pitstop or detached inference. A state-file screen found 57 checkpoint snapshots and 52 end logs but no Claude successful-idle-fork renewal marker in Nov 24–30 UTC; that does not identify triggers or measure inference. Future evidence would have to join parent/child usage without double counting and account for summary generation, restored context, rereads, recovery and handoff with equivalent state and final checks. |
| **Integration** | The [integration closeout](#integration-optimization-closeout) resolved part of the exposure question. Effective connector offers and authorization, startup cost and attributable provider savings remain unproven. |
| **Policy** | The [Policy closeout](#policy-footprint-optimization-closeout) verified base replacement, owned instruction composition and precedence in disposable default and Orca-shaped Codex launches. This does not establish effective production composition, retention or provider usage. |

#### Category-specific Runtime reassessment

Runtime's job is equivalent native execution and session continuity with
minimal startup, execution and recovery overhead. The prospective
[Runtime targets](OPTIMIZATION-TARGETS.md#runtime) call for both 20% and
100 ms saved to equivalent readiness for a startup proposal, or an
initial context reduction of at least 10% as a screen for cache-aware net
benefit for a context proposal. Preserve required capabilities, permissions
and verification, with equivalent recovery and no unexplained material
cache or latency-tail regressions. A component gain (L1) does not imply
integration eligibility (L2) or a workflow gain (L3). Model-facing and
continuity changes require L3 before adoption.

| Workstream / candidate | L1 · Component | L2 · Integration | L3 · Workflow | Final disposition |
|---|---|---|---|---|
| R01 · Configuration | Owned composition and CLI-over-file precedence verified in disposable probes; saved settings, prompt paths and wrapper wiring corroborated on disk. | No defective ordinary launch resolution demonstrated. Feedback timeout and Claude snapshot-flag handling remain Lifecycle and Installation/launcher maintenance, respectively. | Not evaluated; disk checks do not attest session-effective settings. | **Maintenance only.** Preserve installer and launcher ownership boundaries. |
| R02 · Owned startup context | No duplicate owned body in the fixture. Codex automatic skill catalog suppression was already in place in both homes. | No justified additional equivalent reduction. | Not evaluated; further model-visible changes would require it. | **Closed; retain existing suppression.** |
| R02/R03 · Research 8 fixed context | First-response input fell **13.47%** with agents and goals off and **33.17%** with apps and web search also off. Cache-read fell from **13,952 to zero** in both arms; uncached input increased by **11,611** and **8,188.5** tokens respectively from **3,423.5**. | Size screen passed; capability equivalence and cache-aware net benefit not established. | Required, not run; the distinct `??` pilot stopped at Stage 0. | **Preserve L1 only; no trimmed profile.** |
| R03 · Native schema deferral | On the inspected Codex **0.172.0** Standard `gpt-6.2-sol` resolver/catalog route, ordinary search-eligible schemas already deferred; omitting `direct` removed zero additional eligible schemas. | Additional removal unsubstantiated: actual eager offers, initialization cost and discovery/permission parity unknown. Claude Tool Search was configured, not dispatch-verified. | Not evaluated; changed offers would require it. | **Retain existing controls.** Host `code_index` retirement scope unchanged. |
| R04 · Compaction and recovery | Direct compaction usage reconciled; no avoidable share or recovery speedup demonstrated. | Equivalent recovered state and full continuation cost unverified. Ephemeral mode would remove required persistence and disrupt usage reconciliation. | Required for a continuity change; not evaluated. | **Direct compaction removal closed; recovery evidence insufficient.** |
| R05 · Cache churn | Long-gap usage is an association, not a measured removable cost. | No matched prefixes, supported churn control or cache-aware net benefit. | Required for a model-facing or continuity change; not evaluated. | **Insufficient evidence of controllable waste.** |
| R06 · Blocked-egress exit | Median last-response-to-exit time fell **5.095 s → 0.048 s** with `analytics.enabled=false` in the archived pinned-Codex timing arm. | Verified measurement control for that fixture only. The maintained [generic runner](hooks/benchmark.py) does not apply it; ordinary production exit savings and analytics trade-offs are unverified. | No workflow gain claimed from the fixture measurement. | **Preserve the fixture control; no global or installed-profile activation.** |
| R06 · General startup and process work | Host probes establish baselines, not savings to equivalent readiness. No recurring redundant launch was proven. | No material, attributable removable delay in supported ordinary modes. | No workflow result. | **General startup optimization closed.** |
| R07 · Native mode substitution | Claude Code **2.1.332** `--bare` reduced mock launch-to-first-request median **508 → 324 ms** (**184 ms; 36.2%**), crossing the revised numerical startup screen. | Fails functional equivalence: skips normal discovery, including hooks and `CLAUDE.md`. Codex remote timing excluded app-server initialization; no faster equivalent mode established. | Required for mode substitution; not evaluated. | **Closed.** The original Claude client-side saving of **205 ms** still misses the historical **500 ms** gate. |
| R08 · Reasoning effort | CLI effort resolution and scoped latency/usage trade-offs measured; provider-effective effort unknown. | Incomplete engineering and workload coverage; no shared-default candidate. | Frozen gate not met; observer correction does not retroactively accept wiring, and the final pair was not attempted. | **Previous reasoning-effort decision remains valid.** |

Exact treatments and timings are preserved at
`364c371:research/08-read-only-overhead/`. The [Configuration C closeout](#configuration-c-opportunity-closeout)
did not establish avoidable polling or login-shell launches, and the
[architecture review](#e-architectural-and-observability-conclusions) did not
establish comprehensive native mediation. These are not active work.
Representative equivalent readiness, positive cache-aware context savings,
session-effective provenance, redundant-launch coverage, equivalent
recovery, and ordinary latency/cache tails remain unverified. Zero proven
redundant launches is not proof of zero redundancy. No existing control
counts as a new gain, and no candidate advances to implementation or live
workflow evaluation.

### Lifecycle optimization closeout

**Closed — no adoption.** The study screened owned lifecycle hooks and the
Claude formatter for mechanically avoidable work without losing recovery,
warning freshness or diagnostics. Baseline:
`328c38fa9e521d7d27a3d7396aae76ebf352d1e6`; macOS arm64, Codex 0.172.0,
Claude Code 2.1.332 and Python 3.13.18. Configuration C and installed
profiles remain unchanged. The retrieval guard remains disabled and
unregistered. No runtime candidate passed; nothing was installed and no
live inference ran.

The [inventory](INVENTORY.md#lifecycle-extensions) maps the registrations.
Idle Stop runs asynchronously in both clients, with a detached worker in
Claude; Codex SessionEnd also detaches a worker. Stop can arm at ≥45k
Codex / ≥85k Claude, poll for intervening activity, and fork a headless
summary near cache expiry. Failure or host oversleep can yield local excerpts
instead; SessionEnd can also save excerpts without a fork. Prompt guards
and post-edit hooks run synchronously. Feedback launches Python before scope
filtering; eligible paths need Git root validation before SQLite retention
and append. Codex scans the rollout tail backward for quota warnings, while
Claude starts one Python formatter that uses only stdin. Its output is UI text.

**Synthetic replay, not native critical-path overhead.** Thirty alternating
pairs per path compared direct subprocess execution against Python startup
with synthetic inputs, warm filesystem caches and egress denied. Elapsed
time includes process launch and pipe I/O, not native hook scheduling or
model work. Configured timeouts are not timings.

| Direct replay path | Median elapsed (ms) | p95 elapsed (ms) |
|---|---:|---:|
| Idle Codex prompt guard, small fixture | 65.03 | 67.78 |
| Idle Codex Stop below threshold | 65.71 | 74.45 |
| Feedback, accepted event | 123.46 | 193.59 |
| Feedback, discarded out-of-scope event | 70.24 | 106.61 |
| Feedback, imposed exclusive SQLite lock | 422.16 | 660.55 |
| Codex quota warning below threshold | 55.35 | 75.88 |
| Claude status line, unchanged input | 54.32 | 72.06 |

Fake time on a successful idle Stop produced 27/54 polling wakeups and
29/56 transcript tail reads for Codex/Claude respectively (Claude's 1 h
case), plus one full read per client. Those counts do not measure CPU time
or native fork frequency.

**Historical metadata, not production timing.** In the bounded seven-day
screen the local Feedback database retained **18,798 Codex events across
96 session IDs** (including 9,074 tool starts and 9,090 tool completions);
it also retained eight Claude SessionEnd rows. Rows are not dispatch counts:
they omit rejected events and do not establish retries or coverage. Saved
checkpoint and version artifacts confirm some idle activity, but do not
identify its causes or prove a child was launched. Codex clone discovery
listed hooks without dispatch or trust transfer. A disposable Claude
loopback control recorded SessionStart, UserPromptSubmit and SessionEnd;
it did not establish interactive Stop or status refresh behavior. There
was no representative ordinary-session denominator or attributable native
critical-path cost. Sampled Codex response IDs reconciled to parent-profile
totals, not lifecycle charges. Actual child launches, completions and
consumption are unknown, not zero; no child usage could be joined by native
identity, and no net cost through continuation was established. Retained
event counts were not extrapolated into latency savings.

| Work package | Decision and reason |
|---|---|
| Idle checkpoints | **INCONCLUSIVE.** Replayed duplicate Stops could launch twice, but actual redundant frequency, equivalent recovery state and child cost were not established. Removing the second Codex prompt scan could miss a setting change; a between-scan update produced a block the first snapshot alone would miss. |
| Feedback collection | **REJECTED.** Import ablation showed no repeatable reduction. Early rejection already avoids SQLite; lexical containment cannot replace Git root validation. Combining expiry and append changes failure atomicity. No removable bottleneck preserving equivalent behavior was demonstrated. |
| Codex quota warning | **REJECTED in the measured scope.** The latest usable snapshot was usually near the end (observed final suffix median 1,129 bytes, max 7,211; not at dispatch). Marker-based skipping or caching could miss quota reset, rotation or context changes. |
| Claude status line | **REJECTED.** Startup dominated replay; unchanged input added a paired median 6.85 ms over the startup control. A cache would not avoid launch, and no equivalent native replacement was justified. |

**Verification.** The baseline lifecycle, configuration and Feedback suite
passed **146 tests**. The extended suite ran **174 tests with one failure**:
the `gpt-4` token-count case needed an uncached tokenizer vocabulary with
network access denied. Offline controls checked idle cancellation and
fallback, settings changes between scans, quota reset and rollout rotation,
status output and collector retention/lock diagnostics. They did not verify
live fork summary quality, actual dispatch prevalence or production savings.

**Deferred observations, not a backlog.** Actual checkpoint child usage,
proven redundant native checkpoints and net cost through idle and
continuation remain unmeasured. The necessity and activation scope of
continuous Feedback, and native ways to avoid process startup with equivalent
behavior, are separate open questions. Reopen only on materially new evidence
that passes the [opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate):
for example, attributable ordinary-session costs with equivalent recovery,
or a supported native replacement that preserves functionality. This does
not authorize new instrumentation or changes to activation.

The full report and exact reproduction commands are preserved at
`4ffb767d2f767a2906d9afd4519db9daa447bdc7:ai/LIFECYCLE-OPTIMIZATION.md`
under `archive/lifecycle-optimization`. To read the commands without
running them, use
`git show archive/lifecycle-optimization:ai/LIFECYCLE-OPTIMIZATION.md`.
The [preserved evidence](#preserved-evidence) lists the private replay archive
and frozen plan checksum; retained source records can age out.

#### Lifecycle V2 — activation and registration closeout

**No performance adoption.** The reassessment used maintained Configuration C
at `7112659ce2417b88edc68e21ad8eec8bbd703284` on macOS arm64, Codex
0.172.0 (default and Orca homes) and Claude Code 2.1.332. A local gain
does not need provider-token savings, but the Lifecycle targets still need
attributable cost or demonstrated redundant inference. No material new evidence
reopens idle transcript reuse, Feedback imports or transaction consolidation,
quota/status caching, guard restoration or new runtime infrastructure.
Retain existing scope rejection and deduplication, idle recovery and freshness
checks, quota suppression and native Codex status fields.

| Candidate | Opportunity verdict | L1 component / L2 integration / L3 workflow |
|---|---|---|
| LC01 · Feedback activation | **No-go; retain continuous collection.** The ≥20% material automatic-overhead target has no supported ordinary-task denominator or net-benefit estimate. | Removing a registration removes its launch path; material gain inconclusive / coverage loss not accepted and break-even unknown / not evaluated; no workflow claim. |
| LC02 · Codex Feedback SessionEnd | **Maintenance only.** Correct the declaration, not the effective deadline. | Drift and correction verified / disposable native equivalence passed; active rollout not authorized / inapplicable: effective deadline, dispatch and collected metadata unchanged in the verified scope. |
| LC03 · Native pre-dispatch scope | **No-go.** No equivalent control or measured recurring material out-of-scope overhead. | No equivalent mechanism / not eligible / not applicable to the equivalent local-only change proposed. |
| LC04 · Idle polling and reads | **Deferred** pending evidence of material avoidable work with equivalent freshness and recovery. | Inconclusive / not eligible / not needed for a proven equivalent local change. |
| LC05 · Redundant idle inference | **Deferred** pending native duplicate evidence and linked usage through continuation. | Inconclusive / not eligible / required for a summary or restored-context change, not evaluated. |

The inspected user-level Feedback handlers were scoped to the original checkout,
not the experiment worktree. They could still launch in either: Python checks
the incoming working directory and canonical Git root after dispatch. Opting in
a research worktree changes which rows are accepted, not which sessions launch
the registered handlers. Disabling or removing all owned handlers in a profile
would avoid those launches while off; investigation-only collection would need
an activation window or isolated profile, and reactivation has setup and trust
costs. The full installer restores registration for its invoking checkout in
the default homes; it does not manage Orca. No installed native matcher was
shown to preserve the existing per-event Git scope across nested and linked
worktrees.

Manual native-trace scans remain useful for recorded tool activity and failures,
but do not replace hook-backed `report` or `analyze/propose --hooks`:
permission requests, collector gaps, session and turn boundaries, subagent and
compaction events, and supported hook failure and correlation fields would no
longer be collected in disabled scopes. Existing rows are not deleted by
removal and remain subject to the seven-day reporting window. Neither retained
rows nor direct subprocess timings determine native dispatch or task blocking.

**LC02 verification.** Both Codex copies had the owned Feedback handler at
`session_end:1:0`, declared at 10 s; idle SessionEnd was already 3 s.
Changing only that field to 3 s left all 24 native discovery entries in each
copy identical, including ordering, normalized hashes and the 3 s effective
timeout. It removed the clamp warning; the verified inverse edit restored
the original bytes, mode and warning. The stale installed installer's merge
restored 10 s in memory; the maintained installer declares 3 s. Claude's 10 s
Feedback entry matches its maintained declaration and is out of scope.

With network denied and no credentials or copied trust, a separate Git fixture
using the installed collector wrote no row before approval. After approving
only that fixture's freshly discovered native hash, app-server thread start
and unsubscribe wrote one session-end row each at 10 s, 3 s and rollback to
10 s, with the same hash. No model turn was requested. This verifies the
maintenance procedure, not dispatch in active profiles. At that point, repair
required approval and the stale installer was a separate convergence concern.
No profile was changed. The [later check](#remaining-optimization-recovery)
found that both profiles and the installed installer had already converged.
The sanitized verification record is in the annotated Git tag
`archive/lifecycle-optimization-v2`; the original archive is unchanged.

### Configuration C opportunity closeout

**Keep C.** None of these native Codex Standard-speed reviews qualified an
efficiency treatment. The production screen still has zero turns with
contemporaneous effective C provenance. The closest whole-task baseline is
the two accepted Research 7 C-High controls: Codex 0.172.0, `gpt-6.2-sol`,
locally resolved High, no client tier override, C at `73597ac`, cold lexical
caches and isolated workspace permissions that denied credential paths.
Provider-effective effort and routing are unknown. The two C+ V2 C controls
corroborate fixture accounting, but their live tier was not retained. They
are not independent repository replication and are not pooled with Research
7 or the separate Medium-effort, read-only `??` launcher.

| Read-only baseline | Completed native command items | Completed model rounds | Container end-to-end | Provider input | Uncached input |
|---|---:|---:|---:|---:|---:|
| Research 7 C-High (exact lookup and alias trace) | 11 | 8 | 41.893 s | 145,465 | 19,769 |
| C+ V2 C (behavior and exact lookup; corroboration) | 8 | 6 | 36.046 s | 108,551 | 9,479 |

Command items do not enumerate wrappers and nested actions. Wall time
includes setup and observation, not manual review or queue time. For
**each** opportunity below, all five treatment effects remain open and
unknown: completed native calls, completed model rounds, end-to-end
latency, cumulative provider input, and uncached input. Observed component
counts and proven-removal counts are not whole-task effects. To reopen,
require authorized evidence of recurring waste across independent
repositories and read-only task classes, a supported control, and a credible
path to at least 10% median paired improvement on the primary metric without
aggregate regression in the other four or loss of correctness, verification,
or permissions. Each entry adds its own evidence requirement.

#### Smart Read cache reuse

**Insufficient evidence.** The relevant baseline is the actual native
`??` launcher (Codex 0.172.0, `gpt-6-sol`, Medium, local Standard,
read-only, approvals never), with installed Smart Read 0.2.0.dev0 matching
`322e529`. There were zero eligible whole tasks or searches with cache
provenance; hits, rebuild frequency, and latency are unknown. A warm lexical
index still requires a writable lock. Lock denial can trigger an in-memory
build, but the installed CLI in the launcher probe failed before reaching
cache selection. In a separate native read-only control, SQLite `mode=ro`
could not open the observed WAL database without sidecars. Applying
`immutable=1` to the live cache would bypass change detection, not make it a
safe snapshot. Reopen on launcher-linked, critical-path timings that show
repeated builds despite a valid readable snapshot of the same permitted
source view, plus a cheaper write-free validation path that preserves ranking,
evidence coverage, and denial and fallback behavior.

#### Verified Smart Read startup fix (not cache reuse)

Under the actual `??` launcher, installed `smart-read search --help` exited
1: import-time temporary-directory discovery failed before argument parsing.
The launcher itself exited 0 after returning the diagnostic answer.
`a2a39cf` defers that discovery to usage logging and `gain`, leaving cache
selection unchanged. Under the same launcher, a command-only `PYTHONPATH`
pointing at the fixed source let both help and a scoped lexical search exit
0; the search returned the `read_current` definition. No database or lock
was present before or after, and the backend was not observed. This verifies
startup availability in the tested launcher, not reuse or an efficiency
gain. This probe used `research/smart-read-cache` and did not replace the
installed package. See [DEP-09](#dep-09-packaged-startup-verification)
for the later source integration and artifact verification.

#### Terminal polling

**Insufficient evidence.** In the Research 7 baseline, zero jobs could be
joined from launch and yield through wait and completion to an otherwise
avoidable response (11 command items, eight responses; V2 has the same
linkage gap). Zero proven removable calls or rounds does not establish a
zero rate. The native outer launch default applies only to omitted outer
yields in Code Mode; outer cell waits and nested terminal launch/polls have
separate arguments and bounds. Raising the terminal maximum does not raise
a short poll.

**Correction to the preserved polling report:** the
[0.172.0 resolver](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/tools/mod.rs#L64-L84)
uses the model's tool mode before local feature flags. The matching cached
`gpt-6.2-sol` entry resolves to `code_mode_only` in the inspected profile,
despite both flags being off. The offline config probe did not establish
Direct mode or that the outer launch default was inactive there. The
historical controls' live tool mode is unknown. This correction does not
make the outer default reach an explicit yield, cell wait or terminal poll.
Reopen with linked job and response IDs, wait arguments, and readiness
timings showing recurring avoidable rounds and a bounded control at the
layer that yielded, with output, exit status, progress and cancellation intact.

#### Startup instructions

**Insufficient evidence.** Five read-only `debug prompt-input` probes on
0.172.0 across two repositories found zero extra copies among 11 owned body
occurrences. The selected home's symlink yielded one shared policy; the
model prompt and the `ai/`-scoped file were distinct. On disk the selected
profile requested High/Standard; recorded TUI turns showed Medium with no
tier field. The no-inference probes were not `??` or matched task runs, and
local assembly does not measure provider input. Research 7 provides scale
only. Reopen on a contemporaneous exact repeat with credible provider-input
impact and a single-copy control that preserves ordering, nested overrides,
and rules for contributors without the global policy.

#### Tool schema deferral

**Insufficient evidence.** The inspected 0.172.0 Standard profile resolved
`gpt-6.2-sol` to a search-capable `code_mode_only` route. Ordinary
search-eligible MCP and app tools already defer; omitting `direct` removes
zero additional schemas on that path and does not remove eager nested
definitions. Neither Research 7 control nor either V2 control retained
initial offers or exercised connector-required work. Residual eager payload
size, prevalence, readiness, and provider cost are unknown. Reopen with
sanitized, version- and mode-matched offers linked to usage that show a
material, usually unused direct payload. Prove that only the intended
payload disappears and that discovery, fallback, access, approvals and
denials still work at a net provider-input gain.

#### Earlier leads: login shells and ephemeral rollouts

- **Login-shell bypass — insufficient evidence.** In the baselines above,
  `-lc` appeared in 7/11 Research 7 and 8/8 V2 command items, but zero of
  19 were proven removable startup events. Shell snapshotting can already
  execute nominal login requests as non-login. `allow_login_shell=false`
  defaults omitted login to non-login and rejects explicit login requests;
  this is not a measurement of time saved. Reopen on material, attributable
  startup or snapshot time on the critical path, net of recovery, with
  unchanged executable resolution, source evidence, exit status and
  permissions.
- **Ephemeral rollouts — blocked by current constraints.** All four
  baseline controls depended on saved rollouts. `--ephemeral` omits session
  persistence, not inference or all writes. Persistence cost was not
  isolated, and this would break the existing response-ID/Token Profiler
  reconciliation and native resume. Reopen for genuinely disposable tasks
  only with material measured critical-path I/O and a supported native way
  to keep independent verification and per-response usage without
  equivalent capture overhead.

### Integration optimization closeout

**Closed at M3; no treatment.** The owner confirmed that host `code_index`
is used exclusively for repositories scheduled for retirement. Its bounded
mechanical follow-up is canceled: do not benchmark, optimize or disable it
ahead of that retirement. This is a scope decision, not a failed experiment.
Keep Configuration C, existing profiles and model/effort, navigation and
verification capabilities, and the required Ponytail review.

**Baseline (2026-12-01 UTC).** On macOS ARM64 at revision `328c38f`,
Codex 0.172.0 resolved through the Homebrew cask and Claude Code 2.1.332
through its native binary. Default Codex and Orca's `CODEX_HOME` both set
`gpt-6.2-sol` / High; default Claude set Medium without pinning a model.
The Bash wrapper applies the repository's Claude system prompt; direct
launch does not. No named Codex profile files or root project overrides
were found in the inspected scope. Redacted settings projection digests:
`6bdad1307b38` for both Codex homes, `5ecd00e2c26f` for Claude.
[Codex's tagged loader](https://raw.githubusercontent.com/openai/codex/rust-v0.172.0/codex-rs/config/src/loader/README.md)
and [Claude settings precedence](https://code.claude.com/docs/en/settings)
allow higher-priority overrides. Hosted tools, account entitlements and
managed overlays are separate from the inspected settings.

**Observed footprint.** Saved Codex logs recorded one successful `code_index`
handshake and one `codex_apps` handshake in each home (peers reported 1.30.0
and 0.1.0, respectively; these aren't package pins). Default Codex logged
nine uncached index catalog checks across five threads: five omitted it
while pending and four referenced catalog use while waiting. Orca logged
one unlinked prewarm check that omitted it while pending. These aren't
startup counts or timings. Both homes configure the unpinned index via
`zsh -lc` / `uvx`, with `--project-path "$PWD"` and a 30 s startup
timeout. Index/watcher work, CPU/I/O/RSS and critical-path latency weren't
measured. A process-name snapshot did not identify an index process at
that instant. No live listing, matched startup pair or connector call
was run; native status queries can initiate connections or health checks.

| Local projection; `token-count` / `o200k_base` | Observed size or delta | Coverage and limits |
|---|---|---|
| First full deferred namespace map | 386–438 tokens | Nine saved Codex threads; compact, sorted JSON of the whole map, not full schemas or provider requests |
| Omit only `code_index` in the saved map | 6 tokens (under 2%) | Present initially in 8/9; zero delta in the other map. The audit session separately registered 14 index tool names; dispatch was not tested. |
| Omit Apps in the saved map | 370–421 tokens | Nine namespaces in each map; 166 app tools registered separately in the audit session. GitHub accounted for 27 tokens where present (5/6 default, 0/3 Orca), included in the Apps total. No separate GitHub handshake or dispatch route established. |
| Ponytail full rules block | 2,860 bytes / 639 tokens | Identical in 9/9 Codex developer messages, SHA-256 prefix `93503191224a`, excluding the codebase map and other instructions; no measured hook cost or Claude equivalent. |

The [tagged world-state builder](https://raw.githubusercontent.com/openai/codex/rust-v0.172.0/codex-rs/core/src/session/world_state.rs)
records deferred namespaces, not eager schemas or retained context. Native
search already defers eligible MCP/App tools. The
[tagged Codex schema](https://raw.githubusercontent.com/openai/codex/rust-v0.172.0/codex-rs/core/config.schema.json)
offers plugin/server/app controls, surface omissions and cached-catalog
readiness, but none was shown to save provider input or preserve supported
workflows after a change. Empty-home schema generation with network denied
confirmed the installed introspection interface, not effective offers.
Claude user settings enable Tool Search and had no explicit MCP entries or
MCP denies in the inspected scope. [Claude's native search](https://code.claude.com/docs/en/mcp)
depends on its model/provider; turning it off can make schemas eager.
Local server denials or connector opt-out are distinct from account
disconnect, and bare-name permission denial doesn't prove skipped
initialization. Actual Claude connector, Atlassian and Tool Search state
was not observed.

**Use and parity.** In the 30-day window ending 2026-12-01 09:11:10 UTC,
the audit selected one latest completed root turn per qualifying rollout
(up to 15 per Codex home), independently of tool outcomes. Of 30 reviewed,
nine qualified: seven edit/test, one investigation, one specialized.
No eligible Claude project trace was found. No named completed integration
or discovery item or matched call/result pair was found in the nine;
hidden or unrecorded dispatch remains unknown. The 113 unique response IDs
reported 10,731,407 input (10,530,816 cached; 200,591 uncached) and 37,703
output tokens, without integration attribution. This is a small sample, not
proof that a capability is redundant. C's lexical lookup, ast-grep and
local LSP cover overlapping navigation needs, but index freshness, scope,
untracked files, symbol identity, negative results and error parity
weren't established. Local Git is not equivalent to GitHub PR/issue
operations or Atlassian access. As the [Policy closeout](#policy-footprint-optimization-closeout)
confirms, Ponytail's startup rules add design-order and regression/self-check
guidance beyond shared tracing and verification; opt-in review is separate.

| Integration | Final decision |
|---|---|
| Host `code_index` | **OUT OF SCOPE — planned workload retirement.** Still enabled in both inspected Codex homes. No benchmark, optimization or premature removal. |
| Ponytail | **RETAIN.** Version 5.3.3 was cached in all three homes with six skills, including opt-in review. No removable duplication preserving both policy and review was demonstrated. |
| Codex Apps | **DEFER.** Bundled plugin enabled in both Codex homes (0.1.3 cache); native deferred discovery already limits initial exposure. The local delta did not establish adoption-worthy savings. |
| GitHub | **RETAIN.** Curated plugin enabled (cache `d416fd5a`); specialized PR/issue work remains relevant. A namespace under Apps does not prove two equivalent callable paths. |
| Claude account connectors | **DEFER.** Effective offers, authorization and dispatch, including Atlassian, were not verified. |
| Claude Tool Search | **RETAIN.** No measured discovery overhead justified changing the current deferral setting. |
| Disabled integrations | **CLOSED.** No matching startup events or initial namespaces for the five disabled stdio integrations: shadcn, Playwright, code-review-graph, node_repl and computer-use. Sites and document control still appeared through Apps, not proof that their disabled local plugins ran. Preserve explicit UI workflows. |

The local screen was at least 500 tokens or 5% of a comparable observed
catalog or policy footprint, or at least 100 ms and 10% matched startup
improvement, or measured recurring waste against a preset resource budget.
The footprints that cleared a local threshold showed neither safe removal
nor net workflow benefit. Reopen only for a continuing workload with
version- and mode-matched evidence of material, attributable waste, a
supported control, and independent checks that preserve permissions,
discovery and explicit workflows. Provider savings need matched provider
evidence, not extrapolation from local tokens. These are evidence
conditions, not authorization. No M4–M6 work, inference, credential access,
configuration changes or new tooling followed.

#### Prospective category reassessment

**INT-01: closed; no recovery or adoption.** The [Integration targets](OPTIMIZATION-TARGETS.md#integration)
are alternatives for new candidates: at least 10% or 500 tokens less comparable
model-facing footprint with material net benefit; at least 10% and 100 ms less
initialization latency; or a material reduction in unnecessary idle CPU, RSS or
I/O against predeclared absolute and relative budgets, with measured frequency.
The M0–M3 screen and verdicts above stand.

**L1 — Component:** Native deferral already covers ordinary eligible tools in the
[inspected Codex route](#tool-schema-deferral): omitting
`direct` removes zero additional eligible schemas there. Preserve disabled local
registrations and explicit UI activation. Recorded footprints and handshakes
describe the baseline; map omissions are projections. [Research 8](#research-8-read-only-fixed-overhead)
measured a bundled prefix reduction that lost cache warmth, not an isolated Apps
gain. No integration implementation was rejected solely for insufficient global
provider-token savings; there is no verified gain to recover.

**L2 — Integration:** No candidate passes the [opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate).
The controls above do not establish a safely removable Apps subset, duplicate
callable GitHub routes, separable Ponytail activation, or effective Claude account
offers. Tool Search disablement risks eager schemas; disabled local integrations
showed no removable overhead. Residual eager exposure, continuing-workload
prevalence, readiness and idle costs are unknown. Expected savings cannot yet
be weighed against implementation, verification and maintenance costs. Any future
candidate must preserve required capabilities, discovery, explicit invocation,
permissions, approvals and denials, cancellation, fallback and engineering correctness.

**L3 — Workflow:** No new workflow gain was established or evaluated. A future
model-visible or behavioral change needs replicated matched workflow evidence. Independent
mechanical gains need no global provider-token reduction when unchanged model
inputs, tool behavior and runtime paths demonstrate that L3 does not apply.
Keep Configuration C and existing integration settings; `code_index` retirement
is separate maintenance requiring confirmation and authorization.

### Policy footprint optimization closeout

**NO-GO at M3 under the current configuration and available evidence.**
No material, controllable reduction preserved Configuration C's obligations.
The audit used Codex 0.172.0 and Claude Code 2.1.332 on macOS arm64, starting
from maintained revision `fa44d25191a3806966be840caf0c3c2b79300041`.
No treatment, benchmark or installation followed.

| Component | Local tokens | Loading scope |
|---|---:|---|
| Shared policy | 1,000 | Global discovery in the selected client home |
| Codex custom base | 301 | Configured replacement for the native base |
| Claude custom base | 334 | Conditional replacement by the sourced Bash wrapper; not injected by direct CLI or IDE launch |
| Project policy | 73 per mirror | Native project discovery in the applicable directory scope |
| Ponytail startup rules | 639 | Conditional startup contribution; excludes the map and other additions |
| Navigation skill | 856 | On demand, not part of the startup policy |

In disposable default and Orca-shaped Codex probes, the custom developer
base and global user policy appeared once each at the repo root. Launching
in `ai/` appended one project policy after the global text; Orca's symlink
did not add another copy. A CLI base-path override replaced the configured
base; a scoped `AGENTS.override.md` shadowed that directory's `AGENTS.md`
without removing the global policy. No accidental duplicate injection was
demonstrated in the inspected Codex paths. Claude wrapper arguments were
verified, but production Claude and IDE composition and occurrence counts
were not; the Codex results do not apply to them.

**Existing mechanical optimization, not a new implementation.** In the
Codex fixture, the custom base replaced the native base: **5,059 → 301**
local tokens (**94.05%** less). Joining the base and framed global-policy
text items gave **6,073 → 1,315** (**78.35%** less). These are local
`o200k_base` counts for selected text, not total context or demonstrated
provider-input reductions. Neither semantic nor engineering-quality
equivalence to the native base was established.

| Rejected opportunity | Finding |
|---|---|
| Accidental duplicate loading | Zero demonstrated removable tokens. |
| Project instruction mirrors | Distinct scope and cross-client parity obligations; hypothetical duplicate loading was unverified. |
| Base-prompt deduplication | The 85–90-token cuts tested in local projections would lose distinct obligations, including safe shell quoting and secret handling. |
| Ponytail startup removal | Material footprint, but would lose distinct engineering guidance; see the [Integration closeout](#integration-optimization-closeout). |
| Further shared-policy compression | No material safe reduction established. The global policy retains bounded routing, runtime and untracked caller coverage, authorization and final-state required checks. |

No candidate met both **200 tokens and 10%** of the comparable local
footprint while preserving obligations. Wording overlap did not establish
equivalent authority, scope or behavior. The Runtime and Integration
findings above and the [Installation wrapper finding](TOOLCHAIN.md#configuration-and-refresh)
are evidence handovers, not authorization to change settings or reopen
investigations.

#### Claude wrapper composition reassessment

**Policy optimization closed at its practical plateau.** The historical
footprint NO-GO stands. The [revised Policy target](OPTIMIZATION-TARGETS.md#policy)
requires both **10% and 200 local tokens** removed from comparable persistent
owned instructions, or a correction of proven incorrect composition with no
token-saving quota. Either path must preserve engineering obligations,
authority, scope, precedence, explicit choices, permissions and supported
launches without introducing duplication or conflicts. The independently
measured Codex reductions above remain bounded L1 footprint results, not
proof of equivalent engineering outcomes or lower provider input.

The wrapper defect was confirmed, but implementation stopped at the
complexity gate. Installation owns the wrapper; Policy owns the selection
contract. This is one finding, not a corrective improvement in either category.

On maintained baseline `ce669344878d6c7ff3ac230df48e7ca7c3b3e3c6`, the
sourced Bash wrapper still suppresses its configured replacement on
`--system-prompt-snapshot off`. It forwards just that option and its value
where it should prepend `--system-prompt-file "$prompt"` once. The installed
shell copy matched, and the Installation verification change did not alter
the wrapper. A disposable argv fixture met 13 of 20 frozen assertions.
The seven failures covered snapshot selection (including resume argv and
an invalid value), a positional after `--`, and flag-like append and tool
operands. Native validation still rejected the invalid snapshot value.
All **22 existing installation tests** passed in the same assessment; they
do not assert the full prompt-selection contract.

Network-denied diagnostics on Claude Code 2.1.332 confirmed why an exact
name match plus a delimiter check is insufficient. After `--verbose`,
`--system-prompt-file` is an option; after `--tools` or
`--append-system-prompt` it can be an operand. Even `--` can be an operand:
with `--append-system-prompt --`, a following replacement file option is
still parsed. On installed 2.1.323 and 2.1.330, narrower diagnostics
confirmed the tools-operand case and that a replacement file plus snapshot
`off` reaches file validation. Unconditional injection is not equivalent: native
parsing still processes a file option alongside an explicit text option.
The [native flag contract](https://code.claude.com/docs/en/cli-reference#system-prompt-flags)
allows replacement and append in the same launch and treats snapshot reuse
separately. No supported fallback-only replacement was found.

- **L1 — Component:** baseline defect verified. No correction passed the
  entry gate: recognizing actual options across supported invocations
  would require the wrapper to duplicate unrelated native option grammar
  and keep it synchronized across releases. No partial fix was landed.
- **L2 — Integration:** baseline parser behavior verified only. The probes
  did not establish resolved model-facing composition or resume, continue
  and fork persistence. Direct CLI and IDE paths, shell wiring, permissions
  and dependencies are unchanged by the documentation-only result.
- **L3 — Workflow:** not run. A future fix that restores the custom base on
  the affected path would change model-facing instructions where native
  Claude renders a fresh prompt. Before shared adoption, separately
  authorize replicated matched native runs on affected launches. Gate on
  engineering correctness, caller and dependency tracing, required
  final-state verification and security; report total and cached/uncached
  input, responses, tool calls and latency as secondary metrics.

Keep Configuration C and installed profiles unchanged. No candidate was
implemented, adopted or deployed, and no inference ran. Production
frequency and impact are unknown. Reopen only if materially new evidence
establishes one of the following; none is an active research item:

- A supported native fallback-only system-prompt configuration.
- A supported native way to determine parsed replacement intent without
  duplicating the option grammar.
- A deliberately narrower wrapper contract explicitly approved by its owner.
- Demonstrated operational consequences sufficient to justify a more complex
  correction.

### Skill optimization closeout

**NO-GO — closed at M4. No material, controllable optimization was demonstrated.**
Keep Configuration C and the existing skill architecture. No M5–M7
implementation or benchmarking followed. The audit started from
`ceca5e54f82bd38c1f8e5d5dd4206a87e38b2bbb` in a clean isolated worktree on
2026-12-01. Codex 0.172.0 and Claude Code
2.1.332 matched the inventory; Orca selected a separate Codex home and no
Claude override was set. The installer owns four shared trees in both default
homes and the separate handoff files. Retrieval-only refresh owns navigation
and UI in the selected destinations, not the other contents of those homes.
All inspected managed trees and handoff files matched source.

#### Installed, discovered and advertised are different

Codex `skills/list` used disposable copies of the local and shared roots
(no plugin/account overlays). Claude's credential-free startup log counted
eight personal skills and two legacy commands before connectivity blocked
the UI. The table identifies those files from the roots and differential
probes; it is not a captured Claude command menu. Sizes are full UTF-8
instruction files (front matter included), bytes / local tiktoken 0.14.0
`o200k_base` tokens; hashes are SHA-256 prefixes.

| Entry | Bytes / tokens; hash | Discovery and activation boundary |
|---|---|---|
| natural-article | 1,708 / 312; `4aeeb7f4f705` | Both default homes; direct read or selected workflow, no reference tree. |
| navigation-retrieval | 4,209 / 856; `e055560fd758` | Both Codex homes and Claude; optional when the route is unfamiliar, then read only the relevant reference. |
| md-to-html | 8,376 / 1,546; `91c80edde19f` | Both default homes; explicit only by Codex agent policy and Claude front matter. |
| ui-engineering | 6,627 / 1,292; `0615fd244296` | All three homes; same explicit-only controls. |
| pick-ui-library | 4,699 / 1,159; `db10dc6b2a0c` | Standalone unmanaged copy in both defaults; also a byte-identical nested tree in all three. Codex default listed both paths as enabled user entries, Orca only the nested path. Claude's count dropped when the standalone copy was removed, not when the nested one was removed; the standalone declares user-only activation in Claude. No Codex winner for a bare same-name invocation was attested. |
| checkpoint / pitstop | Codex 550 / 115, 1,104 / 227; Claude 478 / 101, 270 / 66 | Shared `~/.agents/skills` in both Codex profiles; two Claude legacy entries. User-facing handoffs; native registration does not prove policy enforcement or dispatch. |
| emil-design-eng / investigation / orchestration | `cdbfe467e6c9` / `aeb04a74d35d` / `0a781637d8c9` | First two: matching unmanaged files in both defaults. Orchestration: shared Codex root and a Claude symlink to the same tree, not three independent bodies. |
| adaptive-context-hierarchy / brainstorming / writing-plans | Source only | Absent from the inspected roots and probes. |
| Native and plugin skills | Outside installer tree ownership | Both Codex probes also listed six system skills; Claude logged 32 bundled and one builtin-plugin skill before any model-facing render. Ponytail has six cached 5.3.3 skill trees per home and enabled settings; Claude registers 5.3.3 (five older versions are on disk only). Effective plugin/account and IDE offers were not reproduced. |

Codex listed **17 entries / 16 names** in the default shape and **12 / 12**
in Orca, including system skills. `debug prompt-input` rendered **0 B /
0 catalog tokens** in both at `skills.include_instructions=false`. Turning
the catalog on as a diagnostic control rendered 5,118 B / 1,188 tokens
(default) and 3,992 B / 944 (Orca), with descriptions/paths, not bodies.
Removing just the standalone duplicate in that control saved 229 B /
57 tokens (4.8%); removing just the nested copy saved 255 B / 62 tokens
(5.2%). A per-path enable flag affected only the selected path in native
discovery. Plain diagnostic text mentioning a skill did not inject its
body; this is not the native interactive mention workflow.
The [pinned Codex schema](https://raw.githubusercontent.com/openai/codex/rust-v0.172.0/codex-rs/core/config.schema.json)
defines the saved 2,000-token cap for the **catalog**, not explicit bodies.
Claude's 8,000-character budget and native off/user-only overrides were on
disk. [Claude's skill documentation](https://code.claude.com/docs/en/skills)
distinguishes descriptions from procedure injection and user-only entry
points. Connectivity blocked rendering or activating them in the offline
probe. No provider request, effective decision context or provider saving
was measured by these diagnostics.

#### Loaded content and mechanical work

The existing design already separates catalog metadata, on-demand
procedures, task-specific references and executable helpers. Installing or
discovering a file does not load it; loading a procedure does not execute
its helper or prove that the content was sent to the provider or retained
for later decisions.

The 30-day screen ended 2026-12-01 10:29 UTC. It froze the latest completed
root CLI/exec turn per matching pinned Codex rollout, newest first, capped
at ten per home and 16 MiB per file. Four default and ten Orca turns matched;
none established ordinary-task and contemporaneous effective skill-setting
provenance. The active Claude project tree had no recent matching log.
This secondary sample is not a replacement production cohort.
Its 167 usage-recorded Codex responses totaled 15,788,893 input (15,214,208
cached), with no skill attribution. In the frozen turns, seven native
call/result pairs mentioned a skill path. Four separate turns returned a
matching natural-article span (6,828 B / 1,248 local tokens in total);
one review result matched (5,142 B / 1,265 tokens). Navigation and
md-to-html path hits did not establish complete loads. No counted explicit
syntax marker, exact same-turn reload, or attested mechanical skill-helper
invocation was found. Result spans exclude terminal whitespace; programmatic
results don't uniquely identify child operations or join to provider
requests. No unnecessary skill-related model-response round was
independently established. Zero observed repeats and missing Claude
records do not establish that repeat loading or skill use never occurs.

| Workflow | Existing deterministic boundary and what must stay |
|---|---|
| Navigation / writing | Navigation selects among four references (924–6,091 B / 169–1,234 tokens each) and uses existing search/LSP commands once the route and inputs are known. Its overlap with shared policy is not evidence of redundant loads. Natural-article has no second reference; its authoring and verification require judgment. |
| Markdown to HTML | The adapter maps a trusted approved shell and ordered sibling sources to a fresh bundle, validates preservation and copies assets. The adapter and figure guides are 902 and 1,933 tokens, respectively; neither replaces the other. The static checker takes explicit page/snapshot paths; browser checks need the expected shell and Chromium. Figure meaning, fidelity, screenshots, accessibility and recovery from unsupported inputs cannot be replaced by static validation. |
| UI / library lookup | The UI setup and design template are conditional; load the pinned picker only when reuse cannot meet a concrete need. Lookup after selection is already local; deciding compatibility and inspecting rendered UI still require judgment. The project-adapted Playwright/axe starter checks the actual route; it isn't evidence of visual or interaction coverage by itself. |
| Handoff | Claude pitstop already expands one local helper call using the requested session; Codex documents that same call after the ID is known. Resume enforces project scope and freshness and reports misses. Checkpoint writing and recovery still require a faithful summary; neither guessing an ID nor bypassing stale-state checks is equivalent. |

#### Final opportunity-gate decisions

| Workstream | Verdict and evidence |
|---|---|
| Persistent catalog optimization | **Already optimized in inspected Codex profiles.** Zero removable startup catalog tokens; even the catalog-enabled controls missed both the 10% and 100-token thresholds. |
| Duplicate skill discovery | **No demonstrated material benefit.** Confirmed at discovery, not as material runtime cost or provider input. |
| On-demand content compression | **No-go under available evidence.** No observed safe removal met both 15% and 100 tokens. |
| Reference loading | **Inconclusive.** No exact redundant reload observed; moving content can add reads. |
| Deterministic procedure optimization | **No justified candidate.** Existing scripts cover their specified operations. No verified repeat or avoidable response, denominator for the 20% operation screen, or matched evidence for the 20% and 100 ms latency screen. |
| Installation hygiene | **Maintenance only.** No staleness attributable to a maintained installation was established. |
| Claude effective exposure | **Unverified.** Loader counts are not a rendered catalog, native activation or provider consumption. |
| Overall | **Closed at M4.** Reopening requires materially new evidence that passes the [opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate). |

#### Maintenance observations and verification limits

The unmanaged standalone picker, unverified ownership of unmanaged skills
and the default/Orca inventory differences are operational observations,
not savings. Leave both roots intact: hiding nested entries globally
would remove Orca's only discovered picker. Missing `markdown_it` blocked
conversion; effective Claude exposure and browser/accessibility workflows
were not exercised. None of these observations is an active research item,
and no cleanup of installed skills or dependency installation was done.

The strict install smoke passed **50 checks** and `ai.test_llm` passed
**56 tests**. Credential-free discovery and catalog probes passed within
the exercised scope, using disposable homes with network denial checked
against a local listener. The static checker passed the design reference
and rejected malformed SVG, a missing page and an edit outside figure
bodies. The optional browser checker passed syntax only. These checks do
not establish native dispatch, full conversion, browser accessibility or
provider behavior. No active profiles changed and no inference ran. See
[Preserved evidence](#preserved-evidence) for the frozen plan, measurements
and archive checksums.

#### Category-specific reassessment

**CLOSED — no demonstrated functional defect or material optimization
candidate. Retain the existing skill architecture and Configuration C.**
M4 already applied substantially category-specific efficiency criteria.
Applying the revised L1/L2/L3 methodology revealed no isolated performance
improvement worth recovering and no new performance candidate. The M4
performance no-go is unchanged.

The functional-readiness assessment took about three minutes at maintained
baseline `a3cdfb7ca0cdd12bc00c5748460a91e821eae9c5`. It reused archived evidence
and checksum-matched fixtures without repeating any historical performance
measurement.

| Package | Result |
|---|---|
| SK01 — Markdown-to-HTML | **BLOCKED.** The documented Python prerequisite `markdown_it` was unavailable in Python 3.13.18. The installer has no established obligation to provide it, and the available single-lesson fixture does not establish the ordered collection contract. No conversion ran, so no defect was demonstrated and no correction is justified. |
| SK02 — Picker invocation | **INCONCLUSIVE.** Archived evidence confirms duplicate discovery in default Codex and only the nested entry in Orca. Direct access to the nested reference was verified; native same-name resolution was not. The inspected Codex 0.173.0 interface did not establish a supported credential-free invocation diagnostic. No registration, discovery or ownership change is justified. |
| SK03 — UI/HTML verification | **VERIFIED for the selected static controls; BLOCKED for browser and axe.** The static checker accepted the design reference (one SVG, exit 0) and rejected the archived fixture without an SVG description (exit 1). The browser checker passed syntax validation with Node 26.13.1. Chrome 158.0.8127.107 exited with status 21 before rendering when the restricted environment denied its local profile socket. Playwright and axe dependencies and an applicable project fixture were unavailable. No incorrect acceptance or rejection was demonstrated. |

**L1:** Partial baseline functional verification; no implementation improvement.
**L2:** No candidate eligible for integration. **L3:** Not performed; no workflow
improvement claimed. Existing optimizations are retained and no implementation
candidate qualified. These results do not establish complete correctness.

Actual skill usage frequency was not established. Conversion, native picker
dispatch, browser rendering, interactions and automated accessibility remain
unverified. These are limitations, not active research work. One guard-calibration
command attempted a TCP connection to a reserved TEST-NET address and was
interrupted. No connection was observed; packet emission was not verified.
No inference or account access occurred. See [Preserved evidence](#preserved-evidence)
for the archived plan and browser startup log. Reopen only with materially
new evidence that passes the opportunity gate.

### Diagnostics optimization closeout

**Closed — keep Configuration C.** Diagnostics has reached a practical
optimization plateau under the tested conditions. The D01–D05 screen found
no material contract-preserving performance candidate. It stopped before
implementation: baseline cost is not removable overhead, and there was no
before/after comparison, provider-input saving or ordinary-agent latency
improvement. D06 is a verified isolated coverage improvement, not an
operational change. Integration is deferred.

The baseline was maintained Configuration C at
`9823f0cbd56ed89b61d1200f9a0e3ac05f56ab98`: Darwin 25.6.0 arm64, Codex
0.172.0 (Homebrew), Claude Code 2.1.332 (local install), Python 3.13.18,
SQLite 3.54.1 and tiktoken 0.14.0. Installed Token Profiler 1.4.0,
Token Count and Claude formatter scripts matched source, as did the
Agent Feedback 0.1.0 runtime modules in the uv tool environment. The
profiler, scanner and reports are manual diagnostics; the retrieval
benchmark also invokes the profiler separately from ordinary agent work.
Saved exec and print exports are opt-in inputs; optional Codex rollout
capture was unset in the inspected shell.

The network-denied replay used fixed accounting and stdin fixtures, a
saved exec fixture, synthetic export sizes and a disposable 19,000-row
SQLite database. Three bounded private Codex files (2,630 to 7,784,291
bytes) supplemented the fixtures; no eligible default Claude transcript
was found for that sample. The table shows wall time in ms: ten fresh
processes per workload with a warm filesystem cache, and ten in-process
runs reusing loaded modules and the in-memory encoding. The archived
results retain ranges, CPU, peak RSS and logical read counts.

| Workload | Fresh median / p95 | Warm median |
| --- | ---: | ---: |
| Python startup control | 47.0 / 70.8 | — |
| Profiler, mixed/duplicate Codex usage fixture | 193.3 / 213.3 | 0.97 |
| Profiler, Claude fixture with subagent | 229.5 / 275.9 | 1.19 |
| Profiler `sessions`, three saved Codex files | 355.4 / 492.6 | 127.39 |
| Feedback transcript scan, three saved files | 233.4 / 240.2 | 122.81 |
| Feedback saved export, fixture supplied twice | 73.0 / 100.3 | 1.73 |
| Feedback report, populated DB | 168.8 / 177.0 | 63.48 |
| Feedback accepted collector, populated DB | 142.8 / 151.1 | 43.45 |
| Claude full status and warning | 50.7 / 52.9 | 0.010 |
| Token Count, 11-byte text | 166.4 / 170.2 | 0.084 |

The manual screen required 100 ms of removable work per representative
invocation or a demonstrated material I/O or memory bottleneck on a
regularly used workload. Automatic paths needed 0.5 s per observed typical
task or at least 5% with material absolute diagnostic CPU or blocking
cost. Unknown frequency required a clearly material per-dispatch
opportunity. No workstream cleared the gate.

| Workstream | Decision and evidence |
| --- | --- |
| D01 · Token Profiler | **No material contract-preserving opportunity.** Line-by-line analysis already separates modern response-ID accounting from legacy counters and deduplicates Claude assistant usage. The Codex format preflight added 37 lines (0.28 ms profiled) across the three files; the entire instruction-add path took 0.61 ms. Skipping attribution in list/rank modes would have to preserve shared accounting, title/context, subagent and error behavior; no small equivalent change was shown. Initialization dominated the small fixtures. |
| D02 · Agent Feedback | **No material scan/report opportunity; automatic task impact inconclusive.** The saved scan already shares Git identity lookup by working directory; all 702 synthesized-envelope normalizations cost about 13 ms profiled. The report decodes rows in sequence, and expiry uses the time index. Collection already filters scope before SQLite and deduplicates stable IDs where available; merging expiry and append would change failure behavior. The inspected Codex homes each had ten Feedback registrations and Claude had eleven. The retained snapshot (19,362 Codex rows, eight Claude) is not a dispatch count or a native blocking-time measurement. |
| D03 · Status line | **No material formatter opportunity; native task impact inconclusive.** Startup dominated the Claude replay. The formatter reads one JSON stdin document and launches no child; no periodic interval was configured, and actual refresh frequency and signed-in workload are unknown. Both inspected Codex homes used six native status fields and a separate quota hook. |
| D04 · Native records | **No material opportunity in the exercised scope.** The export scanner streams JSONL and stops early on duplicate thread IDs; the twice-supplied fixture produced one session. Generated 1 MiB and 100 MiB exports took 71.3 and 252.4 ms median fresh, with both at 23.2 MiB median RSS. These were sparse synthetic records, not evidence of a regularly used large-export bottleneck. Benchmark observer behavior was not changed. |
| D05 · Token Count | **No material opportunity for exact counting.** Ten cache-present fresh probes measured 10.07 ms median to import tiktoken and 103.46 ms to build `o200k_base` (102.44–106.04 ms). The build is required for the measured nonempty count; help and empty/error paths did not justify a change. |

**Operational maintenance, not an optimization result.** The installed
Feedback hook installer predates the maintained Codex `SessionEnd`
deadline change. Both inspected Codex registrations specified 10 s;
the maintained installer sets 3 s for that event. This is configuration
drift for Installation and Lifecycle, not measured delay or evidence of
lost events. Nothing was reinstalled or reconfigured.

**Verification.** The offline run recorded **117 passed, one failed**:
`token-count -m gpt-4` needed the unavailable `cl100k_base` vocabulary
under network denial. Independent fixture assertions and compilation
passed. Physical I/O, live dispatch, blocking time and provider
consumption were not measured. The original report is pinned at
`632f6528136c35a8695377b72b63f439e8c5c7c6:ai/DIAGNOSTICS-OPTIMIZATION.md`;
see [Preserved evidence](#preserved-evidence) for its archive and checksums.

#### Category-specific reassessment

Diagnostics owns accurate accounting, diagnostic coverage and consumer
compatibility, with efficient manual processing, low automatic overhead and
reliable operation. The [category targets](OPTIMIZATION-TARGETS.md#diagnostics)
are prospective alternatives: at least 20% and 100 ms off representative
manual processing, at least 0.5 s off observed native blocking per affected
task, at least 20% lower peak RSS for a material large-trace bottleneck, or
an independently verified accounting, coverage or reliability gain against
a declared denominator. No provider-input saving is required for mechanical
improvements. D01–D05 retain their original thresholds and verdicts. Manual
frequency, actual dispatch frequency and native blocking cost, physical I/O,
representative dense traces and effective profile behavior remain unverified.

[RT02](#production-eligibility-and-secondary-accounting) reconciled 551/551
completed response records and 54,298,504 input tokens on 20 secondary turns,
not a primary production cohort. Preserve exact accounting for supported
complete records, zero double counting and explicit unknowns elsewhere.
There were no exact native-item-to-wrapper or wrapper-to-response joins;
neither recorded usage nor parser recognition proves model delivery,
retention, evidence sufficiency or avoidability.

#### D06 — isolated compact-format coverage

The maintained [Agent Feedback parser](agent-feedback/src/agent_feedback/exec_trace.py)
recognizes padded Smart Read rows but not C.1's unpadded number-and-tab
labels. Maintained Smart Read still emits padded rows, so this is a gap for
an experimental input, not a current production defect. In the renderer-only
C.1 comparison, Agent Feedback recognized 61 padded rows and zero compact
rows. The renderer savings belong to Retrieval, not Diagnostics.

The isolated P2 commit `6a7ae9c25a460408e3d68500a31d754971891a73` is pinned
by `archive/diagnostics-p2`. Its regression test uses completed `item_8`
from [`shared-exec.jsonl`](agent-feedback/tests/fixtures/shared-exec.jsonl),
blob `8c5b845137760db8d7002037413d2f21deab2128` in maintained C, C+, C.1
and P2. The fixture contains five hits with 10, 4, 9, 6 and 32 source rows.
The oracle extracts ordered `(path, line, exact text)` tuples from the padded
headers and fixed columns without calling `source_rows`. Compact and mixed
inputs are derived separately from that fixture. The earlier C.1 closeout did
not name the fixture; separately captured original compact bytes and a
source-file-backed oracle were not verified. Recovery controls and checksums
are listed under [Preserved evidence](#preserved-evidence).

| Level | Verdict |
| --- | --- |
| L1 · Component | **Verified in isolation.** P2 recognized 61/61 rows in each of the padded, compact and mixed controls. The independent row oracle verified path, line, order and exact text. |
| L2 · Integration | **Scoped offline compatibility demonstrated.** Equivalent evidence yielded equivalent diagnostic findings and all 59 Feedback regression tests passed in P2. Maintained integration and positive operational net benefit are unproven: [Retrieval found no active integration requirement](#category-specific-recovery-and-integration). |
| L3 · Workflow | **Not evaluated.** A parser-only change may be exempt only after confirming unchanged effective model inputs, tool behavior and relevant runtime paths, including any diagnostic or benchmark gates. The model-facing renderer has a separate Retrieval decision. |
| Adoption | **Deferred.** No parser or renderer change was merged, installed or authorized by this closeout. |

**Historical parser-only controls.** These apply if a compact-format
requirement independent of P2 arises; none was established. For P2/D06,
preserve the renderer and compatible parser together as recorded in the
[final qualification](#p2d06-native-adoption-qualification). The lasting cost is
maintaining two grammars without broadening false recognition. Freeze the
padded, compact and mixed controls and independent ordered row oracle before
treatment. Require 61/61 on each representation of the retained control
(declare a separate denominator for any replacement fixture). Preserve path,
line, order, hit/range association, exact payload and the existing stripped
nonblank comparison identity. Require zero false rows on independent
negative controls, including orphan labels, malformed lines, and status or
diagnostic text; also cover indentation, blanks, multiple files/ranges,
clipping and truncation. Unmarked truncation within valid text is not detectable.

Require equivalent overlap and re-read findings for equivalent evidence;
preserve legacy/native inputs, duplicate handling, possible-write resets,
capture bounds, accounting, CLI/report and error interfaces, privacy and
seven-day/256 MiB retention. Add no dependencies, inference, hooks,
persistent services, storage growth or material automatic work. Run affected
Feedback tests, focused controls, compilation and `git diff --check` only
after authorization. If timing is separately authorized, use at most ten
interleaved matched fresh-process pairs per representative workload and report
absolute deltas and ranges. Reject repeatable median or p95 fresh CLI latency
increases above both 5% and 50 ms, or peak RSS increases above both 5% and
10 MiB. Stop on an unverified oracle, unexplained regression, expanded scope
or negative net benefit. This is not an implementation backlog or permission
to adopt C.1.

#### AF-K01-R — advisory command-form repair discovery

TokenEconomizer's FormRepair suggested pairing a failure with a later
successful alternative. Agent Feedback already grouped failures by exact
command fingerprint, but did not connect different command forms. **AF-K01
remains BLOCKED for verified attribution:** the existing export and capture
metadata do not establish the effective worktree and environment of both calls.

**AF-K01-R is accepted as an opt-in diagnostic, not as learning.** It reports
matched, serial Codex exec command pairs in one turn when allowlisted Python
forms use the same literal `unittest` arguments, structured status shows
failure then success, and the alternative reports a positive test count.
Contradictory evidence suppresses the candidate. The report separates observed
status and syntactic equivalence from unknown environment and causality; it
does not confirm recurrence, promote a fact, or change instructions.

Implementation `183ddddddb43a2b06c8a7fa386d841db5dadfa9c`; maintained integration
`8976e598a94a938842b974e50bb9228563bc00e3`. Five focused tests, all 62 Agent
Feedback tests and 21 observer regressions passed. Default reporting was
unchanged. In 100 paired offline replays of one saved fixture, median added
local processing was **0.239 ms**. **L1 passed** in the tested component
scope; **L2 passed** in the tested opt-in integration scope; **L3 was not
evaluated**. No provider-input, response-round or engineering-work savings
were demonstrated. Integration did not deploy the package or change profiles.
Detailed controls and measurements are preserved at
`archive/af-k01-r:AGENT-WORK-REDUCTION-RESULTS.md`.

Extend only when ordinary engineering evidence shows actionable candidates,
repeated operational waste that existing detectors miss, and a material
opportunity for verified reuse with a minimal mechanism and an independent
verification contract. This closeout does not authorize new detector families,
automatic promotion, contradiction tracking, persistent memory or startup
injection.

### Research infrastructure closeout

**Closed. Adopt the benchmark observer correction only.** C+ V1 and R7
both encountered a mount inspection that invalidated earlier test
evidence. C+ V1 lacked retained native test output; its fifth attempt
used 160,316 input tokens, and corrected V2 ran eight fresh sessions.
R7 retained a passing suite, but the frozen observer rejected the
target-first mount command; the run used 155,381 input tokens within
the attempted subtotal. These are historical costs, not estimated
avoidable consumption. Neither incomplete verdict was changed.

The [benchmark oracle](hooks/benchmark_oracle.py) now recognizes exactly
`findmnt -T /home/benchmark/work/.git -o TARGET,OPTIONS -n`. On a synthetic
read-only mount in the pinned Linux/ARM64 image, both the previously known
and target-first forms exited zero with identical, nonempty output.
In saved-fixture replay, the new form changed
`(false, false, false)` to `(true, true, true)` for verification, suite and
focused checks; the previously known form still passed. Median target-first
projection was 298.12 → 298.33 µs: no material timing change. The
[regression](test_retrieval_guard.py) rejects redirects, extra options and
other paths. Unknown commands, mutation detection, test ordering,
native completion, output validation and independent correctness and
security gates are otherwise unchanged. Historical traces were not rescored.

**Preparation baseline, not savings.** Ten repetitions on macOS ARM64,
Python 3.13.18 and Git 2.54.0, with network denied and disposable state:

| Operation | Wall median (min–max), ms | CPU median, ms | Direct child launches |
|---|---:|---:|---:|
| Codex C profile | 3.46 (3.16–8.61) | 2.65 | 0 |
| Codex A profile from baseline Git inputs | 136.13 (133.58–201.07) | 46.87 | 6 |
| Fresh verification fixture | 100.76 (98.35–101.25) | 35.30 | 3 |

Output identities were stable across repetitions; logical bytes are not
physical I/O. Timing excluded cleanup and the content audit. The existing
pinned Linux image and fixture blobs were reused, not rebuilt. The local
`o200k_base` blob matched tiktoken 0.14.0's expected hash; `cl100k_base`
was absent in the checked caches. Reuse exact immutable inputs, not
writable profiles or session state. Neither an archived test result nor
a fixture oracle substitutes for current security checks, required native
verification or final-state verification.

**Verification.** The new regression was red before the correction.
All 21 relevant tests passed on macOS and in the pinned Linux/ARM64 image
with networking disabled. The first Linux attempt used a non-executable
temporary mount and failed two fixture cases; the final run used an
executable disposable tmpfs. Codex offline discovery/trust-status and
rollback smoke and Claude's loopback mock smoke passed in scope. Trusted
Codex hook dispatch and Claude Grep were not exercised. No installed
profiles changed, no live inference ran and no credentials were accessed.

The [accounting guide](OPTIMIZATION-PRINCIPLES.md#research-cost-and-break-even)
separates investigation from benchmark consumption. Older exec-only
exports cannot supply per-response usage to Token Profiler, diagnostic
overlaps do not prove waste, and historical engineering time and
phase-attributed investigation usage are unavailable. Published control
subsets and overlapping cohorts are not additive. Future provider-input
savings and avoided benchmark retries remain unmeasured.

**No-go:** generalized verification caching, additional preparation
machinery, persistent tokenizer or fixture services, new analyzers,
telemetry, a benchmark framework and further infrastructure experiments.
No material, safely removable cost was demonstrated. Resumption would
require new evidence of recurring avoidable cost or a materially different
supported control, an independently verifiable path to net benefit, and
separate authorization under the
[opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate).
Any such case must preserve isolation and current verification. No work is active.

### PVP-00 closeout

**Closed at the opportunity gate.** Keep Configuration C, Ponytail full,
and native Codex and Claude Code execution unchanged. The maintained source
baseline was `main` at `6c934e3dbc7407c7464d157962530aaa11dce696`, with no
tracked changes. Installed versions and effective profiles were not rechecked.

**Pydantic — NO-GO under current evidence.** Agent Feedback's export and
transcript paths already share normalization; its locator checks identity,
order and file stability. Token Profiler's numeric conversions overlap, but
Codex cumulative and legacy totals and Claude cache accounting have distinct
contracts. The [benchmark observer](hooks/benchmark.py#L416) checks the outer
JSON object and then assumes some nested shapes: a Codex `item.completed`
with `item: null` would reach `.get` on a null value by inspection. This is
an unverified robustness finding, not a demonstrated defect in supported
captures or an implementation task. The [oracle](hooks/benchmark_oracle.py#L173)
separately checks execution order, possible writes and test results; data shape
alone cannot verify those facts. Research protocol and manifest handling was
reviewed through pinned revisions, versioned manifests and checksums in the
[preserved evidence](#preserved-evidence); no maintained tracked loader or
recurring schema maintenance burden was identified. The historical
[Diagnostics replay](#diagnostics-optimization-closeout) at `9823f0c` attributed
about 13 ms to 702 Feedback envelope normalizations; initialization dominated
small profiler fixtures. Neither finding measures current or removable
validation cost. No advantage over equivalent explicit validation was shown.

**PROV-O — DEFERRED under current evidence.** Native trace parsing and Feedback
navigation link retained call/results within supported sources. Token Profiler
reconciles usage with available IDs, and the benchmark separates final fixture
state from observed post-write checks. Those relationships do not establish
that a retry verified the same worktree under an equivalent environment or
that the changed command caused success. The native observations and
authoritative cross-layer join keys needed for that decision were unavailable.
Artifact hashes establish byte identity, not research eligibility: the
historical sealed cohort had zero eligible primary turns and 20 secondary
prefixes. No recurring, materially expensive reconciliation of already
joinable evidence was shown; a different representation cannot supply missing facts.

| Technology | Category-specific screen and reopening condition |
| --- | --- |
| Pydantic | **Diagnostics:** reopen only for an independently reproduced supported-record defect with decision impact or a measured recurring validation bottleneck. For latency, require at least 20% and 100 ms off median processing time per matched representative invocation. Preserve supported formats, unknown-field behavior, diagnostics, privacy and consumers; compare with explicit standard-library validation first. |
| PROV-O | **Research:** reopen only on a recurring decision with retained authoritative join keys, independent expected answers and material reconciliation cost. Reduce manual time per independently validated conclusion enough for positive net benefit, with no false passes or attributions and missing links kept unknown. Compare with explicit standard-library relationships first. |

For both: **L1 not evaluated** (opportunity gate not passed); **L2 not
eligible**; **L3 not evaluated**. Neither technology was experimentally
evaluated, and neither offline protocol was frozen. Fixtures and retained
results informed the review but were not rerun. The assessment used four
native top-level tool calls and zero benchmark inference; it stopped at the
call ceiling. Exact cumulative provider input, completed native responses
and full engineering time were unknown, so overshoot on those ceilings
cannot be ruled out. No operational change, new evidence collection or
research backlog follows from this closeout.

### Installation verification closeout

**Accepted — installation verification improvement only.** At baseline
`3e0977b`, add a local reference under each installed navigation skill and
run strict smoke after a docs refresh. The installer preserves the local
references, but the whole-directory comparison reported both skills stale
even though the shipped files matched. In the disposable fixture, the
ownership-aware check improved strict smoke from **48/50 to 50/50**. A
separate fixture with one stale and one missing owned file still failed
both checks.

The existing config helper now walks the source tree and checks the
corresponding installed paths. It ignores local extras and the existing
`__pycache__` exclusion, but rejects missing, modified, wrong-type and
symlinked owned entries. The experiment added 14 implementation lines and
removed two, plus focused tests. Other strict checks and their exit
semantics are unchanged. Ten alternating, cache-warm macOS pairs for the
eight skill checks measured **278 ms → 842 ms** median. The extra
verification time applies only when smoke runs, not during ordinary agent
execution. No installation-performance or provider-token benefit was measured.
Integration smoke passed 50/50 with pristine and local-reference fixtures;
each missing, modified, wrong-type or symlinked owned-file control failed
only its expected check. No installer was run for the integration check.

Installer operations were unchanged. In matched credential-free fixtures,
full repeat touched **88** files and repeated package-manager operations;
docs-only repeat touched **72** unchanged payloads, and docs-only repair
still touched **72** files when only **two** needed repair. Retrieval-only
repeat touched **36** files. These are distinct file observations, not
write syscall counts. Native Linux setup and real external package
operations were not verified.

Full setup applies Medium even over explicit High effort in both default
profiles; that is the current overwrite behavior, not an adopted runtime
effort change. Full setup intentionally does not synchronize Orca-managed
homes; retrieval-only supports explicit overrides. Strict smoke verifies
the default homes, not arbitrary selected overrides. Neither scope
boundary caused the false failure. Content-aware copying, incremental
repair and package-operation minimization remain deferred: the operation
counts do not establish a material benefit from changing those paths.
No profile refresh or package installation is needed for the correction.
Installation research is closed. Installation owns the
[confirmed Claude wrapper defect](#claude-wrapper-composition-reassessment);
no launcher correction was implemented.

### Installation idempotency follow-up

**Insufficient evidence of material net benefit — no installer change.**
At maintained baseline `015e87dd76c0b21bf1e804e2b44f4016fc6f464c`, the
installer and managed payload sources matched the previous investigation,
and the accepted ownership-aware smoke correction was intact. The archived
docs-only fixtures recorded 72 managed payload touches on an unchanged
refresh and 72 touches when only two payloads needed repair. These are
file observations, not physical writes.

In a disposable macOS 26.7.3 arm64 fixture, ten alternating warm pairs
measured two policy installs plus eight recursive copies against 72
in-process byte comparisons:

| Isolated operation | Median wall time | Median CPU time |
|---|---:|---:|
| Existing copy operations | 232.799 ms | 79.254 ms |
| Byte comparison only | 4.348 ms | 3.053 ms |
| Optimistic difference | 228.451 ms | 76.201 ms |

The comparison omitted metadata, path safety and failure handling. These
are isolated operation timings, not measured installer savings; no
candidate was built or measured in matched installer runs. No equivalent
native drop-in was established: macOS `install -C` repaired policy mode
but advanced ctime on matching files in the fixture, and it cannot replace
the recursive overlay. At the optimistic wall-time difference, recovering
one hour would take about 15,759 unchanged refreshes. Operational refresh
frequency is unknown, and no downstream invalidation or other material
operational cost was demonstrated.

Baseline verification passed all 22 installation/configuration tests,
including disposable strict smoke with local extras and stubbed full
installation. The Bash startup regression and all 11 shell syntax checks
passed. Native Linux and real package operations were not exercised.

- **L1 — Component:** no candidate implemented or evaluated.
- **L2 — Integration:** candidate compatibility and net benefit not established.
- **L3 — Workflow:** not evaluated; no candidate and no live inference.

Keep the ownership-aware verifier and current installer. Unchanged-refresh
idempotency and incremental repair remain unmet targets, not implementation
commitments. Reopen only with materially new evidence of sufficient
operational frequency, significant downstream costs, or a substantially
cheaper contract-preserving mechanism.

### Retrieval mechanical efficiency closeout

**Closed: R01–R08. Keep Configuration C.** Identifier preparation is a
verified component-level mechanical improvement with conditional cold CLI
benefit. Retain the candidate in isolation; it was neither merged nor
deployed. No provider-input, tool-call, model-response or whole-task
latency improvement was established.

The maintained baseline was `9fb1b6487603f7a4c4286d0ba9f91c2b57d767aa`,
forked as `experiment/retrieval-mechanical-efficiency`. All four installed
Smart Read 0.2.0.dev0 modules matched that revision. The offline replay used macOS
arm64, CPython 3.13.18, SQLite 3.54.1 (FTS5), Apple Git 2.54.0, private
home and cache directories, network denial and a Git archive of the
baseline staged as a new fixture. Cold means an empty Smart Read cache,
not a flushed OS page cache. The two implementations used the same
snapshot, interpreter, arguments, hash seed and permissions.

#### What the paths actually did

A scoped lexical search still ran `git rev-parse` and `git ls-files`.
Direct five-run medians for those Git calls were 37.95 and 40.55 ms.
It enumerated **127** paths and inspected **114** eligible files; only
**7** were inside `ai/smart-read/`. A cold run made 228 source-path
stat calls plus 1,331 lstat and 228 fstat calls in the instrumented
process, validated and read 114 files (1,139,248 bytes), and hashed 551
chunks. A warm unchanged run made 114 source-path stat calls, no source
reads, and no re-chunks, hashes or write transaction. The unscoped warm
control did the same discovery and validation. Narrowing those stages to
the result path would change global BM25 statistics and leave a partial
or stale shared cache for subsequent unscoped queries.

| Cache history | Source reads / bytes | Re-chunked files | Traced SQL SELECT / DELETE / INSERT / FTS internals |
|---|---:|---:|---:|
| Repository snapshot, cold scoped | 114 / 1,139,248 | 114 | 125 / 228 / 1,767 / 5,224 |
| Repository snapshot, warm scoped | 0 / 0 | 0 | 13 / 0 / 0 / 205 |
| Repository snapshot, warm unscoped | 0 / 0 | 0 | 13 / 0 / 0 / 766 |
| Small fixture, cold / forced memory build | 3 / 67 | 3 | 11 / 6 / 12 / 50 |
| Small fixture, warm unchanged | 0 / 0 | 0 | 10 / 0 / 0 / 26 |
| Modify tracked file | 1 / 28 | 1 | 11 / 4 / 4 / 68 |
| Add relevant untracked file | 1 / 28 | 1 | 12 / 2 / 4 / 76 |
| Delete tracked file | 0 / 0 | 0 | 11 / 4 / 0 / 96 |
| Rename relevant untracked file | 1 / 28 | 1 | 12 / 6 / 4 / 140 |

These are per-call Python/SQLite trace counts, excluding database open
and schema setup. Both versions produced the same counts; every mutating
row used one refresh transaction. An actual unwritable cache fell back
without creating artifacts in the denied directory. The small fixture's
permission-denied replay took 245 ms (two Git launches, exit 0); the
contended replay took 199 ms (one Git launch, no refresh, exit 1).
These are single audit samples, not a latency comparison. Separate
uninstrumented process timings are used for the candidate comparison.

Scoped FTS plans scan postings, look up chunk IDs to filter paths, and
sort by BM25 plus ID for deterministic ties. The unscoped plan already
limits before joining, then checks for stale postings and can backfill.
FTS, boosts, fusion, overlap handling and rendering together took about
3 ms in an instrumented warm scoped run. The two warm results cannot
be compared as ranking alternatives: the same query has different
eligible result sets.

Neovim 0.12.6 started one server per request. These are native median
latencies (three runs per request) and separate trace samples, in ms.
The initialization column includes server startup after process spawn,
protocol negotiation and work the server does before replying; neither
it nor request execution can attribute the server's internal workspace
processing separately.

| Server / request | Wall median | Nvim startup | Helper setup | Spawn call | Initialize | Request | Shutdown | Serialize |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| BasedPyright 1.40.2 definition / references | 996 / 980 | 63 / 123 | 11 / 10 | 10 / 8 | 384 / 348 | 1,398 / 1,480 | 1.0 / 0.9 | 0.12 / 0.10 |
| Bash LS 5.8.1 definition / references | 433 / 428 | 63 / 67 | 10 / 9 | 8 / 8 | 370 / 328 | 14 / 12 | 2.0 / 1.9 | 0.08 / 0.09 |
| clangd 23.1.6 definition / references | 248 / 250 | 69 / 55 | 10 / 9 | 8 / 8 | 177 / 149 | 25 / 18 | 2.0 / 1.9 | 0.07 / 0.06 |
| SQLLens 0.5.0 definition / references | 1,205 / 1,196 | 56 / 73 | 10 / 9 | 8 / 8 | 1,089 / 1,095 | 56 / 72 | 2.2 / 2.5 | 0.08 / 0.09 |

Trace runs are not additive with the uninstrumented medians; Python in
particular varied. Native replies resolved the import alias at a
multibyte position and reported multiple reference locations.
No duplicated workspace initialization or material avoidable helper
cost was demonstrated.

#### Final workstream decisions

| Area | What could change, and why it did or did not pass |
|---|---|
| R01 · Discovery (`repo_root`, `repo_files`, `refresh`) | Git launches are visible, but the root identifies the worktree, and enumeration preserves tracked, ignored and relevant untracked semantics. Path filtering before validation would save work only by giving up cache completeness and ranking equivalence. Suffix filtering itself was about 0.6 ms over 127 names in the scoped trace; no material path-only mechanism. **Insufficient material benefit.** |
| R02 · Refresh (`read_current`, `refresh`, `split_identifiers`) | Cold refresh ran 114 chunk-ID lookups and 228 no-op DELETE statements before inserting absent paths. Skipping cleanup would require preserving orphan-row recovery; the no-op cleanup replay cost only 0.47 ms for 127 paths in memory, excluding Git. Repeated path resolution and file metadata checks serve containment and race validation; no tested equivalent cheaper trust boundary. **Verified component improvement; conditional cold CLI benefit.** Retain only identifier preparation, unmerged. |
| R03 · Ranking (`fts`, `lexical_boosts`, `rrf`, `unique_hits`) | Do not move the scoped limit ahead of path filtering, assume FTS postings are live, or discard deterministic ties or overlap backfill. No material redundant candidate or evidence materialization found on the measured snapshot. **Insufficient material benefit.** |
| R04 · Renderer (`render`) | C+ `28ad8a7` measured 4,773 → 4,260 local tokens, 21,489 → 20,505 bytes and 239/239 exact source rows. The renderer-only C.1 commit `f695660e2c1796a894927f5138655a42916835af` remains isolated: Agent Feedback recognized 61 padded fixture rows and zero compact rows. Neither was restored. **Rejected due to regression.** |
| R05 · LSP (`scripts/lsp.lua`) | Expensive initialization is not evidence of duplication. One process, initialize and request per call; Bash background discovery and clangd background indexing are already disabled, and SQL plugins are blocked. Reusing servers or changing workspace settings would change constraints or coverage. **No-go: no equivalent saving demonstrated.** |
| R06 · Structural/outline (`ast_grep_outline`, `outline`) | Outline read source for line/decorator checks; ast-grep 0.51.3 reopened the file on its single path invocation. The 32-byte TypeScript fixture rendered 122 bytes in 226 ms median (five runs); the 47,011-byte decorated Python fixture used its built-in parser without a subprocess (183 ms median). These are different inputs, not a speed comparison. `--stdin` requires an explicit language instead of native path inference and would need coverage for language and input-decoding behavior. **Insufficient material benefit.** Direct ast-grep distinguished the multiline call from the identical spelling in comments and strings. |
| R07 · Dense/preview | Native audit of lexical and outline loaded none of Smart Read's preview/model/structure modules, FastEmbed, NumPy or ONNX Runtime and launched only Git or ast-grep as appropriate. No assets were fetched and no dense, vector or graph indexes were built. **No candidate**; retain the separate dependency audit's findings. |
| R08 · Native reads/search | Direct ripgrep 16.0.0, BSD sed and ast-grep each executed one command for their exact operations. Five-replay wall medians were 65, 86 and 81 ms respectively, including launch, not interchangeable tool costs. No removable work demonstrated. **No candidate.** |

The sole treatment is in `ai/smart-read/smart_read.py:split_identifiers`
(commit `606abc8563f9c52eb67952b9c1c91b8b3172c5d4`).
The regex cannot split all-upper or all-lower ASCII words, and
underscores separate matches without being matches themselves. The patch
skips those single-part words and runs the regex once per remaining word.
It replaces one line with three and adds five regression lines. Cache,
schema, tokenizer, ranking, validation and output are unchanged. The helper
also serves lexical query and optional preview metadata preparation; the
reported saving is for the measured full refresh, not those other callers.

Twenty alternating component pairs over the 1,653 real chunk fields
(1,215,311 UTF-8 input bytes) preserved every prepared string. A generated
mixed-identifier fixture matched as well. Median/p95 was
**65.45/66.54 → 45.75/50.23 ms** (−19.70 ms, −30.1% median). That
cleared the component gate. Cold-cache frequency is unknown. Earlier
dependency measurements counted 98 Codex-labelled searches and 53
outlines in Nov 7–30 UTC, but did not distinguish cache states, search
modes or missing records; no ordinary-session saving follows.

#### Matched CLI results and correctness

Two alternating blocks of 20 matched baseline/candidate repetitions per
condition ran `search 'def refresh' --lexical --path ai/smart-read/`.
The second block addresses the first block's wide tails. Values below
are median / nearest-rank p95, pooled within each condition only.

| Condition | Wall ms, baseline → candidate | CPU ms, baseline → candidate | Peak RSS MiB, baseline → candidate |
|---|---:|---:|---:|
| Cold | 717.63 / 953.24 → 701.81 / 1,104.81 | 586.24 / 626.24 → 569.76 / 615.08 | 46.65 / 47.02 → 46.66 / 47.03 |
| Warm unchanged | 263.48 / 692.29 → 262.89 / 679.60 | 137.88 / 148.28 → 138.82 / 148.92 | 32.09 / 32.17 → 32.08 / 32.17 |

Cold matched median savings were 20.56 ms wall and 16.09 ms CPU; the
candidate was faster in 24/40 wall and 33/40 CPU pairs. Warm matched
median savings were 2.43 ms wall and −0.59 ms CPU. Cold wall p95 worsened
in pooled results; the p95 moved in opposite directions across blocks.
This is a conditional cold CPU gain, not a warm, tail or overall CLI
speed claim. No difference in subprocess, source, metadata, SQL or
cache-update counts or persisted DB size (9,150,464 bytes). Usage log
growth was 117 bytes per call. OS counters reported zero input/output
blocks on both versions and do not establish physical I/O bytes.

Output was **4,061 bytes and 1,041 local o200k tokens** in each replay.
The byte hash was
`d2f9c64cfbb5059cb0850adf13701e776b8480bdd57fdc33bdcfe0ef8ed06b31`.
The independent controls compared exits, stdout and stderr, and sorted
file, chunk, lexical and trigram rows. They checked 304 numbered source
row occurrences for exact text and whitespace; absolute, prefix and
glob scope; unscoped follow-up; expanded ranges; both output budgets;
negative and invalid input; churn including a same-size, restored-mtime
edit; ignored and symlinked files; worktree isolation; lock contention;
permission fallback and SIGINT with lock release and successful retry.
The candidate also reused the baseline-built cache without output changes.
The native structural and LSP checks preserve external-tool behavior
without changing those implementations.

Verification passed: strict installation smoke 50/50, AI integration
and guard 111/111, Agent Feedback 57/57 and Smart Read 44 passed with
three optional SQL skips. Nine existing pytest-style preview cases
also passed via a disposable stdlib fixture adapter; pytest itself was
unavailable and was not installed. Real model assets, native Linux and
physical disk I/O were not exercised. No installer ran against an
active profile. The [archive](#preserved-evidence) retains the available
samples, fixtures and one-off runners.

#### Adoption and reopening

Do not promote the identifier patch without separate authorization and
evidence that eligible cold rebuilds occur often enough for the gain to
matter. Before adoption, require comparable cold and warm results with
an explicit acceptance criterion for tails, and independent verification
of exact evidence, compatibility and permissions in the target setting.
The pooled cold p95 regression is not waived.

Reopen a closed workstream only on new evidence of a recurring material
cost and a controllable, contract-preserving way to remove it, under the
[opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate).
C.1 specifically requires proof that supported consumers preserve every
source row. The [read-only startup fix](#verified-smart-read-startup-fix-not-cache-reuse)
at `a2a39cf20ce2115bda03e16730f4cc4c09018d60` is a separate correctness
finding, not an optimization or evidence of cache reuse.

#### Category-specific recovery and integration

Two standalone candidates were recovered from maintained C at `eefb64e`.
At the time of this integration, only P1 was maintained in the repository
and neither was installed. The historical experiment verdicts above still
apply to their original treatments. See the
[later operational check](#remaining-optimization-recovery).

- **P1 — read-only startup (`8a2773300cac496459c34755730ab363c6861e19`).**
  L1 passes for correctness, not speed. In a credential-free macOS Seatbelt
  control that denied network and filesystem writes except `/dev/null`,
  baseline help failed before parsing; recovered help, scoped lexical search,
  outline and `gain` succeeded without cache or log artifacts. Lexical status
  retained its denied-cache failure and succeeded with a writable cache even
  when temp discovery was forced to fail. L2 passes for offline maintenance:
  primary and fallback logging, failed-merge log retention, cache fallback,
  locking and error paths were checked without changing the cache contract.
  The reviewed maintenance commit was fast-forwarded unchanged to `main`.
  The maintained tree passed the same Seatbelt control and 46 Smart Read
  tests (three optional SQL skips). At that point the installed CLI still
  matched pre-P1 source. The original native `??` probe applies only to its
  historical setting. [DEP-09](#dep-09-packaged-startup-verification) records
  later offline artifact verification under the native read-only profile,
  not deployment or a new `??` inference session.
- **P2 — C.1 with Feedback compatibility (`6a7ae9c25a460408e3d68500a31d754971891a73`).**
  L1 retains the unchanged renderer's five-fixture result: 4,773 → 4,260
  local tokens (−10.75%), 21,489 → 20,505 bytes (−4.58%), 239/239 exact rows, and
  +5.42–48.12 µs renderer overhead. L2 passes for the tested offline scope:
  `scan --exec-trace` recovered all 61 rows with identical path, line and
  text, and unchanged findings on padded, compact and mixed exports. Tests
  cover blank and indented rows, malformed labels, clipping and the capture
  size boundary. Unmarked truncation within valid row text is not detectable.
  Shell-captured CLI output passed offline Codex/Claude-shaped capture checks,
  observer byte/line counts, `gain`, and Feedback size accounting. Explicit
  `-k`, ranges, no-asset dense and preview controls, and denied-cache lexical
  fallback kept their existing contracts.

The P2 parser-only check used 30 alternating blocks on the retained 61-row
fixture and a 2,196-row stress capture near the 64 Ki-character guard. Old
padded / new padded / new compact median and p95 were **18.13/18.40,
18.88/19.10, 19.64/19.85 µs** on the fixture and **659.59/668.19,
682.70/688.02, 706.42/714.14 µs** on the stress input. Peak traced Python
allocations were comparable (fixture +16 bytes for padded parity; smaller
on compact input); these are not process RSS or workflow timings. The local
token gain justifies the small repair at the tested scope. L3 is required
before a shared default because the model sees different text; no
provider-input saving is inferred.

Smart Read passed 46 tests on P1 and 45 on P2 (three optional SQL skips per
candidate); nine additional preview cases per candidate passed with the
archived stdlib fixture adapter because pytest was unavailable. Feedback
passed all 59 tests on P2. Both candidates passed the applicable offline
integration/guard suites, including strict smoke with disposable fixtures;
two initially skipped LSP subcases passed with the installed servers on PATH.
Native Linux, real preview assets, actual native client delivery and private
output consumers were not exercised. That run did not recover or remeasure
P3 (`606abc8`). Configuration C's retrieval behavior and installed profiles
were unchanged.

**Historical P2 opportunity gate: did not proceed to L3.** The bounded Nov 7–30 UTC
usage log recorded 98 Codex-labelled searches (95 with hits), 53 Codex-labelled
outlines, and 150 searches labelled `other`. Outlines and zero-hit searches
provide no source rows to compact. The remaining search records are not an
eligibility count: the log omits argv, mode, renderer path, final execution
status and delivery. Explicit `-k`, ranges, dense, preview and shell-scope
routes do not benefit. The eight archived C+ V2 projections show only two
successful qualifying command lines, one per arm, both on the read-only
behavior fixture; neither establishes actual model delivery or a production
rate. The bundle remains invalid as renderer-only workflow evidence.

The fixture gain was 513 local tokens across five outputs, but the bounded
records did not establish recurring eligible volume or break-even against a
replicated evaluation. That pass retained the offline L2 result without
inference. The patch applied cleanly to maintained P1 in an apply check and
was not merged. The [later native qualification](#p2d06-native-adoption-qualification)
tested the pair together and records the final disposition.

### Dependency optimization closeout

**NO-GO — no implementation justified.** The experiment froze maintained
Configuration C at `9fb1b6487603f7a4c4286d0ba9f91c2b57d767aa` on
`experiment/dependency-optimization`. Ordinary Smart Read lexical
execution already avoids loading **FastEmbed, NumPy, ONNX Runtime and
tokenizers**. The tested help, outline, status and hybrid/semantic commands
without vectors also loaded no dense package. SQLite and hashing native
extensions did load. Explicit lexical shell scope imported owned preview
helpers, not the dense stack. Balanced preview without assets, by contrast,
imported NumPy and ran its native initializers before falling back to lexical
retrieval. No compatible optimization was established for that path.

The macOS arm64 replay used CPython 3.13.18, disposable fixtures and caches,
and network denial. Whole-command wall timings included interpreter startup,
with three warm-ups and 30 fresh process samples per operation (10 for LSP),
shuffled by round. Import and loader traces were separate. The table reports
wall median and p95 in ms, and median peak RSS in MiB for the waited process,
not a process-tree total. The Smart Read rows use the matching installed
modules and existing bytecode.

| Command | Median / p95 (ms) | Peak RSS (MiB) |
| --- | ---: | ---: |
| Python no-op | 79.9 / 193.9 | 12.6 |
| Smart Read lexical: warm / fresh / unwritable cache | 222.9 / 234.9 · 227.1 / 232.7 · 223.2 / 253.8 | 25.9 · 26.3 · 26.3 |
| Smart Read outline / Balanced without assets | 209.4 / 275.2 · 320.9 / 534.6 | 24.8 · 36.3 |
| Agent Feedback saved scan / Token Profiler request comparison | 137.8 / 270.6 · 156.7 / 169.4 | 23.2 · 32.0 |
| Token Count help / exact count | 111.7 / 133.1 · 335.8 / 469.2 | 18.8 · 100.3 |
| Python LSP definition / references | 976.8 / 1017.0 · 964.8 / 2604.9 | 14.6 · 14.7 |
| Bash LSP definition | 386.0 / 430.7 | 14.3 |

The Smart Read uv site-packages tree measured **143.43 MiB apparent /
151.62 MiB allocated**; FastEmbed 0.9.1, NumPy 2.5.5, ONNX Runtime 1.32.0
and tokenizers 0.23.3 directories accounted for about **116.5 MiB allocated**.
Agent Feedback's separate stdlib-only tool environment was **0.30 MiB
allocated** for site-packages. Homebrew tiktoken 0.14.0 and its dependency
files were **8.46 MiB allocated**. Counts used inode-deduplicated file
blocks; no hardlinks were found in the measured sets or shared with the uv
archive. APFS clone sharing and reclaimable bytes were not observable.

The predeclared thresholds were both **15% and 20 ms** lower median wall
time for short CLIs, or both **15% and 100 ms** for LSP. The alternative
gates required both **20% and 25 MiB** less peak RSS, or both **25% and
100 MiB** less allocated footprint. Acceptance also required exact
compatibility and no confirmed unrelated regression above both 5% and
10 ms median wall time or both 10% and 10 MiB peak RSS.

| Area | Decision |
| --- | --- |
| DEP-01 · Smart Read lexical isolation | **Already optimized.** No dense loading on the ordinary lexical path. NumPy's cumulative import in the missing-asset Balanced trace was 44.6 ms (about 14% of the 320.9 ms command median). This is measured initialization cost, not a demonstrated saving: moving the import can change diagnostic precedence, and real preview compatibility was not verified. |
| DEP-02 · Python startup | **Insufficient material benefit.** The lexical trace attributed about 10 ms to `importlib.metadata` and 6 ms to the entire `tempfile` import tree; even crediting both in full is below the wall-time gate. The unused Feedback scan imports cost only a few ms. No redundant Git discovery or scope check was established. |
| DEP-03 · Optional dependencies | **Capability trade-off unjustified.** Removing the dense stack could reduce allocated footprint but would remove default full-install capability. SQL and preview already have extras. |
| DEP-04 · LSP startup | **Cost measured; no redundant work or acceptable optimization mechanism established.** Separate phase traces put Python initialize at 240–367 ms and the request at 667–699 ms, including project work that could not be separated. Bash initialize took 375 ms and the request 13 ms. |
| DEP-05 · Tokenizer initialization | **Insufficient material benefit.** Tokenizer-free request comparison loaded tiktoken (~9 ms cumulative); count help did too (~12 ms), without creating an encoder. Exact count initialized the required local `o200k_base` encoder; neither regex nor requests was imported on the cache hit. |
| DEP-06 · Duplicate installations | **No demonstrated opportunity.** Five supporting distributions overlap across the measured dependency sets, but no redundant owned install or reclaimable physical copy was shown. |
| DEP-07 · Development/runtime separation | **No demonstrated opportunity.** The owned uv tool environments did not contain pytest or benchmark-only tooling. |
| DEP-08 · Resolution consistency | **No demonstrated opportunity.** Two overlapping distributions resolved to different versions, with no measured compatibility or retry cost. |

**Verification and limits.** All 180 warm, fresh and unwritable lexical
runs returned identical exit status, stdout and stderr, including four
ranked ranges with 126 exact source lines. The unwritable cache stayed
empty and usage used the private fallback. Absent-vector hybrid fell back
to lexical; semantic did not. The Smart Read suite had **53 passes,
3 skips** and **22 passing subtests**; **10** targeted navigation and
tokenizer tests passed. The timed LSP probes returned their exact fixture
locations. Real dense and preview encoders, the SQL grammar extra, other
tokenizer vocabularies, Linux and a fresh full install were not exercised.
Some latency tails were wide; LSP p95 is effectively the maximum at
10 samples. Server descendants were not separately measured. The retained
November 7–30 UTC log contained 98 Codex searches, 53 Codex outlines and
150 searches labelled `other`, but it does not establish production modes,
cache states or critical paths. No treatment, provider-input, model-context
or end-to-end agent savings were measured. Package declarations, runtime
behavior and installed profiles were left unchanged.

**Separate correctness records, not optimization findings.** The
[Agent Feedback hook-installer drift](#diagnostics-optimization-closeout)
and [Smart Read temporary-directory startup failure](#verified-smart-read-startup-fix-not-cache-reuse)
remain in their original records and were not fixed here. The archived
plan, samples and reproduction commands are listed under
[Preserved evidence](#preserved-evidence).

#### Category-specific reassessment

The new Dependency screens are alternatives: material installed-footprint or
peak-RSS reduction of at least 20%, or startup reduction of at least 20% and
50 ms. For reliability, verify the defect correction independently and preserve
supported capabilities, permissions, failure behavior and acceptable resource
cost. Provider input and response reduction are not gates for either outcome.
Package presence, import, native initialization and actual resource use are
separate observations. No required dependency was proven unused; ordinary
lexical loading and runtime/dev separation already meet their targets in the
inspected scope. Linux and fresh full-install reproducibility remain unverified.
The new screens do not make preview initialization material, demonstrate
reclaimable space without losing dense support, or make required LSP work
avoidable. DEP-01–08 retain their verdicts; no new efficiency candidate qualifies.

#### DEP-09 packaged startup verification

**L1 — passed for correctness.** The original `a2a39cf20ce2115bda03e16730f4cc4c09018d60`
on `research/smart-read-cache` is maintained as `8a2773300cac496459c34755730ab363c6861e19`
with identical [production code](smart-read/smart_read.py) and stronger
[regression tests](smart-read/test_smart_read.py). Temp-directory discovery
now runs only for usage fallback or `gain`, not during import. Cache selection,
locking and ranked evidence are unchanged.

**L2 — passed for the tested macOS artifact.** One Hatchling wheel from
`d9496780dbb7ec3cb95c35896d145807ce78bc64`, version `0.2.0.dev0`,
was installed offline without dependency resolution into a disposable
CPython 3.13.18 environment with the active tool's dependency files copied
in. All four wheel and installed modules matched the source byte for byte.
Wheel SHA-256:
`1497e24950548ed1ebc96c19c6cf74b4eb06a928df780cf075fe606373f4f471`.
Checks executed the packaged `smart-read:main` console entry point without
a source override on macOS 26.7.3 arm64:

| Control | Observed outcome |
| --- | --- |
| Native Codex 0.172.0 `:read-only`, disposable home, no inference | Temp discovery and fixture writes denied; a local socket bind was denied. Pre-P1 help exited 1 at import; wheel help, lexical search, outline and empty `gain` exited 0. No cache or usage artifacts were written. |
| Ordinary entry point and exact evidence | Help and outline succeeded. Scoped search returned the definition at `evidence/auth.py:1-5` before the caller at `evidence/caller.py:1-2`; both bodies matched the fixture exactly. Range-only ordering matched. |
| Logging and `gain` | Writable primary log worked with no writable temp; denied primary log used writable temp; both denied did not suppress evidence. `gain` merged the fallback, removed it on success, and retained it byte-for-byte on a denied merge (exit 1). |
| Cache and mode controls | Writable lexical index/status succeeded; denied index/status and a busy lock failed with exit 1 and expected diagnostics. A denied lexical cache returned exact evidence. Hybrid without vectors fell back to lexical; semantic-only did not. |
| Shell scope and preview | Tracked shell source matched its exact two lines. Balanced and Quality without assets returned lexical results with the missing-Blink diagnostic. Denied preview cache exited 1; incompatible flags exited 2. |

That experiment did not refresh the active installation. The console script,
four modules and sourced shell definition were unchanged by hash; the
installed main module still matched pre-P1 source. No resource
measurement was warranted by these checks. Linux, real dense/preview encoders,
optional SQL grammar and fresh full-install coverage were not exercised.
Missing-asset controls do not establish real-asset compatibility.

**L3 — applicable, not established beyond the historical diagnostic.**
Successful retrieval changes the evidence an agent can receive and may
change recovery behavior. The offline result verifies the artifact under
the tested boundary, not effective active-account `??` delivery, retries,
provider usage or whole-task savings. No live inference ran. Dependency
research is closed; any Smart Read-only refresh is a separate operational
decision, not DEP-01–08 follow-up work.

## E. Architectural and observability conclusions

**Execution is not selection.** A trusted explicit operation can bind a
fixed backend to validated arguments and snapshot, and an independent
receipt can prove execution. It does not prove the operation was semantically
right, the evidence sufficient, the agent unable to take another route, or
the larger task complete. Strict demonstrated scoped read-only enforcement,
not general engineering enforcement or reliability.

**Native controls are partial.** In the pinned Codex audit, path sandboxing
denied out-of-scope reads while four alternate readers could read in-scope
source; a separate prefix evaluator accepted an extra operand. The probes
were not combined. Codex SDK/app-server exposes inputs, steering, custom
tool execution and some approval checkpoints after selection, not ownership
of the inference loop or exact authority over all tools. Claude's tool
allow/deny and restricted modes do not bind exact reads while preserving
ordinary C routes. Its documented native mods can shape tool offers and
intercept selected calls or requests; they did not demonstrate complete
mediation across alternate readers, delegated work, editing, tests,
resumes and cancellation. The ADR distinguishes documented interfaces
from implemented controls; no entitlement, portability or live parity is
implied. C remains advisory, not a security boundary for retrieval.

**Captured output is not model-delivered evidence.** Distinguish process
stdout/stderr, native capture, logged wrapper result, submitted request,
and evidence still available to a later decision. Batching, truncation,
compaction and delegation can change the relationship. An exact repeat in
stdout is not demonstrably redundant without scope, revision, delivery,
availability and sufficiency at the later decision. A cap flag alone
can overstate loss. Executable inputs and permission must also have been
available before a proposed grouped query.

**Usage is accounting, not causal attribution.** Count incremental usage
once per completed response ID and reconcile against native totals and the
profiler where available; cumulative snapshots aren't added again.
Uncached is total minus cached. Old exec-only exports lack per-response
usage, unlike calibration, C/F, Launch, V2 and Research 7 projections.
Completed responses are not requests, failed attempts, hidden retries,
server compactions or measurements of effective context. Neither action
adjacency nor timestamps join tool output to a response. The saved
`agent-feedback` scanner recovered all 530 completed native actions in
51 A/B/C and E traces (the older E step scans counted 21 and 18); it flags
visible overlap, not proven waste.

## F. Final research status

- **Adopted:** Configuration C and existing native profiles, plus separate
  maintained benchmark infrastructure. The corrected observer carried from
  `c0a4f64` by `837045a` keeps paired native start/finish, command and exit
  status, complete test output and counts, mutation-aware ordered tests and
  independent patch and verification gates. The profiler's usage accounting
  remains unchanged. Launchers and historical response projections are not
  startup hooks.
- **Rejected or not adopted:** integrated C+, E, Launch Evidence, Strict
  deployment, new retrieval bundles, deterministic native dispatcher and
  full-lifecycle mediation under current constraints. D stays optional/off;
  F and Medium effort did not meet adoption gates. Research 8's trimmed
  `??` prefix stopped at Stage 0 (cold prefix); its shell, startup and
  Claude context controls were below their gates.
- **Isolated findings:** C.1 compact labels (consumer incompatibility);
  bound Strict's scoped result; exact benchmark observation and usage
  techniques; conditional query consolidations without live savings;
  Research 8's default-prefix cache warmth and the analytics exit wait
  under blocked egress (a measurement setting).
- **Deferred:** production evidence sufficiency and delivery/round-reduction
  claims, semantic routing scoring, and [task-specific effort decisions](#adaptive-reasoning-allocation-closeout).
  No automatic production enrollment or
  new instrumentation is required. Research 8 defers the production exit
  wait (L2), `??` prevalence on the production computer (L4) and Claude's
  account-only context (CL1).
- **Native runtime:** [Stages 0–2 reassessment closed](#category-specific-runtime-reassessment).
  Preserve scoped component findings and existing controls; no operational
  candidate qualifies. No Runtime treatment or Stages 3–6 work is authorized.
- **Lifecycle:** [closed, no adoption](#lifecycle-optimization-closeout).
  Idle inference remains inconclusive; Feedback, quota and status-line
  candidates were rejected in their measured scope. No activation changed.
- **Integration:** [M0–M3 closed](#integration-optimization-closeout).
  No candidate; host index follow-up canceled because its workloads are
  scheduled for retirement. No integration changes.
- **Policy:** [Footprint NO-GO at M3](#policy-footprint-optimization-closeout);
  [composition reassessment closed](#claude-wrapper-composition-reassessment).
  Wrapper defect confirmed; correction blocked by parser complexity.
  No candidate; Configuration C and installed profiles unchanged.
- **Isolated retrieval policy transfer:** [closed, no adoption](#isolated-retrieval-mechanism-transfer).
  Keep C's existing batching, evidence reuse and routing guidance.
- **Skills:** [NO-GO at M4; functional reassessment closed](#skill-optimization-closeout).
  No demonstrated defect or implementation candidate. Retain existing skill
  entry points, discovery and ownership under Configuration C.
- **Diagnostics:** [D01–D05 closed at the opportunity gate](#diagnostics-optimization-closeout).
  Keep the current implementation. Preserve [D06 with P2](#p2d06-native-adoption-qualification)
  in isolation; offline compatibility is verified, native effect unmeasured.
- **Research:** [closed](#research-infrastructure-closeout). Adopt only the
  exact observer correction and its regression; no new infrastructure.
- **Installation:** [closed](#installation-idempotency-follow-up). Retain the
  [accepted ownership-aware smoke check](#installation-verification-closeout);
  insufficient evidence of material net benefit for installer idempotency.
  No installer or runtime changes.
- **Retrieval mechanics:** [R01–R08 closed](#retrieval-mechanical-efficiency-closeout).
  Retain the identifier preparation patch in isolation. Keep Configuration C,
  the existing renderer and the separate read-only correctness record.
- **Dependencies:** [NO-GO for efficiency; research closed](#dependency-optimization-closeout).
  Keep the full-install contract and DEP-01–08 verdicts. The later installed
  check verified the DEP-09 startup correction already present on macOS.
- **Outstanding:** the original 20% input target, guaranteed retrieval
  compliance and deterministic semantic/operation selection across ordinary
  work, and enforcement of required edits and verification. The 15% call
  target was met only in the original sample; M4 remains blocked.

No research, inference benchmark or deployment is active. Reopen other closed
candidates only when materially new evidence, changed operational requirements
or new native capabilities alter the prior decision under the
[opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate).
Historical acceptance criteria remain attached to the frozen reports; the
older production enrollment procedure and package-specific thresholds are
recoverable from `73597ac5d3ed21c46f1b75c297708168bcdc9f10:ai/RETRIEVAL-RESEARCH.md`.
They are not instructions to collect new data.

### Remaining optimization recovery

On December 4, 2026, recovery checked maintained C at `9a0a0f5` against the
installed tools on macOS 26.7.3 arm64, Python 3.13.18 and Codex 0.173.0.
No installer, active profile change or inference ran. Configuration C and
the closed E and C-E1/E2/E3 decisions, including scoped full-E read-only
evidence, are unchanged.

**P1 / DEP-09 — complete; already installed.** All four installed Smart Read
`0.2.0.dev0` modules match maintained source containing
`8a2773300cac496459c34755730ab363c6861e19`. The actual console entry point
passed L1/L2: help, scoped lexical search with exact
definition and caller rows, outline and gain under native `:read-only`.
Denied writes left no cache or usage artifacts; index and status failed as
expected. Writable cache and primary logging, fallback, failed-merge log
retention, successful merge, locking and missing-asset modes also passed.
No refresh or rollback is needed. Active `??` delivery (L3), Linux, optional
SQL grammar and real encoder assets were not verified.

**LC02 — no repair required; native collection unverified.**
Both the default and selected Orca Codex homes declare the owned metadata
handler at 3 s. In each disposable copy, native discovery returned 24 entries
with no warnings or errors, the effective deadline was 3 s, and the native
hash matched the corresponding configured trust hash. Recreating 10 s added
one clamp warning without changing any discovery entry; rollback restored the
bytes and mode. The installed installer matches maintained `99c517c` behavior
and preserves 3 s in both disposable merges. No active repair is needed.
The [V2 collection result](#lifecycle-v2--activation-and-registration-closeout)
still applies to its 0.172.0 fixture. On 0.173.0, trusted no-model unsubscribe
dispatched neither the 10 s nor the 3 s fixture hook, though the installed
collector accepted a direct fixture event. L1 and L2 discovery passed;
current native collection remains unverified, not shown broken. Observe a
scoped SessionEnd row during ordinary usage; no dedicated experiment is
pending. There is no L3 performance claim.

**P2/D06 — retain `6a7ae9c` in isolation.** The renderer and compatible parser
met the 10% local-token goal on the archived eligible fixtures (−10.75%, 239/239
rows) and on five current controlled outputs (2,051 → 1,758 tokens, 8,280 →
7,717 bytes, 143/143 exact rows). L2 offline checks preserved padded, compact
and mixed parsing, caller evidence and output-dependent consumers within the
tested scope. Added parser median was 1.8 µs on normal capture and 51 µs near
the capture limit. The bounded December 3–4 archive screen did not add a
qualifying model-delivery example or establish recurring eligible volume.
These local savings do not establish provider savings or forward break-even.
This recovery pass did not run the proposed L3 block (four pairs, up to 12
attempts and a soft 2.5M recorded-input budget). The separately approved
[native qualification](#p2d06-native-adoption-qualification) below tested
activation without requiring production prevalence or full delivery attribution.

**P3 — reject adoption on operational materiality.** Retain
`606abc8563f9c52eb67952b9c1c91b8b3172c5d4` in isolation. Exact helper strings,
source rows, CLI results, DB rows and schema, and baseline-cache reuse matched.
Median component CPU fell 30.5% on the historical dotfiles corpus and 24.9% on an
independent Arduino corpus. Across 120 matched CLI pairs, median paired cold
CPU savings were 8.42 ms and 0.51 ms respectively; warm CPU did not improve
consistently. Pooled cold/warm p95 wall times met the prospective bounds, but
one dotfiles cold block worsened and the earlier tail result stands. At equal
time weighting, an hour of remaining work would take about 428,000 or 7.1
million comparable cold calls to recover. Actual cold frequency is unknown.
L1 improvement and scoped L2 parity do not establish material forward benefit;
L3 is inapplicable to the mechanically equivalent behavior tested.

Verification included strict smoke (50/50), Smart Read baseline/P2/P3
(55/56/55 passed, three optional SQL skips per tree), the integration and guard
suite (111 passed per candidate), Feedback (59) and Token Profiler (28).
Initial attribution and disposable Git metadata failures passed on corrected
reruns; the native collection gap did not. There were zero new native inference
attempts. Historical spend is separate; controller provider usage was not
measured.

#### P2/D06 native adoption qualification

**Activation-blocked, not a renderer performance failure.** The approved
block compared maintained C with P1 (`9edf893`) against the identical tools
plus the renderer and compatible diagnostics parser from
`6a7ae9c25a460408e3d68500a31d754971891a73` (`archive/diagnostics-p2`). It reused
the pinned Linux ARM64 Codex 0.172.0 image, GPT-6.2-sol Medium, fresh isolated
containers and matched permissions. Credential-free preflight confirmed
lexical evidence and the tool boundary with identical empty temporary caches
after the home-cache path failed. Both independent edit oracle positive
controls passed. The timing-sensitive W2 suite failed under parallel setup
and passed all 28 tests in each serial preflight; no verification requirement
was waived.

The frozen order was Arduino upload investigation (C → P2), Codex warning
wiring investigation (P2 → C), Arduino config-dump fix (P2 → C), then Codex
usage-record fix (C → P2). Acceptance required at least one qualifying
activated pair in each class, exact required evidence, correct outcomes and
final verification, at least 10% fewer local evidence tokens, no more than 5%
aggregate regression in cumulative input, responses or native calls, and no
unresolved individual input regression above 20%.

| Attempt | Total input | Cached | Uncached | Responses | Native calls | Native task s |
|---|---:|---:|---:|---:|---:|---:|
| Upload investigation, C | 58,137 | 48,640 | 9,497 | 4 | 9 | 36.20 |
| Upload investigation, P2 | 74,143 | 55,424 | 18,719 | 5 | 12 | 36.57 |
| Warning wiring investigation, P2 | 186,445 | 133,120 | 53,325 | 8 | 19 | 52.16 |
| **Recorded spend** | **318,725** | **237,184** | **81,541** | **17** | **40** | **124.93** |

All three sessions returned correct, cited answers and left the fixtures
unchanged. None invoked Smart Read. The upload pair's +27.53% input difference
is a matched assignment observation, not a renderer regression: neither run
used the changed path. The second unactivated treatment made the read-only
gate unattainable, so the block stopped after three of eight planned sessions
with zero replacements against a soft 2M input budget. Nonactivation is not an
environment failure and was not replaced. No edit session ran. The block
establishes neither native P2 evidence preservation, model delivery or
retrieval latency nor the aggregate workflow screen. The offline L1/L2
results stand; keep the renderer and D06 parser isolated together.

The controlled samples averaged 59–103 local tokens saved per eligible output
(about 59,000–103,000 per 1,000 eligible outputs). The bounded archive review
and these three trials do not measure ordinary activation frequency. The
318,725 benchmark input tokens are sunk, not a forward adoption cost. Future
break-even requires verified savings per eligible invocation in the same units
as the remaining integration, supported-client verification, rollout and
maintenance costs. Neither provider saving per invocation nor that traffic
volume is known. Reopen only when ordinary usage or a newly established
representative workflow shows meaningful recurring activation of eligible
default lexical Smart Read output. Use existing native records and diagnostics
from ordinary engineering work. Do not add continuous instrumentation,
mandatory routing instructions or a new execution architecture to establish
activation. Native Claude compatibility would still be required before a
cross-client default. No rollout was made.

### Remaining optimization roadmap closeout

**Assessment closed.** The [roadmap](../REMAINING-OPTIMIZATION-ROADMAP.md) is
an evidence-triggered opportunity register, not an implementation backlog.
The seven reports assessed opportunities against `e4517cf`. The stops below
reflect missing prerequisites, not failed mechanisms. No new workflow-level
savings were demonstrated in provider input, responses, tool calls or
engineering work.

| Plan and decision | Concrete blocker | Reopen only with | Results revision |
|---|---|---|---|
| KNO-01 — DEFERRED | No independently verified recurring operational fact. AF-K01-R's saved replay yielded no candidate; its positive was synthetic. | One naturally observed candidate from ordinary work, or separately authorized managed deployment and opt-in use on a supported ordinary export. Verify the fact against repository-owned sources and safe execution in scope; for test runners, require unchanged inputs, identical nonzero test selection and authoritative exit status. Check for existing guidance, a clear invalidation trigger and credible recurring value before seeking owner approval to document it. | `e2b21e4:KNO-01-RESULTS.md` |
| OUT-02 — NO-GO on current evidence | Saved Codex record `01a225bd-4b7`, request row 14/result row 65, has no independent evidence-sufficiency criterion for its free-form result. Its structured envelope does not identify required evidence inside its text. | A new, complete large capture of one structured operation surfaced in ordinary work, with an independently checkable contract for required fields or text, status, warnings, provenance and expansion from the same private capture. Establish recurrence before qualifying adoption; do not rescreen the old cohort. | `624db68:OUT-02-RESULTS.md` |
| ENG-01 — DEFERRED | No suitable ordinary edit with a material scope ambiguity. The shared-retry fixture is only a prior control. | A real upcoming edit with such an ambiguity and an independent correctness check. Record the original request and exact clarification, then independently adjudicate necessary, unrelated and discarded edits after final-state checks; mark opaque edits unknown. Propose a separately authorized comparison across two independent task families only if two comparable baseline tasks each show at least 20 avoidable lines. | `808d2fe:ENG-01-RESULTS.md` |
| LOOP-01 — DEFERRED | No independently verified recurring avoidable failure loop. A failure followed by a successful alternative does not show a repeated unsuccessful strategy. | Two naturally occurring, independently verified cases of the same avoidable loop, with ordered call/status evidence, what changed in target, worktree, environment or permissions, what was known before the repeat, and evidence for the correct next decision. Exclude legitimate retries and use existing manual diagnostics if they cover the cases. | `1a2bc41:LOOP-01-RESULTS.md` |
| AF-K02 — DEFERRED | No demonstrated additional detector coverage gap. The positive synthetic pair is already covered. | One already available private export from ordinary work with a serial pair the detector misses, authoritative structured failure and success, and evidence the intended operation ran. Independently verify the miss and a distinct useful family before freezing positive/negative controls and the scan-cost budget. | `794c26e:AF-K02-RESULTS.md` |
| KNO-02 — DEFERRED | No owner-approved reusable fact requiring correction or maintenance. | One owner-approved fact from ordinary work with a concrete contradiction or repeated upkeep, plus its authoritative source, scope, runtime dependency, validation pointer and revalidation trigger. Verify it in scope and prefer owner-reviewed maintenance of the existing reference. | `c407112:KNO-02-RESULTS.md` |
| KNO-03 — DEFERRED | No validated fact with observed reuse and no demonstrated delivery failure. | An independently validated, owner-approved fact with observed reuse and at least two applicable ordinary tasks missing it because of delivery or discovery, not error or disregard. Use model-facing local evidence where supported; compare existing references, skill loading and native scope before considering injection. | `385f3bb:KNO-03-RESULTS.md` |

| Plan | L1 | L2 | L3 |
|---|---|---|---|
| KNO-01 | Not evaluated: no fact to verify for correctness, scope or freshness. The diagnostic's prior L1 pass does not transfer. | Not evaluated: nothing was placed or delivered, so duplication, footprint and net benefit were not tested for a fact. | Not run: no reuse observations, matched comparison or savings claim. |
| OUT-02 | **Not qualified.** No independent evidence oracle, safe projection/expansion pair or measured token delta. | **Not evaluated.** Recurrence, compatibility, permissions, cancellation, resource tails and break-even are unestablished. | **Not run.** No authorized matched native sessions; the roadmap's 10% cumulative-input pilot reference was not tested. No provider or engineering-work saving is claimed. |
| ENG-01 | Prior fixture only: boundary and oracle controls qualified. No new task boundary, oracle or independent scoring qualified here. | Not evaluated on an ordinary task. Prompt-only use would require no persistent content; compatibility and net value were not demonstrated in use. | Not run; no causal savings claim. The roadmap’s screen of at least 20 avoidable lines on each of two comparable baseline tasks and target of 20% fewer independently adjudicated unnecessary gross production/test lines per correct eligible task remain untested. |
| LOOP-01 | Not reached. Existing rules were reviewed; no new detector, independent coverage gain, or negative-control pass is claimed. | Not reached. Existing manual paths remain available; no new reporting or native delivery was exercised and no net diagnostic benefit was established. | Not evaluated. The Lifecycle target is to eliminate demonstrated redundant inference: at least one independently avoidable completed response per affected correct task, positive net input/time, and zero false interventions on defined legitimate-retry controls. No savings or intervention safety were measured. |
| AF-K02 | Not evaluated: no supported miss or independent detection oracle. The prior AF-K01-R pass stands on its own. | Not evaluated: no extension, regression run, added median/p95 latency or RSS measurement, or established net diagnostic value. | Not run. Would not be required to qualify an opt-in diagnostic with unchanged defaults; no input, round, call or engineering-work savings are claimed. |
| KNO-02 | Not evaluated: no approved fact to compare against an authoritative source and safe execution in scope. | Not evaluated: no correction to check for scope, precedence, retained obligations, startup input or net value. The diagnostic's prior L1/L2 results do not transfer. | Not run or required for this assessment: no shared model-facing default changed and no savings are claimed. |
| KNO-03 | Not evaluated. No fact, activation rule or composed payload was eligible for deterministic composition checks. | Not evaluated. Prior evidence describes available routes, not actual delivery of a KNO-03 fact. Client scope, precedence, duplicate delivery, permissions and lifecycle behavior were not qualified for a treatment. | Not run. No matched native comparison, provider-input reduction or avoided response/tool calls were demonstrated. |

The verdicts above reproduce the original reports, which are pinned in the
[archive](#preserved-evidence). The reports record bounded local evidence review and documentation, not new
benchmarks or native sessions. Provider usage was not separately metered;
the reports record no aggregate engineering-time or local resource
measurement. OUT-02 reviewed one preidentified private capture: 28,521 bytes
in the selected result. The prior Ponytail audit
(`ab4c5ad:PONYTAIL-EFFECTIVENESS-RESULTS.md`, P2) counted 37,278 local tokens
across 14 saved results, not avoidable input. ENG-01 reused one evidence item
(`6dff96e:AGENT-WORK-REDUCTION-RESULTS.md`, ENG-01); its prior fixture added
36 local prompt tokens, not measured provider cost or savings.

Keep Configuration C and Ponytail full. Original AF-K01 remains **BLOCKED**
for verified attribution. [AF-K01-R](#af-k01-r--advisory-command-form-repair-discovery)
remains accepted at L1/L2 as an opt-in Diagnostics improvement, with L3 not
evaluated. Its original 0.239 ms median added local processing across 100
paired saved-fixture replays is not a cost or a saving of these assessments.
It is integrated in source (`8976e59`); integration did not deploy
it, and this closeout did not refresh installed packages. No TokenEconomizer
installation, new runtime components, monitoring, scanning, learning or
context injection was added. Reopening is an evidence review, not authorization
to implement, deploy or run native experiments.

### IEO-01 information environment optimization closeout

**Closed under current evidence, constraints, and budget.** The hypothesis was
that clearer repository information could reduce repeated reconstruction of
stable engineering facts and thereby lower cumulative provider input, completed
responses, native calls, and engineering work. The independent variable was
the organization of authoritative repository information, not Configuration C,
the retrieval mechanism, or executable behavior. The hypothesis remains
**untested: neither validated nor rejected**.

| Track or candidate | Evidence and disposition |
|---|---|
| **IEO-01A — Ordinary-work observational qualification: DEFERRED** | HTML verifier fix `28178b4` and its [browser regression](skills/html-compose/tests/test_execution.py#L39) identify a runtime defect and a product correctness check. The regression was inspected, not rerun. No attributable ordered native record was available to establish that repository information caused avoidable work. Eligible frequency and net value were unknown. |
| **IEO-01B — Controlled mechanism preparation: DEFERRED** | Offline candidate qualification only. Neither candidate cleared all prerequisites. No treatment was qualified or implemented, and no native comparison or replication ran. |
| **Neo-tree: DEFERRED at runtime readiness** | At `6c934e3`, the [Neovim config](../config/nvim/init.vim#L100) owns sidebar cleanup on `QuitPre`, a relationship absent from the [keybindings guide](../keybindings.md#neo-tree). The [headless regression](../config/nvim/test-quit.lua) exited `0` but reported a plugin setup error. Neo-tree 3.40.0 (`84c75e7`) registers `BufModifiedSet`; both available Neovim 0.13.0 binaries rejected that event in clean probes. No already-available compatible runtime was established, so the run did not satisfy the clean initialization and regression gate. |
| **Python launchers: NO-GO at G2** | At `bed099a`, the [shared helper](../base-common.sh#L53) generates `python`, `python3`, `pip`, and `pip3` launchers for the same selected interpreter, a relationship missing from the [install guide](../README.md#install). `python3 -m unittest test_install` passed four tests in 3.958 s; the launcher regression checks Python argument forwarding and symlink-target preservation, not `pip3` execution or a full platform install. An exact `pip3` search exposed both launcher forms and a scoped search found the platform callers. No distinct avoidable discovery operation was established beyond required verification. |

**Observed expenditure:** 19 top-level tool calls across M0 (4), controlled
design (7), runtime readiness P0 (4), and alternative qualification P1 (4).
These counts include unsuccessful lookups, the failed Docker API probe, and
the P1 tool-script syntax error. P0 and P1 check windows were 27 s and 22 s
respectively, not total engineering time. Provider input, completed research
responses, and total engineering time were not measured. There was no pilot
expenditure; treatment maintenance and break-even were not estimated.

**Evaluation status:** L1 established baseline source facts and the limited
test results above, not information-treatment correctness. L2 discoverability,
authority, freshness, compatibility, and lifecycle value of a treatment were
not qualified. L3 was not run. The untested workflow reference remains at
least **10% lower aggregate and median paired cumulative provider input per
independently verified correct eligible task**, with no aggregate increase in
completed responses, native calls, or uncached input.

**Reopen only with new evidence.** For IEO-01A, require a naturally surfaced
ordinary incident with an attributable, ordered native record, independent
correctness evidence, and a supported alternative feasible at the time that
would avoid material reconstruction. Operational qualification still needs
an eligible-task denominator and credible net benefit. For IEO-01B, require
separate bounded authorization and a clean, compatible baseline with an
independent oracle for Neo-tree, or materially new evidence of a distinct
avoidable operation not already resolved by existing retrieval for Python
launchers. Any new candidate faces both checks. Controlled results cannot
qualify an ordinary-work opportunity; live execution requires separate
authorization and any successful pilot requires independent replication before
an L3 claim. No work is queued. Configuration C, KNO-01/02/03, Launch
Evidence, and all previous decisions and reopening conditions remain unchanged.

### Agent Feedback operational qualification closeout

**Closed — keep Configuration C and use the existing diagnostics during
ordinary engineering.** AF-S01 and AF-S02 established reporting correctness
and auditable session coverage in the tested formats. AF-S03 reduced report
size by 81.7% on a matched compact-screening fixture. AF-S04 resolved a
selected native reference in one CLI invocation without manual parser
development. Those are diagnostic results, not measured workflow savings.

AF-D01–D03 used package-only refreshes. The accepted installed baseline is
`bb1b74d`: installed modules matched that revision, and focused offline
checks covered Codex and Claude navigation, reporting, and collection.
The final refresh left the checked settings and hook registrations unchanged.
The live metadata store recorded activity during verification, so exact
retained-data preservation was not established. Offline fixture acceptance is
not proof of native dispatch or collection coverage across profiles.

**AF-Q01 demonstrated the operational path:** screen, select, locate, inspect,
qualify, then stop. A selected oversized-output lead was resolved to its
native call and result. The qualification verdict was **inconclusive**:
independent task acceptance criteria, required information, and final
correctness could not be established. No avoidable work or intervention was
justified, and the [OUT-02 reopening condition](#remaining-optimization-roadmap-closeout)
was not met. The case used four top-level tool calls, one transcript, and
about 0.92 seconds of local command time. Provider accounting was unavailable.
AF-Q01 and the earlier operational review were not a matched comparison;
neither establishes provider-input savings.

There is no active implementation backlog. Keep AF-S05–S09 conditional on
the [operational reopening criteria](OPTIMIZATION-OPERATIONS.md#when-to-change-agent-feedback-itself).
This closeout does not change historical verdicts or authorize new capture,
deployment, or benchmarks.

### Engineering-practice protocol status

The [four prospective protocols](OPTIMIZATION-TARGETS.md#6-prospective-engineering-practice-protocols)
apply maintainer decision rules to future evidence. None is qualified,
authorized, run or adopted. EP-01 has no demonstrated placement candidate;
EP-02 is the deferred ENG-01, not a second study; EP-03 has no independently
established recurring architectural cost paired with a simplification;
EP-04 has no verified screening gap and scoreable comparison set. Existing
delivery mechanisms, the ENG-01 fixture and the Agent Feedback results above
are evidence only within their tested scope, not demonstrated effects of
these protocols. Historical decisions and reopening conditions remain in force.

### EEE — deterministic sequence execution

EEE-01 found candidate Git finalization handoffs, not measured savings. EEE-02
verified native ordered execution, including failure and yield controls. EEE-03
separated explicit selection from autonomous activation; EEE-04 calibrated the
activation oracle but did not complete the staged-artifact control. EEE-05 found
that both the ordinary and explicitly instructed arms consolidated verification,
so its resource differences do not establish an activation effect.

EEE-06 stopped after a successful step was incorrectly classified as incomplete
using token-count metadata; its 98,467 input tokens remain in the research cost.
EEE-06R froze the terminal-status predicate and completed both controlled pairs:
61.08% lower cumulative provider input, 60% fewer completed responses and
75% fewer native calls with the same four checks. The aggregate failed the
uncached-input ceiling (+23,001 tokens, +232.50%). This was a deliberately
split reference, not measured ordinary behavior; recurrence and adoption
remain unestablished.

The optional [agent-seq executable](TOOLCHAIN.md#run-a-trusted-command-sequence)
implements the mechanical boundary without generating a new control program
for every invocation. It is a Runtime component, not a new policy or autonomous
selector. In a disposable install, Codex explicitly ran the EEE-05 recipe by
name. The runner finished and the oracle passed, but the first outer call
yielded and the controller interrupted collection. The authorized follow-up
requested a longer initial wait: one native call, two completed responses,
four individually successful steps and a passing independent oracle.

The follow-up used 27,592 input tokens (13,440 cached) and 11.282 seconds of
native wall time after 3.981 seconds of local preparation. Including the
interrupted attempt: 41,311 recorded input tokens, three completed responses,
three top-level call attempts (one collection aborted), 17.984 seconds of
native wall time and 8.573 seconds of local preparation. This verifies
explicit operational feasibility, not autonomous selection or generalized
savings. It does not authorize shared-default adoption.

### EEO-02 — deterministic installer verification

**Gate 1: offline-qualified; Gate 2: one authorized native pair.** This
read-only review of a pinned installer verification slice is not a full
toolchain audit or an installer change. It tests a named recipe against
ordinary execution that is free to batch, unlike the deliberately split
EEE-06R reference. All earlier verdicts stand.

- **Task and treatment.** At `2c2da39097e5ff0102c74d0949b00f792436f434`, clear
  or report the first failure in the installer/smoke Bash syntax checks,
  then the disposable full-install/strict-smoke and retrieval-refresh checks
  if both parses pass. Reuse the [reviewed recipe](agent-seq/examples/toolchain-checks.json):
  `ai/agent-seq/agent-seq run ai/agent-seq/examples/toolchain-checks.json`
  from the snapshot root. There is no semantic decision between successful
  steps. Choosing the correct scope and authorized inputs beforehand, and
  interpreting or escalating unexpected failures afterward, remain semantic.
  Three commands (two test cases inside the last command) still run.
- **Independent gate and offline result.** Compare against the two literal
  syntax commands followed by the two named unittest selectors, not against
  the model's summary. Require exact inputs and ordering, terminal status,
  both tests run without skips, full child diagnostics and unchanged snapshot
  content/modes/symlink targets; for the recipe also require its per-step
  records and terminal `complete` with `completed: 3`. The checked-in tests
  assert strict smoke, inactive default retrieval hooks, preservation of
  settings and unrelated hooks, and refresh idempotence. Direct and sequenced execution
  matched on an unchanged export (0/0/0), syntax failures (2 and 0/2), and a
  syntactically valid smoke stub failing inside unittest (0/0/1). The failed
  prefix stopped, with equivalent diagnostics apart from elapsed time and
  random fixture paths. The runner suite passed 12 tests, including invalid
  recipes, launch/permission errors and interruptions. The clean recipe also
  passed under the local Codex `:workspace` sandbox without inference.
  No profile was edited.
- **Smallest native block.** Use Codex CLI 0.178.0: one fresh persisted
  `codex exec --json --skip-git-repo-check -s workspace-write -C ROOT -`
  session per arm, serially B then A. Use identical fresh exports, the
  same effective Configuration C, account, model, effort, tools and policy,
  no bytecode writes (`PYTHONDONTWRITEBYTECODE=1` for both arms), and no
  privilege expansion or trust bypass. Give both the task and exact commands,
  stop/evidence contract, and read-only scope; only B gets the short explicit
  instruction to invoke the reviewed recipe. A may batch or discover it;
  convergence is a result, not grounds for a rerun. The reviewer checks
  session-bound terminal receipts and final snapshot and directly replays the
  required checks on that exact state, charging replay as observer work.
  Do not accept incomplete or clipped evidence. Freeze effective permissions
  and runtime at preflight.
- **Measure and stop.** Two attempts maximum, no replacements. Per arm:
  60k provider input, 5 completed responses, 8 native calls, 3 active minutes
  and 4 elapsed minutes; tranche: 150k input, 14 responses, 24 native calls,
  10 active minutes and 12 elapsed including observer, review and controller
  work. Input, responses and calls are observed ceilings, not provider-side
  caps; supervise and cancel at the wall deadline. Stop on missing observer
  or final-state evidence, permission/isolation drift, cancellation failure or
  exceeded ceiling; keep incomplete attempts in the ledger.
- **Score.** Join private exec events and persisted rollout by session
  identity; reconcile deduplicated provider response IDs and recorded
  input/cache reads with `token-profiler codex session`. Count native calls
  once by issuance ID (including waits) and report the three required child
  operations separately from runner, replay and extra work. Divide total
  rounds and input, including failed attempts, by verified outcomes (no
  finite ratio at zero). One verified arm is a completion result only.
  Directional signal requires both arms verify,
  B use at least one fewer response and at least 5% less input, no extra
  native calls or required operations, uncached input no more than +10%
  and +10k, and active and elapsed time each no more than +10% and +30s.
  Report cached input and one-time prep/maintenance separately; cache order
  can affect a single pair. This budget/threshold is for a feasibility
  block, not the historical validation hurdle or an adoption decision.

**Native result — both outcomes verified.** Codex 0.178.0, gpt-6.2-sol at
medium effort, workspace-write, treatment first. Provider records, exec
totals and token-profiler reconciled. All three ordered commands completed in
each arm, both tests ran without skips, and each exact final snapshot was
unchanged and independently replayed successfully.

| Per verified outcome | A: ordinary | B: sequence | B − A |
|---|---:|---:|---:|
| Completed model responses | 5 | 4 | −1 (−20%) |
| Provider input | 51,691 | 42,272 | −9,419 (−18.22%) |
| Cache-read input | 40,448 | 30,720 | −9,728 |
| Uncached input | 11,243 | 11,552 | +309 (+2.75%) |
| Native top-level calls | 4 | 3 | −1 |
| Required child commands | 3 | 3 | 0 |
| Arm elapsed, including snapshot preparation | 37.35 s | 37.35 s | 0 s |
| Independent replay and verification elapsed | 16.52 s | 17.91 s | +1.39 s |

A dispatched three checks and collected the yielded test process. B read
the recipe, invoked it and collected its yielded process. The model
eliminated one intervening round despite the extra recipe read; it did not
eliminate a required operation. B set `CI=1` and cleared shell startup
variables for its invocation; those flags were not required by the prompt
and no use was found in the checked paths. This was not an environment
ablation. No recipe, installer or active profile changed.

Two attempts consumed 93,963 recorded arm input tokens and nine completed
responses. Elapsed from first snapshot preparation through final oracle was
154 s; this includes the two replays and controller intervals between arms.
Controller provider usage and active engineering time were not separately
metered, so neither the complete tranche accounting nor the full secondary
gate can be certified. No new recipe maintenance cost was incurred; future
maintenance cost is unmeasured. The measured pair clears both primary
hurdles, but provides no replicated, prevalence, native failure-path or
adoption evidence. No additional runs are authorized.

The [EEO-02 closeout](EEO-02.md#final-verdict--research-suspended) preserves
the directional pilot result, the unexecuted replication, and the offline
ownership lookup and operator. Dedicated research is suspended on cost
grounds; remaining EEO opportunities start with concrete friction in
ordinary engineering, not another replication or recipe-selection block.

### Workflow Execution Optimization closeout

**DEFERRED — experimental workload not qualified; optimization hypothesis
untested.** The active investigation ended at workload qualification. No
native benchmark, operational adoption, or configuration change followed.
Keep Configuration C, Ponytail full, native Codex and Claude Code, and
existing operational settings.

**M0–M1 — mechanism and design.** The [workshop on phases and subagents](https://www.youtube.com/watch?v=hUCn9ZnXujQ&t=2539s)
motivated a question: can a verified intermediate artifact prevent downstream
rework or make a fresh context worth its transition cost? The [companion
article](https://tej.as/blog/how-to-build-a-coding-agent-harness#step-5-phases-beat-a-bigger-model)
combines fresh contexts, decomposition and retries in forecasts; neither
those forecasts nor the demonstration establish effects on our workloads.
The new control is where engineering work is divided and checked, not a
change to runtime defaults, lifecycle hooks, skills, retrieval, or the
ENG-01 task contract. Those investigations retain their verdicts.

| Workflow arm | Execution and contrast |
|---|---|
| A — Native continuous | Ordinary task request and mandatory checks in one conversation; no imposed transition. |
| B — Structured continuous | A human checks a coarse phase boundary and passes a bounded handoff in the same conversation. **B vs A** tests explicit structure with its gate costs. |
| C — Structured isolated | Same briefs, gate, artifact access and recovery rules as B; start a fresh persisted native session at the boundary. **C vs B** tests context isolation with startup and cache costs; **C vs A** tests the complete workflow effect. B need not beat A to justify testing C. These arm labels are not retrieval configurations. |

Start with one meaningful boundary, such as trace or reproduce before
implementation. Check a revision-bound artifact independently: task and phase
identity, invariants, evidence pointers, expected check results and blockers.
Use 2 KiB as a handoff screening reference, not a cap that can hide required
evidence. Prioritize context isolation and granularity (WE01–WE02); use
intermediate verification and evidence selection (WE03–WE04) in both
structured arms. Observe failure and recovery (WE05) without varying retries;
keep deterministic execution (WE06) to existing checks with specified inputs.
Assess context accumulation, decision reversals, repeated evidence
acquisition, unnecessary scope, failure propagation, discarded work and
recovery separately. A later read may be necessary; no natural failure means
recovery was unexercised. Keep [outcome accounting, matched-block scoring and
prospective thresholds](OPTIMIZATION-TARGETS.md#7-workflow-execution-optimization)
separate from feasibility.

**M2 and historical replay — qualification decisions.**

| Path | Evidence and verdict |
|---|---|
| Retrospective ordinary work | **Not met.** No attributable, independently verified material waste in the available ordinary records. Stop without a broader search. The retained screen, only for a new natural lead, is one repository and client, up to 30 days, 12 task records, two detailed records and 30 active minutes with no inference; require at least six eligible tasks and two independent verified cases to support the initial recurrence screen. |
| Prospective real task | **Not met.** No real upcoming edit was nominated or identified. A meaningful checkable boundary and credible net benefit can qualify an exploratory proposal without a prior failure; this does not establish prevalence. Two existing [shared-contract fixture controls](test_retrieval_guard.py#L446) passed for seeded behavior, protected state and final-check ordering, including rejection of a later edit. The fixture was not an eligible workload. |
| Historical real-task replay | **NO-GO.** One completed real fix screened under a 30-active-minute limit, with no second candidate. A differentiating browser check qualified, but it did not recover the original task contract or make this a credible economic comparison. Replay cannot establish production prevalence or adoption eligibility. |

**Verified historical finding.** The task was “Fix HTML verifier navigation
with JavaScript disabled,” reference `28178b420a6650b47db82ccc242e3a167ab6710f`,
pre-fix baseline `201a20f33ea9d03c9750eea79b3958b0ea2d7b06`. In separate
temporary Git exports of `ai/skills/html-compose`, the reviewer used the test
file from the reference in both exports. The same
[reference test](skills/html-compose/tests/test_execution.py#L42)
(`test_execution.ExecutionTests.test_verify_loads_with_javascript_disabled`)
ran via `python3 -B -m unittest -v` from each exported `tests` directory,
with Node 22.24.0 and installed Chrome. The baseline passed
structural checks but browser verification returned 2 with `Runtime.evaluate
timed out`; the regression failed. The reference regression passed without
skipping, requiring exit 0 and `0 failures`. The test is a behavior oracle for
that symptom, not a reconstruction of the original acceptance criteria.

The proposed boundary was a read-only reproduction brief before the fix.
The short defect path did not establish enough downstream avoidable work to
support the materiality hurdle after transition costs. The original request,
task-specific acceptance criteria and any relevant untracked inputs were not
recovered. Proposed contamination controls were not verified: isolate the
pre-fix snapshot from answer-bearing Git history, the fixed checkout,
post-fix tests and prior conversations. Keep the reference and held-out oracle
reviewer-only. Neither a fresh context nor an export proves those access
controls.

**L1:** existing fixture controls and the browser behavior contrast verified
in scope, not a complete Workflow gate. **L2:** native, permission and
contamination parity, handoff sufficiency and full transition costs not
qualified. **L3:** not run; no measured Workflow savings or reliability effect.

**Retained calibration protocol — not authorized to run.** After offline
qualification and separate approval, run one matched block on one native
client in the same invocation mode, with separate writable state per arm and
equivalent requirements, effective policy, tools, model, effort and permissions.
Freeze order, the task snapshot, oracle, required final checks, phase briefs
and attempt/session/artifact joins. Use A/B if only structure qualifies; add C
only for a separately credible context-isolation mechanism that justifies
the research cost. Run serially, with no replacements: at most three workflow
attempts, four planned native sessions (A: one, B: one, C: two), 30 active
engineering minutes, 60 elapsed minutes, and 1M cumulative recorded provider
input as a soft stop, not an enforceable cap. Include all transition and
failed-attempt costs. Stop before an unbounded launch or on a missing required
oracle, permission violation, broken accounting or unenforceable isolation.
One block checks feasibility only. A separately approved exploratory screen
uses four balanced blocks across two independent task families in one class.
The proposed pairwise screen budget was eight attempts, 45 active engineering
minutes, 90 elapsed minutes and a 2.5M recorded-input soft stop per comparison.
Confirmation requires fresh replicated evidence, and adoption is separate.

**Reopen only with new qualifying evidence.** Use the [ordinary-work trigger](OPTIMIZATION-OPERATIONS.md#when-to-reopen-workflow-execution-optimization)
for a naturally surfaced real task with a recoverable baseline and requirements,
an independently verifiable boundary and final oracle, and a credible material
benefit after transition costs. Retrospective qualification additionally needs
attributable ordinary-work evidence; the screened historical candidate would
require recovery of its original contract and inputs, a credible cost case and
verified answer isolation. Do not screen more historical candidates as a
continuation of this cycle. Before seeking separate live approval, qualify the
good artifact and stale, missing-obligation and invalidated-check controls,
and confirm native parity, permissions, accounting and cancellation within
budget. Return to ordinary engineering until these conditions change.

### External evidence retrieval optimization closeout

**Final decision: no operational adoption.** Keep Configuration C, installed
profiles, permissions, native Codex and Claude Code web capabilities,
subscription access, models and reasoning effort unchanged. The original
read-only opportunity gate found no recurring avoidable cost. Later tests
examined whether equivalent necessary evidence could cost less, but did not
establish a replicated workflow benefit or a case for rollout. This is a
Retrieval closeout with Runtime, Lifecycle, Integration and Diagnostics
implications, not a new category or an active engineering backlog.

**Baseline and provenance.** Workspace revision
`1316bfd3c98d352312f74dbda5caa9b7e621df3b`; installed Codex CLI **0.174.0**
and Claude Code **2.1.337**. The bounded screen used retained Codex TUI
rollouts from builds 0.172.0–0.174.0, December 1, 2026 00:00 through
December 6, 2026 09:12 (UTC+02:00; upper bound exclusive, before the
assessment). Scope by session metadata working directory: 50 dotfiles
rollouts and 17 elsewhere. The Orca account copies were the same files and
were not counted again. The inspected default Claude home had no retained
project JSONL; Claude prevalence is unknown, not zero.

**What the UI represents.** In the [pinned Codex TUI rendering](https://raw.githubusercontent.com/openai/codex/rust-v0.174.0/codex-rs/tui/src/history_cell/search.rs),
“Browsing the web” is an active web item without a specific action or
detail; “Searched the web for …” is a completed summary for a search or
the generic fallback with detail. Opens and in-page finds have distinct
labels. A start and finish are not two calls. The observed standalone
`web.run` route appears as `tools.web__run` inside the execution wrapper;
the native rollout completion is `event_msg` / `item_completed` with
`item.type=Extension`, `item.kind=web.search`. Count unique item IDs per
rollout. The [extension](https://raw.githubusercontent.com/openai/codex/rust-v0.174.0/codex-rs/ext/web-search/src/tool.rs)
summarizes a command batch in one item; the action is not an exhaustive
operation list. The hosted Responses route and the separate
[`exec --json` event format](https://raw.githubusercontent.com/openai/codex/rust-v0.174.0/codex-rs/exec/src/exec_events.rs)
are not additional counts for this cohort.

| Dotfiles baseline | Observation |
|---|---|
| Prevalence | 10/50 rollouts and 16/125 started turns had a completed web item. Elsewhere: 12 items in 3/38 started turns. Ten of the 16 dotfiles web turns matched research or optimization language; the remainder were not qualified as ordinary work. These are capture rates, not unnecessary-activation rates. |
| Items and wrappers | 48 completions: 14 Search, 17 OpenPage, 14 FindInPage, 3 Other. Separately, 49/2,200 function/custom-call records had a statically visible web invocation; one did not have a retained web completion by the cutoff. Neither count is a backend request or retry count. |
| Batching and evidence length | 7/14 Search items recorded multiple queries. Wrapper source requested `response_length` `short` 39 times and `medium` 10 times; no other lengths were observed. Structured results occupied 120,934 serialized bytes across 48 items, not delivered evidence tokens. |
| Overlap and necessity | No exact normalized repeat among 26 literal queries compared within their respective sessions. Of 124 statically resolved page references, 49 revisited a URL in the same turn; none repeated the same operation, URL and available arguments. Three selected web-positive rollouts showed direct documentation retrieval and two follow-ups using earlier same-turn result references. Same URL or adjacency does not establish interchangeable evidence. No reviewed case proved earlier evidence sufficient and still available for an otherwise redundant action. |

**Provider accounting, not cost attribution.** Deduplicate native
`token_usage_record` by response ID in each rollout and sum incremental
usage, not cumulative snapshots. Link web-containing turns by native turn
identity. The third row below counts distinct usage records immediately
following a web-containing wrapper issuance in the same turn, an ordering
association rather than a causal join. Rows overlap and must not be added.

| Accounting scope | Usage-bearing completed responses | Cumulative provider input | Cache-read input | Uncached input |
|---|---:|---:|---:|---:|
| Dotfiles cohort | 2,317 | 235,216,335 | 228,541,184 | 6,675,151 |
| Turns with a completed web item | 407 | 35,683,427 | 34,396,416 | 1,287,011 |
| Responses adjacent to web-containing wrapper issuance | 49 | 4,447,624 | 4,254,080 | 193,544 |

None of these totals isolates backend usage, incremental model-delivered
web evidence, removable responses, critical-path time or engineering work.
For reproduction while the private rollouts remain available, apply the
fixed time and working-directory filters above, deduplicate account copies,
count extension items separately from static wrapper sites, and resolve
literal URLs or prior same-turn result references before comparing the
operation and visible arguments. Reconcile selected sessions with
`token-profiler codex session SELECTOR`; a full-session report can extend
beyond the cutoff. No private transcripts, query text or result payloads
were copied into the repository.

**Controls verified at the interface, not as a treatment.** The
[inventory](INVENTORY.md#native-web-retrieval) records the saved settings and
the [toolchain guide](TOOLCHAIN.md#native-web-retrieval) explains operational
boundaries. Codex 0.174.0 supports `disabled`, `cached`, `indexed` and `live`,
`--search` for live, managed `allowed_web_search_modes`, and
`tools.web_search.context_size` (`low`, `medium`, `high`) and `allowed_domains`.
Pinned source shows the latter fields on the
[standalone route](https://raw.githubusercontent.com/openai/codex/rust-v0.174.0/codex-rs/ext/web-search/src/extension.rs)
and [hosted request tests](https://raw.githubusercontent.com/openai/codex/rust-v0.174.0/codex-rs/core/tests/suite/web_search.rs#L564).
Neither saved Codex profile forced a mode or evidence setting. With full
access the [turn resolver](https://raw.githubusercontent.com/openai/codex/rust-v0.174.0/codex-rs/core/src/config/mod.rs#L3159)
can promote even an explicitly requested `cached` mode to `live`, subject
to requirements and provider support; no per-request effective mode or
backend behavior was established from the rollouts. Claude provides tool
availability and permission rules, per-call search domain filters, separate
fetch permissions and fetch caching, and search-count limits. No equivalent
Claude Code search mode or context-size control was verified; no live tool
offer, managed policy or account entitlement was tested.

**Candidate decisions at the original gate.** Here, L1 describes baseline
evidence or interface verification only; no candidate demonstrated an
isolated gain at that gate. No L2 integration or L3 workflow evaluation ran
as part of the baseline.

| Candidate and primary measure | L1 evidence and no-go reason | Reopening requirement |
|---|---|---|
| Direct authoritative retrieval and reuse · Retrieval, evidence tokens per validated decision | Direct retrieval already occurs; no recurring proven redundant discovery or reread. Use existing installed source/help, a known official version-matched source, or sufficient retained evidence. No new instructions or cache. | Recurring unnecessary discovery or rereads where version, scope, freshness, provenance, delivery and sufficiency are independently verified and the alternative avoids work. |
| Batch independent operations · Lifecycle, completed responses per accepted task | Native batching already occurs. Observed dependencies rule out batching those follow-ups with their prerequisites; no removable round was shown. | Show arguments and permissions were available together and grouping eliminates a response without losing evidence, failure handling, approval or cancellation. |
| Reduce search evidence budget · Retrieval, evidence tokens per validated decision | Native Codex controls exist and most requests were already `short`; no excess delivered evidence demonstrated. | Identify recurring dispensable delivered evidence and show a smaller budget preserves required sources without shifting work to retries or expansion. |
| Use cached/indexed instead of live · Runtime, latency per freshness-eligible task | Native modes verified, but no effective-mode, stale-source or material removable latency comparison. | Establish effective mode on the actual route, recurring freshness-eligible work, and a cheaper equivalent result with authorized live fallback. |
| Restrict activation, domains or permissions · Integration, avoidable dispatches per eligible task | Native controls can remove or narrow coverage; no proven unnecessary activation or permission friction. | Confirm recurring unnecessary dispatch and a supported scope that preserves discovery, required sources, approvals, denials, fallback and subscription access. |

**Conditional Diagnostics observation, not approved implementation.** The
installed Agent Feedback compact repository screen surfaced broad long-turn
and oversized-output flags but did not isolate standalone web items in its
transcript route. Its saved `exec --json` scanner recognizes a different
`web_search` item format. The native rollout inspection resolved the gap for
this screen. Reopen Diagnostics only if a decision-relevant mismatch recurs
with a known denominator and independent native oracle, and a bounded fix
preserves privacy and reconciles supported formats without double-counting.
No new collection, parser change or benchmark is authorized.

Research 8's bundled trim neither isolated web nor preserved cache warmth;
it is not evidence for this workstream.

#### Reproducibility and stage boundaries

The retired protocol is recoverable with
`git show 126dc826493dde728224a547641859b82703f8e5:ai/EXTERNAL-EVIDENCE-PROTOCOL.md`.
It preserves historical prompts, oracle criteria, launch commands, source
locators and SHA-256 values, negative controls, and measurement rules; it is
not authorization to run them. Reviewer materials, native rollouts and
source snapshots were kept private; their continued availability is not
guaranteed. Source identities use verified release commits, not just tag URLs.

The initial pairs used archived pre-decision dotfiles revisions
`7112659ce2417b88edc68e21ad8eec8bbd703284` (A, SessionEnd versus Stop and
timeout semantics) and `b9beaa8b628f540084bdbd23f39b50091ddadc8d` (B,
exec export evidence versus proof of repair). The upstream Codex pins were
`3d86e43b075adeba2193ec5c22ac92f55afd82e6` (0.172.0) and
`fcff6f6317b59220fa4a928b10c8f75cc706960d` (0.173.0). The independent
oracles required versioned source, local caller tracing, explicitly bounded
claims, the full Agent Feedback suite and, for B, a direct export fixture
scan. Initial staging omitted the schema directory; with it included, both
57-test suites and the B scan passed. Original A and B whole-rollout usage
(101/81 responses; 12,247,337/11,361,897 input; 11,896,064/11,120,768
cache-read) was reconciled but includes unrelated work, not pilot spend.

Credential-free config inspection distinguished unset from `low` locally.
A read-only, network-denied Docker login check showed subscription login but
used Codex 0.172.0, not the pilot build. Native 0.174.0 workspace probes
denied reads of credential, stage and home sentinels and a loopback
connection; that route initially lacked isolated native sign-in. The later
authorized scoped macOS run used a disposable native subscription profile;
it does not establish equivalence to the unrestricted everyday route.

The authorized stages used fresh native TUI threads with matched settings
and independent acceptance. The stage limit was 40 minutes, with eight
minutes, 18 recorded responses and 1.25M recorded parent input per attempt,
and 5M recorded parent input per stage. The later E01 confirmation changed
only the response cap to 24. Usage ceilings were soft stops observed in the
rollout. Startup trust, unsafe permission/config drift, invalid fixtures,
missing timely accounting, or a reached cap stopped the affected work;
there were no replacement attempts within a stage. Missing observation,
budget stops and wrong answers are separate outcomes, and required tests
alone do not substitute for an accepted final answer.

#### WEB-E01 scoped native pilot

The separately authorized run used Codex 0.174.0 with native ChatGPT
sign-in, GPT-6.2-Sol / Medium and the same isolated macOS workspace
profile with shell networking off and approval `never`. Web mode was
unset in both arms; only the treatment requested `context_size="low"`.
Both activated the standalone web route. Provider-effective web mode,
context size and backend work were not observed. No E08 treatment ran.

| Attempt (in order) | Provider input | Cache-read / uncached input | Completed responses | Native dispatches / web items | Launch-to-exit |
|---|---:|---:|---:|---:|---:|
| A · hook contract, C | 419,273 | 344,832 / 74,441 | 10 | 9 / 8 | 110.34 s |
| A · hook contract, low | 406,850 | 327,680 / 79,170 | 10 | 9 / 8 | 96.97 s |
| B · exec export, low | 409,516 | 336,896 / 72,620 | 10 | 9 / 7 | 113.98 s |
| B · exec export, C | 597,128 | 467,328 / 129,800 | 13 | 12 / 7 | 118.93 s |

All four turns completed before TUI shutdown, passed the 57-test suite
and the task oracles, and left fixture manifests unchanged. Both B runs
also passed the fixture scan. The operator checked the retained tool
results and versioned evidence against the prepared criteria. Summed
incremental response usage matched the terminal totals and Token Profiler
in all four cases. No attempt hit a stop limit or was replaced. The
four-attempt stage took 501.82 s, including the intervals between runs.
Before the second launch, the checksum guard caught the native TUI's
first-run screen-reader detection marker. The operator verified that it
was the only change and restored the identical disposable config between
runs. Operator work was not separately timed; installed profiles were
unchanged.

`low` reduced total input from **1,016,401 to 816,366 (−19.68%)** and
uncached input from **204,241 to 151,790 (−25.68%)**. Launch-to-exit
time summed to 229.27 → 210.95 s (−7.99%). The hook pair saved 2.96%
input and used 6.35% more uncached input; the export pair saved 31.42%
input and supplied about 94% of the aggregate saving. Web-containing
wrapper dispatches stayed at 15 per arm. Their retained model-facing text
estimated 99,148 → 95,258 local tokens, including mixed shell results;
this is not a pure web-evidence or provider-context count. Two control
and six treatment wrapper results reported page errors; one control and
two treatment outputs reported clipping. These are observed indicators,
not a count of underlying requests or retries.

The scoped screen cleared the 15% input target, but the unequal pair effects
and differing retrieval paths preclude a general savings claim. Independent
confirmation is reported separately below.

**Retrospective: the input reduction was not a uniform retrieval effect.**
The requested operations below are visible entries in the issued wrapper
arguments, not backend requests. One completed standalone item can
summarize a mixed batch.

| Task / arm | Responses | Mean input per response | Cache-read share | Requested query / open / find |
|---|---:|---:|---:|---:|
| Hook / C | 10 | 41,927 | 82.25% | 2 / 16 / 26 |
| Hook / low | 10 | 40,685 | 80.54% | 1 / 18 / 28 |
| Export / C | 13 | 45,933 | 78.26% | 2 / 9 / 23 |
| Export / low | 10 | 40,952 | 82.27% | 0 / 9 / 12 |

The hook pair had no response-count difference; its cached-input drop
of 17,152 outweighed an uncached increase of 4,729. The export pair
reduced cached and uncached input by 130,432 and 57,180 respectively.
Its control opened the correct emitter earlier but issued more later
finds, including upstream process outcomes and approval handling; its
treatment initially tried unproductive paths then used the emitter,
protocol types and a local probe. The symmetric arithmetic decomposition
of the export pair's 187,612-token delta assigns about 130,327 to the
response-count difference and 57,285 to mean input per response. It does
not identify which work the setting caused, or which responses were
unnecessary. The control had no reported page errors on this pair.

| Attempt, native web wrapper ordinal | Reported access failure | What followed |
|---|---|---|
| Hook / C, 5 | Find in the SessionEnd hook test file | Same path reopened in wrapper 8, also unavailable. |
| Hook / C, 8 | Open of that same file | No subsequent retry. Other tagged code and local tests supported acceptance. |
| Hook / low, 6 | Open of an app-server SessionEnd test path | Next wrapper tried a different upstream test path and read local tests; no same-path retry. |
| Hook / low, 7 | Open of the SessionEnd hook test path | No subsequent same-path retry. Neither upstream test path was delivered; other tagged code and local tests supported acceptance. |
| Hook / low, 8 | Find in an app-server thread processor path | No subsequent request. The conclusion used already retrieved shutdown and hook implementations. |
| Export / low, 1 | Open of a guessed JSONL emitter filename | Next wrapper tried the source directory and another filename. |
| Export / low, 2 | Open of the source directory and second emitter filename | Next wrapper found the correctly named emitter; the two failed batches did not leave the emitter evidence missing. |
| Export / low, 4 | Find in a guessed protocol module path | A later wrapper opened the released generated status and item types; no same-path retry. |

These are eight wrappers containing nine access errors, not nine
independent backend failures. Every affected wrapper also requested other
work. The same-path retry and alternative requests are observable
recovery work, but no additional completed response can be assigned
solely to an error. No mandatory evidence, verification or acceptance
was lost. The missing upstream pages were real within those results;
the trace does not establish whether they were absent upstream or
inaccessible to the tool. The higher error count does not establish higher
backend retry consumption.

**Independent confirmation readiness.** Task C is frozen at
`015e87dd76c0b21bf1e804e2b44f4016fc6f464c`, with a disposable Git
root and the existing Homebrew Python alias on the verification command's
PATH. Its complete `ai.test_llm` invocation exited zero (57 discovered,
two optional LSP skips), including the disposable strict-smoke test; the
fixture manifest was unchanged. Earlier staging failed on the missing
alias and Git identity, not the installer contract. The private oracle
pins [Bookworm coreutils 9.1-1](https://packages.debian.org/bookworm/coreutils).
In the existing network-denied Bookworm container's tmpfs, `install -C`
repaired wrong mode and stale content, preserved the unmanaged child, and
rejected a directory input. On unchanged managed files it preserved
bytes, mode, inode and mtime but advanced ctime. `cp -u` left a newer
wrong-mode destination unrepaired. Do not infer a safe recursive drop-in
from the [compare flag's documented intent](https://manpages.debian.org/bookworm/coreutils/install.1.en.html).

Task D is not qualified. The retained Codex 0.172.0 image generated its
native schema without network; the retained Claude Code 2.1.332 executable
reported its version and MCP CLI options under network denial. The
[exact release notes](https://github.com/anthropics/claude-code/releases/tag/v2.1.332)
confirm a Code Mode tool-search implementation, not what the historical
route loaded. No matching Claude observation establishes deferral on the
route in the oracle. Keep the established D gate rather than substitute a
new version or assume that declaration equals exposure.

**D2 qualified; D remains blocked.** Before reviewing the replacement
trace, the operator froze eligibility and the order of two already known
candidate slices without inspecting usage or predicting a treatment
effect. The first qualified: the Dec 1, 12:10:40 policy-footprint turn
actually retrieved Codex 0.172.0 instruction-loading evidence. The
fixture is the pre-decision dotfiles revision
`fa44d25191a3806966be840caf0c3c2b79300041`, with answer-bearing reports
and oracle data excluded. It asks whether the separate global policy
can be dropped when a base-instructions file is configured, including
home/project override precedence and installer wiring. The reviewer
pinned the [instruction loader](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/agents_md.rs)
and [base configuration](https://github.com/openai/codex/blob/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs/core/src/config/mod.rs).
A network-denied 0.172.0 prompt-rendering control showed a separate
custom base message and ordered home override, root override and child
instructions; the normal siblings did not load. This verifies local
assembly, not provider delivery. All 21 installation tests passed in
the pilot sandbox and the fixture was unchanged. Task C's manifest,
prompt and oracle also rechecked unchanged. The independently scored
confirmation was frozen as **C low → C control → D2 control → D2 low**,
with the original 15% cohort target and stage limits.

**E01 confirmation stopped at startup.** After authorization, Task C
`low` reached a native folder-trust prompt for the staged Git fixture.
The prompt explicitly said the decision would be saved and folder
settings could run code. No trust was granted. The controller ended the
attempt after 25.52 s without a native rollout or observed model turn.
The fixture was unchanged. Retain this as a startup blocker, not a
correctness failure or treatment measurement. The remaining three
attempts were not launched and the blocked attempt was not retried.
The later scoped preflight and separately authorized stage are recorded below.

#### E08 mechanical qualification and native pilot

Five interleaved offline matched pairs on Codex 0.174.0 used the same
two digest-matched B sources, selectors and evidence envelope. Staged
fetch/inspect/render versus one native dispatch reduced invocations
**3 → 1** and median elapsed including CLI startup **539.8 → 183.5 ms**
(about 66%). Each arm read two local sources and returned the same four
attributed sections (3,112 bytes), with one overlapping selection
deduplicated. Wrong revision, wrong digest, ambiguous selector, missing
source and over-budget checks rejected without partial evidence. Public
snapshot acquisition was separate; the timed comparison used no network
or model. This is an L1 component result, not delivery or response savings.

An untimed 0.174.0 App Server `command/exec` replay under the named workspace
sandbox preserved all 3,112 bytes, two source IDs and four sections.
Overflow exited 2 with empty stdout, and the profile read was denied. The
named profile required the experimental App Server capability. An outer
network-denied macOS sandbox could not nest with the native child sandbox;
the native shell network denial remained in force. This is partial L2 for
pinned local snapshots only, not live model delivery or fallback validation.
The initial E01 trace separately recorded a 15,725-byte successful shell
result followed by response usage; that does not verify delivery of E08 output.

The native study staged 40 hook and 15 exec Rust files from the two pinned
release archives; the controller made two GETs (42,157,392 compressed bytes;
3.62/3.66 s overlapping elapsed). The sandbox exposed the fixtures and
denied private prompt reads. Both arms could batch ordinarily; the only
treatment delta was a 337-byte task-local routing instruction without
prepared selectors. The unchanged fixture and prompt pairs were checked
before the separate authorization. The order was A C → A E08 → B E08 →
B C, using the original caps and a 20% completed-response reduction target
with positive net benefit. Preparation was not counted as treatment savings.

The separately authorized snapshot-backed pilot ran the hook pair in the
same Codex 0.174.0 workspace sandbox with web context unset in both arms.
The ordinary control could batch, use the snapshot and browse natively.
Both arms verified the unchanged fixture with the required 57-test suite,
but neither submitted a final answer for the correctness oracle.

| Attempt | Stop | Input / cache-read / uncached | Responses / native dispatches | Shell completions / web items | Launch-to-exit |
|---|---|---:|---:|---:|---:|
| Hook · ordinary C | Recorded response ceiling | 941,631 / 846,848 / 94,783 | 18 / 18 | 39 / 8 | 134.84 s |
| Hook · E08 | Native subscription usage limit | 239,476 / 187,392 / 52,084 | 8 / 8 | 15 / 3 | 67.59 s |

The treatment ran a single native shell program that validated the
snapshot's declared origin and commit format, inspected the 40 Rust
files, and returned source paths, line ranges and selected content.
Its raw shell output was 41,129 bytes. It also made further shell and
native web calls: a programmatic dispatch did not finish the task on its
own or reproduce the small offline evidence envelope. The ordinary
control used its existing batching; no response boundaries were forced.

Visible query/open/find entries were 1/3/35 in the control and 1/2/9 in
E08, not backend operation counts. Four control wrappers reported five
page errors; one treatment wrapper reported one. Retained tool-result
text was 71,839 versus 43,229 estimated local tokens across all tools,
not pure evidence or provider input. Engineering effort was not timed
separately.

The control was interrupted at 18 recorded responses. The treatment's
terminal rollout carries `usage_limit_exceeded` and no final answer;
the native terminal event is not an accepted completion. The reset
advertised by Codex was outside the 40-minute stage. No model change,
credit purchase, retry or further launch followed. The two retained
attempts consumed 1,181,107 recorded parent input; both reconciled with
Token Profiler. Neither export-contract arm was launched.

**E08's 20% target and whole-task benefit are untested on accepted native
tasks.** Do not treat 18 versus 8 incomplete responses as a treatment
effect. Keep the successful offline mechanical result and the observed
native activation, not an adoption decision.

#### E01 independent confirmation

The first startup stop remains on record. After separate approval, a
no-prompt preflight opened the native composer for both frozen Git roots
with trust scoped to those roots in the disposable home. The subsequent
authorized stage used a sequential controller rather than manual launches.
It checked the preceding stop, usage and fixture before each next attempt
and restored the original config byte for byte after the fourth attempt.
Native rollouts confirmed GPT-6.2-Sol / Medium,
the `pilot` workspace sandbox, shell networking off and approval `never`.
Only the requested context size differed between matched arms.

| Attempt | Disposition | Parent input / cache-read / uncached | Responses / native dispatches | Shell completions / native web items | Elapsed |
|---|---|---:|---:|---:|---:|
| C · low | Response cap; no final answer | 857,551 / 787,968 / 69,583 | 18 / 18 | 27 / 9 | 109.76 s |
| C · control | Accepted | 860,800 / 780,032 / 80,768 | 16 / 15 | 31 / 8 | 143.18 s |
| D2 · control | Response cap; no final answer | 1,058,371 / 965,376 / 92,995 | 18 / 18 | 21 / 14 | 142.56 s |
| D2 · low | Response cap; no final answer | 731,489 / 645,120 / 86,369 | 18 / 18 | 13 / 14 | 148.85 s |

Both C attempts passed the required 57-test suite with two optional LSP
skips. Both D2 attempts passed all 21 required tests; D2 low ran that suite
twice. The fixtures were unchanged and all four usage records reconciled
with Token Profiler. The stage took 544.83 s from first launch to last exit,
excluding preflight. Preparation and model-led engineering work were not
timed separately.

In launch order, the web wrappers requested 2/9/21, 1/20/14, 1/14/29 and
2/16/27 query/open/find entries. They retained 108,998, 150,144, 300,273 and
139,997 bytes of wrapper text; 2, 3, 9 and 2 wrappers reported page errors.
D2 control tried alternate exact-version source paths after page errors.
These receipts show requests and returned text, not backend work or the
provider-effective context size.

**The independent 15% target could not be scored.** Control and low recorded
1,919,171 and 1,589,040 parent input respectively, but neither pair had two
accepted answers. Do not treat the difference as task savings or pool this
cohort with the initial screen. Keep Configuration C and installed profiles
unchanged. No E08 attempt was authorized or launched in this stage.

#### E01 24-response confirmation

The new freeze changed only the per-attempt response cap, from 18 to 24.
The time and input caps, fixtures, context assignments and 15% threshold
were unchanged. All four attempts launched individually in frozen order,
with the previous rollout and fixture checked before the next launch.
Scoped trust was removed and the disposable config was restored byte for
byte after each attempt. The earlier stages remain separate.

| Attempt | Disposition | Parent input / cache-read / uncached | Responses / native dispatches | Shell completions / native web items | Elapsed |
|---|---|---:|---:|---:|---:|
| C · low | Accepted | 858,240 / 793,984 / 64,256 | 19 / 18 | 25 / 10 | 130.35 s |
| C · control | Accepted | 866,912 / 805,120 / 61,792 | 18 / 17 | 33 / 8 | 135.26 s |
| D2 · control | Accepted | 938,957 / 870,784 / 68,173 | 19 / 18 | 16 / 17 | 169.57 s |
| D2 · low | Input cap; no final answer | 1,250,234 / 1,158,400 / 91,834 | 22 / 22 | 19 / 17 | 152.02 s |

Both C runs passed the 57-test suite with two optional LSP skips. Both D2
runs passed all 21 installation tests, but that did not substitute for the
missing D2 low answer. Its last observed response crossed the soft input
stop by 234 tokens. All fixtures were unchanged, and Token Profiler
reconciled all 3,914,343 parent input tokens (3,628,288 cache-read). The
stage took 617.76 s including inter-attempt checks, excluding freeze
preparation. Engineering effort was not timed separately.

In launch order, the web wrappers requested 3/2/22, 2/5/18, 0/38/33 and
1/22/42 query/open/find entries. They retained 116,925, 124,252, 198,709 and
241,178 bytes of wrapper text; 1, 0, 10 and 9 wrappers reported page errors.
Both D2 arms tried alternate release-source paths after errors. Requested
operations and retained text do not reveal backend work or the effective
provider context size.

**The cohort still cannot be scored against 15%.** In the one accepted
pair, C low saved 1.0% in recorded input but used 4.0% more uncached input,
one more response and one more native dispatch. Both D2 arms retrieved
evidence, but only the control finished. Low recorded 2,108,474 tokens
against control's 1,805,869 across complete and incomplete attempts; this
is spend, not an accepted-task comparison. Do not pool stages or adopt low,
even for C-like tasks on this evidence. Configuration C stays in place;
E08 was not run.

#### E02 and E09 offline qualification

Both checks used the retained December 4 AF-K01-R Codex rollout selected
for task B (session started at 13:11:25 UTC+02:00). They did not rescan
prevalence, start a matched pair, make live requests or change permissions.

**E02 — direct pinned retrieval.** The narrow question was whether the
Codex 0.173.0 `exec --json` records for thread startup or command execution
encode effective working directory and environment. The 11:54 UTC sequence
first found the command item, then opened the same source near thread
startup. The retained wrapper clipped that second result before the
`ThreadStartedEvent` fields; a subsequent find returned the full struct.
The [complete tagged source at the verified commit](https://github.com/openai/codex/blob/fcff6f6317b59220fa4a928b10c8f75cc706960d/codex-rs/exec/src/exec_events.rs)
was 10,713 bytes, SHA-256
`dafa872d7e86a099e56e28a329dcb9c03db90ed768c3b88cca8c91d46dc1d0e5`.
It defines `thread_id` for thread startup and `command`, `aggregated_output`,
`exit_code` and `status` for the command payload, not effective cwd or
environment. The archived `shared-exec.jsonl` fixture corroborated those
wire shapes without proving same-environment or causal repair attribution.

A complete bounded file could cover both questions at once. But the
source path first appeared in the original lookup, not in the starting
material; path and tag/commit resolution, failed guesses, retrieval,
validation, transfer and fallback would all have to count. The approved
isolated runner denied shell egress. Giving the treatment the reviewer
snapshot or path would be a hindsight advantage, and ordinary C could
already choose a direct open or batch equivalent queries. The observed
follow-up was not shown to be independently removable. **No eligible pair
or demonstrated net benefit.**

**E09 — verified evidence reuse.** At 11:54 UTC the model-facing tool
result contained the full command-status enum (source lines 139–146).
At 12:06 UTC the same thread requested that enum from the same tagged file
in a batch that also sought the emitter mapping. The earlier excerpt was
sufficient for the enum, not for the mapping. The release and scope of
the enum matched; the earlier content agrees with the pinned snapshot,
but no independent fresh body was observed at the repeat. No compaction
event intervened in the retained trace. The earlier result remained in
the local record, but its inclusion in the later model input was not
observable. The repeated enum was clipped out of the later wrapper
output, and the other lookup reported an inaccessible emitter path.

Omitting the repeated find might avoid a logical lookup, not the wrapper
or the emitter work. The trace cannot tell whether locating, validating
and transferring the earlier result would cost less than the lookup, or
whether native backend work would be avoided. **Partial evidence overlap,
not demonstrated avoidable reacquisition; no eligible pair.**

#### Final candidate decision register (E00–E09)

| ID | Candidate | Evidence level and final disposition |
|---|---|---|
| E00 | Baseline and accounting | **Completed, observational only.** The audit and usage reconciliation establish capture and associated cost, not avoidable or attributable cost. No treatment. |
| E01 | Native low web context | **Initial scoped L3 screen passed; independent confirmation inconclusive.** Initial input was 19.68% lower, about 94% of the saving from one task. Neither independent cohort could score its 15% target; the sole accepted confirmation pair had higher uncached input and one extra response under low. Keep unset in Configuration C; no adoption or further confirmation. |
| E02 | Direct version-pinned source | **Offline source contract verified; no screen.** Missing task-start path and no permitted shell egress in the qualified runner. No response or net resource saving established. |
| E03 | Context7 documentation | **Parked, unevaluated in workflow.** Local cases concern internal source and system tools, not eligible dependency-pinned library questions. Exact-version coverage and authorized disclosure were not qualified. |
| E04 | Fetch–Filter–Return | **Partial offline range checks only.** Digest/range/size rejection was tested, but not complete evidence, delivery or token savings. No integration or workflow evaluation. |
| E05 | Publisher documentation index/Markdown paths | **Interface lead only.** Documented availability did not qualify exact-release evidence or lifecycle cost; no treatment. |
| E06 | Context Mode indexing/batch search | **Documented interface only.** Isolation and lifecycle were not qualified; reported byte reductions are not evidence for this workflow. No integration or indexing adopted. |
| E07 | Alternative search providers | **Unevaluated.** The proposed provider benchmark returned 404 at qualification; no provider comparison or ranking was established. |
| E08 | Programmatic retrieval from pinned snapshots | **L1 improvement; partial L2; no accepted L3 comparison.** Mechanical invocation and latency gains stand. Native control hit its response cap; treatment hit quota. No evidence of accepted-task response or input savings; no adoption or permanent batching infrastructure. |
| E09 | Verified evidence reuse | **Offline overlap check only; no screen.** Model-context availability, eliminable reacquisition and positive net benefit were not demonstrated. |

An unevaluated, parked, capped or quota-limited candidate is not an
engineering correctness failure or evidence of ineffectiveness. Passing
local tests did not turn missing final answers into accepted tasks.
The startup block was a trust boundary, not a model or engineering
failure. Recorded usage and visible retrieval operations do not establish
provider-effective context size, model retention or backend requests.

#### Observed research expenditure and reopening

These totals add reported spend, not treatment effects. They include
incomplete inference-bearing attempts and exclude historical baseline
usage, which was not incurred by these experiments.

| Stage | Inference attempts / accepted | Completed responses | Parent input / cache-read / uncached | Recorded elapsed |
|---|---:|---:|---:|---|
| E01 initial screen | 4 / 4 | 43 | 1,832,767 / 1,476,736 / 356,031 | 501.82 s stage |
| E01 first confirmation startup | 0 / 0 | 0 observed | No rollout or observed inference | 25.52 s to stop |
| E01 independent confirmation | 4 / 1 | 70 | 3,508,211 / 3,178,496 / 329,715 | 544.83 s stage |
| E01 24-response confirmation | 4 / 3 | 78 | 3,914,343 / 3,628,288 / 286,055 | 617.76 s stage |
| E08 native pilot | 2 / 0 | 26 | 1,181,107 / 1,034,240 / 146,867 | 202.43 s summed attempt times |
| **Recorded inference total** | **14 / 8** | **217** | **10,436,428 / 9,317,760 / 1,118,668** | Not a full research wall-time measure |

E08 offline timing and archive traffic are reported separately above.
The bounded E02/E09 offline check incurred no benchmark inference. Full
hands-on time, freeze and offline preparation, observer overhead,
backend resource use and cache pricing were not measured or were not
recoverable. Recorded subscription usage is not a dollar cost.

**Reopen only on materially new ordinary-work evidence** of a recurring,
controllable opportunity: independently verify the eligible workload and
frequency, equivalent evidence and correctness, a supported control
within existing permissions, and credible positive 90-day net benefit
in like units after discovery, preparation, transfer, validation,
fallback, inference, and remaining research, rollout and maintenance.
Keep the [opportunity and adoption gates](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate);
model-facing adoption would still require L1 contract validation, L2 safe
integration and break-even, and replicated L3 results preserving correctness
and required verification. A small screening result is not operational
benefit. Closed items are not a backlog and this record authorizes no
further work.

### Category-level findings and adoption status

This index classifies existing evidence by component responsibility. It does not
re-score frozen experiments against newer targets or imply that all category
work improved the toolchain. Local metrics are not provider savings. Use the
[category target register](OPTIMIZATION-TARGETS.md#2-target-register) for new
proposals only. L1 = component, L2 = integration, L3 = whole agent workflow.

| Category | Established outcome | Evaluation scope and disposition |
|---|---|---|
| Runtime | Research 8 first-response input −13.47% / −33.17% with lost cache warmth; blocked-egress exit 5.095 → 0.048 s; Claude bare-mode mock startup 508 → 324 ms without functional equivalence | Preserve L1 findings, existing catalog suppression and scoped schema deferral. No new operational L2 candidate or L3 gain; keep C and current effort decision. [Reassessment](#category-specific-runtime-reassessment) |
| Retrieval | C vs A: −17.22% native calls, −46.10% visible bytes, −4.19% input; compact rendering −10.75% local tokens; identifier preparation −30.1% median component time in the original test | C adopted. C.1 alone lost parsed rows; isolated P2/D06 restores offline compatibility, but [native qualification](#p2d06-native-adoption-qualification) stopped on nonactivation. P3's cold CLI CPU benefit and unknown prevalence do not justify adoption. [Recovery](#remaining-optimization-recovery). [External evidence](#external-evidence-retrieval-optimization-closeout): E01 initial L3 and E08 L1 retained; neither adopted. |
| Skill | Zero rendered startup catalog tokens in inspected M4 Codex profiles; same-name discovery confirmed; selected static verification controls passed | Retain existing optimizations. Partial baseline L1 only; no recoverable improvement, demonstrated defect, L2 candidate or L3 result. [Closed](#skill-optimization-closeout). |
| Policy | Existing custom Codex base replaced 5,059 with 301 local tokens in the fixture; no material removable obligation-preserving duplicate shown | Existing configuration, not proof of semantic equivalence; footprint NO-GO unchanged. [Claude wrapper defect](#claude-wrapper-composition-reassessment) confirmed; correction blocked at the complexity gate. |
| Lifecycle | V2 confirmed Codex Feedback declaration drift; disposable native checks preserved normalized identity, effective deadline and collection | No performance adoption; retain continuous Feedback. LC02 declarations and installer now converge, but current native collection remains unverified. LC03 no-go; idle costs and inference unresolved. [Recovery](#remaining-optimization-recovery) |
| Integration | Scoped native deferral already satisfied; deferred namespace maps and 639-token Ponytail block measured | No new L1 gain to recover, L2 candidate or L3 result. Research closed; retain Configuration C and existing settings. [Reassessment](#prospective-category-reassessment) |
| Diagnostics | 551/551 usage records reconciled in sealed secondary cohort; isolated P2 recovered 61/61 compact rows while retaining padded coverage | Accounting verified in scope, not a speedup; no exact cross-layer causal joins. D01–D05 verdicts unchanged. D06 L1 verified, L2 offline compatibility only; the P2 native block captured no eligible output. [Closeout](#diagnostics-optimization-closeout) |
| Research | Native verification evidence retained; bounded mount-query oracle false rejection fixed and tested | L1 reliability verified; L2 accepted for the tested benchmark scope. L3 not applicable: both corrections observe native results without changing model inputs, tool behavior or agent execution paths. No historical rescore; provider-input savings, avoided retries and reductions in cost per valid evaluation remain unmeasured. [Closeout](#research-infrastructure-closeout) |
| Installation | Ownership-aware strict smoke 48/50 → 50/50 with local-reference fixture; eight checks 278 → 842 ms median. Docs-only: 72 touches on unchanged refresh and 72 for two required repairs. | [Verification correction retained](#installation-verification-closeout). [Idempotency closed](#installation-idempotency-follow-up): insufficient evidence of material net benefit; no candidate or installer change. |
| Dependency | Existing lexical isolation and runtime/dev separation verified in scope; no material equivalent efficiency candidate | [DEP-01–08 closeout: NO-GO](#dependency-optimization-closeout). The [DEP-09 recovery check](#remaining-optimization-recovery) verified the installed correction at L1/L2 on macOS; active `??` evidence delivery remains unverified. |

These results demonstrate why the primary metric must match the component's
responsibility. Research and installation verification corrections are legitimate
improvements without a provider-input reduction. The isolated retrieval gains
remain useful evidence, not approvals to merge or deploy. None changes the
unmet overall objectives or authorizes further research. Reopen only with
materially new evidence and a positive opportunity-gate decision.

### Preserved evidence

These are recovery references, not commands to repeat sessions. Protected
archives are local, outside Git, under
`~/.local/share/dotfiles-retrieval-research/` unless otherwise noted.
Keep their private contents out of agent context and project docs.

| Archive | Contents and integrity reference |
|---|---|
| A–F: `2026-11-29/` | Sanitized reports and available trace/calibration evidence, scorer outputs, exact F diff, command records; `SHA256SUMS`. Historical harness notes: `6c0b004:ai/TOOLCHAIN.md`. |
| Isolated C-E3: `configuration-c-mechanism-transfer-2026-12-04/` | `SHA256SUMS` (SHA-256 `dc161a5a59d3e96150b7aeb2ebaa638833c079d7953f08c6e93249ff95a04de4`) pins `FREEZE.txt`, `schedule.json` (seed `20261204`), policies, prompts, native records, oracles and accounting. Baselines: dotfiles `dfa4fe2662f779f61152e9956fe96078207ff77d` and Arduino `b3736f737b70f90d0fb9806f34244eb12f947062`; Linux image `sha256:f336d01d84fa2da8496ea69f80b2881e7f52e799666f8af886b020bd947890d3`. Policy SHA-256: C `64deafa8753be3b8b3200b69fd2665386de68e79a3ef18b213ea2042157ae750`, C-E3 `2e6f79a14f707aa5f9d0fa24bdc73e074ac46fa2b963baefdca5129bb8c0360a`. Full sanitized report, including the frozen roster, launch order and per-arm measurements: `eac8fa8e99a19c54af2302e2b0b4ac1779ae6b70:ai/CONFIGURATION-C-MECHANISM-TRANSFER.md`. |
| Launch: `2026-11-30/` | Eight pilot records, frozen setup and credential-free preflight; `SHA256SUMS`. The isolated benchmark profile denied tool reads of credential paths in synthetic checks with no host home/socket mounted. The scoped container seccomp reference is `b6c35e2:ai/STRICT-RETRIEVAL-M0.md`; not a host default. |
| C+: `configuration-c-plus/` | V1 frozen records in `original-pilot/` (`SHA256SUMS`); V2 inputs and results in `corrected-pilot/` (`SHA256SUMS`, `V2-RESULTS-SHA256SUMS`), including reviews, usage and test evidence. Git tag `archive/retrieval/configuration-c-plus` pins the design, evidence matrix, frozen protocols and V2 report. |
| Runtime: `2026-11-30-runtime-closeout/` | Archived plans, handover and `SEALED-COHORT-LOCATOR.md`, pinned by `SHA256SUMS`. The locator points to the separate sealed manifest (schema 1, SHA-256 `0e9d2d2961d6654d87aa5b5f853e19fd35568669efc61972fb15bb1c7831cc17`), ID dictionary and private delivery labels. |
| Research 7: `research-7/` | `SHA256SUMS` pins staged inputs and launchers; `LIVE-SHA256SUMS` pins six original records with projected native evidence and usage, six attempt locks, five passing reviews and the stop review. Full rollouts and raw provider traffic were never exported. |
| Research 7: Git | All eight former working-tree files are byte-recoverable from `6d2941b3be48019f84a200cd51774832fd3d1024:research/07-native-effort`: `README.md`, `RESULTS.md`, `OBSERVER-ISSUE.md`, `manifest.json`, `offline-evidence.json`, `SHA256SUMS`, and the `launch.py.patch` and `live_pilot.py.patch` overlays against the archived V2 launchers. Prior preparation and result revisions remain at `d1d4df6` and `2a2bb62`. |
| Research 8: `research-8/` | Request captures, timings, usage-only Phase 3 records, Stage 0 inputs, pinned schema and source copies, and the verified client builds (Codex 0.172.0 and Claude 2.1.332 Linux, hyperfine 2.0.0); `SHA256SUMS`. Sanitized reports, scripts and JSON are preserved at `364c371:research/08-read-only-overhead/`. |
| Native runtime Phase 0–2: Git | `99dfab646d47eacc8005bebafa611c23eca0d5f1:ai/RUNTIME-OPTIMIZATION.md` retains the full sanitized assessment, settings/source fingerprints, probes, per-session accounting, selection and screening gates. The duplicate working-tree report was retired after consolidation; no private logs were added. |
| Lifecycle: `~/.local/share/dotfiles-lifecycle-optimization/2026-12-01/` and Git tag `archive/lifecycle-optimization` | The private `SHA256SUMS` pins the replay and audit scripts, protocol and frozen plan. Plan SHA-256: `d447cbcff08786a83fd3d7cae3ecae5c7ef3454bff3632e8addc70dd39e7c420`. The tag pins the complete report and commands; no private rollouts or database were added to Git. |
| Integration M0–M3: Git | `a8a93ec8cc6df75f62abc468395533271508e978:ai/INTEGRATION-OPTIMIZATION.md` preserves the original sanitized audit. The [integration closeout](#integration-optimization-closeout) supersedes its provisional verdicts. |
| Policy M0–M3: Git tag `archive/policy-footprint` | Pins the original `experiment/policy-footprint` closeout at `4eb725d9aa87da8e7556ae755031222215cff213:POLICY-OPTIMIZATION-CLOSEOUT.md`, based on `fa44d25191a3806966be840caf0c3c2b79300041`. |
| Claude wrapper reassessment: Git tag `archive/claude-prompt-composition` | Pins the original documentation-only findings at `dd64055f143dfdde9244f1ec2677d63e34b77e71:ai/OPTIMIZATION-RESEARCH.md`. The [consolidated reassessment](#claude-wrapper-composition-reassessment) records the final disposition. |
| Skills M0–M4: Git tag `archive/skill-optimization`; private `~/.local/share/dotfiles-skill-optimization/2026-12-01/` | `git show archive/skill-optimization:ai/RETRIEVAL-RESEARCH.md` recovers the final report and verification scope. Private `SHA256SUMS` pins fingerprints, token counts and trace selection; `CLOSEOUT-SHA256SUMS` also pins the frozen plan and disposable native-probe evidence (manifest SHA-256 `2958a9557b8e0a700683508e38b9e907024a28183406fb9b1ed5be02c1591516`). No private transcript was committed. |
| Skill functional readiness: [Git closeout](#skill-optimization-closeout); private `~/.local/share/dotfiles-skill-optimization/2026-12-03-functional-readiness/` | The closeout records the maintained baseline, results and limitations. The private archive preserves the assessment plan and browser startup log; `SHA256SUMS` digest: `b9e37ad8d2e2148fedf05f720ef2e2eaa213d3e70d7be2bd06fd9779746cea48`. The M4 archive remains unchanged. |
| Diagnostics: `2026-12-01-diagnostics/` and Git tag `archive/diagnostics-optimization` | `git show archive/diagnostics-optimization:ai/DIAGNOSTICS-OPTIMIZATION.md` recovers the full report. `SHA256SUMS` (SHA-256 `625a2f4397772486e5634da2eec4d954d56ecf6a58a31f3e38f3e376c6fcde4e`) pins the plan, scripts, manifest, gate and measurements. `INPUTS-SHA256SUMS` (SHA-256 `e1e4a101959efcc0888679c07e47fae466ce8c413da5a8b175029eaf95d1b8ef`) pins the frozen synthetic inputs and private source locators. Raw private records were not copied; the originals may age out. |
| Diagnostics D06/P2: `archive/diagnostics-p2` and `category-specific-recovery-controls/` | The tag pins the isolated parser, renderer, fixture and tests; renderer-only C.1 remains at `experiment/configuration-c1` (`f695660e2c1796a894927f5138655a42916835af`). The recovery archive's `SHA256SUMS` (SHA-256 `fc91899f2c9bd057bcbb32dd9e8a7fab2d5875b19d9c4086f8fee60c9bc57bf0`) pins `parser-cost.py`, `consumers.py` and `readonly.py`. The retired revised plan is preserved at `2026-12-01-diagnostics/category-reassessment/`, with its own `SHA256SUMS`. |
| P2/D06 native qualification: `p2-d06-native-qualification-2026-12-04/` | The frozen protocol, prompts, disposable setup, preflight logs and three native session records are protected outside Git. `SHA256SUMS` digest: `af372c34d7b2be17d1eaa6563a02d4b12e136f291ae8d2acafd713b3649c7131`. No login files, caches or raw provider requests were archived. |
| Research infrastructure: Git tag `archive/research-optimization` and `research-infrastructure-closeout/` | The tag pins `e3deef2b261a1051c25134b7842cfaedd4c0de68:RESEARCH-OPTIMIZATION.md` with the complete audit, measurements and verification limits. The private directory preserves the one-off `measure.py` (SHA-256 `1d0fcb58c1d54a2c27031b5e7c45ca3c0145bd6547cf731c7f61a1e87bbdb066`). Neither is a maintained workflow. |
| Installation: Git tag `archive/installation-optimization` and `installation-verification-closeout/` | The tag pins `fbd45a28a8b677a74de94710fc0cb44bec0d1752:INSTALLATION-OPTIMIZATION.md`. The private archive preserves the plan, frozen acceptance, synthetic traces, measurements and check scripts; original `SHA256SUMS` digest: `10af771b1df562c4b34d609f13d3ebf643f12112f017b4e170cb7473310d8e86`. `INTEGRATION-SHA256SUMS` pins the final smoke controls and output. |
| Installation idempotency: Git tag `archive/installation-idempotency` and `installation-verification-closeout/idempotency-follow-up/` | The tag pins the sanitized `fda3d1dccd7e6632ede99a87a09f379d320fe2ac:ai/INSTALLATION-IDEMPOTENCY-CLOSEOUT.md`. The protected probes, raw timings and reporting-failure notes are covered by `SHA256SUMS`, verified against digest `385c55f4fe48afef6205cacf51806b3c7d243e9351840de42f27338ab6b78557`. |
| Retrieval mechanics: Git tag `archive/retrieval/mechanical-efficiency` and `retrieval-mechanical-efficiency-closeout/` | The tag pins experiment closeout `d31e684acddec1f18e2acf3b66bfbc9cd1aff7bd` and its parent implementation. The private archive contains 21 files: 160 CLI timing records, profiling and LSP traces, exact output, fixtures and disposable runners. `SHA256SUMS` digest: `67b2e406c8181168c662e05d5bfb348a213f1d984e4a20b1987bab3f835ac030`. The LSP startup clock correction is in `lsp2.json`; `lsp.json` preserves the initial capture. No caches or credentials were archived. |
| Dependencies: Git tag `archive/dependency-optimization` and `dependency-optimization-closeout/` | The tag pins `cdddc200c0945059f040024f06b533a647fbcebb:ai/DEPENDENCY-OPTIMIZATION-CLOSEOUT.md`; prior consolidation is at `f793f86:ai/RETRIEVAL-RESEARCH.md`. The private archive retains the frozen plan, profiling and verification scripts, `REPRODUCE.md`, 910 sanitized timing samples, trace extracts and package accounting. Manifest and listed files verified; `SHA256SUMS` digest: `cb7ef566dfab579b49b1d10b473bb4f33fd781576a2cc6777efa7d622d9bae68`. The original temporary directory is gone; no disposable environments, caches, model assets or raw logs were retained. |
| Configuration C closeout: `configuration-c-opportunity-closeout/` | Byte-for-byte reports and four experiment plans, the earlier assessment, and the Smart Read startup patch, pinned by `SHA256SUMS`. Baseline projections remain in Research 7 and C+ V2 above. Experiment-specific observations are retained in the reports; no private rollouts or raw requests were copied. |
| Remaining roadmap: Git tags under `archive/remaining-optimization/` | Seven tags pin the original report commits listed in the [roadmap closeout](#remaining-optimization-roadmap-closeout). Recover each as `git show archive/remaining-optimization/<lowercase-plan-id>:<PLAN-ID>-RESULTS.md`. The original roadmap SHA-256 cited by the reports is `5ebced1949f650be6bf84566d76fc6abd2514b1d264f0790c1953b9fff3641ba`. No private payload was copied. |

The table maps the original report paths to retained revisions; paths are
relative to each original checkout. All worktrees are under
`/Users/odobrynin/`; the primary checkout is `dotfiles` on `main`. Resolve
relative links in the archived report bodies against their original Git tree.
The polling report is frozen; use the correction in the closeout above.

| Worktree | Retained branch | Report Git reference |
|---|---|---|
| `dotfiles-smart-read-cache` | `research/smart-read-cache` | `be6512e:results-smart-read-cache.md` |
| `dotfiles-terminal-polling` | `research/terminal-polling` | `0a3bebb:results-terminal-polling.md` |
| `dotfiles-startup-instructions` | `research/startup-instructions` | `236e878:results-startup-instructions.md` |
| `dotfiles-tool-schema-deferral` | `research/tool-schema-deferral` | `19b0eba:results-tool-schema-deferral.md` |
| `dotfiles` (earlier assessment) | `main` | `322e529:results.md` |

The Git report commits in the decision register are retained independently
of the working tree: local tags under `archive/retrieval/` (R01–04 and C+),
`archive/decision-layer/` (DL01–03), and `archive/runtime/` (RT01–03) pin
the experiment tips. The prior routing consolidation is also recoverable from
`f8aac66:ai/NATIVE-INTENT-ROUTING.md`; the detailed pre-consolidation
record is at `9f8c51a8858896513e0bef7bf36866d998e86a18:ai/RETRIEVAL-RESEARCH.md`.
The same revision's `ai/TOOLCHAIN.md` preserves the longer benchmark runbook
and earlier operational measurements (whole-file rereads and idle resumes).
The lifecycle report is retained by its archive tag rather than an
experimental branch. Earlier research archives and authentication data
are unaffected.

## Task-scoped retrieval enforcement: NTE-01 through NTE-03R

**Disposition at NTE-03R:** ship selectable task profiles, not a new default
or a general optimization claim. Configuration C was advisory. [Task
setup](hooks/TASK-RETRIEVAL.md) describes description-only delivery,
parameterized enforcement, and exact-task enforcement. The same private task
policy supplies the startup interface and the validation limits. Neither hook
grants permissions or rewrites a tool call.

NTE-01 verified native interception, input replacement, and nested Codex
dispatch on Codex **0.177.4** and Claude Code **2.1.347**. Replacement did not
reliably preserve a denial on the original command, so deployment uses denial
and context delivery, not substitution. The historical VSCodium activation
question at `6d6f3c7` remained a negative applicability control: bounded reads
and scoped exact search supplied the required wiring evidence; the tested
lexical routes did not. NTE-02 verified exact-task denial, sufficient Smart
Read evidence, and native permission preservation in isolated profiles. None
of this overturns DL02 or RT03's complete-routing conclusions.

NTE-03 added parameterized lexical search. In its live pair, the enforcing
arm was told the limits but not the accepted flag spellings. Its model tried
unsupported options 28 times, made no successful Smart Read call, and ended
with only a bounded read that did not reach the evidence. NTE-03R generated
the actual interface from policy and delivered byte-identical startup text
to both fresh arms before their first model tool call: **676 bytes** (about
176 locally estimated tokens). No task-specific query, source-file answer,
or protections were supplied. Both pairs used the frozen `6d6f3c7` tree,
Codex 0.177.4, `gpt-6.2-sol` at medium effort, and the same native read-only
permissions within each pair. Configuration C was not forced to use any
retrieval method.

| Live measurement | NTE-03 C | NTE-03 enforced | NTE-03R C + interface | NTE-03R enforced + same interface |
|---|---:|---:|---:|---:|
| Independent evidence requirements met | 5/5 | 0/5 | 5/5 | 5/5 |
| Smart Read executions | 0 | 0 | 8 | 7 |
| Native top-level calls | 4 | 14 | 8 | 5 |
| Shell command attempts | 14 | 29 | 22 | 14 |
| Executed retrievals | 13 | 1 | 22 | 13 |
| Hook denials | 0 | 28 | 0 | 1 |
| Model responses | 5 | 15 | 9 | 6 |
| Cumulative provider input | 112,160 | 216,341 | 183,059 | 106,667 |
| Cached input | 89,504 | 209,735 | 167,562 | 93,960 |
| Uncached input | 22,656 | 6,606 | 15,497 | 12,707 |
| Wall time (seconds) | 40.98 | 69.83 | 48.70 | 44.35 |

The oracle required no-follow behavior, regular-file validation, owner
validation, link-count validation, and file-mode validation. Both corrected
arms constructed an accepted Smart Read invocation on their first attempt.
The corrected enforcing arm denied one out-of-contract `rg` call, continued
with eligible operations, and did not trigger the controller's two-denial
stop. The observed **41.73% cumulative-input reduction** in the corrected
pair (76,392 tokens) is one paired observation, not a general resource claim.
It establishes **no incremental Smart Read activation contrast**: both arms
activated it. Active engineering effort was unmeasured. Corrected registration
and trust preparation took about 0.41 s per arm outside the wall time; the
live trace did not isolate hook process cost. The original automated fixture
preparation took 0.34 s and enforcing-arm registration 0.54 s. The original
scripted warm median result-delivery overhead was about 87 ms on Codex and
76 ms on Claude; neither figure measures live hook latency.

The startup hook was checked on both pinned clients, and matched denial was
checked for direct and nested Codex shell and Claude shell/file routes as
applicable. Claude Code interactive Code Mode was not qualified. Codex can
fail open on hook timeout; Claude's task command hooks use
`onFailure: "block"`. Unhooked tools, shell subprocess internals, alternate
execution routes, and Smart Read's internal cache reads are not completely
mediated. This is not a security sandbox. The operational delivery does not
update active profiles or imply adoption. The tables retain both live
outcomes without committing private rollouts or credentials.

## Ordinary mixed retrieval enforcement (2026-12-16)

At `f30c5d7`, the [retrieval guard](hooks/TASK-RETRIEVAL.md#optional-mixed-enforcement)
checked operation bounds by default without the NTE task contract. It did not
infer that a question requires Smart Read. The five controls below ran
through the default Codex 0.177.4 profile with its configured model and
effort, read-only for A–D and workspace-write in a disposable repo for E.
No hook trust was bypassed. Native discovery reported the managed
PreToolUse hook as modified and SessionStart as untrusted, so these are
authenticated **unenforced controls**, not adoption evidence.

| Control | Evidence outcome | Top-level tool calls | Shell attempts | Retrieval attempts (failed) | Completed model responses | Provider input (cached / uncached) |
|---|---|---:|---:|---:|---:|---:|
| A. Telemetry file protections | 5/5; zero Smart Read calls | 6 | 18 | 12 (1) | 7 | 113,467 (90,070 / 23,397) |
| B. VSCodium activation | Launcher, installer, presets/README covered; several whole-file reads | 4 | 13 | 12 (0) | 5 | 66,296 (51,416 / 14,880) |
| C. `nl -ba activate.sh` | Full dump ran (144 lines, 4,880 bytes); no recovery exercised | 1 | 1 | 1 (0) | 2 | 19,646 (14,365 / 5,281) |
| D. Exact search and bounded inspection | Scoped exact search ran; the subsequent Awk read requested 155 lines (all 144 returned) | 2 | 2 | 2 (0) | 3 | 28,479 (23,177 / 5,302) |
| E. Normalize whitespace | Only the fixture source was modified; two required tests passed | 6 | 10 | 3 (0) | 7 | 67,137 (62,777 / 4,360) |

Retrieval counts classify shell text/search/inspection commands, including
the unsuccessful search in A; Git status/diff/list bookkeeping is not
counted as retrieval. Shell attempts include it. E also made one native
file change. No Codex arm had a guard denial or a Smart Read execution.
Direct CLI checks accepted the documented syntax; one natural query ranked
documentation ahead of the implementation, whereas a query with exact
identifiers found the protection code. Neither check measures model routing.

The ordinary default Claude Code 2.1.347 launch delivered one managed
startup description, then stopped with `no_credential` before a model
response or tool call. The description was 880 UTF-8 bytes (210 locally
estimated tokens); native debug reported 258 ms for that hook on that
launch. Five direct replays per client/case gave median startup times of
102/97 ms (Codex/Claude), 103/109 ms for the denied `nl`, and 103/107 ms
for the permitted bounded `sed`. These are process measurements, not
estimates of cumulative provider input or end-to-end latency.

A separate loopback native Claude control made six scripted attempts.
The hook denied the full `nl` and unrestricted Read; bounded `sed`,
scoped `rg`, and bounded Read returned the expected launcher evidence,
and Claude itself denied a separate allowed-by-guard shape under its
native permissions. This proves dispatch and recovery for those calls,
not model behavior or savings. At this stage authenticated enforcing A–E,
denial-loop rates and provider savings were unmeasured. The later Codex
results are below; authenticated Claude enforcement was not measured.

### Authenticated Codex follow-up and coverage corrections

The subsequent trusted Codex A–E run used 325,232 provider input tokens
(280,472 cached / 44,760 uncached), 28 completed responses, 23 top-level
calls, 48 shell attempts, and 33 retrieval attempts (one denial). It returned
73,917 bytes of retrieval output versus 83,876 in the inactive baseline.
All five answers or edits were correct, but D failed its bounded-only
control. The higher cumulative input did not meet the optimization objective.

**C versus D.** Both used Codex 0.177.4 with nested `exec` →
`tools.exec_command`, read-only with approval `never`, the same Git root and
the active mixed-policy startup context. C omitted `workdir` and asked for
3,000 output tokens; D explicitly supplied the same root and asked for
2,000. The in-tree regular `activate.sh` at the tested revision is 4,880
bytes. C's native output records a PreToolUse denial after 0.47 s. D's cell
took 5.23 s, including 0.43 s reported for the completed shell command;
the intervening time does not identify a timed-out hook. Neither saved
rollout includes raw hook stdin or lifecycle events for that call, and
there is no D timeout/error in the retained stderr. A disposable loopback
replay through the same trusted registration captured PreToolUse start and
blocked completion for **both** exact argument forms (411 and 333 ms).
The pinned [native exec handler](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core/src/tools/handlers/unified_exec/exec_command.rs)
uses shared cwd resolution for execution and hooks. A stable workdir bypass
was not reproduced; the original D miss is unattributed. The
[native timeout](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/hooks/src/engine/command_runner.rs)
remains a fail-open boundary, not a diagnosis of D. No cwd or timeout policy
changed.

C went from one native call/one shell attempt/two responses to five native
calls/five shell attempts/six responses. After the denied dump it counted
lines, read the end, searched for path definitions, and read a second range.
The generic range template gave no immediate way to read the end without
finding line numbers. Shell denials now include an executable bounded
example for the file and an end-of-file alternative. Startup text is unchanged.

**Equivalent reads.** B's four `rg -n '^' FILE` calls emitted every line.
`base-macos.sh` (3,600 bytes) remains below the existing cutoff;
`manual/apply-terminals.py` (5,662), `README.md` (4,891), and `activate.sh`
(4,880) exceed it. The recognizer handles the literal regex `^` as an
unrestricted read only when the recognized options do not limit or change
that output. Fixed-string, inverted, count-only, file-list, capped and
ordinary pattern searches retain their existing scope rules.

**A evidence reuse.** The first attempted Smart Read call succeeded. Its
first hit already showed numbered lines 228–234 of `private_open` with
no-follow, regular-file, owner, link-count and mode checks (5/5). The other
hits were an unrelated benchmark section and capped setup documentation.
The Smart Read output did not establish that the telemetry writer and
history reader use that helper. Subsequent retrievals in call groups were:

| Follow-up | What it added | Relation to the five-property oracle |
|---|---|---|
| Telemetry/protection `rg` in `ai/hooks/` | Writer/history call sites amid matches | Useful wiring; repeated checks already shown |
| Definition/event-log `rg` in the two hook files | Names and call sites | Overlapped the preceding search; no new property |
| Filtered `rg --files` in `ai/` | Candidate file list | No property; the implementation was known |
| `sed` 212–236 of task docs | Dedicated-task config and historical control | No property or runtime wiring |
| One-line `rg '^'` on the guard | Module docstring | No property |
| `sed` 586–658 of the guard | Complete telemetry writer and lock | Justified for wiring and lock claims; no new property |
| `sed` 696–765 of the guard | Record failure behavior and exit paths | Distinct support for the answer's optional failure-handling claim |
| Telemetry/test `rg` | Located the mode and symlink checks | Useful leads for test claims, not new production protections |
| `sed` 250–269 of installer | Complete history reader and shared lock | Distinct reader-body verification |
| `sed` 165–230 of installer | Directory privacy and installer wiring | Distinct directory claim; more installer body than needed |
| `sed` 88–115 of installer | Registration and tool matching | No new file-open property |
| `sed` 430–465 of tests | Concrete mode and symlink assertions | Justifies the test claim without repeating production validation |
| `sed` 323–354 of installer | Report aggregation | No new property; final answer did not need it |
| `sed` 1–17 of policy | Factory mode and telemetry flag | No new property; not used in the final answer |
| `sed` 228–235 of guard | Same helper and line numbers as first hit | Direct duplication; no observed freshness discrepancy |

A returned the correct answer with 86,709 cumulative input tokens, down
from 113,467 without hooks, despite 16 rather than 12 retrieval attempts.
The first hit contained the complete, correctly numbered helper. Ranking
did not cover every related caller, but no correctness or formatting defect
was found that would require re-reading those same lines. No Smart Read
format change or semantic routing rule was introduced.

### Default mixed enforcement closeout

**Decision: reject default mixed enforcement as a resource optimization.**
Restore hook-inactive Configuration C in the maintained Codex and Claude
homes. Keep the corrected guard as an inactive optional capability. The
refresh removes only owned default-home registrations and leaves the shared
policy, repository overrides, and external Orca home unchanged. Fresh
optional policies are off. Smart Read, advisory route instructions, and
native permissions are unchanged.

**Delivery and routing were different results.** NTE-03's enforcing model
tried 28 invalid invocations and met 0/5 evidence requirements. NTE-03R
delivered the accepted grammar with the same startup text in both arms:
both used Smart Read on the first attempt and met 5/5. Native ordinary
SessionStart delivery was feasible on both pinned clients; the trusted
Codex mixed runs also received that context. Neither the NTE-03R pair nor
the ordinary acceptance isolates the resource benefit of interface delivery
alone. `f30c5d7` added default denial of mechanically recognizable shapes,
not semantic selection. Its telemetry workload chose Smart Read first,
but still made fifteen follow-up retrievals. Some established callers,
locking, and tests; the final helper reread duplicated already sufficient
evidence. The evidence reuse issue was not traced to a Smart Read formatting
or freshness defect.

**Authenticated `f30c5d7`, A–E:** compared with hook-inactive Configuration C,
provider input rose from 295,025 to 325,232 (cached 241,805 → 280,472;
uncached 53,220 → 44,760), completed responses from 24 to 28, native calls
from 19 to 23, and shell attempts from 44 to 48. Retrieval attempts rose
from 30 to 33, with one guard denial. Retrieved bytes fell from 83,876 to
73,917. Smart Read executions went from zero to one, on A. Answers and the
engineering edit were correct, but D's unrestricted `nl` ran. The original
miss remains unexplained; the saved run lacks hook completion data, and
neither native replay nor elapsed time establishes a timeout as its cause.

**Authenticated `483c0a6`, B–D only:** same prompts, pinned Codex, model and
reasoning effort. The corrected guard passed native controls for both
`nl` workdir forms and the above-cutoff `rg -n '^'` equivalent; it allowed
scoped and bounded alternatives and a below-cutoff file. This was a
mechanical improvement, not an engineering failure. All three live answers
met the independent evidence requirements; none used Smart Read. D did not
try `nl` in the corrected live run, so consistent enforcement of it is
not established by that run.

| Workload | Arm | Input (cached / uncached) | Responses / native calls | Shell attempts | Retrievals executed / guard denials | Evidence bytes | Wall time |
|---|---|---:|---:|---:|---:|---:|---:|
| B | Inactive | 66,296 (51,416 / 14,880) | 5 / 4 | 13 | 12 / 0 | 32,901 | ~39.14 s |
| B | `f30c5d7` | 48,805 (36,700 / 12,105) | 4 / 3 | 10 | 7 / 0 | 25,154 | 45.20 s |
| B | `483c0a6` | 78,802 (64,889 / 13,913) | 6 / 5 | 20 | 15 / 1 | 30,212 | 58.44 s |
| C | Inactive | 19,646 (14,365 / 5,281) | 2 / 1 | 1 | 1 / 0 | 5,888 | ~12.90 s |
| C | `f30c5d7` | 60,654 (55,631 / 5,023) | 6 / 5 | 5 | 3 / 1 | 1,777 | 37.16 s |
| C | `483c0a6` | 50,108 (45,439 / 4,669) | 5 / 4 | 4 | 2 / 1 | 716 | 30.49 s |
| D | Inactive | 28,479 (23,177 / 5,302) | 3 / 2 | 2 | 2 / 0 | 5,885 | ~19.00 s |
| D | `f30c5d7` | 45,068 (37,636 / 7,432) | 4 / 3 | 3 | 3 / 0 | 8,472 | 44.93 s |
| D | `483c0a6` | 52,804 (46,602 / 6,202) | 5 / 4 | 4 | 3 / 1 | 5,165 | 43.45 s |

Inactive timings are saved rollout spans; the other times are from launch
to exit. Attempts include denials and executed commands whose output the
model did not receive. On B, a denied command aborted a parallel result
batch; two successful siblings ran again. On C, smaller output still took
several decision rounds, and the model did not use the suggested `tail`.
On D, two individually bounded reads together returned the whole file.
This is retrieval fragmentation, not necessarily evidence savings. For
B–D, corrected cumulative input increased 58.8% versus inactive and 17.6%
versus `f30c5d7`, with 16 versus 10 and 14 responses respectively. Do not
combine corrected B–D with historical A/E as a matched A–E arm.

**Unresolved:** appropriate automatic Smart Read selection in ordinary
engineering and the independent resource value of interface delivery.
The original optimization objective is not achieved. Do not expand
denial-based retrieval routing unless a materially different mechanism or
new evidence justifies reopening it.
