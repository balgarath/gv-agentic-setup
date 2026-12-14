# Replace a long session with a fresh one before it degrades

A long session fills up with old output and stale detail, and the agent starts repeating questions and forgetting decisions. Opening a new session by hand loses the work still running and the permissions you already gave.
This ends the session on purpose before that happens and continues in a fresh one that starts from a written brief. A warning tells you when the session is getting large, and a fixed order of steps keeps running jobs and uncommitted work from getting lost.

## The problem

A long session fills with tool output, old discussion and stale detail. The agent slows down, repeats questions, retries failures and forgets decisions, or the tool compresses the conversation and drops state silently.
Opening a new session loses the rest: running jobs, uncommitted work, permissions the user gave, and how to reach the other sessions involved.

## The idea

End the session on purpose, before it degrades, and continue in a fresh one that starts from a written brief instead of the old conversation. This is a handoff, and the fresh session is the successor. An automatic check (a small program your tool runs by itself at a set moment) watches the size of the context (everything the agent can see at that moment) on every genuine user prompt. The check prints a warning line past set thresholds, in two steps: an early "start finding a good handoff spot" and a later "hand off very soon". The handoff is a fixed seven-step procedure: wrap up, account for work still in flight, write the brief, start the successor, promote it to stand alone (some tools show a session under the one that started it, which is nesting; archiving a session, which means closing it and taking it out of the tool's list of live sessions, also archives its idle nested sessions, a rule checked against one tool's descriptions, not run; promoting moves the successor to top level, so it stands alone), tell peer sessions (other live sessions this one works with and can message) only once the successor is live, then close. The ending session starts the successor itself. The close has two forms. In the newer one, the old session sends the successor a message starting "CLEAR TO ARCHIVE" (the clear: its wrap-up is finished and nothing it started still runs), and the successor marks the old session done and archives it. This form is untested: it has not been run in a real handoff. In the earlier form, which is what ran and is now the fallback, the old session states that it is ready to archive and the user archives it. A tool with no archive action leaves the old session open, and the user closes it or leaves it. The ending session never archives itself unless the user says to.

## How it works

Every run we have seen closed the earlier way. Each part below says what it relies on, what we saw, and what to do without it. "Untested" means we have not seen it happen.

### The warning

- **Context-size warning.** On each genuine user prompt, it reads the last token-usage record in the session transcript and prints the line of the highest threshold passed. It stays silent on automated prompts such as messages from other sessions and notifications. It relies on an automatic check that runs on user prompts and a readable transcript with token usage. Seen working. The silence on automated prompts was never seen in a live run, so test it in your own build with a sample automated prompt. If your tool cannot do this: the user watches the tool's own context meter and asks for the handoff (untested). If your tool cannot tell automated prompts from typed ones, the line prints on every prompt, a small context cost on automated turns (untested).
- **Two warning steps.** The first line says to find a stopping point. The second, at a higher threshold, says to hand off very soon. It relies on a config file of thresholds in absolute tokens. Seen working. Aim to hand off at around 200K tokens. The first warning comes before that, at 150K (the second is at 200K). These are starting values, adjust to your setup. Keep the values in absolute tokens, set by the user. If your tool cannot do this: use a single threshold (untested).
- **Stale-total reset.** After the tool compresses the conversation, the last usage total is stale. A compression mark in the transcript makes the check print nothing until a fresh total appears. This is coded and covered by the example's tests, and not seen in a live session. If your tool has no such mark: it may warn once from a stale total right after compression. Treat a warning right after compression as stale (untested).

### The seven steps

Run them in order. Never skip one as probably done. The rule as first given is below. Its last clause is the earlier ending, where the old session says it is ready and the user archives it:

> "Whenever we invoke this handoff skill, number one, make sure session wrap up is already ran, and then number two, we create a child session with all the instructions that it needs. We promote that child session to a top level session, and then we just state in this session that we've created the handoff and that we're ready to archive."

A skill is written instructions for one kind of task, loaded only when that task comes up.

1. **Wrap up.** Refuse to go on until the wrap-up checklist ran. Every row ends PASS, or N/A with its reason. The gate was seen working with a longer checklist. This cut checklist has run in no session (untested). A written checklist is all it needs. Without version control, rows 1a and 1b read N/A "no version control", and the changed files are listed instead. The rows:
   - 1a: this session's own changes are committed. Stage files by path, and only when every changed line in the file is yours; otherwise stage only your own changed lines, or leave the file and report it. Anything left uncommitted on purpose is named with its owner and reason.
   - 1b: no unmerged branches of this session. Its commits are pushed, or a merge request is linked, or there is no remote. Attribute each unpushed commit first, because where sessions share one commit author, nothing in the log says whose a commit is. Never push a commit this session did not make without saying so. Carry such commits along only to a remote that does not deploy and when the user has not said otherwise, else ask. With no project rule and a remote that deploys on push, do not push: ask once, naming the deploy. A push or merge that the project's own steps (row 2) gate waits for those steps.
   - 1c: nothing this session started is still running unaccounted. Each open item is named with where its result lands and who takes it over.
   - 2: the project's own wrap-up steps ran.
   - 3: project docs and todo lists are current, and any new standing rule the user stated is written down.

   At high context or near a usage limit, the mechanical rows (the report a project asks for at session end, moves between todo lists) can go to one cheaper-model helper (an agent a session starts to do one task and report back) with the facts pasted in. In-flight work (row 1c) is not one of them. If your tool cannot start a worker or choose a model, the session runs those rows itself. The session keeps the version-control rows and the one commit that saves this session's changes. Whether "commits are pushed" may stay open when files are held for a named review gate is untested. Naming the gate in the brief worked once.
2. **Account for work in flight.** List everything this session started that has not reported. Wait for each item, or name it in the brief with where its result lands, how the successor checks for it, and how to re-run it if it died. A background run reports to the session that started it, not to the successor. This was read from the tool's own description and not seen in a run (untested). While one still runs, tell the user not to archive the old session until it reports, send no clear (see step 7), and relay the result to the successor. Any session this one started that must outlive it is promoted to top level first. If your tool nests sessions but cannot promote them, do not archive the old session while any session it started must stay alive, and name those sessions to the user (untested). A child of its children stays under them, so they promote their own. That rule was checked only against one tool's descriptions and was not run (untested). The in-flight check itself was seen working. The list needs only the session's own record of what it started. If your tool cannot message between sessions: the user carries the result to the successor (untested).
3. **Write the handoff brief.** It is a committed document, or any file the successor can read. It holds:
   - the goal, and the state of the work with commit hashes;
   - decisions made, and why;
   - failed attempts, so they are not repeated;
   - the very next concrete step;
   - pointers to the plan and logs: point, don't paste;
   - peer sessions (other live sessions this one coordinates with and can message), with addresses read from the host at write time (if your tool cannot report its own address: ask the user for it, or write in the brief that the address is unknown; untested);
   - the user's standing permissions and decisions, quoted;
   - first actions for the successor;
   - a date on every fact.

   Seen working. If your tool cannot do this: paste the full brief into the successor's start prompt (seen working). The list merges two forms. One form holds state, pointers, peers, standing decisions, first actions. The other ran once and kept a successor from repeating failures: goal, decisions and why, failed attempts, next concrete step, dated facts. The failed-attempts section is the piece the older form here lacked. The merged list is untested as a whole.
4. **Start the successor.** The ending session starts a fresh session, with empty context (it does not copy the old conversation), in the project's folder. The start prompt says: read the brief first; then message the old session and the peers with your own name, before the longer start checks; then run those checks and continue the brief's next steps. Start checks are what a fresh session runs before working: pull the latest work, check its tools, and check whether another session holds an exclusive tool (a program only one agent can safely drive at a time; if your tool cannot see other sessions, ask the user). The prompt also carries the close-out block (see "The close"). Seen working. It relies on a way for a session to start another session. If the start is refused or impossible, use these in order:
   1. Retry on the user's next message (seen working).
   2. Propose the start for the user to approve, where the host has that (refused more than once, went through once). A proposal belongs to the session that made it and is dropped when that session is archived. Where another session can start the successor on the user's typed word, have it do that and tell the proposer to dismiss its proposal (seen once).
   3. Do the next job here with a helper, and save the brief as a file the user can start a session from (the job ran and the file was saved, once; a session started from it was not confirmed). A helper is an agent a session starts to do one task and report back. It belongs to the session that started it and cannot move to another.
   4. Print the full start prompt in one block for the user to paste (untested).

   Exactly one party starts the successor. When the start is handed on, name that party and tell the other not to retry. A session told to stand down checks the session list before it changes course again. Where the tool has no session list, it asks the user or the other session (untested). Adopted, not separately verified. If your tool cannot message between sessions: the start prompt tells the successor to answer the user with its own name instead of messaging, and carries no close-out block (untested).
5. **Promote it after its first message.** Wait for the successor's first message, then detach it to top level, so archiving the old session does not take it down. Seen working. It relies on session nesting with a detach or promote action. If your tool does not nest, skip this step. If it nests but cannot promote, do not archive the old session while the successor must stay alive (untested). Without messaging, the user says when the successor has answered (untested). If no first message comes within a few minutes, check the successor's state (if your tool cannot read it, ask the user to look), tell the user, and do not redirect the peers. If it stays silent, treat the start as failed. The old session is still open, so start again with the start fallbacks above, or hand the brief to the user (untested; no successor has stayed silent).
6. **Tell the peers last.** Redirect peer sessions to the successor only after it has spoken, so there is never a moment with nobody listening. Seen working. It relies on messaging with receipts. A receipt is a reply that names what arrived, such as "Received: <successor title>". A send that reports only "delivery not confirmed" proves nothing. A message can reach a session that has already handed off, and the send still succeeds. Read the recipient's title in each send result. If it says done or draining (the session has handed off and is only finishing its last work), find the successor in the session list (no list: ask the user) and resend. Seen once: the resend worked, with one extra round. If the send result shows no recipient title: ask the peer to answer with one line that names the successor, as below, and tell the user if no answer comes (untested). If your tool cannot do this:
   - Without receipts: ask each peer to answer the redirect with one line naming the successor. Silence means it did not land. Send again, then tell the user and name the peer in the closing line (untested).
   - Without messaging between sessions: a shared file, or the user carries the redirect and says which peers have it, in place of the receipt (untested).
7. **Close.** After a plain handoff the old session does no further work. It answers peers until the successor's first message, redirects them, states that the handoff is created and that the successor will archive this session once it sends the clear, sends the clear when its conditions hold, and ends its turn. With the earlier ending it states instead that it is ready to archive, and waits for the user. If something named in step 2 still runs, it also tells the user not to archive this session until that work reports, relays the result to the successor, adds "wait for X to report first" to its closing line, and holds the clear until then.

### The close

There are two forms. Keep them apart.

**The earlier ending (what ran).** The old session states that it is ready to archive, once the same conditions hold as for the clear below. The user archives it. Seen working, every time: across several chains of successors, and in every rolling handoff (a handoff made while helpers still run, where the old session stays open and forwards their results). It is the fallback for the newer form.

**The close-out by the successor (untested in every part: not yet run in a real handoff).** The rule behind it, as first given:

> "whenever a successor session takes over we want it to mark its parent as ready to archive once that parent has finished running any ... and finished its wrap-up. And also it can automatically archive that parent as well if it's able to."

The cut words mean the old session's helpers.

The block goes into every start prompt, with the old session's id filled in. The successor archives the old session if the user's setup allows it. Where the setup does not allow it, the old session's closing line says the successor will mark it done and the user archives it.

Where the block goes:
- A plain handoff: the successor's start prompt.
- A standby successor (one started early on a turn the user typed, left waiting until a message wakes it) started earlier: the message that wakes it.
- A supervised handoff that starts a new coordinator (the session that supervises another: it starts or adopts it, gets short reports and corrects course): the coordinator's prompt, not the work session's. The coordinator archives the old session, and the clear goes to the coordinator.
- An already-running coordinator adopts the successor: the successor carries the block as in a plain handoff, and the clear goes to the successor (untested).

The block travels in the prompt because the successor never loads the handoff procedure, so the prompt is how the rule reaches it. The block says, in this order:

First: archive the predecessor (item 4) if the user's setup allows it. If not: do items 1 to 3, do not archive, and tell the user in one line that it is ready to archive.
1. Wait for the predecessor's message starting "CLEAR TO ARCHIVE". Idle alone is not clear: a session waiting on a helper also looks idle. Do not reply to that message, because a reply wakes the session, and a session that is working cannot be archived. If no clear has come by your first stopping point and the predecessor shows idle, ask it once whether it is clear. No answer: leave it open and tell the user. It answers "not yet": keep waiting for the clear. None by the end of your own work: leave it open and tell the user (untested).
2. Check that you are yourself detached (at top level). If not, detach yourself, because archiving a session also archives its idle children (checked against one tool's descriptions, not run).
3. Retitle the predecessor as done, for example "[DONE] <its name> - archive me".
4. Archive it. Refused because it is still working: carry on with your own work and try again once it shows idle, at the latest before you end the turn. If it is still busy then, try on your next turn. Refused for another reason (the user has it pinned, or open on screen): do not work around it. The done title is the marker. Tell the user in one line.

The block's last line: if you hand off before this is done, put this block, with the same id, in your own successor's start prompt, and tell the predecessor who to send the clear to.

The old session sends the clear once all three hold. It may do so on the turn of the handoff, or on a later turn when the last helper reports.
- The wrap-up passes, and nothing from step 2 is still running or waiting to be relayed.
- Every session that must outlive it is promoted.
- Anything still needed from a place that archiving deletes is copied somewhere durable. One host deletes an archived session's own notes folder, and files kept only there were lost once.

Then it messages the successor (the coordinator, in a supervised handoff that starts one) "CLEAR TO ARCHIVE: wrap-up finished, nothing running" and ends its turn. If the successor has handed off first, the clear goes to the session it named (untested). Asked early by the successor, the old session answers "not yet" and names what it waits for (untested). The successor acts on the clear only, never on the old session looking idle. With the user told not to archive until the named work reports, this is meant to keep a session with running helpers from being archived. Untested: the close-out has not run.

Fallbacks for the close-out, each untested unless noted:
- No messaging between sessions, or no session tools at all: leave the block out of the start prompt and close the earlier way (observed, it is what ran).
- The setup does not allow the archive: the successor waits for the clear, detaches, retitles, does not archive, and tells the user, who archives.
- No nesting: skip the detached check.
- Nested but unable to detach: do not archive. Retitle and tell the user.
- No retitle action: go on to archive.
- No archive action, or archiving refused for a reason other than still working: the done title is the marker, and the user is told in one line.
- No way to read session state: ask the old session once instead of checking that it is idle.

### Variants

- **Rolling handoff.** Use it when helpers are still running. The successor starts at once. The old session stays open and forwards one line per result ("job, status, notes path", where the notes path is the path of the notes file holding the job's detail) until all pending jobs have reported. A job that died is forwarded as died, with how to re-run it. After the last pending result, the old session re-runs every wrap-up row, not only the version-control one. Only then does it send the clear, or, with the earlier ending, say it is ready to archive. The reason: waiting for all helpers first leaves helper lanes idle, and handing off with helpers running is more parallel. Seen three times, each with the earlier ending. The successor did useful work during the tail each time. The first two times the old session forwarded results one line at a time. The third time its jobs were cut off by a usage limit, and its final account of what was and was not on disk made the restart possible. It relies on both sessions being open at once, plus messaging. If your tool cannot do this: wait for all helpers before handing off. That works (seen), but it left helper lanes idle for about half an hour. A helper lane is one parallel stream of helper work inside a session. A lane with no job ready sits idle.
- **Supervised successor (optional).** A coordinator is the session doing the supervising: it starts or adopts another session, holds the results file, gets short reports and corrects course, and stays out of the detailed work. The results file is the file of the run's results and measurements. The coordinator owns it and writes it in its own folder, fed by the work session's log. A results file in the work session's folder has no owner once that session archives (untested). When coordinator and work session share one project folder, the results file is any file there that only the coordinator writes. A settings change the trial needs gets the user's OK before the start (untested). If your tool cannot do this: a plain handoff, since the variant is optional. Use it when the next session should be steered from outside. It is not worth it when the coordinator would only relay messages both ways, or when the work session sits in a read-and-wait loop with the user. There are two forms:
  - *New coordinator, the default form.* The ending session starts a coordinator, and the coordinator starts the work session as its child. It needs nested sessions and messaging. Untested as a whole: its halves ran separately. The fallback, a plain handoff, is seen working.
  - *Adoption.* The ending session starts the successor as usual and hands it by message to a coordinator that already runs. It needs messaging. Seen working. The fallback, a plain handoff, is seen working.
  - *The work session's duties* (seen working for the reporting shape: status line, reports only on done, blocked or needs-decision, and the log, which ran through one long supervised session; the handoff duty carried across a handoff once; the other duties are written from the same runs but not checked one by one, untested as a set) travel in its start prompt. End each turn with a one-line status (working, done, blocked, or needs-decision, plus one sentence of result). Add only the lines that apply, under a small fixed length: paths changed, how verified, a decision question with its own pick, the notes-file path. Detail goes in a notes file. Start the closing recap with the same status line. Send no receipts and no progress messages: silence means working. Once the session is not nested under the coordinator, or a message names a new one, message that coordinator on done, blocked or needs-decision only. Log per task or stage to a log file with agreed columns. Name every tool it reached for and did not have, and never work around a missing tool silently. Forward user requests that belong to the coordinator, quoted and dated. On its own handoff, copy these duties into its successor's start prompt and message the coordinator the successor's id.
  - *The coordinator's duties* (coordinators recording their own size was seen working; the rest is untested as a set): hold the results file, record its own size at the start and end, read the reports, correct course, and stay out of the detailed work. Reading another session's size by its id is untested. If your tool cannot read a session's own size, skip the size records and keep the rest (untested).
- **Pre-started standbys (optional).** A standby successor is started early, on a turn the user typed, told to report its context size and wait. At handoff, a message naming the brief path wakes it. It exists because hosts often refuse starts on turns the user did not type. It relies on starting sessions, messaging, and a way to read a session's size. Seen working: it carried coordinator and helper-session swaps with no input from the user. If your tool cannot do this: start the successor at handoff instead, the default path. Without messaging, the user pastes the brief path into the standby (untested). Without a size tool, the standby answers READY instead of a size (untested).
- **Coordinator handover, work session its child (optional).** The brief carries each child's id, title, what it is doing, its log path, and the results file the successor now owns. The order as it ran: write the brief, start the successor on a turn the user typed, promote the work child, tell it the new coordinator, wait for the successor's first message, promote the successor, wrap up. The wrap-up checklist now runs first, as step 1 of the procedure. The child is told twice, by the old coordinator and by the successor, so it never reports to an archived session. It relies on nesting with promote, plus messaging. Seen working: the successor adopted the promoted child by message alone, and the child's first report came back. The fallback: the user tells the work session who its new coordinator is and carries its reports. Without promote, do not archive the old coordinator while the child must stay alive (untested). A supervision block's handoff line also carried across one handoff: the successor, given the block by its predecessor, reported to the same coordinator.
- **Coordinator handover, work session not its child (optional).** The replaced session coordinated a separate, already-running work session. The brief says the new coordinator gets no automatic notes and must ask the work session to message its reports. It relies on messaging. Untested: tried once, outcome unconfirmed. The fallback is a plain handoff, where the user relays reports (untested).

### What is left out

- **The lessons sweep and reflection questions of the full wrap-up:** depositing what the session learned into per-skill note files for a later merge pass, and a short set of questions the user reads to catch blind spots. The checklist here saves work and state. You lose the learning loop.
- **A separate, lower context stop for helper agents.** The warning here covers the main session only. The same mechanism with a lower threshold would cover helpers, untested as a second config.
- **The longer checklist's recipe file for shared repos:** how to stage only your own changed lines when a file carries other sessions' uncommitted work. The checklist here has the staging rule (row 1a). It ships no recipe for staging only your own changed lines.

## What you need

Must-have:

- A fresh session that can read a brief. At minimum, the user opens a new session and pastes a start prompt.
- Somewhere the brief can live that the successor can read: a repo, a shared folder, or the start prompt itself.
- For the warnings: an automatic check that runs on user prompts and can read the session's token usage. Without one, the user watches the tool's context meter.

Nice-to-have:

- The ending session can start sessions itself.
- Session nesting with a promote or detach action.
- Messaging between sessions with receipts (peers, in-flight results, rolling handoff, the clear).
- Retitle and archive actions for another session, and a way to read a session's state (close-out by the successor).
- A way for a session to read its own size, or another session's (standbys, coordinator cost records).
- Version control, for commit hashes and a committed brief.

## Build it

1. Look at what your user already has: wrap-up checklists, handoff notes, todo lists, automatic checks, and what the tool offers for starting, nesting and messaging sessions. Extend what is there instead of adding a second version.
2. An example for one harness is in [examples/](examples/). Read it for the mechanics and the wording, then fit it to your user.
3. Build the smallest version: the brief alone. Before a long session ends, write the brief and start a fresh session whose first instruction is to read it. Keep the failed-attempts section. Preferring this to compressing or pushing on is a design choice here, not a measured result.
4. Add the warnings: the prompt-time check with two absolute-token thresholds, so handoffs happen before degradation and not after.
5. Add the wrap-up gate and the in-flight check, so nothing uncommitted or still running is lost.
6. Add successor start, promote and tell-peers-last, once the tool can start and message sessions. The order is the mechanism: brief, start, first message, promote, peers, then "ready to archive", with the user archiving.
7. Once step 6 works, put the close-out by the successor in its place: the block in the start prompt, the clear, the retitle, the archive. Keep "ready to archive" as its fallback. The successor archives if the user's setup allows it. This part is untested.
8. Add the rolling handoff for sessions that run helpers.
9. Add the supervised variant for successors that should be watched from outside. Either the ending session starts a coordinator that starts the work session as its child, or it hands the successor to a coordinator that already runs.
10. Stop before you change anything. Go through "Ask your user first", fit the steps above to the answers, show your user the plan, and build once they agree.

## Ask your user first

1. **What can your tool do: run a check on each prompt, read token usage, start sessions, nest them, message between them, retitle and archive another session?** This decides which parts you build and which fallbacks you use. With none of these, build the brief, the checklist and a start prompt to paste.
2. **When do your sessions start to degrade, or when does the tool compress them, and do you want one warning or two?** This sets the thresholds. Use absolute tokens, never a percentage of the window. Set an early warning below that point, then a hard point to hand over, also below it. Set both in absolute tokens for your own sessions. The example ships one setup's values, untested on any other window, model or tool. Two steps give an early nudge and a late order. One step is simpler, but untested.
3. **Where should briefs live, and who must be able to read them?** This decides between a committed file in the project's docs, a plain file in the working folder, and pasting into the start prompt.
4. **May a successor archive its predecessor, and may the ending session archive itself?** The close-out block goes into every start prompt. The successor archives its predecessor if the user's setup allows it. Where the setup does not allow it, the successor waits for the clear, detaches, retitles the old session as done, does not archive, and tells the user, who archives. The ending session never archives itself unless the user says to, with either ending.
5. **Do your sessions run helpers, or work alongside other sessions?** Helpers make the rolling handoff worth building. Peer sessions make "tell the peers last" necessary. With neither, leave both out.
6. **Should the next session be measured or steered from outside?** If yes, add the supervised variant. A coordinator costs a second session start. Use a plain handoff for an ordinary continuation.

## Other agents

An example for one harness is in [examples/](examples/). What it does, in tool-neutral terms:

- **When it runs:** the check runs on each user prompt. A skill file holds the procedure, loaded when a handoff is due.
- **What it reads:** the end of the session transcript and a small config file of thresholds and warning lines. It takes the last usage record's total: the full input size of the last turn.
- **What it decides:** which is the highest threshold passed. It also decides whether the prompt is really a message from another session or an app notification, and whether a compression boundary has made the last total stale.
- **What it outputs:** one warning line, or nothing. It prints nothing on automated prompts, below the first threshold, or when the total is stale. An unreadable config prints one warning line, so a broken file shows.
- **What the skill holds:** the seven steps, with the rolling handoff, the merged brief contents, the close-out block and the start-refusal fallback chain as instructions. A table maps each step to one host's session tools, including a row for reading a session's own size and rows for the close-out block and the clear. Next to it are the wrap-up checklist that step 1 requires (a cut of a longer one) and a supervised-variant file: who coordinates, the steps, the work session's supervision block, pre-started standbys, and handing the coordinator role on.

What ran for real: the procedure with its earlier ending, and the warning mechanism, in live sessions. The check's file ran exactly as shipped, wired with its settings file over four short prompts in one session, with the config's thresholds lowered for the run. It was silent on the first prompt, printed the first line past the first threshold, the second line past the second, and was silent below both. The shipped threshold values were changed after that run. The tests cover the shipped threshold values, the silence on automated prompts, missing transcripts, bad input and the compression reset. The skill file, the supervised-variant file and the checklist were not run as files. The close-out by the successor ran nowhere.

What to look for in your own tool:

- A trigger that runs when the user sends a prompt and can add a line the agent sees.
- A transcript, log or meter that shows current token usage, and a mark in it for when the conversation was compressed.
- A way to tell a prompt the user typed from an automated one.
- Actions to start a fresh session in a chosen folder, detach it, message it, retitle it, archive it, read a session's state and read a session's own address. Make your own table that maps each step to these.
- Skills, or a plain document that the standing instruction file points to, with one line saying when to read it.

## What went wrong for us

- **Nobody was listening.** One session announced "closing" before its successor was live. The successor first spoke six minutes later. Fix: tell peers only after the successor's first message, and treat a receipt as the only proof a redirect landed.
- **The first message went nowhere.** Twice, the ending session copied its own address from the previous brief instead of reading it from the host at write time. The successor's first message went to a session that did not exist. Fix: read the address when writing the brief.
- **Reports stopped.** The successor was detached to top level before its first message, and its reports stopped reaching the ending session. Fix: wait for the first message, then promote.
- **A brief was saved where the successor could not read it.** Fix: paste the brief into the start prompt and send a copy to the coordinating session. The paste half was seen working. The send-a-copy half is written, not run (untested).
- **Job queues ran dry across repeated handoffs.** Those queues fed an exclusive tool. Fix: the brief pastes the queue status and names keeping at least two jobs ready per tool as the successor's main job. Adopted, not separately verified.
- **The successor used a superseded version.** A brief called components "old" and "new" instead of naming them by revision and file, and the user caught it. An earlier brief had named the component correctly, and later briefs dropped that line. Fix: name things by revision and file, carry naming facts forward from brief to brief, and where the project keeps a manifest (its own list of its current pieces and their versions), paste its output into the brief. Adopted, not separately verified.
- **The successor lacked the project's agents and automatic checks.** It was started in the ending session's home folder instead of the project's. Fix: start it in the project's folder.
- **The wrap-up step was skipped** under a short go-ahead from the user. Wrap-up then ran only after the successor already owned the results file, which cost an extra turn. Fix: run the steps in order, and never skip one as probably done. Adopted after one failure, not separately verified.
- **Draining all running work before a handoff** left the helper lanes thin for about half an hour. Fix: hand off with helpers still running, as in the rolling handoff.
- **A start was refused.** The host declined because the turn did not come straight from the user's own message. Fix: retry on the user's next message.
- **Two sessions started two successors.** After a refused start, the old session and its coordinator each held a retry. They started two successors from one brief, seconds apart. The duplicates traded stand-down messages, and the surviving one had to be found by checking session state. Another time, two sessions both stood ready to retry on the user's next word. Fix: exactly one party starts the successor. Name it whenever the start is handed on, and tell the other not to retry. A session told to stand down checks the session list before changing course again. Where the tool has no session list, it asks the user or the other session (untested). Adopted, not separately verified.

## How to tell it works

- **Test your own check with sample inputs** before wiring it. Expect: the right line for a total past each threshold, silence below the first, silence on an automated prompt (a message from another session or a notification), clean exits on a missing or broken transcript, one warning line on an unreadable config, and silence when a compression mark follows the last total. The example ships these cases as a test suite you can read.
- **Try the warning in your tool.** Wire the check, set the first threshold low for a moment, and expect the warning line on the next user prompt, naming roughly the right size. Then restore the real values.
- **Check a real handoff.** Expect these: the successor's first message arrived in the old session, and peers answer the successor and not the old session. The old session's closing line names the successor and says the successor will archive it once the clear is sent. With the earlier ending, it says it is ready to archive instead.
- **Check the close-out by the successor.** Expect the clear to go out only after the last helper reported and the wrap-up passed. Then the old session carries the done title and is archived, or the user was told in one line why not. The successor is still alive afterwards.
- **Signs it is NOT working:**
  - No warning line ever appears in a plainly long session.
  - A warning appears right after the tool compressed the conversation. The total is stale.
  - A peer still messages the archived session. It was told too early or never.
  - A session was archived while one of its helpers still ran. It was cleared too early, or archived on idle alone.
  - A successor disappeared together with the old session. It was not detached before the archive.

We have not compared a handoff with the tool's automatic compression head to head. Preferring the handoff is a design decision, not a measured result.

## As of

2026-12-10. The threshold values are likely to go stale first, because they depend on the window, the model and the tool.
