import assert from "node:assert/strict";
import { test } from "node:test";
import { register } from "./hooks/register.mjs";

test("validated intent dispatches one fixed, permission-checked backend call", async () => {
  const handlers = {};
  register((event, matcher, handler) => {
    handlers[event] = handler ?? matcher;
    return { catch: fallback => { handlers.fallback = fallback; } };
  });
  const calls = [];
  const signal = new AbortController().signal;
  const $ = {
    env: { get: async () => "/fixture" },
    agent: { call: async (...args) => { calls.push(args); return { text: "numbered evidence" }; } },
  };
  const call = input => handlers["tool.run"]($, { query: "whose 'code'; $(whoami)", ...input }, { signal });
  for (const input of [{ query: "" }, { query: 4 }, { scope: "/outside" }, { scope: "src/../etc" },
                       { scope: "src//*" }, { executable: "other" }, { query: "a".repeat(241) }]) {
    assert.ok((await call(input)).deny);
  }
  assert.equal(calls.length, 0);
  assert.equal((await call({ scope: "src/", agentId: "other-loop" })).result, "numbered evidence");
  assert.deepEqual(calls[0], [{ tool: "Bash", agentId: "other-loop", input: {
    command: "'/fixture/.local/bin/smart-read' 'search' '--lexical' '-k' '5' '--max-tokens' '1024' '--path=src/*' '--' 'whose '\\''code'\\''; $(whoami)'",
    description: "Search the current worktree with Smart Read lexical", timeout: 10000,
  } }, { signal }]);
  await call({ scope: "src/main.py", query: "a".repeat(240) });
  assert.match(calls[1][0].input.command, /--path=\[s\]rc\/main\.py'/);
  $.agent.call = async () => ({ deny: "native policy denied", text: "not model evidence" });
  assert.deepEqual(await call({}), { deny: "native policy denied" });
});
