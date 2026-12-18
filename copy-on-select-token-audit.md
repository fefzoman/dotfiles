# Copy-on-select fix: work trace and token audit

December 18, 2026 · Fix commit `7ec4945`

[JSON companion](copy-on-select-token-audit.json): sanitized per-call token trace.

## Work trace

| Time (UTC, approximate) | What I did | What it established |
|---|---|---|
| 06:02:13–06:02:40 | Searched the repo and Git history for mouse-copy bindings. Compared the tracked config to the installed config and queried the live tmux server. Checked the installed agent versions and active profile. | The running tmux server already had the drag-release copy bindings removed in both copy modes. Alacritty’s explicit copy shortcut was still bound. That made the agents’ own mouse handling the next place to look. |
| 06:02:42–06:03:20 | Searched for agent-specific settings and checked the [Codex 0.178.0 schema](https://raw.githubusercontent.com/openai/codex/rust-v0.178.0/codex-rs/core/config.schema.json) and the [Claude settings reference](https://code.claude.com/docs/en/settings-reference#copyonselect). Read the installer, config writer, smoke checks, and fixtures. | Codex needed `[tui] copy_on_select = "never"`. Claude needed `"copyOnSelect": false` in `~/.claude.json`, not `settings.json`. Neither fix needed to turn off mouse tracking. The current Codex profile was not the default installer-managed profile. |
| 06:03–06:05 | Wired both settings into the existing installer and smoke checks. Reused the atomic writer for Claude’s global config. Added assertions for overriding an enabled setting, preserving unrelated values, and leaving only one backup across repeated runs. Documented the manual path for existing profiles. | The fix lived at the agent layer; no tmux or Alacritty edit was needed. |
| By 06:05:37 | Reviewed the diff and ran the checks. With Claude closed, applied and verified only its local `copyOnSelect` setting. Left the running Codex sessions and their profiles untouched. Committed the repo changes. | 98 tests passed, including a disposable install and strict smoke check. Both shell syntax checks and `git diff --check` passed. No interactive mouse gesture was tested. |
| 06:07:22–06:07:37 | Investigated the 107K token reading. Ran the full session profiler, then queried a small set of JSON fields. | The closest match was cumulative **fresh input**, not context-window occupancy. The full profiler output also became part of the conversation context. |

## Token checkpoints

These are cumulative provider counters from the local `token-profiler`, not estimates from file size. Fresh input is total input minus cached input. Reasoning is included in output, not added to it.

| Model call | UTC | Total input | Cached input | Fresh input | Output |
|---:|---|---:|---:|---:|---:|
| 2 | 06:02:17 | 20,357 | 0 | 20,357 | 339 |
| 10 | 06:02:58 | 251,663 | 195,072 | 56,591 | 1,699 |
| 20 | 06:04:02 | 874,156 | 798,208 | 75,948 | 4,950 |
| 30 | 06:04:56 | 1,640,186 | 1,547,776 | 92,410 | 6,879 |
| 40, near the end of the fix | 06:05:37 | 2,540,798 | 2,441,984 | 98,814 | 7,860 |
| 44, during the token follow-up | 06:07:37 | 2,917,879 | 2,811,648 | **106,231** | 8,659 |

By call 10, over half of the fresh input measured at call 44 had already been recorded. At call 44, cache reuse was **96.4%** and the latest request held **98,816 of 475,000** context tokens. I did not verify which counter the UI labeled “107K.”

The profiler’s estimates, from its first report at call 43, point to about **46.3K tokens of command output** and **30.0K of web output** in the visible history. These are payload estimates, not separate charges or an exact allocation of the 102,007 fresh tokens at that checkpoint. The first two requests were entirely uncached and used 20,357 input tokens together. The profiler labels the second miss unexplained; the log does not show that I could have prevented it.

### Largest tool results before the token follow-up

| UTC | Estimated tokens | Result | What I should have done |
|---|---:|---|---|
| 06:02:24 | 5,280 | Repo README, terminal installer sections, live settings, and a broad process probe | Query live tmux bindings and targeted process names first. Read only the installer sections that own the setting once the responsible layer is known. |
| 06:02:38 | 4,365 | Agent help and more terminal diagnostics | Check installed versions and search the actual help for `copy`, `mouse`, or `tui`; don’t return full help that doesn’t answer the question. |
| 06:02:42 | 5,980 | Broad search across Codex, Claude, and Alacritty | Once tmux was ruled out, search the two agents specifically. The Alacritty tangent wasn’t needed to locate those settings. |
| 06:02:50 | 5,966 | Broad Claude search alongside the useful Codex schema match | Keep the exact-version schema lookup. Narrow the Claude lookup to the settings reference instead of troubleshooting pages and search previews. |
| 06:02:55 | 6,660 | Config helper, installer function, docs, and symbol search in one large batch | Keep the policy and relevant functions. Skip unrelated config helpers and return smaller excerpts after choosing the change point. |
| 06:03:07 | 5,894 | Exact Claude setting buried among issues and mirrors | The first-pass evidence already gave the setting name. Open its official reference section directly to confirm the global config scope. |
| 06:03:13 | 5,733 | Config wiring, broad fixture slices, docs, and live profile checks | Read the caller and the specific preservation and full-install fixtures. Don’t repeat surrounding context already in the session. |
| 06:05:00 | 4,056 | Codex source lookup for manual copying | I didn’t use the result to change the patch or give a verified shortcut. Stop after confirming the setting unless testing the actual copy gesture. |

Those eight results account for an estimated **43,934 tokens of visible payload**. As a planning example, returning 1–2K tokens of evidence per result instead would put that portion at 8–16K. The 28–36K difference is a payload budget, not measured savings or a billing estimate.

## What I would change next time

1. **Identify the owner before reading the installer.** Check the active tmux bindings and installed agent versions, then go straight to the two agent settings. The live tmux check was useful; reading every terminal setup path alongside it was not.
2. **Bound the response, not just the search.** I allowed 4–6K-token results for questions that needed one setting name, one config location, or one function. Return the matching lines first. Expand only when the excerpt leaves a material gap.
3. **Keep the final checks, drop the overlapping runs.** I ran discovery, an AI-only suite, and then a final combined suite. The final 98-test run, both shell syntax checks, and the final diff review are worth keeping. A shorter run while developing is useful only if it answers a distinct question. Also, `bash -n` checks syntax but doesn’t exercise the installer; the disposable install does.
4. **Project profiler fields on the first call.** Using the local CLI was right; printing its full report before requesting the few needed fields was not. For a “where did the tokens go?” question, start with `usage`, `context`, and a short list of tool outliers. In this session, fresh input rose by 7,417 between calls 40 and 44, which includes the follow-up and cannot be attributed solely to the profiler output.

The essentials were verifying the settings against the installed versions, preserving existing profile data, and checking the final install. The excess came largely from broad discovery, oversized tool replies, and overlapping verification—not from the patch itself. No alternate run was made to measure savings, and this audit excludes its own later token usage.
