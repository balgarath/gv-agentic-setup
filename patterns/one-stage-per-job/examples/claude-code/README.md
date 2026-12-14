# Example for Claude Code: one stage per job, with a long-run check

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude Code. Read it for the mechanics and the wording. Ask your user before adapting any of it, and build the version that fits them. Where an instruction or message already fits, keep it as written.

- **Harness:** Claude Code
- **Tested as of:** 2026-12-13
- **What was run:** file by file, as each is in this folder:
  - `hooks/long-run-guard.js` ran only under its tests as it is here. The version it was cut from runs in a real Claude Code setup before every shell command, up to the date above. This file differs from it in four ways: two unrelated checks that shared the file are gone, the word "printed" is cut from the message, the state folder has another name, and the header comment is shorter.
  - `hooks/build-rules.js` ran only under its tests. It is a cut-down version of a larger injector that runs in the same setup at every helper start.
  - `docs/build-rules.md` has not run as this file. The same lines are in that setup's helper rules, except these. The first bullet (status line), the context-limit bullet and the view-once bullet come from other lines of that setup, and the view-once line says "an image made after a fix" where the source says "a re-render". The optional long-stage bullet comes from one helper type's own file, and only that type gets it. The unit list and the device line in the parallel bullet are reworded.
  - `docs/dispatch-rules.md` has not run as this file. Its three bullets are in the orchestrator's instructions in that setup, with a few private details reworded or taken out.
  - `hooks/settings-snippet.json` has not run as this file. The setup wires both hooks the same way, with its own paths.
  - `tests/long-run-guard.test.js` and `tests/build-rules.test.js` ran on the date above from a copy of this folder in an empty folder: 2 files, 18 cases in the first and 5 in the second, all pass, 0 fail.
- **Runs on:** any system with Node.js
- **Needs besides this folder:** Claude Code and Node.js
- **Left out:** two checks that shared the hook file in the original (a table of command rules and a secret scan before a push). They belong to other techniques, and this one loses nothing without them. The original injector also carried the general helper rules (report format and size, no helpers of helpers); here only the status line survives, as the first bullet of `docs/build-rules.md`.

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `docs/dispatch-rules.md` | Three rules for the agent that hands out work: one stage per dispatch, a fresh helper after the second hand-back, a time budget and what to do with a RUN PLAN | You paste them into the orchestrator's standing instructions |
| `docs/build-rules.md` | The rules a helper follows: stage budget, long-run checkpoint, parallel units, edit instead of rewrite | Injected at helper start by `hooks/build-rules.js` |
| `hooks/build-rules.js` | Adds `docs/build-rules.md` to the context of each helper whose type is in `BUILD_TYPES` | SubagentStart |
| `hooks/long-run-guard.js` | Counts long launches of the same command in a session and adds advice before a long or repeated run. It never blocks | PreToolUse, on Bash and PowerShell |
| `hooks/settings-snippet.json` | The settings lines that wire both hooks | Merged by hand into your settings file |
| `tests/long-run-guard.test.js` | Cases for the long-run check: silence, full text, one-liner, launch count, RUN PLAN line | `node --test` |
| `tests/build-rules.test.js` | Cases for the injector: listed type, unlisted type, bad input, missing file | `node --test` |

## What you must change

| Placeholder | In | Put there |
|---|---|---|
| `<path-to-this-folder>` | `hooks/settings-snippet.json` | The path of your copy of this folder, as your system writes it |
| `BUILD_TYPES` | `hooks/build-rules.js` | The names of your helper types that run builds, scripts or data jobs |
| 5 min, 2 min, 12 min, third launch | `hooks/long-run-guard.js`, `docs/build-rules.md`, `docs/dispatch-rules.md` | One setup's starting values. Keep the three places in step when you change one |
| ~100 tool calls | `docs/build-rules.md` | One setup's starting value for the size of a stage |
| ~220K (context-limit stop) | `docs/build-rules.md` | One setup's starting value to tune. It is a token count for that setup's context size, so pick one that fits yours |
| "your stronger model" | `docs/dispatch-rules.md` | The model or agent you use for hard reading |

## Try it

From this folder run `node --test`. Expect `# tests 6` with all 6 passing and `# fail 0` (2 test files; the long-run file counts as one test).

In Claude Code, after wiring the hooks: ask the agent to run a shell command with a timeout of five minutes or more. The agent should receive a line that starts with "Long-run guard (timeout" before the command runs. Then start a helper of a type in `BUILD_TYPES` and ask it which build rules it was given. It should quote the stage budget line.

## Take it out

Remove the two entries from your settings file, delete this folder, and delete the lines you pasted from `docs/dispatch-rules.md`. The hook's state is a folder named `long-run-guard` in the system temp folder. Delete it too.

On another tool? Use "Other agents" in the card.
