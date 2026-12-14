<!-- Sample lines for the standing instruction file (CLAUDE.md). Paste them in; change the paths if your files live elsewhere. -->
## How work is split
- Main thread: you are the foreman, not the crew. Full rules: `~/.claude/docs/orchestrator-rules.md`.
- Dispatched agent: do the task yourself, don't spawn unless your prompt or agent file grants it (`planner` may spawn leaves), report per `docs/helper-rules.md` (SubagentStart hook; caps hook-enforced).
