// Shared agent-type table: who gets the leaf block and each type's
// hand-back cap, plus the nested-spawn lists. Used by helper-rules.js (injection), report-cap.js
// (enforcement) and spawn-guard.js (spawn guard).
//
// Local additions: hooks/agent-types.local.json next to this file (or env AGENT_TYPES_LOCAL_FILE),
// merged over the defaults below. Schema, every key optional:
//   { "types": { "<name>": [leafLine, build, cap] },   // merged over TYPES
//     "allowedChild": ["<name>"],   // leaves a granted caller may spawn (added to ALLOWED_CHILD_TYPES and LEAF_TYPES)
//     "leafOnly": ["<name>"],       // leaves never spawned by a subagent (added to LEAF_TYPES)
//     "blockMarkers": ["<text>"] }  // nested Agent call containing one is always denied
// Keys starting with "_" are comments. Absent file: defaults, silent. Present but unparseable or
// wrong shape: defaults, and LOCAL_ERROR is set; spawn-guard.js then denies every nested
// spawn from a subagent. Never throws.
// Null-prototype so names like toString do not hit Object.prototype.
const fs = require("fs");
const path = require("path");

const TYPES = Object.assign(Object.create(null), {
  // type: [leafLine, build, cap]
  "worker": [true, true, 1200],
  "reviewer": [true, false, 3000],
  "writer": [true, false, 3000],
  "planner": [false, false, 3000], // may spawn
  "general-purpose": [false, false, 1200], // may be a granted sub-orchestrator
});

// Leaf types a granted caller (planner, granted general-purpose) may spawn. Each lacks the
// Agent tool: custom ones by their tools: line, Explore and web-fetch as read-only built-ins.
// Never operator (exclusive-tool owner): that one is a LEAF_TYPES entry only.
const ALLOWED_CHILD_TYPES = ["worker", "reviewer", "Explore", "web-fetch", "writer"];

// Every agent type without the Agent tool. A caller on this list or the allow-list is denied any
// nested spawn (defense in depth). operator: the sample exclusive-tool agent.
const LEAF_TYPES = ["worker", "reviewer", "operator", "writer"];

// Case-insensitive markers that identify a nested Agent call as exclusive-tool work (for example
// the Unity Editor's command-line name, or the name of a desktop-control tool). Any hit => absolute deny, no grant can override.
// Empty by default: list your exclusive tools' markers in agent-types.local.json "blockMarkers".
const BLOCK_MARKERS = [];

// Never on the child allow-list, from any source.
const NEVER_CHILD = ["planner", "orchestrator", "general-purpose", "operator"];

const LOCAL_FILE = process.env.AGENT_TYPES_LOCAL_FILE || path.join(__dirname, "agent-types.local.json");

function strList(v, key) {
  if (!Array.isArray(v) || !v.every((s) => typeof s === "string" && s.trim()))
    throw new Error(`"${key}" must be an array of non-empty strings`);
  return v;
}

// Returns the parsed local config, null when absent; throws on a bad file.
function readLocal(file) {
  let raw;
  try { raw = fs.readFileSync(file, "utf8"); } catch (e) {
    if (e.code === "ENOENT") return null;
    throw e;
  }
  const j = JSON.parse(raw.replace(/^\uFEFF/, ""));
  if (!j || typeof j !== "object" || Array.isArray(j)) throw new Error("top level must be an object");
  const known = ["types", "allowedChild", "leafOnly", "blockMarkers"];
  for (const k of Object.keys(j)) if (!k.startsWith("_") && !known.includes(k)) throw new Error(`unknown key "${k}"`);
  const out = { types: {}, allowedChild: [], leafOnly: [], blockMarkers: [] };
  if (j.types !== undefined) {
    if (!j.types || typeof j.types !== "object" || Array.isArray(j.types)) throw new Error('"types" must be an object');
    for (const [name, row] of Object.entries(j.types)) {
      if (!Array.isArray(row) || row.length !== 3 || typeof row[0] !== "boolean" || typeof row[1] !== "boolean" ||
          !Number.isInteger(row[2]) || row[2] <= 0)
        throw new Error(`types."${name}" must be [leafLine bool, build bool, cap positive integer]`);
      out.types[name] = row;
    }
  }
  for (const k of ["allowedChild", "leafOnly", "blockMarkers"]) if (j[k] !== undefined) out[k] = strList(j[k], k);
  const bad = out.allowedChild.filter((t) => NEVER_CHILD.includes(t) || out.leafOnly.includes(t));
  if (bad.length) throw new Error(`allowedChild may not hold ${bad.join(", ")} (never spawned by a subagent)`);
  return out;
}

let LOCAL_ERROR = null;
let LOCAL_LOADED = false;
try {
  const loc = readLocal(LOCAL_FILE);
  if (loc) {
    Object.assign(TYPES, loc.types);
    for (const t of loc.allowedChild) if (!ALLOWED_CHILD_TYPES.includes(t)) ALLOWED_CHILD_TYPES.push(t);
    // Every spawnable child is a leaf too, so allowedChild names join LEAF_TYPES as well.
    for (const t of [...loc.allowedChild, ...loc.leafOnly]) if (!LEAF_TYPES.includes(t)) LEAF_TYPES.push(t);
    for (const m of loc.blockMarkers) if (!BLOCK_MARKERS.includes(m)) BLOCK_MARKERS.push(m);
    LOCAL_LOADED = true;
  }
} catch (e) {
  LOCAL_ERROR = String((e && e.message) || e).slice(0, 160);
}

module.exports = { TYPES, ALLOWED_CHILD_TYPES, LEAF_TYPES, BLOCK_MARKERS, NEVER_CHILD, LOCAL_FILE, LOCAL_ERROR, LOCAL_LOADED };
