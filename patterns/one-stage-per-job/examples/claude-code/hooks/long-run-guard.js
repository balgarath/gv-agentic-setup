#!/usr/bin/env node
/**
 * long-run-guard.js
 *
 * PreToolUse hook (matchers: "Bash", "PowerShell"). Advice only: never denies,
 * never asks, and exits 0 on any error.
 *
 * Fires (injects additionalContext) when:
 *   - tool_input.timeout >= 300000 (5 min), or
 *   - tool_input.run_in_background is true, or
 *   - the exact command was already launched in this session with a
 *     timeout over 120000 (2 min) or in the background (a repeat).
 *
 * Repeats: a per-session state file in the OS temp dir
 * (<tmp>/long-run-guard/<session_id>.json) maps a hash of
 * tool_name + command to its launch count. Only "long" launches (timeout
 * over 120000, or background) are counted. On launch 2 or later the
 * context adds "This is launch N of this exact command." and, from launch 3,
 * the RUN PLAN escalation.
 *
 * Diet: the full paragraph is injected once
 * per session per agent (the main thread and each subagent, keyed by
 * agent_id, get it on their first fire); later fires get one line with the
 * launch count. The launch-3 RUN PLAN escalation is unchanged and always
 * added. Measured before the diet: with the full paragraph on every
 * fire, the share of long launches that repeated an identical command did not
 * move (0.51 before the hook, 0.49 with it), and one helper run took in the
 * paragraph many times over and kept going.
 *
 * The numbers (5 min, 2 min, third launch, 12 minutes) are one setup's starting values: adjust them.
 *
 * Usage: node long-run-guard.js   (PreToolUse, matcher "Bash" and "PowerShell")
 * Env LONG_RUN_GUARD_DIR overrides the state folder (tests).
 */

const fs = require("fs");
const os = require("os");
const path = require("path");
const crypto = require("crypto");

const FIVE_MIN = 300000;
const TWO_MIN = 120000;
const ESCALATION =
  `Third or later launch of the same long run: if you are a dispatched worker, stop and return NEEDS_CONTEXT ` +
  `with a RUN PLAN (command, expected minutes, why, alternatives rejected) instead of launching again.`;

function main() {
  let raw = "";
  try {
    raw = fs.readFileSync(0, "utf8");
  } catch (e) {
    return;
  }
  let input;
  try {
    input = JSON.parse(raw);
  } catch (e) {
    return;
  }
  if (!input || typeof input !== "object") return;

  const ti = input.tool_input && typeof input.tool_input === "object" ? input.tool_input : {};
  const command = typeof ti.command === "string" ? ti.command : "";
  if (!command) return;

  const emit = (text) => {
    if (text) emitContext(text);
  };

  const timeout = Number(ti.timeout) || 0;
  const background = ti.run_in_background === true;
  const long = background || timeout > TWO_MIN;
  const veryLong = background || timeout >= FIVE_MIN;

  let launch = 0;
  let full = true; // full paragraph unless state proves this agent already had it
  if (long) {
    try {
      const dir = process.env.LONG_RUN_GUARD_DIR || path.join(os.tmpdir(), "long-run-guard");
      fs.mkdirSync(dir, { recursive: true });
      const sid = String(input.session_id || "unknown").replace(/[^\w-]/g, "") || "unknown";
      const file = path.join(dir, sid + ".json");
      let state = {};
      try {
        state = JSON.parse(fs.readFileSync(file, "utf8")) || {};
      } catch (e) {
        state = {};
      }
      const key = crypto
        .createHash("sha1")
        .update(String(input.tool_name || "") + "\n" + command.trim())
        .digest("hex");
      launch = (Number(state[key]) || 0) + 1;
      state[key] = launch;
      const fullKey = "full:" + (String(input.agent_id || "") || "main");
      if (veryLong || launch >= 2) {
        full = !state[fullKey];
        state[fullKey] = 1;
      }
      fs.writeFileSync(file, JSON.stringify(state));
    } catch (e) {
      launch = 0;
      full = true;
    }
  }

  const repeat = launch >= 2;
  if (!veryLong && !repeat) {
    emit("");
    return;
  }

  const why = background
    ? "background run"
    : timeout >= FIVE_MIN
    ? `timeout ${Math.round(timeout / 60000)} min`
    : `timeout over 2 min, repeated`;
  if (!full) {
    const short = [`Long-run guard: launch ${launch} of this exact command - smallest run that proves the change?`];
    if (launch >= 3) short.push(ESCALATION);
    emit(short.join(" "));
    return;
  }
  const lines = [
    `Long-run guard (${why}): before this starts, state what changed since the last run and the smallest run that proves it ` +
      `(one part, one frame, a sample); what can skip, cache or run side by side; and what you will do while it runs. ` +
      `A full pipeline, render set or test suite runs only when it earns its time: the change could reach stages the ` +
      `targeted run did not cover, or the output is about to be shipped or handed over. Say which and why.`,
  ];
  if (repeat) {
    lines.push(`This is launch ${launch} of this exact command.`);
  }
  if (launch >= 3) {
    lines.push(ESCALATION);
  } else {
    lines.push(
      `If the plan still exceeds 12 minutes, a dispatched worker stops and returns NEEDS_CONTEXT with a RUN PLAN ` +
        `(command, expected minutes, why, alternatives rejected).`
    );
  }

  emit(lines.join(" "));
}

function emitContext(text) {
  process.stdout.write(
    JSON.stringify({
      hookSpecificOutput: {
        hookEventName: "PreToolUse",
        additionalContext: text,
      },
    })
  );
}

try {
  main();
} catch (e) {
  // advice only: never block
}
process.exitCode = 0;
