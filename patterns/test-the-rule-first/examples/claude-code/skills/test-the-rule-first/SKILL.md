---
name: test-the-rule-first
description: Use when creating or changing a written rule that steers agents, such as a skill, an agent file or a line in CLAUDE.md, or when handing that job to another agent. Also use when a rule exists but does not work. Triggers include "new skill", "put this in a skill", "this should be a skill", "I have said this three times now", "the agents skip this rule", "the skill never gets opened", "is anyone using this skill", "try it without the rule first", "will it hold under pressure".
---

# Test the rule first

A rule is a guess about what an agent will do. Only a fresh agent, one that
has seen none of your conversation, can show whether the guess is right. Look
at what it does without the rule, write for that, then look again.
"Rule" here means any text that steers agents, from one line to a whole skill.

A test-driven-development skill is useful beside this one, but nothing here
needs it. If you know that method, place the work like this:

- The task and its grading table are the test. The run without the rule is
  where it fails.
- The rule is the code: as little as the failure needs.
- The same task with the rule is where the test passes.
- Rewording is the refactor. Each one needs another run.

## Decide whether a rule is needed

Ask who will need this next, and where they will be working. Take the first
line that fits:

1. A program could catch the mistake for them. Build the check and write no
   prose.
2. Nobody will need it again, or they will find it in good public
   documentation. Write nothing.
3. They work in this same project. Put a line in its instruction file, and
   test the line with this method.
4. They work somewhere else and would not find it out alone. Write a skill.

Before you write a skill, finish this sentence: "After reading it, an agent
can ...". "Flash a board with the right cable" is an ending. "Know what went
wrong last time" is not: that is a note about the past.

The method covers new rules and edits of any size, documentation-only edits
included.

## Design for reach (before the baseline test)

A skill can be right in every line and still fail, because it loads in the
wrong session or loads where nobody can act on it. Before the baseline
test, fill in one row per role in the skill's MAINTENANCE.md (or the build
notes):

| Role | Calls the tool itself? | How it loads the skill | What it copies if it does not | Where the key technique must also live |
|---|---|---|---|---|

1. List every role whose work the skill should change. Include roles that
   never call the tool: agents that write briefs, runbooks, templates or
   harnesses for others to run, and the session that dispatches them.
2. For each role, name its load route: trigger words that role would type,
   a routing row in the project's CLAUDE.md, or a dispatch brief that names
   the file by path. A role told "no X calls" will not load a skill
   described as driving X, so give it a route that does not depend on the
   description.
3. For each role, name what it copies when it skips the skill: a project
   template, a script, the last job's output. Those are read every time, so
   the key technique goes there too, or a gate (a lint or a ready check,
   meaning a check that runs before the finished work is accepted) rejects
   the old form. New skill text does not displace a working file on
   disk.
   If you may not edit that file, or found none, hand back the exact line
   to add and name the file it goes in. Do not leave the cell at
   "unknown".
4. Write one behaviour test per role: a fresh agent given that role's real
   brief, graded on the two to four techniques that matter. Run it before
   writing and after. A trigger eval (a quiz that checks which skill a
   request loads) shows the skill loads; it does not show the skill is used.
5. Name who runs the tests. A worker that cannot spawn agents writes the
   scenarios and grading list to `<skill>/evals/behavior/` and returns them;
   its caller runs them. Until they run, the report says the skill is
   untested.

Evidence: in one project the agents that wrote work for others to run in a
program only one agent may drive never loaded that program's skill and copied
the project's runbook template; what changed their output was a read gate (a
required step that says to read the skill first) in that template, a
ready-check lint and a dispatch rule. Three workers that built skills from
the earlier, longer version of this skill could not run its baseline test,
because none could spawn agents.

### Write the grading table

Give each criterion one pass condition and one fail condition, both visible
in the output. For a rule that is not a skill, keep the tests in a folder
next to the rule.

Read `references/build-a-test-task.md` before you write the task.

## See the mistake first

Write no rule text until a fresh agent has done the task without the rule
and you have a record of what went wrong. Reading your own rule again is not
a run. The one exception is the next paragraph.

If you cannot start agents, write the test task and its grading table first.
Then you may write a draft from the facts in your brief, marked "untested".
Hand both back. Your caller runs the baseline without showing the draft, then
the run with the rule. A recorded failure can stand in for that baseline.

For an edit, "without the skill" means without the change: the present skill
stays loaded, only the grading table, the plan for the change and any handoff
note are off-limits, and an edit made too early is the only thing you undo
(inference, untested).

If you drafted a new rule before you wrote its test, delete the draft and
start from the record. With a draft in view, you tend to write the task that
the draft can pass, and the mistakes it does not cover stay hidden.
("Delete" here means only the draft of the new skill you are building now. Never delete a file of your user's without their yes.)

### Set up a clean run

1. Make a scratch folder outside the project. Put in copies of only the files
   the task needs. Fill it the same way for both runs, apart from the rule.
2. If an installed copy of a new rule would load by itself, take it out before
   the baseline (untested).
3. Name the off-limits files in the brief. In both runs: the grading table,
   the design note or plan, and any handoff note. In the baseline for a new
   rule, add the rule's folder. The run with the rule gets the rule text, but
   not `evals/`.
4. Forbid commits and project edits in the brief.
5. Apart from the rule, keep standing instructions and reachable files the
   same in both runs. Note them with the result.

A baseline agent that can read the rule's design note is not a baseline: in one build, 3 of 4 first baselines found that note and copied it, and reruns whose brief named the design note, the skill folder and a handoff document as an off-limits answer key showed the real failures.

### Run and record

Before the first run, write down how many runs you will do and what each
criterion needs for a pass. "Decide whether the rule holds" in
`references/fix-a-failing-rule.md` says how.

Give the task to the fresh agent. Fill in one form per run, from its output
and its report:

```
Run:                      without the rule / with the rule, number __
Each criterion:           pass or fail, with a quote from the output
Wrong turn:               step and file, and the agent's own sentence about it
Seen before:              no / yes, run __
To change in the task next time:
```

Copy that sentence exactly. You will quote it in the rule, and search later
runs for it.

(No failure? Write no rule, or leave the present rule as it is. But if your user has seen the mistake many times, one passing run is not the answer. Make the task closer to a real case and repeat, up to 5 fresh runs. If any run fails, that is the baseline, and you run with the skill as many times. If all pass, write no rule now and tell your user. Repeating is inference, untested.)

### Use a failure that already happened

A recorded real failure can replace the live baseline if it was collected
before any writing. Grade the record with the same table. Mark a criterion it
does not show as "not recorded". Rebuild the task from the record, and leave
out the correction that came later. If the rebuilt task differs from the
original, note it.

An audit-driven edit meets "See the mistake first" when its audit (the project's real
mistakes, checked against the skill as it stands) runs before any edit: those
mistakes are the failing test.

## Write only what the record calls for

In the build notes, put the number of a run beside each line of the rule: the
run whose mistake made you write that line. Take out a line that has no run.
An untested draft has no runs yet: do this step after the baseline.

What went wrong decides how the line is written. The examples use a skill for
flashing firmware and the workers that build it. Two are made up,
and say so.

**The caller had nothing to work with.** Workers could not run their tests, and left
nothing on disk for the caller. Their closing message now has to contain
this line: "Tests: run, or handed back at (path)".

**The right step depends on what happens.** The loader sometimes hangs at 99
percent although the board is already flashed. Name what the agent will see,
then the step: "When the loader stands at 99 percent, unplug the board and
plug it in again." "If it seems stuck" leaves the agent to guess.

**The reader could not use the result.** Made up: you wanted a short how-to
and got a manual. Write down what the person at the bench needs: "Four lines,
in this order: the cable, the button, the 99 percent hang, where the file
is." Hold the result beside that list. A fifth line is easy to see.

**The agent knew the rule and found a reason to skip it.** Made up: it wrote
"tested" with no run behind it, because the change was small. Write:
"'Tested' needs a run, whatever the size of the change." Quote the excuse in
the rule, so that the next agent recognises its own.

**The agent did not know a fact.** The white cable only charges. State the
fact at the step that needs it. We have not tested a form for this case.

One rewrite shows how to word a line:

> Before: Usually test the skill before you report, where feasible. This does
> not apply to workers that cannot start agents.
>
> After: Test the skill before you report. When you have no tool to start an
> agent, write the tests to `evals/behavior/` and report "untested".

The first version lets the agent decide what is feasible, and gives the exempt
worker nothing to do. In one build that asked for a test "if feasible", no
test ran. In the second, the agent can see which step is its own.

Put the key technique also in each copied file from the reach table, or in a
check that rejects the old form. Try this on copies. Change the real files
only after a pass and with your user's yes.

If the rule shapes behaviour, compare wordings before you run long scenarios:
read "Compare two wordings" in `references/fix-a-failing-rule.md`.

## Writing the Description

A skill's `description` says when to load the skill and what it covers:
trigger phrases in the words a user or a dispatch brief would use, the
symptoms, and one line naming the sibling skill for near misses (leave it out if there is no sibling skill). It starts
"Use when...", is written in third person, and never summarizes the skill's
steps, because an agent that reads a workflow summary follows it instead of
reading the skill. Length follows the triggers, up to the 1024-character
limit. Agents undertrigger (miss a skill they should load) more often than they overtrigger (load one they should not): in live trigger
evals every miss was an undertrigger.

## Run the same task with the rule

Give the same task, word for word, to another fresh agent that has the rule
(for an edit, the changed rule). Grade each criterion in a results file next
to the rule, with quoted evidence. A pass means the recorded mistake is gone.

(A criterion failed? Revise the skill and run again. A note for a later edit is not enough. Do not call the skill tested until it passes.)

Read `references/fix-a-failing-rule.md` when a run with the rule fails, or
when the agent obeys but gives a new excuse.

## Answer your own excuses

| You think | Do this |
|---|---|
| "It is one line." | Run one short task. A line can be misread too. |
| "I read it twice and it makes sense." | You know what you meant. Give it to an agent that has only the words. |
| "I saw this mistake today, so I know the fix." | Good: grade that record as the baseline. The fix still needs its run. |
| "I cannot start helpers." | Write the tests to disk first. Hand them back with any draft, and report untested. |

## Finish and report

Make a todo for each line and work through them:

- [ ] A rule is the right tool
- [ ] Reach table filled: every role, its load route, what it copies (Design for reach)
- [ ] Test runner named; two to four criteria per test, each with a pass and a fail condition
- [ ] One behaviour test per role run WITHOUT the skill, or written to `evals/behavior/` and handed to the caller if you cannot spawn agents
- [ ] One form filled in per run, reasons copied, off-limits files named
- [ ] Every line of the rule has a run beside it, and its form fits the mistake
- [ ] Description holds triggers and no steps
- [ ] Key techniques placed in each role's copy source or gate, not only in the skill
- [ ] Behaviour tests re-run WITH the skill and the copy-source changes
- [ ] Failed criteria revised and rerun; a rule that agents gain by skipping holds, as `references/fix-a-failing-rule.md` defines it
- [ ] Results file holds quoted evidence for each criterion
- [ ] With your user's yes, the dispatching session's instruction file has one line: a rule-building dispatch names this skill and says who runs the tests
- [ ] Finished skill committed, if skills are kept in git and the brief allows commits

Finish one rule before you start the next. Never batch: you could not tell
which rule worked.

Report the rule, the reach table, the paths of tests and results, and the
copied files you changed or propose to change. Say "tested", "untested" or
"failed". "Failed" means that the rule ran and a criterion did not pass: name
that criterion. Until a test has run, every report says "untested".
