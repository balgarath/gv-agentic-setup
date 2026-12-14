// PreToolUse hook on SubagentHandback
// (tested on desktop): denies a hand-back over
// the type's cap so the leaf moves detail to its notes file and resends.
// Cap per type from helper-types.js (defaults plus agent-types.local.json); unlisted types uncapped; a line starting
// WRITE-REFUSED: (the notes Write was refused) raises it to 3,000.
// Caps and report shape are stated to leaves in ~/.claude/docs/helper-rules.md.
// Not on send_message (it would deny coordinators' briefs).
// Log: ~/.claude/state/logs/report-cap.log, every call; input to the
// periodic cap check.
const fs = require("fs");
const path = require("path");
const { TYPES } = require("./helper-types.js");
const LOG = path.join(__dirname, "..", "state", "logs", "report-cap.log");

let j = {};
try { j = JSON.parse(fs.readFileSync(0, "utf8") || "{}"); } catch (e) { process.exit(0); }
const tool = j.tool_name || "";
const msg = j.tool_input && typeof j.tool_input.message === "string" ? j.tool_input.message : null;
if (tool !== "SubagentHandback" || msg === null) process.exit(0);

const type = typeof j.agent_type === "string" && j.agent_type ? j.agent_type : "-";
// Only types that get the leaf block are capped; others (Explore, web-fetch, plugin and Workflow agents) pass.
if (!TYPES[type]) {
  try { fs.mkdirSync(path.dirname(LOG), { recursive: true }); fs.appendFileSync(LOG, `${new Date().toISOString()} agent_type=${type} agent_id=${j.agent_id || "-"} len=${msg.length} uncapped allow
`); } catch (e) {}
  process.exit(0);
}
const refused = /^WRITE-REFUSED:/m.test(msg);
const cap = refused ? 3000 : TYPES[type][2];
const len = msg.length;
const labels = (msg.match(/^[A-Z][A-Z_-]*:/gm) || []).length;
const deny = len > cap;
try {
  fs.mkdirSync(path.dirname(LOG), { recursive: true });
  fs.appendFileSync(LOG, `${new Date().toISOString()} agent_type=${type} agent_id=${j.agent_id || "-"} len=${len} cap=${cap} labels=${labels}${refused ? " write-refused" : ""} ${deny ? "DENY" : "allow"}\n`);
} catch (e) {}
if (deny) {
  process.stdout.write(JSON.stringify({ hookSpecificOutput: {
    hookEventName: "PreToolUse",
    permissionDecision: "deny",
    permissionDecisionReason: `Report is ${len} chars, cap is ${cap} for ${type}: move detail to the notes file and resend (STATUS line plus at most 6 labelled lines, NOTES: path). If the notes Write was refused, add WRITE-REFUSED: <path> (cap 3,000).`,
  } }));
}
process.exit(0);
