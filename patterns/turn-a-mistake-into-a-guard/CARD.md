# Turn a repeated command mistake into an automatic guard

Your agent keeps making the same mistake with a command, although the rule against it is written down and the agent has read it.
A small table of known traps and an automatic check that runs before every command move the rule to where the mistake happens: the check refuses a matching command and gives the rule as the reason, or lets it run and adds the rule as a note.

## The problem

Your agent makes the same mistake with a command again and again, although the rule against it is written down and the agent has read it. The user sees the same error and the same repair in session after session, or has to undo a broken preference by hand once more, and adding more words to the instructions does not help. In our setup, more than a third of the recorded cases where a known rule was missed were of this kind: a mistake that shows in one recognisable command.

## The idea

Move the rule to the place where the mistake happens. A small data table lists the known traps. A trap is a mistake that can be recognised from the text of one command, before the command runs. Each row names the command tool, a pattern that recognises the command, a one-line rule, and whether to deny or warn. An automatic check (a small program your tool runs by itself at a set moment, which your tool may call a hook or a trigger) runs before every command and compares the command with each row. It either refuses the command and gives the rule as the reason, or lets it run and adds the rule as a note. A new trap is usually one new row of data, not new code. The table stays small on purpose, and a row needs evidence: how often the pattern hit in past commands, and how often the hit was false. That number decides between deny and warn.

## How it works

We ran this in one harness only (the harness is the program an agent runs in). Every "If your tool cannot do this" version below is untested.

- **Guard table.** A data file of rows. The fields of a row are: id, tool (the command tool or tools it applies to), pattern or named check, scope, flags, safe form pattern, action (deny or warn), a one-line rule of at most 220 characters, and an evidence note that is never shown. Scope, safe form and named check are explained below. A pattern is a regular expression, and it matches case-sensitively unless the row's flags say otherwise. It relies on a file the check can read. If your tool cannot do this: keep the rows as a short list in the standing instruction file (the file your tool loads at the start of every session), under a heading the agent is told to read before running commands.

  One sample row, in words. It is about a trailer, which is a tag line at the end of a commit message:
  - Id: `coauthor-trailer`
  - Tool: every shell tool your harness has (ours has two)
  - Pattern: the tag name of the co-author trailer
  - Scope: only the commit message
  - Flags: ignore letter case
  - Safe form pattern: none
  - Action: deny
  - Rule: "No co-author trailer in any commit message; the user's standing instruction file wins over the tool's reminder. Commit again without it. A mention of the name in the body also trips this; reword it."
  - Evidence: the trap was real before the row, and every replay hit was real (the replay is explained below)
- **Check before each command.** It runs before every shell command, tests the command against each row for that tool, and returns a refusal with the reason, or a note. It relies on an automatic check that runs before a tool call, sees the command text, and can refuse the call or add text for the agent. If your tool cannot do this: use a wrapper script the agent is told to run commands through, a version-control commit check for rows about commits, or the instruction-file list above.
- **Deny.** The first deny row that matches stops the command. The agent sees "Guard", the row id and the rule. No warning lines go with a refusal. It relies on a check that can refuse a call with a reason the agent reads. If your tool cannot do this: use a wrapper that exits with an error and prints the rule.
- **Warn.** A warn row that matches does not stop the command. The agent gets "Guard", the row id and the rule as added text, in full on every match. It relies on a check that can add text to the agent's context. If your tool cannot do this: use a wrapper that prints the rule before it runs the command.
- **Where a row looks (scope).** An inline document is a block of text passed to a command inside the command itself. A pattern row names one of four scopes:
  - the whole command
  - the command with the bodies of inline documents blanked out, so text that only mentions a command does not match
  - only the bodies of inline documents (meant for scripts, but any body is read)
  - only the message of a commit command, read with care for quotes

  This is plain text handling and needs only the command text, so it has no weaker version. The details:

  *Blanking inline documents.* Only one kind counts: the kind that opens with two less-than signs and a marker word.
  - The opening is the two signs, an optional hyphen, optional spaces, then the marker word (letters, digits, underscores), bare or inside matching quotes. The rest of that line may hold anything.
  - The body starts on the next line. It ends at the first later line that starts with the marker as a whole word, with leading spaces allowed. With no such line, it runs to the end of the command.
  - Everything from the two signs through the closing marker is replaced by one fixed placeholder, so the rest of the opening line goes too. Text after the closing marker on its line stays.
  - Quotes are not considered. An opening written inside a quoted string counts too. So does the form with three signs, because its last two signs match.
  - Inline scripts (program text passed inside a command and not saved as a file first) that are passed as a quoted string are not blanked.

  *Only the bodies of inline documents.* This scope reads the bodies described above. It also reads all text after the first run-this-string switch of a common script interpreter or shell, to the end of the command. It also reads one shell's multi-line literal string block, which opens with an at sign and a quote at the end of a line and closes with the same quote and an at sign at the start of a line.

  *Only the message of a commit command.* The check does this in order:
  1. Blank every inline document as above. Keep the body of a document if the part of its opening line before the two signs holds a commit command. This keep test does not look at quotes.
  2. Find each commit command in what is left. It stands at the start of the text, or after a semicolon, ampersand, pipe, line break, opening parenthesis or opening brace. Then come optional spaces and any number of `NAME=value` settings. Then come the version-control program's name, any number of its `-C value` or `-c value` options (the value may be quoted and hold spaces), and the word `commit`. A longer word such as `commit-tree` does not count.
  3. Skip it if the program name sits inside single or double quotes. Inside double quotes, a backslash escapes the next character.
  4. Take its arguments: everything after `commit` up to the first semicolon, ampersand, pipe or line break outside quotes. A command continued on a next line is cut at the line end.
  5. Search the kept bodies plus all those arguments. So every option is searched, not only the message.

  This scope does not see a message read from a file or typed in an editor. It also does not see a commit command with any other option between the program name and `commit`.
- **Safe form exception.** A pattern row may carry a second pattern that names the known safe form of the command. It is tested on the same text as the main pattern (the text of the row's scope), with the same flags. When it matches too, the row stays silent. This also needs only the command text, so it has no weaker version.
- **Named check.** For a trap that one pattern cannot express, the row names a small function in the check's code. It relies on code beside the table. If your tool cannot do this: leave such traps as prose rules. We have two. Both read the whole command and have no scope or safe form.
  - Backslashes in inline scripts. It fires on either of two things:
    - One line of any body (as in "only the bodies" above) has all of these: a backslash followed by a letter other than lower-case n or r; a quote mark followed later by a backslash with no other quote mark between them; no raw-string prefix (r, or r then b or f, directly before a quote, and not the tail of a longer word); and no drive letter, colon and two backslashes.
    - The body of an inline document that opens with two less-than signs holds two backslashes in a row.
  - Two variable names that differ only in upper and lower case, in a shell that ignores case. It collects every name written after a dollar sign and followed by an equals sign, with optional spaces. It fires when two of them differ only in upper and lower case. Comments and strings are searched too.
- **Fail open.** When the check itself has a fault, it lets the command through. When the table or a row has a fault, the check usually adds a note about it, but not always:
  - Any error inside the check's own code gives "no finding" and says nothing.
  - A row with a bad pattern, an unknown scope, an unknown named check, or no pattern at all is skipped with a note.
  - An unreadable table switches its rows off and says so on every command.
  - Two row faults are not reported. A wrong tool name switches the row off, and a wrong action value turns a deny into a warning.

  The notes rely on a check that can add text. If your tool cannot do this: print the note, or write it to a log the user reads. We saw fail open work for a missing or broken table, a bad pattern and a row with no pattern. The other faults were not tried.
- **Size caps.** The first 12 rows of the main table are read, and the first 5 rows of a project's own file. Extra rows are ignored with a note. This relies on no special capability, so it needs no weaker version. The project cap is covered by tests only. The main cap was not tried.
- **Project rows.** A project (one body of work with its own folder and instructions) may add its own rows in a file in its folder. These are pattern rows only, with no named checks. Their ids start with `project-`, and they cannot replace a main row. Deny is allowed, with the same evidence bar. It relies on a check that knows the project folder. We had a project file loaded in use, but its row never fired, and a project deny is covered by tests only. If your tool cannot do this: use one table for everything.
- **Evidence bar and replay.** Before a row is added, its pattern is run over the commands of past sessions. We call this a replay. Count the hits, and count the false hits. For an error trap, a false hit is a command that ran clean. For a preference, it is a command that did not break the preference. Deny needs few false blocks, meaning few commands refused that would have been fine. Otherwise the row warns, or is dropped. It relies on session records that hold past commands and their results. If your tool cannot do this: start every row as warn and count by hand for a while. Three points on reading the numbers:
  - The count is a proxy, taken from each command's result and not judged by hand. "The command errored" also catches errors that have nothing to do with the trap, so it makes a row look better than it is. In our records, about one command in ten matched the "command errored" test at all. Count the trap's own error text beside it, and read a sample of hits by eye.
  - Run the replay with the code you ship. If the replay code is separate, compare the two sets of hit counts. A gap means the two differ. Our limit was 1%.
  - Give a candidate no row when any of these is true: the replay shows no real hit; nearly every match is harmless, or the pattern is far too broad; the tool already blocks it or already says it; the outcome of a match cannot be seen, so nothing can be counted; or what makes it wrong is not in what the check reads.
- **Table lint.** A test checks the table: no more than 12 rows, no duplicate id, action is deny or warn, rule present and at most 220 characters, evidence present, exactly one of pattern and named check, and the pattern compiles. The tool name is not checked, so read that field by eye. It relies on a test runner. If your tool cannot do this: read the table by eye after each edit.
- **Routing line.** One line in the place where lessons become rules: a trap that fires on a recognisable command is proposed as a guard row with replay numbers, not as prose. It relies on a routine for reviewing lessons, or on the standing instruction file. If you have neither: the user says it to the agent when a mistake repeats.

What we saw work:

- One deny row refuses a commit whose message holds a trailer (a tag line at the end of a commit message) that the user does not want and the harness asks for by default. In the replay every hit was a real case and none was false. After it went live it denied real commits. In each case we looked at, the agent committed again without the trailer on the next try.
- The replay changed a decision. The backslash trap was planned as a deny. The best pattern alone still matched harmless commands about half the time. Tighter patterns were tried and none got below that: each also matched a common habit of passing scripts inline that mostly runs fine. So the row was shipped as a warning, and the deny version was never run. In the replay, about 54% of the commands the final check matched had failed, and 46% ran clean. Only about 38% of the hits showed the trap's own error text. The check caught about 88% of the commands that failed with an escape error.
- The shipped code gave the same hit counts as the replay for every row.
- A warn row for one quirk of one shell hit once in real use. The next call used the safe form and worked.
- A command from a helper agent (one that a session starts to do a single task) was denied by the same row as the main session's would be. Seen once.

What is untested:

- Whether the table lowered the error rate. We have no before-and-after measure.
- The variable-name check in real use. It matched real cases in the replay and never fired after it went live.
- The same check on file-writing tools.
- Printing a warning in full once and in short form afterwards, compared with printing it in full every time.

What is left out:

- The script that replays a pattern over past sessions, because it reads one harness's records. You get the method above and build the count for your own tool.
- The large raw replay counts. They are given as ratios. A few small counts stay in the example's evidence notes, to show how small those samples were.
- A named check that refuses commits of one private folder, because it is written around one setup's folder layout. You lose a worked example of a second deny row, and of a named check that reads more than the command text.
- Advice on long-running commands and a scan for secrets at push time. Both share the original check, but they are separate techniques, and the guard does not need them.

## What you need

Must have:

- An automatic check that runs before a command, sees the command text, and can refuse it with a reason the agent reads. Without the power to refuse, only warnings and prose are left.
- A place for a small data file the check reads.

Nice to have:

- A way for the check to add text without refusing, for warn rows.
- Session records with past commands and their results, for the replay.
- A test runner, for the table lint and the false-deny cases.
- A per-project folder the check can find, for project rows.
- A lessons routine that sends a repeated command mistake to the table.

## Build it

These steps are the plan. Read the last step before you change anything.

1. Look at what your user already has: checks that run before commands, written rules that keep being broken, and records of past sessions. Pick out the mistakes that can be recognised from the text of one command.
2. Read the example. An example for one harness is in [examples/](examples/). Read it for the mechanics and the wording, then fit it to your user.
3. Start with one row for one mistake that is always wrong when the pattern matches, and wire the check before shell commands. If you have session records, first replay the pattern over past commands and count hits and false hits, then make the row a deny only when false blocks are few. If you have none, start it as warn and count by hand. A deny blocks each command the pattern matches. Write the rule line so it says what to do next. Have a second reader review the check and try to break it before it goes live. If you have no second person or agent, try to break it yourself with harmless test commands, such as one that only mentions the trap in text.
4. Add fail-open handling: errors give no finding, bad rows are skipped with a note, and an unreadable table says so on every command. A typing error in the table then cannot stop all work. This does not catch everything: a wrong tool name or action value weakens a deny with no note.
5. Add scopes, starting with "outside inline documents" and the commit-message scope. They prevent false denies on text that only mentions a command. Add tests for the false-deny cases you meet.
6. Add warn rows, for traps where the pattern also matches harmless commands. This buys a reminder at the right moment, and no more than that.
7. Apply the evidence bar and the replay to every further row, with the limits of the count and the reasons to give no row (see "Evidence bar and replay"). They give an honest choice between deny and warn, and a reason to drop weak rows.
8. Add the caps and the table lint. They keep the table small and well-formed as it grows.
9. Add project rows. They keep one project's traps out of everyone else's table.
10. Add named checks, only for a trap a pattern cannot express.
11. Add the routing line to the lessons routine, so new traps arrive as rows.
12. Stop before you change anything. Go through "Ask your user first", fit the steps above to the answers, show your user the plan, and build once they agree.

## Ask your user first

1. **Which command mistakes or broken preferences keep coming back?** Only these get a row. The example's rows come from one setup. For instance, the commit trailer it denies may be one your user wants.
2. **For each one, is a refused call acceptable when the pattern matches by mistake?** Deny is certain and costs a refused call on every false match. Warn costs nothing on a false match and may be ignored. Our bar is to deny only when the replay shows few false blocks. If there are no session records to replay, start with warn.
3. **Should the written rule stay next to a deny row?** We kept it, because without it each such commit first costs a refused call. If your user wants shorter instructions, remove the prose and accept that cost.
4. **Does a check already run before commands, and which command tools should the guard cover?** If one runs, you can call the table from it, which starts one process per command. A separate entry keeps the guard independent. We cover shell tools only.
5. **Do some projects have traps of their own, and may a project's rows deny?** If not, skip project rows and use one table. We allow project denies with the same evidence bar, because the project's own review covers the file.
6. **How many rows, and how loud should a warning be?** Our caps are 12 and 5. Higher caps allow more rows and make each one easier to ignore. We print the full warning every time, because the misses it was built for were rules that had been loaded and ignored.

## Other agents

What the example does:

- **When it runs:** before each shell command, in either of its harness's two shell tools.
- **What it reads:** the call, from standard input. Then the main table (first 12 rows) and, if the project has one, the project's row file (first 5 rows, pattern rows only, ids starting with `project-`).
- **What it decides:** for each row that lists the tool, it builds the text for the row's scope and tests the pattern, minus the safe form exception, or runs the named check.
- **What it outputs:** on a deny match, a refusal whose reason is "Guard", the row id and the rule, with any notes added in brackets. Then it stops. Otherwise it prints the warn lines and the notes as added context, or nothing at all. It always exits cleanly.

The live table in the example holds two warn rows. A separate sample file, which the check does not read, holds the deny row about the commit trailer and one warn row for a quirk of one shell. So the example denies nothing until you switch a deny row on.

The table code ran for real in a longer form, with one more named check. The four rows ran as live rows, and the wiring ran with the same tool match and a 30-second time limit. The example's own entry file, the code as cut down, and the project-row deny are covered only by tests. The sample rows were not tried on a system other than the one they came from.

What to look for in your own tool:

- A setting that runs a program before a tool call and passes it the command text.
- A way for that program to refuse the call with a reason the agent reads.
- A way for it to add text to the agent's context without refusing.
- A way for it to learn the current project's folder.
- What your tool does when the program crashes or runs out of time. The guard should never block on its own fault.

If your tool has no such setting, use the weaker versions under "How it works".

## What went wrong for us

- **We saw a deny refuse a command that only contained text about a commit.** The first commit-message scope searched the whole command. It denied a command that only wrote a file whose text mentioned a commit and the trailer. Text inside quotes and inline documents was read as if it were the command. The fix: the commit command must stand at a command position and outside quotes, and the bodies of inline documents are blanked unless the document is the commit's own message.
- **We saw a row with no pattern match everything.** A missing or empty pattern, for example after a typing error in a field name, built a pattern that matches every command. As a deny row it would have refused every command. A probe in review found it, not real use. The fix: such a row is skipped with a note.
- **We saw a commit refused when its message only talked about the trailer.** The row looks for the trailer's tag name anywhere in the message. The pattern is not fixed. The rule line now ends by saying that a mention also trips it, and to reword.
- **We saw a warning fail to stop a habit.** The backslash row warned very often, and in a sample the agent carried on in the same style. In the runs of one kind of job the same habit did damage in more than half of them, in spite of two prose rules and this warning. A warning does not stop the command, and a note that appears on many harmless commands is easy to pass over. This is not fixed. A stricter deny for a narrower pattern waits for its own replay.
- **We saw the same row warn on harmless text.** It fired on a command that wrote a plain text document holding backslash paths, with no script involved. The check looks at every inline body, not only at scripts. This is not fixed.

## How to tell it works

- Run the example's tests, if you use the example. Expect 43 passing cases.
- Run a harmless command that a warn row matches. Expect the command to run, and "Guard", the row id and the rule to reach the agent.
- Switch on a deny row and run a command it matches, in a form that does no harm if it gets through. For the commit row, use a dry run that also allows an empty commit, with a throwaway message that holds the trailer. Expect a refusal with the rule as the reason, and no warning lines beside it.
- If you use the backslash check, run an inline document that holds two backslashes in a row. Expect the backslash warning. This shows that the check sees the command as typed, before any shell changes it.
- If your tool has helpers, run the deny once inside a helper. Expect the same refusal.
- Write a file whose text mentions the denied command. Expect no refusal.
- Break the table on purpose. Expect a note about an unreadable table on every shell command, and no refusal. Repair the table afterwards.
- Add a row with an empty pattern. Expect a "skipped" note, and other rows still working. Remove the row afterwards.

Signs that it is NOT working:

- No note at all after you break the table. The check is not wired.
- A refusal with no reason text.
- A deny on a command that only mentions the trap in text, outside a commit message.
- The same mistake still getting through when its row is a deny.

A warn row that fires many times a session and changes nothing is a sign that the row is wrong, not the mechanism. Narrow it, make it a deny after a replay, or drop it.

## Goes well with

This pattern works by itself. None of these is required.

- **A session wrap-up checklist that feeds a human-approved lessons loop**, `patterns/wrap-up-and-lessons/`: it is where a repeated mistake is noticed and written down. The routing line belongs in its lessons pass, so a command trap becomes a row.
- **Scan before you push**, `patterns/scan-before-you-push/`: another check at the same moment, before a command runs. It looks for secrets at push time, which a pattern row cannot do.
- **Give each helper one stage of a build job, and make it leave a checkpoint**, `patterns/one-stage-per-job/`: its advice on long runs is also given before a shell command. The two checks can run side by side (not tried).

## As of

2026-12-24. The part most likely to go stale first is the wiring: how a tool passes a command to the check, and how the check refuses it or adds text.
