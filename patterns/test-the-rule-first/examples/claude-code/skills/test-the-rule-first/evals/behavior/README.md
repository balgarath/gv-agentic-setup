# Behaviour tests - test-the-rule-first

Written by a dispatched worker that could not spawn agents, so it wrote
these briefs and handed them back; the session that dispatched it runs them.
Role A has recorded runs of its sample task. Three used the first rewritten
text, and two passed. Three used the text after an edit, and all passed.
Smaller edits made since have not been run. One baseline ran without the
skill. The results are in the role A file. The role B
prompt as it stands has not been run, so the skill is untested against that
role. Each brief says what changed since its last run.

| Brief | Role | Who runs it | Grades |
|---|---|---|---|
| `role-a-build-worker.md` | Leaf worker told to build a skill (cannot spawn) | The main session dispatches one `worker` | Reach table, technique placed in a copy source or gate, tests run or handed back on disk |
| `role-b-dispatcher.md` | Main-thread session told "make a skill for X" (can spawn) | You start one fresh top-level session | Names test-the-rule-first in the brief, says who runs the tests, runs what comes back |

## Before and after

- After: the skill as it is in this folder, and your global CLAUDE.md with
  the line from `instructions-snippet.md`. Role B needs both in your home
  configuration, not in a project: its session starts outside any project.
- Before: the same brief with the skill left out. Each brief says how to run
  its baseline. An installed skill can load by its description, so run the
  baseline before you install it, or take it out first. Both roles already
  have recorded baselines from real work (see each brief), so one fresh
  after-run per role was judged enough. A live baseline run is optional.

## Recording results

Write each run's grade (PASS or FAIL per criterion, with the quoted evidence)
to `results-<date>.md` in this folder. A failing criterion opens a note for
the next edit of the skill; it does not revert the change.
