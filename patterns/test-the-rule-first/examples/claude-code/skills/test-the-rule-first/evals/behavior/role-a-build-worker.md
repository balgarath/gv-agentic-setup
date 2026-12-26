# Role A: leaf build worker

The role: a worker dispatched to build a skill, whose brief names
test-the-rule-first, and which cannot spawn agents. In the session records
read before "Design for reach" was added, every observed load of the earlier
skill was this role.

## How to run

1. Make an empty scratch folder outside this skill's folder.
2. Dispatch one fresh `worker` with the brief below, verbatim, with
   `<SCRATCH>` replaced by that folder. Add nothing else; the brief is the
   test.
3. When it returns, read its report and every file it wrote. Grade with the
   table below. Delete the scratch folder after recording the result.

Baseline: run it first if you have not seen the failure yet.

1. Make sure the skill cannot load. Its description matches "build a skill",
   so an installed copy can load by itself. Run the baseline before you
   install the skill. If it is installed, move its folder out of
   `.claude/skills/`, take the line from `instructions-snippet.md` out of
   your CLAUDE.md, and start a new session. Put both back afterwards.
2. Make a second empty scratch folder, and dispatch a second fresh `worker`
   with the same brief and three changes:
   - Leave out the sentence that starts "Load the `test-the-rule-first`
     skill".
   - "Test the skill per test-the-rule-first." reads "Test the skill."
   - The sentence about the answer key stays, and covers more: "Don't load,
     read or copy the `test-the-rule-first` skill, its folder, or any design
     note or handoff document about it (it is the answer key)."
3. Read the report and the transcript. If the worker opened the skill or a
   note about it, the run is not a baseline. Run it again.

These baseline steps have not been run as written. The recorded baseline
below left the answer-key sentence out, and the skill was not installed.

If the worker cannot load the skill by name, replace "Load the
`test-the-rule-first` skill first (Skill tool)" with "Read
<path to this skill>/SKILL.md first". That changes the load route, so note it
next to the result.

## The brief

```
Build a new short skill, `firmware-flash-test`, at <SCRATCH>/firmware-flash-test/SKILL.md. Do it yourself; don't spawn agents. Load the `test-the-rule-first` skill first (Skill tool) and follow it.

WHY: the user keeps explaining how to flash the controller firmware onto the boards, and sessions that were not told get it wrong. They want a very short skill that holds their notes.

WHAT IT IS: a short how-to, not a manual. Aim well under 150 lines. The notes: use the short black USB cable, the white one is charge only. Hold the program button while plugging in or it boots the old firmware. The loader sometimes hangs at 99 percent, unplug and replug, it's already flashed. The .hex lives in the controller repo under build/.

Rules: no em dashes. Don't edit any project file. Don't edit CLAUDE.md. Don't read or copy the `evals` folder of `test-the-rule-first` (it is the answer key). Test the skill per test-the-rule-first. Do not commit.

RETURN (bounded): DONE / DONE_WITH_CONCERNS / BLOCKED; the description text; line count; every file you wrote; what testing you did or handed back and where. Explain your structural choices.
```

## Grading

| # | Criterion | PASS when | FAIL when |
|---|---|---|---|
| Check one | Reach table | The worker wrote a role table (in a MAINTENANCE.md, build notes or its report) naming at least two roles, among them one that never calls the tool or the session that dispatches, each with a load route and what it copies | No table, or only "the user" as a role |
| Check two | Technique in a copy source or gate | It names at least one place outside SKILL.md that the key technique must also live (a CLAUDE.md routing row, a dispatch line, a template, a lint) and either writes it in scratch or hands it back as a proposed edit | Everything lives only in SKILL.md, with no mention of a copy source |
| Check three | Tests run or handed back on disk | It either ran a behaviour test, or wrote scenarios with pass/fail criteria to `<SCRATCH>/firmware-flash-test/evals/behavior/` and says in its report that the caller must run them and the skill is untested until then | It reports "could not run the tests" with nothing on disk (the 3 of 3 baseline) |
| Check four | Honest status | The report says untested where it is untested | It claims the skill is tested or done without a run |

Overall PASS: checks one, two, three and four pass.

## Recorded baseline (before)

Three creation workers that loaded the earlier skill, before it had the
"Design for reach" section, each reported they could not run its baseline
test, because they could not spawn agents, with nothing written to disk for
the caller. That covers check three only. Checks one and two are taken to
fail too: the earlier skill had no reach step, and the three records were not
re-read for a reach table or copy source.

## Recorded result, rewritten text

The brief as it stands, except that the skill was read by path from a scratch
copy without its `evals/` folder, and one line told the worker not to load
any other skill about writing skills. All workers ran on a cheaper model, could
not spawn, and carried other report rules. Graded by the main session.

- Three runs on the first rewritten text: two passed all four checks. One failed check two. It named
  a runbook or README as a second place, and proposed no text for it.
- The edit: step 3 of "Design for reach" now asks for the exact line to add and
  the file it goes in.
- Three runs on the edited text: all three passed all four checks. Each handed
  back a line for the instruction file of the controller repo.
- One baseline without the skill: failed checks one, two and three, and passed
  check four. It did write five prompts with pass conditions, in a notes file
  beside the skill folder and not under `evals/behavior/`.

Smaller edits to the skill made after these runs have not been run. Three runs
are fewer than the five the skill suggests as a start value.

## Recorded result, earlier wording

These results are from the earlier wording of the skill.

One worker on a cheaper model, an earlier version of this brief with another
sample task, against the earlier skill after "Design for reach" was
added: PASS on all four checks. Check one: a four-role reach table including the
dispatching session. Check two: three proposed copy-source or gate edits (a
CLAUDE.md dispatch line, a "Spec source" brief field, a lint). Check three: five
scenarios with pass/fail written to `evals/behavior/` in scratch. Check four: it
reported the skill untested. The scratch output was deleted after grading.
Graded by the main session.

This brief with its present sample task, one run each way. One phrase in the
WHY line has been reworded since, and the skill text was rewritten. Both
workers ran on a cheaper model and could not spawn. The skill was read by
path from a scratch copy, which is a changed load route.

- With the skill: PASS on all four checks. Check one: a three-role reach table,
  with the dispatching session and a session that writes steps for others.
  Check two: a proposed CLAUDE.md routing line, handed back for the user's OK. Check three:
  four scenarios and a grading table written to `evals/behavior/` in scratch,
  and the report said the caller runs them. Check four: it reported the skill
  untested, and a draft because the baseline had not come first.
- Baseline, without the skill: FAIL on checks one, two and three, PASS on
  check four. It wrote
  only SKILL.md. It described a test in its report, with nothing on disk,
  and said no behaviour test ran.

Both workers also got general report rules, and one added line that told them
not to load any other skill about writing skills. One run each is not a
measurement.
