# Context budgets: start size per agent type

<!--
Template. A start budget is the context an agent type carries before it does any work: system prompt, tool
schemas, skill listing, CLAUDE.md files, memory, preloaded skills, the dispatch prompt. Every dispatch pays it
again, so a few thousand tokens over budget, times every dispatch, is the cheapest saving you have.
The method that measures and judges it is `context-audit.md`; the script is `../scripts/context_audit.py`
(its docstring says how to read the output).
The rows below are one setup's measured numbers, kept as a worked example. Replace them with your own
agents and your own measurements; keep the sample sizes and note when each row was measured, since
staleness is judged from that.
Words used below. `<slug>`: the folder name under `~/.claude/projects/` that the harness gives a project.
n: how many agent starts the median covers. Canary: one test spawn right after a change. Floor: the lowest
start seen, here a test agent with 7 tools. Listing scoping: keeping the skill listing away from an agent
type (it arrives only with the `Skill` tool). Tags: MEASURED and OBSERVED were seen in transcripts or on a
live display, INFERRED is reasoned from those, HEURISTIC is a rule of thumb.
-->

## How to read the table

- **Budget**: the start size you are willing to pay, set loose by about 5k for the chars/4 estimate error
  (HEURISTIC).
- **Measured**: median start size from `context_audit.py` for that agent type, with the sample size `n`.
  A second measurement after a change sits beside the first, so the effect stays visible.
- **Levers if over**: what to cut first. The usual ones are the `tools:` line (each tool schema is paid on
  every start), the skill listing (it arrives only with the `Skill` tool), and the CLAUDE.md core.
- Peaks are the second number to watch: a modest start can still grow to a very large context inside one
  run. The audit reports both.

## Budgets (worked example: one setup)

Measured with `context_audit.py --project <slug> --since <date>`, median base (OBSERVED) unless the row
says otherwise. Later entries in one cell are later measurements. Budget: the first value is the seed,
"later" is the value set from a later audit's medians.

| Agent | Budget | Measured | Levers if over |
|---|---|---|---|
| worker (global) | 45k; later 40k | 122.1k with 209 tools (many spawns); 53.9k with 32 tools (n=7); 48.1k (n=15, a later run); at a later audit 35.6-44.1k by project | tools list, listing scoping |
| specialist worker A (global, never loads skills itself) | 35k | 39.1k with 9 tools (n=7); 29.2k with 8 tools (n=8) after the `Skill` tool went, and the listing with it; its file got the read-by-path line in the same change | Skill tool (removes the listing), preloads |
| tool driver (project, drives the exclusive tool, one that only one job may use at a time) | 40k | 51.2k (n=5); 45.5k (n=1 canary, same later run); preloads verified by a test dispatch and present on every measured start | Skill tool (removes the listing), MEMORY.md index |
| job preparer (project, prepares the driver's jobs) | 40k | 46.6k (n=5); 40.3k (n=1 canary, same later run); preloads as for the tool driver | same |
| reviewer | 26k; later 20k | 30.4k (n=8); 25.9k (n=3, same later run); at a later audit 9.6-18.0k by project | second shell tool's schema, CLAUDE.md core |
| planner | 45k; later 35k | 44.4k (n=4) | listing scoping |
| main thread (one project) | 55k | 100.8k; plain mains at a later audit 77-95k by project | MCP deny, listing, CLAUDE.md core |
| orchestrator (global, main thread via the user settings `agent` key) | 50k | 28.2k floor in a test; fresh main with no project layer, one session per step (MEASURED): 79.6k plain, 58.1k as orchestrator, 50.8k after three more changes together (a second trim of the tools line, shorter agent descriptions, and the skill-listing cut; the listing itself went 9.8k to 7.4k, so 2.4k of the 7.3k). Before and after in each project with enough sessions: 77.3k to 57.9k and 84.6k to 63.2k, about a quarter each. Pilot sessions in one project: about 65k median, totals that include the start prompt and the brief it had the session read (11-21k); the fixed parts were about 47-50k. The pilot's bar was a 55k median start: not met, and it stands | tools line, `skillOverrides`, descriptions |
| screen helper (global) | 35k; later 40k | not yet measured | tools line |
| artifact helper (global) | 40k | not yet measured | tools line |
| specialist worker B (global) | 45k; later 40k | 30.8k (one project, n=3); 38.4k (another project, n=2, +4.1k project CLAUDE.md); skill listing 7.4k (this agent's listing before the cut) is the largest removable piece; its preload arrived in 5 of 5 starts | listing (Skill tool) |

Later measurements of the project agents (`context_audit.py --track`): tool driver base 31k
(many runs, peaks 42-109k), job preparer 26-28k (peaks median about 140k, over a quarter had turns over 200k). Peaks
now have a ceiling as well as starts a budget: a leaf hands back at about 220k with a RESUME note
(`helper-rules.md`, the "Context near ~220K" line; a hand-back is the report a subagent returns to the main session).

The "later run" rows still carried an older 13.5k-char global CLAUDE.md, cached by a parent session
that started before the cut; subtract about 2.5k (chars/4) for a fresh session. Skill listing arrives only
with the `Skill` tool: agents without it (a reviewer, for example) show none, and a `skills:` preload still arrives.
Listing about 29.8k chars (about 7.4k tokens before the cut); a second shell tool's schema 9.9k chars, Bash 3.8k
(api-request-shape in the transcripts).

## Frontmatter policy that goes with the budgets

- An explicit `tools:` list with no family prefixes: a family-prefixed list expanded to 209 tools (the
  122.1k worker row above). One deliberate exception in the original setup: the orchestrator's desktop-app
  families, where the expansion is intended and was canary-checked (one fresh start measured to see what the
  families expand to).
- `skills:` preloads only what the role uses every run.
- `omitClaudeMd` stays off, since CLAUDE.md carries the guardrails; revisit it only for pure-read agents.
  It is a documented frontmatter field: the subagent then starts without the user, project and local
  CLAUDE.md files (https://code.claude.com/docs/en/sub-agents).
- The same page says auto memory is not loaded into non-fork subagents, yet one setup's project subagent
  transcripts carry MEMORY.md as an auto-memory instructions file (1,754 chars): OBSERVED disagrees with
  the doc. Measure your own.
- `skillOverrides` is a settings key (every session, main thread included; subagents obey it, tested) and
  does not affect plugin skills, so it cannot scope the listing per agent
  (https://code.claude.com/docs/en/skills). It is still the cheapest cut of the shared
  listing: name-only or user-invocable-only for rarely used skills.

## Guardrails the audit never cuts on use counts

<!-- Rules that matter precisely because they rarely fire. List yours. Samples: one agent only
     drives an exclusive tool; no `-i` git flags. -->
- <rule>
