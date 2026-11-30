# Research 8, Phase 1: archive attribution for L1

Phase 1 used public Git sources only. The private archives (`research-7/`,
`2026-11-30/`, `configuration-c-plus/`) are on another computer, and Git
refs `c0a4f64` and `4552a46` are absent from this clone (see
[preflight](preflight.json)). No model inference was run. The data is in
[archive-attribution.json](archive-attribution.json) and comes from
[extract_first_response.py](scripts/extract_first_response.py) and
[diff_launch_inputs.py](scripts/diff_launch_inputs.py).

Labels: `provider` means provider usage as transcribed in a pinned report.
`fit` means arithmetic on provider totals. `local-estimate` means tiktoken
0.14.0 `o200k_base`. `config` means a static source fact.

## First-response input per harness

Only the bound-pair report kept per-response usage. Every other first
response is unavailable here. Research 7 and Launch recorded per-response
projections, but only in the private archives. The frozen M3 runner
(`04059b4`) never recorded them.

`P@271` estimates the fixed start as `mean − (n−1)·g/2`, using the measured
bound-C growth `g = 271`. The plan's `g = 600` values are in the JSON.

| Harness (date) | Task / arm | n | Total input `provider` | First response `provider` | Mean / response `fit` | P@271 `fit` | Prompt tokens `local-estimate` |
|---|---|---:|---:|---:|---:|---:|---:|
| Strict bound (11-29) | structural / C | 3 | 37,584 | **12,254** | 12,528 | 12,257 | 37 |
| Strict M3 (11-29) | range / C | 2 | 24,616 | unavailable | 12,308 | 12,172 | 27 |
| Strict M3 (11-29) | harder structural / C | 3 | 37,535 | unavailable | 12,512 | 12,241 | 37 |
| Launch (11-30) | range / C, sessions 1 and 8 | 2, 2 | 34,961, 34,966 | unavailable | 17,480, 17,483 | 17,345, 17,348 | unavailable |
| Launch (11-30) | identifier / C, sessions 3 and 6 | 3, 2 | 52,998, 35,063 | unavailable | 17,666, 17,532 | 17,395, 17,396 | unavailable |
| Research 7 (11-30) | ordinary / C-H, C-M | 3, 2 | 53,548, 35,085 | unavailable | 17,849, 17,542 | 17,578, 17,407 | 73 |
| Research 7 (11-30) | alias / C-H, C-M | 5, 5 | 91,917, 92,177 | unavailable | 18,383, 18,435 | 17,841, 17,893 | 33 |
| Research 7 (11-30) | wiring / C-H, C-M (edit) | 6, 8 | 116,494, 155,381 | unavailable | 19,416, 19,423 | 18,738, 18,474 | 39 |

The cleanest comparison is Launch C range against Strict M3 C range. It is
the same `worker.py:1–2` base lookup, both took two responses, and both ran
the same client, model and effort. The mean differs by **5,172–5,175 tokens
per response** (`fit`). At equal `n` and equal `g`, that equals the
difference in `P` whatever `g` is. The one provider-measured first response
(12,254) is consistent with its `P@271` (12,257). That match is expected,
because `g` was taken from the same session. The linear model does not
hold for the longer edit sessions (wiring), so they don't bound `P`.

## Launch-input differences

Sources:

- **Strict M3 C** (`04059b4`) and **bound C** (`5ce1d8d`): parsed statically
  from `strict_m3.py`. The two argv lists are identical.
- **Research 7 C**: the README invocation. It hashes to the manifest's
  `argv_template_sha256`, so the reconstruction is exact.
- **Launch C**: unavailable, because its launcher is only in the missing
  archive and ref.

| Input | Strict M3 C = bound C | Research 7 C | Launch C |
|---|---|---|---|
| Client / image | 0.172.0; same Dockerfile blob | 0.172.0; image `f336d01d…` | 0.172.0; image `f336d01d…` |
| Model / effort / service tier | `gpt-6.2-sol` / high / not set | same / high or medium / unset | same / high / unavailable |
| Permissions | `pilot` extends `:workspace`, two denies | identical | unavailable |
| **`--disable apps`** (`features.apps=false`) | yes | no (default `true`) | unavailable |
| **`-c agents.enabled=false`** | yes | no (default `true`) | unavailable |
| **`-c web_search="disabled"`** | yes | no (default not stated in schema) | unavailable |
| `--skip-git-repo-check` | yes | no | unavailable |
| `shell_environment_policy.set.PATH` | no | yes | unavailable |
| MCP servers (C arm) | none | none in argv | unavailable |
| Policy `AGENTS.md` | `64deafa8…`, 5,182 B, 1,000 tok | identical | unavailable |
| Navigation skill `SKILL.md` | `e055560f…`, 4,209 B; front matter 27 tok | identical | unavailable |
| Skill install location | `$HOME/.agents/skills` | unavailable (private V2 launcher) | unavailable |
| Fixture project `AGENTS.md` | one line | identical | unavailable |
| `config.toml` in `CODEX_HOME` | none written | unavailable (private V2 launcher) | unavailable |
| Environment names | proxy variables, `LANG` | `DISABLE_*`, `CLAUDE_CONFIG_DIR`, `XDG_STATE_HOME` | unavailable |

Where each key name comes from (`config`):

- `--disable` = `features.<name>=false`, plus `--skip-git-repo-check` and
  `--strict-config`: pinned `codex exec --help`, 0.172.0.
- `apps` (stable, default `true`): pinned `codex features list`, run with an
  empty disposable `CODEX_HOME` on macOS.
- `agents.enabled` ("Whether multi-agent tools are enabled. Defaults to
  true.") and `web_search` (`disabled|cached|indexed|live`): official
  `codex-rs/core/config.schema.json` at tag `rust-v0.172.0`.

Feature defaults on the Linux benchmark image were not checked.

## Remaining explanations and the kill rule

The Phase 1 kill rule closes L1 only if the gap is fully explained by task
prompt text, or by a client or model difference that config cannot
reproduce. **Neither holds, so L1 survives Phase 1.**

Ruled out:

- **Task prompts.** The known Strict and Research 7 prompts differ by at
  most 46 local tokens. The Launch prompt is private and unmeasured.
  Research 7, whose prompts are known (≤73 tokens), shows the same ~5k gap.
- **Everything else in the comparison.** Client version, Dockerfile, model,
  policy, skill, fixture instructions and permissions match between Strict
  and Research 7.

Ranked remaining explanations:

1. **Strict-only toggles: apps, multi-agent tools, web search.** These are
   model-visible tools and instructions, removable through documented keys.
   This is the only model-relevant config difference found. The size of
   each toggle is unknown until Phase 2.
2. **Run date and provider-side state.** All Strict runs were on 11-29 and
   all Launch and Research 7 runs on 11-30. Catalog-driven base
   instructions or server defaults could have changed in between, and
   config could not reproduce that. This is fully confounded with item 1
   and cannot be separated from archived data. A same-day, same-client
   capture (Phase 2) does separate them.
3. **Unknown Research 7 home state.** The private V2 launcher could have
   written a `config.toml`, a different skill location, or other skills
   and plugins. Not resolvable without the archive. Launch matching
   Research 7 within about 0.5k (`P@271`) suggests a shared harness, but
   that is not proven.
4. **`shell_environment_policy.set.PATH` and environment variables.**
   These are not expected to be model-visible, but that is unverified.
