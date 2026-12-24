# Context engineering: the vendor's stated practice, as a checklist

What goes in which channel, the levers that cut the listing and the tool
schemas, and where measurement disagreed with the documentation. The audit
method that uses it is `context-audit.md`. Tags: DOC is the harness vendor's
documentation with the page named (re-read it for your version; these facts
change), TESTED was tried on purpose, OBSERVED and MEASURED were seen in
transcripts or on a live display, INFERRED is reasoned from those.

Contents: size limits; channel doctrine; listing and schema levers;
subagents; hooks; measurement commands; measured against the docs.

## Size limits (DOC)

| Item | Limit | Source |
|---|---|---|
| CLAUDE.md, each file | under 200 lines; longer files cost more context and are followed less well; startup warns past it and past a combined total | code.claude.com/docs/en/memory |
| MEMORY.md index | first 200 lines or 25 KB load, whichever first; the rest is silently dropped. Topic files load only when read | memory |
| SKILL.md body | under 500 lines; under about 5,000 tokens for instructions | platform best-practices and agentskills.io spec |
| Skill description | 1,024 chars (spec); description plus `when_to_use` cut at 1,536 chars in the listing (`skillListingMaxDescChars`); key use case first | spec and code.claude.com/docs/en/skills |
| Skill listing total | 1% of the context window (`skillListingBudgetFraction`); on overflow the least-invoked skills lose their descriptions first, names stay | skills |
| After compaction | each invoked skill re-attached at its first 5,000 tokens, 25,000 combined, newest first; older ones can drop | skills |
| Hook output | 10,000 chars per injected field, overflow saved to a file with a 2,000-char preview | code.claude.com/docs/en/hooks |
| MCP server instructions | truncated at 4,096 chars; deferred tool descriptions 16,384 | code.claude.com/docs/en/mcp |
| Subagent hand-back (the report a subagent returns to the main session) | the docs set no cap and give no figure and say to prompt for short summaries; large output goes to a file, path returned | sub-agents |

## Channel doctrine (what goes where)

Every piece of context gets one primary channel:

| Channel | Carrier | Paid by | Belongs there |
|---|---|---|---|
| always-on global | `~/.claude/CLAUDE.md` | every turn of every session and subagent | identity, cross-project hard invariants, one-line pointers |
| always-on project | `<project>/CLAUDE.md`, unscoped rules | every turn in that project, subagents included | project safety invariants, the skill routing table |
| per-agent | agent body, `tools`, `skills:` preload, `model` | every turn of that agent type | role rules and knowledge, tool scoping |
| per-dispatch | dispatch prompt, SubagentStart context | once per spawn | job specifics, live state at spawn |
| on-demand | skill body and references, memory topic files, `docs/`, path-scoped rules | only when triggered or read | procedures, domain knowledge, history, taste |
| event | hooks printing computed facts | per event | must-hold rules, live numbers |
| archive | git history | nothing | superseded, spent, one-off |

- Facts needed every session go in CLAUDE.md; a multi-step procedure, or a
  fact that matters for one part of the work, goes in a skill or a
  path-scoped rule. The agent making the same mistake a second time is the
  trigger to add a line (DOC, memory and features-overview).
- A rule that cannot have exceptions goes in a hook or a deny rule, and the
  prose line is then deleted; repeated emphasis on a line is a sign it belongs
  in a hook. Keep the enforced set small; delete preference-only hooks (DOC,
  code.claude.com/docs/en/best-practices).
- `@path` imports do not reduce context cost: the imported file loads with
  the importer (DOC, memory).
- Rules without `paths:` load at launch like CLAUDE.md; with `paths:` they
  load when a matching file is read or edited (DOC, memory).
- Block-level HTML comments in CLAUDE.md are stripped before injection: free
  maintainer notes (DOC, memory).
- Auto memory skips what CLAUDE.md already says; a MEMORY.md row that
  restates CLAUDE.md or a skill works against the design (DOC, memory).
- Once invoked, a skill body stays in context for the session and is not
  re-read, so guidance is written as standing instructions and the most
  important lines go first (DOC, skills).
- CLI tools (`gh`) cost less context than an MCP server doing the same job,
  since they add no per-tool listing (DOC, costs and mcp).

## Listing and schema levers

- `skillOverrides` per skill: `on`, `name-only`, `user-invocable-only`,
  `off`; personal and project skills only, not plugin skills (DOC, skills).
  It applies in subagents too, and a name-only skill still loads through
  Skill; it does not reach the skills a desktop app ships as a plugin
  (TESTED, three desktop sessions). Name-only drops the description, and
  with it the text auto-triggering works from. Not seen failing: in the
  trial the brief named the skill, it loaded and the answer was right; the
  agent judged that unprompted it would have answered a factual question from
  memory, and memory was out of date. So keep question-type skills
  described.
- `disable-model-invocation: true` removes the description from context and
  also blocks `skills:` preloads; `user-invocable: false` hides it from the
  `/` menu only (DOC, skills).
- `paths:` on a skill activates it by file glob; `context: fork` runs it in a
  forked subagent (DOC, skills).
- Plugins: an enabled plugin's skills, agents and commands are listed every
  turn; enable per scope (user, project, local); `claude plugin details
  <name>` prints an "Always-on" token figure (DOC, code.claude.com/docs/en/plugins).
- MCP tool search is on by default: names and server instructions load at
  start, schemas are deferred; `disabledMcpServers` per project in
  `~/.claude.json`; `/mcp` to toggle (DOC, mcp).
- A bare tool name in `permissions.deny` removes that tool's schema from
  context, not just its calls. Measured on the app's context
  panel, two fresh sessions in one project: with `"Artifact"` denied, total
  79.1K to 68.6K, system tools 33.2K to 21.0K (the Artifact schema, about
  12K), system prompt 11.0K to 10.2K (its instruction block); loaded MCP tools
  unchanged at 14.5K (OBSERVED). That pair did not separate the two: the app's
  Artifacts switch was turned off in the same step. A third session, switch
  back on and deny still set, matched the denied session on every Artifact
  marker in its transcript, so the deny rule wins over the switch (OBSERVED;
  that session's context panel was not checked). Never deny
  `mcp__ccd_turn__*` (the task list and wrap-up tools): denying them breaks
  the app's interface (reported, not tested here). A deny **blocks subagents too**
  (TESTED at project level, from the command line; OBSERVED at user level, not tested
  separately), so it cannot route a tool to one agent; the agent's `tools:` line is that lever. Lifting the
  deny hot-loaded the tool into the running session, no restart (TESTED).

## Subagents

- A subagent starts with its own agent body, the delegation message, the full
  CLAUDE.md hierarchy (unless `omitClaudeMd`), git status and the skills named
  in `skills:` (full bodies, up to 32). Not inherited: the conversation,
  skills the parent invoked, output style (DOC, code.claude.com/docs/en/sub-agents).
- `skills:` controls preload, not access: unlisted skills stay invokable
  through the Skill tool. `tools` is an allowlist, `disallowedTools` a
  denylist applied first; `disallowedTools: mcp__*` withholds all MCP;
  inline `mcpServers:` keeps a server out of the main session (DOC, sub-agents).
- A tool named in `tools:` can still be missing. `Monitor` listed in a
  project agent's `tools:` was not served: every call failed "No such tool"
  (OBSERVED); a preview tool in another agent's list was not served either.
  Working pattern for the long job: start it with `run_in_background` and
  end the turn; the completion notice resumes the subagent (TESTED). After
  changing a tools line, start a fresh agent of that type and check which
  tools it reports.
- `SubagentStart` hook `additionalContext` lands at the start of the
  subagent's conversation: the per-dispatch channel for live state (DOC, hooks).
- A fresh subagent has to gather context the parent already had, so it can
  be slower than doing the task inline (DOC, best-practices).
- **Main thread as an agent.** `"agent": "<name>"` in settings (or `claude
  --agent`, which overrides it) runs the main session as that agent
  definition, its `tools:` and model applied (DOC, sub-agents). On the
  desktop app the `tools:` line also trims the app's own tools: a start of
  28.2K with a 7-tool test agent. Subagents it spawns keep the tools it
  withholds, and deferred tools stay deferred (free at start) (TESTED).
  `{"agent": ""}` in a project's settings turns it off for that project
  (TESTED on the CLI; desktop INFERRED). The doc says a non-empty agent
  prompt replaces the default system prompt entirely; a test measured the
  harness prompt still present (9.3K against 11.0K): trust the measurement.
- A subagent can publish an Artifact; the launching session takes over its
  live updates (TESTED, desktop).

## Hooks

- Cost is zero unless the hook prints. UserPromptSubmit has no matcher, fires
  on every prompt, and its text stays in the transcript and is re-read every
  request; SessionStart supports `startup|resume|clear|compact` matchers, so a
  `compact`-matched SessionStart re-injects once instead of every turn (DOC,
  hooks and context-window).
- State facts, not commands, in injected text (DOC, hooks). A hook echoing
  text already in CLAUDE.md pays for it twice (DOC, memory, the AGENTS.md
  example).
- `once: true` works only in skill frontmatter (DOC, hooks).

## Measurement commands

| Command | Shows |
|---|---|
| `/context all` | live breakdown by category, memory files, per-MCP-tool tokens |
| `/usage` | usage attributed to skills, subagents, plugins, MCP servers, with trim suggestions |
| `/skill-doctor` (a built-in command of the harness, in versions that have it; if yours lacks it, use `/context all` and `scripts/context_audit.py`) | per-skill listing cost, skills never invoked, unused plugins. TESTED: `claude -p "/skill-doctor"` prints a table (skill, source, listing ~tokens, 7d tokens, uses, last used). From a shell that rewrites a leading slash into a path, the command is mangled. Counts are per name, so a skill renamed or moved into a plugin reads "never" under its new name |
| `/doctor`, `/doctor prompt-audit` (built-in commands of the harness, in versions that have them; documented, not run here; if yours lacks them, read the files by hand) | listing cost; outdated, conflicting or dead content in CLAUDE.md, rules, skills, agents (propose-only) |
| `claude plugin details <name>`, `claude plugin validate <dir>` | always-on tokens per plugin; frontmatter errors |
| `InstructionsLoaded` hook | logs which instruction files load and why |

All DOC unless tagged otherwise. `/doctor prompt-audit` is a second opinion
when the audit is interactive; its findings are judged like any other
source, never auto-applied.

## Measured against the docs (trust the measurement, re-test per version)

- **MEMORY.md reaches subagents.** The docs say the main session's auto
  memory is not inherited by subagents (DOC, sub-agents), but the MEMORY.md
  index arrived as an auto-memory file in the instructions block of every
  subagent type sampled (OBSERVED). Count it in subagent
  budgets until a version changes it.
- **Session working directory.** A session whose cwd is outside a project's
  folder loads none of that project's `.claude` agents, hooks or skills.
  Only user-scope settings reach such sessions (OBSERVED). Workaround seen:
  a `worker` told to Read the project agent's file and the skill's SKILL.md
  by path. The project's hooks still do not run for it, so their guards
  (a lock file, one job at a time) are done by hand.
- **Hook text does not reach subagents.** No hook-output attachment appeared
  in any subagent of one run (OBSERVED), so a must-hold rule for a subagent
  needs its agent file, a preload or a SubagentStart hook.
- **A subagent's widget does not reach the person.** A subagent's
  `mcp__visualize__show_widget` returned "Content rendered and shown to the
  user" and nothing appeared in the chat (TESTED, desktop; the user
  confirmed). The tool result is not proof of a visible effect.
