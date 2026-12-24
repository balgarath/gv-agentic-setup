# Guard rows

How the guard table works and how to add a row. Agents read this when a mistake keeps coming back on one kind of command.

## Lines for your instruction files

Put the first line where lessons are turned into rules (a lessons skill, or CLAUDE.md). Put the second in a project's CLAUDE.md.

- A trap that fires on a recognisable tool call is proposed as a guard row (12 max, a project 5) with replay numbers, not as prose.
- A trap that keeps firing on one tool call: `.claude/guard-rows.json`, regex rows, ids start with `project-`, first 5 read.

## What happens at a call

Before each Bash or PowerShell call, `hooks/command-guard.js` checks the command against every row whose `tool` lists that tool.

- A `deny` row that hits stops the call. The agent sees `Guard <id>: <rule>` as the reason. The first deny row that hits wins, and no warn line goes with it.
- A `warn` row that hits does not stop the call. The agent gets the line `Guard <id>: <rule>` as added context.
- A broken table or a broken row is a `Guard note: ...` line. The guard never blocks on its own bug: a broken row is skipped, and a broken table switches all of its rows off and says so on every call.
- Some faults are silent. An error inside the guard's own code lets the call through with no line. A wrong `tool` value switches a row off, and an `action` other than `deny` acts as `warn`, both with no note. The table lint checks `action`, not `tool`, and it does not read project files.

## The table file

Path: `hooks/guard-table.json`, beside the hook (never loaded into context). JSON, since the hook is Node. Env `GUARD_TABLE_FILE` overrides it (tests).

Row fields: `id` (a short name in plain words; a project row's id starts with `project-`), `tool` (`Bash`, `PowerShell` or `Bash|PowerShell`), either `pattern` (JS regex source, optional `flags`, optional `unless` regex) with `in` (where to look), or `check` (a named predicate in `guard-table.js`, for the two rows a regex cannot express); `action` (`deny` or `warn`); `rule` (one line, printed as is, 220 chars max); `evidence` (replay numbers; never printed).

`in` scopes: `command` (whole command), `outside-heredocs` (heredoc bodies blanked out, so prose that mentions a command does not fire), `bodies` (heredoc, `python -c`/`node -e`/`powershell -Command` tails, PowerShell here-strings), `commit-message` (quote-aware: only the `git commit` command's own arguments, plus its `-F - <<EOF` body; it does not see a message in a file or typed in an editor, or a commit with another option before `commit`, such as `git --no-pager commit`).

Named checks (code in `guard-table.js`):
- `inlineBackslash`: true when (a) any body line has a backslash plus a letter other than n/r (`\t` fires too), a string that opens with a quote and reaches a backslash, no raw prefix (`r'`, `rb'`, `rf'`) and no doubled-backslash drive path, or (b) a heredoc body holds a doubled backslash.
- `psCaseVars`: two assigned names (`$name =`) in one PowerShell command that differ only in case.

First 12 rows read; more add the note "guard table: N rows given, 12 read". The 220-character limit and the "exactly one of pattern/check" rule are checked by the table lint in `tests/guard-table.test.js`, not by the hook.

## The project-row mechanism

- File: `<project root>/.claude/guard-rows.json`, `{ "rows": [ ... ] }`, same fields. Root = `CLAUDE_PROJECT_DIR`, else `input.cwd`.
- Regex rows only (`pattern`/`in`/`unless`); a `check` row is skipped with a note. Ids must start with `project-`; a project row cannot replace a global id.
- First 5 rows read; more add the note "project guard rows: N given, 5 read".
- Deny allowed, with the same evidence bar. The file lives in the project's git, so its review is the project's.

An invented sample, to show the shape (a tool that fails without one environment variable):

```json
{ "rows": [ { "id": "project-report-push", "tool": "Bash|PowerShell", "in": "command", "pattern": "mytool\\.cli\\b[^\\n;&|]*\\breport\\s+push", "unless": "MYTOOL_DATA|--help|\\s-h\\b", "action": "warn",
  "rule": "report push needs MYTOOL_DATA; copy the exact command from the project's ops notes.",
  "evidence": "your own numbers: how often the pattern hit, and how often the hit was the trap" } ] }
```

## Adding a row

1. Name the trap: the exact kind of command, what goes wrong, and what to do instead. The "do instead" is the `rule` line, and it is all the agent sees.
2. Write the narrowest `pattern` and `in` scope that catches it. Use `unless` for the known safe form.
3. Get the numbers before any row goes live as `deny`. Run the pattern over the commands of past sessions and count the hits and the false hits. For an error trap, a false hit is a call that ran clean. For a preference, it is a call that did not break the preference. No session records: start as `warn` and count by hand for a while. "Errored" is a proxy that also catches unrelated errors, so count the trap's own error text beside it and read a sample of hits. If your replay is separate code from the guard, compare the hit counts of the two. Add no row when the replay shows no real hit, nearly every match is harmless, your tool already blocks or says it, the outcome cannot be seen, or what makes it wrong is not in the command.
4. A row needs the same evidence as a rule. `deny` only when the replay shows few false blocks: the sample deny row coauthor-trailer had 0 false. The backslash row matched harmless calls about half the time, so it is warn only.
5. Add the row, then run the tests. The table lint must pass.
6. A wrong deny blocks real work. When one shows up, fix the pattern or say in the `rule` line how to get past it, as the sample row coauthor-trailer does for a mere mention.

## The sample rows

`hooks/guard-table.sample-rows.json` is not read by the hook. Its row coauthor-trailer is one user's preference, kept as the worked example of a deny row. Its row slash-arg-rewrite is a warn row for one shell only (the "Runs on" line of `README.md` names it), kept as the worked example of a `pattern` with `unless`. Both are off. Copy a row into `guard-table.json` to switch it on.
