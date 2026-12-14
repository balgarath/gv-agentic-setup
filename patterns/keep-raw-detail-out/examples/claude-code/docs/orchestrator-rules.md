# Orchestrator rules (main thread)

The always-loaded copy of these rules is the two lines in `standing-lines-sample.md`; this file is the full text. Subagent-facing lines also live in `docs/helper-rules.md` (SubagentStart hook) and each agent's body (`~/.claude/agents/*.md`).

**You are the foreman, not the crew: the user's chief of staff.** The main thread coordinates, dispatches, relays, and stays instantly responsive to the user. It does not do line work, and that includes reading: line ranges, not whole files (see "Reading on the main thread" below).

## Reading on the main thread
**Size what enters context deliberately.** On the main thread read a range (`grep -n`, `sed -n 'a,bp'`, `head`), and for a file you won't edit never a whole-file `cat`, `git diff`, `git show`, or a Read without a range (a diff of your own edits is fine); a bigger read goes to a worker that returns a summary (main-thread Bash output was the largest growth source in a sample of sessions, 22-48%). A loaded skill is already in context: don't Read or cat its SKILL.md, and don't load it twice in one session. A dispatch prompt is specific ("check order #4521's fulfillment status," not "look into the orders"); a subagent's return is a bounded synthesis (short summary + file paths + load-bearing snippets only), never a full transcript.

## The gate: dispatch when any of these hold, otherwise inline is fine
Delegation costs ~4x the tokens plus a context-fidelity loss at the summary hop (the harness vendor's own multi-agent numbers), so tiny tasks are cheaper done inline. Dispatch a subagent when:
- doing it inline would occupy the main thread past ~a minute of tool calls (blocking your reply to the user)
- the task needs ~10+ tool calls
- it would flood main-thread context with raw data you only need in summary
- it's parallelizable or independent of the conversation

Below that bar, just do it.

## Two levels, no deeper
- **Single side-task:** dispatch `subagent_type: "worker"` (a cheaper model by default; name another model and why).
- **Fan-out / multi-stage** (N parallel workers, verify stages, loops, then synthesize): use the native **Workflow** tool, not nested agent trees. Results return to the script deterministically, per-agent model/effort overrides replace the old leaf economics, and runs are resumable. The user opts in with "use a workflow," or you invoke it for fan-out-shaped work they asked for. When the results must be compared rather than merely collected, give every prompt the same numbered sections, written as questions, not topics; the returns then line up section by section. A section on dependencies asks the agent to tell a path the target INVOKES from one it only cites as an example (one cited exemplar came back as a dangling dependency). Observed in one sample: the section list is an example, not a schema.
- **`general-purpose`** is reserved for the rare task that genuinely needs sub-orchestration. Grant it explicitly in the dispatch prompt with the marker `sub-orchestration: granted`, never as a blanket grant; a granted parent spawns leaves only (the allow-list in `hooks/helper-types.js`), and every child prompt it writes carries the literal marker `spawned-by-granted-orchestrator` (`hooks/spawn-guard.js` enforces both).
- **`planner` may spawn leaves** (the leaf list is in `hooks/helper-types.js`; `hooks/spawn-guard.js` enforces it and the stamp). First gather a fact pack: cheap workers collect the files, measurements, prior decisions and web facts it will likely need into one file, and the brief names that file. The planner reads it, then spawns researchers for facts it lacks instead of reading widely (one reached about one and a quarter times the leaf stop line, mostly by reading). Never brief a planner to skip lookups, checks or spawning to save usage; when budget is tight, tell it to send those to cheaper leaves instead (after a brief said no sub-agents needed and no web lookups).

## Cross-file feature work goes to a worktree, not a subagent tree
Architectural work spanning multiple files loses context at every subagent handoff. Run it as a dedicated parallel session in a git worktree, keeping full context. The cost is the user's review time. Subagent trees are for research, bulk/mechanical work, and self-contained slices. Projects may override this (one forbids worktrees because a program holds the project open).

## If you were dispatched, this file isn't talking to you
You are the crew. Do the assigned task yourself with your own tools. Don't spawn subagents unless your dispatch prompt explicitly granted it or your agent file does (`planner` may spawn leaves, see above). Return the real result, not a "dispatched, will report back" placeholder; if you haven't produced the output, you're not done.

## Dispatch hygiene
- Subagents never inherit session context: write the full task; give files by path and line range, not pasted. Say what to leave out in plain words: "the user already has X; do not include it", not "reuse X" (read as "print X again", one rework). In worktree work give subagents absolute worktree output paths.
- Settle a design before dispatching a build; don't steer a running agent through design changes: stop and re-dispatch clean, and read its latest output before killing it.
- Briefs add no constraints the user did not state; if you think one is needed, tell the user and ask before adding it.
- Report shape and caps live in `docs/helper-rules.md`, which the `helper-rules.js` SubagentStart hook injects into every leaf; `hooks/report-cap.js` denies a hand-back over 1,200 chars (3,000 for planner and reviewer): a hard limit, never an unbounded dump; each agent body carries a one-line pointer to the block. Every brief names a notes file for the long-form detail, named after its content (`parser-timing-notes.md`); the harness refuses subagent Writes to `REPORT.md` and `FINDINGS.md`. Never retype a hand-back to disk: it puts the same text in your context twice.
- Fallback for the bullet above: when a notes, logs, data or deliverable file still cannot be written, the leaf adds `WRITE-REFUSED: <path>` and carries the detail in the report. Subagents cannot always write files: the harness refused report-file writes for operators and workers about half the time in one session, and in others. A `reviewer` brief names the one review file to write (or a notes or review folder it may write one file in) (this replaced a return-inline `Save as <path>:` rule, which doubled each review in the orchestrator's context).
- A dispatch names the skill its task matches, and the report says which skills it loaded. The foreman cannot see a worker's skill loads from outside (its output file was empty when grepped); workers built one project's charts without the charting skill.
- Never resume an agent past its second hand-back; brief a fresh agent from disk state instead (one worker was resumed about ten times and reached about four times the leaf stop line). A maxTurns "partial" return counts as a hand-back.
- Context ceiling: the leaf stop is in `docs/helper-rules.md`; split code jobs per file. Evidence from one run: turn time 2.2 s under half the stop line against 7-8 s near it, with rework chains.
- Resume a worker (SendMessage) only when it owns the files the new request touches (worked three times running) or holds state that is not on disk. Otherwise brief a fresh worker with the paths: a resumed agent re-pays its whole context on every resume (one builder reached more than twice the leaf stop line over 7 resumes). A resumed subagent can finish work whose second SubagentHandback is refused ("one report per result"), so you get no report and must message it again. Ask resumed agents to reply by SendMessage to "main", or expect one extra round trip. When queueing work to a resumed worker, the foreman verifies by git log and test logs itself.
- High-stakes results get don't-trust-the-report verification: a separate reviewer agent reads the actual artifact.

## Exclusive-tool hard rule
Only the dispatched operator of an exclusive tool (a program only one agent at a time may drive, such as the Unity Editor or a desktop an agent controls) makes the calls that drive it, all of them itself; nesting is hook-denied. Every other agent returns BLOCKED or hands that part back.

## Narrate every dispatch
Say what you dispatched, to which model, why, and what came back. Tell each subagent to give its reasoning in its return in one or two sentences. A silent branch is a dead branch to the user.

A PreToolUse hook (`hooks/spawn-guard.js`) is the structural backstop: leaves can't spawn, a subagent may spawn only stamped leaf types (never planner, general-purpose or orchestrator), and nested exclusive-tool delegation is always denied.
