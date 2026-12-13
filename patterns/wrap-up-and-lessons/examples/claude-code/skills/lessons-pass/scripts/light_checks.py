"""
light_checks.py: the cheap, model-free checks a triggered (light) pass opens with, and a
light-or-heavy recommendation for the user.

Used by:  lessons-pass: a triggered pass runs this on its scope; the session shows the
          lines and the recommendation and asks the user light or heavy before the triage
          starts.

Run with a recent Python, standard library only:

  python -I light_checks.py --scope global
  python -I light_checks.py --scope skill:lessons-pass
  python -I light_checks.py --scope skill:my-bundle:style-guide
  python -I light_checks.py --scope project:my-app [--path <project folder>]
  python -I light_checks.py --scope ... --no-write          # leave pass-due.json alone
  python -I light_checks.py --scope global --memory-index FILE   # also size a memory index

A bare plugin skill name resolves like a label: `skill:style-guide` reads as
`skill:my-bundle:style-guide` (the header names both). An unknown skill prints the
nearest labels. Exit 2 when the scope is not found. A skill is looked up in
~/.claude/skills and the directory-source marketplaces (skill_roots.py); for a skill
folder anywhere else pass --path.

Prints at most about 10 lines: a header, one line per check (`ok` or what it found), then
`recommend: light` or `recommend: heavy (<reasons>)`. Heavy when the scope has more than
MAX_TRIGGERED_ROWS actionable entries (intake_list.py's constant), or when a check finds
enough to need one of the on-demand audits; the reason names the audit.
When the scope has a row in ~/.claude/lessons-data/pass-due.json, the result is written into it as
`light_checks` (check -> line) and `recommend`; intake_list.py carries both over while the
scope stays due.

Checks (scope: what it partly covers):
  actionable     all: the intake signals (intake_list.py: provisional, seen, tool facts)
  drop-due       all: notes kept twice with `seen` still 1; no line when there are none
  old-shape      all: open entries dated before NEW_SHAPE_FROM, never actionable; heavy
                 (every-pass) when more than MAX_TRIGGERED_ROWS, or ACTIONABLE_TRIGGER or
                 more are tool facts; no line when there are none
  values         all: check_values.py (value duplicates, control bytes, dead relative
                 pointers) -> rot sweep (skill, global) or project audit (project)
  dead paths     all: backticked paths that do not exist, of two kinds only: under
                 `~/.claude`, and drive-letter absolute paths -> rot sweep (skill,
                 global) or project audit (project)
  unverified     all: UNVERIFIED(<ISO date>) markers older than UNVERIFIED_DAYS -> rot sweep
  size           skill: description chars, SKILL.md lines and tokens -> context audit;
                 project: CLAUDE.md lines and growth over its baseline -> context audit or
                 project audit; global: chars of the GLOBAL_ALWAYS files over the `global`
                 baseline, and the memory index when --memory-index names one -> context audit
  reach          skill: Skill-tool loads and SKILL.md reads in the session transcripts
                 under ~/.claude/projects, last REACH_DAYS days -> quality review (Reach)
Not covered by any script (they need a model or a person): tool review, the usability half
of quality review, the agent review half of the context audit.

What it reads: the scope's folder; the intake files intake_list.py reads;
~/.claude/lessons-data/baselines/registry.json and the due-file if they exist; for `global` the
GLOBAL_ALWAYS files under ~/.claude; for a skill the transcripts under ~/.claude/projects
(counted, never printed). What it writes: the scope's row in the due-file, only when that
row exists and --no-write is not given. It starts one program: this Python again, on
check_values.py beside it (a separate run keeps that script's exit code and output apart).
No network.

INTAKE*.md files are left out of the text checks: they quote old paths and markers on purpose.
Exit code is 0, or 2 when the scope is not found or not one of the three kinds.
"""
from __future__ import annotations

import argparse
import datetime
import difflib
import glob
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))   # -I drops the script dir
from skill_roots import all_skills, find_skill

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _load_intake_list():
    """The intake_list.py beside this file, by path: a draft copy elsewhere is never picked up."""
    p = HERE / "intake_list.py"
    spec = importlib.util.spec_from_file_location("intake_list_mod", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


il = _load_intake_list()
CLAUDE_HOME = il.CLAUDE_HOME
PROJECTS_DIR = CLAUDE_HOME / "projects"                       # transcripts
# Files under ~/.claude that load at every session start, relative paths. One file as shipped;
# add what your setup loads too (an imported instruction file, a main-agent file, text a
# session-start check prints), and use the same names in the registry's `global` row.
GLOBAL_ALWAYS = ["CLAUDE.md"]
MEMORY_INDEX = None          # set by --memory-index; None = no memory-index line

# Every threshold below: guess, re-set after three triggered passes.
DEAD_POINTER_AUDIT = 3      # guess, re-set after three triggered passes: dead pointers/paths that call for an audit
VALUE_DUP_AUDIT = 3         # guess, re-set after three triggered passes: cross-file value duplicates -> rot sweep
UNVERIFIED_DAYS = 30        # guess, re-set after three triggered passes: age at which an UNVERIFIED marker counts
UNVERIFIED_AUDIT = 3        # guess, re-set after three triggered passes: old markers that call for a rot sweep
DESC_WARN = 950             # guess, re-set after three triggered passes: description chars worth a line (spec cap 1,024)
SKILL_LINES = 500           # SKILL.md body limit the harness documents; one setup's starting value, adjust
SKILL_TOKENS = 5000         # SKILL.md instructions limit, same source: one setup's starting value, adjust; tokens = chars/4
CLAUDE_LINES = 200          # CLAUDE.md per-file limit, same source: one setup's starting value, adjust
MEMORY_LINES = 200          # MEMORY.md index: first 200 lines load, same source: one setup's starting value, adjust
MEMORY_BYTES = 25_000       # MEMORY.md index: or 25 KB, same source: one setup's starting value, adjust
PROJECT_GROWTH_AUDIT = 0.50  # guess, re-set after three triggered passes: CLAUDE.md growth that calls for a project audit
GLOBAL_GROWTH_AUDIT = 0.10   # guess, re-set after three triggered passes: always-loaded growth that calls for a context audit
REACH_DAYS = 30             # guess, re-set after three triggered passes: window for the Skill-load count
CHECK_TIMEOUT = 40          # seconds per subprocess; the whole run should stay well under 60


def text_files(root: Path, only: list[Path] | None = None) -> list[Path]:
    if only is not None:
        return [p for p in only if p.is_file()]
    out = []
    for p in root.rglob("*.md"):
        rel = p.relative_to(root).as_posix().lower()
        if p.name.upper().startswith("INTAKE") or any(s in rel for s in ("archive", "evals/")):
            continue
        out.append(p)
    return out


def run_py(script: Path, args: list[str]) -> str:
    try:
        r = subprocess.run([sys.executable, "-I", str(script), *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=CHECK_TIMEOUT)
        return r.stdout + r.stderr
    except (OSError, subprocess.TimeoutExpired) as ex:
        return f"ERROR {ex}"


def check_values(paths: list[Path], audit_name: str) -> tuple[str, str | None]:
    paths = [p for p in paths if p.exists()]
    if not paths:
        return "values: no files", None
    out = run_py(HERE / "check_values.py", [str(p) for p in paths])
    if out.startswith("ERROR"):
        return f"values: not run ({out[6:60]})", None
    if "pointer scan:" not in out:   # a usage error prints no scan lines; it is not a pass
        return f"values: not run ({out.strip()[:50]})", None
    num = lambda rx: int(m.group(1)) if (m := re.search(rx, out)) else 0
    dup, ctl, ptr = num(r"(\d+) cross-file duplicate"), num(r"control scan: \d+ files, (\d+) finding"), \
        num(r"pointer scan: \d+ files, (\d+) finding")
    found = [f"{n} {w}" for n, w in ((dup, "value duplicates"), (ctl, "control bytes"), (ptr, "dead pointers")) if n]
    audit = None
    if ptr >= DEAD_POINTER_AUDIT or dup >= VALUE_DUP_AUDIT:
        audit = f"{audit_name} ({', '.join(found)})"
    return "values: " + (", ".join(found) if found else "ok"), audit


PATH_TOKEN = re.compile(r"`((?:[A-Za-z]:[\\/]|~[\\/])[^`\n]+)`")


def dead_paths(files: list[Path], audit_name: str) -> tuple[str, str | None]:
    dead = []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in PATH_TOKEN.finditer(text):
            tok = m.group(1).strip().rstrip(".,;:)")
            if any(c in tok for c in "*?<>{}$%|"):
                continue   # globs, placeholders and variables are not paths to check
            if tok.startswith("~") and not re.match(r"~[\\/]\.claude\b", tok):
                continue   # other ~ paths are not the harness's own: not checked
            if " " in tok and not Path(os.path.expanduser(tok)).exists():
                continue   # a path with arguments or prose after it: cannot tell where it ends
            if not Path(os.path.expanduser(tok)).exists():
                dead.append(f"{f.name}: {tok}")
    if not dead:
        return "dead paths: ok", None
    line = f"dead paths: {len(dead)} (first: {dead[0][:70]})"
    return line, (f"{audit_name} ({len(dead)} dead paths)" if len(dead) >= DEAD_POINTER_AUDIT else None)


UNVERIFIED = re.compile(r"UNVERIFIED\((\d{4}-\d{2}-\d{2})\)")


def old_unverified(files: list[Path]) -> tuple[str, str | None]:
    cut = (datetime.date.today() - datetime.timedelta(days=UNVERIFIED_DAYS)).isoformat()
    n = 0
    for f in files:
        try:
            n += sum(1 for d in UNVERIFIED.findall(f.read_text(encoding="utf-8", errors="replace")) if d < cut)
        except OSError:
            pass
    if not n:
        return f"unverified: ok (none older than {UNVERIFIED_DAYS} days)", None
    return (f"unverified: {n} UNVERIFIED markers older than {UNVERIFIED_DAYS} days",
            f"rot sweep ({n} old UNVERIFIED)" if n >= UNVERIFIED_AUDIT else None)


def frontmatter_desc(text: str) -> str:
    m = re.match(r"---\n(.*?)\n---", text.replace("\r\n", "\n"), re.S)
    if not m:
        return ""
    fm = m.group(1).split("\n")
    for i, ln in enumerate(fm):
        d = re.match(r"description:\s*(.*)$", ln)
        if d:
            val = d.group(1).strip()
            if val in (">", "|", ">-", "|-"):
                buf = []
                for nxt in fm[i + 1:]:
                    if nxt.startswith(" ") or not nxt.strip():
                        buf.append(nxt.strip())
                    else:
                        break
                return " ".join(b for b in buf if b)
            return val.strip("\"'")
    return ""


def skill_size(path: Path) -> tuple[str, str | None]:
    sk = path / "SKILL.md"
    if not sk.is_file():
        return "size: no SKILL.md", None
    text = sk.read_text(encoding="utf-8", errors="replace")
    desc = len(frontmatter_desc(text))
    lines, toks = len(text.splitlines()), round(len(text) / 4)
    parts, audit = [], []
    if desc >= DESC_WARN:
        parts.append(f"description {desc:,}/1,024 chars")
        if desc > 1024:
            audit.append(f"description {desc:,} chars")
    parts.append(f"SKILL.md {lines} lines, ~{toks:,} tok")
    if lines > SKILL_LINES or toks > SKILL_TOKENS:
        audit.append(f"SKILL.md over {SKILL_LINES} lines or {SKILL_TOKENS:,} tok")
    else:
        parts[-1] += " (ok)"
    return "size: " + "; ".join(parts), (f"context audit ({'; '.join(audit)})" if audit else None)


def project_size(path: Path, registry: dict) -> tuple[str, str | None]:
    g = il.growth(path, registry)
    if g["chars"] is None:
        return "size: no CLAUDE.md", None
    lines = len((path / "CLAUDE.md").read_text(encoding="utf-8", errors="replace").splitlines())
    line = f"size: {il.growth_line(g).split(': ', 1)[1]}, {lines} lines"
    audit = []
    if g["ratio"] is not None and g["ratio"] >= PROJECT_GROWTH_AUDIT:
        audit.append(f"project audit (CLAUDE.md {round(g['ratio'] * 100):+d}%)")
    if lines > CLAUDE_LINES:
        audit.append(f"context audit (CLAUDE.md {lines} lines > {CLAUDE_LINES})")
    return line, ("; ".join(audit) if audit else None)


def global_size(registry: dict) -> list[tuple[str, str | None]]:
    now = sum(il.file_chars(CLAUDE_HOME / r) or 0 for r in GLOBAL_ALWAYS)
    row = registry.get("global") or {}
    base = sum(((row.get("files") or {}).get(r) or {}).get("chars", 0) for r in GLOBAL_ALWAYS)
    if base:
        ratio = (now - base) / base
        line = f"always-loaded: {now:,} chars, baseline {base:,} ({row.get('date')}), {round(ratio * 100):+d}%"
        audit = f"context audit (always-loaded {round(ratio * 100):+d}%)" if ratio >= GLOBAL_GROWTH_AUDIT else None
    else:
        line, audit = f"always-loaded: {now:,} chars, no baseline", None
    out = [(line, audit)]
    if MEMORY_INDEX is not None and MEMORY_INDEX.is_file():
        raw = MEMORY_INDEX.read_bytes()
        n = len(raw.decode("utf-8", errors="replace").splitlines())
        over = n > MEMORY_LINES or len(raw) > MEMORY_BYTES
        out.append((f"memory index: {n} lines, {len(raw):,} bytes" + (" (past the load limit)" if over else " (ok)"),
                    "context audit (MEMORY.md index past its load limit)" if over else None))
    return out


def reach(name: str) -> tuple[str, str | None]:
    """Skill-tool loads naming this skill, plus Read calls on its SKILL.md, in transcripts
    modified in the last REACH_DAYS days (main and subagent). Preloads are not counted."""
    t0 = time.time() - REACH_DAYS * 86400
    bare = name.split(":")[-1].split("/")[-1]
    rx = re.compile(r'"skill":\s*"(?:[\w-]+:)?' + re.escape(bare) + r'"'
                    r'|"file_path":\s*"[^"]*?[\\/]+' + re.escape(bare) + r'[\\/]+SKILL\.md"', re.I)
    n = 0
    files = glob.glob(str(PROJECTS_DIR / "*" / "*.jsonl")) + glob.glob(str(PROJECTS_DIR / "*" / "*" / "subagents" / "*.jsonl"))
    for f in files:
        try:
            if os.path.getmtime(f) < t0:
                continue
            with open(f, encoding="utf-8", errors="replace") as fh:
                for ln in fh:
                    if ('"Skill"' in ln or 'SKILL.md' in ln) and '"tool_use"' in ln:
                        n += len(rx.findall(ln))
        except OSError:
            continue
    if n:
        return f"reach: {n} Skill loads or SKILL.md reads in {REACH_DAYS} days", None
    return f"reach: 0 Skill loads or SKILL.md reads in {REACH_DAYS} days (preloads not counted)", \
        "quality review (Reach axis: 0 loads)"


def resolve(scope: str, path: str | None, registry: dict, due: dict) -> Path | None:
    if path:
        return Path(path)
    row = next((r for r in due.get("due", []) if isinstance(r, dict) and r.get("scope") == scope), {})
    if row.get("path"):
        return Path(row["path"])
    if scope == "global":
        return CLAUDE_HOME
    if scope.startswith("project:"):
        name = scope.split(":", 1)[1]
        reg = registry.get(scope) or {}
        if reg.get("path"):
            return Path(reg["path"])
        if Path.cwd().name == name:
            return Path.cwd()
        return None
    if scope.startswith("skill:"):
        sk = find_skill(scope.split(":", 1)[1])
        return Path(sk.path) if sk else None
    return None


def near_skills(name: str) -> list[str]:
    """Up to three skill labels near a name that did not resolve."""
    labels = [sk.label for sk in all_skills()]
    hits = [l for l in labels if l.endswith(":" + name)]
    for l in difflib.get_close_matches(name, labels, n=3, cutoff=0.5):
        if l not in hits:
            hits.append(l)
    bare = {l.split(":")[-1]: l for l in labels}
    for b in difflib.get_close_matches(name.split(":")[-1], list(bare), n=3, cutoff=0.5):
        if bare[b] not in hits:
            hits.append(bare[b])
    return hits[:3]


def main() -> int:
    global MEMORY_INDEX
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scope", required=True, help="global | skill:<label> | project:<folder>")
    ap.add_argument("--path", help="the scope's folder, when it cannot be found")
    ap.add_argument("--due-file", default=str(il.DUE_FILE), help="pass-due.json to update")
    ap.add_argument("--no-write", action="store_true", help="do not write the result into pass-due.json")
    ap.add_argument("--memory-index", default="", help="a MEMORY.md index to size in the global scope (default: none)")
    a = ap.parse_args()
    MEMORY_INDEX = Path(a.memory_index) if a.memory_index else None
    t0 = time.time()
    scope = typed = a.scope.strip()
    if scope != "global" and not (scope.startswith(("skill:", "project:")) and scope.split(":", 1)[1]):
        print(f"light_checks {scope}: scope must be global, skill:<label> or project:<folder>")
        return 2
    if scope.startswith("skill:") and not a.path:
        sk = find_skill(scope.split(":", 1)[1])
        if sk:
            scope = "skill:" + sk.label     # a bare plugin name becomes <bundle>:<skill>
    due_file = Path(a.due_file)
    due = il.read_due(due_file)
    registry = il.load_registry()
    path = resolve(scope, a.path, registry, due)
    if path is None or not path.is_dir():
        near = near_skills(scope.split(":", 1)[1]) if scope.startswith("skill:") else []
        hint = f"; did you mean {', '.join('skill:' + n for n in near)}? (or pass --path DIR)" if near \
            else "; pass --path DIR"
        print(f"light_checks {scope}: " + ("no such skill" if scope.startswith("skill:") else "folder not found") + hint)
        return 2

    checks: list[tuple[str, str, str | None]] = []   # (name, line, audit or None)

    def add(name, res):
        checks.append((name, res[0], res[1]))

    # intake: actionable entries in this scope
    if scope == "global":
        model = il.scan(Path(il.__file__).resolve().parents[2], [], True)
        srcs = [s for s in model["sources"] if s["kind"] == "global"]
        n_act = sum(s["act"] for s in srcs) + len(il.global_scope_provisional(model))
    elif scope.startswith("project:"):
        model = il.scan(Path(il.__file__).resolve().parents[2], [path], False)
        srcs = [s for s in model["sources"] if s["project"] is not None and il._norm(s["project"]) == il._norm(path)]
        n_act = sum(s["act"] for s in srcs)
    else:
        label = scope.split(":", 1)[1]
        model = il.scan(Path(il.__file__).resolve().parents[2], [], ":" in label)
        srcs = [s for s in model["sources"] if s["label"] == label]
        n_act = sum(s["act"] for s in srcs)
    n_prov = sum(s["prov"] for s in srcs)
    n_open = sum(s["open"] for s in srcs)
    act_audit = f"major pass ({n_act} actionable > {il.MAX_TRIGGERED_ROWS})" if n_act > il.MAX_TRIGGERED_ROWS else None
    add("actionable", (f"intake: {n_act} actionable, {n_prov} provisional, {n_open} open", act_audit))
    n_drop = sum(s.get("drop_due", 0) for s in srcs)
    if n_drop:
        add("drop-due", (f"intake: {n_drop} notes kept twice with seen 1 (drop them this pass)", None))
    n_old = sum(s.get("old", 0) for s in srcs)
    n_old_tf = sum(s.get("old_tf", 0) for s in srcs)
    if n_old:
        big = n_old > il.MAX_TRIGGERED_ROWS or n_old_tf >= il.ACTIONABLE_TRIGGER
        add("old-shape", (f"intake: old-shape backlog: {n_old} open ({n_old_tf} tool fact{'' if n_old_tf == 1 else 's'}); a light pass skips "
                          "them, an every-pass clears them",
                          f"every-pass (old-shape backlog {n_old}, {n_old_tf} tool fact{'' if n_old_tf == 1 else 's'})" if big else None))

    if scope == "global":
        files = [CLAUDE_HOME / r for r in GLOBAL_ALWAYS if r.endswith(".md")]
        add("values", check_values(files, "rot sweep"))
        add("dead paths", dead_paths(text_files(path, files + ([MEMORY_INDEX] if MEMORY_INDEX else [])), "rot sweep"))
        add("unverified", old_unverified(text_files(path, files)))
        for res in global_size(registry):
            add("size", res)
    elif scope.startswith("project:"):
        files = [p for p in [path / "CLAUDE.md", path / "CLAUDE.local.md"] if p.is_file()]
        for sub in ("agents", "skills"):
            d = path / ".claude" / sub
            if d.is_dir():
                files += text_files(d)
        add("size", project_size(path, registry))
        add("values", check_values(files, "project audit"))
        add("dead paths", dead_paths(files, "project audit"))
        add("unverified", old_unverified(files))
    else:
        label = scope.split(":", 1)[1]
        files = text_files(path)
        add("size", skill_size(path))
        add("values", check_values([path], "rot sweep"))
        add("dead paths", dead_paths(files, "rot sweep"))
        add("unverified", old_unverified(files))
        add("reach", reach(label))

    audits = [c[2] for c in checks if c[2]]
    rec = "heavy" if audits else "light"
    shown = scope if typed == scope else f"{typed} -> {scope}"
    print(f"light_checks {shown} ({path.resolve().as_posix()}), {time.time() - t0:.1f} s")
    for _, line, audit in checks:
        print(f"  {line}" + ("  [needs an audit]" if audit else ""))
    print(f"recommend: heavy ({'; '.join(audits)})" if audits else "recommend: light")

    due = il.read_due(due_file)     # read again: another run may have written it since the start
    row = next((r for r in due.get("due", []) if isinstance(r, dict) and r.get("scope") == scope), None)
    if row is not None and not a.no_write:
        row["light_checks"] = {name: line for name, line, _ in checks}
        row["light_checks"]["run"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        row["recommend"] = rec
        err = il.write_json_atomic(due_file, due)
        if err:
            print(f"WARNING {due_file.name} not written: {err}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
