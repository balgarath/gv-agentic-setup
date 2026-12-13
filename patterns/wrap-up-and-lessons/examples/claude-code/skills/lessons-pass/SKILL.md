---
name: lessons-pass
description: "Use when an EXISTING skill or the global/project agent setup (CLAUDE.md, memory, agents, hooks, settings) needs maintenance: a skill grew large, contradicts itself, has stale or UNVERIFIED markers, drifted from a live project, or needs re-checking after a model or harness upgrade; sessions start heavy, subagents carry dead weight or lack context, CLAUDE.md or memory index too big, a hook echoes every turn; folding lessons into a skill. Triggers: \"pass due\", \"context audit\", \"setup audit\", \"sessions start heavy\", \"audit the skill against this project\", rot, drift, bloat. Creating a NEW skill or making agents obey a rule is a different job, not this skill."
---

# Lessons pass

**Triage.** Creating a skill, or making agents comply with a rule they
rationalise around, is a different job: use your skill-authoring routine if
you have one (none ships in this folder). This skill repairs an existing skill, or
a project's or the global setup, that has rotted, fell behind its projects, or
loads the wrong context. An audit-driven edit is sound
when the audit (the project's real mistakes, checked against the target as it
stands) runs first.

**Every run starts the same way.** Run `python -I <this
skill>/scripts/intake_list.py` and show its output in chat: one line per entry
across every skill, project and GLOBAL (`~/.claude/INTAKE.md`), then the due
scopes. Then read the target's `MAINTENANCE.md` (The brief, below). Do both
even when a target is named.

## What this skill protects

A skill serves many sessions across many projects and should one day work for
other people. So:

- **Firm statements only for tool facts, version traps and "the output is
  broken if X" checks.** Everything else is a technique: what it is, where it
  worked (OBSERVED(project), a provenance tag: `references/provenance-tags.md`), what else to try; no "always" or "never".
- **One project's case notes** go in `projects/<project>.md` when a skill
  line cites them (Evidence bar); **the owner's
  conventions and taste** in `local/`, deletable when sharing; the general
  technique in `references/`, pointing at the project file as evidence.
- **One canonical home per fact; layers point, never copy.** The entry file
  owns decisions and routing; reference files own values and evidence. Every
  load-bearing claim carries a provenance tag and date
  (`references/provenance-tags.md`, the one glossary).
- **Delete what is dead; route what is alive.** Dead is one of four things,
  and the delete names which: (a) the trigger cannot occur any more; (b)
  something else covers it, named; (c) an exact duplicate; (d) a fact that was
  re-run and is false. A rule that has only been quiet is not dead. Live
  context a session does not use moves to the cheapest channel that still
  reaches the sessions that need it; every piece keeps one
  primary channel plus at most one pointer.
- **Subtract first, and count it.** Small edits, never whole rewrites; no
  line caps.
- **A lesson is not recorded until it has a delivery:** who gets it and at
  what moment. A pointer to a file is not delivery. Must-survive rules are
  always loaded or enforced by a hook (a check the harness runs by itself at a
  set moment), never found by search.

A channel is a place a line can live: always loaded (the global and project
CLAUDE.md), per-agent (an agent file), on-demand (a skill's reference file), or
a hook or script. The full channel table belongs to a context audit, which is
not in this folder. The nine rots: `references/rot-modes.md`.

## Targets

A pass names one target of one type. Several named together get ONE pass in
ONE session with one approval message, never one session or parallel agent per target; cross-target overlaps (one value
homed in two places) are resolved in that pass.

| Type | Covers | Brief and intake |
|---|---|---|
| skill | one skill folder, its companion agents, and the context of the sessions and subagents that used it | in the skill folder: `MAINTENANCE.md`, `INTAKE.md` |
| project setup | `<project>/CLAUDE.md`, `.claude/` settings, agents, hooks and skills, the project's memory index, MCP and plugin enablement | `<project>/.claude/MAINTENANCE.md`, `INTAKE.md` |
| global setup | `~/.claude/CLAUDE.md`, `settings.json`, `agents/`, `hooks/`, skill listing policy, enabled plugins, the folder's git hygiene | `~/.claude/MAINTENANCE.md`; intake is GLOBAL |

A pass that finds work for another target deposits it as an intake entry
against that target; the owning pass applies it.

## The brief (MAINTENANCE.md, one per target)

Standing direction for one target's passes: what the target is for and where
its owner wants it to go; where firm rule ends and technique begins; where
things go, companion agents and their start budgets included; pass notes.
Normal use never loads it. Each line carries a date and source; a machine
line names the command this pass ran itself, never a worker's report (one bad PATH line).

- **Start:** read it and follow it. With none, onboard first: draft a brief
  from what the target and the conversation already hold, explain the loop
  in a few lines, ask only about the gaps, then write it, each line sourced.
  A dispatched agent stops at the draft and returns it with the questions.
- **End:** propose changes to the brief inside the approval message, or say
  "no change" in one line.

## The loop

### Pass sizes, and what fires one

Each step this table names has its own section below: the ladder (The
ladder), the triage file and approval message (One approval message), the
diff review (Apply, review, commit), the net ledger and its ledger lines (Net
ledger), the hiring read (Hiring read), mining and deep mining (Inputs), the
sweep (the rot sweep, On-demand tools), the old-shape backlog (under the table).

| Size | Scope | Does | Does not |
|---|---|---|---|
| Triggered | One project or one skill, at most about 15 actionable entries | `intake_list.py`; the mining script (if you have one, see Inputs) for that scope since its last pass; ladder the actionable entries; triage file; approval message; apply; diff review; ledger lines | Hiring read, deep mining, sweep, the old-shape backlog |
| Every-pass | The named targets | All of the above over every open entry of the target | Hiring read, deep mining |
| Major | About 40 open entries in one intake file (`intake_list.py --counts` names it on its `total:` line; nothing goes into the due-file), or the user calls it | In this order: 1. hiring read; 2. deep mining; 3. intake and the ladder; 4. sweep on the files the pass touched or that 1 and 2 flag; 5. net ledger | |

**Actionable** (the fields are under Entry shape, below) = `provisional`
entries + tool facts waiting on a re-run + entries at `seen` 2 or more. Open entries under the bar are notes and never
fire a pass. Old-shape entries (dated before the entry-shape cutoff `NEW_SHAPE_FROM` in `scripts/intake_list.py`, empty as shipped, so every dated entry counts as new-shape until you set an ISO date; no `status:` or `kept:` line) are
never actionable: `light_checks.py` counts them as the old-shape backlog, and
an every-pass or major pass clears them (placed, dropped, or kept with a
`kept:` line).

Signals, the light-or-heavy question and who runs what:
`references/passes.md` (the orchestrator, the session that talks to the user
and hands the pass's steps to helper agents, reads it before starting a pass).

The orchestrator relays the triage worker's message to the user unchanged and
their reply to the apply worker. Triage that finds more than about 15 rows, a
new structural fix to design, or a contradiction between targets (two
targets giving different rules or values for one fact; a stale line in a
second target is a row naming it, Scope rules) stops and returns "needs a major pass".

### Inputs

- **Intake, two sources.** Wrapup deposits, and the repeats report from the
  mining script: leads a person reads, never applied automatically (about 65%
  of keyword matches are false).
- **Mining, two depths.** Every pass runs the mining script (if you have one, see below) over the sessions
  since the last pass in its scope: the numbers (errors, denials, retries,
  messaging share), the repeats report, and the rule-file edits report (every
  addition to a CLAUDE.md, skill or agent file, and whether a provisional
  entry covers it; an uncovered one becomes a triage row, laddered like an
entry). Major passes add the
  deep read: model readers go through the transcripts and the user's prompts
  since the last major pass and build a digest (themes, repeats, misses by
  class). Transcripts are read without asking once the user has allowed it;
  ask once and record the answer in the brief.
- **The mining script is not in this folder** (it reads one setup's
  transcript store). Any script that reads your sessions' transcripts and
  prints those three reports fills the slot; name its command in
  `local/wiring.md`. Without one: wrapup deposits are the only intake
  source, the rule-file edits report is `git log -p <last pass>..HEAD` on the
  CLAUDE.md, skill and agent files of the scope, read by hand, and the
  numbers and the deep read are skipped and named as skipped in the
  approval message.
- **On-demand tools,** run when an entry, the hiring read, the mining or
  the user calls for one, never as a standing duty of every pass:

| Tool | Method |
|---|---|
| Project audit (the target against its project's paid-for mistakes) | `references/rot-modes.md`, core move |
| Context audit, agent review | Not in this folder. List what a fresh session and each agent type start with (the harness's own `/context` listing), and deposit each finding as an intake entry |
| Practice and version check | Not in this folder. Read the harness's current documentation and release notes against the target's version-bound lines; each stale line is an intake entry |
| Tool review | `references/tooling.md`, Tool review |
| Concept check | `references/tooling.md`, Concept check triage |
| Rot sweep | `references/rot-modes.md`, plus `scripts/check_values.py` |
| Usability review of one skill, behaviour probe | `references/quality-review.md` |
| Pruning probe | `references/pruning.md` |

### Entry shape

The heading and first paragraph are all a deposit needs; the pass fills the
rest at triage.

```
## <date> | <type> | proposed home: <file section>
<rule: one sentence, action first; how it was verified>
triggers: <the task's words, tool names, entities>
kind: must-survive | trap | preference | state | fact
actor: main | all-helpers | <helper type> | child session
scope: global | project | machine-local
delivery: <who gets it and at what moment; the file and line once placed>
status: current | provisional | stale | superseded
recurrence_of: <heading of the earlier entry; seen = links + 1>
seen: <n, only when stated; else counted from recurrence_of>
kept: <date a pass kept it as a note; one line per pass>
evidence: session <id>; the user, <date>: "<their words>"; checked_at <date>, <version> for tool facts
```

In `actor`, a helper is an agent the session starts that does not start helpers of its own.

`provisional` marks a rule a session put live on the user's words
(`session-wrapup` step 4, Rule lines): `delivery` names the live line, `evidence` holds their
words, the session id and the verbatim text of any rule it replaced. It means
admitted and live, not yet laddered.

### The ladder

Re-run every checkable claim first; an entry's account can be wrong (3 of 13
on one pass, `references/evidence.md`). Re-run means this pass ran the
command or read the named artifact, and the row gives the file and line. An
entry not re-run is a note and is never admitted. Search the project for the
entry's key number before writing "not found". Also re-check every target
line the entry touches that says it is waiting ("until X reports",
"pending", "not recorded", "before X prints"). For a provisional entry, check that
the quote is in the named session. Then stop at the first step that covers
the entry:

1. **Delete or merge.** Dead by one of the four tests, or a duplicate of a
   line elsewhere.
2. **Structural fix,** picked by where the lesson fires: a tool call gets a
   guard row (a line in an automatic check that blocks or warns on that call); a number gets a signal or a script default; an agent type or
   project gets injection. A state fact (which file or version is current,
   what is deployed) gets a state file kept by a script, never a rule line;
   rule files hold at most one pointer to it. A fix that changes a shared
   script's default is opt-in, or runs once on the real tool first.
3. **Edit an existing line,** including its trigger words.
4. **Add a line, last:** nearest its use, in the cheapest channel that
   reaches the actor, naming what it replaces and its delivery. An addition
   to an always-loaded file needs an equal cut there. One to an on-demand
   file names the actor that opens it and the reach figure (how often agents
   doing the task open that file: `references/quality-review.md`, Reach); if no actor
   doing the task opens it, route or inject it instead of adding.

Any new or changed "always", "never" or "must" is quoted in full in its row.

### Evidence bar

- **Tool facts:** admitted once re-run, with `checked_at` and the version.
- **A measurement, case note or one-project technique** is not a rule and is
  not admitted for itself; it stays in the project's own record.
  `projects/<project>.md` gets a line only as evidence a skill line cites.
- **A prose behaviour rule:** seen in 2 or more sessions, or the user stated it,
  with the session id and their words in the entry. Expect about 5-8% of prose
  entries to clear this gate; tool facts are counted apart.
- **One damaging incident** earns a structural fix, not prose.
- **Provisional entries** cleared the bar by the user's words. The pass decides
  where the rule lives, not whether. One leaves only by a ladder decision,
  and its status then becomes `current` with the final `delivery`.
- **A guardrail** is never cut on use counts; only when a structural control
  (a hook deny, a `tools` restriction) supersedes it and the pass verifies it
  fires. Must-survive classes: `local/wiring.md`.
- **Cutting live knowledge** from an always-on or per-agent channel (an
  equal cut included) on non-use
  needs it measured across at least 5 transcripts of the affected agent type
  spanning at least 2 task kinds, no sufficiency incident (an agent lacking
  what it needed) traceable to it in
  the same sample, and a named surviving on-demand route. Below that it is a
  note.

**Notes and their exit.** An entry under the bar stays in intake as a note:
no re-dating, re-judging or question; the pass adds one `kept: <date>` line.
A note with two `kept:` lines and `seen` still 1 is dropped by the next pass.
Never a provisional entry.

**Dropped ledger** (`~/.claude/lessons-data/dropped-ledger.md`). Every deleted rule
gets one line: date, path, last commit that held it ("no git; baseline
<date>" for a project with no repo), the rule text, the reason (a-d) and the
named cover. Rows older than two passes of their scope roll off. The repeats
report is checked against it, so a drop that comes back returns with
evidence.

**A lesson about this skill's own process** is one line in
`references/evidence.md`. It enters SKILL.md only through the same bar.

### One approval message

First write the triage file (every row, its ladder step, its home, the exact
new text) to the session's notes folder (any folder the session can write
and a later session can read), so a paused or handed-off pass can
resume. Then one message: one row per change with one recommendation, a
line each; counts of notes kept and entries dropped, the dropped named. An
entry is "merged" only if it adds no text; one whose content lands is
admitted. One net ledger line: per-agent, on-demand and script chars. Brief
changes or "no change". A triggered pass lists only rows that change
something. End with: "Reply go to take every recommendation, or name the rows
to change." Nothing is applied before the user replies; a dispatched agent
returns the message to its caller and applies nothing.

### Apply, review, commit

- Record the pre-apply point before the first edit: a commit, or for a
  project with no repo the baseline copy. Take the "before" measure snapshot (Net ledger, below).
  At apply, `git log <pre-apply>..HEAD -- <target>` and re-read anything that
  changed under an approved row.
- Place each row in its home with qualifiers and tag intact; delete any copy
  elsewhere. **A moved rule:** build the new home, verify it is live (the
  guard fires, the default is set, the skill line is in the installed copy),
  then delete the old line and write the ledger row. Never the reverse. If
  the new home cannot be touched in this pass, the line stays and the entry
  stays provisional, naming what it waits for.
- Scripts other sessions load by path are live the moment they are saved:
  build edits in a copy and swap them in after the diff read
  (`references/tooling.md`, Pass workers and reviewers).
- Run `check_values.py` on every skill the pass touched and on every intake
  and ledger file it wrote (its control scan reads INTAKE.md too), and say in the log
  if a value was reworded or an allowlist line added to make it pass. Run
  `git status --untracked-files=all`; confirm every new file is listed (an
  ignore rule drops them silently).
- Close INTAKE.md: placed and dropped entries removed, each kept note given
  its `kept:` line. Write a dated Merge log entry: rows per ladder step, where each
  landed, the net ledger, the review result. Keep only the latest log; git
  holds the older ones.
- **Diff read.** A reviewer who made no edits reads the diff against the
  pre-apply point, new files included (what its brief names:
  `references/tooling.md`, Pass workers and reviewers). One read plus one
  fix read; a third only if the fix read found something above LOW. Every
  merge so far found defects here with every script passing
  (`references/evidence.md`); never skip it. Then commit.

### Net ledger

The measure script is not in this folder (it is tied to one setup's
layout). Any script that sizes the always-loaded, per-agent and on-demand
files of a scope fills the slot; name its command in `local/wiring.md`.
Without one: `wc -c` and `wc -l` on the target's files at the pre-apply point
and after the apply, in a small table by hand, and the baseline is that
table kept in the brief.

A measure script, if you have one, ends every pass: snapshot before and after, then `diff`,
giving lines, rules and tokens added and removed per layer, and per file for
each project's CLAUDE.md and project skills. Target: always-loaded and
per-agent layers flat or down every pass; on-demand flat or down over any
three passes. Closing a pass writes the new baseline for every target whose
files it edited (sizes; plus a copy of the measured files for a project with no
repo), which the next run's growth signal reads.

### Hiring read (major passes only, always first)

A fresh reviewer reads the setup as a new hire would: negatives first, each
with a path or number. Its negatives enter intake as `seen: 1` and steer the
rest of the pass.

## Scope rules

- A pass targets the named targets only. A sibling is touched only where the
  pass changes a contract they share (the intake entry format, a cross-skill
  pointer), and only that line. A pass on this skill does not include
  `session-wrapup`. Fixes outside the target go to the
  owning target's intake or that project's session, never committed by this
  pass; a row that moves a rule into another target names it as a second
  target of the same pass.
- Deposits happen every session; work done in a scope decides when it is
  looked at. One session is n=1: it cannot tell a recurring rule from a
  one-off.
- GLOBAL (`~/.claude/INTAKE.md`) is the global setup's intake; a cluster of
  its `gap` entries pointing the same way becomes a new-skill proposal.

## Done when

- Every actionable entry has a ladder decision the user approved, or stays with
  a line naming what it waits for.
- `check_values.py` is clean on every touched skill, the diff was read, the
  Merge log and every ledger row are written, the net ledger is in the log
  and the baseline is reset.
- The brief was read at the start and its changes (or "no change") were in
  the approval message; the pass's own lessons are deposited to this skill's
  intake.
- Every trigger has a destination: the target's `INTAKE.md` exists and the
  owner's end-of-session step deposits to it (`local/wiring.md`).

## Files

Each step names its reference. Also `references/sharing.md`,
`references/tooling.md` (every script, among them `scripts/skill_roots.py`,
which finds skills; the triggering check),
`local/` (the owner's wiring, deletable when sharing: the mining
and measure commands, the must-survive classes) and `projects/` (one
project's case notes, only as evidence a skill line cites).
