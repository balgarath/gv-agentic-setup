#!/usr/bin/env python
"""reach_audit.py - did subagents actually reach the skills and reference files written for them?

Run:  python -I reach_audit.py SESSION_OR_PATH [...] [--skill NAME ...] [--grep REGEX ...] [--json]
      python -I reach_audit.py --project <slug> --since <date> --skill <name>

Inputs: a session id (or unique prefix), a path to <session>.jsonl, or a session directory.
Subagents are read from <projects>/<slug>/<session>/subagents/agent-*.jsonl (+ .meta.json for
agentType and model). Stdlib only, read-only.

Per subagent: agentType, model, turns, base tokens (input + cache_creation + cache_read of the
FIRST assistant usage record), total input tokens (sum over distinct API calls), skills loaded
(Skill tool calls, plus "Base directory for this skill" bodies injected before the first assistant
turn = preloaded), skill files touched (Read tool, or a skills\\<name>\\ path inside a Bash or
PowerShell command), and for each whether the dispatch prompt (first user message) named it.
A file counts as prompted if its basename or relative path appears in the prompt; a skill if its
name appears in the prompt. Everything else is self-initiated.

Skill names are compared bare: a Skill call for `my-plugin:chart-style` and a read under
<library repo>/plugins/my-plugin/skills/chart-style/ both count as `chart-style`. --skill takes
a bare or namespaced name; the unread-files list reads that skill's folder wherever skill_roots.py
finds it (personal skills, or a directory-source marketplace's source repo, never plugins/cache).

Limits: "prompted" is a text match, not intent. Turns are distinct assistant message ids with a
usage record. Interrupted agents with under 3 turns are kept but flagged. --grep keeps only
subagents whose dispatch prompt or tool-call inputs (not results, not skill bodies) match any REGEX (case-insensitive), e.g. --grep "chart|plot".
File paths are compared and printed with backslashes on every system, so a read of
skills/<name>/references/guide.md and the file on disk meet as references\\guide.md.

Only the ~/.claude/projects layout is read for transcripts. It also reads the skill folders in ~/.claude/skills and, through skill_roots.py, ~/.claude/plugins/known_marketplaces.json, ~/.claude/settings.json and the marketplace folders they name (read-only). When no session with a subagents folder matches
(unknown project, unknown id, nothing since --since) the script prints "no transcripts found
under ..." to stderr and exits non-zero, so an empty table is never a result.

Read the output before sharing it: it quotes skill and file names from your sessions, and
--json adds each subagent's full task description. The script writes nothing and sends nothing.
"""
import argparse, glob, json, os, re, statistics, sys, datetime

sys.dont_write_bytecode = True   # read-only: leave no __pycache__ beside the scripts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I drops the script dir
from skill_roots import find_skill

PROJECTS = os.path.join(os.path.expanduser("~"), ".claude", "projects")
SKILLS_GLOBAL = os.path.join(os.path.expanduser("~"), ".claude", "skills")
PATH_RE = re.compile(r"skills[\\/]+([A-Za-z0-9_.:-]+)[\\/]+([^\s\"'`<>|;)]+)")
BASE_RE = re.compile(r"Base directory for this skill:\s*(.+)")


def find_sessions(args):
    out = []
    for a in args.sessions:
        if os.path.isfile(a) and a.endswith(".jsonl"):
            out.append(a[:-6]); continue
        if os.path.isdir(a):
            out.append(a); continue
        hits = glob.glob(os.path.join(PROJECTS, "*", a + "*"))
        hits = sorted({h[:-6] if h.endswith(".jsonl") else h for h in hits})
        if not hits:
            print("no session matches %s" % a, file=sys.stderr)
        out.extend(hits)
    if args.project:
        since = datetime.datetime.fromisoformat(args.since).timestamp() if args.since else 0
        for f in glob.glob(os.path.join(PROJECTS, args.project, "*.jsonl")):
            if os.path.getmtime(f) >= since:
                out.append(f[:-6])
    seen, res = set(), []
    for s in out:
        if s not in seen and os.path.isdir(os.path.join(s, "subagents")):
            seen.add(s); res.append(s)
    return res


def text_of(c):
    if isinstance(c, str):
        return c
    parts = []
    for b in c or []:
        if isinstance(b, dict):
            if b.get("type") == "text":
                parts.append(b.get("text", ""))
            elif b.get("type") == "tool_result":
                parts.append(text_of(b.get("content")))
    return "\n".join(parts)


def norm(p):
    return p.replace("\\\\", "\\").replace("/", "\\")


def parse_agent(path):
    aid = os.path.basename(path)[6:-6]
    try:
        meta = json.load(open(path[:-6] + ".meta.json", encoding="utf8"))
    except Exception:
        meta = {}
    seen, usage_first, tot, turns = set(), None, 0, 0
    prompt, skills, files, raw = None, {}, {}, []
    first_assistant = False
    pending_skill = set()
    for line in open(path, encoding="utf8", errors="replace"):
        try:
            d = json.loads(line)
        except Exception:
            continue
        t = d.get("type")
        if t in ("api-request-blob", "attachment", "prompt_snapshot"):
            continue
        m = d.get("message")
        if not m:
            continue
        c = m.get("content")
        if t == "user":
            if prompt is None:
                prompt = text_of(c); raw.append(prompt); continue
            for mm in BASE_RE.finditer(text_of(c)):
                p = norm(mm.group(1).strip()).rstrip("\\")
                name = p.split("\\")[-1]
                if name not in skills:
                    skills[name] = "preload" if not first_assistant else "tool"
        elif t == "assistant":
            first_assistant = True
            if isinstance(c, list):
                for b in c:
                    if b.get("type") != "tool_use":
                        continue
                    inp, nm = b.get("input") or {}, b.get("name")
                    raw.append(json.dumps(inp))
                    if nm == "Skill":
                        s = str(inp.get("skill", "")).strip().lstrip("/").split(":")[-1]
                        skills[s] = "tool"
                    blob = inp.get("file_path") or inp.get("command") or inp.get("path") or ""
                    if nm == "Read" or nm in ("Bash", "PowerShell", "Grep", "Glob"):
                        for mm in PATH_RE.finditer(norm(blob) if nm == "Read" else blob):
                            sk, rel = mm.group(1), norm(mm.group(2)).rstrip(".,")
                            if "*" not in rel and "?" not in rel and not rel.endswith("\\") and "." in rel.split("\\")[-1]:
                                files.setdefault((sk, rel), nm)
            mid, u = m.get("id"), m.get("usage")
            if u and mid not in seen:
                seen.add(mid); turns += 1
                tin = (u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                       + u.get("cache_read_input_tokens", 0))
                tot += tin
                if usage_first is None:
                    usage_first = tin
    prompt = prompt or ""
    pl = norm(prompt).lower()
    rows_files = []
    for (sk, rel), via in sorted(files.items()):
        base = rel.split("\\")[-1].lower()
        rows_files.append(dict(skill=sk, file=rel, via=via,
                               prompted=(base in pl or rel.lower() in pl)))
    rows_sk = [dict(skill=s, how=h, prompted=(s.lower() in pl)) for s, h in sorted(skills.items())]
    return dict(agent=aid, agentType=meta.get("agentType") or "?", model=meta.get("model") or "?",
                desc=meta.get("description", ""), turns=turns, base=usage_first or 0, total_input=tot,
                skills=rows_sk, files=rows_files, short=turns < 3, _raw=" ".join(raw))


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return 0
    return xs[min(len(xs) - 1, int(round(q * (len(xs) - 1))))]


def disk_files(skill):
    found = find_skill(skill)
    root = str(found.path) if found else os.path.join(SKILLS_GLOBAL, skill.split(":")[-1])
    res = []
    for f in glob.glob(os.path.join(root, "**", "*.md"), recursive=True):
        res.append(norm(os.path.relpath(f, root)))   # same separator as the read paths in parse_agent
    return sorted(res)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sessions", nargs="*")
    ap.add_argument("--project")
    ap.add_argument("--since")
    ap.add_argument("--skill", action="append", default=[])
    ap.add_argument("--grep", action="append", default=[])
    ap.add_argument("--split-skill", action="append", default=[],
                    help="split agentType groups by whether this skill was loaded, e.g. pdf-tools")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    sessions = find_sessions(args)
    if not sessions:
        sys.exit("no transcripts found under %s (sessions with a subagents folder%s)" % (
            os.path.join(PROJECTS, args.project) if args.project else PROJECTS,
            " since " + args.since if args.since else ""))
    gre = re.compile("|".join(args.grep), re.I) if args.grep else None
    agents = []
    for s in sessions:
        for f in sorted(glob.glob(os.path.join(s, "subagents", "agent-*.jsonl"))):
            a = parse_agent(f)
            if gre and not gre.search(a["_raw"]):
                continue
            a["session"] = os.path.basename(s)[:8]
            del a["_raw"]
            agents.append(a)
    asked = {s.split(":")[-1]: s for s in args.skill}   # bare name -> name as given
    focus = set(asked)
    if focus:
        for a in agents:
            a["skills"] = [x for x in a["skills"] if x["skill"] in focus]
            a["files"] = [x for x in a["files"] if x["skill"] in focus]
    n = len(agents)
    # summaries
    sk_load, sk_prompted, file_read, file_prompted = {}, {}, {}, {}
    for a in agents:
        for x in a["skills"]:
            sk_load[x["skill"]] = sk_load.get(x["skill"], 0) + 1
            if x["prompted"]:
                sk_prompted[x["skill"]] = sk_prompted.get(x["skill"], 0) + 1
        for x in a["files"]:
            k = (x["skill"], x["file"])
            file_read[k] = file_read.get(k, 0) + 1
            if x["prompted"]:
                file_prompted[k] = file_prompted.get(k, 0) + 1
    by_type = {}
    for a in agents:
        key = a["agentType"] + "".join(" +" + k for k in args.split_skill
                                       if any(x["skill"] == k for x in a["skills"]))
        a["group"] = key
        by_type.setdefault(key, []).append(a)
    summary = dict(
        agents=n, sessions=[os.path.basename(s)[:8] for s in sessions],
        skill_load={k: dict(agents=v, rate=round(v / n, 3) if n else 0, prompted=sk_prompted.get(k, 0),
                            self_initiated=v - sk_prompted.get(k, 0)) for k, v in sorted(sk_load.items())},
        file_read={"%s\\%s" % k: dict(agents=v, rate=round(v / n, 3) if n else 0, prompted=file_prompted.get(k, 0),
                                      self_initiated=v - file_prompted.get(k, 0)) for k, v in sorted(file_read.items())},
        base_by_type={t: dict(n=len(v), median=int(statistics.median([x["base"] for x in v])),
                              p90=pct([x["base"] for x in v], 0.9),
                              median_turns=int(statistics.median([x["turns"] for x in v])))
                      for t, v in sorted(by_type.items())},
        skill_by_type={t: {} for t in by_type},
    )
    for t, v in by_type.items():
        for a in v:
            for x in a["skills"]:
                summary["skill_by_type"][t][x["skill"]] = summary["skill_by_type"][t].get(x["skill"], 0) + 1
    summary["files_by_type"] = {}
    for t, v in by_type.items():
        for a in v:
            for x in a["files"]:
                k = x["skill"] + "\\" + x["file"]
                g = summary["files_by_type"].setdefault(t, {})
                g[k] = g.get(k, 0) + 1
    unread = {}
    for sk in focus:
        for rel in disk_files(asked[sk]):
            if (sk, rel) not in file_read:
                unread.setdefault(sk, []).append(rel)
    summary["unread_files"] = unread
    if args.json:
        print(json.dumps(dict(summary=summary, agents=agents), indent=1))
        return
    sys.stdout.reconfigure(encoding="utf8")
    out = []
    out.append("# reach_audit: %d subagents, sessions %s%s\n" % (n, ", ".join(summary["sessions"]),
               ("; skills " + ", ".join(sorted(focus))) if focus else ""))
    out.append("| agent | type | model | turns | base tok | total input | skills loaded (P=prompted, S=self, pre=preloaded) | skill files read (P/S) |")
    out.append("|---|---|---|---|---|---|---|---|")
    for a in agents:
        sks = ", ".join("%s[%s%s]" % (x["skill"], "P" if x["prompted"] else "S", ",pre" if x["how"] == "preload" else "")
                        for x in a["skills"]) or "-"
        fls = ", ".join("%s\\%s[%s]" % (x["skill"], x["file"], "P" if x["prompted"] else "S") for x in a["files"]) or "-"
        out.append("| %s%s | %s | %s | %d | %d | %d | %s | %s |" % (a["agent"][:8], "*" if a["short"] else "", a["agentType"],
                   a["model"], a["turns"], a["base"], a["total_input"], sks, fls))
    out.append("\n(* = under 3 turns, probably interrupted)\n")
    out.append("## Skill load rate (of %d agents)\n" % n)
    out.append("| skill | loaded | rate | prompted | self-initiated |\n|---|---|---|---|---|")
    for k, v in summary["skill_load"].items():
        out.append("| %s | %d | %.0f%% | %d | %d |" % (k, v["agents"], 100 * v["rate"], v["prompted"], v["self_initiated"]))
    out.append("\n## Skill files read\n")
    out.append("| file | agents | rate | prompted | self-initiated |\n|---|---|---|---|---|")
    for k, v in summary["file_read"].items():
        out.append("| %s | %d | %.0f%% | %d | %d |" % (k, v["agents"], 100 * v["rate"], v["prompted"], v["self_initiated"]))
    if unread:
        out.append("\n## Files on disk never read\n")
        for sk, fl in unread.items():
            out.append("- %s: %s" % (sk, ", ".join(fl)))
    out.append("\n## Base tokens and skill loads per agentType\n")
    out.append("| agentType | n | median base | p90 base | median turns | skills loaded (count) |\n|---|---|---|---|---|---|")
    for t, v in summary["base_by_type"].items():
        sk = ", ".join("%s %d" % (k, c) for k, c in sorted(summary["skill_by_type"][t].items(), key=lambda kv: -kv[1])) or "-"
        out.append("| %s | %d | %d | %d | %d | %s |" % (t, v["n"], v["median"], v["p90"], v["median_turns"], sk))
    out.append("\n## Files read per group (count of agents)\n")
    for t, v in by_type.items():
        fb = summary["files_by_type"].get(t, {})
        out.append("- %s (n=%d): %s" % (t, len(v), ", ".join(
            "%s %d" % (k, c) for k, c in sorted(fb.items(), key=lambda kv: -kv[1])) or "none"))
    print("\n".join(out))


if __name__ == "__main__":
    main()
