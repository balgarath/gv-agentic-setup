# Example for Claude Code: a secret scan of the unpushed commits before every git push

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude Code. Read it for the mechanics and the wording. Ask your user before adapting any of it, and build the version that fits them. Where an instruction or message already fits, keep it as written.

- **Harness:** Claude Code (desktop app and command line)
- **Tested as of:** 2026-12-24
- **What was run:** file by file:
  - `hooks/push-scan.js`: the original was installed for every push in real sessions, called from a larger hook. This copy differs from it in a comment only (two lines). In real use the original skipped the scan on two pushes; both pushes went through. A gitleaks timeout is one possible cause. The warning, "timed out or failed to run", is the same for a timeout and for a failed start, so the cause is not proven.
  - `hooks/push-scan-hook.js`: written for this example from the calling lines of the larger hook. It has not run in a session. It ran once outside a session, with JSON piped in by hand and the real gitleaks on a scratch repository with a scratch remote: a clean unpushed commit was allowed with no output, and a commit with a planted fake token was refused with the file and the rule id and without the token.
  - `hooks/settings-snippet.json`: has not run as this file. The setup wires its larger hook the same way, with its own path.
  - `tests/push-scan.test.js` with `tests/stub-scanner.js`: 21 tests, run from a copy of this folder in an empty scratch folder, with and without gitleaks on PATH. All pass. The first 16 are the original's cases. The last 5 were written for the new entry hook.
  - The manual scans under "When the scan was skipped" ran once, on the same scratch repository.
- **Runs on:** any system with Node.js, git and gitleaks. Tested on Windows only.
- **Needs besides this folder:** Claude Code, Node.js, git, and the public secret scanner gitleaks on PATH (or its path in the environment variable `GITLEAKS_BIN`). Without gitleaks the hook allows every push and prints a warning.
- **Left out:** the other checks that shared the hook file in the original (they belong to other techniques, and the scan loses nothing without them). The original's two test cases that ran the real gitleaks on a planted token: they need a string shaped like a real token, so the stub cases stand in for them.

**Read this before you rely on it.** This hook fails open. If gitleaks is missing, returns an error, gives output the hook cannot read, or takes more than 20 s, the push is allowed and the agent gets one line that starts `Push secret scan skipped:`. In the setup this came from, the scan was skipped on two pushes. When you see that line, scan by hand (below): before the push the unpushed range, after the push the `<old>..<new>` range that the push printed. A few failures give no line at all: input the hook cannot read, a missing `push-scan.js`, and possibly the hook being stopped at its own 30 s limit.

**Commit first, then push in a separate command.** The hook runs before the whole command, so in `git add . && git commit -m x && git push` the new commit does not exist yet and is pushed unscanned. The same holds for an amend and a push in one command. This was seen with the real gitleaks, calling `push-scan.js` directly on a scratch repository. The hook does not enforce the habit.

Seven kinds of push are not covered, and there may be others:

1. A commit and a push in one command (above).
2. An option other than `-C` or `-c` between `git` and `push` (for example `git --no-pager push`) is not seen at all.
3. A push after a word such as `time` or `then`, inside a command passed as quoted text to another shell, or through a git alias is not seen.
4. `cd other-repo && git push` scans the folder the command started in.
5. A push of another branch, of all branches or of tags scans the current branch only.
6. A commit that is already on any remote is skipped, so a push from a private remote's history to a public remote is not scanned.
7. With two pushes in one command, only the first one's repository is scanned.

A `-C` path that the hook cannot open (`~`, a shell variable, a shell-style path the system does not know) gives the "timed out or failed to run" warning although gitleaks is there. A relative `-C` path is resolved from the hook process's folder, not from the command's. The "gitleaks not found on PATH" warning also shows when the version call fails or takes more than 4 s.

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `hooks/push-scan-hook.js` | Entry hook. Reads the tool call, hands a command that holds "push" to the scan, and prints the refusal or the warning | Before every Bash or PowerShell tool call (PreToolUse) |
| `hooks/push-scan.js` | The scan. Detects `git push`, finds the repository, runs gitleaks with `--redact` over `HEAD --not --remotes`, and returns a refusal, a warning or nothing | Required by the entry hook |
| `hooks/settings-snippet.json` | The settings lines that wire the entry hook | Merged by hand into your settings file |
| `tests/push-scan.test.js` | 21 tests of the scan and of the entry hook. No real scanner runs | `node --test tests/push-scan.test.js` |
| `tests/stub-scanner.js` | Stands in for gitleaks inside the hook's process during the tests | Loaded by the tests with `node --require` |

No instruction file is part of this example. In the original, the only words the agent sees are the hook's two messages: the refusal (`Push blocked: gitleaks found N possible secret(s) in unpushed commits: ...`) and the warning (`Push secret scan skipped: ...`).

## What you must change

| Placeholder | In | Put there |
|---|---|---|
| `<path-to-this-folder>` | `hooks/settings-snippet.json` | The path of your copy of this folder, as your system writes it |
| `SCAN_MS = 20000` | `hooks/push-scan.js` | One setup's time limit for the scan, in milliseconds. Raise it if your pushes get the "timed out" warning. Keep it below the hook's `timeout` in the settings (30 s), minus 4 s for the version call. One test demands 20000, so change `tests/push-scan.test.js` too |
| `"timeout": 30` | `hooks/settings-snippet.json` | Raise it together with `SCAN_MS` |
| `seen.slice(0, 5)` | `hooks/push-scan.js` | How many "file (rule)" pairs the refusal lists |

To install: copy `hooks/` to a folder of your choice, merge `hooks/settings-snippet.json` into your settings file (do not copy it over a file of the same name from another example), and put gitleaks on PATH. It takes effect in the next session.

## Try it

From this folder:

    node --test tests/push-scan.test.js

Expect 21 passing tests and 0 failing.

Then in Claude Code, with the hook installed, in a scratch repository that has a remote: commit a clean file and ask for a push. It runs, and nothing is said. Commit a file with a fake token in a format gitleaks knows, then ask for a push as a separate step. Expect the push to be refused with `Push blocked:`, the file and the rule id, and no token.

## When the scan was skipped

Before the push, in the repository, the same range with no time limit:

    gitleaks git --log-opts="HEAD --not --remotes" --redact --no-banner -v

After the push that range is empty (`0 commits scanned`), because the remote has the commits now. Use the `<old>..<new>` range that the push printed:

    gitleaks git --log-opts="<old>..<new>" --redact --no-banner -v

For a new branch, git prints no such range: scan the whole branch with `--log-opts="<branch>"`. Without `-v` gitleaks prints only the count. With the default settings its exit code is 1 when it finds something and 0 when it finds nothing. If a scan finds a secret that is already pushed, replace the secret first, then clean the history.

## Take it out

Remove the PreToolUse block from your settings file and delete your copy of `hooks/`. Nothing else is installed.

On another tool? Use "Other agents" in the card.
