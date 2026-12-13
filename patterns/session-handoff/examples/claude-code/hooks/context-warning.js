// UserPromptSubmit hook: prints a context-size warning once the session's
// context passes set thresholds, so the session finds a good handoff spot
// before it degrades or the tool compacts it.
// On a genuine user prompt the hook tail-reads the transcript's last usage
// record (input + cache read + cache creation) and appends the line of the
// highest tier reached in context-tiers.json (env CONTEXT_TIERS_FILE overrides
// it, for tests). Tiers are absolute tokens, never a % of the window.
// To retune for your own window, edit the token values in context-tiers.json.
// Prints nothing on prompts that are peer-session messages or app
// notifications: those turns are not the user's, so no warning line is
// added to them.
// Usage: node context-warning.js   (stdin: the hook's JSON payload)
const fs = require('fs'), path = require('path');
const TAIL_BYTES = 2 * 1024 * 1024;
const TIERS_FILE = process.env.CONTEXT_TIERS_FILE || path.join(__dirname, 'context-tiers.json');

// Last main-thread usage total in the transcript, or 0 if unknown.
function contextTokens(transcript) {
  try {
    if (!transcript) return 0;
    const st = fs.statSync(transcript);
    const len = Math.min(st.size, TAIL_BYTES);
    const buf = Buffer.alloc(len);
    const fd = fs.openSync(transcript, 'r');
    try { fs.readSync(fd, buf, 0, len, st.size - len); } finally { fs.closeSync(fd); }
    const lines = buf.toString('utf8').split('\n');
    for (let i = lines.length - 1; i >= 0; i--) {
      const l = lines[i];
      // A compact boundary newer than any usage record means the old total is stale.
      if (l.includes('"compact_boundary"') && !l.includes('"isSidechain":true')) return 0;
      if (!l.includes('"usage"')) continue;
      let r;
      try { r = JSON.parse(l); } catch (e) { continue; }
      if (!r || r.isSidechain) continue;
      const u = r.message && r.message.usage;
      if (!u) continue;
      const n = (u.input_tokens || 0) + (u.cache_read_input_tokens || 0) + (u.cache_creation_input_tokens || 0);
      if (n > 0) return n;
    }
  } catch (e) {}
  return 0;
}

// Highest tier reached in context-tiers.json, or '' below the lowest.
// Unreadable or empty config: one warning line, so a broken file shows.
function tierLine(n) {
  if (!n) return '';
  const k = Math.round(n / 1000) + 'K';
  let tiers = [];
  try {
    const c = JSON.parse(fs.readFileSync(TIERS_FILE, 'utf8'));
    tiers = (c.main || []).filter(t => Number.isFinite(t.at) && typeof t.line === 'string');
  } catch (e) {}
  if (!tiers.length) return `\nContext ~${k}: tiers config unreadable (${TIERS_FILE}).`;
  const hit = tiers.sort((a, b) => b.at - a.at).find(t => n >= t.at);
  return hit ? '\n' + hit.line.replace('{k}', k) : '';
}

// The hook input has no origin field, so automated prompts are recognised by
// markers the app writes into them.
const AUTOMATED = [
  '<cross-session-message', '<task-notification', '<side-sessions-event',
  '<ci-monitor-event', '<agent-message', '<scheduled-task',
  '[SYSTEM NOTIFICATION', '[Cross-session idle notice]', '[Cross-session delivery notice]',
];

let input = '';
process.stdin.on('data', d => (input += d));
process.stdin.on('end', () => {
  let j = {};
  try { j = JSON.parse(input || '{}'); } catch (e) {}
  const p = String(j.prompt || '');
  const automated = AUTOMATED.some(m => p.includes(m));
  if (automated) return;
  const out = tierLine(contextTokens(j.transcript_path));
  if (out) { try { process.stdout.write(out); } catch (e) {} }
});
