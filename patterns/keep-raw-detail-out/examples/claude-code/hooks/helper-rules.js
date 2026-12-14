// SubagentStart hook: injects the shared
// leaf rules from ~/.claude/docs/helper-rules.md into dispatched subagents.
// The TYPES table (helper-types.js plus its agent-types.local.json, shared with report-cap.js) is the only list of who gets what (no matcher in
// settings.json). Parts: core (always), the leaf-only line (leaves only),
// build (build types); {CAP} becomes the type's hand-back cap, which
// report-cap.js enforces. Then appends <git root of cwd>/.claude/helper-facts.md
// if present. Fail open: bad JSON, unknown type or a missing file prints nothing.
// Log: ~/.claude/state/logs/helper-rules.log, one line per fire.
const fs = require("fs");
const path = require("path");

const { TYPES, LOCAL_ERROR, LOCAL_FILE } = require("./helper-types.js");

const BLOCK = path.join(__dirname, "..", "docs", "helper-rules.md");
const LOG = path.join(__dirname, "..", "state", "logs", "helper-rules.log");

function log(line) {
  try {
    fs.mkdirSync(path.dirname(LOG), { recursive: true });
    fs.appendFileSync(LOG, new Date().toISOString() + " " + line + "\n");
  } catch (e) {}
}

let input = {};
try { input = JSON.parse(fs.readFileSync(0, "utf8") || "{}"); } catch (e) { process.exit(0); }
if (LOCAL_ERROR) log("ERROR local types ignored (" + LOCAL_FILE + "): " + LOCAL_ERROR);
const type = (input && typeof input.agent_type === "string" && input.agent_type) || "";
const row = TYPES[type];
if (!row) { log("agent_type=" + (type || "-") + " parts=none chars=0 facts=-"); process.exit(0); }
const [leafLine, build, cap] = row;

let src;
try { src = fs.readFileSync(BLOCK, "utf8").replace(/\r\n/g, "\n"); } catch (e) {
  log("agent_type=" + type + " ERROR block unreadable: " + e.message); process.exit(0);
}
const bi = src.indexOf("<!-- build -->");
let core = (bi >= 0 ? src.slice(0, bi) : src).replace("<!-- core -->\n", "");
core = leafLine
  ? core.replace(/<!-- \/?leaf-only -->\n/g, "")
  : core.replace(/<!-- leaf-only -->\n[\s\S]*?<!-- \/leaf-only -->\n/, "");
const parts = ["core" + (leafLine ? "+leaf" : "")];
let text = core.trimEnd();
if (build && bi >= 0) {
  text += "\n" + src.slice(bi + "<!-- build -->\n".length).trimEnd();
  parts.push("build");
}
text = text.replace(/\{CAP\}/g, cap.toLocaleString("en-US"));

let cwd = process.cwd();
if (typeof input.cwd === "string" && input.cwd) cwd = input.cwd;
let root = "";
for (let d = path.resolve(cwd); ; d = path.dirname(d)) {
  if (fs.existsSync(path.join(d, ".git"))) { root = d; break; }
  if (path.dirname(d) === d) break;
}
let factsFile = "-";
if (root) {
  const f = path.join(root, ".claude", "helper-facts.md");
  try {
    const facts = fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n").trim();
    if (facts) {
      text += "\n\n## Project facts (" + path.basename(root) + ")\n" + facts;
      factsFile = f;
    }
  } catch (e) {}
}

log("agent_type=" + type + " parts=" + parts.join(",") + " cap=" + cap + " chars=" + text.length + " facts=" + factsFile);
process.stdout.write(JSON.stringify({
  hookSpecificOutput: { hookEventName: "SubagentStart", additionalContext: text },
}));
process.exit(0);
