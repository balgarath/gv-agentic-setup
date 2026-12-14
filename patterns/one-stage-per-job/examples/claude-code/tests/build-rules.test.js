const test = require("node:test");
const assert = require("node:assert");
const path = require("path");
const os = require("os");
const { spawnSync } = require("child_process");

const HOOK = path.join(__dirname, "..", "hooks", "build-rules.js");

function run(stdin, extraEnv) {
  const r = spawnSync(process.execPath, [HOOK], {
    input: stdin,
    env: { ...process.env, ...(extraEnv || {}) },
    encoding: "utf8",
  });
  return { code: r.status, out: (r.stdout || "").trim() };
}

test("listed type gets the build rules", () => {
  const r = run(JSON.stringify({ agent_type: "worker" }));
  assert.strictEqual(r.code, 0);
  const j = JSON.parse(r.out).hookSpecificOutput;
  assert.strictEqual(j.hookEventName, "SubagentStart");
  assert.ok(j.additionalContext.includes("Stage budget: one stage per dispatch"));
  assert.ok(j.additionalContext.includes("RUN PLAN (command, minutes, why, alternatives rejected)"));
  assert.ok(j.additionalContext.includes("Edit, don't rewrite"));
});

test("unlisted type gets nothing", () => {
  const r = run(JSON.stringify({ agent_type: "reviewer" }));
  assert.strictEqual(r.code, 0);
  assert.strictEqual(r.out, "");
});

test("bad JSON gets nothing", () => {
  const r = run("not json");
  assert.strictEqual(r.code, 0);
  assert.strictEqual(r.out, "");
});

test("missing rules file gets nothing", () => {
  const missing = path.join(os.tmpdir(), "build-rules-no-such-file.md");
  const r = run(JSON.stringify({ agent_type: "worker" }), { BUILD_RULES_FILE: missing });
  assert.strictEqual(r.code, 0);
  assert.strictEqual(r.out, "");
});

test("no agent_type gets nothing", () => {
  const r = run(JSON.stringify({ session_id: "s1" }));
  assert.strictEqual(r.code, 0);
  assert.strictEqual(r.out, "");
});
