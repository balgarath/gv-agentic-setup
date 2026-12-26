# Load less at the start: measure each role's starting context and give every piece one channel

Every session, and every helper it starts, carries a starting context of standing instructions, tool definitions, the skill list and memory. The model reads it again on every turn, and it grows without anyone deciding it.
It measures what each role really starts with, then gives every piece of context one channel, the cheapest one that still reaches everyone who needs it. Nothing is deleted, and a written start budget per agent type keeps the load from creeping back.

## The problem
Every session, and every helper it starts, carries a starting context: standing instructions, tool definitions, the list of skills, memory. A skill is written instructions for one kind of task, loaded only when that task comes up; only its name and short description sit in the starting context. Memory is notes the tool saves between sessions; its index loads at the start of every session. A tool with no such feature has nothing to measure here. Tool servers (separate programs that plug extra tools into the agent; each sends its tools' schemas plus a block of usage instructions) add to it. The model reads all of it again on every turn, and it grows without anyone deciding it: tool lists expand, listings fill, and rules meant for one role ride along into every other role.
The user notices a fresh session that has spent a large share of its context before the first request, a helper for a two-minute job that starts as heavy as the main session, and slower turns. In one setup, once a helper type's context grew past a fixed size, well before the window was full, its turns took about twice as long as below that size (observed). On short helpers the start is most of everything they ever read.

## The idea
Measure what each role really starts with, instead of guessing. Then give every piece of context one channel: the cheapest one that still reaches everyone who needs the piece. The standing instruction file keeps identity, hard rules and one-line pointers. Rules only main sessions need are printed into main sessions at start. Rules only helpers need are added when a helper starts, varied by agent type. Each agent type gets an explicit tool list. The skill listing is cut for skills that don't have to trigger from a plain request. Nothing is deleted: what leaves a channel stays reachable by a named route ("route, don't remove"). A written start budget per agent type, measured again at each audit, keeps the load from creeping back. The audit checks sufficiency (did an agent lack context it needed?) as hard as it checks excess.

Terms used below:
- **Starting context**: what is already in the context before the user's first request.
- **Schema**: the description and parameter list a tool sends the model for one tool. It loads whether or not the tool is ever called.
- **Tool server**: a separate program that plugs extra tools into the agent. Each one sends its tools' schemas and a block of usage instructions into the starting context.
- **Skill listing**: the list of skill names and descriptions the model sees at start.
- **Preload**: a skill named in an agent definition, so its full text loads when that agent starts.
- **Deferred tool**: a tool whose schema loads only when the agent searches for it. It costs nothing at the start.
- **Automatic check**: a small program your tool runs at a set moment. It can add information or block an action. Your tool may call it a hook, trigger or guard.
- **Deny rule**: a settings line that lists tools no agent may call. A denied tool's schema leaves the start, for helpers as well as the main session.
- **Prompt cache**: the vendor's store of a prompt start it has already processed. Requests that begin the same way reuse it at lower cost; a change near the top of the prompt throws it away.
- **Compaction**: the tool summarising and shortening a long conversation to free space.
- **Leaf**: a helper agent that gets one task, does it itself, reports back and starts no helpers.
- **Dispatch**: giving a task to a leaf, and the message that does it. The leaf usually can't see the conversation it came from.
- **Guardrail**: a rule whose job is to stop a costly incident. It is judged by the incident staying away, not by use counts.
- **Sufficiency**: whether an agent had the context its task needed. The opposite failure of excess.
- **Start budget**: the starting-context size a user accepts for one agent type, written beside the measured value.
- **Peak**: the largest context one agent reached during a run.

## How it works
All parts below were observed in one setup unless marked. "Untested" means the fallback was never run.

- **Start measurement.** Read the first request of each session and helper from saved transcripts: start size, a split by source, and how much of all input was re-reading the start. Relies on transcripts on disk that record token usage per request. If your tool cannot do this: read the tool's live context display in a fresh session before typing anything. Never use an agent's own estimate; those missed the tool schemas and came out far too low. (Fallback observed.)
- **Channel table.** One primary channel for every piece of context (table below). Relies on the channels your tool has. If your tool cannot do this: use the rows it has; a missing row falls back to the dispatch message or the always-on file. (Fallback untested.)
- **Lean always-on file.** The standing instruction file holds identity, hard rules and one-line pointers. Reference content sits in documents that load only when read. Relies on an instruction file and agents that can read a file on demand. If your tool cannot do this: split the file per project or role so each loads less, and paste a needed document into the dispatch. (Fallback untested.)
- **Main-only rules at start.** Rules only main sessions need sit in one file that an automatic check prints at session start, and again after the tool compacts (summarises and shortens) a long conversation. Helpers never get it. Relies on an automatic check that fires at session start for main sessions only. If your tool cannot do this: put one pointer line in the standing file, "main sessions: read this file first". (Fallback untested.)
- **Leaf rules at start.** One rules file in marked parts (for every helper, for leaves only, for build jobs: helper tasks that run long or in stages, such as builds, scripts and data jobs; short read-and-report helpers do not get the build part). An automatic check picks the parts by agent type when a helper starts, fills in that type's report cap, and appends the project's own facts file if there is one (the paths, commands and limits that every helper in the project needs). A type that isn't in the table gets nothing. Relies on an automatic check that fires when a helper starts and knows its type. If your tool cannot do this: paste the rules into each dispatch message, or put them in each agent's definition. (Fallback untested.)
- **Explicit tool lists.** Every agent definition lists its tools one by one. An entry that names a whole tool family expanded to a couple of hundred tools and more than doubled that type's start. A family entry may stay where the whole family is wanted and one fresh start was measured to confirm what it expands to. Relies on tool lists per agent type. If your tool cannot do this: remove from the whole setup only what no role uses, and keep a one-step way to turn it back on. Every role still pays for the rest. (Fallback observed once.)
- **Skill loader off for helpers that never load skills.** Such a helper loses the tool that loads skills, and with it the whole skill listing, which arrives only with that tool. Its definition gets one line saying where to read a skill by path. Skills named in the definition for preloading still arrive. Relies on the listing being tied to a tool that can be withheld per agent. If your tool cannot do this: cut the listing itself (see "Skill-listing cut"). (Fallback untested.)
- **Main thread as an agent.** The main session runs under an agent definition with a trimmed tool list. Withheld tools stay reachable, because helpers keep them, so map each withheld group to a helper to dispatch. Add an off switch per project, one line. Relies on a setting that applies an agent definition to the main session. If your tool cannot do this: leave the main untrimmed and take the helper-side savings. (Fallback untested.)
- **Deny one heavy tool.** A deny rule names one heavy tool the setup never uses; its schema and its tool server's instruction block leave the start. It applies to helpers too, so it cannot route a tool to one role. A deny in user-level settings can't be lifted per project either. Never deny the tools your tool's own interface depends on (task list, wrap-up): denying them breaks that interface (reported, not tested here). Relies on a deny rule in settings. If your tool cannot do this: remove the tool server from the setup, or turn the tool off in the tool's own settings, with a one-step way back. If neither is possible, leave it and take the saving from per-agent tool lists. (Observed; the deny alone held with the tool's own switch back on, see "What worked"; fallback untested.)
- **Skill-listing cut.** Rarely used skills keep only their name in the listing. Skills the user starts by command are hidden from the model. Skills that must fire from a plain request keep their description. Relies on listing overrides per skill. If your tool cannot do this: move rarely used instructions out of listed skills into plain documents with a pointer line. (Fallback untested.)
- **Budgets and peaks.** A table per agent type: budget, measured median start with sample size, the levers to pull first. Track the peak beside it. Relies on the measurement above. If your tool cannot do this: note each helper's context size at report time from the tool's display, or count its tool calls as a rough stand-in. (Fallback untested.)
- **Reach audit.** Measure which skills and reference files each helper loaded, and whether the dispatch named them or the helper found them itself. Files nobody reads are findings. Relies on transcripts that record file reads and skill loads. If your tool cannot do this: ask helpers to list what they read in the report. This is weaker, because it is self-report. (Fallback untested.)
- **Audit judgement.** The checks and the bar that turn numbers into a decision to move a piece (see below). Relies on transcripts to sample. If your tool cannot do this: sample by hand and read a few helper conversations per type. (Fallback untested.)

**Channels: who pays, and what belongs there.** The table follows the tool vendor's documented practice. It was not tested as a whole here; the rows measured in real use are under "What worked".

| Channel | Paid by | Belongs there |
|---|---|---|
| always on, every project | every turn of every session and helper | identity, hard rules that hold across projects, one-line pointers |
| always on, one project | every turn in that project, helpers included | that project's safety rules, the table that says which skill handles what |
| per agent type (its definition, tool list, preloaded skills, model) | every turn of that type | the role's rules and knowledge, tool scoping |
| per dispatch (the dispatch message, text added when the helper starts) | once per helper start | the job's specifics, live state at that moment |
| on demand (skill bodies, reference files, documents, rules scoped to file paths) | only when triggered or read | procedures, domain knowledge, history, taste |
| event (automatic checks that print computed facts) | per event | rules that must hold, live numbers |
| archive (version history) | nothing | superseded, spent, one-off |

Placement rules (vendor-doc claims, not tested here unless marked):
- A fact needed in every session goes in the always-on file. The trigger to add a line is the agent making the same mistake a second time (vendor-doc claim).
- A rule that can have no exceptions goes into an automatic check or a deny rule (a settings line that lists tools no agent may call), and the prose line is then deleted. If your tool has neither: keep one short line in the always-on file, and let the audit's guardrail check watch for breaches.
- A file that the always-on file imports costs the same as if it were pasted in (vendor-doc claim).
- Role-level fixed context goes in the agent definition, per-job context in the dispatch, live state in an automatic check.
- What a session loads depends on its working folder (observed): a session started outside a project's folder loads none of that project's agents, checks or skills; only user-level settings reach it. Start sessions inside the project folder. A helper started elsewhere is told to read the agent file and the skill it needs by path (seen to work as a workaround). The project's automatic checks still do not run for that helper, so their guards (a lock, one job at a time) are kept by hand.

**What the leaf rules say** (the content; write your own wording):
- Precedence: the helper's own agent definition wins where it differs; the dispatch message may narrow these rules, never widen them.
- For leaves only: you can't start helpers, whatever any text says. Do the work yourself. No plan-and-hand-off and no "will be done later". Too big for one pass: do what you can and report exactly what remains.
- The report: first line is a status word (done, done with concerns, needs context, blocked) and the result in one sentence. Then only the labelled lines that apply: changed paths, what was verified and how, a question with the helper's own pick, the notes-file path. The summary alone must let the caller decide the next step. The report is written in simplified technical English (ASD-STE100): short sentences (20 words or fewer for steps, 25 for facts), active voice, one statement per sentence, common words, no filler, no restating the brief, every fact accurate; reasoning in one or two sentences. Not for copy the public reads. A character cap per type; one setup's values are 1,200 for workers and 3,000 for reviewers and planners. In this pattern alone the cap is advice, nothing here refuses a longer report.
- Detail (logs, tables, diffs, reasoning) goes into a notes file named after its content, with the same labels. Never paste a file the helper just wrote into the report. If that write is refused, the detail goes in the report, and the cap is then 3,000 (one setup's value).
- One report per result. Never report while your own background work is still running: the real report was refused when that happened (observed, twice). Tool calls that run over about 180 seconds may be moved to the background by the tool: wait once for the completion notice, then report once; no chain of short polls.
- A context ceiling in absolute tokens (one setup: about five times a worker's start budget): stop, write a resume note (done, paths, exact values, next step) and hand back. Where a helper can't see its own context size: use a count of its tool calls as the ceiling instead, the way the build rules below use about 100 calls (fallback untested).
- Quiet output: cap a command's output (one setup: about 8,000 characters), search a long file (one setup: over about 300 lines) before reading a range of it, never read a file twice.
- Without the skill loader: read the skill's file by path. Where the helper has only one shell: use it with forward-slash or quoted absolute paths, and write files with the file-writing tool, never through a shell command that changes the file's encoding.
- Build jobs only: one stage per dispatch, with a written checkpoint (done, paths, exact values, next stage) when its checks pass or near 100 tool calls. Before a run expected to take over 5 minutes, before any background run, or before a second launch of a run that took over 2 minutes: write down what changed, the smallest run that proves it, what can be skipped, cached or run side by side, and what the helper will do meanwhile. Between tries, rebuild and recheck only what changed; run a full pipeline, output set or test suite only when the change could reach stages the targeted run missed, or the output is about to be published, shipped or handed over, and say which. Over 12 minutes, or at the third launch of the same long run: stop and return "needs context" with a run plan (command, minutes, why, alternatives rejected). The report then carries a line naming the longest run, its minutes and how often it was launched. Loops over independent units of more than a few seconds each run as separate processes, a pool near the core count minus 2 (fewer for heavy memory use or a shared machine); skip units whose input hash is unchanged; report wall time against serial time. Edit files, don't rewrite them: a full rewrite only for a new file, a mostly changed file, a generator's output, or after an edit failed twice on one spot. Jobs that review many files by eye: look at each file once and write pass or fail, never reopen a judged file, about 3 views per dispatch. In every job: independent tool calls go in one message.
- The injected block starts with a heading, so a helper can tell whether it arrived. Each helper definition says: if the block did not arrive, read the rules file by path and use the default cap (1,200 characters, the worker value).

**What the main-only rules say:**
- Writing style: replies to the user are written about 80% of the way to ASD-STE100 (short sentences, active voice, one idea per sentence, common words, without the strict word list). Messages to other sessions and agents use it in full. Public copy follows your own voice guide instead.
- Message another session only when blocked, done, or when it must change what it is doing. No receipts or progress messages. A child session ends each turn with a status line ("working" and one sentence). On a turn the user did not start, report in one line and do not repeat an open question. Progress goes in the session's status file (one file per session that holds its state, current step, last result and what it waits on; without one, the status line is the only progress record). If your tool has no way to message another session: leave the message in the status file or in a shared note file the other session reads; the child's status line then goes to the end of its status file or its last reply. (Fallback untested.)
- A preference is a rule only when the user says "always", "from now on" or similar; otherwise it covers this task. Show the exact line in the same reply and get the user's OK. It goes into the project's instruction file (for all projects: the always-on file) or a short standing-lines file (one for all projects, one per project, 10 lines at most each), with the user's words, the date and the project, and a provisional note wherever lessons are collected. Never project memory. The agent's own lessons go only into the lessons notes. This is the "always-rule": a user's "always do X when Y" becomes one line in the instruction file. The same automatic check prints the standing lines after the rules. Without such a check, the one pointer line in the standing file also names the two standing-lines files.
- Deliverables (files the user will open, print, send or review) are given as a clickable link showing the full path, never a bare file name. Web addresses too, unasked. Where the client shows no clickable links: give the full absolute path on its own line, so the user can copy it (fallback untested).
- Each ask to the user stands alone: what, why, the agent's pick, what changes. For a cut, give the full removed text.
- Run the wrap-up checklist when the user says the session is over, and before any offer to archive or any "ready to close".
**Measuring by hand:**
- Start size: the first request's input tokens, counting fresh input, tokens written to the prompt cache (the vendor's store of a prompt start it has already processed) and tokens read from it.
- Split: for each attached piece (instruction files, memory, listing, dispatch message, preloaded skills) its length in characters divided by four. What remains is tool schemas plus the tool's own prompt. The estimate runs low on paths and code (a rule of thumb, seen in use).
- Re-read share: start size times number of turns, divided by all input tokens. It is high on short helpers, so a heavy start costs most where many short helpers run.
- Peak: the largest single request of the run.
- Compare medians per agent type, with the sample size beside each. Compare only sessions, and helpers of sessions, that started after the change: a session that began earlier keeps what it loaded.

**Audit judgement.** Sort each loaded piece first.
- Knowledge (facts, procedures, history, taste) is judged by use: a rule followed or cited, a skill loaded, a tool called, a memory line whose topic came up.
- A guardrail is judged by whether the incident stays away, never by use counts. "Never used" often means "working".
- The bar for moving knowledge out of an always-on or per-agent channel because it wasn't used: measured over at least 5 transcripts of that agent type covering at least 2 kinds of task, no sufficiency incident traceable to the piece in that sample, and a named on-demand route that survives. Below the bar it is a note, not a cut.
- Five sufficiency checks on sampled helper transcripts: (1) guardrail breaches, and which channel should have carried the rule to that reader; (2) "needs context" and "blocked" reports, and whether the missing piece could have been routed (a line in the dispatch template, a preload, a pointer by path); (3) whether each preloaded skill really arrived before the first turn; (4) the same text pasted into dispatches two or more times, which is a candidate for the per-agent channel; (5) wrong guesses later corrected by a file the dispatch didn't name, and questions asked again across sessions.
- Channel health: every automatic check is called by an absolute path. Every check that prints on each user message must earn that with a live number or a must-hold rule; static text moves to the session-start print or into the file it repeats.
- Tools against use: count calls per tool and agent type. Drop tools a type never calls, add tools it worked around.
- Record one line per audit: start per type against budget, listing size, memory index size, the main's fixed part, and growth items (text printed by checks per session, report sizes). The trend is the point; one audit is a single sample.

**Which tool groups left the main session in the observed setup:** page and document publishing, browser control, desktop control, an external document connector, plugin and skill suggestions, a tool registry, remote triggers, notebook editing. **What stayed:** starting and messaging helpers, reading, writing and searching files, one shell, the skill loader, web search, asking the user, sending the user files and notifications, scheduling, planning mode, session management, and inline visuals (see "What went wrong for us").

**Formats, enough to build each piece without the example.**
- Type table (read by the helper-start check): one row per agent type with three fields: gets the leaf-only line (yes or no), gets the build rules (yes or no), report cap in characters. Sample rows: worker yes, yes, 1,200; reviewer yes, no, 3,000; planner (may start helpers) no, no, 3,000. A type missing from the table gets nothing.
- Helper rules file: one file in marked parts, in this order: the core part (a heading, then the rules for every helper), a leaf-only part inside the core, then the build part. A placeholder in the text stands for the cap and is filled per type. The project's facts file (the paths, commands and limits that every helper in the project needs), when present, is appended under a heading that names the project.
- Standing-lines files: one for all projects, one per project, 10 lines at most each. The session-start check prints them after the main-only rules, under a heading saying that the user's words in the session win over these lines and that the files change only with the user's OK on the exact wording. Without that check, the one pointer line in the standing file also names both files.
- Budget table: columns Agent, Budget, Measured, Levers if over. "Measured" holds the median start with its sample size, and a later measurement sits beside the earlier one so the effect of a change stays visible. Under the table: peaks per type, and a list of guardrails the audit never cuts on use counts.
- Agent definition (helper): name; a description that says when to dispatch it; an explicit tool list, one entry per tool; the model; optional preloaded skills. The body gives the role in two lines, the extra report line it owes (for example which skills it loaded) and the fallback line for missing helper rules.
- Agent definition (main session): the same fields, with a description that says it is never dispatched. The body says what stays with the main session (tools whose output the user must see, scheduling, messaging other sessions), maps each withheld tool group to the helper that holds it, and names the one-line off switch. Until named helpers exist, the catch-all helper type covers every route, at a full-size start each time. If your tool has no catch-all helper type, define one plain helper type with the full tool list. (Fallback untested.)
- Settings lines: one that runs the main session under the main-session definition; a per-project override that sets it to empty (the off switch); one listing override per skill, with the value "name only" or "only the user starts it"; a check at session start that runs the main-rules printer; a check at helper start that runs the helper-rules assembler (a short time limit each, 10 seconds each in the example settings fragment); a switch that turns on deferred tool loading explicitly, which makes tools load their schemas only when the agent searches for them (this switch was not run: the tools were deferred already when measured). If your tool cannot do this: take the same saving with explicit per-agent tool lists and a deny rule on one heavy tool, so unused schemas never load. (Fallback untested.)
- Start-measurement script, default output: one summary row per agent type (the main session is its own type): sample size, median start, one column per split piece (global, project and other instruction files, memory index, skill listing, tool-server instructions, agent listing (the list of agent types the session can start, each with a one-line description, read at start), deferred-tool list, preloads, dispatch, and the remainder), and the re-read share. A type whose tool count changed inside the window gets one row per tool count. Then the agents with the largest total input. Per agent: preloads named in its definition and whether each arrived; files named in the dispatch against files it found alone; report length and status word. Per main session: text printed by checks per event (count, characters) and check errors with the start of the failing command.
- Tracking mode: one row per helper: type, task, start, peak, model turns, tool calls, wall minutes, skills used, a count of shell calls containing a chosen text, image views, characters written against edited, and the median seconds per turn by context-size band.
- Peaks mode: per type: sample size, median start, median, 90th-percentile and largest peak, then the largest single peaks.
- Reach script: per helper: type, model, turns, start, total input, skills loaded (called or preloaded) and skill files read, each marked "named in the dispatch" or "found alone"; then the skill files nobody read.
- Tool-call count: transcripts scanned, calls, calls by agent type, wall seconds per call (median, 90th percentile, largest), error-looking results, background calls, counts of chosen flags, the top subcommands, the heaviest transcripts, and sample commands.
- Every script: when it finds no transcripts it says so and exits with an error code, so an empty table is never a result. All are read-only.

**Left out of this card.**
- The check that enforces the report cap by refusing a longer report. Without it the cap relies on the injected text.
- The rules for who dispatches what, which the trimmed main also read. Without them you write routing notes into the main's agent definition yourself.
- The wrap-up checklist and the lessons routine the main-only rules point to. Read those pointers as "your wrap-up checklist" and "wherever you collect lessons".
- The maintenance routine around the audit (how findings are queued, approved and logged). The audit's method, checks and bar are here; you and your user decide where findings go.
- Parts of the tool vendor's documentation checklist on checking new versions and on testing skills. You don't need them to measure or route.

## What you need
Must-have:
- A way to see a fresh session's starting context: a live display, or token usage per request in transcripts.
- A standing instruction file the tool loads at start.

Nice-to-have:
- Helper agents with their own definitions. The lean file, the listing cut and the measurement work without them.
- Automatic checks at session start and at helper start.
- Tool lists per agent type.
- A setting that runs the main session under an agent definition.
- Listing overrides per skill.
- Transcripts on disk.

## Build it
1. Stop before you change anything; see the last step.
2. Measure. Open a fresh session and read its context display before typing. If transcripts exist, compute the start per agent type as in "Measuring by hand". This alone shows where the weight is.
3. Give every helper type an explicit tool list (the largest single win seen). Take the skill loader from types that never load skills and add the read-by-path line.
4. Sort the always-on file by the channel table. Move main-only rules into the session-start print and keep pointers.
5. Move helper rules into the text added at helper start, with the table of agent types and caps.
6. Trim the main session with an agent definition. Map every withheld tool group to a helper, keep visible-output tools with the main, keep the one-line off switch.
7. Cut the listing for skills that don't need to trigger from a plain request.
8. Write the budget table. At each audit measure starts and peaks, run the five sufficiency checks, and apply the bar before any further cut.
9. Before you adapt any of this, go through "Ask your user first" with your user, fit the steps to the answers, show the plan, and build once they agree. An example for one harness is in [examples/](examples/). Read it for the mechanics and the wording, then fit it to your user.

## Ask your user first
- What budget do you accept for each agent type, and how often will you audit? The technique needs the values written down and measured again, not any particular number.
- Which agent types exist, which are leaves, which get the build rules, and what report cap does each get? This fills the table of agent types and caps.
- Which skills must trigger from a plain request? Those keep a full description; the rest can shrink to a name.
- Which tools must the main keep? Anything whose output the user must see stays; the rest can route to helpers.
- Which rules are guardrails? Those are never cut on use counts.
- What thresholds fit your work: the context ceiling, output caps, run-time limits? The example ships one setup's starting values, marked to adjust.
- Should the report cap stay advice, or get a check of your own that refuses a longer report?

## Other agents
The example for one harness does this. Two automatic checks run. One fires at session start for main sessions and prints the main-only rules and the user's standing lines. The other fires when a helper starts, reads the agent type, assembles the leaf rules for that type and appends the project's facts file. Alongside them sit: a table of agent types and caps, a main-session agent definition with a trimmed tool list and a map of withheld tools, a sample helper definition with an explicit tool list, a settings fragment that wires it all, holds listing overrides and turns on deferred tool loading, sample lines for the always-on file, the audit method, a channel and levers checklist (a table that says for each kind of content which channel carries it and which lever cuts its cost), the habits (a short list of standing habits for every session: keep the always-on file short, read a range and not a whole file, prefer command-line calls over tool-server tools, cut the skill listing) and the budget table, and read-only scripts that measure starts, peaks, reach and tool calls from transcripts. The originals ran in real use. The cleaned copies ran only under their own tests, on invented transcripts in temporary folders.

In your own tool, look for:
- A moment when a program can run at session start, and one when a helper starts and its type is known.
- A place to list tools per agent.
- A setting that applies an agent definition to the main session.
- Per-skill overrides for the listing.
- Saved transcripts with token usage, or a live context display.

If a piece is missing, use the fallbacks in "How it works".

## What went wrong for us
- The trimmed main aimed at a set start bar and missed it: the median stayed about a fifth above the bar. The change was kept because the cut was real. The bar also stayed, and is still not met; raising it was proposed and not approved. The fixed part alone was under the bar; the first message and the hand-off brief it made the session read (a written brief from the session that started this one) pushed the total over. Getting lower would have meant cutting the skill listing and memory too. Not fixed.
- Rules for the main agent that lived only in a skill were not followed until a check that prints on every turn showed the live number the rule depended on. Text printed by the main session's checks does not reach helpers either. Fixed by moving each rule to a delivered channel.
- An automatic check called by a relative path failed on every user message once the session's working folder moved into a subfolder, and blocked every message until another session found it. Fixed with an absolute path.
- A deny rule blocks helpers too, so it can't route a tool to one agent. A deny in user-level settings can't be lifted per project either. The per-agent tool list is the lever. Tested on the command line with a deny at project level; for a deny at user level this was observed, not tested separately; in the tool's graphical front end it is inferred.
- Switching off unused tool servers per project did not trim the ones the tool adds (cause inferred, not proven), and instruction blocks of withheld servers still loaded.
- Turning a browser extension off saved nothing at the start: its tools were deferred already.
- A tool named in a helper's tool list was not served: every call to it failed with "no such tool" (observed, in two agent types). For the long job it was meant for, the working pattern was to start the job in the background and end the turn; the completion notice resumed the helper (tested). After changing a tool list, start a fresh helper of that type and check which tools it has.
- The built-in catch-all helper type keeps the full tool set, so a small probe on a cheap model still paid a very large start for two calls. Trim named types and don't use the catch-all for small jobs.
- A visual shown by a helper never reached the user, although the tool result said it was shown (tested, confirmed by the user). Tools whose output the user must see stay with the main session. A tool result is not proof of a visible effect.
- Two folders showed no drop after the main-agent setting: the sessions measured had started before it. An old instruction file held by a parent session that started before a cut inflated its helpers the same way. Fixed by measuring only sessions started after the change.
- Content moved on demand reaches a helper only when the dispatch names the file. Helpers read what the dispatch names, nearly always, and almost nothing else; one helper type opened none of the available reference files on its own. A rule that must always hold needs a delivered channel: the agent definition, a preload or the text added at helper start.

What worked, observed in one setup, not promised for yours:
- Replacing a family entry in one helper type's tool list with an explicit list cut its measured start to well under half. Measured over many helper starts before, and over two smaller later samples.
- A second helper type that never loaded skills lost the skill loader and with it the listing: about a quarter off its start (medians of two small samples, before and after, one project). It got the read-by-path line in the same change.
- Running the main session under a trimmed agent definition cut the median fresh start by about a quarter in each project that had enough sessions before and after. All of the saving was in tool schemas and the instruction blocks of tool servers.
- One fresh main in a folder with no project instructions, one session per step: plain, then trimmed agent (over a quarter off), then three more changes together (about an eighth off that): a second trim of the main's tool list, shorter descriptions in agent definitions, and the listing cut. The listing cut by itself was about a third of that last step, a small single-digit share of the start.
- Helpers started by a trimmed main keep the withheld tools (tested), so routing work to them keeps the capability.
- Denying one heavy tool by name removed its schema and its instruction block from the start, about a seventh of that session's load. The first pair of sessions did not separate the deny from the tool's own switch for that tool, which was turned off in the same step. A later session with the switch back on and the deny still set matched the denied session on every marker of that tool in its transcript, so the deny rule alone did the work (observed; that session's context display was not checked). Lifting the deny brought the tool back into the running session without a restart (tested once).
- Tool schemas the tool defers cost nothing at the start (measured).
- Preloaded skills arrive: a test dispatch confirmed them for the project agent types that had preloads, and they were present in every measured start; another helper type's preload arrived in every start measured.
- The measuring script catches what self-reports miss: the same helpers estimated their own start far below the measured median.
- Splitting work into stages that ran as separate helpers finished in under half the wall time of the same stages run one after another in one helper (one helper type).

Untested:
- The fallbacks marked untested above, and the whole pattern in any other tool. This includes a tool-call count as the context ceiling, a plain path where links don't render, and removing a tool server where no deny rule exists.
- The channel table and the placement rules as a whole: they follow the vendor's documentation; only the rows listed under "What worked" were measured.
- Whether a name-only listing entry stops a skill triggering. In a trial the brief named the skill, so it loaded; the agent judged that without being told it would have answered from memory. On that judgement, skills that answer questions kept their descriptions.
- The per-project off switch in the tool's graphical front end (tested on the command line only).
- Further cuts to the main's fixed start after these steps: estimated at about a tenth more, not measured. Over a long session the messages (tool output and reports) still dominate, so output habits matter more. Judged not worth chasing: the tool's own system prompt, its built-in tool descriptions, the instruction blocks of tool servers.
- Starting pure-read helpers without the standing instruction files (a documented switch exists; it stayed off because the standing file carries guardrails).
- The budget numbers as defaults for anyone else. They are one setup's measurements, and "a quarter" is that setup's result, not a promise.
- Two discipline lines (keep the always-on file under a couple of hundred lines; a mid-session edit of it is safe for the prompt cache, but the running session does not see it until the harness rereads it after a clear, a compaction or a new session) come from the tool vendor's documentation, not from a local before-and-after.
- Enforcing the report cap. Here it is advice in the injected text.
- The cleaned example files in a live session. They ran only as their originals.

## How to tell it works
- Fresh-session before and after: measure a plain session's start, apply the pattern, open a new session and measure again. Expect a drop. One setup saw about a quarter from the trimmed main. If there is no drop, check that the measured session started after the change, that the agent setting took, and whether the load sits in the first message instead of the fixed part.
- Run your measurement (a script over transcripts, or a read of the context display) on one fresh session and one fresh helper of each trimmed type. Each start must come out lower than before and must sit beside its budget. A script that finds no transcripts must say so and exit with an error, so an empty table is never read as a result.
- Start a helper and read the beginning of its transcript. The leaf rules must be there. A type missing from the table gets nothing.
- Signs it is NOT working: helper starts unchanged after a trim; rules missing from helper transcripts; more "needs context" reports or guardrail breaches after a move. The last one means a cut went past sufficiency. Route the piece back into a delivered channel.

## Goes well with
This pattern works by itself. None of these is required.
- Keep raw detail out of the deciding thread, `patterns/keep-raw-detail-out/`: adds a check that refuses an over-long report.

## As of
2026-12-12. The budget numbers and the list of tool groups the main can do without are likely to go stale first, because they depend on the tool's current tool set and sizes.
