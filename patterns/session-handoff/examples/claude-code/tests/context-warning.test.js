#!/usr/bin/env node
/**
 * context-warning.test.js
 *
 * Pipes sample UserPromptSubmit stdin JSON into hooks/context-warning.js
 * and checks the output: the context tier lines read from a fake transcript
 * (first tier, second tier, nothing below the first), silence on automated
 * prompts, and clean exits on missing or broken input. Fake transcripts go to
 * a fresh temp folder, removed after the run.
 *
 * Usage: node --test   (bare, from the example folder; `node --test tests/`
 * with a folder argument fails on some Node versions. For per-case lines,
 * run the file itself: node tests/context-warning.test.js)
 * Exit 0 when every case passes.
 */

const fs = require("fs");
const os = require("os");
const path = require("path");
const { spawnSync } = require("child_process");
const { test, after } = require("node:test");
const assert = require("node:assert");

const HOOK = path.join(__dirname, "..", "hooks", "context-warning.js");
const TIERS = path.join(__dirname, "..", "hooks", "context-tiers.json");
const DIR = fs.mkdtempSync(path.join(os.tmpdir(), "ctx-warn-test-"));
// Pin the config so a stray CONTEXT_TIERS_FILE in the reader's env can't change results.
const env = { ...process.env, CONTEXT_TIERS_FILE: TIERS };

after(() => fs.rmSync(DIR, { recursive: true, force: true }));

function run(payload, extraEnv) {
  const stdin = typeof payload === "string" ? payload : JSON.stringify(payload);
  const r = spawnSync(process.execPath, [HOOK], { input: stdin, env: { ...env, ...extraEnv }, encoding: "utf8" });
  return { code: r.status, out: r.stdout || "", err: (r.stderr || "").trim() };
}

// A transcript whose last usage record totals `total` tokens, followed by a
// sidechain record and a non-usage line (both must be ignored).
function transcript(name, total) {
  const f = path.join(DIR, name + ".jsonl");
  const rec = (n, extra) =>
    JSON.stringify({
      type: "assistant",
      ...extra,
      message: { usage: { input_tokens: 2, cache_creation_input_tokens: 1000, cache_read_input_tokens: n - 1002, output_tokens: 50 } },
    });
  fs.writeFileSync(
    f,
    [rec(50000), rec(total), rec(900000, { isSidechain: true }), JSON.stringify({ type: "user", message: { content: "x" } })].join("\n") + "\n"
  );
  return f;
}

function check(r, want) {
  const stderr = r.err ? ` | stderr: ${r.err.slice(0, 200)}` : "";
  assert.strictEqual(r.code, 0, `exit ${r.code}${stderr}`);
  if (want.silent) assert.strictEqual(r.out, "", `expected no output, got: ${r.out.slice(0, 120)}${stderr}`);
  for (const s of want.has || []) assert.ok(r.out.includes(s), `output lacks "${s}"${stderr}`);
  for (const s of want.lacks || []) assert.ok(!r.out.includes(s), `output has "${s}"${stderr}`);
}

test("below the first tier prints nothing", () => {
  check(run({ session_id: "a1", prompt: "x", transcript_path: transcript("t149", 149000) }), {
    silent: true,
  });
});

test("first tier line", () => {
  check(run({ session_id: "a1", prompt: "x", transcript_path: transcript("t167", 167000) }), {
    has: ["Context ~167K: start finding a good handoff spot."],
    lacks: ["hand off very soon"],
  });
});

test("second tier line", () => {
  check(run({ session_id: "a1", prompt: "x", transcript_path: transcript("t212", 212000) }), {
    has: ["Context ~212K: hand off very soon (/handoff)."],
    lacks: ["handoff spot"],
  });
});

test("automated prompt is silent", () => {
  check(run({ session_id: "a1", prompt: "<task-notification>done</task-notification>", transcript_path: transcript("t450", 450000) }), {
    silent: true,
  });
});

test("missing transcript file is harmless", () => {
  check(run({ session_id: "a1", prompt: "x", transcript_path: path.join(DIR, "nope.jsonl") }), {
    silent: true,
  });
});

test("no transcript path is harmless", () => {
  check(run({ session_id: "a1", prompt: "x" }), {
    silent: true,
  });
});

test("garbage stdin still exits 0", () => {
  check(run("not json"), {});
});

test("compacted transcript prints nothing", () => {
  // A compact boundary newer than any usage record means the old total is stale: silence.
  const compacted = path.join(DIR, "compacted.jsonl");
  fs.appendFileSync(
    compacted,
    fs.readFileSync(transcript("t412b", 412000)) + JSON.stringify({ type: "system", subtype: "compact_boundary", compact_boundary: {} }) + "\n"
  );
  check(run({ session_id: "a1", prompt: "x", transcript_path: compacted }), {
    silent: true,
  });
});

test("unreadable tiers config shows one warning line", () => {
  check(run(
    { session_id: "a1", prompt: "x", transcript_path: transcript("t317b", 317000) },
    { CONTEXT_TIERS_FILE: path.join(DIR, "missing.json") }
  ), {
    has: ["Context ~317K: tiers config unreadable"],
  });
});
