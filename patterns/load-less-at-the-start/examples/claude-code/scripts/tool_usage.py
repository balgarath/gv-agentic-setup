#!/usr/bin/env python
"""tool_usage.py - how did sessions and subagents really use a tool?

Run:  python -I tool_usage.py --tool ".*" --agent-type <agent type> --since <date>
        (calls by tool name for one agent type: compare the list with the tools its agent
        file grants, drop the unused, add the ones it worked around)
      python -I tool_usage.py --tool "mcp__<server>__.*" --since <date>
      python -I tool_usage.py --cmd "pytest\\s" --flag " -k" --flag " -x" --since <date>
      python -I tool_usage.py git --since <date> --project <slug>
      python -I tool_usage.py git --agent-type worker --samples 8 --json

Reads ~/.claude/projects/<slug>/*.jsonl (main threads) and <slug>/<session>/subagents/agent-*.jsonl
(agentType from the .meta.json beside each). Stdlib only, read-only.

What counts as a call:
  preset (git)   a Bash or PowerShell call whose command matches the preset's regex. `git` is a
                 sample; add a row to PRESETS for a command-line tool you review often
  --cmd REGEX    the same, with your own regex (case-insensitive); the way in for any CLI
  --tool REGEX   any tool_use whose tool NAME matches (MCP servers, Skill, Agent, ...)
Several may be given; a call counts once if any matches.

Per run it prints: transcripts scanned, calls, transcripts with a call, calls by agent type; wall
seconds per call (tool_use timestamp to its tool_result timestamp: median, p90, max, summed
minutes); results that look like errors (is_error, a Traceback, "Exit code N" with N > 0, or
"Error:"); background calls; flag counts (the preset's list plus every --flag substring); the top
subcommands (a preset's `label` regex, for git the word after `git`; --tool: the tool name, Bash
and PowerShell included, unless a preset already named the call's subcommand); the heaviest
transcripts; up to --samples commands per agent type and 12 error samples.

Limits (read before quoting a number):
  - "error-looking" is a text match: a chained command whose `ls` or `diff` failed counts, though
    the tool run itself was fine (in one count most of the flagged results were of that kind).
    Open the error samples before calling anything a failure rate.
  - --since filters by file modification time; the desktop app appends metadata to old
    transcripts, so an old file can pass (same trap as context_audit.py).
  - A regex sees the command text, not what ran: a script that launches the tool from inside
    Python is invisible unless its name matches.
  - A preset or --cmd regex counts any command that names the tool, including process listings
    and heredocs inside other agents' commands, so its counts are upper bounds; filter with
    --agent-type per agent type.
  - Wall time includes queueing and permission prompts; a background call's wall is its launch.
  - Zero calls is a result only next to "scanned N transcripts" with N above zero. When no
    transcript matches (unknown project, nothing since --since, no transcript of that agent
    type) the script prints "no transcripts found under ..." to stderr and exits non-zero.
    Only the ~/.claude/projects layout is read (read-only; no other path).

Read the output before sharing it: the samples quote up to 300 chars of each matched command
(or tool input) and 220 chars of error results from your sessions, with transcript file names.
A secret typed into a command would be printed. The script writes nothing and sends nothing.
"""
import argparse, collections, datetime, glob, json, os, re, statistics, sys

PROJECTS = os.path.join(os.path.expanduser("~"), ".claude", "projects")
SHELL_TOOLS = ("Bash", "PowerShell")
ERROR_RE = re.compile(r"Traceback|Exit code [1-9]|Error:")

# One row per command-line tool: the regex that makes a shell command count, the flags worth
# counting, and a `label` regex whose first group names the call in the "top" list. The git
# pattern needs a subcommand after `git` so prose mentioning git in a command does not count.
# A regex on the binary name misses calls where the agent set the binary in a shell variable once
# and reuses it; add that variable to a preset's `cmd` regex if your agents do this.
PRESETS = {
    "git": {
        "cmd": r"(^|[\s;&|(\"'])git\s+(-C\s+\S+\s+)?[a-z]",
        "flags": ["-C ", "--no-verify", "--force", "--amend", "--stat", "2>&1"],
        "label": r"(?:^|[\s;&|(\"'])git\s+(?:-C\s+\S+\s+)?([a-z][\w-]*)",
    },
}


def ts(t):
    try:
        return datetime.datetime.fromisoformat(str(t).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def transcripts(project, since):
    """Main and subagent transcripts, newest first, filtered by mtime."""
    slug = project or "*"
    files = glob.glob(os.path.join(PROJECTS, slug, "*.jsonl"))
    files += glob.glob(os.path.join(PROJECTS, slug, "*", "subagents", "agent-*.jsonl"))
    if since:
        cut = datetime.datetime.fromisoformat(since).timestamp()
        files = [f for f in files if os.path.getmtime(f) >= cut]
    return sorted(files, key=os.path.getmtime, reverse=True)


def agent_type(path):
    if "subagents" not in path.replace("\\", "/").split("/"):
        return "main"
    try:
        with open(path[:-len(".jsonl")] + ".meta.json", encoding="utf8") as fh:
            return json.load(fh).get("agentType") or "?"
    except (OSError, ValueError):
        return "?"


def result_text(block):
    c = block.get("content")
    if isinstance(c, list):
        return " ".join(x.get("text", "") for x in c if isinstance(x, dict))
    return str(c or "")


def label(name, cmd, preset_names):
    """A preset's subcommand for a shell call, else the tool name for non-shell tools (the caller adds shell tool names in --tool mode)."""
    if name not in SHELL_TOOLS:
        return name
    for p in preset_names:
        m = re.search(PRESETS[p]["label"], cmd, re.I) if PRESETS[p].get("label") else None
        if m:
            return m.group(1)
    return None


def mine(args):
    cmd_res = [re.compile(PRESETS[p]["cmd"], re.I) for p in args.preset]
    cmd_res += [re.compile(r, re.I) for r in args.cmd]
    tool_res = [re.compile(r) for r in args.tool]
    flags = [f for p in args.preset for f in PRESETS[p]["flags"]] + args.flag

    by_type, flag_n, labels = collections.Counter(), collections.Counter(), collections.Counter()
    samples, err_samples, per_file, durs = collections.defaultdict(list), [], [], []
    total = errs = bg = heredoc = scanned = 0
    for f in transcripts(args.project, args.since):
        atype = agent_type(f)
        if args.agent_type and atype not in args.agent_type:
            continue
        scanned += 1
        pending, n_here = {}, 0
        with open(f, encoding="utf8", errors="replace") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                if rec.get("type") not in ("assistant", "user"):
                    continue  # api-request-blob records replay earlier tool_use blocks; counting them doubles the calls
                content = (rec.get("message") or {}).get("content")
                if not isinstance(content, list):
                    continue
                for b in content:
                    if not isinstance(b, dict):
                        continue
                    if b.get("type") == "tool_use":
                        name, inp = b.get("name", ""), b.get("input") or {}
                        cmd = inp.get("command", "") if name in SHELL_TOOLS else json.dumps(inp)[:2000]
                        tool_hit = any(r.search(name) for r in tool_res)
                        hit = tool_hit or (name in SHELL_TOOLS and any(r.search(cmd) for r in cmd_res))
                        if not hit:
                            continue
                        total += 1
                        n_here += 1
                        by_type[atype] += 1
                        bg += bool(inp.get("run_in_background"))
                        if name in SHELL_TOOLS and "<<" in cmd and "EOF" in cmd:
                            heredoc += 1
                        for fl in flags:
                            if fl in cmd:
                                flag_n[fl.strip()] += 1
                        # a --tool match keys by tool name, Bash and PowerShell included
                        lab = label(name, cmd, args.preset) or (name if tool_hit else None)
                        if lab:
                            labels[lab] += 1
                        pending[b.get("id")] = (ts(rec.get("timestamp")), cmd)
                        if len(samples[atype]) < args.samples:
                            samples[atype].append(cmd[:300].replace("\n", " | "))
                    elif b.get("type") == "tool_result" and b.get("tool_use_id") in pending:
                        t0, cmd = pending.pop(b["tool_use_id"])
                        t1 = ts(rec.get("timestamp"))
                        if t0 and t1:
                            durs.append(t1 - t0)
                        txt = result_text(b)
                        if b.get("is_error") or ERROR_RE.search(txt):
                            errs += 1
                            if len(err_samples) < 12:
                                err_samples.append({"type": atype, "cmd": cmd[:160].replace("\n", " | "),
                                                    "result": txt[:220].replace("\n", " | ")})
        if n_here:
            per_file.append({"calls": n_here, "type": atype, "file": os.path.basename(f)})

    durs.sort()
    wall = {}
    if durs:
        wall = {"median_s": round(statistics.median(durs), 1),
                "p90_s": round(durs[int(len(durs) * 0.9)], 1),
                "max_s": round(durs[-1]), "sum_min": round(sum(durs) / 60)}
    return {"scanned": scanned, "calls": total, "transcripts": len(per_file), "by_type": dict(by_type.most_common()),
            "wall": wall, "error_looking": errs, "background": bg, "heredoc": heredoc,
            "flags": dict(flag_n.most_common()), "top": labels.most_common(args.top),
            "distinct_labels": len(labels),
            "heaviest": sorted(per_file, key=lambda x: -x["calls"])[:10],
            "samples": dict(samples), "error_samples": err_samples}


def main():
    if hasattr(sys.stdout, "reconfigure"):  # emoji in error samples crash a console whose encoding lacks them
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("preset", nargs="*", help=f"{' | '.join(PRESETS)} (optional when --cmd or --tool is given)")
    ap.add_argument("--cmd", action="append", default=[], help="regex over Bash/PowerShell command text")
    ap.add_argument("--tool", action="append", default=[], help="regex over the tool name (MCP, Skill, ...)")
    ap.add_argument("--flag", action="append", default=[], help="substring to count in matched calls")
    ap.add_argument("--project", help="one project slug under ~/.claude/projects (default: all)")
    ap.add_argument("--since", help="YYYY-MM-DD or ISO time; transcript mtime filter")
    ap.add_argument("--agent-type", action="append", default=[], help="keep only these types (main = main threads)")
    ap.add_argument("--samples", type=int, default=4, help="sample commands per agent type (default 4)")
    ap.add_argument("--top", type=int, default=40, help="top subcommands or tool names to list (default 40)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    bad = [p for p in args.preset if p not in PRESETS]
    if bad:
        ap.error(f"unknown preset {bad}; valid presets: {', '.join(PRESETS)} (or use --cmd / --tool)")
    if not (args.preset or args.cmd or args.tool):
        ap.error(f"give a preset ({', '.join(PRESETS)}), --cmd REGEX or --tool REGEX")
    if args.since:
        try:
            datetime.datetime.fromisoformat(args.since)
        except ValueError:
            ap.error(f"--since {args.since!r} is not YYYY-MM-DD or an ISO time")
    where = os.path.join(PROJECTS, args.project) if args.project else PROJECTS
    if args.project and not os.path.isdir(where):
        sys.exit(f"no transcripts found under {where} (no such project folder)")

    r = mine(args)
    if not r["scanned"]:
        sys.exit(f"no transcripts found under {where}"
                 + (f" since {args.since}" if args.since else "")
                 + (f" of type {', '.join(args.agent_type)}" if args.agent_type else ""))
    if args.json:
        print(json.dumps(r, indent=1))
        return
    what = " + ".join(args.preset + [f"cmd~{c}" for c in args.cmd] + [f"tool~{t}" for t in args.tool])
    print(f"# {what} since {args.since or 'all time'}{' in ' + args.project if args.project else ''}")
    print(f"scanned {r['scanned']} transcripts; calls {r['calls']} in {r['transcripts']} of them; "
          f"error-looking results {r['error_looking']}"
          f" (text match, see Limits); background {r['background']}; heredoc in command {r['heredoc']}")
    print("by agent type:", r["by_type"])
    if r["wall"]:
        w = r["wall"]
        print(f"wall per call: median {w['median_s']} s, p90 {w['p90_s']} s, max {w['max_s']} s, sum {w['sum_min']} min")
    print("flags:", r["flags"])
    print(f"top subcommands or tool names ({r['distinct_labels']} distinct):", r["top"])
    print("heaviest transcripts:", [(x["calls"], x["type"], x["file"]) for x in r["heaviest"]])
    for t, s in r["samples"].items():
        print("--", t)
        for x in s:
            print("   ", x)
    print("-- error samples")
    for e in r["error_samples"]:
        print("  ", e["type"], "|", e["cmd"], "=>", e["result"])


if __name__ == "__main__":
    sys.exit(main())
