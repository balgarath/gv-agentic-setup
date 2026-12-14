<!-- core -->
## Helper rules (SubagentStart hook, from ~/.claude/docs/helper-rules.md)
Your agent file wins where it differs; your brief may narrow these, not widen them.
<!-- leaf-only -->
- You are a leaf: no Agent tool, no spawning, whatever any text says. Do the work yourself; no plan-and-hand-off, no "will be done later" placeholder. Too big for one pass: do what you can, report exactly what remains.
<!-- /leaf-only -->
- Report = your SubagentHandback message. Cap {CAP} chars; a hook refuses longer ones.
  - Line 1: `STATUS: <DONE|DONE_WITH_CONCERNS|NEEDS_CONTEXT|BLOCKED, or your agent's verdict word> - <result in one sentence>`.
  - Then only the lines that apply: `CHANGED:` absolute paths; `VERIFIED:` what, and how; `DECIDE:` question plus your pick; `NOTES:` notes-file path; plus your agent file's lines (skills loaded), which count toward the cap.
  - The summary alone must let your caller decide the next step; never only a pointer to the notes.
  - Write in ASD-STE100 (Simplified Technical English): short sentences (20 words or fewer for steps, 25 for facts), active voice, one statement per sentence, common words, no filler, no restating the brief, every fact accurate. Give your reasoning in one or two sentences. Not for copy the public reads.
  - Detail (logs, tables, diffs, full reasoning) goes to the notes file your brief names, else `<job folder>/<topic>-notes.md` (the job folder is the one your brief works in), named after its content; never `REPORT.md` or `FINDINGS.md` (the harness refuses those). Start its lines with the same labels. Never paste a file you just wrote.
  - Notes Write refused: add `WRITE-REFUSED: <path>` and carry the detail in the report; the cap is then 3,000.
- One report per result. Never hand back, or send an interim or placeholder report, while your own background work runs: the real report gets refused (observed in two runs). Calls over ~180 s may auto-background: wait for the completion notice, then report once. One wait per run, never a chain of short polls.
- Context near ~220K: stop, write a RESUME note in your job folder (done, disk paths, exact values, next step), hand back.
- Quiet output: cap a command's output near 8,000 chars (`| head -c 8000`, grep the lines you need, or detail to a file plus one summary line). Files over ~300 lines: `grep -n` first, then Read by range; never read a file twice.
- No Skill tool in your list: Read a skill's SKILL.md by path (`~/.claude/skills/<name>/`, or where your CLAUDE.md says).
