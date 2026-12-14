// Tests for hooks/report-cap.js.
// Run from the example folder:  node --test tests/report-cap.test.js
// Each test copies hooks/ into a fresh temp folder and runs the hook there, so
// nothing reads your real home folder and the hook's log (state/logs/report-cap.log)
// lands in the copy, not in this folder. Every temp folder is removed when its test ends.
const test = require("node:test");
const assert = require("node:assert");
const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawnSync } = require("child_process");

const SRC = path.join(__dirname, "..");
const made = []; // every temp folder any test created

function tempDir(t, prefix) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), prefix));
  made.push(dir);
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}

function freshCopy(t) {
  const dir = tempDir(t, "report-cap-test-");
  fs.cpSync(path.join(SRC, "hooks"), path.join(dir, "hooks"), { recursive: true });
  return dir;
}

// `input` is sent as JSON, or as it is when it is already a string.
// `env` adds environment variables; AGENT_TYPES_LOCAL_FILE is cleared unless given.
function runHook(dir, input, env) {
  const r = spawnSync(process.execPath, [path.join(dir, "hooks", "report-cap.js")], {
    input: typeof input === "string" ? input : JSON.stringify(input),
    encoding: "utf8",
    cwd: dir,
    env: { ...process.env, AGENT_TYPES_LOCAL_FILE: "", ...(env || {}) },
  });
  assert.strictEqual(r.status, 0, "report-cap.js must exit 0; stderr: " + r.stderr);
  return r.stdout;
}

const handBack = (agentType, message) => ({
  tool_name: "SubagentHandback",
  ...(agentType === undefined ? {} : { agent_type: agentType }),
  agent_id: "id1",
  tool_input: { message },
});

// A report of exactly `len` chars; `head` (if given) is its first line(s).
function report(len, head) {
  const h = head || "";
  assert.ok(h.length <= len, "head longer than the report");
  return h + "x".repeat(len - h.length);
}

const readLog = (dir) => fs.readFileSync(path.join(dir, "state", "logs", "report-cap.log"), "utf8");

function denial(out) {
  const j = JSON.parse(out).hookSpecificOutput;
  assert.strictEqual(j.hookEventName, "PreToolUse");
  assert.strictEqual(j.permissionDecision, "deny");
  return j.permissionDecisionReason;
}

test("report-cap: another tool name passes with no output", (t) => {
  const dir = freshCopy(t);
  const out = runHook(dir, { tool_name: "Read", agent_type: "worker", tool_input: { message: report(5000) } });
  assert.strictEqual(out, "");
});

test("report-cap: a hand-back with no string message passes", (t) => {
  const dir = freshCopy(t);
  assert.strictEqual(runHook(dir, handBack("worker", 12345)), "");
  assert.strictEqual(runHook(dir, { tool_name: "SubagentHandback", agent_type: "worker", tool_input: {} }), "");
  assert.strictEqual(runHook(dir, { tool_name: "SubagentHandback", agent_type: "worker" }), "");
});

test("report-cap: an agent type not in the table passes and logs 'uncapped allow'", (t) => {
  const dir = freshCopy(t);
  const out = runHook(dir, handBack("mystery-agent", report(9000)));
  assert.strictEqual(out, "");
  const log = readLog(dir);
  assert.match(log, /agent_type=mystery-agent /);
  assert.match(log, /len=9000 uncapped allow/);
});

test("report-cap: a missing agent type passes", (t) => {
  const dir = freshCopy(t);
  assert.strictEqual(runHook(dir, handBack(undefined, report(9000))), "");
  assert.match(readLog(dir), /agent_type=- .*uncapped allow/);
});

test("report-cap: worker passes at exactly 1,200 chars and is denied at 1,201", (t) => {
  const dir = freshCopy(t);
  assert.strictEqual(runHook(dir, handBack("worker", report(1200))), "");
  const reason = denial(runHook(dir, handBack("worker", report(1201))));
  assert.match(reason, /Report is 1201 chars, cap is 1200 for worker/);
});

test("report-cap: the deny JSON names the hook event, the decision and the way out", (t) => {
  const dir = freshCopy(t);
  const out = runHook(dir, handBack("worker", report(1201)));
  const j = JSON.parse(out).hookSpecificOutput;
  assert.strictEqual(j.hookEventName, "PreToolUse");
  assert.strictEqual(j.permissionDecision, "deny");
  assert.ok(j.permissionDecisionReason.includes("Report is 1201 chars, cap is 1200 for worker"));
  assert.ok(j.permissionDecisionReason.includes(
    "move detail to the notes file and resend (STATUS line plus at most 6 labelled lines, NOTES: path)"));
});

test("report-cap: reviewer passes at 3,000 chars and is denied at 3,001", (t) => {
  const dir = freshCopy(t);
  assert.strictEqual(runHook(dir, handBack("reviewer", report(3000))), "");
  const reason = denial(runHook(dir, handBack("reviewer", report(3001))));
  assert.match(reason, /Report is 3001 chars, cap is 3000 for reviewer/);
});

test("report-cap: a line starting WRITE-REFUSED: lets a 2,000-char worker report pass and still denies 3,001", (t) => {
  const dir = freshCopy(t);
  const head = "STATUS: DONE - x\nWRITE-REFUSED: notes.md\n";
  assert.strictEqual(runHook(dir, handBack("worker", report(2000, head))), "");
  const reason = denial(runHook(dir, handBack("worker", report(3001, head))));
  assert.match(reason, /Report is 3001 chars, cap is 3000 for worker/);
  assert.match(readLog(dir), /write-refused/);
});

test("report-cap: WRITE-REFUSED: in the middle of a line does not raise the cap", (t) => {
  const dir = freshCopy(t);
  const reason = denial(runHook(dir, handBack("worker", report(2000, "STATUS: DONE - see WRITE-REFUSED: notes.md\n"))));
  assert.match(reason, /Report is 2000 chars, cap is 1200 for worker/);
  assert.doesNotMatch(readLog(dir), /write-refused/);
});

test("report-cap: bad JSON and empty stdin pass (exit 0, no output)", (t) => {
  const dir = freshCopy(t);
  assert.strictEqual(runHook(dir, "{ not json"), "");
  assert.strictEqual(runHook(dir, ""), "");
});

test("report-cap: a type added through a local types file gets its own cap", (t) => {
  const dir = freshCopy(t);
  const file = path.join(tempDir(t, "local-types-"), "agent-types.local.json");
  fs.writeFileSync(file, JSON.stringify({ types: { "house-leaf": [true, false, 500] } }));
  const env = { AGENT_TYPES_LOCAL_FILE: file };
  assert.strictEqual(runHook(dir, handBack("house-leaf", report(500)), env), "");
  const reason = denial(runHook(dir, handBack("house-leaf", report(501)), env));
  assert.match(reason, /Report is 501 chars, cap is 500 for house-leaf/);
});

test("report-cap: the log line of a deny holds len, cap, labels and DENY", (t) => {
  const dir = freshCopy(t);
  runHook(dir, handBack("worker", report(1201, "STATUS: DONE - x\nNOTES: notes.md\n")));
  const lines = readLog(dir).trim().split("\n");
  assert.strictEqual(lines.length, 1);
  assert.match(lines[0], /agent_type=worker agent_id=id1 len=1201 cap=1200 labels=2 DENY$/);
});

// Keep this test last: it checks what the tests above left behind.
test("no test leaves a temp folder behind", () => {
  assert.ok(made.length >= 12, "the tests above must have created their folders through tempDir");
  const left = made.filter((d) => fs.existsSync(d));
  assert.deepStrictEqual(left, [], "temp folders still on disk");
});
