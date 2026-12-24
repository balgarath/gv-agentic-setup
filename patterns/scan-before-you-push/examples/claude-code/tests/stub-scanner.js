// Loaded with `node --require` by push-scan.test.js. It replaces
// child_process.spawnSync inside the hook's process, so the hook never starts a
// real scanner. STUB_SCAN picks the answer: clean (default), findings, timeout.
const cp = require("child_process");
const mode = process.env.STUB_SCAN || "clean";
const FAKE = "NOT-A-REAL-SECRET-VALUE";
cp.spawnSync = (cmd, args) => {
  if (args && args[0] === "version") return { status: 0, stdout: "gitleaks version 8.19.0\n" };
  if (mode === "findings") return { status: 2, stdout: JSON.stringify([{ File: "cfg.env", RuleID: "generic-api-key", Secret: FAKE, Match: FAKE }]) };
  if (mode === "timeout") return { status: null, signal: "SIGTERM", error: new Error("ETIMEDOUT") };
  return { status: 0, stdout: "[]" };
};
