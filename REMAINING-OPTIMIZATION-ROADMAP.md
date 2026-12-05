# Remaining optimization roadmap — evidence-triggered opportunity register

**Status: active assessment closed.** The seven opportunities are retained for evidence-triggered reopening during ordinary engineering, not queued for implementation. The [consolidated closeout](ai/OPTIMIZATION-RESEARCH.md#remaining-optimization-roadmap-closeout) records the blockers, exact reopening conditions, verdicts and archived reports. These plans do not authorize deployment or native experiments. Keep Configuration C, Ponytail full and required explicit review.

## 1. Assessment baseline and decisions

The assessments used `e4517cf`, including AF-K01-R (`8976e59`), integrated in source but not deployed by that integration or by this closeout. If a plan reopens, use the then-current maintained revision and verify only what's relevant to the new evidence.

| ID | Primary category | Primary outcome | Evidence needed to reconsider | Decision |
|---|---|---|---|---|
| KNO-01 | Skill | Avoid verified recurring operational discovery | Ordinary candidate with independent verification, or separately approved AF-K01-R deployment and opt-in use | DEFERRED |
| OUT-02 | Retrieval | Necessary evidence tokens per supported operation | Complete large structured capture with an independent evidence contract | NO-GO on current evidence |
| ENG-01 | Policy | Independently unnecessary generated code per correct task | Ordinary edit with a materially unclear acceptance boundary and an independent correctness check | DEFERRED |
| LOOP-01 | Lifecycle | Avoid demonstrated redundant inference/retries | Two independently verified ordinary examples of the same avoidable loop | DEFERRED |
| AF-K02 | Diagnostics | Independently verified additional diagnostic coverage | Structured ordinary export with a distinct missed actionable pair | DEFERRED |
| KNO-02 | Skill | Correctness/freshness of approved reusable facts | Approved fact with a concrete contradiction or repeated upkeep | DEFERRED |
| KNO-03 | Integration | Effective delivery of required knowledge with positive net context benefit | Approved verified fact with observed reuse and two delivery or discovery misses | DEFERRED |

There is no execution order. Reopen only the opportunity supported by the new evidence. Do not combine KNO-01 and ENG-01 treatments in an experiment. AF-K02, KNO-02 and LOOP-01 are not prerequisites for KNO-01; KNO-03 is not a mandatory follow-on.

## 2. Common controls for all plans

### Evidence before effort

1. Start with an actual eligible task, captured operation or verified defect. Use existing artifacts and diagnostics. Classify task eligibility before expensive inspections. Research sessions are not a substitute for ordinary engineering; synthetic fixtures establish component behavior, not production prevalence. Do not rescreen a closed cohort or select by treatment outcomes.
2. Establish novelty over the current repository and closeouts. Identify the smallest supported mechanism, its primary category, denominator, correctness contract, independent oracle, materiality, and expected net benefit. If these prerequisites are absent, record WAITING FOR EVIDENCE and stop. A gate failure is not proof that the broader idea is ineffective.
3. For an eligible candidate, freeze exact baseline, supported inputs, treatment, acceptance thresholds, negative controls and maximum cost before implementation. No additional native inference for purely offline qualification. No third-party tool installation or hook registration by default.
4. Preserve caller/dependency tracing, runtime wiring, security, required review, regression checks and independent final-state verification. Required code, tests and evidence are not waste. Do not waive checks to improve a metric.
5. Record L1 (component), L2 (integration) and L3 (workflow) independently. Model-visible behavior changes normally require replicated matched native evidence before becoming shared defaults. Manual diagnostics with unchanged default behavior can qualify at L2 with justified net value; they do not establish L3 savings.

### Research cost discipline

A first-pass opportunity check should use at most one already available evidence item or a predeclared small set, no new infrastructure and no new native sessions. Proposed controller checkpoint: before response 4 or 10 minutes, whichever is first, reassess prerequisites and stop if unmet. These are operational check points, not enforceable provider caps. Do not repeatedly poll token counters with model calls. Where trustworthy pre-response/launcher control is already available, freeze a hard session or call limit; otherwise report that it cannot be enforced. Avoid another million-token audit. Reuse existing Token Profiler and Agent Feedback accounting; separate research, setup, local execution, benchmark and maintenance costs. A further stage requires its own approved scope and budget. Historical spend is sunk; compare remaining costs to prospective benefit.

### Shared protocol for any separately authorized L3 comparison

- Use exact task snapshots in disposable worktrees/profiles, identical native client/model/effort/tier/permissions, C/Ponytail/review requirements, and matched task semantics. Change one factor only. Freeze task family and selection before looking at treatment outcomes. Record warm/cold/cache limitations and counterbalance control/treatment order; no state carryover except deliberately trained knowledge in the specified treatment.
- Use existing supported benchmark/oracle and native usage records if suitable. A two-pair pilot across two independent tasks can check feasibility, not adoption. For a candidate that passes feasibility, propose a separate replicated confirmation (starting design: four fresh matched pairs, with size justified by variability and desired confidence). Do not launch either without owner authorization. No replacement of failed pairs; record failed and incomplete attempts and their costs. Stop for security, correctness, observer or isolation failures; distinguish engineering failures from instrumentation failures.
- Primary workflow denominator: per independently correct, fully verified completed task; also report completion/failure rate and all-attempt costs so failures cannot improve the result by exclusion. Reconcile cumulative provider input (cached/uncached), completed responses, native tool calls, output/reasoning subset, gross generated edit payload (including discarded writes), final diff and engineering/owner time as applicable. Do not double-count nested calls or reasoning. Unknown usage is not zero.
- Positive net benefit: over an explicit horizon (e.g. 30 and 90 days), compare eligible frequency × per-task saving minus recurring verification/processing/context cost against remaining implementation, validation, rollout and maintenance. Report units separately; do not equate subscription usage with API billing. If prevalence or per-task effect is unknown, payback is unknown.
- Default safety gates: no failed required engineering obligation; no unsupported status/causality claim; no permission or secret regression. Freeze noninferiority margins for secondary efficiency metrics and quality before live runs. A small pilot is not proof of general effectiveness. Never combine component percentages as an estimate of total savings.

The thresholds below are proposed plan-specific references unless identified as maintained category targets. They do not replace `OPTIMIZATION-TARGETS.md` or relax closed experiment gates.

## 3. KNO-01 — Verified operational knowledge reuse

**Hypothesis:** an independently verified, narrowly scoped fact prevents repeated command failures or environment discovery. **Primary category:** Skill (Diagnostics upstream, Policy when scoped instructions change). This is a manual activation/practice experiment, not a new learning component.

**Baseline:** C + Ponytail and existing scoped instructions; AF-K01-R is integrated, not deployed according to owner. It reports syntactic candidates only. Original AF-K01 remains BLOCKED: no effective cwd/environment provenance. Neither candidate recurrence nor causal attribution is established.

**Plan:**
1. With separate deployment approval, use the existing managed refresh path, verify installed `agent-feedback scan --help` exposes `--repair-candidates`, and run the existing saved/synthetic export smoke. Do not push or modify active profiles beyond the approved refresh. If deployment is not approved, an ordinary observed fact can still be reviewed manually.
2. During existing manual diagnostics, use `agent-feedback scan --exec-trace PATH --repair-candidates` when a supported export exists. Select one candidate with plausible recurrence; do not harvest unrelated traces or invent an example as production evidence.
3. Independently confirm the operation via repository-owned docs/configuration and safe execution in the actual applicable environment where permitted. For test runners, establish identical test selection, nonzero tests, authoritative exit status, relevant runtime and unchanged inputs. No replay of untrusted raw commands. Verify no existing instruction already supplies the fact. Identify what would invalidate it.
4. With owner approval, place one concise, nonsecret fact in an existing narrow repository instruction or skill/reference; prefer on-demand documentation if the fact is not relevant to most starts. Include scope and source/validation pointer in existing documentation. No new database, global policy block, hook or automated promotion.
5. In later ordinary eligible tasks observe whether the correct form is used first, whether rediscovery is avoided, and whether it was actually delivered/consulted. Do not interpret natural observations as causal. If recurring cost and expected payback warrant it, request a matched native comparison: same task/seed without versus with the verified fact; preserve all other instructions. Do not use the same task that generated the fact as held-out evaluation.

**Metrics/gates:** Primary: avoidable operational discovery rounds/calls per correct task. Proposed pilot target: eliminate at least one independently demonstrated unnecessary failure/discovery round in a relevant pair; for confirmation, positive net provider input and owner/engineering time with no added required-work regressions. Record fact tokens and actual activation frequency, first-attempt success, failure count, verification and maintenance time. Skill category targets apply to any distinct loaded-content/helper optimization, not to the invented claim that adding a fact compresses a skill.

**L1:** fact correctness, scope and freshness independently verified (not just AF-K01-R detection). **L2:** correct placement and delivery, no contradictory or duplicate instructions, bounded footprint and credible net benefit. **L3:** matched reuse benefit if claimed; otherwise observational only. Approval of a documented operational fact is not adoption of a new shared policy optimization.

**Stop:** no verified actionable fact, already documented, environment unknown, unsafe check, no recurring need, or cost exceeds plausible savings. Retire/revise only with approval if contradicted.

**Deliverable:** one reviewed fact or no-go record, evidence pointers, placement/rollback diff if approved, actual reuse observations, verdicts. No mandatory new artifact beyond existing research/operational docs.

## 4. OUT-02 — Deterministic large-output projection

**Hypothesis:** local deterministic projection of a genuinely large output preserves sufficient evidence while reducing model-facing payload. **Primary category:** Retrieval (Integration if delivery path changes). **Primary metric:** total model-facing local evidence tokens per equivalent operation, including expansion and projection metadata.

**Baseline:** the earlier quiet unittest experiment saved only 65 local tokens even on 4,096 tests; closed. A prior disputed read-only task contained 37,278 local tool-result tokens; this is a lead, not a measured avoidable share or eligible replicated cohort.

**Plan:**
1. Obtain one actual large captured output from an ordinary task and its original requirement. Candidate priority: structured JSON/config, combined diagnostic command batches, build logs or Git evidence. Identify repeated occurrence before developing a treatment; a single captured output may justify only exploratory component testing. Use the disputed historical capture only as a labeled exploratory fixture if it is available and safe.
2. Independently enumerate required fields/relationships, warnings, errors, status, ordering, provenance and any necessary exact output. Establish which data is dispensable for that operation. Pick one format and existing supported command/API projection (native field selection, JSON query, structured report). Do not design a universal compressor.
3. Compare full capture versus deterministic projection on the same immutable input. When a safe raw expansion is required, retain the exact original capture from that execution or prove equivalent supported expansion on the immutable input; never silently rerun mutable operations. Preserve permissions, exit status and evidence references. If the native flag suppresses material original evidence with no equivalent expansion, reject for that contract. Never hide failures by piping away exit status.
4. Freeze positive and negative fixtures: successful output, partial/truncated, malformed, empty, error, warning, unknown fields, redaction/security, expansion parity, supported consumer compatibility. Measure tokens with the existing local tokenizer and local latency/CPU/RSS, including retention/expansion costs. Do not export private captures.
5. If L1 passes, qualify natural invocation and supported consumers, including error/cancellation and final-state verification. Do not install a proxy or hook to force use. A model-visible projection warrants separately authorized matched native evidence before broad default adoption; measure cumulative input, tool rounds, expansion and correctness against C, not an artificial dump-everything baseline.

**Gates:** maintained Retrieval screen evidence tokens −10%; additionally proposed absolute floor ≥500 local tokens per affected operation, inclusive of projection/expected expansion overhead, frozen before test. Preserve 100% independently required evidence. L2 requires no consumer regression or material unjustified latency tail/permissions loss and credible prevalence/net benefit. L3 pilot reference −10% cumulative input on eligible tasks, with no quality loss; freeze after evidence screen but before runs. A local token reduction is not provider savings.

**Stop:** no material captured output, necessary evidence cannot be enumerated, existing C already projects it, total output/expansion saving below threshold, raw expansion/verification unsafe, or new global mediation infrastructure required. Do not reopen quiet unittest or Smart Read without new evidence.

**Deliverable:** one operation-specific projection contract, offline paired results and reproduction, explicit L1/L2/L3 verdict; implement only the smallest approved native/helper change if justified.

## 5. ENG-01 — Task-specific engineering contracts

**Hypothesis:** precise task boundaries reduce unnecessary generated code and iterations beyond existing C/Ponytail. **Primary category:** Policy (task-local conditional content, not persistent policy shrinkage). **Primary metric:** independently unnecessary gross generated production/test lines per correct eligible edit task; use a different preregistered metric only if code waste is not the observed mechanism.

**Baseline:** prior 36-token clarification qualified on one fixture, no actual model behavior measured. No ordinary edit cohort available then. Keep Ponytail, review and all shared obligations.

**Plan:**
1. Apply a short task-local clarification on an upcoming ordinary edit when the boundary is materially unclear. Do not create a permanent prompt template or extra planning turn. Record the original requested behavior and the exact clarification; it must not add features, reveal hidden oracle details or prescribe an implementation unavailable to the control.
2. Specify required behavior, affected invariants and exclusions; required caller tracing and verification remain unchanged. Illustrative form: “Change only [behavior]; preserve [invariants]. Do not alter [unrelated scope]. Verify [required outcomes]. Report result, checks and remaining risks.” Omit already obvious clauses.
3. After ordinary completion, independently assess the diff and saved edit events where supported. Separate necessary production/test/config/docs changes, gross generated code including reverts, avoidable churn, final diff, and unnecessary prose. Classify uncertain/opaque items as unknown, not waste. A task with an apparent smaller diff is not necessarily better. Ordinary observations are descriptive, not a causal claim.
4. Only if concrete recurring avoidable implementation work is found, freeze a paired comparison across two independent task families (e.g. shared bug fix and bounded feature). Control original request; treatment original request plus clarification. Equal required behavior, invariants and hidden oracle. Blind independent reviewer to arm where feasible. No changes to shared policy or effort. Use common live protocol with separate approval.

**Gates:** proposed −20% unnecessary generated lines and a meaningful absolute reduction (initial screen ≥20 avoidable lines on each of two comparable baseline tasks); no new unnecessary abstractions/dependencies, preserve all required correctness and tests, no increase in aggregate input/rounds/calls without explicitly accepted net trade-off. Count added prompt tokens and owner time to author clarifications. These are plan-specific behavioral targets, not maintained Policy footprint thresholds. If baseline waste is zero, percentage is undefined and no code-reduction claim is eligible.

**L1:** semantic task boundary, valid oracle and independent scoring qualified. **L2:** task-local use compatible with existing obligations; no new persistent content. **L3:** replicated native comparison required for behavioral effectiveness or shared default.

**Stop:** no meaningful ambiguity/waste, clarification changes task difficulty or correctness obligations, evidence cannot score discarded code, or owner authoring cost outweighs likely benefit. Continue ordinary engineering, not benchmark creation for its own sake.

**Deliverable:** exact control/treatment text, independent scope/oracle review, ordinary observations or approved matched results, decision to use selectively or reject.

## 6. LOOP-01 — Failure-loop prevention

**Hypothesis:** recognizing repeated unsuccessful strategies can prevent redundant inference, without suppressing legitimate retries. **Primary category:** Lifecycle (Diagnostics for retrospective detection). **Primary metric:** independently avoidable completed responses per affected correct task.

**Plan:**
1. From ordinary traces, find at least two independently verified examples of the same avoidable loop mechanism (not merely nonzero exits). Establish a causal reason retries were unnecessary, what changed between attempts and the correct next decision. Separate transient recovery, legitimate search, test/fix cycles, different targets, cancellations and environment changes.
2. Check existing Agent Feedback repeat detection, AF-K01-R, checkpoints and native controls for equivalent capability. If retrospective reporting is sufficient, use it; do not move automatically to runtime intervention.
3. Qualify the smallest advisory rule offline: explicit repeated unchanged action, structured statuses, ordered IDs, state/provenance known as required, no contradictory evidence. Missing evidence means unknown. Test meaningful retries and recovery, concurrency, mutations, false success, duplicate records, stale hints, sensitive output.
4. First prefer a task-local verified operational instruction or existing manual diagnostic. Only if material loops persist and a supported native intervention is separately authorized, propose a bounded advisory nudge with explicit override/fallback and no hard blocking; assess native dispatch, permissions and added latency/inference. No automatic command execution or forced task termination.
5. Freeze a matched live test against C only if the intervention is supported and eligible; include ordinary legitimate retry controls, costs of false warnings and recovery. A nudge creating a new model round must be counted.

**Gates:** Lifecycle target eliminate demonstrated redundant inference (or other maintained category threshold if chosen before test); proposed minimum one avoided response per affected task in the intended mechanism, positive net input/time across eligible tasks, zero false interventions on defined safety/legitimate-retry controls. For diagnostics alone, independently verified coverage qualifies without claiming workflow savings. L1 detector controls, L2 native delivery/recovery or opt-in reporting, L3 for actual prevention.

**Stop:** no independently avoidable loop, evidence cannot distinguish legitimate retries, existing capability sufficient, intervention adds net rounds/cost or requires unsafe trust/permissions. Do not enable TokenEconomizer loopguard by default.

**Deliverable:** concrete loop cases and no-go/advisory/intervention proposal; only implement the separately approved minimal mechanism.

## 7. AF-K02 — Additional repair detector coverage

**Hypothesis:** one additional deterministic advisory detector can identify actionable sequences missed by AF-K01-R. **Primary category:** Diagnostics. **Primary metric:** independently verified additional supported diagnostic coverage, not provider tokens.

**Plan:**
1. After normal AF-K01-R use, identify a concrete missed actionable sequence with available structured evidence. Consider one family only: extended runner-form repair, LabelRepair or MissingTool; NetworkBoundary only if supported by authoritative evidence. EmptyGit low priority. Reject EnvValue/literal assignment extraction. Choose from evidence, not a predefined feature backlog.
2. Inspect the existing parser and AF-K01-R implementation; verify novelty and smallest extension. Keep the advisory classification (unknown environment/causality cannot be silently upgraded). Original AF-K01 remains BLOCKED.
3. Freeze supported syntax/identity, serial ordering, authoritative structured status, evidence of actual operation, reject ambiguous/compound/mutating/conflicting input, fixed safe labels and redacted references. No raw arguments/output or secrets. Deduplicate captures; no recurrence claim across unverified scopes. Use synthetic credential-free positive/negative controls and a held-out real example where approved and safe.
4. Implement only in the existing explicit export scan, if authorized; preserve default reports and other formats. No generic detector framework, new capture, hooks, dependencies, state, auto-promotion or inference. Run focused and affected regression checks after final edit; compare overhead on existing replay facilities, not a new benchmark system.

**Gates:** 100% expected supported positives and zero false positives on frozen defined negatives; report unsupported cases explicitly, no unsafe disclosure, no regressions. Measure median/p95 added local time and RSS on supported fixtures; compare to current AF-K01-R baseline, not its historical 0.239 ms as a universal cap. Freeze acceptable overhead based on actual scan frequency/benefit. L1 detection/safety; L2 compatibility and scoped net diagnostic value; L3 not necessary for unchanged default execution, no workflow savings claim.

**Stop:** no missed useful case, missing authoritative evidence, no safe bounded output, overlap with existing reporting, or generic parsing/capture architecture needed. Do not broaden detector merely to increase count.

**Deliverable:** one additional qualified detector or no-go with preserved evidence; owner-approved integration/deployment separately.

## 8. KNO-02 — Knowledge freshness and invalidation

**Hypothesis:** scope-aware review of approved operational facts prevents stale instructions and costly rediscovery. **Primary category:** Skill (Policy correctness if scoped instruction is wrong). **Primary metric:** verified stale/contradictory knowledge defects corrected and cost of review per applicable fact.

**Plan:**
1. Wait until KNO-01 yields actual approved reusable facts and either a stale/contradicted fact, or repeated manual maintenance effort. Do not create a fact registry in anticipation.
2. Identify existing owner/source of truth, scope, version or runtime dependency, validation pointer and concrete invalidation trigger (e.g. runner/config changed). Use existing doc locations or Git history; no secret values. A failed command alone is a contradiction candidate, not proof of staleness.
3. For one fact, independently validate against current authoritative configuration and safe applicable execution. If stale, propose removal or scoped correction; if still valid, retain; if unknown, mark uncertainty and prevent automatic trust. Owner approves changes. Revalidate on relevant ordinary changes rather than every startup.
4. Only if maintenance volume demonstrably warrants it, qualify a deterministic opt-in check using existing review/diagnostic entry points (e.g. compare a fact's source identity or version with current known scope). Check false positives, unknown state, cross-repo/environment, legitimate upgrades and missed changes. Never auto-delete or rewrite instructions. No TTL daemon, contradiction database or new hooks.

**Gates:** zero known incorrect promotions/retirements on defined controls; correct source/scope, obligations and precedence; no new recurring startup input; positive net maintenance value. For a demonstrated policy composition/incorrect-instruction defect, use the maintained correction target rather than inventing token savings. L1 independent freshness decision; L2 safe existing workflow integration; L3 required only for claims of workflow savings or a changed shared model-facing default.

**Stop:** no approved facts, no stale-knowledge issue/maintenance burden, existing docs already handle it, source not verifiable. A manual correction needs no dedicated research campaign.

**Deliverable:** narrowly approved correction or review procedure in existing docs; automation remains deferred unless materially justified.

## 9. KNO-03 — Scoped knowledge delivery (automatic injection last)

**Hypothesis:** when verified facts are repeatedly missed despite appropriate scoped placement, better delivery can avoid rediscovery with positive net context benefit. **Primary category:** Integration (Policy/Skill/Lifecycle impacts). **Primary metric:** net context/input per eligible correct workflow including unused delivery, with verified access to required facts.

**Plan:**
1. Require KNO-01 validated facts and observed reuse, plus evidence of at least two applicable tasks missing a fact because of delivery/discovery rather than incorrect content or disregard. Establish actual delivery from model-facing local evidence where supported; disk registration alone insufficient. Prefer fixing a demonstrated existing scope/placement error.
2. Compare existing on-demand reference, existing skill loading and native scoped repo instructions. Choose narrowest supported mechanism, preferably no new hook. No raw trace-to-prompt injection. Only reviewed nonsecret facts with explicit applicability and owner approval; no automatic learning, promotion, broad global instruction blocks or cross-environment assumptions.
3. Freeze bounded content and activation scope before measurement (initial exploratory budget ≤4 facts and ≤150 actual local tokens per applicable delivery; these are proposed caps inspired by upstream, not measured provider usage). Measure actual composed payload including metadata/map, inapplicable sessions, cache state, duplicate delivery, compaction/resume and explicit expansion if relevant. Verify authority/precedence, freshness, removal/rollback, security and unsupported launchers. Removing a file does not retract already delivered context.
4. Only if existing delivery mechanisms cannot solve proven material waste and a supported native hook is explicitly approved, design the minimum deterministic conditional injection; independently qualify dispatch, timing, permissions, duplicate and stale delivery, cancellation and lifecycle overhead. No detached learner or persistent state service. Separate implementation and activation decisions.
5. Model-facing delivery changes require separately approved replicated native comparisons before shared adoption. Compare current correct scoped workflow vs proposed delivery, not a deliberately undocumented control. Include applicable and inapplicable tasks; count unused repeated input, cache split, lookup/round savings and maintenance.

**Gates:** Integration footprint screen −10% or ≥500 tokens when testing reduction of an existing footprint; adding a bounded fact instead needs demonstrable equivalent required knowledge delivery and a separately frozen net workflow benefit target, not a false footprint-saving claim. Proposed live target −10% cumulative input on affected workflows, positive net benefit across all intended activations, no quality/call/round regression and no accidental duplicate/inapplicable injection. L1 deterministic composition, L2 supported delivery/lifecycle/permissions, L3 replicated behavior before shared default.

**Stop:** facts not verified, delivery failure not established, existing on-demand/scoped instructions sufficient, any unsafe or duplicate/stale delivery, negative payback, new infrastructure required without material evidence. Automatic injection may never be justified.

**Deliverable:** delivery decision with measured applicable scope, actual context evidence, rollback and independent verdicts; no rollout without approval.

## 10. How to reopen one opportunity

Use the following instruction only after ordinary work produces evidence that meets the plan's reopening condition. Replace the ID and evidence pointer. For ENG-01 and manual KNO-01, prefer incorporating the practice into the actual engineering task instead of starting a separate controller session.

> Execute only plan [ID] in REMAINING-OPTIMIZATION-ROADMAP.md using [specific ordinary task or evidence pointer]. Read the current maintained optimization principles, category target and relevant research closeout; reuse baseline findings. Confirm evidence availability, novelty, materiality and independent correctness criteria before further work. If a gate is missing, stop and report the exact blocker; do not rescreen closed cohorts. Use the smallest supported mechanism and preserve C/Ponytail, required tracing, review and verification. This request authorizes opportunity assessment only unless implementation, deployment or a native experiment is explicitly approved separately. No new runtime infrastructure, background hooks, upstream fetches or profile modifications. Return the evidence, one concrete next step or no-go, separate L1/L2/L3 status, cost and limitations. Do not execute another roadmap ID.

## 11. Closeout format

For each activated plan record: exact candidate and category; baseline revision/effective scope; evidence and eligibility denominator; control/treatment and frozen threshold; independent verification; local and provider cost separately; L1/L2/L3; implementation/integration/deployment distinctions; remaining costs and payback (unknown when unmeasured); accepted/rejected/blocked/waiting verdict; next reopening condition. Use existing research archive and concise maintained closeout only when there is a material new finding. Keep prior verdicts and governing targets unchanged.

## Basis and limitations

The original plan (SHA-256 `5ebced1949f650be6bf84566d76fc6abd2514b1d264f0790c1953b9fff3641ba`) drew on the governing project documents, the Ponytail and Agent Work Reduction results, and the owner's AF-K01-R integration report. The closeout uses the seven existing assessment reports without rerunning the investigations. Current production prevalence and L3 benefit are unknown. The retained thresholds, checkpoints and replication design are prospective, not governing policy or evidence of savings.
