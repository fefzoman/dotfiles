# Strict retrieval M0: scoped Docker feasibility

**M0 PASS for the pinned, credential-free synthetic scope.** A
container-scoped seccomp delta lets standard Codex run both
native sandbox profiles. A separate container holds the only copy of the
synthetic Git fixture. Codex reached one formally authorized line through
native streamable HTTP MCP, and the trusted test runner rejected completion
without the matching private receipt.

This report records the M0 gate. See the [research closeout](RETRIEVAL-RESEARCH.md)
for the later milestones and deployment decision.

## What blocked the native sandbox

The tested runtime was Docker Desktop 4.56.0, Engine 29.1.3
(`fbf3ed2`, built-in seccomp), containerd 2.2.1, runc 1.3.4 with libseccomp
2.5.4, and ARM64 Linux `6.12.54-linuxkit`. The existing benchmark image
`f336d01d84fa` ran as UID/GID 1000, with seccomp active, no effective
capabilities, and no `CAP_SYS_ADMIN` in the outer bounding set. It has
Codex 0.172.0 and uses Codex's bundled Bubblewrap. The namespace quota
reported 15,653; the kernel's `unprivileged_userns_clone` and AppArmor
user-namespace sysctl files were absent in this container.

Plain Docker execution worked under the default profile. Both Codex
profiles and standalone `unshare --user --map-root-user` failed. An
unprivileged parent tracing its own child observed
`clone(0x78020011, NULL, NULL, NULL, NULL) = -EPERM` under both the built-in
filter and an explicit copy of the pinned default. Permitting **only** that
flag word changed the result to a child PID and exposed the next
`mount` denial. Then each addition advanced the probe past a specific
failure. That isolates the initial namespace failure to the outer
seccomp filter, rather than a general kernel ban on unprivileged user
namespaces.

There was one additional, non-seccomp denial. On the fresh
`mount("proc", …, "proc", 0xe, NULL)` preflight, an exact diagnostic
`ERRNO(123)` rule returned 123, proving the match, but changing the rule to
`ALLOW` still returned `EPERM`. The precise kernel/LSM reason was not
established. The [pinned Codex runner](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/linux-sandbox/src/linux_run_main.rs#L474)
automatically retries without mounting a fresh procfs; the probe then passes
using the existing container procfs. The candidate does **not** allow the
fresh proc mount. This is a native fallback, not a switch that disables the
sandbox. Codex does not [fall back to legacy Landlock](https://github.com/openai/codex/blob/rust-v0.172.0/codex-rs/linux-sandbox/src/linux_run_main.rs#L335-L338)
after a Bubblewrap failure.

## Exact seccomp change

The [Moby daemon at docker-v29.1.3](https://github.com/moby/moby/blob/docker-v29.1.3/daemon/seccomp_linux.go)
loads its built-in policy from the vendored `moby/profiles/seccomp` v0.1.0
[Go implementation](https://github.com/moby/moby/blob/docker-v29.1.3/vendor/github.com/moby/profiles/seccomp/default_linux.go).
The [upstream generated JSON](https://github.com/moby/moby/blob/docker-v29.1.3/vendor/github.com/moby/profiles/seccomp/default.json)
is kept byte-for-byte in [the reference profile](hooks/vendor/moby-seccomp-29.1.3/default.json)
with its [license](hooks/vendor/moby-seccomp-29.1.3/LICENSE). SHA-256:
`01536f1d1df938ae611eba20d6349e0de7a99b6ecdee1549427a0b01b8301e28`.

The [candidate](hooks/seccomp-codex-strict.json) appends exactly the 14
rules in the [JSON Patch](hooks/seccomp-codex-strict.patch.json); nothing
is removed or replaced. The original default `ERRNO(EPERM)`, the original
conditional capability rules, `clone3 → ENOSYS` without `CAP_SYS_ADMIN`,
and the ordinary and s390-specific `clone` rules remain intact. Each
addition is enabled only for an ARM64 daemon without `CAP_SYS_ADMIN` in
the container bounding set. The existing architecture map, including
ARM compatibility on ARM64, is unchanged; compat binaries were not
exercised. On the observed ABI, the `clone` flag word is argument 0.
The existing ordinary allow requires **zero** namespace bits, so it
does not overlap the appended exact match. The original broad
namespace/mount allowances are capability-conditional and do not load for
this user. Neither `setns` nor the modern mount APIs were changed.

| Syscall and predicate | Failure when omitted |
|---|---|
| `clone` flags `0x78020011` (user, mount, IPC, PID, network; SIGCHLD) | Cannot create sandbox namespaces |
| `mount` flags `0x8c000`, null source, type and data | Cannot make root recursively slave |
| `mount` flags `0x6`, non-null source and type; both data forms observed | Cannot mount the staging tmpfs; without non-null data, cannot mount the dev tmpfs |
| `mount` flags `0xc0edd000`, non-null source, null type and data | Cannot set up newroot bind |
| `pivot_root`, both path pointers non-null | Cannot switch to the new root |
| `mount` flags `0xd000`, non-null source, null type and data | Cannot recursively bind into the sandbox |
| `mount` flags `0xa`, non-null source, type and data | Cannot mount devpts |
| `mount` flags `0x209027`, non-null source, null type and data | Cannot remount the root bind with read-only flags |
| `mount` flags `0x20902f`, same pointer conditions | Cannot remount inherited procfs with its required flags |
| `mount` flags `0x9027`, same pointer conditions | Cannot remount the masked proc entries |
| `mount` flags `0x209026`, same pointer conditions | Cannot remount the writable scratch bind |
| `mount` flags `0x4c000`, same pointer conditions | Cannot make oldroot recursively private |
| `umount2`, non-null path pointer, flags `0x2` | Cannot detach oldroot |
| `unshare`, flags exactly `0x10000000` (`CLONE_NEWUSER`) | Cannot finish Bubblewrap's user-namespace setup |

Each single-rule omission failed on the pinned workspace preflight.
Seccomp compares syscall numbers and scalar arguments, not the path or
filesystem strings at those pointers. These are therefore flag- and
shape-limited allowances, not rules that bind operations to Bubblewrap or
specific paths. The nested user namespace has its own kernel-granted
privileges; no Docker capability was added. The profile does not protect
repository source and is not suitable as a general Docker default.

## Reproduce the native and isolation checks

Run the [standalone M0 regression](hooks/strict_m0_smoke.py) from the
repository root. It uses the existing image, never pulls, and starts no
model turn. No host filesystem, Docker socket, credentials, or repo
mounts are used. A container-only tmpfs hides the image's baked
benchmark checkout. Disposable containers and the profile are not used
by the normal installer or historical benchmark.

```sh
python3 -B ai/hooks/strict_m0_smoke.py
diff -u ai/hooks/vendor/moby-seccomp-29.1.3/default.json ai/hooks/seccomp-codex-strict.json
```

For a manual compatibility check, from the repo root:

```sh
docker run --rm --pull never --network none --tmpfs /opt/benchmark:ro,nosuid,nodev,noexec -w /home/benchmark \
  --security-opt "seccomp=$PWD/ai/hooks/seccomp-codex-strict.json" \
  codex-retrieval-benchmark:0.172.0 codex sandbox -P :workspace -C /home/benchmark -- /bin/true
```

The regression does more than start `true`:

| Probe | Observed result |
|---|---|
| Default and scoped filter | Plain execution passed under both. Namespace creation and both native profiles failed under default and passed under the candidate; unrelated UTS unshare still failed even inside a nested user namespace. |
| Native read-only and workspace-write | Both read a synthetic workspace file. Only workspace-write could change it. Both denied writes to a writable-by-UID file outside workspace scope. Both propagated exit 37 and terminated the test child under process-group cancellation. |
| Filesystem and process boundaries | Native file RPC reads/writes of backend source and contract failed; native sandboxed shell, rg, Python and Git returned no fixture data. The Python subprocess had no inherited descriptors beyond stdio. A separate unsandboxed client-side probe also had neither the fixture path nor access through `/proc/1/root`. |
| Network boundary | Backend runs with Docker network `none`; the client joins only that network namespace, not its PID or mount namespaces. Only loopback was up and no IPv4 route existed. Raw HTTP source and MCP resource reads, unauthorized operations, and configuration, contract and receipt writes were denied. |
| Native transport and routing | Stock `codex app-server` initialized a required streamable HTTP connection. `mcpServer/tool/call` returned exactly the authorized line. Native inventory exposed one tool and no resources. Unlisted operation, wrong line, absolute path, boolean line and arbitrary flags produced no evidence or receipt. Shell, unified exec, Code Mode, apps, agents and web search were disabled for the thread; trusted control RPCs exercised native file and command paths without inference. |
| Failure and completion | With the required endpoint unreachable, native `thread/start` failed before any turn with `required MCP servers failed to initialize`. The external gate rejected the correct-looking answer before a receipt, after all unauthorized probes, and after failed startup. It accepted only the expected answer with the matching backend receipt. |

The fixture contains a random second line generated only inside the
backend. The backend checks the exact argument keys and types and the
source revision before providing line 1. It sends a success receipt only
on its private Docker stdout after writing the result; the launcher
checks operation, target and revision independently. No receipt or
configuration endpoint exists. The app-server control connection is
trusted launcher stdio, not an agent-visible listener. Raw access to the
typed endpoint itself is not the trust boundary; the backend validates
the same contract even for direct calls.

## What this does not establish

The tested boundary trusts the launcher, kernel/container runtime, backend
code and host administrator. Using the inherited container procfs can expose
agent-container process information; it did not expose the separately
containerized backend. The isolated network contains only one trusted
backend and no subscription egress. No model-visible dispatch, live auth,
concurrent sessions, backend impersonation with valid receipts, general
retrieval routing, or editing and verification workflow was exercised.
A finite set of probes is not proof of universal isolation. The minimal
endpoint and run harness are fixtures, not reusable application services.

Neither seccomp nor the native sandbox was disabled, no Docker capabilities
were added, and no active host profiles or daemon settings changed.
Claude Code 2.1.332 was previously
assessed separately through installed help and the historical hook smoke;
it has no strict boundary result. Existing [benchmark infrastructure](hooks/benchmark.py)
and [A–F evidence](RETRIEVAL-RESEARCH.md) were left intact. The original
20% total-input and 15% tool-call reduction targets, full contract
coverage and zero observed bypass/correctness/verification regressions
remain separate downstream gates, not M0 results.
