# Shared repos: git recipes for step 1

Loaded from SKILL.md step 1 when a repo holds other sessions' work, or the session ran in a
worktree. Each recipe comes from real use. SKILL.md holds the one-line rule; this file
holds the how.

## Whose hunks are these?

Concurrent sessions append to the same INTAKE.md and ledger files, so `~/.claude` routinely
holds other sessions' uncommitted entries next to yours (many intake entries
across several repos in one stretch).

- Bash: `git diff -- <file> | grep '^+## '` lists each new entry heading; match the dates
  and project tags against your own. (OBSERVED)
- `git diff <file> | grep '^+'` plus a project tag in each entry did it in one call.
  (OBSERVED)
- If every hunk in the file is yours, stage it by path. `git add -p` is interactive and
  unavailable here.

## Stage only your entry (hash-object recipe)

For a file another session has also modified. Worked in one build session (OBSERVED):

1. Build the index blob from `git show HEAD:<file>` plus only this session's entry.
2. `git hash-object -w <that temp file>` writes the blob and prints its hash.
3. `git update-index --cacheinfo 100644,<hash>,<file>` stages it (use the file's mode from
   `git ls-files -s <file>` if it is not 100644).
4. Append the same entry to the working file, so the working tree still holds both
   sessions' lines.

Check with `git diff --cached -- <file>` that only your entry is staged. Write the temp
file in the session scratchpad, not the system temp folder.

If you do not use the recipe, leave the file uncommitted and report it in row 1a.

## Deposits already committed

A long session's intake deposits can be committed by other sessions' merge passes before
its own wrapup, so `git status` shows nothing of this session's. Run
`git log --oneline -- <intake paths>` before reporting "nothing to commit". (OBSERVED:
entries deposited earlier had already been committed by later passes)

## Swept into another session's commit

In a shared checkout, anything left staged can land in another session's commit. A staged
`git rm -r` of a tools folder went out inside another session's commit, whose message does
not mention it; the reviewer found it, not wrapup. Stage in the same tool call as the
commit, and check with `git log --stat <pre-session commit>..HEAD -- <your paths>` for your
paths in commits you did not make. (OBSERVED)

## Branches

- Scope row 1b to branches this session created or checked out. In one project
  `git branch --no-merged master` printed many branches from other sessions.
  (OBSERVED)
- A branch owned by a live sibling session reads "kept, owned by live session"; check
  which sessions are live in your tool's session list (without one, ask the user) before
  treating a branch as abandoned. (OBSERVED)
- Agent worktrees made with `isolation: worktree` (in a harness that has it) are locked by
  the live session ("lock reason: claude agent ... (pid N)"), so `git worktree remove` and
  `git branch -d` fail during wrapup even when merged. Report them "merged,
  harness-owned": cleaned when the session ends, by the harness, or
  with `git worktree remove -f -f` after. Their branches are named `worktree-agent-<id>`.
  (OBSERVED: several merged worktree branches left)

## Worktree sessions

- The default branch is checked out in the main checkout, so "merge to main" is
  `git -C <main checkout> merge --ff-only <branch>`. (OBSERVED)
- The session's own branch cannot be deleted while its worktree exists: report it
  "merged and kept". Other sessions' `agent-*` worktree branches are not yours to delete.
  (OBSERVED)
- If the parent already merged the branch, `git branch --no-merged main` prints nothing;
  row 1b is PASS "merged; deleted on archive". (OBSERVED)

## Pushing

- A remote can deploy on push: one project's only remote is its deploy host, so
  `git push <remote> main` goes live (OBSERVED), and another
  project's master auto-deploys (OBSERVED). With no project rule,
  do not push; ask once, naming the deploy.
- Other sessions' commits ride along on a push when both sit on the default branch: several
  cases. List them with
  `git log origin/$B..HEAD --format='%h %ad %s'` (all sessions share one git author, so
  match by message and time), name the ones that are not yours, and ask before carrying
  any onto a deploying remote. (OBSERVED, several sessions)
- Push in its own tool call. The auto-mode classifier (in a harness that has an
  auto-approval mode) denied a combined
  heredoc + commit + push Bash call; Write, then commit, then push alone went
  through. (OBSERVED, more than once)
