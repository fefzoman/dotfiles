# Research 8, Phase 2: request capture for L1

## How the requests were captured

No model inference was run and no credentials were used. The data is in
[prefix-inventory.json](prefix-inventory.json), from
[capture.py](scripts/capture.py), [recorder.py](scripts/recorder.py) and
[inventory.py](scripts/inventory.py). Raw bodies stay private in
`research-8/captures/20261130T141724Z/`.

| Setup | Value (`config`) |
|---|---|
| Client | Official `codex-npm-linux-arm64-0.172.0.tgz`, SHA-256 `426f39a5…`, matching GitHub's asset digest |
| Isolation | Docker `--network none` (loopback only); uid 1000, `HOME=/home/benchmark`, `SHELL=/bin/bash` |
| Seccomp | Research 7's pinned profile (`3c7b384b…`), exported from `04059b4:ai/hooks/seccomp-codex-strict.json` |
| Image | Local `playwright/python:v1.49.1-noble` (has `git`); Research 7 used a bookworm image |
| Fixture | Rebuilt from the `73597ac` generator; commit `4ccf11e`, tree `041675f2`, matching the Research 7 manifest |
| Home | Policy `73597ac:ai/__AGENTS.md`; navigation skill in `$HOME/.agents/skills` (assumed; Research 7's location is private) |
| Provider | `model_provider="recorder"`, `wire_api="responses"`, dummy `env_key`, retries 0, `check_for_update_on_startup=false` |
| Baseline argv | Research 7's exact template (manifest hash verified), plus one fixed neutral read-only prompt |
| Recorder | Binds `127.0.0.1`; `capture` replies HTTP 400. Every arm sent exactly one request, with no retries |

Key sources: `config.schema.json` at `rust-v0.172.0` (the provider table,
`check_for_update_on_startup`, `agents.enabled`, `web_search`, `skills.*`),
pinned `codex exec --help` (`--sandbox`, `--enable`/`--disable`) and pinned
`codex features list` (`apps`, `goals`, `omit_skill_descriptions`). One
`complete`-mode baseline also exited 0 with a valid stream, for Phase 4.

## Baseline components (`local-estimate`, tiktoken 0.14.0 `o200k_base`)

The pinned client sends tools as a developer `additional_tools` item and the
base instructions as a developer message, not as top-level fields. The
baseline totals **14,018** tokens. A second full stage (`20261130T141424Z`)
reproduced every component size; only `environment_context` (date and
time) varied, by up to ±2 tokens.

In the table, "removable" means removable with a documented key. "Used"
refers to read-only scope, the `??` use case.

| Component | Tokens | Used read-only? | Removable? |
|---|---:|---|---|
| Base instructions | 5,059 | yes | no; replacing it is a behavior change |
| `exec` tool (shell and code) | 3,515 | yes, except its goals text | goals part (664) via `features.goals=false` |
| `AGENTS.md` (policy and fixture) | 1,035 | yes | no |
| Multi-agent: `collaboration` namespace (1,456, of which `spawn_agent` 907), `multi_agent_role` 530, `multi_agent_mode` 52 | 2,038 | **no** | **yes, `agents.enabled=false`** |
| `skills_instructions` | 527 | no explicit use | yes, `skills.include_instructions=false`, **already set by the installer in production** |
| `wait` tool | 315 | yes, with `exec` | — |
| `request_user_input` and its async variant | 582 | no (non-interactive) | control not verified; not tested |
| `send_message_to_user_async` | 171 | no | control not verified; not tested |
| `environment_context` | 226 | yes | — |
| `collaboration_mode` block | 200 | unclear | `include_collaboration_mode_instructions` exists; not tested |
| Permissions instructions | 149 | yes | — |
| `clock/sleep` tool | 110 | no | `features.sleep_tool` exists; not tested |
| Request parameters and prompt | 78 | yes | — |

## Toggle deltas against baseline (`local-estimate`)

| Arm | Δ tokens | What changed |
|---|---:|---|
| `--sandbox read-only` | −204 | permissions −85, environment −119 (`??` already does this) |
| `agents.enabled=false` | **−2,039** | the multi-agent namespace, role and mode are removed |
| `--disable goals` | −664 | `exec` description −664 |
| `--disable apps` | 0 | nothing app-related was in the baseline request |
| `web_search="disabled"` | +1 (noise) | no web search tool was in the baseline request |
| `skills.include_instructions=false` | −527 | skills block removed |
| `skills.bundled.enabled=false` | −395 | skills block reduced |
| `--enable omit_skill_descriptions` (under development) | −323 | skills block reduced |
| Strict's three toggles | −2,036 | entirely from `agents.enabled=false` |
| All of the above | −3,433 | additive (the sum is −3,434) |
| No MCP | n/a | the baseline had no MCP tools |

## Phase 2 rule

The rule passes Phase 2 when components that are unused in read-only scope
and removable by documented config total ≥ 2,000 `local-estimate` tokens.
**L1 passes the Phase 2 rule.**

- Multi-agent tools alone are 2,039 tokens.
- Goals are another 664, for 2,703 tokens of savings that are new to
  production.
- The skills block (527) counts against the Research 7 baseline, but
  production already removes it.

## Relation to the ~5.2k gap (inference, not measurement)

This capture accounts for about 2.0k of the Phase 1 gap. All of it comes
from multi-agent tools, the only Strict toggle visible under a custom
provider. The other two Strict toggles, apps and web search, had nothing to
remove here.

The bound C arm's provider-measured first response (12,254) is close to the
local Strict-equivalent request (11,982). The Research 7 fixed start
(`fit`, ≈17.2–17.4k) sits about 3.3k above the local baseline (14,018).
That points to the remaining ~3.1k being content that only a
ChatGPT-authenticated request carries: apps or connectors, web search, or
catalog-driven instructions. Strict disabled apps and web search, but the
run-date confound from Phase 1 also remains. Phase 3, on the ChatGPT
backend, is the only way to test this.

## Limitations

- **Custom provider, no auth.** Apps and web search tools did not appear,
  so their toggles read as zero here. The request shape and catalog-driven
  tool mode may also differ from the ChatGPT backend (plan §2.8).
- **Local counts are not provider tokens.** Tool schemas are counted as
  compact JSON. The provider may render them differently.
- **Environment differences from Research 7.** The image is Ubuntu noble,
  not bookworm. Docker is 29.6.2, not 29.1.3. The skill location is
  assumed. Any `config.toml` the private V2 launcher wrote is unknown.
- **One capture per arm per stage.** Across two stages the only variation
  was ±2 tokens in `environment_context`.
- **Behavior is untested.** Removing tools can change agent behavior
  (principles 2 and 11). A passing rule only permits Phase 3.
