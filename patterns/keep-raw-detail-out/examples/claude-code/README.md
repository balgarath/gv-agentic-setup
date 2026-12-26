# Example for Claude Code: short helper reports, a cap that refuses long ones, and helpers that cannot start helpers

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude Code. Read it for the mechanics and the wording. Ask your user before adapting any of it, and build the version that fits them. Where an instruction or message already fits, keep it as written.

- **Harness:** Claude Code (desktop app and command line)
- **Tested as of:** 2026-12-13
- **What was run:** nothing in this folder has run in a live session as it sits here. Each file is a cleaned copy of a private original that did, and the copies ran only under the tests in `tests/`, from a copy of this folder in an empty folder, with the home folder pointed at an empty one. File by file:
  - `docs/helper-rules.md`, `docs/orchestrator-rules.md`, `agents/worker.md`: the originals were read by every helper and every main session. These copies have names, dates and some sections removed (see "Left out"), and were not run.
  - `hooks/helper-rules.js`: the original ran at every helper start. Same logic; the files it reads and writes are renamed. This copy ran under `tests/helper-rules.test.js`.
  - `hooks/report-cap.js`: the original ran on every hand-back. Same logic and the same refusal message. This copy ran under `tests/report-cap.test.js`.
  - `hooks/spawn-guard.js`, `hooks/helper-types.js`: the original guard ran on every helper start request, with its lists written inside the script. This copy reads its lists from `helper-types.js` and from an optional local file, and refuses every nested start when that local file is broken. That variant, and the exclusive-tool block in its general form, ran only under `tests/spawn-guard.test.js`. In live use the original was seen to refuse an unstamped start; a helper without the Agent tool never reached it.
  - `standing-lines-sample.md`, `settings-snippet.json`, `hooks/agent-types.local.example.json`: samples, not run. The three hook entries in the settings snippet match the ones the originals ran under.
- **Runs on:** any system with Node.js (tests ran on one desktop system; the code uses no system-specific calls)
- **Needs besides this folder:** Claude Code with subagents, hooks and the `SubagentHandback` tool; Node.js. If your version has no `SubagentHandback` tool, a helper's last message is its report and `report-cap.js` never fires: the cap is then advice only.
- **Left out:**
  - The check that prints a short form of the orchestrator rules into the main session. Here two standing lines point to the full file. Lost: the repeated reminder.
  - The main session's own agent file with a trimmed tool list (screen, browser and page-building tools moved to helpers). Lost: the main session keeps those tools unless you trim them.
  - The table that says which model tier each kind of work goes to. Lost: a starting point for model choice.
  - The build rules for helpers (one stage per dispatch, a plan before a long run) and the two dispatch rules that go with them. `helper-rules.js` still supports a build part: add a marker line to `docs/helper-rules.md`, written like the `core` marker on its first line but with the word `build`, and put your rules under it. Lost: stage limits for long jobs.
  - That spawning design agent's own file (its spawn and stamp rules). The facts-file rule for it is in `docs/orchestrator-rules.md`. Lost: nothing in the checks; the `planner` row is a sample for your own spawning agent.
  - Agent files for `reviewer`, `planner` and `operator`. The table rows are samples.
  - A session-start warning when the local types file is broken. The guard still refuses and `helper-rules.js` still logs the error.

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `docs/orchestrator-rules.md` | Rules for the main session: when to dispatch, two levels only, how to write a brief, how to read | When the main session reads it; the standing lines point to it |
| `standing-lines-sample.md` | Two lines for `CLAUDE.md` that state the split | Every session, once pasted in |
| `docs/helper-rules.md` | The rules each helper gets: report shape, cap, notes file, quiet output, stop line | Added to a helper's context at its start |
| `agents/worker.md` | A leaf helper: no Agent tool, one report line, a pointer to the rules in case the hook did not fire | When the main session dispatches `worker` |
| `hooks/helper-types.js` | The one table: which agent type gets which rules and cap, who may be started by a helper, who is a leaf | Required by the three hooks |
| `hooks/agent-types.local.example.json` | Sample of the optional local file that adds your own types and exclusive-tool markers | Copy to `hooks/agent-types.local.json` to use |
| `hooks/helper-rules.js` | Prints the rules for the helper's type, with its cap filled in, plus `<project>/.claude/helper-facts.md` if present | `SubagentStart` |
| `hooks/report-cap.js` | Refuses a report over the type's cap and says how to fix it; logs every call | `PreToolUse` on `SubagentHandback` |
| `hooks/spawn-guard.js` | Lets the main session start anything; refuses a start request from a leaf, for a non-leaf type, without the stamp, or with an exclusive-tool marker; logs each refusal | `PreToolUse` on `Agent` |
| `settings-snippet.json` | The three hook entries | Merge into `~/.claude/settings.json` |
| `tests/helper-rules.test.js` | 9 tests of the rules hook | `node --test` |
| `tests/report-cap.test.js` | 13 tests of the cap hook | `node --test` |
| `tests/spawn-guard.test.js` | 30 checks of the guard and its lists, reported as one test | `node --test` |

Words used in the files: a *leaf* is a helper that does its task itself and starts no helpers. A *hand-back* is the helper's report. The *stamp* is the text `spawned-by-granted-orchestrator`, which a helper that is allowed to start leaves must put in each child prompt. The *job folder* is the folder a brief tells the helper to work in.

## What you must change

Before you copy, check whether `~/.claude` already has `hooks/helper-rules.js`, `docs/helper-rules.md` or `agents/worker.md`. The load-less-at-the-start pattern, for one, ships files with these names. If a file is there, do not overwrite it: keep yours, merge the lines you want from this copy by hand, and never replace a hook that another hook reads from. Keep only one `SubagentStart` entry for `helper-rules.js` in `settings.json`: a second one injects the rules twice. If you keep your own `helper-rules.js`, it might not read `helper-types.js` or `agent-types.local.json`. `report-cap.js` still does. So give each type the same row in the table your file reads and in `helper-types.js` (or the local file). Next to load-less, that table is `start-types.js`: add `writer` and your own types to it, and add `operator` to the local file if you want its cap enforced. In `docs/helper-rules.md`, keep your sections, such as `build`, and add that a hook refuses reports over the cap. Both patterns also add a `Dispatched agent:` line to `CLAUDE.md`. Keep one: the line from this folder, which says the caps are hook-enforced.

| Placeholder | In | Put there |
|---|---|---|
| `<HOME>` | `settings-snippet.json` | The full path of your home folder, with forward slashes |
| `model: inherit` | `agents/worker.md` | Your cheaper model, if helpers should not run on the main session's model |
| Rows `worker`, `reviewer`, `writer`, `planner`, `general-purpose`; the name `operator` | `hooks/helper-types.js`, or better `hooks/agent-types.local.json` | Your own agent types: gets the leaf line, gets a build part, cap in characters |
| `1200`, `3000` | `hooks/helper-types.js`; the fixed `3000` for `WRITE-REFUSED:` in `hooks/report-cap.js` | Your caps. These are one setup's starting values. Check the log before you change them |
| `~220K`, `8,000 chars`, `~300 lines`, `~180 s` | `docs/helper-rules.md` | One setup's starting values. The stop line is about five times a fresh helper's starting context there |
| `blockMarkers` | `hooks/agent-types.local.json` | Text that marks a prompt as work on your exclusive tool, such as its command name. Empty means no block |
| `~/.claude/...` paths | all files | Where you install: copy `docs/`, `hooks/` and `agents/` into `~/.claude/` or change the paths. The hooks find `docs/` and `state/logs/` next to their own `hooks/` folder |
| "the harness vendor's own multi-agent numbers", "22-48%", "2.2 s", "7-8 s" | `docs/orchestrator-rules.md` | Nothing: they are the original setup's evidence. Remove them if you prefer |

## Try it

From this folder:

```
node --test
```

Expect 23 tests, 23 pass. Give no folder argument: some Node.js versions read `node --test tests/` as a module path and fail. The tests copy the hooks into temporary folders, never read your home folder, and leave nothing behind.

In the harness, after installing: dispatch `worker` with a brief that names a notes file and asks for a long listing, for example every file in a large folder with its size. Expect a report that starts with `STATUS:`, stays under 1,200 characters and names the notes file on a `NOTES:` line. Then look at `~/.claude/state/logs/report-cap.log`: one line per report, and a `DENY` line followed by an `allow` line for the same `agent_id` when the first try was too long.

## Take it out

First check what another pattern still uses, and leave that in place. Load-less-at-the-start, for one, uses `hooks/helper-rules.js`, `docs/helper-rules.md`, `agents/worker.md`, the `SubagentStart` entry, `CLAUDE.md` and `state/logs/helper-rules.log`. From a shared file, take out only the lines you merged in. If the `helper-rules.js` that stays is the copy from this folder, keep `hooks/helper-types.js` and `hooks/agent-types.local.json` too: the hook does not start without `helper-types.js`. Delete them when you take out that last hook. If `hooks/start-types.js` was kept for that hook, delete it then too.

Then remove the three hook entries from `~/.claude/settings.json`, except a shared one. Delete these files, except the shared ones: `hooks/helper-rules.js`, `hooks/report-cap.js`, `hooks/spawn-guard.js`, `hooks/helper-types.js`, `hooks/agent-types.local.json`, `docs/helper-rules.md`, `docs/orchestrator-rules.md`, `agents/worker.md` and `state/logs/helper-rules.log`, `report-cap.log`, `spawn-guard.log` under `~/.claude/`. Remove the two standing lines from `CLAUDE.md`. If load-less-at-the-start stays, put its `Dispatched agent:` line back.

On another tool? Use "Other agents" in the card.
