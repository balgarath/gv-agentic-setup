#!/usr/bin/env python
"""context_audit.py - what did each session and subagent start with, and was it enough?

Run:  python -I context_audit.py --project <slug> --since <date>
      python -I context_audit.py --project <slug> --since <date> --agent-type reviewer --agent-type worker
      python -I context_audit.py <session id or prefix> [...] [--all] [--json]
      python -I context_audit.py --track [--project <slug|path>] <main session uuid> [...]
      python -I context_audit.py --track --baseline --project <slug|path> [--since <date>] [--type <agent type>]
      python -I context_audit.py --peaks --project a,b,... [--since <date>]

--track: one row per subagent of the
given main sessions (or, with --baseline, every subagent in --project since --since): agent type,
task, start/peak context, model turns, tool calls, wall minutes (first to last record), skills
(Skill calls + SKILL.md reads + the hand-back's 'skills loaded:' line), counted commands (Bash or
PowerShell calls containing the --count-cmd substring, for one command you want counted per
dispatch; 0 when it is not given), image
views, Write vs Edit input chars, and median seconds per model turn by context bucket (<100K,
100-200K, 200-300K, >300K; gaps over 15 min skipped), then the pooled median per bucket. The uuid
is the harness session id (transcript name), not the desktop local_ id; without --project all
projects are searched.
--peaks: per agent type across the --project slugs (required, comma list): n, median start,
median/p90/max peak, median usage records, then the 12 largest peaks.

Reads ~/.claude/projects/<slug>/<session>.jsonl (main threads) and <session>/subagents/agent-*.jsonl
(+ .meta.json for agentType, .prefix.json for tool count and system chars). Stdlib only, read-only.
Reuses reach_audit.py (same folder) for turns, base, total input, skills loaded and skill files read.

Per agent, from the records before its first assistant turn:
  base        first API call's input + cache_creation + cache_read tokens (MEASURED)
  split       chars/4 estimates (HEURISTIC; chars/4 undercounts paths and code) of each attachment:
              CLAUDE.md files by type (User = global, Project, Local), AutoMem (MEMORY.md index),
              skill listing, MCP server instructions, agent listing, deferred-tool lists, preloaded
              skill bodies, the dispatch prompt; "tools+harness" is base minus all of those
              (INFERRED: mostly tool schemas, plus system prompt and residual estimate error)
  turns, total input, base x turns share of input (an upper-ish estimate of re-reading the base)
  preloads    `skills:` named in the agent file (<cwd>/.claude/agents, then ~/.claude/agents)
              and whether each body arrived before the first turn (sufficiency check c)
  dispatch-named files read / self-initiated reads (any Read path whose basename is in the prompt)
  hand-back   chars of the SubagentHandback message (else the last assistant text) and the
              status word: the first one opening a line (after markup or "Status:"), else the
              first in its first 300 chars, else after "STATUS:" (DONE, DONE_WITH_CONCERNS,
              NEEDS_CONTEXT, BLOCKED); "-" when the agent used none
Per main session additionally: hook output injected by event (count, chars) and hook errors by
event with the failing command's first 80 chars (channel health: a relative-path hook fails on
every prompt once the shell cwd moves). When the transcript does not record the
command, the row reads "(command not recorded)"; tying those errors to a particular hook is
INFERRED from timing and event, not read from the record.
Skills invoked: Skill tool calls (main threads and subagents) and preloads, counted per type.

Summary columns: every split key has a column (global, project and other CLAUDE.md, MEMORY.md,
skill listing, MCP instructions, agent listing, deferred tools, preloads, dispatch,
tools+harness), so one agent's columns sum to its base. The summary prints medians, and a sum
of medians is not the median of sums, so a summary row only roughly sums to its median base.

--since filters by file modification time (a date, or an ISO time); hook injections, errors and blocks
are also filtered by their own record timestamp, because the desktop app appends metadata lines to old
transcripts, so a recent mtime does not mean recent activity (seen: old transcripts with fresh mtimes). --agent-type keeps only those
types (main threads are always "main"); a type whose tool count changed inside the window is split
by tool count, so a trim shows as two rows. --all prints every agent row; default is the per-type
summary plus the 15 agents with the largest total input. Limits: text matching for "named in the
prompt"; the split is per first request only, so later skill loads and reads are not in it.

Only the ~/.claude/projects layout is read for transcripts. It also reads agent files: <cwd named in a transcript>/.claude/agents and ~/.claude/agents (read-only). When nothing matches (unknown project, no session
with that id, nothing since --since, nothing left after the filters) every mode prints
"no transcripts found under ..." to stderr and exits non-zero, so an empty table is never a result.

Read the output before sharing it: it quotes the first 80 chars of failing hook commands and the
first 40 chars of task descriptions from your sessions, and --json adds working folders. A secret
typed into a hook command would be printed. The script writes nothing and sends nothing.
"""
import argparse, datetime, glob, json, os, re, statistics, sys

sys.dont_write_bytecode = True   # read-only: leave no __pycache__ beside the scripts
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reach_audit as ra

HOME = os.path.expanduser("~")
PROJECTS = os.path.join(HOME, ".claude", "projects")
STATUS_RE = re.compile(r"\b(DONE_WITH_CONCERNS|NEEDS_CONTEXT|BLOCKED|DONE)\b")
# the status word opening a line, e.g. "**DONE_WITH_CONCERNS.** I built..." or "Status: DONE (...)".
# The first such line wins, so a bullet like "- DONE: step 1" above the real status would be read as DONE;
# right on every hand-back it was checked against (observed, on a sample of real hand-backs).
LINE_STATUS_RE = re.compile(r"(?m)^\W*(?:(?i:status):\W*)?(DONE_WITH_CONCERNS|NEEDS_CONTEXT|BLOCKED|DONE)\b")
SKILL_NAME_RE = re.compile(r"^[A-Za-z0-9_.-]+(?::[A-Za-z0-9_.-]+)?$")
ATT_KEYS = ("skill_listing", "mcp_instructions_delta", "agent_listing_delta",
            "deferred_tools_delta", "deferred_tools_record")


def jlines(path):
    with open(path, encoding="utf8", errors="replace") as fh:
        for line in fh:
            try:
                yield json.loads(line)
            except Exception:
                continue


def att_chars(a):
    t = a.get("type")
    if t == "skill_listing":
        return len(a.get("content") or "")
    if t == "mcp_instructions_delta":
        return sum(len(b) for b in a.get("addedBlocks") or [])
    if t == "agent_listing_delta":
        return sum(len(b) for b in a.get("addedLines") or [])
    return len(json.dumps(a))


def hook_text(a):
    c = a.get("content")
    if isinstance(c, list):
        return "\n".join(str(x) for x in c)
    return str(c or "")


def agent_file_preloads(cwd, agent_type):
    for root in ([os.path.join(cwd, ".claude", "agents")] if cwd else []) + [os.path.join(HOME, ".claude", "agents")]:
        f = os.path.join(root, agent_type + ".md")
        if os.path.isfile(f):
            head = open(f, encoding="utf8", errors="replace").read().split("---")
            fm = head[1] if len(head) > 2 else ""
            # [ \t]*, not \s*: \s* crossed the newline of a YAML block list and read
            # "- name" as one inline value (seen in one agent file).
            m = re.search(r"^skills:[ \t]*(.*)$", fm, re.M)
            if not m:
                return f, []
            val = m.group(1).strip().strip("[]")
            if val:
                return f, [s.strip().strip("'\"") for s in val.split(",") if s.strip()]
            # Block list: only the "- name" lines directly under skills:, up to the next key.
            out = []
            for line in fm[m.end():].lstrip("\r\n").splitlines():
                b = re.match(r"^[ \t]*-[ \t]*(\S+)", line)
                if not b:
                    break
                out.append(b.group(1).strip("'\""))
            return f, out
    return None, []


def split_pass(path, sidechain):
    """Attachment sizes before the first assistant turn, plus hooks, hand-back and cwd."""
    sp = {"claude_md": {}, "att": {}, "preload": {}, "dispatch": 0}
    hooks, herr = {}, {}
    first_asst, prompt_seen, cwd, handback, last_text = False, False, None, None, ""
    for d in jlines(path):
        if d.get("isSidechain", sidechain) != sidechain:
            continue
        cwd = cwd or d.get("cwd")
        t = d.get("type")
        if t == "attachment":
            a = d.get("attachment") or {}
            at = a.get("type", "")
            if at.startswith("hook_"):
                ev = a.get("hookEvent") or a.get("hookName") or "?"
                ts = d.get("timestamp") or ""
                if SINCE_ISO and ts and ts < SINCE_ISO:
                    continue  # old event in a file the app rewrote later (mtime is not activity)
                if at in ("hook_success", "hook_additional_context"):
                    txt = hook_text(a)
                    if txt.strip():
                        h = hooks.setdefault(ev, [0, 0]); h[0] += 1; h[1] += len(txt)
                elif "error" in at:
                    be = a.get("blockingError") if isinstance(a.get("blockingError"), dict) else {}
                    cmd = a.get("command") or be.get("command") or ""
                    if cmd in ("", "command hook 1", "command hook"):
                        cmd = "(command not recorded)"
                    kind = "block" if at == "hook_blocking_error" else "error"
                    key = (ev, kind, cmd[:80], a.get("exitCode"))
                    x = herr.setdefault(key, [0, ""]); x[0] += 1; x[1] = max(x[1], ts)
                continue
            if first_asst:
                continue
            if at == "instructions":
                for f in a.get("files") or []:
                    k = f.get("type") or "?"
                    sp["claude_md"][k] = sp["claude_md"].get(k, 0) + len(f.get("content") or "")
            elif at in ATT_KEYS:
                sp["att"][at] = sp["att"].get(at, 0) + att_chars(a)
            continue
        m = d.get("message")
        if not isinstance(m, dict):
            continue
        if t == "user" and not first_asst:
            txt = ra.text_of(m.get("content"))
            mm = ra.BASE_RE.search(txt)
            if mm:
                name = ra.norm(mm.group(1).strip()).rstrip("\\").split("\\")[-1]
                sp["preload"][name] = sp["preload"].get(name, 0) + len(txt)
            elif not prompt_seen:
                prompt_seen = True; sp["dispatch"] = len(txt)
        elif t == "assistant":
            first_asst = True
            c = m.get("content")
            if isinstance(c, list):
                for b in c:
                    if b.get("type") == "tool_use" and b.get("name") == "SubagentHandback":
                        handback = (b.get("input") or {}).get("message") or ""
                    elif b.get("type") == "text" and b.get("text", "").strip():
                        last_text = b["text"]
    hb = handback if handback is not None else last_text
    hb = hb or ""
    st = (LINE_STATUS_RE.search(hb) or STATUS_RE.search(hb[:300])
          or re.search(r"STATUS:\W*" + STATUS_RE.pattern, hb))
    return sp, hooks, herr, cwd, len(hb or ""), (st.group(1) if st else "-")


def tok(ch):
    return int(round(ch / 4.0))


def audit_file(path, sidechain, session):
    base = ra.parse_agent(path) if sidechain else parse_main(path)
    sp, hooks, herr, cwd, hb, status = split_pass(path, sidechain)
    meta, prefix = {}, {}
    if sidechain:
        try:
            prefix = json.load(open(path[:-6] + ".prefix.json", encoding="utf8")).get("state", {})
        except Exception:
            prefix = {}
    a = dict(session=session[:8], agent=base["agent"][:8] if sidechain else "main",
             type=base["agentType"] if sidechain else "main", model=base["model"],
             turns=base["turns"], base=base["base"], total_input=base["total_input"],
             short=base.get("short", False), cwd=cwd, handback=hb, status=status,
             tools=len(prefix.get("toolNames") or []) or None, system_chars=prefix.get("systemCharCount"),
             skills=base["skills"], files=base["files"], hooks=hooks, hook_errors=herr)
    cm = {"CLAUDE.md:" + k: tok(v) for k, v in sp["claude_md"].items()}
    att = {k: tok(v) for k, v in sp["att"].items()}
    pre = {"preload:" + k: tok(v) for k, v in sp["preload"].items()}
    split = dict(cm); split.update(att); split.update(pre)
    split["dispatch"] = tok(sp["dispatch"])
    known = sum(split.values())
    split["tools+harness(inferred)"] = max(0, a["base"] - known) if a["base"] else 0
    a["split"] = split
    a["reread_share"] = round(a["base"] * a["turns"] / a["total_input"], 2) if a["total_input"] else 0
    if sidechain:
        af, want = agent_file_preloads(cwd, a["type"])
        got = set(sp["preload"])
        a["preloads"] = {s: (s in got or s.split(":")[-1] in got) for s in want}
        a["agent_file"] = af
        a["reads_named"] = sum(1 for x in a["files"] if x["prompted"])
        a["reads_self"] = sum(1 for x in a["files"] if not x["prompted"])
    else:
        a["preloads"], a["agent_file"], a["reads_named"], a["reads_self"] = {}, None, 0, 0
    return a


def parse_main(path):
    seen, first, tot, turns, model = set(), None, 0, 0, "?"
    skills = {}
    for d in jlines(path):
        if d.get("type") != "assistant" or d.get("isSidechain"):
            continue
        m = d.get("message") or {}
        c = m.get("content")
        if isinstance(c, list):
            for b in c:
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Skill":
                    v = str((b.get("input") or {}).get("skill") or "").strip().lstrip("/")
                    if v:
                        skills[v] = "tool"
        u, mid = m.get("usage"), m.get("id")
        if u and mid not in seen:
            seen.add(mid); turns += 1
            model = m.get("model") or model
            tin = (u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                   + u.get("cache_read_input_tokens", 0))
            tot += tin
            if first is None:
                first = tin
    return dict(agent=os.path.basename(path)[:8], agentType="main", model=model, turns=turns,
                base=first or 0, total_input=tot, files=[], short=turns < 3,
                skills=[dict(skill=k, how=h, prompted=False) for k, h in sorted(skills.items())])


SINCE_ISO = ""  # --since as a UTC ISO string, compared with record timestamps


def no_transcripts(where, detail=""):
    """Stop with a message and a non-zero exit: an empty table must not look like a clean result."""
    sys.exit("no transcripts found under %s%s" % (where, detail))


def collect(args):
    global SINCE_ISO
    since = 0
    if args.since:
        s = args.since.replace("Z", "+00:00")
        since = datetime.datetime.fromisoformat(s).timestamp()
        SINCE_ISO = datetime.datetime.fromtimestamp(since, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    mains, subs = [], []
    if args.project:
        root = os.path.join(PROJECTS, args.project)
        mains = [f for f in glob.glob(os.path.join(root, "*.jsonl")) if os.path.getmtime(f) >= since]
        subs = [f for f in glob.glob(os.path.join(root, "*", "subagents", "agent-*.jsonl"))
                if os.path.getmtime(f) >= since]
    for s in args.sessions:
        hits = glob.glob(os.path.join(PROJECTS, "*", s + "*.jsonl"))
        if not hits:
            print("note: no transcript matches %s under %s" % (s, PROJECTS), file=sys.stderr)
        for h in hits:
            mains.append(h)
            subs.extend(glob.glob(os.path.join(h[:-6], "subagents", "agent-*.jsonl")))
    return sorted(set(mains)), sorted(set(subs))


def med(xs):
    return int(statistics.median(xs)) if xs else 0


# ---- --track: per-dispatch tracker ----
BUCKETS = [(0, 100e3, '<100K'), (100e3, 200e3, '100-200K'), (200e3, 300e3, '200-300K'), (300e3, 1e9, '>300K')]
IMG = re.compile(r'\.(png|jpe?g|webp|gif)$', re.I)
COUNT_CMD = ''  # --count-cmd: substring of the shell commands to count per dispatch; empty counts none


def _ts(r):
    t = r.get('timestamp')
    if not t:
        return None
    try:
        return datetime.datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp()
    except Exception:
        return None


def track_file(path):
    """One subagent: start/peak context, turns, tool calls, wall min, counted commands, images,
    Write/Edit chars, skills, median seconds per model turn by context bucket."""
    meta = {}
    try:
        meta = json.load(open(path[:-6] + '.meta.json', encoding='utf-8'))
    except Exception:
        pass
    first_t = last_t = prev_t = None
    start = peak = turns = calls = counted = images = wchars = echars = 0
    skills = set()
    per_bucket = {b[2]: [] for b in BUCKETS}
    last_text = ''
    for r in jlines(path):
        t = _ts(r)
        if t:
            first_t = first_t or t
            last_t = t
        m = r.get('message') or {}
        u = m.get('usage') if isinstance(m, dict) else None
        if u and r.get('type') == 'assistant':
            c = u.get('input_tokens', 0) + u.get('cache_read_input_tokens', 0) + u.get('cache_creation_input_tokens', 0)
            if not start:
                start = c
            peak = max(peak, c)
            turns += 1
            if t and prev_t:
                dt = t - prev_t
                if dt < 900:  # ignore long tool waits/idle gaps over 15 min
                    for lo, hi, name in BUCKETS:
                        if lo <= c < hi:
                            per_bucket[name].append(dt)
        if t and r.get('type') == 'user':
            prev_t = t  # time from the tool result arriving to the next model turn
        content = m.get('content') if isinstance(m, dict) else None
        if not isinstance(content, list):
            continue
        for c in content:
            if c.get('type') == 'text' and r.get('type') == 'assistant':
                last_text = c.get('text', '')
            if c.get('type') != 'tool_use':
                continue
            calls += 1
            name, inp = c.get('name'), c.get('input') or {}
            if name == 'SubagentHandback':
                last_text = ' '.join(str(v) for v in inp.values())
            if name == 'Skill':
                skills.add(inp.get('skill', '?'))
            elif name == 'Read':
                p = inp.get('file_path', '')
                if p.upper().endswith('SKILL.MD'):
                    skills.add(os.path.basename(os.path.dirname(p)) + '(read)')
                if IMG.search(p):
                    images += 1
            elif name in ('Bash', 'PowerShell'):
                if COUNT_CMD and COUNT_CMD in inp.get('command', ''):
                    counted += 1
            elif name == 'Write':
                wchars += len(inp.get('content', ''))
            elif name == 'Edit':
                echars += len(inp.get('new_string', '')) + len(inp.get('old_string', ''))
    m = re.search(r'skills loaded:\s*([^|\n;.]+)', last_text)
    if m:  # preloaded skills named in the hand-back's "skills loaded:" line
        for s in re.sub(r'\([^)]*\)?', '', m.group(1)).split(','):
            s = s.strip()
            if s and len(s) < 40:
                skills.add(s)
    spt = {k: (round(statistics.median(v), 1), len(v)) for k, v in per_bucket.items() if v}
    return dict(type=meta.get('agentType', '?'), desc=meta.get('description', '')[:40], start=start, peak=peak,
                turns=turns, calls=calls, wall=((last_t - first_t) / 60 if first_t and last_t else 0),
                skills=sorted(skills), counted=counted, images=images, wchars=wchars, echars=echars, spt=spt,
                id=os.path.basename(path)[6:14])


def project_root(p):
    return p if os.path.isabs(p) else os.path.join(PROJECTS, p)


def run_track(args, ap):
    if args.baseline:
        if not args.project:
            ap.error('--track --baseline needs --project <slug or path>')
        root = project_root(args.project)
        if not os.path.isdir(root):
            no_transcripts(root, ' (no such project folder)')
        cut = datetime.datetime.fromisoformat(args.since).timestamp() if args.since else 0.0
        files = [f for f in glob.glob(os.path.join(root, '*', 'subagents', 'agent-*.jsonl')) if os.path.getmtime(f) >= cut]
        where = root
    else:
        if not args.sessions:
            ap.error('--track needs session uuid(s) or --baseline')
        if args.project and not os.path.isdir(project_root(args.project)):
            no_transcripts(project_root(args.project), ' (no such project folder)')
        where = project_root(args.project) if args.project else PROJECTS
        roots = [project_root(args.project)] if args.project else glob.glob(os.path.join(PROJECTS, '*'))
        files = []
        for sid in args.sessions:
            found = [f for r in roots for f in glob.glob(os.path.join(r, sid + '*', 'subagents', 'agent-*.jsonl'))]
            if not found:
                print(f'note: no subagent files for {sid} under {args.project or PROJECTS}', file=sys.stderr)
            files += found
    rows = [track_file(f) for f in sorted(set(files), key=os.path.getmtime)]
    if args.agent_type:
        rows = [r for r in rows if r['type'] in args.agent_type]
    if not rows:
        no_transcripts(where, ' (subagent transcripts%s%s)' % (
            ' since ' + args.since if args.baseline and args.since else '',
            ' of type ' + ', '.join(args.agent_type) if args.agent_type else ''))
    sys.stdout.reconfigure(encoding="utf8")
    print('| agent | type | task | start | peak | turns | calls | wall min | counted cmds | images | Write/Edit chars | s/turn by ctx | skills |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        spt = ' '.join(f"{k}:{v[0]}s(n{v[1]})" for k, v in r['spt'].items())
        print(f"| {r['id']} | {r['type']} | {r['desc']} | {r['start']/1e3:.0f}K | {r['peak']/1e3:.0f}K | {r['turns']} | {r['calls']} | "
              f"{r['wall']:.1f} | {r['counted']} | {r['images']} | {r['wchars']}/{r['echars']} | {spt} | {', '.join(r['skills'])} |")
    allv = {}  # pooled: median of per-agent medians by context bucket
    for r in rows:
        for k, (md, n) in r['spt'].items():
            allv.setdefault(k, []).append(md)
    print('\nMedian (of per-agent medians) seconds per model turn by context size:',
          ', '.join(f"{k}: {statistics.median(v):.1f}s over {len(v)} agents" for k, v in allv.items()))


# ---- --peaks: start/peak per agent type across projects ----
# Empty on purpose: --peaks needs --project with your own slugs (folders under ~/.claude/projects).
PEAK_PROJECTS = []


def run_peaks(args):
    since = datetime.datetime.fromisoformat(args.since).timestamp() if args.since else 0.0
    slugs = [s.strip() for s in args.project.split(',')] if args.project else PEAK_PROJECTS
    if not slugs:
        sys.exit("--peaks needs --project <slug>[,<slug>...] (folders under ~/.claude/projects)")
    rows = []
    for slug in slugs:
        before = len(rows)
        for f in glob.glob(os.path.join(project_root(slug), '*', 'subagents', 'agent-*.jsonl')):
            if os.path.getmtime(f) < since:
                continue
            try:
                t = json.load(open(f[:-6] + '.meta.json', encoding='utf-8')).get('agentType', '?')
            except Exception:
                t = '?'
            first = None; peak = n = 0
            for d in jlines(f):
                u = (d.get('message') or {}).get('usage') if isinstance(d.get('message'), dict) else None
                if not u:
                    continue
                c = u.get('input_tokens', 0) + u.get('cache_read_input_tokens', 0) + u.get('cache_creation_input_tokens', 0)
                if first is None:
                    first = c
                peak = max(peak, c); n += 1
            if first:
                name = os.path.basename(slug)
                rows.append((name.split('-')[-1], t, first, peak, n,
                             os.path.basename(f)[6:14]))
        if len(rows) == before and len(slugs) > 1:   # one empty or misspelt slug among several
            print('note: no transcripts found under %s' % project_root(slug), file=sys.stderr)
    if not rows:
        no_transcripts(', '.join(project_root(s) for s in slugs),
                       ' (subagent transcripts%s)' % (' since ' + args.since if args.since else ''))
    by = {}
    for r in rows:
        by.setdefault(r[1], []).append(r)
    sys.stdout.reconfigure(encoding="utf8")
    print('| type | n | median start | median peak | p90 peak | max peak | median usage records |')
    print('|---|---|---|---|---|---|---|')
    for t, rs in sorted(by.items(), key=lambda x: -len(x[1])):
        if len(rs) < 2:
            continue
        pk = sorted(r[3] for r in rs)
        print(f'| {t} | {len(rs)} | {statistics.median(r[2] for r in rs)/1000:.0f}K | {statistics.median(pk)/1000:.0f}K | '
              f'{ra.pct(pk, 0.9)/1000:.0f}K | {pk[-1]/1000:.0f}K | {statistics.median(r[4] for r in rs):.0f} |')
    print('\nTop 12 peaks:')
    for r in sorted(rows, key=lambda r: -r[3])[:12]:
        print(f'  {r[0]:12} {r[1]:16} start {r[2]/1000:.0f}K peak {r[3]/1000:.0f}K usage records {r[4]} agent {r[5]}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sessions", nargs="*")
    ap.add_argument("--project", help="slug under ~/.claude/projects (or a full path for --track/--peaks; "
                    "comma list for --peaks)")
    ap.add_argument("--since")
    ap.add_argument("--agent-type", "--type", dest="agent_type", action="append", default=[])
    ap.add_argument("--no-main", action="store_true", help="skip main threads")
    ap.add_argument("--all", action="store_true", help="print every agent row")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--count-cmd", default="", help="with --track: substring of the Bash/PowerShell commands to count "
                    "per dispatch (column 'counted cmds'), e.g. the name of a test or build script")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--track", action="store_true",
                      help="per-dispatch table for the subagents of the given sessions (or --baseline)")
    mode.add_argument("--peaks", action="store_true",
                      help="start/peak per agent type across the --project slugs (required)")
    ap.add_argument("--baseline", action="store_true", help="with --track: every subagent in --project since --since")
    args = ap.parse_args()
    global COUNT_CMD
    COUNT_CMD = args.count_cmd
    if args.baseline and not args.track:
        ap.error("--baseline goes with --track")
    if args.track:
        return run_track(args, ap)
    if args.peaks:
        return run_peaks(args)
    if not args.project and not args.sessions:
        ap.error("give --project <slug> or session ids")
    mains, subs = collect(args)
    where = os.path.join(PROJECTS, args.project) if args.project else PROJECTS
    if not mains and not subs:
        no_transcripts(where, " since " + args.since if args.since else "")
    rows = []
    if not args.no_main:
        for f in mains:
            a = audit_file(f, False, os.path.basename(f))
            if a["turns"]:
                rows.append(a)
    for f in subs:
        a = audit_file(f, True, os.path.basename(os.path.dirname(os.path.dirname(f))))
        if a["turns"]:
            rows.append(a)
    if args.agent_type:
        keep = set(args.agent_type) | {"main"}
        rows = [r for r in rows if r["type"] in keep]
    if not rows:
        no_transcripts(where, " (%d files matched; none has a model turn and passes --no-main / --agent-type)"
                       % (len(mains) + len(subs)))
    tc = {}
    for r in rows:
        tc.setdefault(r["type"], set()).add(r["tools"])
    by = {}
    for r in rows:  # a type whose tool list changed in the window is split by tool count
        key = r["type"] if len(tc[r["type"]]) < 2 else "%s [%s tools]" % (r["type"], r["tools"] or "no prefix.json,")
        by.setdefault(key, []).append(r)
    if args.json:
        for r in rows:
            r["hook_errors"] = {"%s | %s | %s | exit %s" % k: v for k, v in r["hook_errors"].items()}
        print(json.dumps(rows, indent=1, default=str))
        return
    sys.stdout.reconfigure(encoding="utf8")
    o = ["# context_audit: %d main threads, %d subagents%s\n" % (
        sum(1 for r in rows if r["type"] == "main"), sum(1 for r in rows if r["type"] != "main"),
        (" since " + args.since) if args.since else "")]
    o.append("Base = first call's input tokens (measured). Split columns are median chars/4 estimates; "
             "tools+harness = base minus the rest (inferred).\n")
    cols = ["CLAUDE.md:User", "CLAUDE.md:Project", "CLAUDE.md:other", "CLAUDE.md:AutoMem", "skill_listing",
            "mcp_instructions_delta", "agent_listing_delta", "deferred_tools", "preloads", "dispatch",
            "tools+harness(inferred)"]
    o.append("## Base and split per type\n")
    o.append("| type | n | median base | p90 base | median turns | base x turns share | global CLAUDE.md | project CLAUDE.md | other CLAUDE.md | MEMORY.md | skill listing | MCP instr | agent listing | deferred tools | preloads | dispatch | tools+harness | median tools | median hand-back ch | skills invoked (agents) |")
    o.append("|" + "---|" * 20)
    for t, v in sorted(by.items(), key=lambda kv: (kv[0] != "main", -len(kv[1]))):
        def mcol(c):
            if c == "preloads":
                return med([sum(x for k, x in r["split"].items() if k.startswith("preload:")) for r in v])
            if c == "deferred_tools":
                return med([r["split"].get("deferred_tools_delta", 0) + r["split"].get("deferred_tools_record", 0)
                            for r in v])
            if c == "CLAUDE.md:other":
                return med([sum(x for k, x in r["split"].items() if k.startswith("CLAUDE.md:")
                                and k not in ("CLAUDE.md:User", "CLAUDE.md:Project", "CLAUDE.md:AutoMem"))
                            for r in v])
            return med([r["split"].get(c, 0) for r in v])
        inv = {}
        for r in v:
            for x in r["skills"]:
                if SKILL_NAME_RE.match(x["skill"]):   # drop text the preload matcher mistook for a name
                    inv[x["skill"]] = inv.get(x["skill"], 0) + 1
        inv_s = ", ".join("%s %d" % kv for kv in sorted(inv.items(), key=lambda kv: (-kv[1], kv[0]))[:4]) or "-"
        ti = sum(r["total_input"] for r in v)
        share = (sum(r["base"] * r["turns"] for r in v) / ti) if ti else 0
        tools = [r["tools"] for r in v if r["tools"]]
        o.append("| %s | %d | %d | %d | %d | %.0f%% | %s | %d | %s | %s |" % (
            t, len(v), med([r["base"] for r in v]), ra.pct([r["base"] for r in v], 0.9),
            med([r["turns"] for r in v]), 100 * share,
            " | ".join(str(mcol(c)) for c in cols),
            med(tools) if tools else 0, str(med([r["handback"] for r in v])) if t != "main" else "-", inv_s))
    # sufficiency
    o.append("\n## Sufficiency signals\n")
    miss = [(r, s) for r in rows for s, ok in r["preloads"].items() if not ok]
    o.append("- Preloads declared but not found before turn 1: %s" % (
        ", ".join("%s/%s (%s)" % (r["type"], r["agent"], s) for r, s in miss) or "none"))
    flag = [r for r in rows if r["status"] in ("NEEDS_CONTEXT", "BLOCKED")]
    o.append("- NEEDS_CONTEXT / BLOCKED hand-backs: %s" % (
        ", ".join("%s/%s %s" % (r["type"], r["agent"], r["status"]) for r in flag) or "none"))
    sub = [r for r in rows if r["type"] != "main"]
    rn, rs = sum(r["reads_named"] for r in sub), sum(r["reads_self"] for r in sub)
    o.append("- Skill-file reads: %d named in the dispatch, %d self-initiated (reach_audit.py for the per-file table)" % (rn, rs))
    st = {}
    for r in sub:
        st[r["status"]] = st.get(r["status"], 0) + 1
    o.append("- Hand-back status words: " + ", ".join("%s %d" % kv for kv in sorted(st.items(), key=lambda kv: -kv[1])))
    # channel health
    o.append("\n## Channel health (main threads)\n")
    hk, he = {}, {}
    for r in [x for x in rows if x["type"] == "main"]:
        for ev, (n, ch) in r["hooks"].items():
            x = hk.setdefault(ev, [0, 0, 0]); x[0] += n; x[1] += ch; x[2] += 1
        for k, (n, last) in r["hook_errors"].items():
            x = he.setdefault(k, [0, ""]); x[0] += n; x[1] = max(x[1], last)
    o.append("| hook event | sessions | injections | chars | ~tokens | ~tokens per injection |\n|---|---|---|---|---|---|")
    for ev, (n, ch, s) in sorted(hk.items(), key=lambda kv: -kv[1][1]):
        o.append("| %s | %d | %d | %d | %d | %d |" % (ev, s, n, ch, tok(ch), tok(ch / n) if n else 0))
    for kind, title in (("error", "Hook errors"),
                        ("block", "Hook blocks (a hook chose to block: intentional, not a failure)")):
        sel = {k: v for k, v in he.items() if k[1] == kind}
        o.append("\n%s: " % title + ("none" if not sel else
                 "(a '(command not recorded)' row names no command; which hook it was is INFERRED, not read)"))
        for (ev, _, cmd, code), (n, last) in sorted(sel.items(), key=lambda kv: -kv[1][0]):
            o.append("- %s x%d: `%s` | exit %s | last %sZ" % (ev, n, cmd.replace("`", "'"), code, last[:16]))
    # rows
    show = rows if args.all else sorted(rows, key=lambda r: -r["total_input"])[:15]
    o.append("\n## Agents (%s)\n" % ("all" if args.all else "15 largest by total input; --all for every row"))
    o.append("| session | agent | type | model | turns | base | total input | re-read share | tools | preloads ok | reads named/self | hand-back ch | status | biggest split items |")
    o.append("|" + "---|" * 14)
    for r in show:
        big = sorted(r["split"].items(), key=lambda kv: -kv[1])[:4]
        pre = ",".join("%s%s" % (s, "" if ok else "!MISSING") for s, ok in r["preloads"].items()) or "-"
        o.append("| %s | %s%s | %s | %s | %d | %d | %d | %.0f%% | %s | %s | %d/%d | %s | %s | %s |" % (
            r["session"], r["agent"], "*" if r["short"] else "", r["type"], r["model"], r["turns"], r["base"],
            r["total_input"], 100 * r["reread_share"], r["tools"] or "-", pre, r["reads_named"], r["reads_self"],
            r["handback"] if r["type"] != "main" else "-", r["status"] if r["type"] != "main" else "-",
            ", ".join("%s %d" % kv for kv in big)))
    o.append("\n(* = under 3 turns, probably interrupted)")
    print("\n".join(o))


if __name__ == "__main__":
    main()
