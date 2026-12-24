#!/usr/bin/env node
/**
 * command-guard.js
 *
 * PreToolUse hook (matchers: "Bash", "PowerShell"). Guard-table rows
 * (hooks/guard-table.json) may deny. Never asks, and exits 0 on any error.
 * Guard warn lines and notes go out in one additionalContext. A deny wins.
 *
 * Usage: node command-guard.js   (PreToolUse, matcher "Bash" and "PowerShell")
 */

const fs = require("fs");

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

  // Guard table: deny wins; warn lines and notes lead the context.
  let guardLines = [];
  try {
    const g = require("./guard-table").check(input);
    guardLines = g.warns.concat(g.notes.map((n) => `Guard note: ${n}`));
    if (g.deny) {
      const tail = g.notes.length ? ` (${g.notes.join("; ")})` : "";
      process.stdout.write(
        JSON.stringify({
          hookSpecificOutput: {
            hookEventName: "PreToolUse",
            permissionDecision: "deny",
            permissionDecisionReason: `Guard ${g.deny.id}: ${g.deny.rule}${tail}`,
          },
        })
      );
      return;
    }
  } catch (e) {
    guardLines = [];
  }
  if (guardLines.length) emitContext(guardLines.join("\n"));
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
  // never block on the guard's own bug
}
process.exitCode = 0;
