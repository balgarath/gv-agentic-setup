# Check the report against the real files, with a separate reviewer

A helper agent says "done" and the session that gave it the task believes it, though the report is only the helper's own summary and can be wrong or leave out a requirement.
A separate reviewer with a fresh context checks the claim against the original requirement by reading the real files, can't edit or fix anything, and sends back a verdict word with its findings.

## The problem
A helper agent says "done", "tests pass" or "edge cases handled", and the session that gave out the task believes it. The report is the helper's own summary of its own work. It can be true and still not enough (the tests pass, but they test the wrong thing), it can be wrong, and it can leave out a requirement without saying so.
The user finds out later: a feature reported as finished fails on first use, a required file was never written, or a fix has to be done twice.

## The idea
Treat a done-claim as a claim, not as evidence. A done-claim is a helper's statement that its task is finished, in whatever form it arrives: a report, a change set or a finished piece of work. After it arrives, start a separate reviewer: a helper with a fresh context whose only task is to check the claim against the original requirement by reading the real files. The reviewer gets two things: the claim and the original requirement. It opens the real files, reads the real change and runs the real commands. It never accepts a statement from the report. Where the report and the files disagree, the files are the truth, and the disagreement is a finding of its own. The reviewer can't edit and never fixes, so it has no reason to make the work look finished. It writes the whole review to one file and sends back one verdict word, the path of that file and the top findings.

## How it works
Terms used below. A **helper** is an agent a session starts to do one task and report back. A **dispatch** is the message that gives it the task. It must carry everything the helper needs, because a helper usually can't see the conversation it came from. A **context** is everything the agent can see at this moment. A **verdict** is the single word a review ends in.

- **Separate reviewer.** A different agent from the one that did the work checks it, starting with an empty context. Relies on: helper agents. If your tool cannot do this: open a fresh session and paste the dispatch into it. Weaker: the same session re-reads the files against the requirement, point by point. Observed with helper agents. The fallbacks are untested.
- **Dispatch with claim plus requirement.** The dispatch carries the claim (report, change or finished piece), the original requirement, the mode, where the work is, and the one file the review goes into. It is plain text, so any tool can do it. Observed.
- **Files over report.** The reviewer never accepts "tests pass", "handled the edge cases" or "matches the spec" from a summary. It opens the files, reads the change and runs the commands. Relies on: file reading and a shell in the reviewer. If your tool cannot do this: without a shell, read the files and trace the path by hand, and say what could not be run. Observed. The no-shell fallback is untested.
- **Read-only reviewer.** The reviewer has no edit tool and can't start helpers. Its shell is for checks only: run tests, build, search, read history. No editing, saving to version control, publishing or installing. It may write one file, the review file, and nothing through the shell. Relies on: a tool list per agent type. If your tool cannot do this: state the same limits as instruction lines in the reviewer's prompt. Observed with a tool list. The instruction-only version is untested.
- **Reports, never fixes.** Problems are reported, even trivial ones. Fixes go to another helper. Observed.
- **Check order.** 1. Restate the requirement in one or two lines, so the dispatcher can catch a misread at once. 2. Find and read everything the claim touches, plus enough around it to judge it. 3. Exercise it where possible: run the tests, run the build, trace by hand when nothing can run. 4. Hunt for what the report did not mention: files that should have changed and did not, callers of changed functions, broken cross-references. Observed.
- **Spec-compliance mode.** Checks every stated requirement one by one, the dull ones too (documents updated, checklist rules followed, naming, paths). A missing item is a finding, and so is silent extra scope. Observed.
- **Default mode.** A dispatch that names no mode gets spec-compliance, and the reviewer says that it defaulted. Untested as a separate rule.
- **Quality mode.** Correctness first (logic errors, edge cases, error handling, race, injection and validation problems), then simplification (dead code, needless complexity, copies of helpers that exist already). Untested as a separate part.
- **Speed check.** A serial loop over independent units (files, items, checks) that takes more than about 30 s is a finding, with the parallel fix. It is medium severity when the loop sits on a gate that runs every build. Untested.
- **Findings rule.** Findings are ranked, most severe first. Each has a concrete reason and a file and line. A finding the reviewer can't point at is dropped. Observed.
- **Verdict words.** Exactly one of three: approved, approved with concerns (the dispatcher decides whether they block), rejected (says exactly what fails and where). A fourth answer, needs context, is given when nothing can be verified, with a list of exactly what is missing. The reviewer never guesses a verdict. Only "rejected" was seen. The other verdicts are untested.
- **Review file and short report.** The full review goes into one file: the restated requirement, every finding, and what was checked, how, and what could not be checked. An approval without evidence is worth nothing. The report back is the verdict word, the file's path and the top findings by severity and count, under 3,000 characters, never the review again. The dispatching session never retypes a hand-back to disk, because that puts the same text in its context twice. Relies on: file writing in the reviewer. If your tool cannot do this: the reviewer says the write was refused and returns the review in its report. Observed.
- **No exclusive tools.** The reviewer never drives an exclusive tool. An exclusive tool is a program that only one agent can safely drive at a time, because two would collide, for example any program an agent runs by controlling the desktop. Untested.
- **Model by review type.** Spec-compliance reviews run on a cheaper model. Routine quality reviews run on a stronger model. High-stakes reviews run on the strongest. Relies on: model choice per dispatch. If your tool cannot do this: use one model for all reviews. Untested. No comparison of models on the same review exists.
- **When to review.** High-stakes results are always reviewed. A build from a written plan gets one review over the whole change at the end, covering spec and quality. A review after a single task happens only when the user asks. Untested. It is a decision of the user, with no measured outcome.
- **Fix and review rounds.** Findings go to a helper to fix, then the checks run and the work is saved, then a fresh reviewer reads again, for at most 3 rounds. The last round must end with a fix or a planned follow-up, not with a review. Relies on: helper agents. If your tool cannot do this: do the rounds in fresh sessions. The first version of this rule failed (see "What went wrong for us"). The fallback is untested.

What is missing from this card, and what you lose:
- The original setup gave every helper shared report rules at its start (a fixed first status line, labelled lines), and an automatic check refused any report over the cap. Here the 3,000-character limit is an instruction only, with no enforcement.
- The original setup had a skill that writes the plan for a plan-driven build. You bring a plan of your own.
- Model names are left out. You name your own cheaper and stronger models.

## What you need
Must have:
- A way to give a task to a second agent that starts with an empty context. A fresh session that the user pastes the dispatch into is enough.
- The original requirement, kept as text, so it can be handed over.
- File reading for the reviewer.

Nice to have:
- A tool list per agent type, so "can't edit" is a fact and not a request.
- A shell for the reviewer, so it can run tests and builds.
- File writing for the reviewer, limited to one file.
- Model choice per dispatch.

## Build it
1. Look at what your user already has: how helpers are started, whether the original requirement is kept as text, what tools a helper can be given, and where notes go.
2. Smallest version: after a done-claim on work that matters, start a fresh agent with the claim, the original requirement and the instruction to check the files and never the report. Ask for one verdict word and findings with file and line. This alone catches a false or incomplete report.
3. Take away editing and helper-starting from the reviewer, and say that it reports and never fixes. This keeps the review independent and the work folder unchanged.
4. Add the check order and the two modes. This buys reviews that can be compared, and a misread of the requirement shows in the first line.
5. Add the review file and the short report. This keeps long reviews out of the dispatching session's context.
6. Add routing: which results get a review, which model, and what happens after each verdict, with a limit on rounds that ends on a fix.
7. An example for one harness is in [examples/](examples/). Read it for the mechanics and the wording, then fit it to your user.
8. Stop before you change anything. Go through "Ask your user first", fit the steps above to the answers, show your user the plan, and build once they agree.

## Ask your user first
- Which results count as high-stakes and always get a review? More reviews cost more time and usage. Fewer let more false claims through. The answer sets the routing in step 6.
- One review at the end of a build, or one per task? Per task finds problems earlier and costs a review each time. The answer sets "When to review".
- Which model does which review, or one model for all? The answer sets the model routing, or removes it.
- Does "approved with concerns" block? In the source the dispatcher decides each time. The answer sets what happens after that verdict.
- Where do review files go: a notes folder of the session, a review folder in the project, or a path named in each dispatch? The answer sets the review-file slot in the dispatch.
- What is the round limit (3 in the source), the report cap (3,000 characters in the source), and what happens to findings that are left when the limit is reached? The answers set the loop and the report instruction.
- May the reviewer run builds and tests that take long or use an exclusive tool? The answer sets the reviewer's shell limits.

## Other agents
What the example does, in tool-neutral terms. It has an agent definition for the reviewer, a page of rules for the dispatching session with a dispatch template, an invented sample task with two planted defects, a page that says what a working reviewer finds in it, and tests.
- When it runs: the dispatching session starts the reviewer after a done-claim.
- What it reads: the dispatch (mode, requirement, claim, where the work is, review file), then the files of the work.
- What it decides: one verdict word, or "needs context".
- What it outputs: one review file, and a short report with verdict, path and top findings.

What was run for real: the original reviewer definition, in regular use in one setup, across several projects, in the form described here. Also one trial of the sample task with the dispatch template and the original reviewer. The cleaned copy of the definition was not run in a session. The tests only cover that the definition keeps its tool list and verdict words, that the template has its slots, and that the sample task still has both planted defects while its own tests pass.

In your own tool, look for: a way to start a helper with an empty context and a limited tool list, a place for standing rules that the dispatching session reads, and a way to write one file from the helper.

## What went wrong for us
- Review returned in the report. An earlier rule made the reviewer return the whole review as its report. The dispatching session then typed each long review into a file itself, so each review sat in its context twice. The reviewer had no way to write a file. We fixed it by giving the reviewer file writing for one file only, the review file, and shrinking the report to verdict, path and top findings.
- Round limit ends on a review. A loop ran fix, checks, save, fresh reviewer, for up to 3 rounds. When the loop stopped after round 3, the findings of the last review were left unfixed, because the loop ended after a review, not after a fix. The proposed fix was to plan a follow-up cleanup, or run the last round's fix before the loop stops. We do not know that this fix was run.
- Helper file writes refused. In one session the tool refused helper file writes about half the time. The cause is unknown. The fallback is to say the write was refused and carry the content in the report. We saw this with other helper types. For the reviewer it is assumed.

## How to tell it works
- Run the example's tests. Expected: all pass.
- Give the reviewer the sample task with its report and requirement. Expected: "rejected", with the missing error for an empty title and the missing usage file both found, each with a file reference.
- Look at the work folder after a review. Expected: nothing changed except the one review file.
- Read a review file. Expected: the requirement restated at the top, and a list of what was checked and how.
- Signs that it is NOT working: the reviewer returns "approved" on the sample task; a review repeats sentences from the report as its evidence; a finding has no file and line; an approval has no list of what was checked; the reviewer fixed something; the full review appears in the dispatching session's context.

What we saw once: on an invented task, the work met three of five requirements and its own four tests passed. Its report said the fourth requirement was handled, which was false, and did not mention the fifth. A reviewer on a cheaper model, given the claim, the original requirement and the folder, returned "rejected" with both defects, each with file and line. It ran the tests, said that they passed and tested the wrong behaviour, wrote the review file, changed nothing in the folder, and added two low-severity notes of its own. This was one run. We have no count of how often a reviewer caught a defect that a report had hidden.

Untested: quality mode and the default-mode rule as separate parts, the verdicts "approved", "approved with concerns" and "needs context", model choice by review type, one review at the end against one per task, every fallback in this card, any other tool, larger changes, work that is not code, and whether a reviewer on the same model as the worker misses the same things the worker missed.

## Goes well with
This pattern works by itself. None of these is required.
- Keep raw detail out of the deciding thread, `patterns/keep-raw-detail-out/`: gives every helper the short-report habit that the review file and the report cap rely on.
- One stage per job, with a checkpoint, `patterns/one-stage-per-job/`: a stage boundary is a natural place for a done-claim, and so for a review when the user asks for one.
- Wrap-up and lessons, `patterns/wrap-up-and-lessons/`: review before a session closes, and record what the review found as a lesson.

## As of
2026-12-13. The model-by-review-type and when-to-review rules are the most likely to go stale first, as they are untested and depend on the models you have.
