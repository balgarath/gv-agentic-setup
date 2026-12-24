#!/usr/bin/env node
/**
 * push-scan.test.js
 *
 * Tests for hooks/push-scan.js (gitleaks scan at git push: stubbed runner) and
 * hooks/push-scan-hook.js (the same scan through the real hook, with
 * tests/stub-scanner.js in place of the scanner). No real scanner runs.
 * Usage, from the example folder: node --test tests/push-scan.test.js
 */
const test = require("node:test");
const assert = require("node:assert");
const path = require("path");
const { spawnSync } = require("child_process");

const HOOKS = path.join(__dirname, "..", "hooks");
const HOOK = path.join(HOOKS, "push-scan-hook.js");
const STUB = path.join(__dirname, "stub-scanner.js");
const { scan } = require(path.join(HOOKS, "push-scan.js"));
let n = 0;
function ok(name, cond, extra) {
  test(name, () => assert.ok(cond, extra || ""));
}

// ---- 1. push scan, stubbed runner ----
const push = (cmd, cwd) => ({ cwd: cwd || "work/repo", tool_input: { command: cmd } });
const V = { status: 0, stdout: "gitleaks version 8.19.0\n" };
let seen = [];
const clean = (c, a, o) => { seen.push({ a, o }); return a[0] === "version" ? V : { status: 0, stdout: "[]" }; };

let r = scan(push("ls"), clean);
ok("push: non-push never runs gitleaks", !r.deny && !r.warn && seen.length === 0);
r = scan(push("git push origin main"), clean);
ok("push: clean history allows silently", !r.deny && !r.warn, JSON.stringify(r));
const sc = seen.find((s) => s.a[0] === "git");
ok("push: uses `git` subcommand, redact, unpushed range", sc && sc.a.includes("--redact") && sc.a.includes("--log-opts=HEAD --not --remotes") && sc.a.includes("--no-banner"), JSON.stringify(sc && sc.a));
ok("push: scan limited to 20 s", sc && sc.o.timeout === 20000);
ok("push: scans cwd", sc && sc.o.cwd === "work/repo");
seen = [];
scan(push(`git -C "work/other repo" push`, "work/repo"), clean);
ok("push: -C path is the scan dir", seen.some((s) => s.o.cwd === "work/other repo"), JSON.stringify(seen.map((s) => s.o.cwd)));
seen = [];
scan(push("git push"), (c, a) => { seen.push(a); return a[0] === "version" ? { status: 0, stdout: "8.18.4\n" } : { status: 0, stdout: "[]" }; });
ok("push: old gitleaks uses detect", seen.some((a) => a[0] === "detect"), JSON.stringify(seen));
const SECRET = "NOT-A-REAL-SECRET-VALUE";
r = scan(push("git push origin main"), (c, a) => a[0] === "version" ? V : { status: 2, stdout: JSON.stringify([{ File: "a/b.env", RuleID: "generic-api-key", Secret: "REDACTED" }, { File: "c.txt", RuleID: "private-key" }]) });
ok("push: findings deny with count, file, rule", r.deny && r.deny.includes("2 possible") && r.deny.includes("a/b.env (generic-api-key)") && r.deny.includes("c.txt (private-key)"), JSON.stringify(r));
r = scan(push("git push"), (c, a) => a[0] === "version" ? V : { status: 2, stdout: JSON.stringify([{ File: "f", RuleID: "r", Secret: SECRET, Match: SECRET }]) });
ok("push: deny message never holds the secret value", r.deny && !r.deny.includes("NOT-A-REAL"), JSON.stringify(r));
r = scan(push("git push"), () => ({ error: new Error("ENOENT"), status: null }));
ok("push: gitleaks missing fails open with warn", !r.deny && /gitleaks not found/.test(r.warn || ""), JSON.stringify(r));
r = scan(push("git push"), (c, a) => a[0] === "version" ? V : { status: 1, stdout: "" });
ok("push: scan error (exit 1) fails open with warn", !r.deny && /error/.test(r.warn || ""), JSON.stringify(r));
r = scan(push("git push"), (c, a) => a[0] === "version" ? V : { status: null, signal: "SIGTERM", error: new Error("ETIMEDOUT") });
ok("push: timeout fails open with warn", !r.deny && /timed out/.test(r.warn || ""), JSON.stringify(r));
r = scan(push("git push"), (c, a) => a[0] === "version" ? V : { status: 2, stdout: "not json" });
ok("push: unreadable findings fails open", !r.deny && !!r.warn, JSON.stringify(r));
r = scan(push("git push"), () => { throw new Error("boom"); });
ok("push: runner exception fails open", !r.deny && !!r.warn, JSON.stringify(r));
r = scan(null, clean);
ok("push: null input fails open", !r.deny);

// ---- 2. push scan through the real hook ----
function hook(command, env, rawInput) {
  const input = { session_id: "ps" + n++, hook_event_name: "PreToolUse", tool_name: "Bash", tool_input: { command }, cwd: __dirname };
  const args = env && env.STUB_SCAN ? ["--require", STUB, HOOK] : [HOOK];
  const p = spawnSync(process.execPath, args, { input: rawInput || JSON.stringify(input), env: { ...process.env, ...(env || {}) }, encoding: "utf8" });
  let j = {};
  try { j = JSON.parse(p.stdout || "{}").hookSpecificOutput || {}; } catch (x) {}
  return { code: p.status, decision: j.permissionDecision || null, reason: j.permissionDecisionReason || "", ctx: j.additionalContext || "", out: p.stdout };
}
r = hook("git push origin main", { GITLEAKS_BIN: "gitleaks-not-installed-xyz" });
ok("hook: push with gitleaks missing allows with warning", r.code === 0 && !r.decision && /gitleaks not found/.test(r.ctx), JSON.stringify(r));
r = hook("git push", { STUB_SCAN: "clean" });
ok("hook: clean scan allows silently", r.code === 0 && !r.decision && r.out === "", JSON.stringify(r));
r = hook("git push", { STUB_SCAN: "findings" });
ok("hook: findings deny, no value shown", r.code === 0 && r.decision === "deny" && r.reason.includes("cfg.env (generic-api-key)") && !r.out.includes("NOT-A-REAL"), JSON.stringify(r).slice(0, 300));
r = hook("git push", { STUB_SCAN: "timeout" });
ok("hook: timeout allows with warning", r.code === 0 && !r.decision && /timed out/.test(r.ctx), JSON.stringify(r));
r = hook("git status", { STUB_SCAN: "findings" });
ok("hook: non-push command prints nothing", r.code === 0 && r.out === "", JSON.stringify(r));
r = hook("git push", { STUB_SCAN: "findings" }, "garbage");
ok("hook: unreadable input exits 0 and prints nothing", r.code === 0 && r.out === "", JSON.stringify(r));
