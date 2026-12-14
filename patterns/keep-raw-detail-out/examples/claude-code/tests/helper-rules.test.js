// Tests for hooks/helper-rules.js.
// Run from the example folder:  node --test tests/helper-rules.test.js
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

// The copy sits inside a decoy repository that has its own facts file.
// If a hook walked past the copy's .git, the decoy line would show up.
function freshCopy(t) {
  const outer = tempDir(t, "helper-rules-test-");
  fs.mkdirSync(path.join(outer, ".git"));
  fs.mkdirSync(path.join(outer, ".claude"));
  fs.writeFileSync(path.join(outer, ".claude", "helper-facts.md"), "DECOY FACT LINE\n");
  const dir = path.join(outer, "copy");
  fs.mkdirSync(dir);
  fs.cpSync(path.join(SRC, "hooks"), path.join(dir, "hooks"), { recursive: true });
  fs.cpSync(path.join(SRC, "docs"), path.join(dir, "docs"), { recursive: true });
  fs.mkdirSync(path.join(dir, ".git"));
  return dir;
}

// `input` is sent as JSON, or as it is when it is already a string.
// `env` adds environment variables; AGENT_TYPES_LOCAL_FILE is cleared unless given.
function runHook(dir, hook, input, env) {
  const r = spawnSync(process.execPath, [path.join(dir, "hooks", hook)], {
    input: typeof input === "string" ? input : JSON.stringify(input),
    encoding: "utf8",
    cwd: dir,
    env: { ...process.env, AGENT_TYPES_LOCAL_FILE: "", ...(env || {}) },
  });
  assert.strictEqual(r.status, 0, hook + " must exit 0; stderr: " + r.stderr);
  return r.stdout;
}

// The shipped rules file, cut at its part markers. The tests rely on the markers
// and the {CAP} placeholder only, never on the wording between them.
function shippedParts(cap) {
  const src = fs.readFileSync(path.join(SRC, "docs", "helper-rules.md"), "utf8").replace(/\r\n/g, "\n");
  for (const m of ["<!-- core -->\n", "<!-- leaf-only -->\n", "<!-- /leaf-only -->\n", "{CAP}"]) {
    assert.ok(src.includes(m), "docs/helper-rules.md must keep " + JSON.stringify(m));
  }
  const fill = (s) => s.replace(/\{CAP\}/g, cap).trim();
  const leaf = src.split("<!-- leaf-only -->\n")[1].split("<!-- /leaf-only -->\n")[0];
  const capLine = src.split("\n").find((l) => l.includes("{CAP}"));
  assert.ok(leaf.trim(), "the leaf-only part must not be empty");
  return { src, leaf: fill(leaf), capLine: fill(capLine) };
}

// A rules file the test writes itself: the shipped file has no build part.
const BUILD_RULES = [
  "<!-- core -->",
  "## Rules for the test",
  "<!-- leaf-only -->",
  "- LEAF ONLY LINE",
  "<!-- /leaf-only -->",
  "- Report cap is {CAP} chars.",
  "<!-- build -->",
  "- BUILD LINE with cap {CAP}",
  "",
].join("\n");

function writeBuildRules(dir) {
  fs.writeFileSync(path.join(dir, "docs", "helper-rules.md"), BUILD_RULES);
}

// A pretend project folder: a git root (a .git directory is enough) the hook
// can find by walking up from the cwd it is given.
function fakeRepo(t, withFacts) {
  const repo = tempDir(t, "fake-repo-");
  fs.mkdirSync(path.join(repo, ".git"));
  fs.mkdirSync(path.join(repo, ".claude"));
  if (withFacts) {
    fs.writeFileSync(path.join(repo, ".claude", "helper-facts.md"),
      "FACT LINE ALPHA: the demo queue lives in queue.json\n");
  }
  return repo;
}

test("helper-rules: a worker gets core + leaf line with cap 1,200, and no build text from the shipped file", (t) => {
  const dir = freshCopy(t);
  const out = runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: dir });
  const payload = JSON.parse(out);
  const text = payload.hookSpecificOutput.additionalContext;
  assert.strictEqual(payload.hookSpecificOutput.hookEventName, "SubagentStart");
  const want = shippedParts("1,200");
  assert.ok(!want.src.includes("<!-- build -->"), "the shipped file has no build part");
  assert.ok(text.includes(want.leaf), "leaf-only line present");
  assert.ok(text.includes(want.capLine), "{CAP} replaced with the type's cap, 1,200");
  assert.ok(!text.includes("{CAP}"), "the {CAP} placeholder must be substituted");
  assert.ok(!text.includes("<!--"), "part markers must be stripped");
  assert.ok(!text.includes("## Project facts"), "no facts section without a facts file");
  assert.ok(!text.includes("DECOY"), "the hook must stop at the nearest git root");
});

test("helper-rules: a worker gets the build part when the rules file has one", (t) => {
  const dir = freshCopy(t);
  writeBuildRules(dir);
  const out = runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: dir });
  const text = JSON.parse(out).hookSpecificOutput.additionalContext;
  assert.ok(text.includes("## Rules for the test"), "core present");
  assert.ok(text.includes("- LEAF ONLY LINE"), "leaf-only line present");
  assert.ok(text.includes("- Report cap is 1,200 chars."), "core {CAP} replaced with 1,200");
  assert.ok(text.includes("- BUILD LINE with cap 1,200"), "build part present, {CAP} replaced");
  assert.ok(text.indexOf("LEAF ONLY LINE") < text.indexOf("BUILD LINE"), "parts keep the file's order");
  assert.ok(!text.includes("{CAP}") && !text.includes("<!--"), "no placeholder or marker left");
});

test("helper-rules: planner gets no leaf line and no build part, cap 3,000", (t) => {
  const dir = freshCopy(t);
  writeBuildRules(dir);
  const out = runHook(dir, "helper-rules.js", { agent_type: "planner", cwd: dir });
  const text = JSON.parse(out).hookSpecificOutput.additionalContext;
  assert.ok(text.includes("## Rules for the test"), "core present");
  assert.ok(!text.includes("LEAF ONLY LINE"), "leaf-only line must be cut for a spawner");
  assert.ok(!text.includes("BUILD LINE"), "build part must be cut for a non-build type");
  assert.ok(text.includes("- Report cap is 3,000 chars."), "{CAP} replaced with the type's cap, 3,000");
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
});

test("helper-rules: a missing rules file fails open", (t) => {
  const dir = freshCopy(t);
  fs.rmSync(path.join(dir, "docs", "helper-rules.md"));
  assert.strictEqual(runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: dir }), "");
});

test("helper-rules: project helper-facts.md is appended under the folder's name, and the decoy's never is", (t) => {
  const dir = freshCopy(t);
  const repo = fakeRepo(t, true);
  const deep = path.join(repo, "src", "deep");
  fs.mkdirSync(deep, { recursive: true });
  const out = runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: deep });
  const text = JSON.parse(out).hookSpecificOutput.additionalContext;
  assert.ok(text.includes("## Project facts (" + path.basename(repo) + ")\nFACT LINE ALPHA"), "facts under the repo's folder name");
  assert.ok(text.indexOf("## Project facts") > text.indexOf("Cap 1,200"), "facts come after the rules");
  assert.ok(!text.includes("DECOY"), "the decoy's facts never appear");
  // From inside the copy (its own .git, no facts file) the hook must not climb to the decoy.
  const own = JSON.parse(runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: dir })).hookSpecificOutput.additionalContext;
  assert.ok(!own.includes("## Project facts") && !own.includes("DECOY"), "no facts, and no climb past the nearest git root");
});

test("helper-rules: an invalid local types file still prints the default block and logs an ERROR line", (t) => {
  const dir = freshCopy(t);
  const bad = path.join(tempDir(t, "bad-types-"), "bad.local.json");
  fs.writeFileSync(bad, "{ not json");
  const out = runHook(dir, "helper-rules.js", { agent_type: "worker", cwd: dir }, { AGENT_TYPES_LOCAL_FILE: bad });
  const text = JSON.parse(out).hookSpecificOutput.additionalContext;
  const want = shippedParts("1,200");
  assert.ok(text.includes(want.capLine), "the default table is still used: worker cap 1,200");
  const log = fs.readFileSync(path.join(dir, "state", "logs", "helper-rules.log"), "utf8");
  assert.match(log, /ERROR local types ignored/);
  assert.match(log, /agent_type=worker parts=core\+leaf /);
});

// Keep this test last: it checks what the tests above left behind.
test("no test leaves a temp folder behind", () => {
  assert.ok(made.length >= 8, "the tests above must have created their folders through tempDir");
  const left = made.filter((d) => fs.existsSync(d));
  assert.deepStrictEqual(left, [], "temp folders still on disk");
});
