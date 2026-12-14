#!/usr/bin/env node
/**
 * spawn-guard.test.js
 *
 * Pipes sample PreToolUse stdin JSON (matcher "Agent") into
 * hooks/spawn-guard.js and checks allow / deny. ALLOW = no stdout,
 * exit 0. DENY = one JSON line with permissionDecision "deny", exit 0.
 * Also checks the lists in helper-types.js and the agent-types.local.json hook point.
 *
 * Usage: node spawn-guard.test.js     Exit 0 when every case passes.
 */

const { test } = require("node:test");
const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawnSync } = require("child_process");

const HOOK = path.join(__dirname, "..", "hooks", "spawn-guard.js");
const STAMP = "spawned-by-granted-orchestrator";

// Every temp file lives here; the deny log goes here too, so no run writes a log inside the example folder.
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), "spawn-guard-test-"));
const DEFAULT_LOG = path.join(TMP, "default-deny.log");

function run(payload, env) {
  const stdin = typeof payload === "string" ? payload : JSON.stringify(payload);
  const r = spawnSync(process.execPath, [HOOK], { input: stdin, encoding: "utf8", env: { ...process.env, AGENT_TYPES_LOCAL_FILE: "", NESTED_SPAWN_LOG: DEFAULT_LOG, ...(env || {}) } });
  const out = (r.stdout || "").trim();
  let decision = "ALLOW";
  let reason = "";
  if (out) {
    try {
      const j = JSON.parse(out).hookSpecificOutput || {};
      decision = j.permissionDecision === "deny" ? "DENY" : "OTHER";
      reason = j.permissionDecisionReason || "";
    } catch (e) {
      decision = "UNPARSEABLE";
    }
  }
  return { code: r.status, decision, reason, err: (r.stderr || "").trim() };
}

const spawn = (caller, child, prompt) => ({
  hook_event_name: "PreToolUse",
  tool_name: "Agent",
  ...caller,
  tool_input: { subagent_type: child, description: "d", prompt },
});
const MAIN = {};
const PLANNER = { agent_id: "a1", agent_type: "planner" };

test("spawn-guard allow/deny cases", () => {
let pass = 0;
let fail = 0;
function check(name, r, expect, reasonHas) {
  const problems = [];
  if (r.code !== 0) problems.push(`exit ${r.code}`);
  if (r.decision !== expect) problems.push(`expected ${expect}, got ${r.decision}`);
  if (reasonHas && !r.reason.includes(reasonHas)) problems.push(`reason lacks "${reasonHas}"`);
  const ok = problems.length === 0;
  ok ? pass++ : fail++;
  console.log(`${ok ? "PASS" : "FAIL"} ${name}${ok ? "" : " | " + problems.join("; ")}${r.err ? " | stderr: " + r.err.slice(0, 200) : ""}`);
}

check("main thread may dispatch anything", run(spawn(MAIN, "general-purpose", "do it")), "ALLOW");
check("leaf (worker) caller is denied", run(spawn({ agent_id: "w1", agent_type: "worker" }, "worker", `x ${STAMP}`)), "DENY", "leaf agents");
check("leaf (project operator) caller is denied", run(spawn({ agent_id: "o1", agent_type: "operator" }, "worker", `x ${STAMP}`)), "DENY", "leaf agents");
check("built-in leaf (Explore) caller is denied", run(spawn({ agent_id: "e1", agent_type: "Explore" }, "worker", `x ${STAMP}`)), "DENY");
check("planner spawning a stamped leaf is allowed", run(spawn(PLANNER, "worker", `task. ${STAMP}`)), "ALLOW");
check("stamp is case-insensitive", run(spawn(PLANNER, "reviewer", `task. ${STAMP.toUpperCase()}`)), "ALLOW");
check("subagent_type match is case-insensitive", run(spawn(PLANNER, "Worker", `task. ${STAMP}`)), "ALLOW");
check("planner spawning an unstamped leaf is denied", run(spawn(PLANNER, "worker", "task, no marker")), "DENY", STAMP);
check("planner spawning planner is denied", run(spawn(PLANNER, "planner", `task. ${STAMP}`)), "DENY", "never spawned");
check("planner spawning general-purpose is denied", run(spawn(PLANNER, "general-purpose", `task. ${STAMP}`)), "DENY", "never spawned");
check("planner spawning orchestrator is denied", run(spawn(PLANNER, "orchestrator", `task. ${STAMP}`)), "DENY");
check("missing subagent_type is denied", run({ agent_id: "a1", agent_type: "planner", tool_input: { prompt: STAMP } }), "DENY", "(none)");
check("web-fetch is exempt from the stamp", run(spawn(PLANNER, "web-fetch", "url and a question")), "ALLOW");
check("caller with agent_id but no agent_type: stamped leaf allowed", run(spawn({ agent_id: "g1" }, "worker", `x ${STAMP}`)), "ALLOW");
check("caller with agent_id but no agent_type: unstamped denied", run(spawn({ agent_id: "g1" }, "worker", "x")), "DENY", STAMP);
check("malformed JSON fails open", run("not json"), "ALLOW");
check("empty stdin fails open", run(""), "ALLOW");
check("non-object tool_input from a subagent is denied, not a crash", run({ agent_id: "a1", agent_type: "planner", tool_input: "oops" }), "DENY");

check("planner spawning a stamped operator is denied (exclusive tool, leaf list only)", run(spawn(PLANNER, "operator", `task. ${STAMP}`)), "DENY", "never spawned");
check("planner spawning a stamped writer is allowed", run(spawn(PLANNER, "writer", `task. ${STAMP}`)), "ALLOW");

// Local types file (hooks/agent-types.local.json; env AGENT_TYPES_LOCAL_FILE points the test at temp files).
const tmpFile = (name, text) => { const p = path.join(TMP, name); fs.writeFileSync(p, text); return p; };
const absent = { AGENT_TYPES_LOCAL_FILE: path.join(TMP, "absent.local.json") };
const good = { AGENT_TYPES_LOCAL_FILE: tmpFile("good.local.json", JSON.stringify({ types: { "house-leaf": [true, false, 1200] }, allowedChild: ["house-leaf"], leafOnly: ["house-op"], blockMarkers: ["house tool"] })) };
const bad = { AGENT_TYPES_LOCAL_FILE: tmpFile("bad.local.json", "{not json") };
const shape = { AGENT_TYPES_LOCAL_FILE: tmpFile("shape.local.json", JSON.stringify({ allowedChild: ["operator"] })) };
check("absent local file: public defaults, stamped worker allowed", run(spawn(PLANNER, "worker", `task. ${STAMP}`), absent), "ALLOW");
check("local file adds a child type", run(spawn(PLANNER, "house-leaf", `task. ${STAMP}`), good), "ALLOW");
check("local leafOnly type is denied as a caller", run(spawn({ agent_id: "h1", agent_type: "house-op" }, "worker", `x ${STAMP}`), good), "DENY", "leaf agents");
check("local block marker denies", run(spawn(PLANNER, "worker", `use the house tool. ${STAMP}`), good), "DENY", "house tool");
check("unparseable local file: nested spawn denied (fail closed)", run(spawn(PLANNER, "worker", `task. ${STAMP}`), bad), "DENY", "bad.local.json");
check("wrong-shape local file (operator as child): denied", run(spawn(PLANNER, "worker", `task. ${STAMP}`), shape), "DENY", "shape.local.json");
check("invalid local file never blocks the main thread", run(spawn(MAIN, "worker", "x"), bad), "ALLOW");

// Deny log (env NESTED_SPAWN_LOG points each case at its own temp file).
const readLog = (file) => (fs.existsSync(file) ? fs.readFileSync(file, "utf8") : "");
const logCase = (name, payload, wantLines, wantText, lacksText) => {
  const file = path.join(TMP, name + ".log");
  const r = run(payload, { NESTED_SPAWN_LOG: file });
  const lines = readLog(file).split("\n").filter(Boolean);
  const problems = [];
  if (lines.length !== wantLines) problems.push(`expected ${wantLines} log line(s), got ${lines.length}`);
  if (wantText && !(lines[0] || "").includes(wantText)) problems.push(`log line lacks "${wantText}"`);
  if (lacksText && readLog(file).includes(lacksText)) problems.push(`log holds "${lacksText}"`);
  return { code: r.code, decision: problems.length ? "BAD" : r.decision, reason: problems.join("; "), err: r.err };
};
const SECRET = "SECRET-PROMPT-TEXT";
check("a deny appends one log line with agent type and code, and no prompt text", logCase("deny", spawn(PLANNER, "worker", `${SECRET} no marker`), 1, "agent_type=planner code=NO_STAMP", SECRET), "DENY");
check("an allow appends nothing to the log", logCase("allow", spawn(PLANNER, "worker", `task. ${STAMP}`), 0), "ALLOW");

// Constants (imported from helper-types.js, the one home of the lists): consistent with each other.
const lt = require(path.join(__dirname, "..", "hooks", "helper-types.js"));
const allowed = lt.ALLOWED_CHILD_TYPES;
const leaves = lt.LEAF_TYPES;
const missing = allowed.filter((t) => !["Explore", "web-fetch"].includes(t) && !leaves.includes(t));
const forbidden = ["planner", "orchestrator", "general-purpose"].filter((t) => allowed.includes(t) || leaves.includes(t));
const onChild = ["operator"].filter((t) => allowed.includes(t));
const consts = (missing.length ? `allowed child not in LEAF_TYPES: ${missing.join(",")}; ` : "") + (forbidden.length ? `forbidden type listed: ${forbidden.join(",")}; ` : "") + (onChild.length ? `exclusive-tool type on the allow-list: ${onChild.join(",")}` : "");
check("constants consistent (allow-list is leaves; no planner/orchestrator/general-purpose; operator leaf-only)", { code: 0, decision: consts ? "BAD" : "ALLOW", reason: consts, err: "" }, "ALLOW");

fs.rmSync(TMP, { recursive: true, force: true });
console.log(`SUMMARY spawn-guard: ${pass} pass, ${fail} fail`);
if (fail) throw new Error(`${fail} spawn-guard check(s) failed`);
});
