# Integration optimization: M0–M3 decision

**Close without implementation.** The host `code_index` does initialize, and
Codex Apps and Ponytail have measurable local context footprints. None of
the observed costs can yet be removed with a demonstrated net benefit and
the required capabilities intact. Keep [Configuration C](TOOLCHAIN.md#everyday-retrieval-configuration-c)
and the current integration settings. Use the [inventory](INVENTORY.md) for
maintained ownership and installation details.

## M0 — Frozen baseline

On 2026-12-01 UTC, revision `328c38fa9e521d7d27a3d7396aae76ebf352d1e6`,
macOS ARM64: Codex **0.172.0** resolves from `/opt/homebrew/bin/codex` to
the versioned Homebrew cask; [Claude Code **2.1.332**](https://github.com/anthropics/claude-code/releases/tag/v2.1.332) resolves from
`~/.local/bin/claude` to the native versioned binary. **D** is default Codex
(`~/.codex`); **O** is the Orca account home selected by `CODEX_HOME`;
**Cld** is default Claude (`~/.claude`, no `CLAUDE_CONFIG_DIR`). Claude's
sourced Bash wrapper supplies the repository system prompt; direct native
launch does not. The full installer doesn't own O. D/O specify
`gpt-6.2-sol` / High; Cld specifies Medium without pinning a model.
SHA-256 prefixes of
sorted compact JSON projections (integration enablement, launcher shape,
cache versions and discovery settings; not hashes of credential files):
D/O `6bdad1307b38`, Cld `5ecd00e2c26f`.

[Codex 0.172.0 precedence](https://raw.githubusercontent.com/openai/codex/rust-v0.172.0/codex-rs/config/src/loader/mod.rs):
CLI overrides, trusted project, selected profile, user, cloud and system
defaults, subject to managed requirements and legacy managed overrides.
No named profile files or root project overlay were found in the inspected scope. For
[Claude](https://code.claude.com/docs/en/settings), managed settings take
priority over CLI, local, project and user settings; lists can merge. No
root project overlay or checked system managed file was found. Launcher,
remote managed policy and account state were not inspected. Neither
the local files nor a hosted inventory establish another session's
effective configuration.

Preserve bounded reads, scoped lexical and structural search, local LSP,
caller/runtime tracing, edits, required final checks and Ponytail review.
Explicit GitHub/issue and UI workflows must remain possible without changing
their permissions. No inference, connector calls, credential reads,
index launches or changes to live settings were made.

| Integration, owner | Configured | Initialized | Advertised / deferred | Callable / actually used |
|---|---|---|---|---|
| Host `code_index`, host-managed | D/O enabled; unpinned `code-index-mcp` via `zsh -lc` and `uvx`; `--project-path "$PWD"`, 30 s timeout | Historical handshake in each home, peer reports 1.30.0 (not a package pin) | Deferred namespace in 8/9 first saved snapshots; 14 tool names registered in this session's discovery inventory | Registered here, not dispatch-tested; no named completed item in the sample |
| GitHub, curated plugin / account | D/O enabled; cache `d416fd5a` contains a remote MCP manifest | No attributable handshake found | GitHub namespace in 5/6 D and 0/3 O first snapshots, under Apps; separate plugin origin not established | Authorization and dispatch unknown; no named completed item |
| Codex app tools, bundled / account | D/O enabled; cache 0.1.3, no per-app overrides | Historical `codex_apps` handshake in each home, peer reports 0.1.0 (distinct from plugin cache version) | Nine deferred Apps namespaces per first snapshot; 166 names in this session's discovery inventory | Registration is not authorization; no named completed item |
| Ponytail, external plugin; repo requires review | D/O/Cld enabled; 5.3.3 cached, six skills including review; hook entries for session start, prompt submit and subagent start; no plugin MCP manifest | Codex policy delivery observed, not timed or tied to a specific hook; Cld dispatch unknown | Full rules in developer messages in 9/9 sampled Codex threads and active here. Review is opt-in; no evidence its body loaded at startup | Review installed; no identifiable review invocation in sample; Cld model visibility and use unknown |
| Claude account connectors (including Atlassian) / Tool Search, account and native client | No MCP entry or MCP deny in inspected Cld user/project settings; `ENABLE_TOOL_SEARCH=true` | Unknown; no current sign-in or health check | Model/provider-dependent deferral supported, actual Cld offers unknown. Atlassian registered in this Codex session is not evidence about Cld | Unknown; no eligible Cld trace |
| Disabled integrations, user/profile and hosted owners | D/O stdio entries for shadcn, Playwright, code-review-graph, node_repl and computer-use off; bundled browser/Sites/document-related entries also off | No matching startup event for the five stdio names in inspected logs | Five stdio namespaces absent in first snapshots; Sites and document-control present via Apps in all nine. Other surfaces unknown | Local disabled registrations not exercised; hosted routes and explicit UI capability not tested |

## M1 — Startup and context footprint

The [0.172.0 world-state builder](https://raw.githubusercontent.com/openai/codex/rust-v0.172.0/codex-rs/core/src/session/world_state.rs)
populates `state.tools` from deferred namespaces. That is stronger evidence
than a settings entry, but it is not the full schemas, a captured provider
request, or evidence of retained context. Supplemental client tool
definitions in rollouts are a separate layer; don't add them to the
deferred map.

| Layer and denominator | Observation | What it establishes |
|---|---|---|
| Read-only native MCP logs, D/O, 30-day window | One successful `code_index` handshake per home. D: nine uncached catalog checks across five identified threads (five omitted while pending, four logged catalog use while waiting); O: one unlinked prewarm check omitted while pending. Apps: one handshake per home. Checks are not unique startups. | Initialization occurred; no matched durations or evidence of critical-path delay. A single process-name snapshot found no identifiable `code-index`/`uvx` process; it cannot establish zero processes over a session. |
| First full deferred namespace map, 9 Codex threads; `token-count`, `o200k_base` | Sorted compact UTF-8 JSON: **386–438 tokens**. Offline omission of just `code_index` changes eight maps by **6 tokens** each (under 2%); one has no delta. Omitting all Apps entries changes nine maps by **370–421**. GitHub alone changes five by **27** (~6%); included in the Apps delta. | Whole-map recounts with unchanged framing, not runtime treatments, exact rendered provider instructions or full schemas. No evidence for multiplying any delta by responses. |
| First full Ponytail policy block, 9 Codex threads; same tokenizer | Identical **2,860 bytes / 639 tokens** from the mode marker through the levels table (SHA-256 prefix `93503191224a`). | Exact recorded rules block, excluding any codebase map or surrounding instructions. No equivalent Claude capture or hook CPU/RSS measurement. |
| Completed Codex usage, 9 eligible turns, 113 unique response IDs | **10,731,407 input** including **10,530,816 cached**; **200,591 uncached**; **37,703 output**. | Provider-reported workload totals; no exact integration attribution, comparison or provider saving. No matching Claude usage or discovery join. |

Zero matched startup pairs: a real baseline could launch the index or
health-check connectors. The official [package documentation](https://pypi.org/project/code-index-mcp/)
describes automatic project initialization with `--project-path`; the
installed package version, actual index/watcher activity, freshness and
CPU/I/O/RSS were not independently verified. No synthetic server was used
as a proxy. Codex's network-denied, empty-home schema generation verified
`config/read` layer introspection and a server/thread-scoped status query;
the [tagged protocol guide](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/app-server/README.md)
shows why unscoped/new status discovery is not passive. Installed Claude
`mcp list` help explicitly says it health-checks approved servers. Neither
live status path was called.

## M2 — Use and overlap

Window: 2026-11-01 09:11:10 through 2026-12-01 09:11:10 UTC (end
exclusive). Before looking at calls, select the latest completed root turn
in each of the 15 newest qualifying rollout filenames per Codex home,
pinned to 0.172.0. Classify from user intent locally; exclude 11
research/synthetic, two maintenance and eight unclassified turns. Nine
remain: D has five edit/test and one investigation (all TUI); O has two
edit/test and one specialized (one each desktop, exec and TUI). Current
settings are not proof of historical layers. No qualifying Claude
project transcript was available in the default home. Generic Agent
Feedback scans don't enforce these selection boundaries or cover the Orca
home by default; the audit used bounded read-only native record
projections rather than adding a collector.

No matching named completed integration or Tool Search item, or matching
call/result ID pair, was found in the nine turns. Native item IDs and
response IDs were deduplicated separately; wrapper and child events were
not added. Hidden Code Mode or account dispatch, manual skill reads and
unrecorded activity remain unknown. This is a small availability sample,
not evidence of non-use across ordinary work.

- **Code navigation overlaps, but isn't equivalent.** The cohort used
  `rg` in six turns, Smart Read in two and Neovim in two. C covers scoped
  file/text lookup, bounded lexical leads, syntax via ast-grep and LSP
  symbol identity. Host tools cover file lookup, search, symbol bodies
  and index/watcher management. Matching names do not show equal roots,
  untracked-file visibility, snapshot freshness, alias/overload
  resolution, negative results or failure semantics. Neither backend
  alone establishes runtime wiring; trace registrations and callers.
- **GitHub/Apps and Atlassian are specialized, not redundant with Git.**
  Local Git handles history and diffs, not issue and PR state, comments,
  permissions or other account data. GitHub's namespace appearing under
  Apps does not establish two equivalent callable routes. Sites and
  document controls demonstrate independent hosted exposure, not that
  their disabled local plugins initialize.
- **Ponytail overlaps in advice, not in obligation.** C requires tracing
  and verification; Ponytail also supplies implementation guidance and
  the required review procedure. No equivalent review route or
  removable duplicate execution was demonstrated. Browser/UI tools
  remain useful on request; a disabled entry isn't a second running copy.

## M3 — Opportunity gate

Use the plan's screen: **≥500 local tokens or ≥5%** of a comparable
observed startup catalog/policy footprint; or **≥100 ms and ≥10%**
matched startup/initialization improvement; or removal of recurring
unnecessary resource use against a predeclared budget. No recurring
resource comparison was available. Passing a component screen is not
enough: overhead must be unnecessary and material to the workflow, the
control deterministic, capability and permissions preserved, net benefit
credible and independent evaluation feasible.

| Integration | Verified controls and decision |
|---|---|
| `code_index` | **INCONCLUSIVE.** The [tagged Codex schema](https://raw.githubusercontent.com/openai/codex/rust-v0.172.0/codex-rs/core/config.schema.json) supports per-server enablement, filters, surface omissions and cached-catalog readiness. The [tagged features](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/features/src/lib.rs) include optional stdio startup deferral with a warm catalog; readiness is not proof of skipped work. Six tokens misses the screen; recurring startup/index cost and parity are unmeasured. Reopen with measured service cost and matched freshness, scope and error checks. |
| GitHub | **INCONCLUSIVE.** Native plugin enablement and per-app controls exist. The 27-token projection clears 5% only within the namespace map where present. The plugin toggle hasn't been linked to that namespace, and removing discovery could lose PR/issue workflows. |
| Codex app tools | **INCONCLUSIVE.** `features.apps`, per-app enablement and surface omissions are supported. The namespace map clears the relative screen, but broad removal changes tool choice, may not control hosted registrations and risks specialized capability. Ordinary MCP tools already defer when search is available; omitting the direct surface isn't proof of further savings. Reopen with an owned, scoped lever and matched connector capability and context evidence. |
| Ponytail | **NO-GO.** The rules block clears the absolute screen but changing levels or removing it changes model behavior. [5.3.3 controls](https://github.com/DietrichGebert/ponytail/blob/7801d06/README.md) include a Claude band display toggle; hiding the band isn't proven to remove hooks or prompt cost. No verified selective saving preserves both policy and review. |
| Claude account connectors | **INCONCLUSIVE.** [Claude MCP documentation](https://code.claude.com/docs/en/mcp) describes local connector opt-out and server denial; the installed binary contains the setting names. [Bare-name permission denial](https://code.claude.com/docs/en/permissions) can hide a tool but does not establish skipped connection work. No effective catalog or connector-use baseline; preserve Atlassian access. |
| Claude Tool Search | **NO-GO** for turning it off: the installed client recognizes `ENABLE_TOOL_SEARCH`, and the documented fallback can make schemas eager. Actual Cld discovery cost and settings interactions were not observed, so there is no case for changing the current deferral setting. |
| Disabled integrations | **NO-GO.** No removable local startup or exposure was demonstrated. Keep disabled defaults and explicit UI routes; hosted Apps are a separate control boundary. |

**Expected net benefit:** no adoption-worthy saving established. No candidate
configuration, rollback, monitoring service or M4–M6 evaluation. Reopen only
with the missing evidence above, not on the basis of an unused tool in this
sample. Decision follows the [opportunity gate](OPTIMIZATION-PRINCIPLES.md#optimization-opportunity-gate)
and leaves the [retrieval closeout](RETRIEVAL-RESEARCH.md) intact.
