# Research 8, Phase C1: production Claude first-call baseline

There is no archived Claude benchmark. This baseline instead uses your local
Claude Code sessions, read through the repository Token Profiler's own parser
([claude_baseline.py](scripts/claude_baseline.py)). The data is in
[claude-attribution.json](claude-attribution.json).

Only aggregates are emitted: no prompts, paths or session IDs. Subagent
transcripts are excluded. First-call input is uncached input plus cache
creation plus cache read, as Token Profiler defines it. All values are
`provider`, from the usage recorded in transcripts.

## First call per session

| Population | Sessions | Min | p10 | Median | p90 | Cache read (median) | Cache creation (median) | Responses (median) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All local sessions | 171 | 13,110 | 18,114 | 20,761 | 27,563 | 8,062 | 12,739 | 33 |
| Pinned 2.1.332 (all CLI, Opus) | 20 | 19,852 | 20,109 | 20,805 | 22,604 | 8,057 | 13,853 | 68 |

Entry points: 159 CLI, 7 VS Code (default system prompt), 5 SDK.
Recent CLI versions (2.1.328–2.1.332, Opus) cluster tightly, with first-call
medians between 20.4k and 20.8k. Older versions vary more.

## What the numbers mean

- **Fixed context is under about 19.9k.** Every first call includes your
  first prompt. So the minimum of 19,852 in the pinned group bounds the
  fixed context from above: about 19.9k `provider`.
- **About 8k of it is shared and cached.** The median first call reads
  ~8.1k from cache, even on a new session, and creates the rest.
- **These are not read-only sessions.** They are full engineering sessions.
  Response counts (median 68 at 2.1.332) are not comparable with the Codex
  read-only tasks.

**Kill rule: first-call input is observable, so CL1 continues to C2.**
