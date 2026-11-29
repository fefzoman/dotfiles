# Strict retrieval M0: blocked at native sandbox startup

The existing Docker image can run Codex 0.172.0, but its unprivileged user
cannot start Codex's native Linux sandbox. Both built-in profiles failed
before executing `/bin/true`. Docker can hide the fixture from the agent
container, but that only establishes one part of the proposed boundary. No
supported combination of that boundary and the required native execution
was demonstrated in this environment. **M0 did not pass; M1 did not start.**

## What ran

Host clients were Codex 0.172.0 and Claude Code 2.1.332. Docker Engine
29.1.3 reported the built-in seccomp profile. The existing benchmark image
(`f336d01d84fa`) reported Codex 0.172.0, ripgrep 13.0.0, ast-grep 0.51.3,
Neovim 0.12.6 and basedpyright 1.40.2. Repository Smart Read declares
0.2.0.dev0. Its lexical and outline interfaces, the structural CLI and
the [local LSP driver](skills/navigation-retrieval/scripts/lsp.lua) remain
candidates for later gates, not validated strict capabilities.

| No-inference probe | Observed result |
|---|---|
| Docker image runs plain `/bin/true` as its default user | Exit 0 |
| Native Codex sandbox in Docker, `:workspace` and `:read-only` | Both exit 1; Bubblewrap cannot create a new namespace |
| Docker `unshare --user --map-root-user /bin/true` | Exit 1, `Operation not permitted`; independently reproduces the denied namespace operation, not its exact cause |
| Host Codex `:read-only`, cat a synthetic canary outside its working directory | Exit 0, exact canary returned; read-only is not source isolation |
| Docker `cat /canary/fixture.txt`, with and without a read-only mount containing the synthetic canary | Mount present: exit 0 and exact canary. Mount absent: exit 1, no bytes, `No such file or directory`. Neither run had network access. |
| Docker Codex `app-server --strict-config --print-startup-config` | Exits 0 with shell, unified exec, Code Mode, apps, agents and web search disabled and a required stdio MCP server limited to two named tools. This only checks parsing; it does not dispatch a tool or prove required-server failure behavior. |

Reproduce the blocker without credentials, pulls, or a model session:

```sh
docker run --rm --pull never --network none codex-retrieval-benchmark:0.172.0 /bin/true
docker run --rm --pull never --network none codex-retrieval-benchmark:0.172.0 codex sandbox -P :workspace -C /home/benchmark -- /bin/true
docker run --rm --pull never --network none codex-retrieval-benchmark:0.172.0 codex sandbox -P :read-only -C /home/benchmark -- /bin/true
docker run --rm --pull never --network none codex-retrieval-benchmark:0.172.0 unshare --user --map-root-user /bin/true
```

The [pinned Linux runner](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/linux-sandbox/src/linux_run_main.rs#L320-L338)
does not fall back from Bubblewrap on failure, and
[rejects legacy Landlock for filesystem-restricted policies](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/linux-sandbox/src/linux_run_main.rs#L465-L471).
The [benchmark runbook](TOOLCHAIN.md#containerized-codex-abc-pilot) and
its `codex_chatgpt` preflight require the native sandbox. The historical
Docker syscall-filter exception was separately authorized; it is neither
part of the default image invocation nor evidence for this run. No
privileges, sandbox settings, or approval settings were relaxed.

## Where the boundary would have to be

Do not put the fixture in a readable agent workspace. Shells, interpreters,
Git history and subprocesses can read mounted bytes without invoking the
chosen search tool. Native file tools, startup instruction discovery, skills
and LSP can read them without a shell. Code execution tools, subagents, web
tools and other MCP servers can introduce alternate readers. A clean launch
would have to omit copies in the image, mounts, caches and logs, avoid
repository remotes and alternate network routes, and expose no Docker,
host-control or backend administration sockets or inherited handles. The
agent must not be able to change the effective configuration, contract,
backend, fixture or receipts. Assume the launcher, container runtime,
backend and host administrator are trusted.

| Candidate | Boundary and overhead |
|---|---|
| Native tool restrictions, permission profiles or hooks alone | Useful to narrow exposure, but not a typed source boundary. The historical guard missed the 30 ms p95 budget and safe rewriting was not established. |
| Native stdio MCP with a server in the agent container | One child startup plus messages and backend cost, but mounting source for a same-identity server leaves it available to other readers. A stdio relay alone does not move the source boundary. |
| Separate backend with a typed MCP endpoint | Keep the immutable fixture and private receipts outside the agent container. The pinned client supports [stdio and streamable HTTP](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/rmcp-client/src/rmcp_client.rs#L519-L610). Prefer native HTTP to a relay if the endpoint can be isolated: one connection/handshake and a local request per operation, not a hook process per call. The endpoint must enforce the same contract even if invoked directly. A stdio relay over a dedicated socket is an alternative only if it exposes no other host/backend capability. Neither transport was timed or tested across the boundary. |

The [pinned configuration schema](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/core/config.schema.json)
provides tool filtering, required MCP startup and timeouts. These do not make
client output authoritative. A trusted launcher must select the contract
and bind the endpoint to a single session and immutable revision. For M1,
the only proposed routes are `find_text` to `rg` and `read_range` to the
bounded reader. The backend, not the model, must validate target and status
and write the private receipt. The external launcher must reject completion
without the matching successful receipt, even if the answer looks correct
or the CLI exits zero. Answer correctness remains a separate check. No
ledger, router or alternative workflow engine was introduced at M0.

Claude Code was assessed separately. The installed help exposes
`--tools`, `--disallowedTools` and `--strict-mcp-config`. Anthropic
documents separate [permissions for tool types](https://code.claude.com/docs/en/permissions)
and [Bash sandboxing](https://code.claude.com/docs/en/sandboxing). The repository's
historical native smoke drove specific Bash and Read calls and observed a
malformed guard policy fail open; it does not establish strict enforcement.
No Claude session ran for M0, and no Claude boundary or optimization is claimed.

## Evidence retained and next gate

The [benchmark harness](hooks/benchmark.py) already owns the synthetic
fixtures, seeded trials, version and authentication checks and native usage
accounting. Its [oracle](hooks/benchmark_oracle.py) and
[trace diagnostics](agent-feedback/src/agent_feedback/exec_trace.py) remain
independent correctness and reporting inputs, not enforcement. The existing
[research closeout](RETRIEVAL-RESEARCH.md) and private archive are unchanged.
Historical C versus A saved 4.19% total input and 17.22% tool calls; there is
no strict-profile measurement. The targets remain at least 20% and 15%,
respectively, with 100% supported contract compliance and no successful
bypasses or observed correctness or verification regressions.

Resume M0 only in an authorized Docker environment where the unprivileged
native sandbox preflight succeeds without weakening the boundary. The
mount probe is not a bypass suite: native file, tool and subprocess
dispatch, network and handle isolation, endpoint validation, private
receipts and completion rejection remain unverified. No live session,
credential access, API request for inference, or profile deployment occurred.
