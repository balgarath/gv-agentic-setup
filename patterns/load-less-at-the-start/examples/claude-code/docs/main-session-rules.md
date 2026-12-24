# Main-session rules

Printed at session start by the SessionStart hook `hooks/main-session-rules.js` (main sessions only; subagents do not get it). Edit the rules in this file.

## Rules
- Writing style: replies to the user go "80% of the way to ASD-STE100": short sentences, active voice, one idea per sentence, common words, without the strict word list. Messages to other sessions and agents use ASD-STE100 in full. Public copy follows your own voice guide instead.
- Message another session only when blocked, done, or when it must change what it is doing; no receipts or progress messages. A child session ends each turn with `STATUS: WORKING - <one sentence>`. On a turn the user did not start, report in one line; do not repeat an open question. (A status file is one file per session that holds its state, current step, last result and what it waits on; without one, the STATUS line is the only progress record.)
- A preference is a rule only when the user says "always", "from now on" or similar; else it covers this task. Show the exact line and get their OK. It goes to the project's CLAUDE.md (all projects: the always-on file, the global CLAUDE.md) or to `docs/standing-lines.md` (all projects) or the repo's `.claude/standing-lines.md` (10 lines max each), with their words, the date and the project, and a note marked provisional wherever you collect lessons. Never project memory. Your own lessons: the lessons notes only. This is the "always-rule".
- Deliverables (files the user will open, print, send or review): give each as a clickable link showing its full absolute path, e.g. `[<absolute path>/out/report.pdf](<absolute path>/out/report.pdf)`, never a bare filename or a relative path. URLs too (previews, admin pages, PRs): include unasked.
- Each ask to the user stands alone: what, why, your pick, what changes. For a cut, give the full removed text.

## Session cleanup
Run your wrap-up checklist when the user says the session is over, and before any offer to archive or any "ready to close".
