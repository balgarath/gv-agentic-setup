# Example for Claude Code: a guard table checked before each shell command

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude Code. Read it for the mechanics and the wording. Ask your user before adapting any of it, and build the version that fits them. Where an instruction or message already fits, keep it as written.

- **Harness:** Claude Code
- **Tested as of:** 2026-12-24
- **What was run:** `hooks/guard-table.js` ran in the harness in a longer form, with one more named check; this cut ran only in its tests. `hooks/command-guard.js` ran only in its tests: its body is the guard part of a larger hook that ran in the harness. Rows inline-backslash and powershell-case-names of `hooks/guard-table.json` and rows coauthor-trailer and slash-arg-rewrite of `hooks/guard-table.sample-rows.json` ran in the harness as live rows; coauthor-trailer denied real commits and inline-backslash warned often, while powershell-case-names never fired after it went live. Each `evidence` text is shortened. The matcher and timeout of `hooks/settings-snippet.json` ran in the harness with another command path. `docs/guard-rows.md` was written for this folder from instruction lines and design notes in use. `tests/guard-table.test.js` was run from a copy in an empty folder.
- **Runs on:** any system with Node.js. Rows inline-backslash and powershell-case-names were seen on Windows; check each against your own system before you keep it. Sample row slash-arg-rewrite is only for Git Bash on Windows, and it is switched off.
- **Needs besides this folder:** Claude Code and Node.js on PATH.
- **Left out:** the long-run advice that shared the original hook (here the guard has a hook of its own). A named check that denied commits of one private data folder: it is written around one setup's folder layout. The script that replayed patterns over past sessions: `docs/guard-rows.md` says what to count, and you bring your own way to count it.

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `hooks/command-guard.js` | Reads the call, asks the guard table, then denies with the reason or adds the warn lines | Before each Bash or PowerShell call |
| `hooks/guard-table.js` | Loads the rows, picks the text each row looks at, runs the regex or the named check | Required by `command-guard.js` |
| `hooks/guard-table.json` | The live rows: inline-backslash (backslashes in an inline script, warn) and powershell-case-names (PowerShell names that differ only in case, warn) | Read on every call |
| `hooks/guard-table.sample-rows.json` | Sample rows that are switched off. coauthor-trailer denies a commit message with a Co-Authored-By trailer: one user's preference. slash-arg-rewrite warns about one shell's path rewriting | Never read by the hook; read by the tests |
| `hooks/settings-snippet.json` | The settings lines that wire the hook | Merged by you into your settings |
| `docs/guard-rows.md` | Row fields, scopes, project rows, how to add a row, and two lines for your instruction files | Read by an agent that proposes or adds a row |
| `tests/guard-table.test.js` | 43 cases: deny, warn, scopes, broken table, bad rows, project rows, false-deny cases, table lint | `node --test` |

## What you must change

| Placeholder | In | Put there |
|---|---|---|
| `<path-to-this-folder>` | `hooks/settings-snippet.json` | The absolute path of the folder you copied `hooks/` into |
| rows inline-backslash and powershell-case-names | `hooks/guard-table.json` | Keep a row only if the trap exists on your system. Then add your own traps, each with its own numbers |
| row coauthor-trailer | `hooks/guard-table.sample-rows.json` | Your user's own preference, if they have one a command can break. Copy it into `guard-table.json` to switch it on. Its rule line says your CLAUDE.md wins: keep that clause only if your CLAUDE.md has such a line |
| row slash-arg-rewrite | `hooks/guard-table.sample-rows.json` | Switch it on only if your agent runs the shell that the "Runs on" line names for it. Otherwise leave it off |
| the two instruction lines | `docs/guard-rows.md` | Paste them where your agents turn lessons into rules, and in a project's CLAUDE.md |

## Try it

From this folder:

    node --test

Expect 43 tests, 43 pass. `node tests/guard-table.test.js` prints each case and ends with the same counts.

In the harness, after you merge the settings lines: ask the agent to run a PowerShell command that sets `$b` and `$B`. The call runs, and the agent gets the line `Guard powershell-case-names: PowerShell variable names ignore case: $b and $B are one variable. Rename one.` To see a deny, copy coauthor-trailer into `guard-table.json` and ask the agent to run `git commit --dry-run --allow-empty -m x -m "Co-Authored-By"`, which commits nothing even if the hook is not wired: the call is refused with `Guard coauthor-trailer: ...`. Take coauthor-trailer out again unless your user wants it.

Two more live checks. Ask for a Bash heredoc that holds `\\`: the inline-backslash line must show, so the hook sees the command before the shell changes it. If your agent uses helpers, repeat one check inside a helper.

If nothing shows, break the table on purpose (add a stray character). Every shell call must then carry `Guard note: guard table unreadable`. No note means the hook is not wired.

## Take it out

Remove the `PreToolUse` entry for `command-guard.js` from your settings, then delete `hooks/command-guard.js`, `hooks/guard-table.js`, both table files, and any `.claude/guard-rows.json` in your projects. Take the two instruction lines out again.

On another tool? Use "Other agents" in the card.
