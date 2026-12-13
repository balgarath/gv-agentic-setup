---
name: handoff
description: Use when a session's context is getting high, or the user says "hand off", "create a handoff", "start a successor session", or "get this session to a stopping point". Runs the wrap-up checklist, writes a handoff brief, starts a successor session with everything it needs, promotes that session to top level, tells linked peer sessions, then clears the successor to archive this session (or, where that close-out is not in use, states that this session is ready to archive).
---

# Handoff

The rule, as first given: "Whenever we invoke this handoff skill, number one, make sure
session wrap up is already ran, and then number two, we create a child session with all
the instructions that it needs. We promote that child session to a top level session, and
then we just state in this session that we've created the handoff and that we're ready to
archive." (Its last clause is the earlier ending: this session says it is ready and the
user archives it. Every handoff so far closed with that statement; it is now the
fallback in step 7.)

The addition, as given later: the successor marks this session done and archives it once
its helpers and wrapup are finished. In the words given: "whenever a successor session
takes over we want it to mark its parent as ready to archive once that parent has
finished running any subagent workers and finished its wrap-up. And also it can
automatically archive that parent as well if it's able to." Step 4's close-out block
carries it to the successor, which archives this session if the user's setup allows it.
(Untested: not yet run in a real handoff.)

Run the steps in order. Don't skip one because it "probably" happened. Steps 1-7 are the
portable procedure and name no host tool. How each step maps to one host's session tools
is in the binding section at the end; if your host has no session tools, the fallbacks in
step 4 and the earlier ending in step 7 still work.

## 1. Session wrapup must have run

If the wrap-up checklist (`WRAPUP.md`, next to this file) hasn't run this session, run it
now and get every row to PASS, or to N/A with a reason. Commits are pushed and the docs
and TODOs are current. Don't skip this step under a short go-ahead from the user: skipped
once, the wrap-up then ran only after the successor already owned the results file (the
file of a supervised run's results, which its coordinator owns and writes), costing an
extra turn. Work still running is not a FAIL here: the checklist's row 1c
counts an item as handed off once step 2 names it in the brief — in a rolling handoff
(step 2), row 1c lists the pending jobs instead of waiting for them.

## 2. Work still in flight

Re-run the wrap-up checklist's still-running check (row 1c) now; for each item it names:
- Its result comes back HERE, not to the successor: a background run reports to the
  session that started it. Either wait for it, or name it in the brief with where its
  output will land (commits, files), how the successor checks for it, and how to re-run it
  if it died.
- While it runs, tell the user NOT to archive this session until it reports, and relay
  its result to the successor by message. Without messaging, the user carries the result
  to the successor (untested).
- Any session this one started that must outlive it (a supervised child, a helper session): promote
  it to top level before this session can be archived (on a host that nests sessions,
  archiving takes idle children with it), and name it in the brief. A child of this
  session's children stays under them, so they promote their own first. For a supervised
  child, have the successor message it its name as the new coordinator (see
  `SUPERVISED.md`, next to this file).

**Rolling handoff (helpers still running).** Don't drain the running work before handing
off: a full drain before a handoff left the helper lanes (parallel streams of helper
work) thin for about half an hour;
handing off with helpers still running worked better (three times now; the third time
the jobs were cut off by a usage limit, and this session's final account of what was and
wasn't on disk is what made the restart possible). Helpers cannot move between
sessions, so the ending session writes its brief (step 3) with running jobs marked
PENDING (notes paths), the successor starts at once (steps 4-6 as usual), and this
session stays open, forwarding one line per hand-back — a helper's end-of-job report —
("job, status, notes path") to the successor until all pending jobs have reported. A job
that died will never report: forward it as died, with how to re-run it. On a host with
no messaging between sessions nothing can be forwarded: wait for the helpers before
handing off instead (that worked, but left the helper lanes thin). Step 1
still runs first: the wrap-up's row 1c lists the PENDING jobs as handed off to this
brief. Once the last one has reported, run the wrap-up checklist's rows again — every
row, not only git — for anything the late results changed, then close (step 7: the clear
goes out only now). Never archive this session before its last hand-back, and never send
the successor the clear before then: archiving this session kills its running helpers.

## 3. Write the handoff brief (committed, or pasted when there is no repo)

Put it in the project's docs (for example `docs/<area>/HANDOFF-<phase>.md`), or update the
existing one. When the work landed in another repo than the working folder, that repo is a
valid home. A project with no repo works with a plain file in the working folder; name its
path in the start prompt. When the only place to save it is one the successor cannot read,
paste the full brief into the successor's start prompt, and send a copy to the session you
coordinate with (we saw a brief sit saved where the successor could not read it). Include:
- **Goal and state:** the goal in one line; what is done, with commit hashes; what is in
  flight (from step 2, PENDING jobs with notes paths); what's next, in order, starting
  with the very next concrete step. Name components by revision and file, never "old" and
  "new" (a brief that said "old"/"new" made its successor use a superseded version; an
  earlier brief had named the component correctly, and later briefs dropped that line —
  carry naming facts forward from brief to brief); where the project keeps a manifest
  (its own list of its current pieces and their versions), paste its output into the
  brief.
- **Pointers:** the plan, progress log, decisions log and open-items list paths. Point,
  don't paste.
- **Peer sessions:** names, how to reach them, their reply addresses, and any standing
  rules (a single driver for an exclusive tool — a program only one agent can safely
  drive at a time — or a concurrency cap on heavy jobs). Read this session's own id or
  address from the host at write time, never copy it from the last brief (twice, a copied
  id sent the successor's first message to a session that did not exist). For a peer that
  may or may not have acted on a message, name the message and how the successor checks
  (ask it for HEAD), rather than calling it "on hold".
- **Standing permissions and decisions the user gave this session**, quoted, with the
  date, and the user's let-it-decide instruction if one is in force (only then). A let-it-decide
  instruction means the user told the session to take its own recommendation on design,
  look and process calls, log each decision, keep going, and report what it decided at
  the end, while merges, spending and deletes stay the user's — it is not the tool's
  auto-approval mode. A new session doesn't inherit any of this otherwise.
- **Decisions made and why**, and **failed attempts**, so they aren't repeated: what was
  tried, what happened, and why it was dropped.
- **Job queues (sessions feeding an exclusive tool from a queue):** paste the current
  queue status and a table per tool: ready jobs, the job after next, and jobs a recent
  landing made stale. Keeping at least two jobs ready per tool is the successor's main
  job; say so. (We saw queues run dry across repeated handoffs.)
- **First actions for the successor:** message this session and the peers with its own
  name, then the session-start checks (git pull, tool state, and whether another session
  holds an exclusive tool), then, when this session sends its clear, the close-out block
  from step 4.

Date every fact in the brief, since a fact from last week is a hypothesis now.

## 4. Start the successor

If the user wants the next session supervised, follow `SUPERVISED.md` (next to this
file): the session started here is then a coordinator, which starts the work session
itself. Otherwise this session starts the work session directly.

Either way, paste this close-out block into the start prompt with this session's id
filled in (for a standby started earlier, into the message that wakes it). The successor
doesn't load this skill, so the prompt is how the rule reaches it. The block's items name
the Claude desktop app's session tools (binding section, "close-out block"); on another
host, put your own tool names in when you paste it. In a supervised handoff, the block goes where `SUPERVISED.md` says:
into the new coordinator's prompt (option A), or, where a coordinator already running
adopts the successor (option B), into the work successor's prompt as in a plain handoff
(untested).

The successor archives this session if the user's setup allows it. Where it does not,
the successor waits for the clear, detaches, retitles, does not archive, and tells the
user in one line. (Untested: the block has not yet run in a real handoff. Its refusals
and the idle-children rule were checked against the host's own tool descriptions.)

```
Close out your predecessor, <this session's id>. Archive it (item 4) if the user's setup allows it. If not: do items 1-3, don't archive, and tell the user in one line that it is ready to archive.
1. Wait for its message starting "CLEAR TO ARCHIVE". Idle alone is not clear: a session waiting on a helper also looks idle. Don't reply to that message; a reply wakes the session. No clear when you reach your first stopping point: if get_session shows it idle (no way to read that: skip the check), ask it once whether it is clear. No answer: leave it open and tell the user. It answers "not yet": keep waiting for the clear; none by the time you end your own work, leave it open and tell the user.
2. Check get_session "self" shows detached: true. If not, call detach_session "self": archiving a session also archives its idle children. No nesting on this host: skip this item. Nested and no way to detach: don't archive; do item 3 and tell the user in one line.
3. set_session_title on it: "[DONE] <its name> - archive me". No way to retitle: go on to item 4.
4. archive_session on it. Refused because it is still working: carry on with your own work and try again once get_session shows it idle, at the latest before you end the turn; if it is still busy then, try on your next turn. A call reported as refused can still have gone through (seen in archive calls outside a handoff close-out: the retry said "already archived"): check get_session before retrying. Refused for another reason (pinned, open on screen), or no way to archive: don't work around it; the title is the marker, and tell the user in one line.
If you hand off before this is done, put this block, with the same id, in your own successor's start prompt, and tell the predecessor who to send the clear to.
```

Start a successor:
- a **fresh** session (empty context, not a fork of this one), in the project's folder
  the work belongs to (a successor that kept the ending session's own home folder lacked
  the project's agents and automatic checks);
- a start prompt that names the brief path (or holds the brief, per step 3) and tells the
  successor to read it first, then message this session (by the address read in step 3)
  and the peer sessions with its own name BEFORE its longer start checks, then run the
  start checks and continue the next steps;
- a clear title, such as "<Project> <phase>: <area> (successor)";
- no separate worktree if the project forbids worktrees.

Starting the successor is this skill's job; don't hand it to the user. Hosts refuse some
starts: a start on a turn the user did not type can be refused, and a session that
another session started or forked can be refused whenever it tries — the refusal says not to try
again on this turn, so don't. The fallbacks, in order:
- say so in one line and retry on the user's next message, typed in the app itself (that
  retry worked);
- where the host lets a session propose a start for the user to approve, propose it
  (proposals were refused more than once; one went through). A proposal belongs to the
  session that made it: archiving that session drops it. Where another session can
  start the successor on the user's typed word, have it do that and tell the proposer
  to dismiss its proposal (that worked once);
- do the next job here with a helper, and save the brief as a file the user can start a
  new session from (that ran once: the job ran and the file was saved; a session started
  from the file was not confirmed);
- print the full start prompt in one block for the user to paste into a new session
  (untested as a routine path).

Exactly one party retries or starts the successor. When another session (a coordinator)
could also start it, name the one starter — default: the coordinator, on the user's typed
word — and tell the other not to retry: two sessions once started two successors from one
brief seconds apart, and the duplicates traded stand-down messages until session state
was checked. On a duplicate, check the session state of both first and send ONE decision
to the survivor. A session told to stand down checks the session list before changing course
again.

If the host cannot start sessions at all, go straight to the last fallback, and continue
at step 5 once the successor speaks. On a host with no messaging between sessions, the
user stands in for the first message: the start prompt and the brief's first actions
then tell the successor to answer the user with its own name instead of messaging, and
the close-out block is left out (step 7 then closes the earlier way); ask
the user to say when the successor has read the brief and answered; steps 5 and 6 then run through the user, or are N/A where nothing
nests and no peers exist (untested).

## 5. Promote it to top level

Wait for the successor's first message (step 4 tells it to send one early). Until then
this session still answers its peers. If none comes within a few minutes, check the
successor's state and tell the user; don't redirect the peers yet. If it stays silent,
treat the start as failed: this session is still open, so nothing is lost — start again
(step 4's fallbacks) or hand the brief to the user (untested; a successor has not been
seen to stay silent). Once the first message has arrived, promote the new session to top
level, so it stands alone and isn't nested under the session being archived. Promoting
earlier stops its reports reaching this session. On a host without nesting, this step is
N/A; on one that nests but cannot promote, don't archive this session while the successor
must stay alive (untested).

## 6. Tell the peers, once the successor is live

With the successor's first message in (step 5), message every linked or peer session this
one coordinates with: say that the successor exists, give its name, and say to send
future messages there. (A helper session announced "closing" and its successor first spoke six
minutes later, so for six minutes nothing was listening.) Expect a "Received: <title>"
receipt back; a send that reports only "delivery not confirmed" proves nothing, so the
receipt is the only proof it landed. On a host whose messages carry no receipts, ask each
peer to answer the redirect with one line naming the successor; silence means it did not
land — send again, then tell the user and name the peer in the closing line (untested).
On a host with no messaging, the user carries the redirect and says which peers have it,
in place of the receipt (untested).
A peer that was never redirected may keep reporting to a session that already handed off:
the send can still succeed, and only the recipient's title in the send result gave it
away once. Read the title in each send result; if it says done or draining, find the
successor in the session list (where your host has none, ask the user) and resend. That
worked once, with one extra round.

## 7. Close this session

State plainly: "Handoff created: <successor title and link>. It will archive this session
once I send the clear", plus any "wait for X to report first" from step 2. Where the
user's setup does not allow the archive (step 4), say instead that the
successor will mark this session done once you send the clear, and the user archives it.

Send the clear once all of these hold, on this turn or on the later one when the last
helper reports:
- the wrapup passes, and nothing from step 2 is still running or waiting to be relayed;
- every session that must outlive this one is promoted to top level;
- anything still needed from a folder that archiving deletes is copied somewhere durable
  (binding section, "the clear": what this host deletes).

Then message the successor (the coordinator, in a supervised handoff that starts one)
"CLEAR TO ARCHIVE: wrap-up finished, nothing running" and end the turn. The successor
marks and archives this session (step 4); don't archive it yourself unless the user says
to. If the successor handed off before it closed this session out, it has said who gets
the clear (the block's last line): send it there (untested). In a rolling handoff the clear waits:
this session stays open, forwarding each pending job's result to the successor (step 2),
re-runs the wrap-up rows after the last one, and sends the clear only then. Clearing or
archiving it earlier kills its running helpers. If the successor asks before then
whether this session is clear, answer "not yet", naming what it waits for (untested).

**The earlier ending** (the fallback, and the ending that ran: no handoff has closed
with the clear yet). Use it when the host has no messaging between sessions: the clear
could not arrive, so step 4 leaves the close-out block out. Once the same three conditions hold, state plainly: "Handoff created:
<successor title and link>. This session is ready to archive", plus any "wait for X to
report first" from step 2; the user archives it. Don't archive it yourself unless the
user says to. In a rolling handoff this session is not ready to archive yet: it stays
open, forwarding each pending job's result to the successor (step 2), re-runs the
wrap-up rows after the last one, and says "all pending jobs reported — ready to archive"
only then. Archiving it earlier kills its running helpers.

---

## Binding: Claude desktop app

The steps above, mapped to the session tools of the Claude desktop app (Claude Code
sessions run from the app). Load deferred tools with ToolSearch first. Other hosts: map
each step to your own tools and add a binding section for them here.

| Step | Tool and arguments |
|---|---|
| 2, in-flight results | A background run can be resumed only within the session that started it (the `resumeFromRunId` argument of the Workflow tool, where your host has one), so the result returns here. Relay it with `mcp__ccd_session_mgmt__send_message` to the successor's id |
| 2 and 5, promote | `mcp__ccd_session_mgmt__detach_session` on the child's id. Archiving a session also archives its idle children (checked against the tool descriptions, not run) |
| 3, own id | `mcp__ccd_session_mgmt__get_session` with `"self"` at write time. If a send to an id fails, find the session with `mcp__ccd_session_mgmt__list_sessions` by title |
| Own size (used by `SUPERVISED.md`) | `mcp__ccd_session_mgmt__get_usage` returns this session's context and usage totals; it also accepts another session's id, so a coordinator can read a child's or standby's size itself (untested for another session's id) |
| 4, start | `mcp__ccd_session__start_session` with `initiation: "user_asked"` (the user asked for the handoff), `context: "fresh"`, `cwd` set to the project's folder, the start prompt, a `title`, and `use_worktree: false` where the project forbids worktrees |
| 4, refusal | A start was refused with "Start sessions only on the user's own words to you here" when the turn didn't come straight from the user's own message, and a session that another session started or forked was refused on every such turn ("Don't try again on this turn"); once, the auto-approval check refused a start on a turn a message woke, with "[Unsanctioned Communication]", same outcome — the block is per turn: the same session's starts went through on turns the user typed. On a session's first turn, naming any `cwd` was refused ("it can only start sessions where this one runs, in this project") while the same call without `cwd` started in the same folder. A proposed start (`initiation: "own_initiative"`) was refused more than once and went through once; a proposal cannot carry `cwd`. A proposal from a session that another session started was refused too ("Nothing was proposed") |
| 4, close-out block | The block's short names: `get_session` (session state: idle or working, and `detached`) is `mcp__ccd_session_mgmt__get_session`, with `"self"` for the successor's own; `detach_session` is `mcp__ccd_session_mgmt__detach_session`; `set_session_title` and `archive_session` are the app's session tools of those names. `archive_session` refuses a session that is mid-turn or that a message just woke (so no reply to the clear), with "still has live work (... a queued message ...)" (that text comes from archive calls outside a handoff close-out, not from a close-out run), and one the app is keeping for the user (pinned or in use). Seen in auto mode on a setup where a hook rewrites tool input: a call failed with "a hook changed this call's input after auto mode reviewed it", and it was reissued once with the input the error quotes (not seen without such a hook). A call reported as refused can still have gone through (seen in archive calls outside a handoff close-out: the retry said "already archived"): check `get_session` before retrying |
| 6, tell peers | `mcp__ccd_session_mgmt__send_message`; a send reports "delivery not confirmed", so wait for the "Received" receipt |
| 7, the clear | `mcp__ccd_session_mgmt__send_message` to the successor's id (the coordinator's, in a supervised handoff that starts one). Archiving a session deletes its side-session-notes folder, and files kept only there were lost that way once: copy what a later session needs into a project folder or repo first |
| 7, link | In replies inside the app, link a session as `[<title>](#<session id>)` |
