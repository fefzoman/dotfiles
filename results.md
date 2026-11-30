# Optimization opportunity assessment

**Keep Configuration C. Further optimization research is not currently
justified on the available evidence.** The fresh trace review found a
recurring login-shell *request form*, not a recurring, measured startup
cost. A second native control can avoid writing session rollouts, but
would remove evidence the existing observer needs. Neither lead justifies
a benchmark or implementation.

## Comparator and evidence

The standing constraint is native Codex at **Standard** speed. The
[Configuration C baseline](ai/TOOLCHAIN.md#everyday-retrieval-configuration-c)
is the shared routing policy and optional navigation reference, native
tools, and bounded lexical Smart Read (five results and a 1,024 estimated
token implicit snippet budget). The optional guard, telemetry and post-tool
hooks were off in the last checked installed profiles; C is advisory,
not a permissions boundary.

- **Research 7, direct fixture comparator:** only the two accepted read-only
  C-High controls (entries 1 and 4). They used native Codex CLI **0.172.0**,
  `gpt-6.2-sol`, and locally resolved **High** effort, with a fresh isolated
  home, cold lexical cache and a named workspace sandbox denying credential
  paths. The C tree was `73597ac5d3ed21c46f1b75c297708168bcdc9f10`;
  the frozen manifest and launcher pinned the fixture tree, policy, Smart
  Read modules, prompt and argv. Archived config and thread preflight
  recorded no service tier, and the live rollout agreed: Standard at the
  native client, not an attestation of provider routing or effective effort.
- **C+ V2, corroboration only:** only the accepted read-only **C** entries
  1 and 4. Same pinned CLI, model, C tree, policy and High-effort argv
  template, in fresh containers under the frozen V2 protocol. The
  invocation requested no speed override; the V2 projection did not
  independently retain the resolved live tier. The two historical studies
  reuse fixture families and are not independent repository replication.
- **Production remains unqualified:** the prior production screen had
  **0 eligible turns** with contemporaneous effective C provenance. The
  separate runtime cohort had 20 secondary turns in one repository; its
  **551** reconciled responses accounted for **54,298,504** total,
  **53,079,040** cached and **1,219,464** uncached input tokens, with no
  attribution to avoidable work. It is not a production comparator. The
  checked High-effort historical profile is also not the
  [`??` launcher](ai/install.sh), which explicitly selects `gpt-6-sol`,
  Medium, a read-only sandbox and no approvals. Neither was pooled with
  the fixture controls. Current repository HEAD was `898bd0f`; no current
  running session was enrolled or assumed to have the historical settings.

The [research record](ai/RETRIEVAL-RESEARCH.md#preserved-evidence) identifies
the archives. This pass verified both studies' input and live checksum sets,
then re-counted projected native command items and reconciled projected
response counts and input sums with each saved run total. The original
observers deduplicated completed response IDs and cross-checked native
totals against Token Profiler; the projections do not retain those IDs.
The accepted reviews and correctness gates stand as recorded. No
underlying commands or frozen sessions were replayed. OpenAI describes
Standard as the default speed, separate from Fast and Ultrafast in the
[Codex speed documentation](https://developers.openai.com/codex/speed).

| Read-only C control | Fixture revision (prefix) | Native command items | Login-form items | Completed responses | Container wall time | Provider input | Uncached input |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Research 7: exact range and identifier | `f8389b0` | 4 | 0 | 3 | 19.817 s | 53,548 | 8,108 |
| Research 7: alias/dependency trace | `4ccf11e` | 7 | 7 | 5 | 22.077 s | 91,917 | 11,661 |
| V2: behavior and decoy resolution | `4ccf11e` | 6 | 6 | 4 | 24.006 s | 73,436 | 5,596 |
| V2: exact range and identifier | `f8389b0` | 2 | 2 | 2 | 12.040 s | 35,115 | 3,883 |

## Fresh lead: bypass redundant login-shell startup

The possible waste is executing login startup or replaying a shell snapshot
before a read that needs neither. Parsing the retained command strings
found `-lc` as the shell flag in **7/11** Research 7 command items
(**1/2** turns) and **8/8** V2 C items (**2/2** turns). Every projected
item exited 0. This is exposure across exact lookup, alias tracing and
behavior explanation, not an estimate of redundant startup. The same
ordinary fixture shows `-c` in Research 7 and `-lc` in V2. Those runs
were not a matched shell comparison. No trace attests that an avoidable
login actually ran, whether a snapshot was used, or the startup time.
The proven-removable count is **0/19 screened items**; production has no
eligible denominator.

The [official configuration reference](https://developers.openai.com/codex/config-reference)
documents `allow_login_shell=false`. Installed 0.172.0 advertises invocation
overrides in `codex exec --help`; the same-version archived config resolved
this setting to `true`. The
[0.172.0 command handler](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/tools/handlers/unified_exec.rs#L141-L166)
confirms the narrow guarantee: omitted `login` becomes non-login and
explicit `login=true` is rejected. This does not remove a source command
or guarantee fewer model rounds. Also, `codex features list` on the
installed client reported `shell_snapshot` stable and enabled; the
[0.172.0 implementation](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/src/tools/runtimes/mod.rs#L241-L299)
can already execute a nominal `-lc` command as non-login via a snapshot
when applicable. The proposed override was not activated; a displayed
flag alone cannot distinguish these paths.

**Gate — INSUFFICIENT EVIDENCE.** This is a different layer from prior
query grouping or stopping work: it targets local execution overhead
without removing reads. The control is deterministic at command selection,
but a useful net saving is not established. Even with no added overhead,
the affected controls would need about **1.20–2.40 s of removable
critical-path time per turn** to reduce each recorded wall time by 10%.
The saved elapsed times do not isolate any of that time. A one-setting
change is cheap; preserving executable identity, environment and exit
behavior across shell setups may not be. Differences in PATH, shell
functions or environment setup could break retrieval or required checks,
and rejected explicit login requests could add recovery calls and rounds.
Keeping the same sandbox is necessary but not sufficient for equivalence.
Reopen only with authorized, contemporaneous C evidence from independent
repositories and multiple read-only classes showing actual startup or
snapshot work on the critical path, a material removable share after
recovery costs, and matching executable resolution, source evidence,
exit status and permission behavior without it. The existing observer and
oracle can check actions and answers; the retained projection cannot
independently verify shell startup or its cost.

## Fresh lead: omit local rollout persistence

The [official CLI reference](https://developers.openai.com/codex/cli/reference)
and installed 0.172.0 `codex exec --help` both expose `--ephemeral`. It
deterministically omits on-disk session persistence, not inference,
retrieval, or all local writes. **4/4** screened read-only fixture controls
used a saved rollout as required by their acceptance path. Neither archive
isolates rollout write cost or critical-path time. No measured fraction
of whole-task latency or provider usage is attributable to persistence.

**Gate — BLOCKED BY CURRENT CONSTRAINTS.** This is a local I/O lead, not
the earlier proposal to change provider context or orchestration. The
flag itself adds little configuration cost, but using it here would
invalidate the existing response-ID/Token Profiler reconciliation and
remove the saved session used for native resume. Merely retaining the
final answer or turn totals does not replace independent observation.
There is no reason to trade auditability or resume for an unmeasured
saving. Reopen only if existing authorized evidence identifies material
critical-path rollout I/O in genuinely disposable read-only tasks across
repositories and task classes, and a supported native path preserves
complete per-response usage and verification without equivalent new
capture overhead. Keep permissions and evidence retention requirements
unchanged.

## Earlier treatments: no reopening

| Candidate | Recorded blocker and outcome of this review | Gate |
| --- | --- | --- |
| Group or omit retrieval, or stop earlier (DL01/DL03, E/F) | The query screen found **0 eligible sequences in 906 native commands**; nine hypothetical removals (0.99%) were only a ceiling for screened groups. No new evidence proves same revision and scope, prior delivery and continued availability, sufficiency, or independent arguments known before dispatch with preserved exit status. E regressed uncached input; F's read-only gain was concentrated in one pair. | **ALREADY INVESTIGATED** |
| Trim wrappers or compact source labels (RT01, R04, C.1) | Seven clipped indications in 531 retained results did not show required evidence loss; exact cross-layer linkage was absent. C.1 saved 513 estimated local tokens in five fixtures but lost all 61 parsed rows in a retained Agent Feedback case. No new compatible consumer evidence or provider attribution. | **ALREADY INVESTIGATED** |
| Change native effort | Research 7's accepted read-only input improved 12.51%, but one lookup supplied all net savings, the rejected wiring pair used 33.38% more input, and the verification pair did not run. The shell screen neither repairs the observer nor establishes a reproducible effort effect. | **ALREADY INVESTIGATED** |
| Preload evidence or mediate routing | All four Launch Evidence treatment runs fetched the evidence again; Strict did not preserve its full workflow gates. No new supported native control guarantees semantic sufficiency or complete operation binding with ordinary source, verification and permission behavior intact. | **ALREADY INVESTIGATED** |

## Status of the five metrics

| Metric | What the evidence measures | Status versus effective C |
| --- | --- | --- |
| Tool calls | Completed native items; these records do not separately enumerate model-facing wrappers or every operation inside grouped calls. Neither fresh control removes a read or verification action. | Open; no verified reduction |
| Completed model-response rounds | Reconciled completed responses; attempts, hidden retries and cancellations are separate, not inferred from response counts. No avoidable decision was tied to a candidate. | Open; no verified reduction |
| End-to-end latency | Archived wall time includes container launch, preparation, native execution and observer work, not manual review or queue/idle time. Neither startup nor rollout cost is isolated. | Open; no verified net saving |
| Cumulative provider input | Research 7 C-High read-only: **145,465** across **8** responses, **18,183.12** per response. V2 C read-only: **108,551** across **6**, **18,091.83** per response. These are separate descriptive baselines, not a counterfactual. | Open; no verified reduction |
| Uncached provider input | Same response sets, total minus cached: **19,769** and **9,479**, respectively. Provider cache conditions were not controlled. | Open; no verified reduction |

The fixture screen does not support a generalized prevalence or savings
estimate. No benchmark, implementation, new profiling capture, speed
change or profile change was made. A prior treatment should reopen only
when authorized evidence resolves its specific blocker; the fresh leads
need measured, attributable work and a supported way to remove it
without losing correctness, caller or dependency coverage, verification
or permissions.
