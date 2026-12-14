#!/usr/bin/env node
/**
 * spawn-guard.js
 *
 * PreToolUse hook (matcher: "Agent") that structurally backstops a
 * TWO-LEVEL operating model: an orchestrator dispatches, and everything
 * it dispatches is a leaf. There is no third level except by explicit,
 * stamped grant. Enforcement order:
 *
 *   1. Main thread (no agent_id in hook input) -> ALLOW, always.
 *      The orchestrator's own dispatch path must never be blocked.
 *
 *   2. Subagent caller (agent_id present):
 *      a. ABSOLUTE EXCLUSIVE-TOOL BLOCK (highest priority, checked FIRST):
 *         if the NESTED Agent call's arguments (tool_input.prompt,
 *         tool_input.subagent_type, tool_input.description -- plus the
 *         whole serialized tool_input as a fail-safe catch-all) contain
 *         any block marker (BLOCK_MARKERS, set in agent-types.local.json),
 *         DENY. Exclusive-tool delegation may NEVER be nested, regardless
 *         of any grant: the tool has one owner and a grandchild operator
 *         has no task handle the orchestrator can stop. This ban is
 *         absolute.
 *      b. Caller is a leaf -> DENY. LEAF_TYPES (every agent file without
 *         the Agent tool) and ALLOWED_CHILD_TYPES (built-in leaves such as
 *         Explore and web-fetch) structurally lack the Agent tool, so they
 *         normally cannot reach this hook at all; this explicit deny is
 *         defense in depth, and it is what holds depth at two: a child
 *         spawned by a planner can never spawn again.
 *      c. LEAF CHILDREN ONLY: the nested spawn's subagent_type must be on
 *         ALLOWED_CHILD_TYPES. general-purpose, planner, orchestrator
 *         and any unknown type -> DENY. Callers that reach this point are
 *         the `planner` (it holds the Agent tool) and a general-purpose agent
 *         granted sub-orchestration; both get the same allow-list, which
 *         is fine because every type on it is a leaf.
 *      d. STAMP CONVENTION: a grant cannot be inferred from tool
 *         availability (the hook can't see the CALLER's own authority).
 *         Instead the grant must be carried forward explicitly: the
 *         child prompt must contain the literal marker
 *         "spawned-by-granted-orchestrator" (case-insensitive). Present
 *         -> ALLOW. Absent -> DENY (do the work yourself). One exemption:
 *         `web-fetch`, the built-in page reader the harness starts through
 *         the Agent tool whenever an Agent-holding subagent fetches a page;
 *         its prompt is a URL plus a question, it can only read that page,
 *         and requiring the stamp would break the planner's WebFetch.
 *
 * Reliability note on agent_type: there is no on-disk record of real
 * subagent hook payloads (transcripts don't log hook stdin), so this
 * script does NOT depend on agent_type being populated. If agent_type
 * is missing, check (b) simply doesn't fire -- which is safe on its own,
 * because the structural fact "worker lacks the Agent tool" already
 * keeps leaf workers from reaching this hook, and checks (c)/(d) still
 * gate the nested spawn on the requested type and the stamp. agent_type
 * is used only as an extra tripwire when it IS present.
 *
 * Discriminator: the harness populates `agent_id` (and `agent_type`) in
 * the hook input JSON only when the hook fires inside a subagent. The
 * main thread's hook invocations never carry `agent_id`. This is the same
 * signal the docs recommend for "recursive hook loop" prevention with
 * subagents, and the same field a project's own lock hook can key on for
 * caller identity.
 *
 * FAILS OPEN on infrastructure errors, by design: unparseable stdin or
 * any internal exception allows the call through (exit 0, no output)
 * rather than blocking it. This must never be able to stop the
 * orchestrator from dispatching. (The exclusive-tool block is not an
 * infrastructure error -- a marker match always denies. Nor is an invalid
 * agent-types.local.json or a helper-types.js that fails to load: those deny
 * every nested spawn from a subagent; main is still never blocked.)
 *
 * Usage: node spawn-guard.js   (PreToolUse, matcher: "Agent")
 */

const fs = require("fs");

// Lists live in helper-types.js (defaults plus hooks/agent-types.local.json):
// BLOCK_MARKERS (case-insensitive; any hit => absolute deny, no grant can
// override), ALLOWED_CHILD_TYPES (leaves a granted caller may spawn) and
// LEAF_TYPES (every agent type without the Agent tool). A local file that is
// present but invalid, or a loader that cannot load, denies every nested
// spawn from a subagent (main is never blocked): a guard must not drop
// silently.
let ALLOWED_CHILD_TYPES = [];
let LEAF_TYPES = [];
let BLOCK_MARKERS = [];
let LOAD_ERROR = null;
try {
  const lt = require("./helper-types.js");
  ({ ALLOWED_CHILD_TYPES, LEAF_TYPES, BLOCK_MARKERS } = lt);
  if (lt.LOCAL_ERROR) LOAD_ERROR = `local agent types file ${lt.LOCAL_FILE} is invalid: ${lt.LOCAL_ERROR}`;
} catch (e) {
  LOAD_ERROR = `helper-types.js failed to load: ${String((e && e.message) || e).slice(0, 160)}`;
}

function readStdin() {
  try {
    return fs.readFileSync(0, "utf8");
  } catch (e) {
    return "";
  }
}

function asString(value) {
  if (typeof value === "string") return value;
  if (value === null || value === undefined) return "";
  try {
    return JSON.stringify(value) || "";
  } catch (e) {
    return "";
  }
}

// Returns the first block marker found in the nested call's arguments,
// or null if none. Scans the spec'd fields (prompt, subagent_type,
// description) plus the entire serialized tool_input as a fail-safe
// catch-all -- extra coverage can only add DENYs, never lose one.
function findBlockMarker(toolInput) {
  const ti = toolInput && typeof toolInput === "object" ? toolInput : {};
  const haystack = (
    asString(ti.prompt) +
    "\n" +
    asString(ti.subagent_type) +
    "\n" +
    asString(ti.description) +
    "\n" +
    asString(toolInput)
  ).toLowerCase();
  for (const marker of BLOCK_MARKERS) {
    if (haystack.includes(marker.toLowerCase())) return marker;
  }
  return null;
}

// Fire log: one line per deny, beside report-cap.log / helper-rules.log.
// Timestamp, agent type, reason code. No prompt text. Env NESTED_SPAWN_LOG overrides (tests).
function logFire(agentType, code) {
  try {
    const file = process.env.NESTED_SPAWN_LOG || require("path").join(__dirname, "..", "state", "logs", "spawn-guard.log");
    fs.mkdirSync(require("path").dirname(file), { recursive: true });
    const t = String(agentType || "unknown").replace(/[^\w.-]/g, "_").slice(0, 40);
    fs.appendFileSync(file, `${new Date().toISOString()} agent_type=${t} code=${code}\n`);
  } catch (e) {
    // logging never blocks
  }
}

function deny(reason, code, agentType) {
  logFire(agentType, code);
  const output = {
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision: "deny",
      permissionDecisionReason: reason,
    },
  };
  process.stdout.write(JSON.stringify(output));
  process.exit(0);
}

function main() {
  const raw = readStdin();
  let input = {};
  try {
    input = JSON.parse(raw);
  } catch (e) {
    // Can't parse -> can't tell who the caller is -> fail open.
    process.exit(0);
    return;
  }

  const isSubagentCaller = Boolean(input.agent_id);

  if (!isSubagentCaller) {
    // Main thread (or any caller without agent_id): always allow.
    // This is the orchestrator's own dispatch path and must never be blocked.
    process.exit(0);
    return;
  }

  const agentType = input.agent_type || "unknown";

  // (0) Lists not trusted (invalid local file or loader error): deny every
  // nested spawn from a subagent rather than run with a guard missing.
  if (LOAD_ERROR) {
    deny(
      `Nested agent spawn blocked: the spawn guard's type lists are not ` +
        `trustworthy (${LOAD_ERROR}). Do the work yourself or hand it back ` +
        `to the orchestrator; the user must fix the file.`
      , "LIST_ERROR", agentType
    );
    return;
  }

  // (a) ABSOLUTE EXCLUSIVE-TOOL BLOCK -- checked before anything else.
  // Nested delegation of an exclusive tool is forbidden regardless of grant:
  // a grandchild operator has no task handle the orchestrator can stop, and
  // the tool has exactly one owner.
  const blockMarker = findBlockMarker(input.tool_input);
  if (blockMarker) {
    deny(
      `Nested exclusive-tool delegation blocked (marker "${blockMarker}" found in the ` +
        `nested Agent call): exclusive-tool work may NEVER be delegated by a ` +
        `subagent, regardless of any sub-orchestrator grant. The tool has one ` +
        `owner and a grandchild operator has no task handle ` +
        `the orchestrator can stop. Do not retry or rephrase to evade this. ` +
        `If you are the authorized operator, make those calls ` +
        `yourself; otherwise hand that work back to the orchestrator in ` +
        `your report.`
      , "EXCLUSIVE_BLOCK", agentType
    );
    return;
  }

  // (b) Leaf-type deny, defense in depth. The worker type structurally
  // lacks the Agent tool and should never reach this hook; if it somehow
  // does, deny. (If agent_type is absent this check simply doesn't fire,
  // which is safe -- see the reliability note in the header.)
  // LEAF_TYPES comes from helper-types.js. A caller on the child allow-list
  // is a leaf too, so it is denied here as well.
  if (LEAF_TYPES.includes(agentType) || ALLOWED_CHILD_TYPES.includes(agentType)) {
    deny(
      `Nested agent spawn blocked: this call originated from a "${agentType}" ` +
        `subagent (agent_id present). Workers are leaf agents: do the ` +
        `assigned work yourself and report back to the orchestrator. Do not ` +
        `retry this call. If part of the task is genuinely out of scope, say ` +
        `so in your report and let the orchestrator decide.`
      , "LEAF_CALLER", agentType
    );
    return;
  }

  const toolInput =
    input.tool_input && typeof input.tool_input === "object"
      ? input.tool_input
      : {};

  // (c) LEAF CHILDREN ONLY. Any requested subagent_type off the allow-list
  // (general-purpose, planner, orchestrator, unknown, or missing) -> deny.
  const requestedRaw = asString(toolInput.subagent_type);
  const requestedType = ALLOWED_CHILD_TYPES.find(
    (t) => t.toLowerCase() === requestedRaw.toLowerCase()
  );
  if (!requestedType) {
    deny(
      `Subagents may only spawn leaf agents (${ALLOWED_CHILD_TYPES.join(", ")}); ` +
        `"${requestedRaw || "(none)"}" is not one. general-purpose, planner ` +
        `and orchestrator are never spawned by a subagent.`
      , "TYPE_NOT_ALLOWED", agentType
    );
    return;
  }
  if (requestedType === "web-fetch") {
    // Stamp exemption (see header, check d).
    process.exit(0);
    return;
  }

  // (d) STAMP CONVENTION. The hook cannot see the CALLER's own authority,
  // so a grant can't be inferred from tool availability. It must be carried
  // forward explicitly: the child prompt has to carry the literal marker
  // "spawned-by-granted-orchestrator". Absent -> deny.
  const childPrompt = asString(toolInput.prompt).toLowerCase();
  if (!childPrompt.includes("spawned-by-granted-orchestrator")) {
    deny(
      `Leaf dispatches from a granted orchestrator must include the marker ` +
        `'spawned-by-granted-orchestrator' in the prompt. If you were not ` +
        `granted sub-orchestration, do the work yourself.`
      , "NO_STAMP", agentType
    );
    return;
  }

  // Granted caller spawning a stamped leaf: allow.
  process.exit(0);
}

try {
  main();
} catch (e) {
  // Absolute last-resort fail-open: never let this hook block dispatch.
  try {
    process.exit(0);
  } catch (e2) {
    // no-op
  }
}
