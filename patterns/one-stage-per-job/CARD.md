# Give each helper one stage of a build job, and make it leave a checkpoint

A helper agent that gets a whole build or fix job in one go fills its context, repeats full runs that prove nothing new, and leaves nothing on disk when it stops halfway.
Cut the work into stages, give one helper one stage, and have it write a checkpoint that a fresh helper starts from.

## The problem
A helper agent that gets a whole build or fix job in one go loops: change, run everything, look, change again. Its context fills up, it burns time on full runs that prove nothing new, and when it stops halfway nothing on disk says what is done.
Your user sees long waits, a helper that reports late or not at all, and the same full run started again and again.

## The idea
Cut build and fix work into stages and give one helper one stage. A stage is one part, or one batch of fixes, with its own checks (called gates). When the gates pass, or the helper has used about 100 tool calls, it writes a checkpoint and hands back. The checkpoint holds four things: what is done, where the files are, the exact values it settled on, and the next stage. The next stage goes to a fresh helper that starts from the checkpoint, not from the old conversation. Before any long command, the helper writes down the smallest run that would prove its last change. If the plan still needs more than 12 minutes, or the same long command is about to start a third time, the helper does not start it. It returns a run plan, and the agent that handed out the work decides. Small stages keep each helper's context small, and the checkpoint means a stop never loses the work.

## How it works
Words used here. The orchestrator is the agent that talks to the user and hands out tasks. A helper is an agent the orchestrator starts to do one task and report back. A dispatch is the message that gives it the task. A hand back is the helper ending its run and sending its report. A long run is a command expected to take minutes, not seconds (over 5 minutes, or any background run).

- **One stage per dispatch.** The orchestrator sends build and fix work one stage at a time. The dispatch names the files the stage starts from (caches, hashes, a progress file) and asks for a checkpoint hand-back at the stage end. It also carries the stage map: which stages are independent, and the parallel unit inside each stage. Independent stages go out together, to separate helpers. A stage that needs orchestration of its own, or outlives the session, becomes a fresh session, never a helper that starts its own helpers. Relies on helper agents with their own context. If your tool cannot do this: run one stage per session yourself, write the checkpoint, and start a fresh session from it. Observed to work with helpers. The fallback is untested.
- **Stage budget and checkpoint.** The helper stops at the stage boundary: when the stage's gates pass, or near 100 tool calls. It writes the checkpoint (done, file paths, exact values, next stage) to a file in the job folder and hands back with the path. Relies on a helper that can write files. If your tool cannot do this: put the four checkpoint items in the report itself. Observed to work. The fallback is untested.
- **Fresh helper from disk.** A helper is not resumed after its second hand-back. A fresh helper is briefed from the checkpoint and the files. A return forced by a turn limit counts as a hand-back. Relies on a way to start a new helper. If your tool cannot do this: start a fresh session from the checkpoint file. Untested.
- **Long-run checkpoint.** Before a command expected to run over 5 minutes, any background run, or a second launch of a command that ran over 2 minutes, the helper writes down: what changed, the smallest run that proves it, what can be skipped, cached or run side by side, and what it will do meanwhile. Between tries it rebuilds and rechecks only what changed. A full run needs a reason: the change could reach stages the small run missed, or the output is about to be shipped or handed over, and the helper says which. The helper's report carries a line "longest run: command, minutes, launched N times", so the orchestrator can see repeated launches after the hand-back. Relies on an instruction the helper reads at its start. If your tool cannot do this: put the same lines in each dispatch message. Untested.
- **Run plan instead of a start.** If the plan still needs over 12 minutes, or it is the third launch of the same long run, the helper stops and returns the status "needs context" with a run plan: the command, the expected minutes, why, and the alternatives it rejected. The orchestrator has a stronger model read the plan before it sends the work out again. Relies on a report format with a status word. If your tool cannot do this: put a plain sentence at the top of the report, "not started, run plan follows". Untested.
- **Automatic long-run check, current form.** A small check that your tool runs by itself before each shell command. It reads the command, its timeout and its background flag. It counts launches per session, for commands with a timeout over 2 minutes or in the background. The full advice appears once per agent per session. Later it is one line with the launch count. From the third launch of the same command it adds the run-plan line every time. It only advises and never blocks. Relies on a pre-command check that can read the command, its timeout and its background flag and add text, plus a small state file per session. If your tool cannot do this: use the instruction lines alone. Untested. An earlier form failed (see "What went wrong for us").
- **Time budget and progress file.** The dispatch names a time budget per try, the stage timings, and which files own which parts and which checks read them. A helper that runs anything over 5 minutes writes each stage it reaches to a progress file. The orchestrator reads it at the first long launch and every 10 minutes. It stops a helper that works on a stage that cannot matter, repeats an identical full pass, or is at double its budget with no report. Relies on an orchestrator that can read files while a helper runs, and stop it. If your tool cannot do this: ask the helper for the report line "longest run: command, minutes, launches" and judge after the hand-back. Untested.
- **Parallel inside the job.** A loop over independent units that take more than a few seconds each runs as separate processes. The pool is near the number of processor cores minus 2, and smaller when units are heavy on memory or the machine is shared. Units whose input hash did not change are skipped. Units that share one device run one at a time. The helper reports wall time against serial time. Independent tool calls go out in one message, and long runs go to the background while the helper works. Relies on a shell that can start processes. If your tool cannot do this: run the units in a row and still skip the unchanged ones. Observed to work. The fallback is untested.
- **Edit, don't rewrite.** The helper changes an existing file with a targeted edit: one call per change, and the replace-all option for repeats. It never uses a script that patches or rewrites the file in one go. It writes a whole file only when the file is new, most of it changes, it is a generator's output (change the generator and rerun, never edit the output by hand), or the edit failed twice on one spot. Relies on an edit tool that replaces part of a file. If your tool cannot do this: use a patch command. Untested.
- **Context-limit stop.** A helper whose context nears a set size (about 220 thousand tokens in the source; a starting value to tune) stops, writes a RESUME note in the job folder (done, file paths, exact values, next step) and hands back. It is the stage checkpoint with a different trigger, a backstop for a stage that was cut too big. Relies on an instruction the helper reads at its start, and a way for the helper to know its context size. If your tool cannot do this: use the stage budget alone. Untested.
- **View each image once.** A helper that judges images looks at each one once, writes PASS or FAIL and one line why, and does not reopen it. Images that belong together are opened together, judged, and then left. An image made after a fix is a new image. About 3 image views per dispatch; more means the stage is too big. Re-viewed images were measured as one of the three largest fillers of the worst contexts. The rule's effect was not measured. Relies on an instruction the helper reads at its start. If your tool cannot do this: put the same line in each dispatch. Untested.
- **Rules at helper start.** The helper-side rules above are added to the context of each build-capable helper when it starts. Relies on an automatic check at helper start that can add text. If your tool cannot do this: put the rules in the helper's own instruction file, or in each dispatch. Observed to work. The fallback is untested.

What is left out. Two unrelated checks that shared a file with the long-run check (a table of command rules, and a scan for secrets before a push) belong to other techniques, and you lose nothing here. The general rules for helper reports (size limit, notes file, no helpers of helpers) are left out. Only the status line is kept, because the run plan needs a status word. If you have no report format, add one. You must supply samples of a "unit" from your user's own work.

## What you need
Must have:
- Helper agents with their own context, or the will to work one stage per session.
- A place on disk that the orchestrator and the helpers both read and write.
- Work that can be cut into stages with a check at each boundary.

Nice to have:
- An automatic check before each command that can see a timeout or background flag and add text.
- An automatic check at helper start that can add text.
- A status word in the helper's report that the orchestrator acts on.
- An orchestrator that can read a progress file and stop a helper while it runs.

## Build it
1. Look at what your user already has: how build and fix jobs are handed out today, whether helpers exist, where files can be shared, and what a full run costs in minutes.
2. Write one line for the orchestrator: build and fix work goes out one stage per dispatch, with a checkpoint hand-back. Write one line for helpers: stop when the gates pass or near 100 tool calls, write the four checkpoint items, hand back. This alone gave the measured gain.
3. Add the stage map to the dispatch. Say which stages are independent, and send those out together.
4. Add the long-run checkpoint lines and the run plan. This buys back time lost in full runs that prove nothing new.
5. Add parallel units and "edit, don't rewrite" for helpers. The first buys wall time inside a stage. The second keeps the helper's context small.
6. Add the fresh-helper rule, the time budget and the progress file for the orchestrator.
7. If your tool has an automatic check before each command, add the long-run check in its current form only. It keeps the launch count that the third-launch rule needs. Do not expect advice alone to change behaviour.
8. An example for one harness is in [examples/](examples/). Read it for the mechanics and the wording, then fit it to your user.
9. Stop before you change anything. Go through "Ask your user first", fit the steps above to the answers, show your user the plan, and build once they agree.

## Ask your user first
- What is a stage in your work? The source used one part or one batch of fixes. Smaller stages mean more dispatches and smaller contexts.
- What stage budget fits? The source used about 100 tool calls, and a higher number for one helper type with long stages. Lower it if helpers still fill their context.
- How long do your full runs take? The source used 5 minutes (plan first), 2 minutes (counts as a long launch when repeated), and 12 minutes or a third launch (run plan). They fit jobs whose full run takes many minutes. Scale them to your user's own run times.
- Should the automatic check only advise, or block? The source's check only advises. A check that blocks the third launch is stricter, and it can stop a run that was right.
- Who reads a run plan? The source used a stronger model. Your user may want to read it.
- What pool size for parallel units, and which devices take one job at a time?
- Where do checkpoints live, and what are they called?

## Other agents
The example has two automatic checks, two instruction documents, the settings lines that wire the checks, and tests.

The first check runs before each shell command. It reads the command, its timeout and its background flag. It stays silent for short commands. For a command with a timeout over 2 minutes, or in the background, it counts the launch in a small state file for the session. It adds advice when the timeout is 5 minutes or more, when the run is in the background, or when the command is a repeat. The first time an agent sees it, the advice is the full paragraph, which ends with the 12-minute run-plan rule. Later it is one line with the launch count. From the third launch it adds the run-plan line. It never blocks, and on any error it does nothing.

The second check runs when a helper starts. If the helper's type is on a short list, it adds the helper rules document to the helper's context. For other types, bad input or a missing document it does nothing.

The helper rules document holds the status line, the stage budget, the long-run checkpoint, the parallel rule and the edit rule. The dispatch rules document holds three rules for the orchestrator.

The fuller originals of both checks run in regular use in one setup. The example's cut-down files ran only under their tests, from a copy in an empty folder.

In your own tool, look for: a way to run a small program before each shell command that can read the timeout and background flag and add text to the agent's context; a way to run one when a helper starts; and a place to keep a small per-session state file. If you have none of these, use the instruction lines alone, in the helper's instruction file or in each dispatch.

## What went wrong for us
- The first form of the automatic long-run check failed. It added the full advice before every long launch. The share of long launches that repeated an identical command was about half before the check existed (0.51) and about half with it (0.49). One helper received the advice many times over in one run and kept going. The cause: the same paragraph, repeated, becomes noise. The time savings seen on the same day most likely came from the helper's own rules (rebuild only what changed), which were added just before it. The fix was the current form, full advice once and then one line. Whether the fix works was not measured.
- One staged helper still went over the level where its context is flagged as too large, by about a quarter, and needed rework. The cause was not recorded. The stage was most likely too large. No rule fixed it. The orchestrator steered later stages smaller.
- One helper was resumed many times instead of being replaced by a fresh one, and it reached the largest context on record. The "fresh helper from disk" rule answers this.
- A helper declined to run two steps side by side because one rewrote files the other reads. That was right. Run such steps in a row.
- One parallel run looked slower than serial because one unit hung until its timeout. The comparison was a misreading: the serial figure had left the hang out. Give each unit its own timeout and compare like with like.

What worked, seen once or more. One job was cut into four independent stages and sent to four helpers at once. Every helper stayed below the flag level, at about a quarter to three quarters of it. The single-loop runs before it had a median just under that level, and a worst case of more than twice it. Each staged helper used about a fifth to a half of the tool calls of a single-loop run. Wall time was about 2.2 times shorter than the stage times added up. No stage needed rework. This was seen once in this clean form. In two later jobs of the same kind, every staged build helper stayed below the flag level, and after the orchestrator began to steer stage size, the helper peak of the fourth stage was about half that of the first. Parallel units gave speed-ups from 1.8 times to 8.7 times against serial time.

Untested. Run plans: no case was found where a helper really returned one, so the 12-minute limit, the third-launch limit and the stronger-model read have never been seen to fire. Whether helpers obey the long-run checkpoint, the stage budget and "edit, don't rewrite" was not checked. A resume from a checkpoint file by a fresh helper is not shown in the record. The progress file and the 10-minute look are rules only. The pool size "cores minus 2" and the number 100 are rules of thumb, and other sizes were not measured. The context-limit stop has no recorded case. The optional long-stage variant (a checkpoint file written at 100 calls, a hand-back after 2 targeted tries at the same failing gate) was used by one helper type, with no effect recorded. Every fallback in "How it works" is untested. No other tool was tried, and no work other than builds, scripts, checks or data jobs.

## How to tell it works
- Run the example's tests, if you use it. Expect every case to pass.
- Start a command with a 5-minute timeout in a fresh session. Expect the full advice once. Start another long command. Expect one line with a launch count.
- Start the same long command three times. Expect the run-plan line on the third.
- Give a helper a two-stage job as two dispatches. Expect a checkpoint file with the four items after the first, and a second helper that starts from it without questions.
- Compare a helper's peak context and tool calls before and after staging. Expect both to drop.

Signs that it is not working: a helper reports after several hundred tool calls with no checkpoint. The launch count for one command passes three and no run plan comes back. A second helper redoes work the first one finished. The same full run starts again after a one-line change.

## Goes well with
This pattern works by itself. None of these is required.
- Keep raw detail out of the deciding thread, `patterns/keep-raw-detail-out/`: gives helpers a short report format and a notes file. The checkpoint and the status word fit into it.
- Check the report, not the worker, `patterns/check-the-report/`: a separate reviewer checks the real files. Each stage passes its own gates before the next. A build from a written plan gets one review of the whole change at the end. A review after one stage happens only when the user asks.
- Session handoff, `patterns/session-handoff/`: the same idea one level up. A checkpoint is a small handoff brief, and a handoff moves a whole session to a fresh one.

## As of
2026-12-13. The numbers (100 tool calls, 5, 2 and 12 minutes, cores minus 2, the context-limit size) are rules of thumb from one setup and are likely to go stale first.
