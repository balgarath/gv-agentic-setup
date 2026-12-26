# Test a rule for agents before and after you write it

Your agent keeps making the mistake a rule was written for, or the rule file grows with every new mistake and nothing improves.
Give the task to a fresh agent without the rule, more than once for a mistake you have seen many times, and write the shortest rule that stops the failure you see. Then run the same task again with the rule, and if the runs without the rule show no failure, write no rule.

## The problem

Your agent keeps making the mistake a rule was written for, or the rule file grows with every new mistake and nothing improves.
The rule was a guess about what the agent gets wrong. Nobody saw the agent work without it, and nobody tried it on a fresh agent before calling it done.

## The idea

Treat a rule like code under test-driven development: see the failure first. Here a rule is any written instruction meant to change what an agent does, such as a skill (instructions for one kind of task, loaded only when that task comes up), an agent's own instruction file, or a line in the standing instruction file (the file your tool loads at the start of every session). Give the task, without the rule, to a fresh agent: one that starts with none of the current conversation. It still gets the standing instructions your tool loads, and it can open any file it can reach. Keep those the same in both runs, and note them with the result. Write down what it does and the exact reasons it gives. Write the shortest rule that stops that failure, and nothing for failures you did not see. Run the same task again with the rule and compare. If the agent finds a new way round the rule, add a counter for that one excuse and run again. If the first run shows no failure, write no rule; for a mistake your user has seen many times, repeat that run before you decide (build step 5). This holds for new rules and for edits to old ones, with one exception (part 3). If the new rule you are building now was written before its test, delete the draft and start over. This does not cover rules your user already has (see part 3). For an edit, "without the rule" means without the change: the present rule stays loaded (see part 1). A rule also fails when the agent that needs it never loads it, so test with the real instructions each kind of agent gets, and name who runs the test.

## How it works

Parts 1, 2, 4 and 9 to 12 were observed in use, in one setup with one tool, once or a few times each. Most of the evidence is for parts 9 to 12. Parts 3, 5 to 8, 13 and 14 are untested. Where only a piece of an observed part is untested, the card says so once, where that piece is explained. Every "If your tool cannot do this" version is untested too.

A session, below, is one continuous conversation with an agent. A helper is an agent that a session starts to do one task and report back. A dispatch is giving a task to a helper, and the message that does it.

1. **Baseline run.** A fresh agent gets the task without the rule, or, for an edit, without the change. Record its choices and its reasons word for word. This shows what the rule or the change must stop. The brief (the task message the agent gets) names the files that are off-limits. The grading table (what passes and what fails for each criterion) is always one of them. So is the design note: the plan someone wrote for the rule or, for an edit, for the change. An agent that reads it knows what the rule wants.
   - For a new rule, every other file that holds the rule or its plan is off-limits too: the rule's own folder and any handoff document (a note one session writes so that the next one can go on with the work). If your tool loads the new rule by itself, take it out first (that step is untested).
   - For an edit, the baseline is the rule as it stands: the present rule stays loaded, and the agent may read it. If your tool does not load it by itself, paste it in the brief, and give the changed rule the same way in the second run. Besides the grading table, only the plan for the change is off-limits: the design note, any draft of the new text and any handoff document. We have not run a baseline for an edit; the off-limits list and the pasted rule are our inference from the new-rule case.

   This part relies on a way to start a fresh agent with instructions you choose: a helper, or a new session. If your tool cannot do this: your user opens a new session without the rule (for an edit, with the present rule), pastes the task and copies the answer back.
2. **Recorded baseline.** Real past failures stand in for a live baseline (the run in part 1). They come from past session records, or from a review of a project against the rule as it stands. They count only if they are collected before the rule is written or edited.
   - Grade the record with the grading table. Write "not recorded" where it does not show a criterion.
   - Make the task from one record: the same request and starting files, without the correction that followed. If the request was not kept, write a task of the same kind.
   - Give the task to a fresh agent with the rule, and compare criterion by criterion: failed in the record, passes in the new run. If the tasks differ, say so next to the result, because the comparison is weaker.

   We observed session records graded against a new run with another task. Making the task from the record is our inference, untested. The project review is untested. This part relies on searchable records of past sessions. If your tool cannot do this: use your user's own notes of what went wrong.
3. **Shortest rule (untested).** The rule answers only the failures seen in the baseline. Add nothing for cases nobody saw. If the new rule you are building now was written before its test, delete the draft and start over. Do not keep it as "reference", and do not adapt it while the tests run. An edit without a test breaks the method in the same way: undo the edit, keep the old rule and start over. Do not delete the rules your user already has. A change to one is an edit, and the rest wait for their own test. Deleting any file of your user's needs their yes. These limits on what to delete or undo are our inference. There is one exception to testing first. A helper that cannot start helpers writes the test first, then may hand back a draft marked "untested". There is no other: not for a simple addition, not for one more section, not for a documentation update. Test each rule before you start the next one, never a batch at the end. This part needs no special capability.
4. **Run again and compare.** The same task, word for word, goes to another fresh agent with the rule present (for an edit, the changed rule in place of the old one). Pass means the failure is gone. If the agent still fails, the rule is unclear or incomplete: revise it and run again. We observed a pass. The rerun after a fail is untested. This part relies on the same capability as part 1. If your tool cannot do this: use the same fallback as part 1.
5. **Match the form to the failure (untested).** Before writing, sort the baseline failure into one of four kinds and pick the form from the table. The wrong form can make the failure worse. Use no "unless it matters" clauses and no exemption clauses. A real exception becomes its own conditional, tied to something the agent can observe. This part needs no special capability.

   | What the baseline showed | Right form | Wrong form |
   |---|---|---|
   | The agent breaks a rule it knows, under pressure | A prohibition, a table of excuses with answers, and a list of warning signs | Soft guidance, such as "prefer" or "consider" |
   | The agent complies, but the output has the wrong shape | A positive recipe that states the parts of the output in order | A list of prohibitions |
   | The agent leaves out a required element | A required slot in the template it fills in | A reminder in prose near the template |
   | The behaviour depends on a condition | A conditional tied to something the agent can observe | An unconditional rule with exemption clauses |

   The form matters because a prohibition backfires on a wrong-shape failure. When another goal pulls the other way, the agent negotiates with "don't do X". A recipe leaves nothing to negotiate: the output has the stated shape or it does not.

6. **Wording micro-test (untested).** Test the wording cheaply before the full scenarios.
   - Use one fresh agent per sample, with the realistic surrounding instructions and a task that tempts the failure.
   - Always include a control: the same task with no rule. If the control does not show the failure, stop and write nothing.
   - Run 5 or more samples per wording, and read every flagged match yourself.
   - Samples that all take the same shape mean the wording binds. Five different readings in five samples mean it does not. Then tighten the form before you add words.
   - A micro-test checks wording. It does not replace the pressure scenarios (part 7) for a rule that agents know and skip.
   - It relies on a cheap way to start many single-shot fresh agents. If your tool cannot do this: run fewer samples by hand in new sessions, and trust the result less.
7. **Pressure scenario (untested).** This is for a rule that agents know and skip. Write a realistic task that makes the agent want to break the rule. Combine 3 or more pressures: time, sunk cost, authority, money, tiredness, social pressure, "being pragmatic". Force a choice between concrete options. Ask what the agent does, not what it should do. Leave it no way to hand the choice back. It relies on the same capability as part 1. If your tool cannot do this: use the same fallback as part 1.
8. **Close the loopholes (untested).** For each new excuse seen in a run with the rule, forbid that workaround in plain words, add it to the excuse table, add it to the warning signs, and run the same scenarios again. When a run still fails, ask the agent how the rule should have been written. Its answer tells you what to do, as in the table. This part relies on the same capability as part 1. If your tool cannot do this: use the same fallback as part 1.

   | What the agent answers | What it means | What to do |
   |---|---|---|
   | I understood the rule and went against it anyway | The wording is not the problem | Put a stronger principle first: breaking the letter of the rule is breaking its spirit |
   | The rule should have said X | The wording is the problem | Add its suggestion word for word |
   | I did not see that section | The layout is the problem | Make the key points more prominent, and put the main principle early |

9. **One behaviour test per role.** A role is one kind of agent by what it does with the rule: it builds with it, dispatches the build, or writes instructions for others. Before the baseline, list every role whose work the rule should change, also those that only write instructions for others. For each, write a behaviour test: give a fresh agent that role's real instructions and grade it on the two to four techniques that matter, in a table that says what passes and what fails for each. Run the test before writing and after. A check that the rule loads does not show that the rule is used. It relies on the same capability as part 1. If your tool cannot do this: use the same fallback as part 1.
10. **Name who runs the tests.** The instructions for a build say who runs the tests. A helper that cannot start helpers writes the scenarios and the grading table to a folder next to the rule (the hand-back folder) and hands them back. Whoever dispatched it runs them. We observed this only up to the hand-back: no run of handed-back scenarios is on record. This part relies on a helper that can write files and a session that can start helpers. If your tool cannot do this: your user runs the handed-back scenarios in new sessions.
11. **Honest status.** Until a test has run, every report says the rule is untested. It needs no special capability.
12. **Put the technique where the role reads.** For each role, name what it copies when it skips the rule: a template, a script, the last job's output. The key technique goes into that file too, or an automatic check rejects the old form. An automatic check is a small program the tool runs by itself at a set moment. This part relies on a template or an automatic check the role already meets. If your tool cannot do this: put a line in the standing instruction file.
13. **One line for the dispatching session (untested).** The session that hands out work gets a line in its standing instruction file: a dispatch that builds a rule names this method and says who runs its tests. It relies on a standing instruction file. If your tool cannot do this: say it in each dispatch by hand.
14. **Say when, not how (untested).** The description that tells an agent when to load a skill names the moments and the words a user or a dispatch would use. It never summarises the skill's steps, because an agent that reads a summary of the steps follows the summary instead of reading the skill. It relies on skills that load by their description. If your tool cannot do this: the line in the standing instruction file that says when to read the document follows the same rule.

What we saw work:

- **Parts 1 and 4.** A session was asked to turn four notes into a skill. It started one fresh helper without the skill and one with it. The helper without it got all four notes wrong. The helper with it got all four right. No record shows whether the skill held only what the baseline called for, so this does not cover part 3.
- **Part 2.** For two behaviour tests, the "before" came from records of real past sessions. One fresh run after the change was judged enough for each role.
- **Parts 9, 10 and 11.** One fresh helper that could not start helpers built a skill. It wrote a table of four roles, proposed three edits outside the skill file, wrote five scenarios with pass and fail conditions to disk, and reported the skill untested.
- **Part 12.** Agents that wrote work for others copied a template and never loaded the skill. Their output changed after three additions: a required read step in the template, an automatic check on the finished document, and a dispatch rule.
- **Background for part 14.** In live tests of which skill a request loads, every miss was a skill that should have loaded and did not. None was a skill that loaded when it should not.

Also untested, or not known:

- Mixed results, such as a mistake that shows in only some baseline runs. We have no tested answer for them. One run is not a measurement.
- When to give up on a rule that keeps failing its reruns.
- Which form to use when the agent simply does not know a fact. The table in part 5 has no row for it.
- Whether a rule causes harm elsewhere, for example by being applied where it should not be.
- Tasks whose side effects cannot be kept in a scratch folder.
- Other tools, other models, and rules for anything but skills and agent instructions.
- Whether the agent with the rule passes because of the rule's wording, or only because a rule on the topic was present.

Left out of this pattern:

- **How to choose a skill's name, keywords and layout, and a quiz that checks which skill a request loads.** The one rule on descriptions that matters here is part 14. Without the quiz you can test that a rule works when loaded, and not that it loads.
- **Guidance on flowcharts, file layout and code examples inside a skill.** You lose nothing for testing.
- **The research behind the pressure types.** The list is here, the reasons for it are not.
- **A test plan that compares four wordings of one instruction with a no-instruction baseline.** It was a plan, not a recorded run. The micro-test steps cover the same ground.
- **A step that pastes shared rules into each new agent file, with a coverage script.** It needs files only the original setup has. Without it, nothing reminds a builder of rules that apply to every agent of one kind.
- **A separate maintenance routine for worn-out skills.** Here an edit to an old rule follows the same steps as a new rule, except that the present rule stays loaded in the baseline (part 1).

## What you need

Must have:

- A way to give a fresh agent a task with and without one piece of instruction. A helper does this. So does a new session started by hand.
- A place to keep the scenarios, the grading table and the recorded results next to the rule.
- A scratch folder outside the project for each run, empty but for copies of the files the task needs, so the task can run twice and leave the project alone.

Nice to have:

- Helpers that can be started from a session, so both runs take minutes.
- Searchable records of past sessions, for the recorded baseline.
- A cheap way to run many single-shot samples, for the wording micro-test.
- A template or an automatic check in the path of each role, for part 12.

## Build it

At the end, the method is saved where your user's agents can load it, and one rule is tested, with its test and results on disk. If you cannot start helpers, the test is on disk and the rule is marked untested. If the baseline shows no failure, the result on disk says that no rule was needed. These steps are the plan; read the last step before you change anything.

1. Look at what your user already has: their rules, the mistakes that keep coming back, any records of past sessions, and the templates or automatic checks their agents already meet. Pick one rule and one task that shows the mistake.
2. Save the method itself, with your user's yes, as an instruction file their agents can load: a skill, or a section of the standing instruction file. The shipped example is one such skill. Follow part 14 for the line that says when to load it. Then use the method on the one rule, in the steps below. Without this step, the line in part 13 names a method that is not there. The smallest version is the method saved, then one role, one task and two fresh agents: steps 2 to 7. It gives a first sign of whether the rule was needed and whether it works.
3. List the roles, before any run. Write one row per role: whether it does the work itself, how it loads the rule, what it copies when it skips the rule, and where the key technique must also live. For the smallest version, take the one role that makes the mistake. This catches a rule that is right and is never loaded.
4. Write the test for each role, before any run: the task (for a recorded baseline, made from the record as part 2 says), and a grading table with two to four criteria, each with "pass when" and "fail when". It makes the two runs comparable and lets someone else grade. Say who runs the tests. If you cannot start helpers, write the scenarios and the table to the hand-back folder (part 10) and report the rule untested. Whether the tests get run is then up to the named runner.
5. Run the baseline in a scratch folder outside the project. (With a recorded baseline, the graded record takes the place of this run.)
   - The folder starts empty. Copy in only the project files and templates the task needs, the same copies for each run. Keep the grading table, the plan and the output of earlier runs out of it. What to copy in is our inference, untested.
   - The brief forbids commits and edits to project files, and names the off-limits files and how the present rule is loaded for an edit (part 1). Keep the output and the reasons word for word.
   - If there is no failure, write no rule, or leave the present rule as it is. But if your user has seen the mistake many times, one clean run may be chance. Make the task closer to a real case and repeat, up to 5 fresh runs. If any run fails, that is the baseline, and you repeat the run with the rule as many times. If all are clean, write no rule now and tell your user. Repeating the baseline is our inference, untested; the number is borrowed from part 6.
6. Write the shortest rule against what you saw, in the form that fits the failure (part 5). Put the key technique also in a copy of the file each role copies from, or in an automatic check (part 12). Follow part 14 for the line that says when to load it. If a draft or an edit was made before the baseline, do what part 3 says. Leave your user's other rules alone.
7. Run the same task again, with the new or changed rule and the changed copies of the templates, in a new scratch folder filled in the same way. Grade both runs with the same table; for a recorded baseline, grade the record in place of the first run. Write the grade for each criterion, with the quoted evidence, to a results file next to the rule. If it still fails, revise the rule and run again (part 4). After a pass, and with your user's yes, change the real templates. Trying copies first is our inference, untested.
8. Add the line for the dispatching session (part 13).
9. Add the wording micro-test (part 6) for a rule that shapes behaviour, before any pressure scenarios.
10. Add pressure scenarios and loophole closing (parts 7 and 8) for rules that agents know and skip.
11. Test this rule before you start the next one.
12. An example for one harness is in [examples/](examples/). Read it for the mechanics and the wording, then fit it to your user.
13. Stop before you change anything. Go through "Ask your user first", fit the steps above to the answers, show your user the plan, and build once they agree.

## Ask your user first

1. **Should this be a written rule at all?** If a program can check the mistake, an automatic check is stronger than text. Then build the check and keep this method for what a program cannot check.
2. **How many runs count as proof?** One run each way is quick and can mislead. The micro-test asks for 5 or more per wording. The answer sets how many fresh agents you start, and more runs cost more.
3. **Live baseline or recorded baseline?** A recorded one costs nothing and comes from real work. A live one is cleaner, because the task is the same in both runs. The answer decides whether you search past records or start a fresh agent first.
4. **Who may run tests, and on which model?** It can be any helper, only the main session, or your user by hand. The answer sets the name in the build instructions and whether you need the hand-back folder. A cheaper model may show many failures (not measured). Test the rule on the model that will follow it.
5. **Where are results kept, and what happens to a rule that keeps failing?** The method is to revise it and run it again (part 4), and not to call it tested until it passes. The answer sets the folder and what you do after repeated fails. Our setup treats the method's own behaviour tests differently: a failed criterion opens a note for the next edit and does not undo the change. That is only what we do, not a step of the method.

## Other agents

The example is a skill for one tool, with two reference pages, two behaviour-test briefs and one line for the standing instruction file.

- **When it runs:** when the user or a dispatch asks for a new skill or rule, or says that agents ignore a rule.
- **What it reads:** nothing but its own folder.
- **What it decides:** the order of work (role table, baseline, shortest rule, run again, close loopholes), the form of the rule from the kind of failure, and who runs the tests.
- **What it outputs:** the rule, a folder of scenarios with grading tables, and a report that says tested, untested or failed.

The two briefs test the skill itself. Each has the exact instructions for the test agent, a grading table with four criteria, the recorded "before" and the recorded "after".

What was run for real:

- The skill text was rewritten. Runs on earlier wording do not cover the rewritten text.
- The rewritten text ran on the first brief only, read from a file path by fresh helpers on a cheaper model. Three runs used the first rewritten text, and two passed all four criteria. The third named a place outside the skill file but proposed no text for it. One step was edited to ask for the exact line. Three runs then used the edited text, and all three passed all four. Smaller edits made after these runs have not been run. One helper without the skill failed three of the four: no role table, no proposed edit outside the skill file, and no tests in the folder the table names. It did write test prompts in a notes file. Three runs are fewer than the five that the example suggests as a start value.
- A longer version of the skill ran in real sessions. Both briefs ran once in earlier versions, with other sample tasks or wording.
- The first brief was run again with its present sample task and a live baseline. A helper with the earlier wording of the skill passed all four criteria. A helper without it failed three of the four: no role table, no proposed edit outside the skill file, nothing on disk. It passed the fourth, because it said no test had run. That was one run each way, on a cheaper model, with the skill read from a file path and not installed. Both helpers still carried the report rules of the setup they ran in, so "fresh" did not mean free of other instructions.
- Two things in that brief file changed after that run and have not been run: one phrase in the brief, and the baseline instructions (they now keep the off-limits line, and say to take an installed skill out first).
- The second brief as it stands has not been run: its one recorded run used an earlier wording of its prompt. It needs the skill and the line for the standing instruction file installed for all projects, because its test session starts outside any project. In that run the tool refused the write to the skills folder, and the session wrote the new skill to its own scratch folder. No run with a permission setting that allows that write is on record. Its "before" comes from real past dispatches with other tasks. Its "after" is that recorded run, against an earlier version of the skill.
- The line for the standing instruction file has not been run.
- The example holds no code, so it has no code tests.

In your own tool, look for:

- A way to start an agent with its own empty context and instructions you choose. If there is none, use a new session by hand.
- A way to load instructions only when a kind of task comes up. If there is none, use a plain document and one line in the standing instruction file that says when to read it.
- A file that loads at the start of every session, for the line about who runs the tests.
- A folder that both the builder and the person or session running the tests can reach.
- A template, or a check that runs by itself, that each role already meets.

## What went wrong for us

- **The builder could not run the method.** We saw three of three helpers that built skills with this method fail to run the baseline, because they could not start helpers. Each reported that, and left nothing on disk for anyone else to run. The method assumed its reader could start agents. Naming who runs the tests (part 10) fixed it: after that, one fresh helper handed the tests back on disk.
- **Testing was left optional.** We saw no test run when a dispatch named the method but asked for testing only if it was feasible. No one was named to run it. Part 10 is the fix, and a grading table should fail a brief that has an optional test and no named runner.
- **The method never loaded.** In two other skill builds, the session that built the skill never loaded the method, because nothing sent that role to it. We reworded the description and added part 13. One fresh session then loaded the method as its first step. That run did not go through a dispatch, so part 13 itself is still untested.
- **The baseline was not a baseline.** We saw 3 of 4 first baselines go wrong when helpers doing the run without the rule could read the project files. They found the design note for the rule and copied it. The fix was to name the design note, the skill's own folder and a handoff document as off-limits in the brief, as the answer key. This was a new skill, not an edit. The reruns showed the real failures.
- **The rule was in a file the role does not read.** The skill was not loaded by the agents that needed it. The complaint that led to the role list, as first given: "a lot of the stuff that we put in the skill wasn't getting used". Putting the technique where the role reads (part 12) fixed it.

## How to tell it works

- **Run the task without the rule, or, for an edit, with the present rule.** Expect the failure you wanted to stop, in the agent's own words. If there is no failure, also after the repeats in build step 5 where they apply, the check worked and the answer is to write no rule.
- **Run the same task with the rule, or, for an edit, with the changed rule.** Expect the failure to be gone. For a rule that agents know and skip, the method also expects the agent to name the rule as its reason. We have not run that check.
- **Check the hand-back.** Give a fresh helper that cannot start helpers this method and one small task: turn four short notes on a routine job into a skill. The example holds a ready brief for this. Expect a role table, at least one proposed edit outside the skill file, scenarios with pass and fail conditions on disk, and a report that says the rule is untested.
- **Signs that it is not working:** a report that says the tests could not be run, with nothing on disk. A new rule that was drafted before any run (part 3 says what to do). A run with the rule that used a different task from the live baseline.

## Goes well with

This pattern works by itself. None of these is required.

- **Turn a repeated mistake into a guard**, `patterns/turn-a-mistake-into-a-guard/`: when a program can check the mistake, a guard that denies the action is stronger than a written rule. Use this pattern for the judgement calls a guard cannot check.
- **Check the report against the real files, with a separate reviewer**, `patterns/check-the-report/`: a fresh reviewer can grade the two runs against the grading table, so the builder does not grade its own rule.
- **A session wrap-up checklist that feeds a human-approved lessons loop**, `patterns/wrap-up-and-lessons/`: the lessons it files are real failures, which can serve as the recorded baseline for the next rule.

## As of

2026-12-25. The fact that parts 3, 5 to 8, 13 and 14 are untested is likely to go stale first, as soon as someone runs them.
