#!/usr/bin/env node
/**
 * long-run-guard.test.js
 *
 * Pipes sample PreToolUse stdin JSON into hooks/long-run-guard.js and checks
 * the output. State goes to a fresh temp folder (LONG_RUN_GUARD_DIR), removed
 * after the run.
 *
 * Usage: node --test   (from the example folder), or node tests/long-run-guard.test.js. Exit 0 when every case passes.
 */

const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawnSync } = require("child_process");
const { test } = require("node:test");

const HOOK = path.join(__dirname, "..", "hooks", "long-run-guard.js");
const DIR = fs.mkdtempSync(path.join(os.tmpdir(), "lrg-test-"));
const env = { ...process.env, LONG_RUN_GUARD_DIR: DIR };

function run(payload) {
  const stdin = typeof payload === "string" ? payload : JSON.stringify(payload);
  const r = spawnSync(process.execPath, [HOOK], { input: stdin, env, encoding: "utf8" });
  const out = (r.stdout || "").trim();
  let ctx = null;
  let decision = null;
  if (out) {
    try {
      const j = JSON.parse(out).hookSpecificOutput || {};
      ctx = j.additionalContext || null;
      decision = j.permissionDecision || null;
    } catch (e) {
      ctx = "UNPARSEABLE: " + out;
    }
  }
  return { code: r.status, out, ctx, decision, err: (r.stderr || "").trim() };
}

const p = (session, command, extra) => ({
  session_id: session,
  hook_event_name: "PreToolUse",
  tool_name: "Bash",
  tool_input: { command, ...extra },
});

let pass = 0;
let fail = 0;
function check(name, r, want) {
  const problems = [];
  if (r.code !== 0) problems.push(`exit ${r.code}`);
  if (r.decision) problems.push(`has permissionDecision ${r.decision}`);
  if (want.silent && r.out) problems.push(`expected no output, got: ${r.out.slice(0, 120)}`);
  for (const s of want.has || []) if (!r.ctx || !r.ctx.includes(s)) problems.push(`context lacks "${s}"`);
  for (const s of want.lacks || []) if (r.ctx && r.ctx.includes(s)) problems.push(`context has "${s}"`);
  const ok = problems.length === 0;
  ok ? pass++ : fail++;
  console.log(`${ok ? "PASS" : "FAIL"} ${name}${ok ? "" : " | " + problems.join("; ")}${r.err ? " | stderr: " + r.err.slice(0, 200) : ""}`);
}

test("long-run guard hook checks", () => {
try {
  check("short command is silent", run(p("s1", "ls -la")), { silent: true });
  check("2-min timeout is silent", run(p("s1", "npm test", { timeout: 120000 })), { silent: true });
  check("first 3-min launch is silent", run(p("s1", "./mid.sh", { timeout: 180000 })), { silent: true });
  check("second 3-min launch: first fire, full text + launch 2", run(p("s1", "./mid.sh", { timeout: 180000 })), {
    has: ["Long-run guard (timeout over 2 min, repeated)", "smallest run that proves it", "This is launch 2 of this exact command."],
  });
  check("later long timeout gets the one-liner", run(p("s1", "./run_all.sh", { timeout: 300000 })), {
    has: ["Long-run guard: launch 1 of this exact command - smallest run that proves the change?"],
    lacks: ["smallest run that proves it", "12 minutes", "RUN PLAN"],
  });
  check("later background gets the one-liner", run(p("s1", "./long_job.sh", { run_in_background: true })), {
    has: ["Long-run guard: launch 1 of this exact command"],
    lacks: ["(background run)", "12 minutes"],
  });
  check("repeat one-liner says launch 2", run(p("s1", "./run_all.sh", { timeout: 600000 })), {
    has: ["Long-run guard: launch 2 of this exact command"],
    lacks: ["RUN PLAN"],
  });
  const third = run(p("s1", "./run_all.sh", { timeout: 600000 }));
  check("third launch: one-liner + unchanged RUN PLAN escalation", third, {
    has: ["Long-run guard: launch 3 of this exact command", "Third or later launch of the same long run", "RUN PLAN (command, expected minutes, why, alternatives rejected)"],
    lacks: ["smallest run that proves it"],
  });
  check("one-liner stays short (<400 chars incl. escalation)", { ...third, ctx: third.ctx && third.ctx.length < 400 ? third.ctx : null }, { has: ["Long-run guard: launch 3"] });
  check("fresh session first fire is the full text", run(p("s3", "./run_all.sh", { timeout: 300000 })), {
    has: ["Long-run guard (timeout 5 min)", "smallest run that proves it", "12 minutes"],
    lacks: ["This is launch"],
  });
  check("background first fire in a fresh session is full", run(p("s4", "./long_job.sh", { run_in_background: true })), {
    has: ["Long-run guard (background run)"],
    lacks: ["This is launch"],
  });
  check("other session starts at launch 1, full text", run(p("s2", "./run_all.sh", { timeout: 600000 })), {
    has: ["Long-run guard (", "12 minutes"],
    lacks: ["This is launch"],
  });
  check("subagent in s1 gets its own full text once", run({ ...p("s1", "./sub.sh", { timeout: 400000 }), agent_id: "ag1" }), {
    has: ["Long-run guard (timeout 7 min)", "smallest run that proves it"],
  });
  check("same subagent's next fire is the one-liner", run({ ...p("s1", "./sub2.sh", { timeout: 400000 }), agent_id: "ag1" }), {
    has: ["Long-run guard: launch 1 of this exact command"],
    lacks: ["smallest run that proves it"],
  });
  check("launch count is per session, shared with subagents", run({ ...p("s1", "./run_all.sh", { timeout: 600000 }), agent_id: "ag1" }), {
    has: ["launch 4 of this exact command", "RUN PLAN"],
  });
  check("PowerShell long timeout fires", run({ ...p("s1", "Start-Sleep 400", { timeout: 450000 }), tool_name: "PowerShell" }), {
    has: ["Long-run guard"],
  });
  check("garbage stdin is silent", run("not json"), { silent: true });
  check("missing tool_input is silent", run({ session_id: "s1", tool_name: "Bash" }), { silent: true });
} finally {
  fs.rmSync(DIR, { recursive: true, force: true });
}

console.log(`SUMMARY long-run-guard: ${pass} pass, ${fail} fail`);
if (fail) throw new Error(`long-run-guard: ${fail} check(s) failed`);
});
