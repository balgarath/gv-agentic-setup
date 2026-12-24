/**
 * guard-table.js
 *
 * Guard table for traps that fire on a tool call. Required by
 * command-guard.js (PreToolUse, Bash|PowerShell).
 *
 * check(input) -> { deny: {id, rule} | null, warns: [lines], notes: [lines] }
 *
 * Rows: hooks/guard-table.json (first 12 read; env GUARD_TABLE_FILE overrides
 * the path), then <project root>/.claude/guard-rows.json (first 5 read; root =
 * CLAUDE_PROJECT_DIR, else input.cwd; regex rows only, ids start with project-, no
 * global id replaced). A row lists `tool` ("Bash", "PowerShell" or both,
 * "|"-separated) and either `pattern` (+ `flags`, `unless`) with `in` (scope)
 * or `check` (a named predicate below). `action` is deny or warn.
 *
 * Scopes: command | outside-heredocs | bodies | commit-message.
 * Regexes are ported from a Python replay over past transcripts. The port gave
 * the same hit counts as the replay for every row. The replay is not in this
 * folder: if yours is separate code, compare its counts with this code's.
 *
 * Any thrown error gives an empty result: the guard never blocks on its own bug.
 */

const fs = require("fs");
const path = require("path");

const GLOBAL_MAX = 12;
const PROJECT_MAX = 5;
const TABLE_FILE = process.env.GUARD_TABLE_FILE || path.join(__dirname, "guard-table.json");

// ---- body extraction (HEREDOC / INLINE / PSHERE) ----------
const HEREDOC = /<<-?\s*(['"]?)(\w+)\1[^\n]*\n([\s\S]*?)(?:\n\s*\2\b|$)/g;
const INLINE = new RegExp(
  String.raw`(?:\bpython3?(?:\.exe)?\s+(?:-\w+\s+)*-c|\bpy\s+-c|\bnode(?:\.exe)?\s+(?:-\w+\s+)*(?:-e|-p|--eval)|\bperl\s+-e|\bruby\s+-e|` +
    String.raw`\bp(?:owershell|wsh)(?:\.exe)?\s+(?:-\w+\s+)*-(?:c|Command|EncodedCommand)\b)\s*([\s\S]*)`,
  "i"
);
const PSHERE = /@(['"])\s*\n([\s\S]*?)\n\s*\1@/g;

function heredocs(cmd) {
  const out = [];
  HEREDOC.lastIndex = 0;
  let m;
  while ((m = HEREDOC.exec(cmd))) {
    out.push(m[3]);
    if (m[0].length === 0) HEREDOC.lastIndex++;
  }
  return out;
}

function bodies(cmd) {
  const out = heredocs(cmd);
  const im = INLINE.exec(cmd);
  if (im) out.push(im[1]);
  PSHERE.lastIndex = 0;
  let m;
  while ((m = PSHERE.exec(cmd))) out.push(m[2]);
  return out;
}

function outsideHeredocs(cmd) {
  return cmd.replace(HEREDOC, "<<HEREDOC");
}

// ---- commit message (quote-aware) --------
// `git` must sit at command position (start, or after
// ; & | newline ( { with optional VAR=value prefixes) and outside quotes;
// heredoc bodies are blanked unless the heredoc opens on the commit's own
// line (-F - <<EOF, -m "$(cat <<EOF ...)"); -C / -c values may be quoted with
// spaces; `commit-tree` does not count.
const TOKEN = String.raw`(?:[^\s"']|"[^"]*"|'[^']*')+`;
const GITC = new RegExp(
  String.raw`(^|[;&|\n({])(\s*(?:[A-Za-z_]\w*=${TOKEN}?\s+)*)git(?:\.exe)?(?:\s+-[Cc]\s+${TOKEN})*\s+commit\b(?!-)`,
  "g"
);
const GITC_LINE = new RegExp(String.raw`(?:^|[;&|({])\s*(?:[A-Za-z_]\w*=${TOKEN}?\s+)*git(?:\.exe)?(?:\s+-[Cc]\s+${TOKEN})*\s+commit\b(?!-)`);

// Positions inside single or double quotes (double: backslash escapes).
function quoteMask(s) {
  const inq = new Uint8Array(s.length);
  let q = null;
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (q) {
      inq[i] = 1;
      if (ch === q) q = null;
      else if (ch === "\\" && q === '"' && i + 1 < s.length) inq[++i] = 1;
    } else if (ch === "'" || ch === '"') {
      q = ch;
      inq[i] = 1;
    }
  }
  return inq;
}

function commitMessage(cmd0) {
  const segs = [];
  // Blank heredocs; keep the body of one opened on a git-commit line.
  const cmd = cmd0.replace(HEREDOC, (whole, q, tag, body, offset) => {
    const lineStart = cmd0.lastIndexOf("\n", offset - 1) + 1;
    if (GITC_LINE.test(cmd0.slice(lineStart, offset))) segs.push(body);
    return "<<HEREDOC";
  });
  const inq = quoteMask(cmd);
  GITC.lastIndex = 0;
  let m;
  while ((m = GITC.exec(cmd))) {
    const gitAt = m.index + m[1].length + m[2].length;
    if (inq[gitAt]) continue;
    const start = m.index + m[0].length;
    let i = start;
    let q = null;
    let end = cmd.length;
    while (i < cmd.length) {
      const ch = cmd[i];
      if (q) {
        if (ch === q) q = null;
        else if (ch === "\\" && q === '"') i++;
      } else if (ch === "'" || ch === '"') q = ch;
      else if (";&|\n".includes(ch)) {
        end = i;
        break;
      }
      i++;
    }
    segs.push(cmd.slice(start, end));
    GITC.lastIndex = Math.max(GITC.lastIndex, start);
  }
  return segs.join("\n");
}

function scopeText(scope, cmd) {
  if (scope === "command") return cmd;
  if (scope === "outside-heredocs") return outsideHeredocs(cmd);
  if (scope === "bodies") return bodies(cmd).join("\n");
  if (scope === "commit-message") return commitMessage(cmd);
  return null;
}

// ---- named checks ---------------------------------------------------------
// inlineBackslash (inline-backslash): (a) in an inline script body, a line with a quoted
// string, a backslash plus a letter other than n, r, and no raw-string prefix,
// or (b) a doubled backslash in a heredoc body.
const LETTER_ESC = /\\[A-Za-mo-qs-zA-Z]/; // backslash + letter other than n, r (as replayed)
const RAWPFX = /(?<![A-Za-z0-9_])[rR][fFbB]?["']/;
const DBLBS_DRIVE = /[A-Za-z]:\\\\/;
const STRBS = /["'][^"'\n]*\\/;
function inlineBackslash(cmd) {
  for (const b of bodies(cmd)) {
    for (const ln of b.split("\n")) {
      if (LETTER_ESC.test(ln) && !RAWPFX.test(ln) && !DBLBS_DRIVE.test(ln) && STRBS.test(ln)) return true;
    }
  }
  return heredocs(cmd).some((b) => b.includes("\\\\"));
}

// psCaseVars (powershell-case-names): two assigned names in one command differing only in case.
function psCaseVars(cmd) {
  const re = /\$([A-Za-z_]\w*)\s*=/g;
  const low = new Map();
  let m;
  while ((m = re.exec(cmd))) {
    const k = m[1].toLowerCase();
    if (!low.has(k)) low.set(k, new Set());
    low.get(k).add(m[1]);
  }
  for (const v of low.values()) if (v.size > 1) return true;
  return false;
}

const CHECKS = { inlineBackslash, psCaseVars };

// ---- loading --------------------------------------------------------------
function readRows(file) {
  const j = JSON.parse(fs.readFileSync(file, "utf8"));
  if (!j || !Array.isArray(j.rows)) throw new Error("no rows array");
  return j.rows;
}

function loadRows(input, notes) {
  let rows = [];
  try {
    const all = readRows(TABLE_FILE);
    if (all.length > GLOBAL_MAX) notes.push(`guard table: ${all.length} rows given, ${GLOBAL_MAX} read`);
    rows = all.slice(0, GLOBAL_MAX).filter((r) => r && typeof r === "object");
  } catch (e) {
    notes.push(`guard table unreadable (${TABLE_FILE}): ${String(e.message || e).slice(0, 120)}; its deny and warn rows are off`);
  }
  const ids = new Set(rows.map((r) => r.id));
  const root = process.env.CLAUDE_PROJECT_DIR || input.cwd;
  if (root) {
    const pfile = path.join(String(root), ".claude", "guard-rows.json");
    if (fs.existsSync(pfile)) {
      try {
        const all = readRows(pfile);
        if (all.length > PROJECT_MAX) notes.push(`project guard rows: ${all.length} given, ${PROJECT_MAX} read`);
        for (const r of all.slice(0, PROJECT_MAX)) {
          if (!r || typeof r !== "object") continue;
          if (r.check) {
            notes.push(`project guard row ${r.id} skipped: named checks are global only`);
          } else if (typeof r.id !== "string" || !r.id.startsWith("project-")) {
            notes.push(`project guard row ${r.id} skipped: project ids start with project-`);
          } else if (ids.has(r.id)) {
            notes.push(`project guard row ${r.id} skipped: id already used`);
          } else {
            ids.add(r.id);
            rows.push(r);
          }
        }
      } catch (e) {
        notes.push(`project guard rows unreadable (${pfile}): ${String(e.message || e).slice(0, 120)}`);
      }
    }
  }
  return rows;
}

// ---- main entry -----------------------------------------------------------
function check(input) {
  const result = { deny: null, warns: [], notes: [] };
  try {
    const tool = String((input && input.tool_name) || "");
    const ti = input && input.tool_input && typeof input.tool_input === "object" ? input.tool_input : {};
    const cmd = typeof ti.command === "string" ? ti.command : "";
    if (!cmd) return result;
    const rows = loadRows(input, result.notes);
    for (const r of rows) {
      const tools = String(r.tool || "").split("|");
      if (!tools.includes(tool)) continue;
      let hit = false;
      if (r.check) {
        const fn = CHECKS[r.check];
        if (!fn) {
          result.notes.push(`guard row ${r.id} skipped: unknown check ${r.check}`);
          continue;
        }
        hit = fn(cmd, input);
      } else {
        if (typeof r.pattern !== "string" || !r.pattern) {
          // fail open: an empty or missing pattern would match every call
          result.notes.push(`guard row ${r.id} skipped: no pattern or check`);
          continue;
        }
        let re, unless;
        try {
          re = new RegExp(r.pattern, r.flags || "");
          unless = r.unless ? new RegExp(r.unless, r.flags || "") : null;
        } catch (e) {
          result.notes.push(`guard row ${r.id} skipped: bad regex`);
          continue;
        }
        const text = scopeText(r.in || "command", cmd);
        if (text === null) {
          result.notes.push(`guard row ${r.id} skipped: unknown scope ${r.in}`);
          continue;
        }
        hit = re.test(text) && !(unless && unless.test(text));
      }
      if (!hit) continue;
      if (r.action === "deny") {
        if (!result.deny) result.deny = { id: r.id, rule: String(r.rule || "") };
      } else {
        result.warns.push(`Guard ${r.id}: ${r.rule}`);
      }
    }
  } catch (e) {
    return { deny: null, warns: [], notes: [] };
  }
  return result;
}

module.exports = { check, inlineBackslash, psCaseVars, commitMessage, outsideHeredocs, bodies, TABLE_FILE };
