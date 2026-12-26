# Example for Claude Code: measure the starting context, then load each role only what it needs

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude Code. Read it for the mechanics and the wording. Ask your user before adapting any of it, and build the version that fits them. Where an instruction or message already fits, keep it as written.

- **Harness:** Claude Code (desktop app and command line)
- **Tested as of:** 2026-12-12
- **What was run:** nothing in this folder has run in a live session as it sits here. Each file is a cleaned copy of a private original that did, and the copies ran only under the tests in `tests/`. Those ran from a copy of this folder in an empty scratch folder, with the home and temp folders pointed at empty folders and no network. The systems and test counts are in the Runs on line below. File by file:
  - `hooks/helper-rules.js`, `hooks/main-session-rules.js`: originals ran at every subagent start and every session start. The logic is the same; comments, one message and the names of the files the code reads and writes differ (renamed for this copy). These copies ran under `tests/hooks.test.js`.
  - `hooks/start-types.js`: the original table held other agent types and its caps were enforced by a second hook that is not here. This copy has five sample types, and its caps are advice. Read by `helper-rules.js` in the tests.
  - `scripts/context_audit.py`: original ran in repeated audits. Changed for this copy: the built-in list of projects is gone (`--peaks` needs `--project`), the built-in start date is gone (no `--since` means all history), a fixed counter for one command became `--count-cmd <text>` (counts shell calls containing that text), and a run that finds no transcripts says so and exits non-zero. Also: `--peaks` takes its 90th percentile from the shared percentile helper (the original index read one place low for a small sample), the script writes no bytecode cache, and an unmatched subagent id prints a note on stderr.
  - `scripts/reach_audit.py`: original ran in audits. Changed for this copy: sample skill names in the docstring and comments, the paths of unread skill files are normalised the same way as read paths (the original listed every file in a subfolder as unread on systems whose paths use forward slashes), no bytecode cache is written beside the script, and a run that finds no transcripts says so and exits non-zero.
  - `scripts/skill_roots.py`: original ran in audits. Changed for this copy: sample names and the note on where it was tried are gone from the comments, and the shared-by line names the folder, not a skill. The extra scan of one plugin folder name that the marketplace file does not list is gone: plugins now come only from the marketplace file.
  - `scripts/tool_usage.py`: original ran in audits. Changed for this copy: the original two tool presets are replaced by one generic `git` preset (a `cmd` substring, flags to count and a `label` regex; it matches the plain command name only), and the report now says how many transcripts were scanned. A run that finds no transcripts, or an unknown project, says so and exits 1.
  - The four scripts ran only under `tests/test_scripts.py` (29 tests), on invented transcripts in a temporary home folder.
    - 35 places in the code were also broken one at a time, with a test run after each; 34 were caught after three tests were added, and one change did not alter behaviour.
    - Covered: the default table of `context_audit.py` (start size, split columns for the instruction files, skill listing and dispatch, the remainder, re-read share, a missing-context return, status words, hook output and a hook error), `--track` with `--count-cmd` and `--baseline`, `--peaks`, preloaded skills that did and did not arrive, and the nothing-found exit in every mode; in `reach_audit.py` named against self-initiated skill loads and file reads, a file in a subfolder, and the unread list; in `tool_usage.py` calls per tool and per agent type; in `skill_roots.py` listing and lookup.
    - Not covered: in `context_audit.py` `--since` on record timestamps, the split by tool count, the MCP, agent-listing, deferred-tool and memory columns, `--all`; in `reach_audit.py` `--since`, `--grep`, `--split-skill`, marketplace libraries in the unread list; in `tool_usage.py` `--since`, `--samples`, `--top`; in `skill_roots.py` the `extraKnownMarketplaces` setting and a direct run.
    - The hooks were never started by a real session in this cleaned form, and `settings-snippet.json` was not exercised. All test data is invented from the record shapes the scripts read; a harness release that changes those shapes is not detected.
  - The hook tests (12) cover: the parts and cap per agent type, an unknown type, bad input and a missing rules file (nothing printed, exit 0), the project facts file, the log line, the standing lines, and the missing-rules message.
  - `agents/orchestrator.md`, `settings-snippet.json`: the originals ran as the main-thread definition and settings of the original setup. These copies were not run; the snippet now also sets `ENABLE_TOOL_SEARCH` explicitly, as the original settings did. The off switch `{"agent": ""}` was tested on the command line only; for the desktop app it is assumed.
  - `agents/worker.md`: the original ran as the default helper. Its tools line also had a second shell tool and a fifth member of the session-management family (a transcript search); both are left out of this copy. This copy was not run.
  - `docs/helper-rules.md`, `docs/main-session-rules.md`: original text was injected in every session. Changed for these copies: the file names, the header line of the helper rules, the sample units in the build rules, and the second-shell line; this wording has not run. `docs/context-audit.md`, `docs/context-engineering.md`, `docs/context-budgets.md`, `docs/context-habits.md`, `always-on-sample.md`: reference text, read on demand in the original setup. Not run here.
- **Runs on:** tested on Windows (12 Node tests and 29 Python tests, all passing) and on Linux (the 29 Python tests, all passing; the Node tests, and so the hooks, were not run there). Nothing was run on macOS; it is untested there. The second-shell line in `docs/helper-rules.md`, with its advice on forward-slash or quoted absolute paths, is for Windows, where the harness can offer a second shell tool beside Bash; on other systems it does not apply. It needs Node.js (a version with `node --test` and `fs.cpSync`) for the hooks and a recent Python for the scripts (union types in annotations). The scripts use the standard library only. They only read. They write nothing. Paths read: the transcripts under `~/.claude/projects/<slug>/` (all four scripts); `context_audit.py` also reads agent files in `~/.claude/agents/` and in `.claude/agents/` of the folder a transcript names; `reach_audit.py` and `skill_roots.py` also read the skill folders in `~/.claude/skills/`, `~/.claude/plugins/known_marketplaces.json`, `extraKnownMarketplaces` in `~/.claude/settings.json`, and the marketplace folders those two name, wherever they are on disk. Another transcript layout is not supported.
- **Needs besides this folder:** Claude Code, Node.js, a recent Python.
- **Left out:** the hook that enforces the hand-back cap (a hand-back is the report a subagent returns to the main session; here nothing refuses an oversized report); the separate orchestration rules the original main thread also read (write your routing into `agents/orchestrator.md`); the wrap-up checklist and the lessons notes that `docs/main-session-rules.md` points at (bring your own); the queue and approval routine around the audit; the version-check and skill-testing parts of the practice checklist; the original setup's other agent types (the budget table keeps their rows, under generic names, as a worked example).

The audit output quotes hook commands, task descriptions and paths from your sessions. Read it before you share it.

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `always-on-sample.md` | sample lines for the always-on instruction file: pointers out, not content in | merge into your own `~/.claude/CLAUDE.md` |
| `settings-snippet.json` | wires the two hooks, sets the main thread to run as the `orchestrator` agent, trims the skill listing | merge into `~/.claude/settings.json` |
| `agents/orchestrator.md` | main-thread agent definition with a trimmed tool list; withheld tools stay reachable through subagents | every main session, via the settings `agent` key |
| `agents/worker.md` | sample helper with an explicit tools list, the pattern's largest single cut | when dispatched |
| `docs/context-audit.md` | the audit: how to run it, how to read it, the checks for excess and sufficiency, the bar for a cut | on demand, during an audit |
| `docs/context-engineering.md` | what goes in which channel, the listing and schema levers, where measurement disagreed with the documentation | on demand |
| `docs/context-habits.md` | standing context habits, pointed at from the core file | on demand |
| `docs/context-budgets.md` | start budgets per agent type, measured sizes and the levers to cut | on demand, during an audit |
| `docs/helper-rules.md` | the rules injected into subagents, in parts: core, leaf-only, build | injected at spawn by `helper-rules.js` |
| `docs/main-session-rules.md` | rules only main sessions need, moved out of the always-on file | printed at session start by `main-session-rules.js` |
| `hooks/helper-rules.js` | SubagentStart hook: assembles the right parts of `helper-rules.md` per agent type, fills in the cap, appends the project's `.claude/helper-facts.md`. Appends one line per fire to `~/.claude/state/logs/helper-rules.log` (agent type, sizes, the facts file's path) | every subagent spawn |
| `hooks/start-types.js` | the table of agent types: which parts each gets and its hand-back cap | required by `helper-rules.js` |
| `hooks/main-session-rules.js` | SessionStart hook: prints `main-session-rules.md`, then the user's standing lines | every main-session start, and after a compaction (subagents never see it) |
| `scripts/context_audit.py` | measures what each session and subagent started with and used, from transcripts | by hand, during an audit |
| `scripts/reach_audit.py` | measures which skills and reference files agents reached; imported by `context_audit.py` | by hand, during an audit |
| `scripts/tool_usage.py` | counts tool calls per tool and agent type | by hand, during an audit |
| `scripts/skill_roots.py` | resolves where skills live; used by `reach_audit.py` | imported, or run directly for a table |
| `tests/hooks.test.js` | tests for both hooks, run against a temporary copy | `node --test tests/hooks.test.js` |
| `tests/test_scripts.py` | tests for the scripts, on invented transcripts in a temporary home | `python -m unittest discover -s tests` |

Two files the hooks read are yours to create, and both are optional:
- `<project>/.claude/helper-facts.md`: facts every subagent in that project needs (paths, commands, limits). `helper-rules.js` appends it to the leaf rules.
- `~/.claude/docs/standing-lines.md` and `<project>/.claude/standing-lines.md`: the user's standing preferences, 10 lines at most each. `main-session-rules.js` prints them after the rules.

## What you must change

| Placeholder | In | Put there |
|---|---|---|
| `<HOME>` | `settings-snippet.json` | your home folder, absolute path, forward slashes |
| `<rarely-used-skill>`, `<slash-command-only-skill>` | `settings-snippet.json` | your own skill names, one override line per skill |
| the `TYPES` table | `hooks/start-types.js` | your own agent types; a type not in the table gets no injection. `worker`, `reviewer` and `planner` are samples: only `worker` ships as a file |
| the `tools:` line | `agents/orchestrator.md` | your own trimmed list: start from what a fresh session shows and withhold what you route to subagents |
| the `tools:` line and `model:` | `agents/worker.md` | the tools your own workers call; your cheaper model |
| budget rows | `docs/context-budgets.md` | your own agents and your own measured numbers |
| `<rule>` | `docs/context-budgets.md` | your guardrail rules, which the audit never cuts on use counts |
| wrap-up and lessons pointers | `docs/main-session-rules.md` | your own checklist and notes locations |
| thresholds (`~220K`, 8,000 chars, the minute limits) | `docs/helper-rules.md` | one setup's starting values; adjust |
| `<slug>`, `<date>`, `<type>` | commands in `docs/context-audit.md` | a folder name under `~/.claude/projects/`, a start date, an agent type |

Before you copy, check whether `~/.claude` already has `hooks/helper-rules.js`, `docs/helper-rules.md` or `agents/worker.md`. The keep-raw-detail-out pattern, for one, ships files with these names. If a file is there, do not overwrite it: keep yours, merge the lines you want from this copy by hand, and never replace a hook that another hook reads from. If you keep your own `helper-rules.js`, it does not read `start-types.js`. Add the agent types you are missing to the table your file does read (next to the keep-raw-detail-out table, that is `operator`). Keep only one `SubagentStart` entry for `helper-rules.js` in `settings.json`: a second one injects the rules twice. Both patterns also add a `Dispatched agent:` line to `CLAUDE.md`. Keep one: the keep-raw-detail-out line, which says the caps are hook-enforced.

Install layout: copy `hooks/`, `docs/` and `scripts/` side by side into `~/.claude/`. The hooks resolve `../docs/` relative to themselves, and the docs point to `../scripts/`. The four scripts stay in one folder: they import each other. `agents/*.md` go to `~/.claude/agents/`.

## Try it

From this folder:

- `node --test tests/hooks.test.js`: all tests pass.
- `python -m unittest discover -s tests`: all tests pass (OK).

A real audit run, after a few sessions exist:

- `ls ~/.claude/projects/` to find your project's folder name, then
- `python -I scripts/context_audit.py --project <slug>` for the start table, and
- `python -I scripts/context_audit.py --peaks --project <slug>` for starts against peaks, and
- `python -I scripts/tool_usage.py --tool ".*" --agent-type worker` for what one agent type really called.

A wrong folder name gives a "no transcripts" message and a non-zero exit, not an empty table.

In the harness: open a fresh session and run `/context` before doing anything; note the total. Apply the settings snippet and the orchestrator agent, open another fresh session and run `/context` again. The start should drop. One setup measured about a quarter off a plain main's start; that is one setup's result, and your numbers go in `docs/context-budgets.md`. Compare only sessions started after the change. Then dispatch a `worker` and check that its transcript starts with the "Helper rules" block.

## Take it out

First check what another pattern still uses, and leave that in place. Keep-raw-detail-out, for one, uses `hooks/helper-rules.js`, `docs/helper-rules.md`, `agents/worker.md`, the `SubagentStart` entry, `CLAUDE.md` and `state/logs/helper-rules.log`. From a shared file, take out only the lines you merged in. If the `helper-rules.js` that stays is the copy from this folder, keep `hooks/start-types.js` too: the hook does not start without it. Delete it when you take out that last hook. If `hooks/helper-types.js` and `hooks/agent-types.local.json` were kept for that hook, delete them then too.

Then remove the `agent` key, the `skillOverrides` block, `ENABLE_TOOL_SEARCH` under `env` (if you added it for this pattern) and the two hook entries from `~/.claude/settings.json`, except a shared entry. Remove the lines you merged from `always-on-sample.md` from `~/.claude/CLAUDE.md`. Delete the copied files, except the shared ones, under `~/.claude/hooks/`, `~/.claude/docs/`, `~/.claude/scripts/` and `~/.claude/agents/`, and the log `~/.claude/state/logs/helper-rules.log`. To switch off only the main-thread agent in one project: `{"agent": ""}` in that project's `.claude/settings.local.json` (tested on the command line).

On another tool? Use "Other agents" in the card.
