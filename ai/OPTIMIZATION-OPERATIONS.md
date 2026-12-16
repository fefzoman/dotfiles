# Optimization operations

Use two complementary routes: **ordinary-work screening** for concrete
friction and **directed exploration** for plausible high-leverage mechanisms.
Neither route is mandatory in ordinary engineering. The aim is to learn and
adopt worthwhile improvements, not to generate stop decisions or reports.

Keep [Configuration C](TOOLCHAIN.md#everyday-retrieval-configuration-c), Ponytail
full, existing collection and other operational settings until separately
approved adoption. Follow the [three gates](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate),
[category targets](OPTIMIZATION-TARGETS.md) and [research register](OPTIMIZATION-RESEARCH.md#prospective-exploration-register).
These rules supersede earlier ordinary-evidence-only restrictions for exploratory
research. Historical outcomes and frozen criteria remain intact. The register
is a prioritization aid, not a recurring assignment or authorization.

Apply the [engineering practices](OPTIMIZATION-PRINCIPLES.md#engineering-practice)
in ordinary work now, without new mandatory procedures. EP-01–EP-04 define
experiments, not prerequisites to exercising judgment in normal engineering.

## Directed exploration

An owner may initiate a dedicated research session on one question without a
natural incident, production denominator or demonstrated payback. Use ordinary
records when readily available; otherwise select a representative controlled
fixture or real upcoming task. Mark provenance and do not claim operational
prevalence from a controlled fixture. Choose a question with high potential
leverage or one that cheaply resolves a concrete blocker in a prior study.
Prefer a workflow-level mechanism over further low-value component tuning.

| Step | Deliverable and action |
|---|---|
| Gate 1: admit | One question, plausible causal mechanism, strategic/category target, earlier evidence and why it is unresolved, candidate control, independent check or bounded plan to establish one, permission/isolation boundary, explicit budget and stop rule. No requirement for measured recurrence or payback. |
| Prepare | Reuse existing fixtures, native controls and oracles first. Resolve the highest-value prerequisite with one inexpensive offline probe where possible. Check baseline correctness and whether the intended treatment can actually activate. Do not scan history merely to satisfy a denominator. |
| Gate 2: validate | Freeze protocol, metrics, independent oracle, control, scope, mandatory contracts and accounting. Execute only the authorized bounded comparison. A feasibility probe or one matched block may establish direction, not adoption. Track all attempts. |
| Decide | Classify the evidence and L1/L2/L3; identify the exact uncertainty resolved, remaining blocker and cheapest decision-changing next test. Record a concrete next action or why no safe informative action exists. Escalate only with new approval and a defined question. |
| Gate 3: adopt | Require applicable replicated evidence, supported integration, measured eligible prevalence and credible net benefit, owner approval, rollback and preserved obligations. Deployment is separate from research. |

**No passive-defer default.** If a hypothesis is plausible but a prerequisite
is missing, check whether a small safe substitute (fixture, direct replay,
observer control, supported invocation, candidate-scoped activation) can answer
it. If so, propose or perform that step within authorization and budget. If
not, name the blocker and the exact condition that would unlock it. Do not
make up evidence, weaken independent checks, bypass permissions or infer
adoption from an exploratory result. A prior empirical rejection still needs
a genuinely distinct treatment or justified replication.

### Exploration budgets and stop rules

The ordinary incident budget below is **not** the exploration budget. Agree a
separate research tranche before work. The default starting envelope for a
small question is up to 10 minutes active engineering time, 100,000 cumulative
controller input tokens, 4 completed controller responses and 6 top-level
controller tool calls for preparation and offline feasibility; use less if
sufficient. These are proposed defaults, not universal caps or evidence of
payback. An owner can authorize a larger explicit envelope when the question
requires it; do not terminate solely because a different ordinary-case budget
would have failed. Use available native enforcement; otherwise use advisory
ceilings and account for overshoot. Offline commands need no inference budget
of their own but still consume engineering and local resource time.

For inference-bearing experiments freeze separate numeric ceilings for each
arm and the whole tranche: cumulative provider input (including cache reads),
responses, calls, wall/active engineering time, and number of attempts. Include
controller usage, preparation, failed runs, observer/repair work and review in
research expenditure; keep these separate from measured workflow arm costs.
Start with the smallest informative matched block (normally one pair, or one
block of required arms). Expand only if the first result warrants it, within
the approved budget and prospective protocol; a new confirmation cohort needs
separate authorization. No automatic repeated retries, replacement runs or
unbounded repair. If the next step cannot be bounded, stop or ask the owner for
a specifically justified change in scope. Missing counters are unknown, not zero.

Use a one-page or shorter protocol, one compact outcome entry, and existing
native traces where available. No new instrumentation by default; a specific
instrumentation repair may itself be a bounded Research/Diagnostics hypothesis.
At closeout report research expenditure, including failed and incomplete work,
in the relevant native units. Compare research cost per valid conclusion over
subsequent tranches, not simply the number of closed candidates. Stop when the
next experiment's information value no longer justifies its cost. No scheduled
review, background scan, new startup policy or automatic deployment is created.

Default mixed retrieval enforcement is closed as a resource optimization.
The maintained default homes use hook-inactive Configuration C; the corrected
guard remains optional. Do not expand denial-based routing without materially
different evidence or a different mechanism. See the
[retrieval closeout](OPTIMIZATION-RESEARCH.md#default-mixed-enforcement-closeout).

## What Agent Feedback can establish

| Evidence source | Maintained capability | Important limits |
|---|---|---|
| Claude and Codex transcripts | `scan` and `analyze` report findings and offer a compact view; `scan` can audit session coverage. `locate` resolves one selected tool-result reference; `propose` gives an account-wide advisory or eligible repository draft. No hooks are needed for this path. | Repository analysis filters findings but still reads local profiles; the locator opens at most one transcript. It locates the current retained record, not a historical snapshot. Claude generally lacks shell exit codes, Codex shell reads lack Claude's structured file-range accounting, and wrappers can hide nested calls. |
| Already saved Codex `exec --json` | `scan --exec-trace` compares recognizable source ranges, search results, inventories and Git output within a turn. Edits and possible writes break the comparison. It counts recognized completed native items and reports available completed-turn usage. | Codex export only; not a Claude print-export parser. No per-response timing/usage join, nested execution count, reliable effective worktree, or model-delivery proof. Partial or unrecognized output can hide evidence. Exports do not qualify for drafts. |
| Opt-in command-form repair | Maintained `--repair-candidates` finds adjacent serial failed/successful allowlisted Python `unittest` forms with matching literal arguments, structured status and a positive test summary. Contradictory or unsupported evidence is suppressed. | Syntactic pairing only. Effective environment, worktree, identical test selection, cause and recurrence are not established; no draft or promotion. |
| Existing hook metadata | `report` summarizes retained sessions and known gaps; `analyze --hooks --repo` diagnoses one opted-in repository separately from transcripts. Hooks cover signals such as permission requests, lifecycle events and supported failure metadata. | Private, metadata-only SQLite (seven days, 256 MiB); no command output, final validation or usage accounting. Collection fails open. Reports cannot count missing events, show out-of-scope dispatches or establish critical-path overhead. Empty is not healthy and ended is not correct. |

**Check the installed CLI.** The [accepted baseline](INVENTORY.md)
was verified by revision and offline checks, not by the package version
alone. If host support is uncertain, use `agent-feedback scan --help` for
`--repair-candidates` and `agent-feedback locate --help` for native
navigation. Routine screening needs no refresh.

**Verified is narrower than either.** Fixture tests cover parsing, privacy,
rules, draft eligibility and collector/installer behavior for both clients
within the supplied formats. [AF-K01-R](OPTIMIZATION-RESEARCH.md#af-k01-r--advisory-command-form-repair-discovery)
passed offline component and opt-in integration checks, not ordinary-work
activation or workflow savings. [LC02 recovery](OPTIMIZATION-RESEARCH.md#remaining-optimization-recovery)
verified installed declaration, native discovery and direct fixture acceptance.
The first operational review found retained SessionEnd rows but could not tie
them to ordinary work. A scoped row can confirm collection for that session,
not coverage across profiles or versions.

Treat every signal as provisional. Feedback doesn't know the engineering
outcome, whether the model received or retained the earlier evidence, or
whether it was enough. Token costs are associated reply usage (including cache
reads where recorded), not recoverable tokens; time is an observed tool-step
interval, not necessarily blocking time. Findings can overlap. Don't sum them,
convert them to savings, or count flags as independent cases.

## From observation to decision

This is the ordinary-work route. Use one compact check of existing records,
preferably outside an agent session. It does not restrict directed exploration.

1. **Screen.** When ordinary work surfaces a costly repeat, unexplained failure
   or decision-relevant gap, use one compact report or a supplied selected
   reference. Explicit `$agent-feedback-analysis` defaults to account-wide
   screening; manual screening should normally be repository-scoped. Rank up
   to three leads by relevance, affected tasks, associated usage and potential
   materiality. Flags are leads, not proof of waste.
2. **Triage.** Within the incident budget, select the strongest specific lead
   and inspect the minimum native records. Identify intent, provenance, actual
   operation, independent correctness evidence and plausible avoidable work.
   Unknown provenance is a reason to triage, not to assume ordinary evidence.
3. **Investigate.** Apply the [incident entry gate](#investigation-entry-gate)
   for deeper model-assisted case analysis. Ask one question that would change
   a decision. Do not expand an unrelated historical sweep to fill a gap.
4. **Qualify or explore.** Independently verify that an alternative available
   at the time preserved the required outcome, evidence, permissions and
   failure handling. Exclude legitimate retries, freshness checks, necessary
   expansion and post-edit verification. A qualified operational opportunity
   additionally needs measured prevalence and credible payback. If these are
   missing but a plausible mechanism remains, record a Gate 1 exploration
   candidate with a cheap next test; do not label it empirically rejected.
   A controlled test needs separate authorization and the directed route.
5. **Validate and adopt.** Use Gate 2 for matched controls and evidence; Gate 3
   for applicable L1/L2/L3, compatibility, measured eligible frequency, net
   benefit and owner approval. Qualification is not implementation approval.
6. **Close or advance.** Record the disposition, actual test level, evidence,
   blocker and next decision. Resume ordinary work after the case budget is
   exhausted. A stop in ordinary screening does not foreclose a separately
   authorized research question.

The analysis skill stops before implementation. Report the main patterns,
ranked leads, selected evidence and actual operation, hypothesis, primary
category and target, disposition, next action and review cost/limits. For
example, a flagged reread after an edit may be required verification. A
pre-edit reread may be avoidable only if earlier evidence was available and
sufficient. Neither flag alone establishes an operational default change.

Naturally observed friction may surface or rank a lead. EP-04 tests whether
that improves selection; it does not require soliciting notes or adding a
report, automatic logging or scheduled review.

## Inference-free screening

When ordinary work surfaces a lead, run one compact check from a terminal
outside any agent session. Start with the repository and the shortest useful
recent window. Substitute the real repository path and an ISO date or
timestamp (a date means local midnight).

```sh
agent-feedback analyze --repo /path/to/repo --since YYYY-MM-DD --format compact
```

Use `agent-feedback scan --since YYYY-MM-DD --format compact` instead only
when aggregate coverage or cross-workspace recurrence is relevant. For
retrieval overlap in an already saved export, use
`agent-feedback scan --exec-trace /private/export.jsonl`
without `--since` or `--details`. Add `--repair-candidates` only if the local
CLI supports it and command-form pairing is the question. If unavailable,
review the selected pair manually; don't reinstall for routine triage. For
permission or collector evidence use
`agent-feedback analyze --hooks --repo /path/to/repo` (no `--since`), or
`agent-feedback report` for retained session health. Use this branch only
where collection and its store already exist. Hook and transcript evidence
are separate; join them only with reliable correlation.

Use known provenance when selecting a lead. Exclude research, benchmarks and
optimization work (including screening and investigations) from ordinary-work
findings and denominators. Unattributed records are not ordinary evidence,
but may be checked in preliminary triage. Manual triage can also be done
locally without inference. If the evidence needed to answer the question is
unavailable after bounded triage, stop without expanding the search. A missing
record alone does not establish a diagnostic defect.

## Investigation entry gate

For the ordinary-work incident route, start a formal model-assisted
investigation only when you can name all three. This gate does not apply to
preliminary triage or to separately authorized directed exploration:

- One specific incident surfaced by ordinary engineering.
- Existing native evidence attributable to that incident, with a private
  reference and an independent check available for the disputed behavior.
- An unresolved material question that local screening and direct inspection
  could not answer, and the decision its answer would change.

Give the agent only the incident, the minimum evidence, the check and the
question. Consult only the relevant category or historical condition, not the
full optimization framework. Passing this gate permits incident investigation, not treatment implementation.
A dedicated research question uses Gate 1 and its own budget instead.

Set an ordinary incident case budget before preliminary triage (or before investigation if the
prerequisites were supplied). Triage, formal investigation and qualification
draw from the same budget. Default ceilings are **100,000 cumulative
provider input tokens** (cache reads included), **4 completed model responses**,
**4 native top-level tool calls** and **5 minutes of engineering effort**
where observable. Lower them for a smaller question. Use any existing native
limits that actually enforce a ceiling; otherwise these are advisory stop
criteria, not runtime caps. Use available counters without asking the agent to
audit itself. Stop at the first ceiling reached, or earlier if the next step
would likely exceed it. Post-response accounting cannot prevent an overshoot.
Record missing counters as unknown, not zero; if the next step cannot be
bounded, stop.
Stop immediately if required evidence is unavailable or the question is answered.

### Verify only the selected evidence

For a selected transcript result, run `agent-feedback locate REF` with its
private reference. If filename discovery cannot narrow the search, use
`--transcript` only with a trusted, already identified private JSONL file;
don't widen the scan just to find it. See the [CLI guide](agent-feedback/README.md#locate-one-native-result)
for full identities and provider limits.

Read only the selected evidence in its private native record. Compare ordered
items, statuses, inputs and intervening state; for a test repair confirm
the same nonzero tests ran, not just the same count or a zero exit. Use
the repository-owned command and safe, authorized verification, never pasted
trace commands. When provider accounting matters, run locally
`token-profiler codex session SESSION_ID` or
`token-profiler claude session SESSION_ID` for the known session (or its
private JSONL path; use `--home PATH` after the client for another profile).
Reconcile each available response once, keeping cumulative input, cache
reads, fresh/cache-creation input, output, recorded reasoning, response count
and native item counts distinct. Reasoning is not extra output to add again.
Record unsupported fields and missing joins as unknown. Local payload size,
estimated attribution and completed-turn totals cannot price an avoided round.

For a recurrence check, keep task mix and settings comparable, note coverage,
and report verified incidents per eligible task or invocation, with sample
size. Scan-level rates per 1,000 calls and shares can screen unequal windows,
not prove a change helped. Reuse the same source, repo and cutoff within a
review; repeated commands reread current records. The analysis skill does not
scan again for references or open unrelated transcripts. In manual reviews, use
`--format json` only when more evidence references are needed, and leave
`--details` off by default.

A draft is optional, not a review step. If useful,
`agent-feedback propose --repo /path/to/repo --since YYYY-MM-DD --issue ISSUE-ID`
prints, but never applies, a draft for a supported rule with at least three
incidents across two independent repository sessions. That is a draft threshold,
not qualification. **Never apply generated patches automatically.** Check
whether the obligation already exists, who owns it and whether a narrower
existing reference or mechanical fix suffices.

## Where a finding belongs

Use one primary [category](OPTIMIZATION-TARGETS.md#2-target-register). These
routes identify evidence for ordinary-work qualification and operational
adoption. Historical reopening conditions apply to their original scope; they
are not additional Gate 1 exploration admission requirements. For untested
mechanisms or blocked studies, use the directed route to resolve the blocker.

| Feedback finding or corroborating observation | Category and reopening condition |
|---|---|
| `missing_executable`, `repeated_command_failure` | **Installation / Dependency** if a supported prerequisite or runtime is demonstrably wrong; verify the effective setup rather than add compatibility code. **Lifecycle** for [LOOP-01](OPTIMIZATION-RESEARCH.md#remaining-optimization-roadmap-closeout): two natural, independently verified cases of the same avoidable loop, with ordered statuses, state changes, what was known before retrying and the correct next decision. Exclude legitimate retries. A lookalike command or one successful alternative isn't a loop. |
| Command-form repair candidate | **Diagnostics**, then **Policy/Skill** only if a verified fact belongs there. [AF-K01](OPTIMIZATION-RESEARCH.md#af-k01-r--advisory-command-form-repair-discovery) remains blocked for attribution. [KNO-01](OPTIMIZATION-RESEARCH.md#remaining-optimization-roadmap-closeout) needs a natural candidate (or separately authorized managed opt-in), repository authority, independent same-operation verification, useful recurrence, no duplicate guidance and an invalidation trigger before owner-reviewed reuse. KNO-02 needs an approved fact with contradiction or repeated upkeep; KNO-03 needs observed reuse and at least two applicable tasks missing a validated, approved fact because of delivery or discovery. Prefer existing references and scope; no injection. |
| `repeated_read`; export `repeated_source_range`, `overlapping_source_results`, `full_read_after_targeted`, `overlapping_inventories`, `repeated_git_probe` | **Retrieval** (or **Skill** for a proven reference reload). Prove unchanged relevant state, available and sufficient earlier evidence, and recurring material cost with a compatible replacement. [Retrieval mechanics](OPTIMIZATION-RESEARCH.md#adoption-and-reopening) still requires exact evidence, consumer parity and tail checks as applicable. [P2/D06](OPTIMIZATION-RESEARCH.md#p2d06-native-adoption-qualification) additionally needs recurring eligible default lexical activation; nonactivation, overlap and offline local tokens don't qualify it. [Cache reuse](OPTIMIZATION-RESEARCH.md#smart-read-cache-reuse) needs launcher-linked critical-path rebuilds and a safe cheaper freshness check. |
| `oversized_output` | **Retrieval / Diagnostics** for [OUT-02](OPTIMIZATION-RESEARCH.md#remaining-optimization-roadmap-closeout): a new complete ordinary capture of one structured operation and an independent contract for required fields/text, status, warnings, provenance and expansion from the same private capture. Establish recurrence for adoption. Don't clip on the size flag or rescreen the old cohort. |
| `long_turn` or polling-like mix | **Lifecycle / Runtime** for [terminal polling](OPTIMIZATION-RESEARCH.md#terminal-polling): link job and response IDs, wait arguments and readiness, and show a bounded control at the layer that yielded. A turn length cannot show where a round was avoidable. For real edit scope ambiguity, [ENG-01](OPTIMIZATION-RESEARCH.md#remaining-optimization-roadmap-closeout) needs a real upcoming edit, exact clarification and independent final-state scoring; a comparison is separately authorized only after two comparable baseline tasks each show at least 20 avoidable lines. |
| `permission_friction` | **Integration / Lifecycle** if repeated friction is independently attributable to an unnecessary dispatch or request and an equivalent supported control preserves approvals, denials, scope and cancellation. Review task authorization first; don't bypass approval or treat requests as denials. See the [Integration closeout](OPTIMIZATION-RESEARCH.md#integration-optimization-closeout). |
| `collection_gap`, missing coverage or independently reconciled mismatch | **Diagnostics / Research** for a reproduced parser, accounting or oracle defect with a known denominator and independent expected result. **Lifecycle** for collector activation or dispatch: require native scope and timing evidence; retained row counts and timeouts are not overhead. Keep existing collection and the [LC01–LC05 decisions](OPTIMIZATION-RESEARCH.md#lifecycle-v2--activation-and-registration-closeout). |

Feedback does not reconstruct startup composition, tool offers, shell startup,
persistence cost or effective delivery. For those leads use existing native
evidence only: [Configuration C's closeout](OPTIMIZATION-RESEARCH.md#configuration-c-opportunity-closeout)
requires opportunity-specific evidence as well as recurring cross-repository,
cross-task waste and a credible path to its 10% median paired improvement
gate, without aggregate regression in the secondary metrics.
For example, a startup duplication needs an exact contemporaneous duplicate,
credible provider impact and an ordering- and scope-preserving control. Follow
the [category closeouts](OPTIMIZATION-RESEARCH.md#category-level-findings-and-adoption-status)
for other areas with no direct Feedback signal. A quiet report does not rule
out those opportunities.

### When to reopen Workflow Execution Optimization

The [deferred Workflow decision](OPTIMIZATION-RESEARCH.md#workflow-execution-optimization-closeout)
remains historical: the native A/B/C comparison was not run. Directed
exploration can select a real upcoming task or an uncontaminated representative
fixture with a clear contract, independently checkable intermediate artifact
and final oracle. A prior failure, natural incident, measured prevalence or
proven payback is not needed to establish feasibility. First qualify the
artifact, baseline and transition offline. Test one contrast at a time:
continuous vs structured continuous, then structured continuous vs fresh
context if the phase boundary is feasible. Keep the full all-attempt cost
and correctness contract from the [Workflow target](OPTIMIZATION-TARGETS.md#7-workflow-execution-optimization).
Separately authorize native inference. Replication and eligible volume remain
necessary before operational adoption. No mandatory planning step or routine
context reset is introduced.

## Keep only what the next decision needs

A lead can end with no record. For a qualified, deferred or closed decision
worth revisiting, use the existing issue, change review or research record:
date and owner; case/decision ID; source type, bounded window, versions,
scope and opaque session/event or export-item references; checked contract
and oracle (for example, a test result and Git revision); measured frequency
and cost with unknowns; disposition, L1/L2/L3, gate reached, actual activation, blocker code,
next test or reopening trigger and its cost ceiling.
Keep pointers local/private if identifying; a shared note needs only a
sanitized summary and safe reference. Never paste transcripts, prompts,
arguments, outputs, reports, sensitive paths or digests as proof of anonymity.
Link to existing private evidence only for authorized readers, note expiry
if relevant, and mark evidence unavailable when it expires. Don't duplicate
records or extend retention to service this loop.

### First operational review — December 5, 2026

The review took about 2m 37s and made 21 native top-level tool calls. The
20-response checkpoint recorded 751,885 cumulative provider input tokens
(697,984 cache-read; 53,901 fresh). Accounting was partial. Git confirmed
ordinary installer work, but no available native record could be attributed
to it. Retained hook events did not close that gap. No opportunity or
diagnostic defect was established. The decision was to continue ordinary
observation. Staying within the time budget did not bound provider input;
the revised procedure has not demonstrated savings.

[AF-Q01](OPTIMIZATION-RESEARCH.md#agent-feedback-operational-qualification-closeout)
later exercised the whole procedure through an inconclusive stop. It was not
a matched comparison with the first review or a savings measurement.

## When to change Agent Feedback itself

AF-S05–S09 remain conditional, not an implementation queue. The table below
sets ordinary-work qualification and adoption evidence. A directed exploration
may instead use a bounded fixture to test a distinct parser/diagnostic mechanism
or reproduce a blocker, with independent expected results and no production
coverage claim. Start with inference-free screening when an incident exists.

| Precise gap | Activate a bounded proposal only when | Stop or keep manual when |
|---|---|---|
| **Unsupported command-form pair (AF-K02)** | An already available ordinary export demonstrates one missed serial pair with authoritative structured failure/success and independent proof of the intended operation and a distinct useful family. Show the miss in the maintained version, not just an older install. Freeze positive and legitimate negative controls and a scan-cost budget. | The maintained detector already covers it, equivalence is unknown, the family lacks recurring decision value, or added median/p95 latency, RSS, privacy or default-output behavior fails the agreed bounds. |
| **Avoidable failure loops or overlap not reliably qualified** | After the applicable LOOP-01 or retrieval gate, recurring verified cases show that the existing manual tools miss actionable evidence and that a bounded supported input can distinguish the cases from legitimate work. If attribution hinges on worktree, environment, delivery or readiness, require a reliable native join already available for both sides. | A manual check suffices, a join is missing, the rule would label legitimate retries or required reads as waste, or would need new capture, persistent state or intervention. Keep AF-K01 attribution blocked without equivalent evidence. |
| **Unsupported input**, such as Claude print exports or opaque nested activity | Already available ordinary records repeatedly contain decision-relevant evidence that transcripts, hooks and manual review cannot cover at reasonable cost. Show that the native format provides the needed fields, with independently checkable expected results and a privacy-preserving parser boundary. | It is a parity request without an operational case, the records lack the fields or reliable joins, or coverage would require new capture. Don't infer hidden executions from wrapper counts. |
| **Screening or evidence navigation cannot answer a bounded question** | An ordinary case with retained, independently identifiable evidence shows that the installed compact view or locator loses a necessary distinction or cannot resolve the selected reference. Reproduce the gap and show why existing detail or a known transcript path is insufficient. | Current commands answer the question, the record is missing or incomplete, or the proposed change only makes an unverified flag easier to act on. |
| **Parser, accounting, collection or performance defect** | A supported ordinary case shows an independently reproducible missed or wrong result that affects a decision, or a measured recurring bottleneck meets the Diagnostics or Lifecycle screen. Pin the format/version and expected records or native critical-path cost; rule out stale install, normal retention and unsupported formats first. | Registration, synthetic cost, row counts or a missing event alone are the evidence; there is no independent oracle, denominator, safe equivalent control or credible break-even. Repair or deployment, if needed, is a separate decision. |

Any experimental proposal needs explicit scope, independent controls and
unchanged privacy/security. Verified net diagnostic benefit and supported
consumers are required for adoption, not Gate 1. Stop the particular tranche
when the relevant check cannot be completed within the declared budget. No new
detectors, hooks, databases, services, schedulers, runtime mediation, automatic
patching or context injection are introduced here.
