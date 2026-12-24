// SessionStart hook:
// prints ~/.claude/docs/main-session-rules.md, the global rules only main sessions need
// (moved verbatim out of CLAUDE.md so dispatched subagents skip them).
// SessionStart stdout is added to the main session's context; subagents get
// SubagentStart, not SessionStart, so they never see this. Fires on startup,
// resume, clear and compact (no matcher), so the rules survive a compaction.
// Plain stdout is capped at 10,000 chars by the harness; keep the file well under.
//
// Then prints the user's standing lines,
// ~/.claude/docs/standing-lines.md plus <git root of the session cwd>/.claude/standing-lines.md
// if present (10 lines max each). A missing standing file is normal: print nothing.
const fs = require("fs");
const path = require("path");
const file = path.join(__dirname, "..", "docs", "main-session-rules.md");
try {
  process.stdout.write(fs.readFileSync(file, "utf8"));
} catch (e) {
  process.stdout.write(
    "MAIN-SESSION RULES MISSING: could not read " + file +
      " (" + e.message + "). Read it by path; it holds session cleanup, memory-note and deliverable-link rules.\n"
  );
}

function readText(p) {
  try { return fs.readFileSync(p, "utf8").trim(); } catch (e) { return ""; }
}

let cwd = process.cwd();
try {
  const input = JSON.parse(fs.readFileSync(0, "utf8") || "{}");
  if (input && typeof input.cwd === "string" && input.cwd) cwd = input.cwd;
} catch (e) { /* no or bad stdin: keep process.cwd() */ }

let root = "";
for (let d = path.resolve(cwd); ; d = path.dirname(d)) {
  if (fs.existsSync(path.join(d, ".git"))) { root = d; break; }
  if (path.dirname(d) === d) break;
}

const parts = [];
const globalText = readText(path.join(__dirname, "..", "docs", "standing-lines.md"));
if (globalText) parts.push(globalText);
if (root) {
  const repoText = readText(path.join(root, ".claude", "standing-lines.md"));
  if (repoText) parts.push("This repo (" + path.basename(root) + "):\n" + repoText);
}
if (parts.length) {
  process.stdout.write(
    "\n\n## Standing (the user's). What they say in this session wins over these lines. " +
      "Never edit these files without their OK on the exact wording.\n" + parts.join("\n") + "\n"
  );
}
process.exit(0);
