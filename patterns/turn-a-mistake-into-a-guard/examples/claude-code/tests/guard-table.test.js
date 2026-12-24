#!/usr/bin/env node
/**
 * guard-table.test.js
 *
 * Pipes PreToolUse stdin JSON into hooks/command-guard.js (which reads the
 * guard table through hooks/guard-table.js) and checks deny / warn / notes.
 * Payloads use String.raw so no backslash goes through a shell.
 * GUARD_TABLE_FILE and CLAUDE_PROJECT_DIR point at temp paths, removed after
 * the run. The table under test is guard-table.json plus the rows of
 * guard-table.sample-rows.json, so the sample deny row is covered too.
 *
 * Usage: node --test   (or: node tests/guard-table.test.js)   Exit 0 when every case passes.
 */

const test = require("node:test");
const assert = require("node:assert");
const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawnSync } = require("child_process");

const HOOKS = path.join(__dirname, "..", "hooks");
const HOOK = path.join(HOOKS, "command-guard.js");
const LIVE_TABLE = path.join(HOOKS, "guard-table.json");
const SAMPLE_TABLE = path.join(HOOKS, "guard-table.sample-rows.json");
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), "guard-table-test-"));
test.after(() => fs.rmSync(TMP, { recursive: true, force: true }));
const NOPROJ = path.join(TMP, "noproj");
fs.mkdirSync(NOPROJ);
const TEST_TABLE = path.join(TMP, "table.json");
fs.writeFileSync(TEST_TABLE, JSON.stringify({ rows: [LIVE_TABLE, SAMPLE_TABLE].flatMap((f) => JSON.parse(fs.readFileSync(f, "utf8")).rows) }));

function run(payload, envExtra) {
  const env = { ...process.env, GUARD_TABLE_FILE: TEST_TABLE, CLAUDE_PROJECT_DIR: NOPROJ, ...(envExtra || {}) };
  const stdin = typeof payload === "string" ? payload : JSON.stringify(payload);
  const r = spawnSync(process.execPath, [HOOK], { input: stdin, env, encoding: "utf8" });
  const out = (r.stdout || "").trim();
  let ctx = null, decision = null, reason = null;
  if (out) {
    try {
      const j = JSON.parse(out).hookSpecificOutput || {};
      ctx = j.additionalContext || null;
      decision = j.permissionDecision || null;
      reason = j.permissionDecisionReason || null;
    } catch (e) {
      ctx = "UNPARSEABLE: " + out;
    }
  }
  return { code: r.status, out, ctx, decision, reason, err: (r.stderr || "").trim() };
}

let n = 0;
const T = "Co-Authored-By";
const p = (command, extra, tool) => ({
  session_id: "gt" + n++,
  hook_event_name: "PreToolUse",
  tool_name: tool || "Bash",
  tool_input: { command, ...(extra || {}) },
});
const ps = (command) => p(command, {}, "PowerShell");

function check(name, r, want) {
  const problems = [];
  if (r.code !== 0) problems.push(`exit ${r.code}`);
  if (want.deny) {
    if (r.decision !== "deny") problems.push(`expected deny, got ${r.decision}`);
    if (typeof want.deny === "string" && !(r.reason || "").startsWith(want.deny)) problems.push(`reason "${(r.reason || "").slice(0, 80)}"`);
    for (const s of want.reasonHas || []) if (!(r.reason || "").includes(s)) problems.push(`reason lacks "${s}"`);
    if (r.ctx) problems.push("deny also carries context");
  } else if (r.decision) problems.push(`unexpected decision ${r.decision}: ${r.reason}`);
  if (want.silent && r.out) problems.push(`expected no output, got: ${r.out.slice(0, 160)}`);
  for (const s of want.has || []) if (!r.ctx || !r.ctx.includes(s)) problems.push(`context lacks "${s}"`);
  for (const s of want.lacks || []) if (r.ctx && r.ctx.includes(s)) problems.push(`context has "${s}"`);
  test(name, () => assert.ok(problems.length === 0, `${problems.join("; ")}${r.err ? " | stderr: " + r.err.slice(0, 200) : ""}`));
}

function writeJson(name, obj) {
  const f = path.join(TMP, name);
  fs.writeFileSync(f, typeof obj === "string" ? obj : JSON.stringify(obj));
  return f;
}

// 1-4 coauthor-trailer
check("1 commit -m trailer denied", run(p(`git commit -m "x" -m "${T}: C <a@b>"`)), { deny: "Guard coauthor-trailer" });
check("2 commit -F - heredoc trailer denied", run(p(`git commit -F - <<'EOF'\nfeat: x\n\n${T}: C <a@b>\nEOF`)), { deny: "Guard coauthor-trailer" });
check("3 trailer in a notes heredoc, clean commit: no deny",
  run(p("cat >> notes.md <<'EOF'\nthe Co-Authored-By trailer is banned\nEOF\ngit commit -m \"docs: x\"")), { silent: true });
check("4 PowerShell commit with trailer denied", run(ps(`git commit -m "feat: x" -m "${T}: C <a@b>"`)), { deny: "Guard coauthor-trailer" });

// 5-8 inline-backslash
check("5 python heredoc non-raw backslash path warns inline-backslash", run(p(String.raw`python - <<'EOF'
p='dir\Users\x'
print(p)
EOF`)), { has: ["Guard inline-backslash:"] });
check("6 raw string is silent", run(p(String.raw`python - <<'EOF'
p=r'dir\x'
print(p)
EOF`)), { silent: true });
check("7 doubled backslash in heredoc warns inline-backslash", run(p(String.raw`python - <<'EOF'
import re
re.compile('\\d+')
EOF`)), { has: ["Guard inline-backslash:"] });
check("8 prose path with no quote is silent", run(p(String.raw`cat > a.md <<'EOF'
see dir\Users\x for the file
EOF`)), { silent: true });

// 9 scope and unless (fixture row)
const t9 = writeJson("t9.json", { rows: [
  { id: "live-deploy", tool: "Bash", in: "outside-heredocs", pattern: "\\bdeploy\\s+--live\\b", unless: "DRY_RUN", action: "warn", rule: "live deploy", evidence: "t" },
] });
check("9a outside-heredocs row warns", run(p(`deploy --live`), { GUARD_TABLE_FILE: t9 }), { has: ["Guard live-deploy:"] });
check("9b unless makes it silent", run(p(`DRY_RUN=1 deploy --live`), { GUARD_TABLE_FILE: t9 }), { silent: true });
check("9c slash-arg-rewrite inside a heredoc body silent", run(p("cat > n.md <<'EOF'\nclaude -p \"/context\" later\nEOF")), { silent: true });
check("9d slash-arg-rewrite silent for PowerShell (row is Bash only)", run(ps(`claude -p "/context"`)), { silent: true });

// 10 powershell-case-names
check("10a $B and $b warn powershell-case-names", run(ps(`$B='job'; $b='hash'`)), { has: ["Guard powershell-case-names:"] });
check("10b $a and $b silent", run(ps(`$a=1; $b=2`)), { silent: true });

// 12 deny wins over warn
check("12 coauthor-trailer + inline-backslash on one call: deny only", run(p(String.raw`python - <<'EOF'
p='dir\Users\x'
EOF
git commit -m "x" -m "${T}: C <a@b>"`)), { deny: "Guard coauthor-trailer" });

// 13 broken table
const missing = { GUARD_TABLE_FILE: path.join(TMP, "nope.json") };
check("13a missing table: note", run(p("ls"), missing), { has: ["guard table unreadable"] });
const bad = { GUARD_TABLE_FILE: writeJson("bad.json", "{not json") };
check("13b malformed table: note", run(p("./x.sh"), bad),
  { has: ["guard table unreadable"] });

// 14 bad regex row
const t14 = writeJson("t14.json", { rows: [
  { id: "bad-regex", tool: "Bash", in: "command", pattern: "([", action: "warn", rule: "bad", evidence: "t" },
  { id: "hello-row", tool: "Bash", in: "command", pattern: "hello", action: "warn", rule: "hello rule", evidence: "t" },
] });
check("14 bad regex skipped with a note, other rows fire", run(p("echo hello"), { GUARD_TABLE_FILE: t14 }),
  { has: ["guard row bad-regex skipped: bad regex", "Guard hello-row: hello rule"] });

// 15 project file with 6 rows incl. a project deny
const proj15 = path.join(TMP, "proj15");
fs.mkdirSync(path.join(proj15, ".claude"), { recursive: true });
const names = ["one", "report-push", "three", "four", "five", "past-cap"];
const prow = (i, extra) => ({ id: "project-" + names[i - 1], tool: "Bash|PowerShell", in: "command", pattern: "zzz" + i, action: "warn", rule: "r" + i, evidence: "t", ...(extra || {}) });
fs.writeFileSync(path.join(proj15, ".claude", "guard-rows.json"), JSON.stringify({ rows: [
  prow(1), prow(2, { pattern: "mytool\\.cli\\b[^\\n;&|]*\\breport\\s+push", unless: "MYTOOL_DATA", action: "deny", rule: "needs MYTOOL_DATA" }),
  prow(3), prow(4), prow(5), prow(6, { pattern: "report" }),
] }));
const r15 = run(p("python -m mytool.cli report push x.pdf"), { CLAUDE_PROJECT_DIR: proj15 });
check("15 project deny fires, note 6 given 5 read", r15, { deny: "Guard project-report-push: needs MYTOOL_DATA", reasonHas: ["6 given, 5 read"] });
check("15b project row with unless is silent", run(p("MYTOOL_DATA=/x python -m mytool.cli report push x.pdf"), { CLAUDE_PROJECT_DIR: proj15 }),
  { has: ["6 given, 5 read"], lacks: ["Guard project-past-cap"] });

// 16 project row with check, or a global id
const proj16 = path.join(TMP, "proj16");
fs.mkdirSync(path.join(proj16, ".claude"), { recursive: true });
fs.writeFileSync(path.join(proj16, ".claude", "guard-rows.json"), JSON.stringify({ rows: [
  { id: "project-case-check", tool: "Bash", check: "psCaseVars", action: "warn", rule: "x", evidence: "t" },
  { id: "coauthor-trailer", tool: "Bash", in: "command", pattern: "nothing", action: "warn", rule: "shadow", evidence: "t" },
] }));
check("16 project check row and coauthor-trailer id skipped; global coauthor-trailer denies",
  run(p(`git commit -m "x" -m "${T}: C <a@b>"`), { CLAUDE_PROJECT_DIR: proj16 }),
  { deny: "Guard coauthor-trailer", reasonHas: ["project-case-check skipped", "coauthor-trailer skipped"] });

// 19 a row with no pattern and no check fails open
const t19 = writeJson("t19.json", { rows: [
  { id: "typo-row", tool: "Bash", action: "deny", rule: "typo row", evidence: "t", chek: "x" },
  { id: "empty-pattern", tool: "Bash", in: "command", pattern: "", action: "deny", rule: "empty", evidence: "t" },
] });
check("19a global rows without pattern/check skipped, no deny", run(p("ls"), { GUARD_TABLE_FILE: t19 }),
  { has: ["guard row typo-row skipped: no pattern or check", "guard row empty-pattern skipped: no pattern or check"] });
const proj19 = path.join(TMP, "proj19");
fs.mkdirSync(path.join(proj19, ".claude"), { recursive: true });
fs.writeFileSync(path.join(proj19, ".claude", "guard-rows.json"), JSON.stringify({ rows: [
  { id: "project-empty-pattern", tool: "Bash", in: "command", pattern: "", action: "deny", rule: "empty", evidence: "t" },
  { id: "project-missing-pattern", tool: "Bash", in: "command", action: "deny", rule: "missing", evidence: "t" },
] }));
check("19b project rows with empty/missing pattern skipped, no deny", run(p("ls"), { CLAUDE_PROJECT_DIR: proj19 }),
  { has: ["guard row project-empty-pattern skipped: no pattern or check", "guard row project-missing-pattern skipped: no pattern or check"] });

// 20 coauthor-trailer must not fire on text that only mentions a commit
check("20a echo naming commit + trailer allowed", run(p(`echo "never git commit with ${T}: x"`)), { silent: true });
check("20b grep pattern allowed", run(p(`grep -rn "git commit.*${T}" docs/`)), { silent: true });
check("20c notes heredoc with a commit line allowed",
  run(p(`cat > notes.md <<'EOF'\nrule: git commit -m "x" -m "${T}: y" is denied\nEOF`)), { silent: true });
check("20d echo with ; inside quotes allowed", run(p(`echo "a; git commit -m '${T}: x'"`)), { silent: true });
check("20e commit-tree not counted", run(p(`git commit-tree HEAD^{tree} -m "${T}: x"`)), { silent: true });
check("20f trailer in a later echo, clean commit allowed", run(p(`git commit -m "docs: x" && echo "${T}"`)), { silent: true });
// and the real cases still deny
check("21a -m \"$(cat <<EOF)\" form denied",
  run(p(`git commit -m "$(cat <<'EOF'\nfeat: x\n\n${T}: C <a@b>\nEOF\n)"`)), { deny: "Guard coauthor-trailer" });
check("21b chained, multi -m denied", run(p(`cd repo && git add . && git commit -m "a" -m "b" -m "${T}: C"`)), { deny: "Guard coauthor-trailer" });
check("21c git -C quoted spaced path denied", run(p(`git -C "../My Dir" commit -m "x" -m "${T}: C"`)), { deny: "Guard coauthor-trailer" });
check("21d git -c quoted value denied", run(p(`git -c user.name="A B" commit -m "x" -m "${T}: C"`)), { deny: "Guard coauthor-trailer" });
check("21e env prefix denied", run(p(`GIT_EDITOR=true git commit -m "x" -m "${T}: C"`)), { deny: "Guard coauthor-trailer" });
check("21f commit -F - heredoc after a notes heredoc denied",
  run(p(`cat > n.md <<'EOF'\nnotes\nEOF\ngit commit -F - <<'EOF'\nfeat: x\n\n${T}: C\nEOF`)), { deny: "Guard coauthor-trailer" });

// 22 slash-arg-rewrite (sample row)
check("22a claude -p /cmd warns slash-arg-rewrite", run(p(`claude -p "/context"`)), { has: ["Guard slash-arg-rewrite:"] });
check("22b with MSYS_NO_PATHCONV silent", run(p(`MSYS_NO_PATHCONV=1 claude -p "/context"`)), { silent: true });
check("22c claude -p with a plain prompt silent", run(p(`claude -p "summarise the diff"`)), { silent: true });

// 17 live table lint
for (const [name, file] of [["17a live table lint", LIVE_TABLE], ["17b sample rows lint", SAMPLE_TABLE]]) {
  const problems = [];
  let rows = [];
  try { rows = JSON.parse(fs.readFileSync(file, "utf8")).rows; } catch (e) { problems.push("unreadable: " + e.message); }
  if (rows.length > 12) problems.push(`${rows.length} rows > 12`);
  const ids = new Set();
  for (const r of rows) {
    if (ids.has(r.id)) problems.push(`dup id ${r.id}`);
    ids.add(r.id);
    if (!["deny", "warn"].includes(r.action)) problems.push(`${r.id} action ${r.action}`);
    if (!r.rule || r.rule.length > 220) problems.push(`${r.id} rule length ${r.rule && r.rule.length}`);
    if (!r.evidence) problems.push(`${r.id} no evidence`);
    if (!r.check === !r.pattern) problems.push(`${r.id} needs exactly one of pattern/check`);
    if (r.pattern) { try { new RegExp(r.pattern, r.flags || ""); } catch (e) { problems.push(`${r.id} bad regex`); } }
  }
  test(`${name} (${rows.length} rows)`, () => assert.ok(problems.length === 0, problems.join("; ")));
}

// 18 garbage
check("18a garbage stdin silent", run("not json"), { silent: true });
check("18b no command silent", run({ session_id: "x", tool_name: "Bash", tool_input: {} }), { silent: true });
check("18c plain command silent", run(p("ls -la")), { silent: true });
