/**
 * push-scan.js
 *
 * Secret scan at `git push` (called by push-scan-hook.js).
 * scan(input, runner) -> { deny: string|null, warn: string|null }.
 *
 * If gitleaks is on PATH, scans the commits not yet on any remote in the repo
 * the push targets (-C path, else cwd): HEAD --not --remotes, --redact always.
 * Findings -> deny, message gives count, file and rule id only, never a secret.
 * Clean -> allow, silent. gitleaks missing, scan error, scan over 20 s, or any
 * exception -> allow with a one-line warn (fail open).
 *
 * `gitleaks git` exists from 8.19; older versions use `detect`. Exit code 2 is
 * set for leaks so an error (exit 1) is told apart from findings.
 * runner(cmd, args, opts) defaults to child_process.spawnSync (tests inject a stub).
 */
const cp = require("child_process");

const SCAN_MS = 20000;
const PUSH = /(?:^|[;&|\n({])\s*(?:[A-Za-z_]\w*=(?:[^\s"']|"[^"]*"|'[^']*')*\s+)*git(?:\.exe)?((?:\s+-[Cc]\s+(?:[^\s"']|"[^"]*"|'[^']*')+)*)\s+push\b(?!-)/;

function isPush(cmd) {
  return /push/.test(cmd) && PUSH.test(cmd);
}

function targetDir(cmd, cwd) {
  const m = PUSH.exec(cmd);
  let dir = cwd || process.cwd();
  if (m && m[1]) {
    const cs = [...m[1].matchAll(/-C\s+("[^"]*"|'[^']*'|\S+)/g)];
    if (cs.length) dir = cs[cs.length - 1][1].replace(/^["']|["']$/g, "");
  }
  return dir;
}

function scan(input, runner) {
  try {
    const cmd = input && input.tool_input && typeof input.tool_input.command === "string" ? input.tool_input.command : "";
    if (!isPush(cmd)) return { deny: null, warn: null };
    const run = runner || ((c, a, o) => cp.spawnSync(c, a, o));
    const dir = targetDir(cmd, input.cwd);
    const bin = process.env.GITLEAKS_BIN || "gitleaks";
    const base = { encoding: "utf8", windowsHide: true, maxBuffer: 20 * 1024 * 1024 };

    const v = run(bin, ["version"], { ...base, timeout: 4000 });
    if (!v || v.error || v.status !== 0) return { deny: null, warn: "Push secret scan skipped: gitleaks not found on PATH." };
    const vm = /(\d+)\.(\d+)/.exec(String(v.stdout || ""));
    const useGit = vm ? Number(vm[1]) > 8 || (Number(vm[1]) === 8 && Number(vm[2]) >= 19) : true;

    const common = ["--log-opts=HEAD --not --remotes", "--no-banner", "--redact", "--exit-code", "2", "--report-format", "json", "--report-path", "-"];
    const args = useGit ? ["git", ...common] : ["detect", "--source", ".", ...common];
    const r = run(bin, args, { ...base, cwd: dir, timeout: SCAN_MS });
    if (!r || r.error || r.signal) return { deny: null, warn: "Push secret scan skipped: gitleaks timed out or failed to run." };
    if (r.status === 0) return { deny: null, warn: null };
    if (r.status !== 2) return { deny: null, warn: "Push secret scan skipped: gitleaks returned an error." };

    let list;
    try {
      list = JSON.parse(String(r.stdout || "").trim());
    } catch (e) {
      list = null;
    }
    if (!Array.isArray(list) || list.length === 0) return { deny: null, warn: "Push secret scan skipped: gitleaks output not readable." };
    const seen = [];
    for (const f of list) {
      const item = `${String((f && f.File) || "?")} (${String((f && f.RuleID) || "?")})`;
      if (!seen.includes(item)) seen.push(item);
    }
    const shown = seen.slice(0, 5).join(", ") + (seen.length > 5 ? `, and ${seen.length - 5} more` : "");
    return { deny: `Push blocked: gitleaks found ${list.length} possible secret(s) in unpushed commits: ${shown}. Remove them from the history, then push again.`, warn: null };
  } catch (e) {
    return { deny: null, warn: "Push secret scan skipped: internal error." };
  }
}

module.exports = { scan, isPush, targetDir };
