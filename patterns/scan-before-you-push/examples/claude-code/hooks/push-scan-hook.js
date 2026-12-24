#!/usr/bin/env node
/**
 * push-scan-hook.js
 *
 * PreToolUse hook (matchers: "Bash", "PowerShell"). Entry point for the secret
 * scan at git push (hooks/push-scan.js): deny on findings, else a one-line warn
 * at most. Never asks, and exits 0 on any error.
 *
 * Usage: node push-scan-hook.js   (PreToolUse, matcher "Bash" and "PowerShell")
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

  // Secret scan at git push (hooks/push-scan.js): deny on findings, else a one-line warn at most.
  try {
    if (command.includes("push")) {
      const ps = require("./push-scan").scan(input);
      if (ps.deny) {
        process.stdout.write(
          JSON.stringify({
            hookSpecificOutput: { hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: ps.deny },
          })
        );
        return;
      }
      if (ps.warn) emitContext(ps.warn);
    }
  } catch (e) {
    // fail open
  }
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
  // fail open: never block on an error of this hook
}
process.exitCode = 0;
