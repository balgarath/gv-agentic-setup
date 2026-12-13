# Supervised handoff: the next session starts supervised

A **coordinator** is a session that starts or follows another, gets short reports from it
and corrects its course, staying out of the detailed work. The ending session cannot
coordinate: it is archived. Someone else must hold the reporting contract and the results
file — the file of the run's results and measurements: the coordinator owns and writes
it, in its own folder, and the work session's log feeds it (a results file in the work
session's folder has no owner once that session archives; when both share one project
folder, the results file is any file there that only the coordinator writes). The handoff skill still runs
every one of its own steps; this file adds only the supervision parts. Host tools: the binding table in `SKILL.md` covers every call this
file needs (start, promote, message, and reading a session's own size).

## Use it when

The next session's work is a long build or fix, or a trial the user wants measured or
steered from outside. A settings change the trial needs gets the user's OK before the
start. Not worth it when you would only relay every message both ways, or
the work session sits in a read-and-wait loop with the user: let the user talk to that
session directly, and end supervision once it gets there. What earns the coordinator its
cost is active steering, not relaying and logging. For an ordinary continuation, use a
plain handoff: a coordinator costs a second session start.

## Who coordinates

"Turn-end notes": on a host that nests sessions, the parent is shown the end of each
nested child's turn.

| Option | When | Cost | Verdict |
|---|---|---|---|
| **A. Slim coordinator successor.** The ending session starts a coordinator; the coordinator starts the work session as its own child | No coordinator exists yet (the usual case) | One extra session start, plus a small stream of child traffic | **Default.** The work session is nested, so turn-end notes reach the coordinator, and the coordinator can promote it at its own handoff. Not run in full as written: an existing coordinator starting the next work session as its own nested child ran; the two-start form (a new slim coordinator that then starts the work child) has not run yet |
| **B. Existing parent adopts.** The ending session starts the work successor as usual, with the supervision block naming a coordinator that is already running | A long-lived coordinator already exists | No extra start | Use it when B's condition holds. The adopted session is not nested (it was promoted to top level), so there are no turn-end notes, only messages and its log. This ran: a successor coordinator adopted a promoted work session by message alone, and the receipt came back |
| C. Successor does the work; a separate coordinator watches it | — | Two starts, and the watcher is not the parent | Do not use: it is B without an existing parent and costs what A costs |

## Steps, option A (inside the handoff skill's run)

Not run in full as written; its halves ran separately (see the table above).

1. Handoff steps 1-3 as usual, with two briefs:
   - the **work brief**, as for any successor;
   - a short **coordinator brief**: the results file it owns, the baseline (the starting
     measurements the trial will be compared against), what to measure, the work brief's
     path, and the filled supervision block (below) to put in the work session's start
     prompt.
2. Handoff step 4: start the **coordinator** (fresh context) on the user's turn, in the
   folder where the work happens. Its start prompt says:
   - read the coordinator brief;
   - message the ending session its name;
   - the close-out block from `SKILL.md` step 4 (the coordinator archives the ending
     session; leave the block out of the work session's prompt);
   - log its own usage total to the results file just before starting the work session
     and again when supervision ends (the binding table's own-size row; on a
     host where a session cannot read its own size, skip the size lines and keep the rest
     — untested);
   - start the work session: no working folder named (same folder), a title, and a
     prompt of the work brief path plus the supervision block with its own id;
   - if that start is refused, say so to the user in one line and start it on their next
     message;
   - end its turn.
3. Handoff step 5: wait for the coordinator's first message, then promote the
   **coordinator** to top level. The work session stays nested under the coordinator.
4. Handoff step 6: tell the peers that work questions go to the work session and reports
   go to the coordinator; give both ids. The ending session's only message to the peers
   can come before the work session exists: then give the coordinator's id only, and have
   the coordinator send the peers the work session's id once it has started (untested).
5. Handoff step 7: close, naming both sessions; the clear goes to the coordinator. (The
   coordinator archives if the user's setup allows it, as `SKILL.md`
   step 4 says; if not, it retitles and the user archives. Where `SKILL.md` step 4
   leaves the block out for lack of messaging, there is no clear: close the earlier way,
   and the user archives the ending session. The close-out block has not yet run in a
   real handoff.)

The refusal risk sits in step 2. A session's first turn runs a task another session gave
it: such a turn started a session in its own folder with the working folder left out, and
was refused when any folder was named, with "it can only start sessions where this one runs, in this project" (one call each). So start the coordinator in the work's folder and
have it leave the working folder out. If the work is in another folder, expect a refusal:
the coordinator asks the user for one go message and then starts it.

## Steps, option B

1. Put the supervision block, naming the existing coordinator's id, in the successor's
   start prompt. Start the successor as handoff step 4. The close-out block from
   `SKILL.md` step 4 goes into the same prompt, as in a plain handoff: the successor
   archives the ending session, and the clear goes to the successor (untested).
2. Message the coordinator: the successor's title and id, the brief path, and "adopt it;
   its reports will come to you".
3. Handoff step 5: wait for the successor's first message, then promote it to top level.
   From then on the coordinator gets only messages and the log.

## One starter per successor

When a supervised work session hands off and its own start is refused, agree who starts
the successor before the user says go — default: the coordinator, on the user's typed
word — and tell the work session not to retry. The work session and its coordinator once
each started a successor from the same brief, seconds apart; the duplicates traded
stand-down messages until session state was checked. Another time, two sessions both
stood ready to retry on the user's next word. A session told to stand down checks the
session list before changing course again. On a duplicate, check the state of both (the
binding table's `get_session`) first, and send ONE decision to the survivor. (The one-starter rule comes from those
failures; it has not been separately verified.)

## The supervision block

The work session never loads this file, so everything it must do for its coordinator
goes in its start prompt. Put this block after its own job (its brief path, its
predecessor, its first actions). Fill the `<...>` slots; drop lines that do not apply.
The reporting shape and the log ran through a long supervised session with no reporting gaps. The other duties are untested as a set.

```
**Supervision.** Your coordinator is "<coordinator title>" (<coordinator
session id>). It keeps the results; you keep doing your job as briefed.
1. Report through your turn's end while you are nested under your
   coordinator; message it only for items 4 and 5 below:
   end the turn's last message with `STATUS: <WORKING|DONE|BLOCKED|
   NEEDS_DECISION> - <result in one sentence>`, then only the lines that
   apply: `CHANGED:` paths, `VERIFIED:` how, `DECIDE:` question and your
   pick, `NOTES:` notes-file path; 1,200 chars max, detail in the notes file.
   Start the closing recap you give when you wrap up with the same STATUS
   line. No receipts, no progress messages; silence means working. When not
   nested under it (detached, or a successor another session started), or
   once a message names a new coordinator, message that
   coordinator on DONE, BLOCKED or NEEDS_DECISION only, same shape.
2. Log per task or stage to `<work log path>`: <the columns, e.g.
   stage, arm (which experiment variant was in play), tool calls, wall
   minutes, rework yes/no, files changed>.
3. In each report also give: <what the coordinator tracks, e.g. helper
   count, anything on the watch list it gave you, the log path>. Name every
   tool you reached for and did not have; never work around a missing tool
   silently.
4. When the user asks you for something that belongs to the coordinator
   (a skill change, a decision about the trial), send it there quoted with
   the date.
5. If you hand off, copy this block, with your coordinator's id, into your
   successor's start prompt, and message your coordinator the successor's
   id (the successor is nested under you, so its turn ends do not reach
   the coordinator).
<The experiment itself, if any: what to alternate (A/B arms), what to try
(short vs long briefs), the user's words quoted with the date, the verdict
they want at the end.>
```

Item 5 carried across a handoff once: the successor, given this block by its
predecessor, reported to the same coordinator.

Keep the experiment's rules in the block and the build's own rules in the work brief, so
a later session can reuse one without the other.

## Pre-started successors

Starts are refused on turns the user did not type (the refusal notes in `SKILL.md`
step 4 and above), and a handoff often falls on one (a turn woken by a message). Start
the successor early, on a turn the user typed, with a prompt like "STANDBY: report your
context size, then end your turn; when a message names a brief path, read it and take
over". At handoff, wake it by message with the brief path and the close-out block
(`SKILL.md` step 4; untested), and ask for its size again after the brief. The sizes come from the binding table's own-size row — the coordinator
can also read a standby's size itself by its id (untested); on a host without such a tool, drop the
size reports and have the standby answer READY instead (untested). Title it
`[STANDBY n]` (n = wake order) so standbys are easy to spot, and promote it to top level
with the other children before you end. Each standby costs a full session start. Without
messaging between sessions a standby cannot be woken by the old session: the user pastes
the brief path into it instead (untested). This ran: several standbys carried
coordinator, supervisor and helper-session swaps with no input from the user.

## Handing the coordinator role on (the work session is your child)

When the ending session is itself a coordinator with a nested work session (archiving a
session also archives its idle child sessions, and a child waiting on a job is idle):

1. Detach (promote to top level) every child that must outlive you, before anything can
   archive this session. Detach ends turn-end notes to you; from then on read its log or
   its messages. Its own children stay under it, so a child that archives first detaches
   its own. If the successor is a session you started, it is your child too: detach both
   it and the work child.
2. In the handoff brief: each child's id, title, what it is doing, its log path, and the
   results file the successor now owns, plus "message the child your name as its new
   coordinator".
3. The successor messages the child its name and where reports go; you also tell the
   child, so it hears it twice and does not report to an archived session. Wait for its
   next report, which should name the new coordinator.

The order that worked when the old coordinator started its successor: write the handoff
brief, start the successor on a typed turn, promote the work child to top level, tell the
child the new coordinator, wait for the successor's first message, promote the successor,
wrap up. (That is the order as it ran; the wrap-up checklist now runs first, as the
skill's step 1, and it ran with the earlier ending of step 7.) The successor adopted the promoted child by message alone; its first
report came back.

## A supervisor replaced by a supervisor

When the session being replaced is itself a coordinator of a separate, already-running
work session (not its child), the brief must say: the new coordinator gets no automatic
turn-end notes from the work session (it is not its child), and must ask the work session
to message it its reports. Tried once; not yet confirmed to work. Without messaging
between sessions this variant is out of reach: use a plain handoff and let the user relay
reports (untested).
