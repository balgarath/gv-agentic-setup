# Wrap-up checklist

Run every step before a handoff, or before ending any session. A session is not "ready to
close" until each row of the output block (the numbered status lines under Output, at
the end) is PASS, or N/A with its reason. Keep it cheap:
one pass, no deliberation.

This is a cut of a longer checklist. The longer one also sweeps the session's lessons
into per-skill note files for a later merge pass, and ends with reflection questions the
user reads to catch blind spots; it also ships a recipe file for staging only your own changes in shared repos, which this folder does not.
Without the sweep and the questions, sessions end clean but nothing is learned.

**Low budget.** At high context or near the usage stop (the point where a usage limit
would stop the session), dispatch the mechanical rows (the report a project asks for at
session end, TODO moves) to one cheaper-model worker with the facts pasted in. The main
thread keeps git and the single commit. A row that cannot run reads N/A "deferred to
successor, <where>".

## 1. Git, in every repo this session changed

Name every repo and non-repo folder this session or its subagents wrote to: ask each
worker's report for its paths. Work often lands in a repo other than the working
folder. In each repo (the git snippets in this file need a POSIX shell; some of
them push, merge or delete branches, so run them only inside a real wrap-up, in the repo
it is about, never as a test of this file):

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
  Confirm subagent runs left no untracked files. Ask before discarding anything.
- **Shared files** (notes or ledger files several sessions append to) carry other
  sessions' uncommitted hunks (blocks of changed lines); if appended blocks start with a heading or tag naming their session or project, `git diff <file> | grep '^+## '`
  (or your tag) shows whose. Stage by path only when every hunk is yours; else stage only your own
  hunks, or leave the file and report it.
- **Left on purpose is not a FAIL.** Files awaiting the user's review, held for a named
  gate, or owned by a running operator or agent go in row 1a with owner and reason. Code
  committed unverified says so in the commit message.
- **Unmerged branches.** FAIL only for a branch this session created or checked out, until
  merged or the user says keep it; other branches are information ("kept, owned by live
  session": check which sessions are live in your tool's session list; without one, ask
  the user). Works with no remote. Worktree session: merge with
  `git -C <main checkout> merge --ff-only <branch>`.
- **With a remote:** `git log origin/$B..HEAD --format='%h %ad %s'` shows what is
  unpushed. Attribute each commit by message and time against this session's own (where
  sessions share one commit author): another session's unpushed commit is information
  in row 1b, not a FAIL. Name every commit this session did not make before pushing;
  carry them along only to a remote that does not deploy and when the user has not said
  otherwise, else ask. Cloud sessions (sessions running somewhere other than the user's
  machine, whose copy of the repo is lost when they end): push every commit before the session ends, never push to the default branch,
  use a feature branch and give the PR link. Local: merge or push as the project's
  CLAUDE.md says; with no project rule and a remote that deploys on push, do not push,
  ask once naming the deploy. Step 2 runs first and may gate it (for example a project's
  deploy risk check). Before any PR, so it carries no conflicts with the default branch:
  `git fetch origin && git merge origin/$B --no-edit`, resolve, commit, push. Push in its
  own tool call (an auto-approval mode refused a commit and a push combined in one call).
  No remote: N/A "no
  remote" (`git log origin/...` is fatal there).
- **Merged branches**, local only:
  `git branch --merged "$B" | grep -E 'claude/|feat/|fix/|worktree-agent-'` and report the list.
  Delete (`git branch -d <name>`) only the branches this session made (those it created, from its own notes), and only after the
  user says yes. A locked agent worktree's branch reads "merged, harness-owned".

**Still running (row 1c).** List what this session started that has not reported:
background agents, workflow runs, helper jobs, leases on an exclusive tool (this
session's claim on a program only one agent may drive at a time). Name each
with where its result lands. Not "ready to close" until each reports or is handed off
(handoff skill, step 2). Sessions this one started: a running one with its own brief
counts as handed off (name it); on a host that nests child sessions, an idle one is
archived with this session unless promoted to top level (moved out from under it), so
promote each that must outlive it; on a host that nests but cannot promote, keep this
session open while such a child must live, and name it to the user.

## 2. The project's own wrap-up steps

If the project has its own wrap-up skill, or a wrap-up section in its CLAUDE.md, run its
project-only steps (a deploy risk check, a staging sync, a different TODO path), each as
its own row. A step applies when its subject happened this session; an N/A names that. A
side or worktree session its parent forbids to write, merge or push hands repo-writing
steps to the parent and names them in the row. Then do any push or merge step 1 held
back.

## 3. Docs, TODOs and rules

- project docs named in the project's CLAUDE.md updated for what changed;
- items finished this session moved from the project's todo file to its done file, if it
  keeps them (N/A if it keeps none). Long session: finished items are the ones marked done
  now but not marked done in `git show <first session commit>~1:<todo file>`; move them with a small
  script written with the Write tool, not an inline heredoc (an inline heredoc mangled
  paths);
- any "when X, also do Y" rule the user stated this session is one line wherever the
  project keeps its rules (for example its CLAUDE.md), replacing what it supersedes.

Under step 2's parent restriction, hand TODO moves and doc edits to the parent with the
exact lines instead of committing them on your branch.

## Output

```
Wrap-up checklist
[PASS/FAIL/N/A] 1a Committed this session's changes (repos: ...); left on purpose: <file: owner, reason>
[PASS/FAIL/N/A] 1b No unmerged branches of this session; pushed or PR link (or: no remote)
[PASS/FAIL/N/A] 1c Nothing still running (or: <item> -> result at <where>, handed to <who>)
[PASS/FAIL/N/A] 2  Project wrap-up steps (which: ...)
[PASS/FAIL/N/A] 3  Docs, TODOs, CLAUDE.md rules
```

Every N/A carries its reason after a colon. Fix a FAIL before declaring the session ready
to close.
