// SubagentStart hook: injects the build rules from docs/build-rules.md into
// dispatched helpers. BUILD_TYPES is the only list of who gets them (no matcher
// in settings.json). Fail open: bad JSON, an unlisted type or a missing file
// prints nothing. Env BUILD_RULES_FILE overrides the rules file (tests).
const fs = require("fs");
const path = require("path");

// Put your own helper types here: the ones that run builds, scripts or data jobs.
const BUILD_TYPES = ["worker"];

const BLOCK = process.env.BUILD_RULES_FILE || path.join(__dirname, "..", "docs", "build-rules.md");

let input = {};
try { input = JSON.parse(fs.readFileSync(0, "utf8") || "{}"); } catch (e) { process.exit(0); }
const type = (input && typeof input.agent_type === "string" && input.agent_type) || "";
if (!BUILD_TYPES.includes(type)) process.exit(0);

let src;
try { src = fs.readFileSync(BLOCK, "utf8").replace(/\r\n/g, "\n"); } catch (e) { process.exit(0); }
const text = src.trimEnd();
if (!text) process.exit(0);

process.stdout.write(JSON.stringify({
  hookSpecificOutput: { hookEventName: "SubagentStart", additionalContext: text },
}));
process.exit(0);
