"""
Intake lister: one line per intake entry across every skill, or counts only; computes the
pass signals and writes the due-file.

Used by:  lessons-pass (full list, every run; light_checks.py imports it)
          session-wrapup   (--counts, every session)

Run with a recent Python, standard library only:

  python -I intake_list.py                 # full list, grouped by skill, GLOBAL last
  python -I intake_list.py --counts        # one line per skill with entries, then one
                                           # line naming skills with no intake file
  python -I intake_list.py --open-only     # full list, held entries left out
  python -I intake_list.py --project DIR   # also scan DIR/.claude/skills/*/INTAKE.md
                                           # and DIR/.claude/INTAKE.md
  python -I intake_list.py --root DIR      # skills root (default: the skills folder
                                           # two levels above this script)
  python -I intake_list.py --no-library    # leave out marketplace library skills
  python -I intake_list.py --trigger N     # open entries in one intake that flag a major pass
  python -I intake_list.py --due-file PATH # write the due-file here instead (tests)

What it reads: `INTAKE.md` in every folder of the skills root, in every library skill, in
each project's `.claude/` and `.claude/skills/*/`, and GLOBAL = ~/.claude/INTAKE.md; each
project's `CLAUDE.md` (size only); ~/.claude/lessons-data/baselines/registry.json if it exists; the
previous due-file. What it writes: the due-file only (default ~/.claude/lessons-data/pass-due.json;
the folder is created when missing). No network, starts no program. With no intake file, no
~/.claude and no registry it still prints the `no intake file:`, `total:` and `due:` lines.

Library skills: every skill in a directory-source plugin marketplace (the source
repo, never ~/.claude/plugins/cache) is scanned too, listed as `<plugin>:<skill>`.
Where they are found is `skill_roots.py` in this folder, shared with the other
scripts. Before it, skills moved into a library vanished from this listing
(about one open entry in five was not shown).

What counts as an entry: a heading line matching `## <year>-...` (an ISO date, year first).
The intake files print their own entry format as a literal `## <date> | ...` line, so a
bare `## ` pattern would overcount by one per file; keying on the year avoids it.

What counts as held: inside an entry, a line that STARTS with the held marker:
`**Held` or `**Still held`, any case (the regex HELD below). The merge pass
writes that marker when it holds an entry back (canonical form `**Held <date>:**`).
A bold line that merely contains the word "held" ("held memos") does not count; that
substring match hid open entries twice. The word must be followed by a date, a colon, a
period or the end of the line, so a bold line that merely starts with the
word, such as `**Held up**`, does not count either.

A `### <title> (<project>, <date>)` heading with a date in it also counts, listed
with the type `###-format` so the pass rewrites it to the entry format: entries
deposited that way were once invisible to this listing. A dated `###` line inside an
entry body would split that entry.

Anything under a heading that is not a dated entry (for example `## Merge log`)
is ignored until the next dated heading, dated `###` lines included, so a dated
sub-heading inside a merge log is not counted. A dated `## ` heading below the
Merge log still counts as an entry, and the full listing ends with a warning per
skill: "N entries below ## Merge log (step 4 moves them above)". It also warns
on dated bullets (`- <date> ...`, `* **<date>...`) before the first entry or
under a non-entry heading other than the Merge log, which this listing cannot
see: "N dated bullets outside entries (rewrite as ## <date> | ... headings)".
--counts prints no warnings, so its format never changes. Headings inside a code
fence are not headings (the entry-format template is fenced).

Entry fields: inside an entry and outside code fences, lines
`status:`, `kind:`, `scope:`, `actor:`, `delivery:`, `recurrence_of:`, `evidence:`,
`triggers:`, `seen:` and `kept:`. Missing or unknown `status` = `current`. `seen` = 1 + the
entries in any scanned intake whose `recurrence_of:` names this entry (same date, and
the first 40 chars of the heading text after the date, case-insensitive, `|` read as a
space; a `recurrence_of:` with a date and no text matches only when one entry carries
that date); an explicit `seen: N` wins when larger. An entry is new-shape when it has a
`status:` line or is dated on or after NEW_SHAPE_FROM (empty by default: every dated
entry is new-shape); old-shape entries are never actionable, and their claim column
keeps field lines in. scan() also counts them per source (`old`, and `old_tf` for tool
facts among them): light_checks.py prints that backlog on its own line.

A one-line bullet `- status: <status> | from: <who> | <claim>` outside code fences and the
Merge log is read as its own entry (kind `bullet`; date = the first date in the line, else the
enclosing entry's, else NEW_SHAPE_FROM, else zeros). Sessions deposit that form now and then;
warnings_of prints a count so a pass rewrites them as headings.

`kept: <date>` (one line per pass that kept the entry as a note) makes an old-shape entry
new-shape, so it leaves the old-shape backlog; a kept entry is actionable only at
`seen` >= 2, and scan() counts `drop_due`: kept twice, `seen` still 1, not provisional
(the next pass drops it).

Actionable (new-shape only): `status: provisional` (even if held); or, when not held and
not `stale` or `superseded`: `seen` >= 2, or a tool fact waiting on a re-run (heading
type or `kind:` in TOOL_FACT_TYPES with no `checked_at` anywhere in the entry).

Projects: every `--project DIR`, plus the cwd when it holds `CLAUDE.md` or
`.claude/INTAKE.md` and is not under ~/.claude, plus every `project:` scope in
~/.claude/lessons-data/baselines/registry.json. Each gets `DIR/.claude/INTAKE.md` (label
`project:<folder>`) and its `.claude/skills/*/INTAKE.md`. Only skill, library,
`--project` skill and GLOBAL intakes count in the `total:` line, so the line
session-wrapup pastes keeps its meaning; the rest print after it with an
`outside total:` line. Per project one line compares CLAUDE.md chars (decoded text) with
its registry baseline. Scopes are keyed by folder name: two projects with the same folder
name share `project:<folder>` and its registry row (rare; rename one or pass --project
explicitly).

The baseline registry is optional and nothing here writes it. Write it by hand (or have
your agent write it) after a pass, as JSON:

  {"scopes": {"project:<folder>": {"path": "<project folder>", "date": "<ISO date>",
                                   "files": {"CLAUDE.md": {"chars": <number>}}},
              "global": {"date": "<ISO date>", "files": {"CLAUDE.md": {"chars": <number>}}}}}

`chars` is the length of the file's decoded text. Without a row a project prints
"no baseline" and its growth signal never fires; a registry that cannot be read counts as
no registry.

Signals (the constants below; a milestone and "the user calls it" are for a person to
judge, no script sees them):
  project  PROVISIONAL_TRIGGER provisional entries, or CLAUDE.md GROWTH_TRIGGER over baseline
  skill    ACTIONABLE_TRIGGER actionable entries in its intake
  global   any provisional entry in GLOBAL, or one elsewhere with `scope: global`
  size     a due scope with more than MAX_TRIGGERED_ROWS actionable entries is "major"
  major    an intake with --trigger open entries is named on the `total:` line (the line
           only; it is not written to the due-file)
Every run writes the due-file atomically (a cache: safe to delete). A due
row whose scope this run did not scan (a project that is not cwd, registered or passed;
library skills under --no-library) is kept unchanged, so one session's run does not
erase another project's flag; `since` carries over while a scope stays due, and keys
written by light_checks.py (`light_checks`, `recommend`) carry over with it.

Output is UTF-8 regardless of console code page; `-I` ignores PYTHONIOENCODING
and an arrow in an entry can crash a legacy-code-page console, so the script
reconfigures stdout itself.

Exit code is always 0; this is a report, not a gate.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # -I drops the script dir
from skill_roots import library_skills

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ENTRY = re.compile(r"^## (2\d{3}-\d{2}-\d{2})\s*(.*)$")
ENTRY3 = re.compile(r"^### (.*?\b(2\d{3}-\d{2}-\d{2})\b.*)$")
HEADING = re.compile(r"^## ")
HELD = re.compile(r"^\*\*(?:still\s+)?held(?=[\s.:]*(\d{4}-|$|[.:]))", re.IGNORECASE)
MERGE_LOG = re.compile(r"^## merge log\b", re.IGNORECASE)
DATED_BULLET = re.compile(r"^\s*[-*]\s+\**\d{4}-\d{2}-\d{2}")
# One-line bullet entry: `- status: provisional | from: <who> | <claim>`.
BULLET_ENTRY = re.compile(r"^\s*[-*]\s+status:\s*([A-Za-z]+)\s*\|(.*)$", re.IGNORECASE)
CLAIM_WIDTH = 96
# Entry field lines; `seen` is accepted as an explicit count.
FIELD = re.compile(r"^(status|kind|scope|actor|delivery|recurrence_of|evidence|triggers|seen|kept):\s*(.*)$",
                   re.IGNORECASE)
DATE = re.compile(r"2\d{3}-\d{2}-\d{2}")

CLAUDE_HOME = Path(os.path.expanduser("~/.claude"))
REGISTRY = CLAUDE_HOME / "lessons-data" / "baselines" / "registry.json"     # optional, hand-written: format in the docstring
DUE_FILE = CLAUDE_HOME / "lessons-data" / "pass-due.json"         # read by light_checks.py

# Cut-over date for notes written before the entry fields existed: entries dated on or after it
# are new-shape even without a `status:` line; older ones without one are the old-shape backlog.
# Empty = no cut-over, every dated entry is new-shape. Set an ISO date (local dates, as entry
# headings carry local dates) only if you adopt the fields with old notes already on file.
NEW_SHAPE_FROM = ""
# Heading types or `kind:` values that are tool facts: actionable until re-run (`checked_at`).
# measurement and trap count here as well as fact.
TOOL_FACT_TYPES = {"fact", "measurement", "trap"}
# Statuses that never make an entry actionable.
DEAD_STATUSES = {"stale", "superseded"}
# Recurrence match length: date plus the first 40 chars of the heading text.
RECURRENCE_KEY_CHARS = 40

PROVISIONAL_TRIGGER = 5      # guess, re-set after three triggered passes: provisional entries per project
GROWTH_TRIGGER = 0.20        # guess, re-set after three triggered passes: project CLAUDE.md chars over baseline
ACTIONABLE_TRIGGER = 5       # guess, re-set after three triggered passes: actionable entries per skill
MAX_TRIGGERED_ROWS = 15      # guess, re-set after three triggered passes: more actionable rows = size "major"


def parse(path: Path, issues: dict | None = None) -> list[dict]:
    """Entries of one intake file. If `issues` is given, it gets `below_log` (dated `## `
    entries after a `## Merge log` heading), `bullets` (dated bullets outside any entry,
    not counting those inside the Merge log) and `bullet_entries` (`- status: ...` bullets,
    read as entries)."""
    text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    entries: list[dict] = []
    cur: dict | None = None
    in_fence = False
    in_other = False      # under a non-entry `## ` heading such as `## Merge log`
    in_log = False        # under `## Merge log` itself (dated text is normal there)
    log_seen = False
    below_log = bullets = bullet_entries = 0

    def new_entry(date: str, kind: str, claim: str, heading: str) -> dict:
        return {"date": date, "kind": kind, "claim": claim, "held": False,
                "heading": heading, "fields": {}, "recurrence": [], "body": [],
                "claim_f": claim, "source": str(path)}

    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        m = None if in_fence else ENTRY.match(line)
        if m:
            below_log += log_seen
            in_log = False
            rest = m.group(2)
            parts = [p.strip() for p in rest.split("|") if p.strip()]
            kind = parts[0] if parts else ""
            # headings without pipes ("## <date> gap: ...") still get a type word
            if not parts and rest.strip():
                kind = rest.strip().split()[0].rstrip(":")
            elif parts and " " in kind:
                kind = kind.split()[0].rstrip(":")
            cur = new_entry(m.group(1), kind[:12], "", rest)
            entries.append(cur)
            in_other = False
            continue
        # HEADING before ENTRY3: a dated ### under `## Merge log` is not an entry
        if not in_fence and HEADING.match(line):
            cur = None
            in_other = True
            in_log = bool(MERGE_LOG.match(line))
            log_seen = log_seen or in_log
            continue
        m3 = None if (in_fence or in_other) else ENTRY3.match(line)
        if m3:
            claim = m3.group(1).strip()
            cur = new_entry(m3.group(2), "###-format", claim, claim.replace(m3.group(2), " ", 1))
            entries.append(cur)
            continue
        mb = None if (in_fence or in_log) else BULLET_ENTRY.match(line)
        if mb:
            rest = mb.group(2)
            parts = rest.split("|", 1)
            if len(parts) == 2 and parts[0].strip().lower().startswith("from:"):
                src_part, claim = parts[0].strip(), parts[1].strip()
            else:
                src_part, claim = "", rest.strip()
            dm = DATE.search(line)
            date = dm.group(0) if dm else (cur["date"] if cur else (NEW_SHAPE_FROM or "0000-00-00"))
            be = new_entry(date, "bullet", claim, line.strip())
            be["fields"]["status"] = mb.group(1)
            if src_part:
                be["fields"]["evidence"] = src_part
            be["body"] = [line]
            be["claim_done"] = be["claim_f_done"] = True
            entries.append(be)
            bullet_entries += 1
            continue                      # cur stays: later lines still belong to the enclosing entry
        if cur is None:
            if not in_fence and not in_log and DATED_BULLET.match(line):
                bullets += 1
            continue
        s = line.strip()
        cur["body"].append(line)
        if HELD.match(s):
            cur["held"] = True
        fm = None if in_fence else FIELD.match(s)
        if fm:
            key, val = fm.group(1).lower(), fm.group(2).strip()
            if key == "recurrence_of":
                cur["recurrence"].append(val)
            cur["fields"].setdefault(key, val)
        # the claim is the first paragraph, joined across hard wraps, up to the display width.
        # `claim` keeps field lines in (old-shape entries); `claim_f` leaves them out and is used
        # only for new-shape entries.
        if s.startswith("```"):
            cur["claim_done"] = True
            cur["claim_f_done"] = True
        elif not s:
            if cur["claim"]:
                cur["claim_done"] = True
            if cur["claim_f"]:
                cur["claim_f_done"] = True
        else:
            if not cur.get("claim_done") and len(cur["claim"]) < CLAIM_WIDTH:
                cur["claim"] = re.sub(r"\s+", " ", (cur["claim"] + " " + s).strip())
            if fm:
                if cur["claim_f"]:
                    cur["claim_f_done"] = True
            elif not cur.get("claim_f_done") and len(cur["claim_f"]) < CLAIM_WIDTH:
                cur["claim_f"] = re.sub(r"\s+", " ", (cur["claim_f"] + " " + s).strip())
    for e in entries:
        finish(e)
    if issues is not None:
        issues.update(below_log=below_log, bullets=bullets, bullet_entries=bullet_entries)
    return entries


def finish(e: dict) -> None:
    """Status, shape, explicit seen and the recurrence key of one parsed entry."""
    f = e["fields"]
    st = (f.get("status", "").split() or [""])[0].strip("`*,.;").lower()
    e["status"] = st if st in {"current", "provisional", "stale", "superseded"} else "current"
    e["kept"] = sum(1 for l in e["body"] if re.match(r"\s*kept:", l, re.IGNORECASE))
    e["new_shape"] = "status" in f or e["date"] >= NEW_SHAPE_FROM or bool(e["kept"])
    if e["new_shape"]:
        # fields-only entries (no free-text line) show their evidence field instead of an empty claim
        e["claim"] = e["claim_f"] or f.get("evidence", "")[:CLAIM_WIDTH]
    m = re.match(r"\d+", f.get("seen", ""))
    e["seen_explicit"] = int(m.group(0)) if m else 0
    e["seen"] = max(1, e["seen_explicit"])
    e["key"] = heading_key(e["heading"])
    e["text"] = "\n".join(e["body"])
    types = {e["kind"].lower()}
    types.add((f.get("kind", "").split() or [""])[0].strip("`*,.;|").lower())
    e["tool_fact"] = bool(types & TOOL_FACT_TYPES) and "checked_at" not in e["text"].lower()


def heading_key(text: str) -> str:
    t = re.sub(r"\s+", " ", text.replace("|", " ").replace("#", " ")).strip().lower()
    return t[:RECURRENCE_KEY_CHARS]


def link_recurrences(all_entries: list[dict]) -> None:
    """seen = 1 + entries whose recurrence_of names this one; explicit seen: N wins if larger."""
    by_date: dict[str, list[dict]] = {}
    for e in all_entries:
        by_date.setdefault(e["date"], []).append(e)
    links: dict[int, int] = {}
    for src in all_entries:
        for val in src["recurrence"]:
            dm = DATE.search(val)
            if not dm:
                continue
            k = heading_key(val[:dm.start()].replace("## ", "") + " " + val[dm.end():])
            cands = [e for e in by_date.get(dm.group(0), []) if e is not src]
            if k:
                hits = [e for e in cands if e["key"] and (e["key"].startswith(k) or k.startswith(e["key"]))]
            else:
                hits = cands if len(cands) == 1 else []
            for e in hits:
                links[id(e)] = links.get(id(e), 0) + 1
    for e in all_entries:
        e["seen"] = max(1 + links.get(id(e), 0), e["seen_explicit"])


def actionable(e: dict) -> bool:
    if not e["new_shape"]:
        return False
    if e["status"] == "provisional":
        return True
    if e["held"] or e["status"] in DEAD_STATUSES:
        return False
    if e["kept"]:
        return e["seen"] >= 2     # a kept tool fact waits on what its note names
    return e["seen"] >= 2 or e["tool_fact"]


def shorten(s: str, width: int = CLAIM_WIDTH) -> str:
    s = s.replace("**", "")
    return s if len(s) <= width else s[: width - 3].rstrip() + "..."


def collect(root: Path, projects: list[Path], library: bool = True) -> tuple[list[tuple[str, Path]], list[str]]:
    found: list[tuple[str, Path]] = []
    missing: list[str] = []
    if root.is_dir():
        for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
            f = d / "INTAKE.md"
            (found if f.is_file() else missing).append((d.name, f) if f.is_file() else d.name)
    if library:
        for sk in library_skills():
            f = sk.path / "INTAKE.md"
            (found if f.is_file() else missing).append((sk.label, f) if f.is_file() else sk.label)
    for proj in projects:
        pr = proj / ".claude" / "skills"
        if pr.is_dir():
            for d in sorted(p for p in pr.iterdir() if p.is_dir() and not p.name.startswith(".")):
                f = d / "INTAKE.md"
                if f.is_file():
                    found.append((f"{proj.name}/{d.name}", f))
    g = CLAUDE_HOME / "INTAKE.md"
    if g.is_file():
        found.append(("GLOBAL", g))
    else:
        missing.append("GLOBAL")
    return found, missing


def _norm(p: Path) -> str:
    return os.path.normcase(str(p.resolve()))


def _posix(p: Path) -> str:
    return p.resolve().as_posix()


def load_registry() -> dict:
    try:
        scopes = json.loads(REGISTRY.read_text(encoding="utf-8")).get("scopes", {})
        return scopes if isinstance(scopes, dict) else {}
    except (OSError, ValueError, AttributeError):
        return {}


def project_list(passed: list[Path], registry: dict) -> list[Path]:
    """--project dirs, then the cwd if it is a project outside ~/.claude, then registered projects."""
    out: list[Path] = []
    seen: set[str] = set()
    cands = list(passed)
    cwd = Path.cwd()
    home = _norm(CLAUDE_HOME)
    if ((cwd / "CLAUDE.md").is_file() or (cwd / ".claude" / "INTAKE.md").is_file()) \
            and not (_norm(cwd) + os.sep).startswith(home + os.sep):
        cands.append(cwd)
    for scope, row in sorted(registry.items()):
        if scope.startswith("project:") and isinstance(row, dict) and row.get("path"):
            cands.append(Path(row["path"]))
    for p in cands:
        if p.is_dir() and _norm(p) not in seen:
            seen.add(_norm(p))
            out.append(p)
    return out


def file_chars(p: Path) -> int | None:
    """Chars of the decoded text, CRLF kept: count a baseline the same way and the two compare."""
    try:
        return len(p.read_bytes().decode("utf-8", errors="replace"))
    except OSError:
        return None


def scan(root: Path, passed: list[Path], library: bool = True) -> dict:
    """Everything the listing, the signals and light_checks.py need. Sources are dicts:
    label, path, in_total (counted in the total line), kind (skill|global|project),
    project (folder Path or None), entries, issues, open, held, prov, act."""
    registry = load_registry()
    found, missing = collect(root, passed, library)
    projects = project_list(passed, registry)
    sources: list[dict] = []
    have: set[str] = set()
    for label, path in found:
        kind = "global" if label == "GLOBAL" else "skill"
        sources.append({"label": label, "path": path, "in_total": True, "kind": kind})
        have.add(_norm(path))
    for proj in projects:
        f = proj / ".claude" / "INTAKE.md"
        if f.is_file() and _norm(f) not in have:
            sources.append({"label": f"project:{proj.name}", "path": f, "in_total": False, "kind": "project"})
            have.add(_norm(f))
        pr = proj / ".claude" / "skills"
        if pr.is_dir():
            for d in sorted(p for p in pr.iterdir() if p.is_dir() and not p.name.startswith(".")):
                f = d / "INTAKE.md"
                if f.is_file() and _norm(f) not in have:
                    sources.append({"label": f"{proj.name}/{d.name}", "path": f, "in_total": False, "kind": "skill"})
                    have.add(_norm(f))
    # .claude only: a project folder may hold other repos (a plugin library too), whose intakes are not its own
    pnorm = [(_norm(p / ".claude") + os.sep, p) for p in projects]
    for s in sources:
        s["issues"] = {}
        s["entries"] = parse(s["path"], s["issues"])
        sp = _norm(s["path"])
        s["project"] = next((p for pre, p in pnorm if sp.startswith(pre)), None)
    link_recurrences([e for s in sources for e in s["entries"]])
    for s in sources:
        es = s["entries"]
        s["held"] = sum(e["held"] for e in es)
        s["open"] = len(es) - s["held"]
        s["prov"] = sum(e["status"] == "provisional" for e in es)
        s["act"] = sum(actionable(e) for e in es)
        old = [e for e in es if not e["new_shape"] and not e["held"] and e["status"] not in DEAD_STATUSES]
        s["old"] = len(old)                              # old-shape backlog: never actionable, still open
        s["old_tf"] = sum(e["tool_fact"] for e in old)   # of those, tool facts waiting on a re-run
        # kept twice with seen still 1 and not provisional: the next pass drops them
        s["drop_due"] = sum(1 for e in es if e["kept"] >= 2 and e["seen"] < 2 and e["status"] != "provisional")
    return {"sources": sources, "missing": missing, "projects": projects, "registry": registry}


def growth(proj: Path, registry: dict) -> dict:
    """CLAUDE.md chars now vs the registry baseline of project:<folder>."""
    now = file_chars(proj / "CLAUDE.md")
    row = registry.get(f"project:{proj.name}") or {}
    try:
        base = ((row.get("files") or {}).get("CLAUDE.md") or {}).get("chars")
    except AttributeError:      # a hand-written row of the wrong shape counts as no baseline
        row, base = {}, None
    if isinstance(base, bool) or not isinstance(base, (int, float)):
        base = None
    g = {"name": proj.name, "chars": now, "base": base, "date": row.get("date"), "ratio": None}
    if now is not None and base:
        g["ratio"] = (now - base) / base
    return g


def growth_line(g: dict) -> str:
    if g["chars"] is None:
        return f"project:{g['name']}: no CLAUDE.md"
    head = f"project:{g['name']}: CLAUDE.md {g['chars']} chars, "
    if g["ratio"] is None:
        return head + "no baseline"
    return head + f"baseline {g['base']} ({g['date']}), {round(g['ratio'] * 100):+d}%"


def global_scope_provisional(model: dict) -> list[dict]:
    """Provisional entries outside GLOBAL whose `scope:` says global (they fire the global pass)."""
    return [e for s in model["sources"] if s["kind"] != "global" for e in s["entries"]
            if e["status"] == "provisional"
            and (e["fields"].get("scope", "").split() or [""])[0].strip("`*,.;").lower() == "global"]


def compute_due(model: dict) -> tuple[list[dict], set[str]]:
    """Due rows for the scopes this run scanned, and the set of scanned scope names."""
    rows: list[dict] = []
    scanned: set[str] = {"global"}
    srcs = model["sources"]

    def size(n_act: int) -> str:
        return "major" if n_act > MAX_TRIGGERED_ROWS else "triggered"

    for proj in model["projects"]:
        scope = f"project:{proj.name}"
        scanned.add(scope)
        mine = [s for s in srcs if s["project"] is proj]
        prov = sum(s["prov"] for s in mine)
        act = sum(s["act"] for s in mine)
        reasons = []
        if prov >= PROVISIONAL_TRIGGER:
            reasons.append(f"{prov} provisional (>= {PROVISIONAL_TRIGGER})")
        g = growth(proj, model["registry"])
        if g["ratio"] is not None and g["ratio"] >= GROWTH_TRIGGER:
            reasons.append(f"CLAUDE.md {round(g['ratio'] * 100):+d}% over baseline {g['date']}")
        if reasons:
            rows.append({"scope": scope, "path": _posix(proj), "size": size(act), "reasons": reasons,
                         "actionable": act, "provisional": prov})
    for s in srcs:
        if s["kind"] != "skill":
            continue
        scope = f"skill:{s['label']}"
        scanned.add(scope)
        if s["act"] >= ACTIONABLE_TRIGGER:
            rows.append({"scope": scope, "path": _posix(s["path"].parent), "size": size(s["act"]),
                         "reasons": [f"{s['act']} actionable (>= {ACTIONABLE_TRIGGER})"],
                         "actionable": s["act"], "provisional": s["prov"]})
    g_src = [s for s in srcs if s["kind"] == "global"]
    g_prov = sum(s["prov"] for s in g_src)
    g_act = sum(s["act"] for s in g_src)
    elsewhere = global_scope_provisional(model)
    reasons = []
    if g_prov:
        reasons.append(f"{g_prov} provisional in GLOBAL")
    if elsewhere:
        reasons.append(f"{len(elsewhere)} provisional with scope: global outside GLOBAL")
    if reasons:
        n_act = g_act + len(elsewhere)
        rows.append({"scope": "global", "path": _posix(CLAUDE_HOME), "size": size(n_act),
                     "reasons": reasons, "actionable": n_act, "provisional": g_prov + len(elsewhere)})
    return rows, scanned


def read_due(due_file: Path = DUE_FILE) -> dict:
    try:
        doc = json.loads(due_file.read_text(encoding="utf-8"))
        return doc if isinstance(doc, dict) else {}
    except (OSError, ValueError):
        return {}


def write_json_atomic(path: Path, doc: dict) -> str | None:
    """Write a unique tmp file (two runs never share one), then os.replace. Returns an error
    string, or None."""
    tmp = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1)
        os.replace(tmp, path)
        return None
    except OSError as ex:
        if tmp:
            try:
                os.unlink(tmp)
            except OSError:
                pass
        return str(ex)


def write_due(rows: list[dict], scanned: set[str], due_file: Path) -> list[dict]:
    """Merge with the previous file and write it atomically. Returns the rows written.
    Any error: one warning line, carry on."""
    prev = read_due(due_file)
    prev_due = prev.get("due")
    prev_rows = {r["scope"]: r for r in (prev_due if isinstance(prev_due, list) else [])
                 if isinstance(r, dict) and "scope" in r}
    today = datetime.date.today().isoformat()
    out: list[dict] = []
    for r in rows:
        old = prev_rows.get(r["scope"], {})
        merged = dict(old)        # keeps light_checks.py's keys while the scope stays due
        merged.update(r)
        merged["since"] = old.get("since", today)
        out.append(merged)
    for scope, old in prev_rows.items():
        if scope not in scanned:
            out.append(old)       # not scanned this run: another session's flag stays
    doc = {"generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "thresholds": {"provisional": PROVISIONAL_TRIGGER, "growth": GROWTH_TRIGGER,
                          "actionable": ACTIONABLE_TRIGGER, "max_triggered_rows": MAX_TRIGGERED_ROWS},
           "due": out}
    err = write_json_atomic(due_file, doc)
    if err:
        print(f"WARNING {due_file.name} not written: {err}")
    return out


def due_line(rows: list[dict]) -> str:
    if not rows:
        return "due: none"
    return "due: " + "; ".join(f"{r['scope']} ({', '.join(r.get('reasons', []))})" for r in rows)


def print_block(s: dict, open_only: bool, counts: bool) -> None:
    name, entries = s["label"], s["entries"]
    if not entries:
        print(f"{name}: 0 open" if counts else f"## {name}: 0 open")
        if not counts:
            print()
        return
    head = f"{name}: {s['open']} open" + (f", {s['held']} held" if s["held"] else "")
    if counts:
        print(head)
        return
    extra = (f", {s['prov']} provisional" if s["prov"] else "") + (f", {s['act']} actionable" if s["act"] else "")
    print(f"## {head}{extra}")
    for i, e in enumerate(entries, 1):
        if open_only and e["held"]:
            continue
        state = "held" if e["held"] else ("prov" if e["status"] == "provisional" else "open")
        print(f"{i:>3}. {e['date']}  {state:<4}  {e['kind']:<12} {shorten(e['claim'])}")
    print()


def warnings_of(s: dict) -> list[str]:
    w = []
    if s["issues"]["below_log"]:
        w.append(f"WARNING {s['label']}: {s['issues']['below_log']} entries below ## Merge log "
                 "(step 4 moves them above)")
    if s["issues"].get("bullet_entries"):
        w.append(f"WARNING {s['label']}: {s['issues']['bullet_entries']} bullet-form entries "
                 "(read; a pass rewrites them as ## headings)")
    if s["issues"]["bullets"]:
        w.append(f"WARNING {s['label']}: {s['issues']['bullets']} dated bullets outside entries "
                 "(rewrite as ## <date> | ... headings)")
    return w


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--counts", action="store_true", help="counts only, one line per skill")
    ap.add_argument("--open-only", action="store_true", help="leave held entries out of the list")
    ap.add_argument("--project", action="append", default=[], metavar="DIR",
                    help="also scan DIR/.claude/skills/*/INTAKE.md and DIR/.claude/INTAKE.md (repeatable)")
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]),
                    help="skills root (default: two levels above this script)")
    ap.add_argument("--no-library", action="store_true",
                    help="leave out skills in directory-source plugin marketplaces")
    # the tail of the total line carries the Major signal
    ap.add_argument("--trigger", type=int, default=40, help="open entries that flag a major pass (guess, re-set after three triggered passes)")
    ap.add_argument("--due-file", default=str(DUE_FILE), help="where to write the due-file (tests)")
    a = ap.parse_args()

    model = scan(Path(a.root), [Path(p) for p in a.project], not a.no_library)
    total_open = total_held = 0
    flagged: list[str] = []
    warns: list[str] = []
    old = [s for s in model["sources"] if s["in_total"]]   # the sources the total line counts
    extra = [s for s in model["sources"] if not s["in_total"]]
    for s in old:
        warns += warnings_of(s)
        print_block(s, a.open_only, a.counts)
        if s["entries"]:
            total_open += s["open"]
            total_held += s["held"]
            if s["open"] >= a.trigger:
                flagged.append(s["label"])
    if model["missing"]:
        print("no intake file: " + ", ".join(model["missing"]))
    line = f"total: {total_open} open, {total_held} held"
    if flagged:
        line += f". At or past {a.trigger} open: {', '.join(flagged)}"
    print(line)
    # ---- everything below prints after the total line, so the pasted shape above never moves ----
    if extra:
        if not a.counts:
            print()
        for s in extra:
            warns += warnings_of(s)
            print_block(s, a.open_only, a.counts)
        print(f"outside total: {sum(s['open'] for s in extra)} open, {sum(s['held'] for s in extra)} held "
              f"({len(extra)} project intakes)")
    for proj in model["projects"]:
        print(growth_line(growth(proj, model["registry"])))
    rows, scanned = compute_due(model)
    written = write_due(rows, scanned, Path(a.due_file))
    print(due_line(written))
    if warns and not a.counts:   # --counts prints no warnings: session-wrapup pastes it
        print()
        print("\n".join(warns))
    return 0


if __name__ == "__main__":
    sys.exit(main())
