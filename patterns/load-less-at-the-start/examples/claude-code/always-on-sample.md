<!-- Sample lines for the always-on standing instruction file (the global CLAUDE.md).
The file stays short: identity, hard rules, and one-line pointers to docs that load only when read.
These are the lines that belong to this pattern; merge them into your own file and keep the rest
of yours. Do not name this file CLAUDE.md inside this folder: your tool would load it. -->

# Standing rules (sample lines)

## Helpers and context
- Dispatched agent: do the task yourself, don't spawn unless your prompt or agent file grants it (a `planner` may spawn leaves), report per `docs/helper-rules.md` (SubagentStart hook; the cap is advisory).
- Context habits (size dispatches, CLI over MCP): `~/.claude/docs/context-habits.md`; context budget is absolute tokens, never a % of the window. When context runs high, prefer handing off to a fresh session (brief written by the outgoing session with the user's input) over /compact. No hand-off routine (untested fallback): write the brief to a file and start the fresh session with "read <brief file> first".

## Main sessions only
Main sessions also get `~/.claude/docs/main-session-rules.md` (session cleanup, memory notes, deliverable links, the always-rule (what to do when the user says "always do X when Y"), messaging), printed at session start by a SessionStart hook. Subagents do not.
