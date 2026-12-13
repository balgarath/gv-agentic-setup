---
name: session-wrapup
description: Use before ending any session, when the user says wrap up, done for today, close out, or ready to close. The mandatory cleanup checklist - git state in every repo the session touched, the project's own wrapup steps, docs and TODOs, the intake sweep that deposits what each skill should learn, intake counts, and the reflection questions.
---

# Session wrapup

Run every step. A session is not "ready to close" until each row of the output block (the
numbered status lines under Output, at the end) is PASS, or N/A with its reason. Keep it
cheap: one pass, no deliberation. The merge pass (`lessons-pass`, a later pass that the
user approves, which works the deposited notes into the skills) judges what this skill
deposits; this skill only deposits it. Tags in brackets (OBSERVED, TESTED, ASSERTED, DOC)
say how a line is known: `../lessons-pass/references/provenance-tags.md`.

**Low budget.** At high context or near the usage stop (the point where a usage limit
would stop the session), dispatch the mechanical rows
(project report, TODO moves, deposits from an explicit findings list) to one cheaper-model
worker with the facts pasted in. The main thread keeps git and the single commit. A row that
cannot run reads N/A "deferred to successor, <where>". (OBSERVED)

## 1. Git, in every repo this session changed

Name every repo and non-repo folder this session or its subagents wrote to: ask
each worker's report for its paths, and include any skills repo you deposited to. Work often lands in a repo other than the
working folder. In each repo:

```bash
git status --porcelain
B=$(git symbolic-ref --quiet --short refs/remotes/origin/HEAD 2>/dev/null | sed 's#^origin/##')
[ -n "$B" ] || for b in main master; do git show-ref --verify --quiet "refs/heads/$b" && B=$b && break; done
[ -n "$B" ] || echo "no main/master: name the default branch by hand"
echo "default=$B remote=[$(git remote)]"
[ -n "$B" ] && git branch --no-merged "$B"
```

- **Commit only what this session changed**, staged by path. List the rest and leave it
  alone: harness files (`.claude.json`, files the harness manages itself, a
  `settings.json` edit you did not make), another session's work, the user's own edits.
  Confirm subagent runs left no untracked files.
  Ask before discarding anything.
- **Shared files** (a skill's `INTAKE.md` notes file, see step 4; ledgers) carry other
  sessions' uncommitted hunks (blocks of changed lines); `git diff <file> | grep '^+## '`
  (or the project tag) shows whose. Stage by path only when every hunk is
  yours; else stage only yours (the hash-object recipe in `references/shared-repos.md`)
  or leave it and report. Before "nothing to commit", check `git log` on the intake paths: a merge pass may
  have committed your deposits.
- **Left on purpose is not a FAIL.** Files awaiting the user's review, held for a named
  gate, or owned by a running operator or agent go in row 1a with owner and reason. Code
  committed unverified says so in the commit message.
- **Unmerged branches.** FAIL only for a branch this session created or checked out, until
  merged or the user says keep it; other branches are information ("kept, owned by live
  session": check which sessions are live in your tool's session list; without one, ask
  the user). Works with no remote (TESTED). Worktree
  session: merge with `git -C <main checkout> merge --ff-only <branch>`.
- **With a remote:** `git log origin/$B..HEAD --format='%h %ad %s'` shows what is
  unpushed. Attribute each commit by message and time against this session's own (where
  sessions share one commit author): another session's unpushed commit is
  information in row 1b, not a FAIL. Name every commit this session did not make before
  pushing; carry them along only to a remote that does not deploy and when the user has
  not said otherwise, else ask (4 cases, `references/shared-repos.md` Pushing). Cloud
  sessions (sessions running somewhere other than the user's machine, whose copy of the
  repo is lost when they end): push every commit
  before the session ends, never push to the default branch, use a feature branch and
  give the PR link. Local: merge or push as the project's CLAUDE.md says; with no project rule and a
  remote that deploys on push, do not push, ask once naming the deploy. Step 2 runs first
  and may gate it (for example a project's deploy risk check). Before any PR, so it
  carries no conflicts with the default branch: `git fetch origin && git merge origin/$B
  --no-edit`, resolve, commit, push. Push in its own tool call (an auto-approval mode
  refused a commit and a push combined in one call). No remote: N/A "no remote" (`git log origin/...` is fatal there, TESTED).
- **Merged branches**, local only: list them with
  `git branch --merged "$B" | grep -E 'claude/|feat/|fix/|worktree-agent-'` and report the list.
  Delete (`git branch -d <name>`) only the branches this session made, and only after the
  user says yes. A locked agent worktree's branch reads "merged, harness-owned".

Recipes and their sources (hunk staging, whose-hunk checks, worktree branches,
deploy-on-push remotes): `references/shared-repos.md`.

**Still running (row 1c).** List what this session started that has not reported:
background agents, workflow runs, helper jobs, leases on an exclusive tool (this
session's claim on a program only one agent may drive at a time). Name each with
where its result lands. Not "ready to close" until each reports or is handed off to a
successor session. Sessions this one started: a running one with its own brief counts as
handed off (name it); on a host that nests child sessions, an idle one is archived with
this session unless promoted to top level (moved out from under it), so
promote each that must outlive it (OBSERVED); on a host that nests but cannot promote, keep this
session open while such a child must live, and name it to the user.

## 2. The project's own wrapup steps

A personal skill shadows a project skill of the same name (DOC, the harness's skills
docs), so a project's
`.claude/skills/session-wrapup/SKILL.md` never runs by itself. If the project has one, or a
wrapup section in its CLAUDE.md, run its project-only steps (a deploy risk check, a staging
sync, a different TODO path), each as its own row. A step applies when its subject
happened this session; an N/A names that. A side or worktree session its parent forbids to
write, merge or push hands repo-writing steps to the parent and names them in the row.
Then do any push or merge step 1 held back.

## 3. Docs, TODOs and rules

Per the project's CLAUDE.md and your global standing rules:
- project docs named in the project's CLAUDE.md updated for what changed;
- items finished this session moved from the project's todo file to its done file, if it
  keeps them (N/A if it keeps none). Long session: finished items are the ones marked done
  now but not marked done in `git show <first session commit>~1:<todo file>`; move them with a small
  script written with the Write tool, not an inline heredoc (an inline heredoc mangled
  paths);
- any "when X, also do Y" rule the user stated this session is one line wherever the
  project keeps its rules (for example its CLAUDE.md), replacing what it supersedes;
- if you keep a concept register (one block per rule that applies to more than one agent,
  skill or project, naming every file that carries it), a rule this session or its workers
  added or changed has its block added or updated, and each file the block names that does
  not yet carry the change gets an entry in its owner's intake. A cross-cutting rule
  changed with no register entry went unnoticed by every later pass.

Under step 2's parent restriction, hand TODO moves and doc edits to the parent with the
exact lines instead of committing them on your branch.

## 4. Intake sweep

Findings go to `INTAKE.md` files, never into a skill's reference files mid-session; one
session is n=1. A skill being wrong outranks a new finding: a wrong fact costs time every
session until fixed. Walk once per skill:

1. **List the skills** this session loaded (Skill calls, SKILL.md reads), plus those it
   should have: a task matched a skill's description and ran without it. One scan is enough.
2. **For each skill, three questions**, one line each or "nothing":
   - What cost time that this skill should have prevented?
   - What did the skill say that was wrong, or leave out that the session needed?
   - What did the session learn that the skill lacks: a tool fact, a trap, a technique
     and the project it worked on, a gap?
3. **Deposit each non-empty answer** as one entry in that skill's intake:
   ```
   ## <date> | <fact|trap|measurement|conflict|gap|technique> | proposed home: <file section>
   <the claim; how it was verified; version or project; cost if known>
   ```
   Name the project. Do not pre-judge rule vs technique (the merge pass decides), and do
   not skip an entry because it is small. An entry with no "how verified; version" clause
   says UNVERIFIED (one curation pass: 34 of 44 one-liners lacked it, 4 could not be reproduced at triage).
   **Running deposits file.** A long or many-dispatch session keeps one project file of
   deposits as it goes, one bullet per finding with its skill tag and how-verified clause;
   at wrapup one worker files it. A
   session that cannot commit to the repo that holds the skills (no commit rights there) relays the file's text
   to the session that can. Findings already in committed files
   get one pointer entry per skill.
4. **Rule lines.** Any rule line this session added to a CLAUDE.md, skill or agent file
   without an intake entry gets one now (project `.claude/INTAKE.md`, or GLOBAL, the
   global notes file `~/.claude/INTAKE.md`): `status: provisional` (kept until a merge
   pass confirms or removes the line) with the user's words and the session id. One added to a CLAUDE.md
   with no words of theirs comes back out, its text kept in the entry as a note; own lessons
   are intake only.
5. **Nothing fits:** `~/.claude/INTAKE.md`, tagged `gap`. Plugin skills
   also go to GLOBAL (overwritten on
   update, ASSERTED). Project skills (`<project>/.claude/skills/<name>/`):
   GLOBAL, tagged `project:<project>/<name>`; step 5's counter reads only
   `~/.claude/skills` unless given `--project`, plus the cwd project and the projects
   listed in its optional baseline registry (format in the script's docstring).
6. **Last, the same three questions about this wrapup run**, to
   `~/.claude/skills/session-wrapup/INTAKE.md`; its lessons only show while it runs.

Personal skill: `~/.claude/skills/<name>/INTAKE.md`. Create it
from the stub when absent, then append:

```bash
N=<name>; S=~/.claude/skills/$N/INTAKE.md
test -f "$S" || sed "s/SKILLNAME/$N skill/" ~/.claude/skills/session-wrapup/INTAKE-stub.md > "$S"
```

## 5. Intake counts

```bash
python -I ~/.claude/skills/lessons-pass/scripts/intake_list.py --counts
```

Paste the output as printed (open and held per skill, skills with no intake file, due
scopes). The script also writes a state file of due scopes (`~/.claude/lessons-data/pass-due.json`)
that the lessons pass reads. Without the script, count by hand: per intake file, the dated
`## 2...` entry headings, and of those the ones with a `**Held <date>:**` line; apply
the due thresholds in `../lessons-pass/references/passes.md`. A hand count was wrong
once where the script was right, so say the count is by hand. Name each due scope and its reason, and put them in the handoff brief (the note this session writes for a successor session, if it has one). Do not run a pass during wrapup.

## 6. Reflection

Answer each in a few plain lines. The user reads these to catch blind spots, so name things.

1. What in this session's output would you not bet on, and what would check it?
2. What did the instructions leave open that you filled with a guess, and what did you guess?
3. What did you do more than once that a script, hook or skill line would have done once? (If a skill fits, that answer is a step 4 deposit.)
4. What should the user do differently next time, and what should the next session start with?
5. Did any run exceed 10 minutes, and could a smaller run have proven the same thing? If yes, file the lesson now: agent file or skill intake; if no skill fits, a note in the project's own intake file.

## Output

```
Wrap-up checklist
[PASS/FAIL/N/A] 1a Committed this session's changes (repos: ...); left on purpose: <file: owner, reason>
[PASS/FAIL/N/A] 1b No unmerged branches of this session; pushed or PR link (or: no remote)
[PASS/FAIL/N/A] 1c Nothing still running (or: <item> -> result at <where>, handed to <who>)
[PASS/FAIL/N/A] 2  Project wrapup steps (which: ...)
[PASS/FAIL/N/A] 3  Docs, TODOs, CLAUDE.md rules
[PASS/FAIL/N/A] 4  Intake sweep: <n> entries to <skills>; wrapup's own: <n>
[INFO         ] 5  Intake counts: <pasted>; due for a pass: <scopes or none>
[PASS         ] 6  Reflection answered below
```

Every N/A carries its reason after a colon. Fix a FAIL before declaring the session ready
to close.
