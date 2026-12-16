const name = "find_implementation";
const fields = { type: "string", minLength: 1, maxLength: 240 };
const valid = value => typeof value === "string" && value.trim() && value.length <= 240 && !/[\x00-\x1f\x7f]/.test(value);
const quote = value => "'" + value.replaceAll("'", "'\\''") + "'";

export function register(on) {
  on("session.start", async ($, e, next) => {
    await $.tool.register({ name, isDeferred: false,
      description: "Find source implementing a behavior when its location is unknown. Returns ranked excerpts.",
      inputSchema: { type: "object", additionalProperties: false, required: ["query"], properties: {
        query: fields, scope: { ...fields, description: "Optional repo-relative file or directory; end a directory with /." },
      } },
    });
    return next(e);
  });
  on("tool.run", { tool: "mcp__smart-read-retrieval__find_implementation" }, async ($, e, next) => {
    const { query, scope, agentId, tool, tool_use_id, requestMeta, ...extra } = e;
    if (!valid(query) || Object.keys(extra).length) return { deny: "Expected a nonempty implementation query and optional scope." };
    const args = ["search", "--lexical", "-k", "5", "--max-tokens", "1024"];
    if (scope !== undefined) {
      if (!valid(scope) || /[*?\[\]\\]/.test(scope) || scope.replace(/\/$/, "").split("/").some(p => !p || p === "." || p === ".."))
        return { deny: "Scope must be a repository-relative file or directory without globs." };
      // A bare Smart Read path matches prefixes, including siblings.
      const [first] = scope;
      args.push("--path=" + (scope.endsWith("/") ? scope + "*" : `[${first}]${scope.slice(first.length)}`));
    }
    const home = await $.env.get("HOME");
    if (!home?.startsWith("/")) return { deny: "Cannot locate the installed Smart Read executable." };
    const input = { command: [home + "/.local/bin/smart-read", ...args, "--", query].map(quote).join(" "),
      description: "Search the current worktree with Smart Read lexical", timeout: 10000 };
    const ran = await $.agent.call({ tool: "Bash", input, agentId }, { signal: next.signal });
    if (next.signal.aborted) return { deny: "Smart Read was interrupted." };
    if (ran.deny) return { deny: ran.deny };
    if (ran.isError || typeof ran.text !== "string") return { deny: "Smart Read failed; check the native Bash diagnostic." };
    return { result: ran.text, context: ran.context };
  }).catch(() => ({ deny: "Smart Read dispatch did not complete." }));
}
