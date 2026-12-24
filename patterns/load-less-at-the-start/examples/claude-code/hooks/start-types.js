// Shared type table: who gets the helper rules and each type's
// hand-back cap. Used by helper-rules.js (injection). The cap here is advisory
// (the block states it); a PreToolUse check on the hand-back tool can enforce it.
// Put your own agent types here; an agent type not in this table gets nothing.
// Null-prototype so names like toString do not hit Object.prototype.
const TYPES = Object.assign(Object.create(null), {
  // type: [leafLine, build, cap]
  "worker": [true, true, 1200],
  "reviewer": [true, false, 3000],
  "operator": [true, false, 1200], // a helper that drives an exclusive tool: no build rules; a slow runbook is a finding, not a rewrite
  "planner": [false, false, 3000], // may spawn
  "general-purpose": [false, false, 1200], // may be a granted sub-orchestrator
});

module.exports = TYPES;
