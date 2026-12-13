# Example for Claude Code: session handoff with context-size warnings

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude
Code. Read it for the mechanics and the wording. Ask your user before adapting any of it,
and build the version that fits them. Where an instruction or message already fits, keep
it as written.

- **Harness:** Claude Code (the session tools in the skill's binding table come with the
  Claude desktop app, which Claude Code sessions run from; the fallbacks in skill step 4
  are written for a host without those tools; they have not run on plain Claude Code,
  untested)
- **Tested as of:** 2026-12-10
- **What was run:** file by file, as each is in this folder:
  - `hooks/context-warning.js`, `hooks/settings-snippet.json` and
    `hooks/context-tiers.json` ran in a real Claude Code session on the date above,
    with the hook file exactly as it is here; only the snippet's path placeholder was
    filled in and the tiers' `at` values were temporarily lowered. Seen, over four short
    prompts in one session (resumed for each prompt after the first): silent on the new
    session's first prompt, the first line once the first threshold was passed, the
    second line once the second was passed, silent below both.
    The silence on automated prompts was not part of that run; only the tests cover it.
    The shipped `at` values were not part of it either: the run used lowered values, and
    the shipped ones were changed after it. They are the values the setup this came from
    uses now. Only the tests read the shipped values.
  - `tests/context-warning.test.js` is the test suite itself; it ran the same day, after
    the change of the `at` values (9 tests, 9 pass, 0 fail).
  - `skills/handoff/SKILL.md` has NOT run as this file. The seven-step procedure in it
    ran repeatedly in this harness — always with step 7's earlier ending (the old
    session states that it is ready to archive) — the rolling handoff in step 2 three times, and
    step 3's
    brief contents throughout — except the merged-in parts (goal, decisions and why,
    failed attempts, the very next concrete step, every fact dated), which ran once, in
    one brief. Of step 4's fallbacks: the retry on the user's next message ran; the
    saved-brief fallback ran once as far as saving (the next job ran with a helper and
    the brief file was saved; a session started from the file was not confirmed); a
    proposed start was refused more than once and went through once; and the pasted
    start prompt has not run as a routine path. The close-out by the successor (the
    block in step 4, the clear in step 7, and the two binding rows for them) has NOT run
    in any handoff yet; its refusals and the idle-children rule were checked against the
    app's tool descriptions. Also not run: the "not yet" answer to a successor that asks
    early, and what the successor does after it; the clear going to the session a
    successor that handed off first has named; and the archive where the user's
    setup allows it.
  - `skills/handoff/SUPERVISED.md` has NOT run as this file. Of what it describes:
    option B, supervision of a nested work session, the pre-started standbys, and the
    coordinator-role handover order (work session a child) ran; option A's two-start
    form has not run; the supervisor-replaced-by-supervisor note was tried once,
    unconfirmed; the close-out lines (the block in the coordinator's prompt or a
    standby's wake message, the clear going to the coordinator, the block in an adopted
    successor's prompt in option B) have not run.
  - `skills/handoff/WRAPUP.md` has NOT run as a file; it is a cut of a longer checklist
    that ran before nearly every session end, and its git commands are that checklist's
    own. The cut itself has run in no session yet.
- **Runs on:** any system with Node.js (a recent version) for the hook; the skill itself
  is plain text, but the git snippets in the wrap-up checklist need a POSIX shell
- **Needs besides this folder:** Claude Code, and Node.js on PATH. The binding table's
  in-flight row names Claude Code's Workflow tool (its `resumeFromRunId` argument); where
  your Claude Code has no Workflow tool, that row only tells you that a background result
  returns to the session that started it. The binding table's
  session tools need the Claude desktop app; without them, use the fallbacks in skill
  step 4 (down to printing the start prompt for the user to paste) and the earlier ending
  in step 7 (the user archives the old session)
- **Left out:** the lessons sweep and reflection questions of the full
  wrap-up (the session's lessons filed into per-skill note files, and questions the user
  reads to catch blind spots) — without them, sessions end clean but nothing is learned;
  the full checklist's recipe file for staging only your own hunks in shared repos (the
  checklist here says to stage by path or leave the file and report it); and a separate,
  lower context stop for helper agents — the warning covers the main session only, and
  the same mechanism with a lower threshold is untested as a second config

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `skills/handoff/SKILL.md` | The seven-step handoff procedure, with the close-out block a successor uses to mark and archive the session it replaces, plus a binding table mapping steps to the Claude desktop app's session tools | Loads when the user asks for a handoff or the warning line prompts one |
| `skills/handoff/WRAPUP.md` | The wrap-up checklist step 1 requires (a cut of a longer one): git state, still-running work, docs and TODOs | Read by step 1 of the skill |
| `skills/handoff/SUPERVISED.md` | The supervised variant: the successor starts under a coordinator — who coordinates, the steps, the supervision block, pre-started standbys, handing the coordinator role on | Read from steps 2 and 4 of the skill when the user wants the next session supervised |
| `hooks/context-warning.js` | On each genuine user prompt, reads the session transcript's last token-usage total and prints the highest warning tier reached | UserPromptSubmit hook, wired by `settings-snippet.json` |
| `hooks/context-tiers.json` | The warning thresholds (absolute tokens) and their lines | Read by `context-warning.js` on every run |
| `hooks/settings-snippet.json` | The settings lines that wire the hook | Merged once into your settings.json |
| `tests/context-warning.test.js` | Pipes fake hook payloads and transcripts into the hook and checks the output | `node --test` from this folder |

## What you must change

| Placeholder | In | Put there |
|---|---|---|
| `<path-to-this-folder>` | `hooks/settings-snippet.json` | The absolute path of the folder you copied `hooks/` into |
| `"at"` values | `hooks/context-tiers.json` | Your own thresholds: one setup's values are shipped (150000 and 200000 against a very large window). Set them in absolute tokens, below where your sessions degrade or auto-compact. If you change them, update the matching strings and totals in `tests/context-warning.test.js` |
| The close-out block | `skills/handoff/SKILL.md`, step 4 | Keep the block; it goes into every successor's start prompt. Put your own host's tool names in its items if you are not on the Claude desktop app. The successor archives the old session if your user's setup allows it; if not, it retitles the old session and tells the user. If your sessions cannot message each other, take the block out and keep only step 7's earlier ending: the old session says it is ready to archive and the user archives it |
| `"[DONE] <its name> - archive me"` | `skills/handoff/SKILL.md`, step 4 block | The title that marks a session as done. Keep it, or put your own marker |
| `/handoff` in the second tier line | `hooks/context-tiers.json` | Keep if you install the skill as `handoff`; else name what the agent should do |
| Skill location | `skills/handoff/` | Copy into `~/.claude/skills/handoff/` (personal) or `<project>/.claude/skills/handoff/` |

## Try it

From this folder: `node --test` (bare — `node --test tests/` with a folder argument
fails on some Node versions) — expect `# tests 9` and `# fail 0` (all 9 pass).
Running the file itself, `node tests/context-warning.test.js`, prints the same
per-case `ok` lines.

In the harness: after wiring the hook, set the first tier's `"at"` to a small value
(say 10000), start a session, send one sizeable prompt; the next user prompt is answered
with a `Context ~NK: start finding a good handoff spot.` line at the top of the turn.
Restore your real values after.

## Take it out

Remove the `UserPromptSubmit` block you merged from `hooks/settings-snippet.json` out of
your settings.json; delete `context-warning.js` and `context-tiers.json` (and
`settings-snippet.json`, if you copied it along) from wherever you copied them, and the
copied `skills/handoff/` folder.

On another tool? Use "Other agents" in the card.
