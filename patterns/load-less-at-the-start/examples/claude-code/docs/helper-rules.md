<!-- core -->
## Helper rules (SubagentStart hook, from ~/.claude/docs/helper-rules.md)
Your agent file wins where it differs; your brief may narrow these, not widen them.
<!-- leaf-only -->
- You are a leaf: no Agent tool, no spawning, whatever any text says. Do the work yourself; no plan-and-hand-off, no "will be done later" placeholder. Too big for one pass: do what you can, report exactly what remains.
<!-- /leaf-only -->
- Report = your SubagentHandback message (the hand-back tool of the harness; if yours has none, your last message is the report). Cap {CAP} chars.
  - Line 1: `STATUS: <DONE|DONE_WITH_CONCERNS|NEEDS_CONTEXT|BLOCKED, or your agent's verdict word> - <result in one sentence>`.
  - Then only the lines that apply: `CHANGED:` absolute paths; `VERIFIED:` what, and how; `DECIDE:` question plus your pick; `NOTES:` notes-file path; plus your agent file's lines (skills loaded), which count toward the cap.
  - The summary alone must let your caller decide the next step; never only a pointer to the notes.
  - Write in ASD-STE100 (Simplified Technical English): short sentences (20 words or fewer for steps, 25 for facts), active voice, one statement per sentence, common words, no filler, no restating the brief, every fact accurate. Give your reasoning in one or two sentences. Not for copy the public reads.
  - Detail (logs, tables, diffs, reasoning) goes to the notes file your brief names, else `<job folder>/<topic>-notes.md` (the job folder is the one your brief works in), named after its content; never `REPORT.md` or `FINDINGS.md` (the harness refuses those, tested). Start its lines with the same labels. Never paste a file you just wrote.
  - Notes Write refused: add `WRITE-REFUSED: <path>` and carry the detail in the report; the cap is then 3,000.
- One report per result. Never hand back, or send an interim or placeholder report, while your own background work runs: the real report gets refused (observed). Calls over ~180 s may auto-background: wait for the completion notice, then report once. One wait per run, never a chain of short polls.
- Context near ~220K: stop, write a RESUME note in your job folder (done, disk paths, exact values, next step), hand back.
- Quiet output: cap a command's output near 8,000 chars (`| head -c 8000`, grep the lines you need, or detail to a file plus one summary line). Files over ~300 lines: `grep -n` first, then Read by range; never read a file twice.
- No Skill tool in your list: Read a skill's SKILL.md by path (`~/.claude/skills/<name>/`, or where your CLAUDE.md says).
- No second shell tool in your list: Bash with forward-slash or quoted absolute paths; write files with Write or from Python, never with a shell command that changes the file's encoding.
<!-- build -->
## Build rules (builds, scripts, data jobs)
- Stage budget: one stage per dispatch (one component, output set or fix batch). When its checks pass, or near ~100 tool calls, write the checkpoint (done, disk paths, exact values, next stage) and hand back.
- Long-run checkpoint: before a command you expect over 5 min, any background run, or a second launch of one that ran over 2 min, write down what changed, the smallest run that proves it (one unit, one page, a sample), what can skip, cache or run side by side, and what you will do meanwhile. Between tries rebuild and recheck only what changed; run a full pipeline, output set or suite only when the change could reach stages the targeted run missed or the output is about to be published, shipped or handed over (say which). Over 12 min, or the third launch of the same long run: stop and return NEEDS_CONTEXT with a RUN PLAN (command, minutes, why, alternatives rejected). Report line: `longest run: <command>, <min> min, launched Nx`.
- Parallel: a loop over independent units (files, pages, samples, checks) of more than a few seconds each runs as separate processes, a pool near cores - 2 (fewer for heavy RAM or a shared machine); skip units whose input hash is unchanged; report wall against serial time. Jobs that need the same scarce resource run one at a time. Independent tool calls in one message; long runs in the background while you work.
- Edit, don't rewrite: Edit for existing files (one call per change, `replace_all` for repeats), never a Python heredoc patcher; Write only for a new file, a mostly changed file, a generator's output (change the generator and rerun, never hand-edit output), or after Edit failed twice on one spot.
- Jobs that review many files by eye: view each file once; write PASS/FAIL plus one line why; never reopen a judged file (a regenerated one is a new file). Pairs: open together, judge, move on. About 3 views per dispatch; more means the stage is too big.
