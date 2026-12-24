// Tests for hooks/helper-rules.js and hooks/main-session-rules.js.
// Run from the example folder:  node --test tests/hooks.test.js
// Each test copies hooks/ and docs/ into a fresh temp folder and runs the hook
// there, so nothing reads your real home folder or your real settings. The copy
// holds a .git folder and is the hook's working folder, so a hook that walks up
// looking for a git root stops inside the copy and never reaches a real
// repository (a decoy repository around the copy proves it). Every temp folder is removed when its test ends, hook log included.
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

// The copy sits inside a decoy repository that has its own facts and standing
// files. If a hook walked past the copy's .git, the decoy lines would show up.
function freshCopy(t) {
  const outer = tempDir(t, "helper-rules-test-");
  fs.mkdirSync(path.join(outer, ".git"));
  fs.mkdirSync(path.join(outer, ".claude"));
  fs.writeFileSync(path.join(outer, ".claude", "helper-facts.md"), "DECOY FACT LINE\n");
  fs.writeFileSync(path.join(outer, ".claude", "standing-lines.md"), "- DECOY STANDING LINE\n");
  const dir = path.join(outer, "copy");
  fs.mkdirSync(dir);
  fs.cpSync(path.join(SRC, "hooks"), path.join(dir, "hooks"), { recursive: true });
  fs.cpSync(path.join(SRC, "docs"), path.join(dir, "docs"), { recursive: true });
  fs.mkdirSync(path.join(dir, ".git"));
  return dir;
}

// `input` is sent as JSON, or as it is when it is already a string.
function runHook(dir, hook, input) {
  const r = spawnSync(process.execPath, [path.join(dir, "hooks", hook)], {
    input: typeof input === "string" ? input : JSON.stringify(input),
    encoding: "utf8",
    cwd: dir,
  });
  assert.strictEqual(r.status, 0, hook + " must exit 0; stderr: " + r.stderr);
  return r.stdout;
}

// The shipped rules file, cut at its part markers. The tests rely on the markers
// and the {CAP} placeholder only, never on the wording between them.
function shippedParts(cap) {
  const src = fs.readFileSync(path.join(SRC, "docs", "helper-rules.md"), "utf8").replace(/\r\n/g, "\n");
  for (const m of ["<!-- core -->\n", "<!-- leaf-only -->\n", "<!-- /leaf-only -->\n", "<!-- build -->\n", "{CAP}"]) {
    assert.ok(src.includes(m), "docs/helper-rules.md must keep " + JSON.stringify(m));
  }
  const fill = (s) => s.replace(/\{CAP\}/g, cap).trim();
  const leaf = src.split("<!-- leaf-only -->\n")[1].split("<!-- /leaf-only -->\n")[0];
  const build = src.split("<!-- build -->\n")[1];
  const capLine = src.split("\n").find((l) => l.includes("{CAP}"));
  assert.ok(leaf.trim() && build.trim(), "the leaf-only and build parts must not be empty");
  return { leaf: fill(leaf), build: fill(build), capLine: fill(capLine) };
}

// A pretend project folder: a git root (a .git directory is enough) the hook
// can find by walking up from the cwd it is given.
function fakeRepo(t, withFacts, withStanding) {
  const repo = tempDir(t, "fake-repo-");
  fs.mkdirSync(path.join(repo, ".git"));
  fs.mkdirSync(path.join(repo, ".claude"));
  if (withFacts) {
    fs.writeFileSync(path.join(repo, ".claude", "helper-facts.md"),
      "FACT LINE ALPHA: the demo queue lives in queue.json\n");
  }
  if (withStanding) {
    fs.writeFileSync(path.join(repo, ".claude", "standing-lines.md"),
      "- REPO STANDING LINE BETA\n");
  }
  return repo;
}

test("helper-rules: a worker gets core + leaf line + build rules with its cap", (t) => {
  const dir = freshCopy(t);
  const out = runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: dir });
  const payload = JSON.parse(out);
  const text = payload.hookSpecificOutput.additionalContext;
  assert.strictEqual(payload.hookSpecificOutput.hookEventName, "SubagentStart");
  const want = shippedParts("1,200");
  assert.ok(text.includes(want.leaf), "leaf-only line present");
  assert.ok(text.includes(want.build), "build part present");
  assert.ok(text.includes(want.capLine), "{CAP} replaced with the type's cap, 1,200");
  assert.ok(text.indexOf(want.leaf) < text.indexOf(want.build), "parts keep the file's order");
  assert.ok(!text.includes("{CAP}"), "the {CAP} placeholder must be substituted");
  assert.ok(!text.includes("<!--"), "part markers must be stripped");
  assert.ok(!text.includes("## Project facts"), "no facts section without a facts file");
  assert.ok(!text.includes("DECOY"), "the hook must stop at the nearest git root");
});

test("helper-rules: an agent type marked may-spawn gets no leaf line and no build rules", (t) => {
  const dir = freshCopy(t);
  const out = runHook(dir, "helper-rules.js", { agent_type: "planner", cwd: dir });
  const text = JSON.parse(out).hookSpecificOutput.additionalContext;
  const want = shippedParts("3,000");
  assert.ok(!text.includes(want.leaf), "leaf-only line must be cut for a spawner");
  assert.ok(!text.includes(want.build), "build part must be cut for a non-build type");
  assert.ok(text.includes(want.capLine), "{CAP} replaced with the type's cap, 3,000");
  assert.ok(!text.includes("{CAP}") && !text.includes("<!--"));
});

test("helper-rules: an agent type not in the table gets nothing", (t) => {
  const dir = freshCopy(t);
  const out = runHook(dir, "helper-rules.js", { agent_type: "mystery-agent", cwd: dir });
  assert.strictEqual(out, "", "unknown types must print nothing (fail open)");
});

test("helper-rules: bad JSON on stdin fails open (exit 0, prints nothing)", (t) => {
  const dir = freshCopy(t);
  // runHook asserts exit 0: a non-zero exit here would block or disturb every dispatch
  assert.strictEqual(runHook(dir, "helper-rules.js", "{ not json"), "");
  assert.strictEqual(runHook(dir, "helper-rules.js", ""), "", "empty stdin: no type, nothing printed");
});

test("helper-rules: a missing rules file fails open", (t) => {
  const dir = freshCopy(t);
  fs.rmSync(path.join(dir, "docs", "helper-rules.md"));
  assert.strictEqual(runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: dir }), "");
});

test("helper-rules: project helper-facts.md is appended when the cwd is inside a repo", (t) => {
  const dir = freshCopy(t);
  const repo = fakeRepo(t, true, false);
  const deep = path.join(repo, "src", "deep");
  fs.mkdirSync(deep, { recursive: true });
  const out = runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: deep });
  const text = JSON.parse(out).hookSpecificOutput.additionalContext;
  assert.match(text, /## Project facts/);
  assert.match(text, /FACT LINE ALPHA/);
});

test("helper-rules: writes one log line per fire, inside its own folder", (t) => {
  const dir = freshCopy(t);
  runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: dir });
  runHook(dir, "helper-rules.js", { agent_type: "mystery-agent", cwd: dir });
  const log = fs.readFileSync(path.join(dir, "state", "logs", "helper-rules.log"), "utf8");
  const lines = log.trim().split("\n");
  assert.strictEqual(lines.length, 2);
  assert.match(lines[0], /agent_type=worker parts=core\+leaf,build cap=1200 /);
  assert.match(lines[1], /agent_type=mystery-agent parts=none/);
});

test("main-session-rules: prints the main-only rules file", (t) => {
  const dir = freshCopy(t);
  const repo = fakeRepo(t, false, false);
  const out = runHook(dir, "main-session-rules.js", { cwd: repo });
  const rules = fs.readFileSync(path.join(SRC, "docs", "main-session-rules.md"), "utf8");
  assert.ok(rules.trim(), "docs/main-session-rules.md must not be empty");
  assert.strictEqual(out, rules, "the rules file, whole, and nothing else when no standing files exist");
});

test("main-session-rules: appends global and repo standing lines when present", (t) => {
  const dir = freshCopy(t);
  fs.writeFileSync(path.join(dir, "docs", "standing-lines.md"), "- GLOBAL STANDING LINE GAMMA\n");
  const repo = fakeRepo(t, false, true);
  const out = runHook(dir, "main-session-rules.js", { cwd: repo });
  assert.ok(out.startsWith(fs.readFileSync(path.join(SRC, "docs", "main-session-rules.md"), "utf8")));
  assert.match(out, /## Standing/);
  assert.match(out, /GLOBAL STANDING LINE GAMMA/);
  assert.match(out, /This repo \(/);
  assert.match(out, /REPO STANDING LINE BETA/);
});

test("main-session-rules: says what is missing when the rules file is gone", (t) => {
  const dir = freshCopy(t);
  fs.rmSync(path.join(dir, "docs", "main-session-rules.md"));
  const repo = fakeRepo(t, false, false);
  const out = runHook(dir, "main-session-rules.js", { cwd: repo });
  assert.match(out, /MAIN-SESSION RULES MISSING/);
});

test("main-session-rules: bad JSON on stdin still prints the rules, using the working folder", (t) => {
  const dir = freshCopy(t);
  fs.mkdirSync(path.join(dir, ".claude"));
  fs.writeFileSync(path.join(dir, ".claude", "standing-lines.md"), "- WORKING FOLDER LINE DELTA\n");
  const out = runHook(dir, "main-session-rules.js", "{ not json");
  assert.ok(out.startsWith(fs.readFileSync(path.join(SRC, "docs", "main-session-rules.md"), "utf8")));
  assert.match(out, /WORKING FOLDER LINE DELTA/);
  assert.ok(!out.includes("DECOY"), "the hook must stop at the nearest git root");
});

// Keep this test last: it checks what the tests above left behind.
test("no test leaves a temp folder behind", () => {
  assert.ok(made.length >= 10, "the tests above must have created their folders through tempDir");
  const left = made.filter((d) => fs.existsSync(d));
  assert.deepStrictEqual(left, [], "temp folders still on disk");
});
