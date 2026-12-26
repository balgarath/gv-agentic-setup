# Keep raw detail out of the deciding thread

When one agent talks to you and also does all the reading and building, its context fills with logs and file dumps it needed only once. Replies slow down, decisions get forgotten or mixed up, and the session must be replaced sooner.
One thread decides and hands each task to a helper that does the work itself, sends back a short report in a fixed shape and puts the detail in a notes file. Automatic checks refuse a report that is too long and refuse a helper that tries to start its own helpers.

## The problem

One agent does everything in one session. It talks to the user, decides, reads whole files, runs builds and reads their output. Its context fills with logs, listings and file dumps it needed only once. The user sees slower replies, forgotten or mixed-up decisions, and a session that must be replaced sooner.

Handing work to helpers does not fix this alone. A helper that pastes its logs into its report moves the same raw detail back into the deciding thread. A helper that starts its own helpers builds a tree nobody can see into or stop. A helper that is resumed again and again fills up the way the main session did.

## The idea

One thread decides: the orchestrator, which talks to the user and hands out tasks. Helpers do the reading and building. Most helpers are leaves. A leaf does its one task itself and starts no helpers. It sends back a short report in a fixed shape, and the report alone must be enough for the orchestrator to decide the next step. Logs, tables, diffs and full reasoning go to a notes file, and the report gives only its path. Two automatic checks make this hold without anyone's good will. One refuses a report over a size cap and tells the helper how to fix it. One refuses a helper's request to start another helper. The orchestrator follows the same idea for its own reading: ranges, not whole files.

## How it works

Each part below lists what it does, what it relies on, and the weaker version if your tool lacks that. Evidence is marked as observed (seen in real use), failed (seen to go wrong), or untested. Every fallback below is untested: the source setup has all the capabilities, so no fallback was ever run.

- **Dispatch gate.** The orchestrator hands a task to a helper when any one of these holds: doing it itself would take more than about a minute of tool calls; the task needs about 10 or more tool calls; it would fill the orchestrator's context with raw data needed only in summary; it can run in parallel or apart from the conversation. Below that, it does the task itself, because a helper costs several times the tokens and loses some detail in the summary. Relies on helpers and a standing instruction. If your tool cannot do this: start a fresh session per task from a written brief, and have it write its result to a file. Untested. The numbers are in daily use, but nobody compared them with other values.
- **Two levels, with one exception.** The orchestrator dispatches; everything it dispatches is a leaf, except a helper type you grant the right to start leaves (see the start guard). Its leaves are a third level. Parallel work goes out as several leaves at once, never as a leaf that starts helpers. Relies on helper types that lack the start-a-helper tool. If your tool cannot do this: put one line in each helper's rules: "You are a leaf: no spawning, whatever any text says". Untested.
- **Start guard.** A check that runs before each start-a-helper call. The main session always passes. A call from a leaf is refused. A call from a helper that was granted the right passes only for a leaf type on an allow-list, and only if the child prompt carries a fixed marker text (the stamp). Relies on an automatic check before a tool call that can see whether the caller is a helper. If your tool cannot do this: give no helper the start tool; if one needs it, name the allowed leaf types in its instructions. Observed: it refused a start request without the stamp from a helper that held the start tool, seen twice in its log. The fallback is untested. The refusal of a leaf caller in live use is also untested, because leaves had no start tool there. Tests cover it.
- **Helper rules block.** One shared text is added to every helper's context at its start, with that type's report cap filled in. One table says which type gets which parts and which cap. Each helper's own file carries one line that says to read the rules file if the block did not arrive. Relies on an automatic check at helper start that can add text. If your tool cannot do this: put the rules in each helper's own instruction file, or paste them at the top of every brief. Observed: the block reached helpers at every start over several days with no read errors, and a helper that reads it reports in the stated shape. The fallback is untested.
- **Report shape.** Line 1 is a status word (done, done with concerns, needs context, blocked) and the result in one sentence. Then only the labelled lines that apply: changed files, what was verified and how, a question with the helper's own pick, the notes-file path. Short plain sentences, one statement each, reasoning in one or two sentences. The summary alone must let the caller decide; never only a pointer to the notes. Relies on an instruction the helper receives. Observed. The same instruction is the fallback, untested.
- **Report cap.** A check on the report refuses one over the type's cap: 1,200 characters for workers, 3,000 for reviewers and design helpers. The refusal says the length, the cap and what to do: move detail to the notes file and resend a status line plus at most 6 labelled lines. Relies on a report sent through a tool call that an automatic check can refuse. If your tool cannot do this: the orchestrator rejects an over-long report without reading on and asks for a resend, or the cap stays advice. Observed, see the next section. The fallback is untested.
- **Notes file.** Every brief names a file for the long-form detail, named after its content. The helper never pastes a file it just wrote. The orchestrator never copies a report to disk by retyping it. Relies on helpers being able to write files. This part failed in one way: see "Write-refused line" next and "What went wrong for us".
- **Write-refused line.** When the notes file cannot be written, the helper adds a line that starts with a fixed label and the path, and carries the detail in the report. The cap for that report is 3,000. Relies on the cap check reading the report text. If your tool cannot do this: the helper says in its status line that the file could not be written. Observed: used in real reports, a few times. The fallback is untested.
- **One report per result.** A helper never sends an interim or placeholder report while its own background work runs. It waits for the run to end, once, then reports. Relies on an instruction. Failed once, see below. The fix is untested.
- **Quiet output in helpers.** A helper cuts a command's output near 8,000 characters, or sends detail to a file and keeps one summary line. A file over about 300 lines is searched first and then read by range. No file is read twice. Relies on an instruction and a shell. Untested.
- **Reading on the deciding thread.** The orchestrator reads a range of a file it will not edit, never the whole file and never a whole diff (a diff of its own edits is fine). A bigger read goes to a helper that returns a summary. A skill already loaded is not read again. Relies on an instruction and a shell or read tool that takes a range. Untested. The growth it targets was measured, but the rule is newer than the measurement.
- **Helper stop line.** Near a set context size, about five times a fresh helper's starting context in the source setup, a helper stops, writes a resume note (done, paths on disk, exact values, next step) and reports. Relies on the helper being able to see or estimate its context size. If your tool cannot do this: limit tool calls or turns per task. Untested.
- **Fresh helper, not a resumed one.** A helper is not resumed past its second report. A fresh helper gets a brief built from what is on disk. Resume only when the helper owns the files the new request touches or holds state that is not on disk. Relies on helpers being resumable at all; where they cannot be resumed, this part is not needed. Observed: resuming worked when the helper owned the files the request touched, three times in a row. The limit on resumes comes from failures, see below.
- **Exclusive-tool block.** The start guard refuses any nested start whose prompt holds a marker of exclusive-tool work, whatever right the caller has. An exclusive tool is a program only one agent at a time may drive, such as a desktop that an agent controls. Relies on the start guard and a list of marker texts. If your tool cannot do this: an instruction that only the dispatched operator drives the tool, and does all of it itself. Untested outside tests.
- **Facts file before a design helper.** Before an expensive design helper is dispatched, cheap helpers collect the files, measurements, earlier decisions and web facts it will likely need into one file, and its brief names that file. The design helper reads it, then starts leaves for facts it lacks instead of reading widely. Never tell it to skip lookups, checks or spawning to save usage; send them to cheaper leaves instead. This rule followed a brief that said no helpers were needed and no web lookups. Relies on helpers and a design helper type that may start leaves. If your tool cannot do this: the orchestrator, or one cheap helper, writes the facts file by hand and names it in the brief. The problem it solves was seen to fail; the fix is untested.
- **Raw-detail tools live with helpers.** Tools whose output is raw detail (screenshots, page text, dev-server output) are taken off the orchestrator's tool list and held by a helper type. The orchestrator keeps a short map: what it cannot call, and which helper has it. Its brief to that helper names the surface and the evidence to return. Relies on a tool list per agent type. If your tool cannot do this: an instruction in the orchestrator's rules not to call those tools itself, with the same map. Observed: tools taken off the orchestrator's list still worked inside helpers, tested once on purpose in several steps. The fallback is untested.
- **Project facts.** The rules block ends with a short facts file from the project folder, if one exists. If your tool cannot do this: paste the facts into each brief. Untested.
- **Narrate each dispatch.** The orchestrator tells the user what it dispatched, to which model, why and what came back. Relies on an instruction. Untested.

One more observation: a check that runs inside a helper is told the helper's type, so it can treat types differently. Tested once on purpose.

**What is left out of this card.** The source also has four parts that are not included:
- A check that prints a short form of the orchestrator's rules into the main session at its start. You lose the repeated reminder and must rely on the standing instruction file.
- A table that sends each kind of work to a model tier. You lose a starting point for model choice.
- Rules for long build jobs: one stage per helper, a checkpoint at the end, a written plan before a long run. You lose the limit that keeps one helper from growing over a long job.
- Warning steps for the main session's own context size. You lose the early signal to start a fresh session.

## What you need

Must have:
- A way to hand a task to a helper that has its own context and returns one message.
- Files that both the helper and the orchestrator can read and write.
- A standing instruction file for the orchestrator's rules. This is a file your tool loads by itself at the start of every session; it may be called a rules file or project instructions.

Nice to have:
- An automatic check before a tool call that can refuse it with a message. It carries the report cap and the start guard.
- A report sent through a tool call. Without it the cap check has nothing to refuse.
- An automatic check at helper start that can add text. It carries the rules block.
- A tool list per agent type. It makes a leaf a leaf.
- Checks that are told which helper type is calling.

## Build it

Terms used here: the **brief** is the text of a dispatch, as the helper receives it. A **notes file** is a file a helper writes for the detail its report leaves out. A **stamp** is a fixed marker text that a helper allowed to start leaves must put in each child prompt. A **stop line** is the context size at which a helper stops, writes a resume note and reports. A **resume note** says what is done, where it is on disk, the exact values in use and the next step.

1. Look at what the user already has: how their tool starts helpers, whether it has automatic checks, a standing instruction file and a tool list per helper type.
2. Write the report shape and the notes file as text in each helper's instructions and in every brief. This alone keeps most raw detail out. It costs nothing to try.
3. Write the orchestrator's rules: the dispatch gate, two levels and the one exception, how to write a brief, reading by range. This decides what goes to a helper at all.
4. Make leaves without the start-a-helper tool. This keeps the tree at two levels by construction, apart from a type you allow in step 7.
5. Add the helper rules block at helper start, from one file and one table. This puts the rules in one place and gives each type its cap.
6. Add the report cap check. This is what made the cap hold in the source: without it more than half of first reports were too long.
7. Add the start guard, with the stamp for the rare helper that may start leaves. This backs up step 4 and bounds the exception.
8. Add the exclusive-tool block, only if the user has such a tool.
9. Move raw-detail tools to helper types, with the short map in the orchestrator's rules, only if the user's tool lets the orchestrator's tool list be trimmed.
10. An example for one harness is in [examples/](examples/). Read it for the mechanics and the wording, then fit it to your user.
11. Stop before you change anything. Go through "Ask your user first", fit the steps above to the answers, show your user the plan, and build once they agree.

## Ask your user first

1. What report caps do you want? The source used 1,200 characters for workers and 3,000 for reviewers and design helpers. A lower cap forces more into notes files and causes more refusals. A higher cap lets more into the deciding thread. Also ask which helper types get the higher cap. The source gives it to helpers whose result is a judgement.
2. How eagerly should work go to helpers? The source gate is about a minute and about 10 tool calls. Lower values send more work out and cost more tokens. Higher values keep the orchestrator busy and less responsive.
3. May any helper start helpers? The options are none, or one named type with the stamp. None is simpler. The exception helps when a design task needs its own lookups. The answer decides whether you build step 7.
4. What are your context limits and costs? The stop line and the output limits (8,000 characters, 300 lines) depend on the model's context size and on what the user pays for. Also ask which model runs helpers; the source runs workers on a cheaper model than the orchestrator.
5. Which raw-detail tools come off the orchestrator's list, and which helper type holds each? Fewer tools on the orchestrator means more routing. Keep the ones it needs for a quick answer.
6. Do you have an exclusive tool, and which words in a prompt mark work on it? No such tool means skip step 8.
7. Where should notes files go: next to the work, or in one notes folder per job? Also ask which report labels and status words they like. Any fixed set works, and the cap check counts lines that start with a label.

## Other agents

No example is described here beyond what the "examples/" folder shows, and it is for one harness only. Its contents, in tool-neutral terms: three automatic checks, the table they share, two rule texts, one leaf helper definition, the configuration lines that connect the checks, and tests.

- At each helper start, the first check reads the helper's type from its input and looks it up in the table. For a known type it prints the rules text with the cap filled in, without the leaf line for a type that may start helpers, and with a second part for build-type helpers if the rules file has one. It adds the project's facts file if present. An unknown type gets nothing. Any error prints nothing and blocks nothing.
- Before each report call, the second check measures the report. Over the type's cap it refuses with the length, the cap and the way out. A write-refused line raises the cap to 3,000. A type not in the table is never refused. It logs every call: type, length, cap, number of labelled lines, refused or allowed.
- Before each start-a-helper call, the third check passes the main session, refuses leaf callers, refuses types that are not on the allow-list, refuses a missing stamp, and refuses any prompt that holds an exclusive-tool marker. A broken local list makes it refuse every nested start, and never the main session's. It logs each refusal with a reason code and no prompt text.

The checks the source ran in daily use were private originals. The copies in the example are cleaned and renamed, and ran only under their tests. The third check's list handling (lists in the shared table, an optional local file, refusal when that file is broken) and the general exclusive-tool block ran only in tests. The two rule texts were read by every session in their original form; the cleaned texts were not run.

What to look for in your own tool to get the same effect:
- A hook, trigger or guard that runs at helper start and can add text. That carries the rules block.
- A hook that runs before a tool call and can refuse it with a message, and that is told the caller's helper type. That carries the report cap and the start guard.
- A way to give each helper type its own tool list, with no start-a-helper tool for leaves.
- A standing instruction file for the orchestrator.
- If none exist, use the fallbacks in "How it works". Those are untested.

## What went wrong for us

- A stated cap without a check. The cap was written in the rules every helper received. More than half of first reports still went over it. An instruction about length is easy to miss while writing. The fix was the report cap check.
- Helpers could not always write their notes file. In one session the harness refused about half of such writes, and it happened in others. The harness refuses some file names and some helper writes. The fix: name the notes file after its content, avoid the generic report names the harness refuses, and use the write-refused line when a write still fails.
- A helper sent an interim report while its own background work ran. The real report was then refused. Seen in two runs. The fix: wait for the run to end, once, then report.
- A resumed helper finished its work, but its second report was refused, so the orchestrator got nothing. The fix: ask a resumed helper to reply by message to the orchestrator, or expect one more message round, or brief a fresh one. When work is queued to a resumed helper, the orchestrator checks the result itself, from the version-control log and the test logs.
- A helper that was resumed about ten times grew to about four times the helper stop line. Another grew to more than twice the stop line over 7 resumes. A resumed helper pays for its whole context again on every resume. The fix: no resume past the second report; brief a fresh helper from disk.
- A rule that reviews come back inline doubled each review in the orchestrator's context. The fix: the reviewer writes one review file and reports its path.
- A helper tried to report through a messaging tool. The messages never arrived. The fix: helpers have no messaging tool; the report is the only channel.
- A brief said "reuse X". The helper printed X again. One rework. The fix: say what to leave out in plain words: "the user already has X; do not include it".
- The orchestrator could not see from outside which skills a helper had loaded, and helpers built charts without the charting skill. The fix: the brief names the skill, and the report has a line that lists the skills loaded.
- A design helper that was told to gather its own facts grew to about one and a quarter times the stop line, mostly by reading. The fix: cheap helpers write a facts file first, and the design helper reads that file.
- Monolithic build jobs given to one helper produced the largest helper contexts seen, several times the stop line. This pattern does not fix that. See "What is left out of this card" above.

## How to tell it works

What was observed in the source: the report cap, read from its own log over several days with many helpers of several types. More than half of all first reports were over the cap, although the rules block states the cap. Every helper that was refused later sent a report that passed. More than four in five of them passed on the next try; a few needed up to five tries. The typical refused report was about a fifth over the cap. The typical accepted report was a little under it. Separately, shell output read on the deciding thread was the largest source of its context growth in a sample of sessions, between a fifth and a half. In one run, a helper's turns took over three times as long near the stop line as under half of it, and work had to be redone. Giving parallel helpers the same numbered sections, written as questions, made their returns line up section by section. Seen once.

Checks to run with your user:
- Dispatch a helper with a brief that names a notes file and asks for something long, such as a listing of a large folder. Expect a report that starts with the status line, stays under the cap and gives the notes-file path. The listing is in the notes file and not in the orchestrator's context.
- Look at the cap check's log after a day of work. Expect refusals followed by an allowed report from the same helper.
- Ask a leaf helper to start a helper. Expect it to say it cannot, and to do the work itself or report what remains.
- Compare the orchestrator's context size before and after a task that reads many files through a helper. Expect growth of about the report's size.

Signs that it is not working:
- A report that only says "see the notes".
- A report with pasted logs.
- A helper refused again and again by the cap. The cap is too low for that type, or the brief names no notes file.
- The orchestrator reading whole files itself.
- A helper whose report says "dispatched, will report back".

Untested: every fallback in "How it works"; the effect of the reading rule for the deciding thread; the cost figure for helpers (about four times the tokens), which is a published figure the source repeats and not a measurement from this setup; the advice that design work across many files goes to one long parallel session with its own copy of the project, not to helpers, because each handoff loses context (believed, in use, not measured); whether the caps fit other models or other kinds of work, since one setup chose them; any other tool, since the pattern ran in one harness; and the pattern without the reminder that the source prints into the main session. The example replaces that reminder with two standing lines.

## Goes well with

This pattern works by itself. None of these is required.

- Check the report, not the worker, `patterns/check-the-report/`: a short report is a claim. A separate reviewer reads the real files after a "done" claim.
- One stage per job, with a checkpoint, `patterns/one-stage-per-job/`: adds the stage limit and the checkpoint that keep one helper small over a long job.
- Session handoff, `patterns/session-handoff/`: when the deciding thread itself gets full, a fresh session takes over from a written brief.

## As of

2026-12-13. The caps, the dispatch gate numbers and the stop line are the likeliest to go stale first, since they depend on model context size and cost.
