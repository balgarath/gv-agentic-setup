# Example for Claude Code: a wrap-up checklist that deposits lessons, and the pass that folds them in

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude
Code. Read it for the mechanics and the wording. Ask your user before adapting any of it,
and build the version that fits them. Where an instruction or message already fits, keep
it as written.

- **Harness:** Claude Code
- **Tested as of:** 2026-12-10
- **What was run:** none of the cleaned copies in this folder has been run in the
  harness; what ran was an earlier, private version of each. File by file:
  - `skills/session-wrapup/SKILL.md`: earlier private version ran in the harness at the
    end of nearly every session over several weeks; this copy not run.
  - `skills/session-wrapup/INTAKE-stub.md`: earlier private version was copied by real
    wrap-ups to create intake files; this copy not run.
  - `skills/session-wrapup/references/shared-repos.md`: earlier private version's recipes
    were used by real wrap-ups in shared checkouts; this copy not run.
  - `skills/session-wrapup/MAINTENANCE.md`: rewritten from the private file with
    placeholders; not run in this form.
  - `skills/lessons-pass/SKILL.md`: earlier private version ran in the harness on
    real passes (triggered, every-pass and major); this copy not run. Its by-hand routes
    for mining and for the net ledger were written for this folder and have never run.
  - `skills/lessons-pass/references/passes.md`, `rot-modes.md`, `provenance-tags.md`,
    `sharing.md`: earlier private versions were read by real passes; these copies not run.
  - `skills/lessons-pass/references/pruning.md`: earlier private version guided one
    probe; this copy not run.
  - `skills/lessons-pass/references/evidence.md`, `quality-review.md`: earlier
    private versions were read by real passes; these copies not run.
  - `skills/lessons-pass/references/tooling.md`: earlier private version was read by
    real passes; this copy not run. Its by-hand routes (the triggering check, the
    transcript search in the tool review, the concept check) were written for this
    folder and have never run: the earlier version did each through a script that is
    not here.
  - `skills/lessons-pass/MAINTENANCE.md`, `local/wiring.md`: rewritten from the
    private files with placeholders; not run in this form.
  - `skills/lessons-pass/INTAKE.md`, `projects/README.md`: empty stubs; nothing to run.
  - `skills/lessons-pass/scripts/*.py`: earlier private versions ran in the harness
    (the lister at every wrap-up and every pass); these copies run only by the tests in
    `tests/`.
  - `tests/`: run with the command under "Try it".
- **Reads session transcripts:** the `reach` check in
  `skills/lessons-pass/scripts/light_checks.py` reads your stored session transcripts
  (under the harness's projects folder) to count skill loads. It only reads them. Run it
  only if you accept that.
- **Other reads and writes outside this folder** (when you run the scripts yourself, not
  under the tests): `intake_list.py` creates `~/.claude/lessons-data/`, writes
  `pass-due.json` there, and reads the `CLAUDE.md` in the current folder and every
  project folder that `registry.json` names; `light_checks.py` also rewrites rows of
  `pass-due.json` (unless run with `--no-write`) and starts `check_values.py` as a child
  Python program (time limit 40 s); `skill_roots.py` and `check_values.py` read
  `~/.claude/settings.json` and `~/.claude/plugins/known_marketplaces.json`, then walk
  every marketplace repo on disk that those files name. Nothing else is written.
- **Runs on:** any system with git and a recent Python (the checklist's git snippets
  assume a POSIX shell, available in Claude Code's Bash tool on every platform)
- **Needs besides this folder:** Claude Code, git, a recent Python. No other pattern.
  Optional: the public `skill-creator` plugin from the official Claude Code plugin
  marketplace, which `references/tooling.md` describes without naming; nothing in the
  loop needs it. Optional: the public secret scanners gitleaks or trufflehog, named in
  `references/sharing.md`; without them that file's regex scan is used.
- **Left out:** the concept register the original's step 3 names (kept as a conditional
  line; without a register, a rule spanning several files can go stale unnoticed); the
  starting-context audit and transcript mining the original's major passes can call
  (the loop here runs on deposited notes alone); the original's handoff and
  session-supervision companions (replaced by generic "hand to a successor session"
  wording); the mining and measure scripts (SKILL.md gives a by-hand route for each;
  without mining, lessons nobody wrote down are not found); the triggering check's
  script and cases (`references/tooling.md` gives the steps by hand); the tool-use,
  reference-reach, context-audit and concept-coverage scripts
  (`references/tooling.md` says what to do without each and what is lost) and a sheet
  of operating-system traps (without it, find those traps yourself); the major pass's
  check of helpers' report-length caps (without it, a pass does not catch an overlong
  helper report); two inputs of the opening checks, a signal that the tool's version
  changed since the setup's practice notes were checked and a list of rule-file edits
  since the last pass (without them, a tool upgrade does not by itself recommend a heavy
  pass, and the triage reads rule edits from version history by hand); and the live
  tier of the triggering check, which ran one real session per sample request (without
  it, only the quiz form in `references/tooling.md` remains).

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `skills/session-wrapup/SKILL.md` | The end-of-session checklist: git in every touched repo, project steps, docs and TODOs, the intake sweep, intake counts, reflection | Loaded when the user says wrap up / done / close out (skill description), or by a "before ending any session" line in your standing instructions |
| `skills/session-wrapup/INTAKE-stub.md` | Template for a skill's intake file; step 4 copies it the first time a skill gets a deposit | Read by the stub-create command in SKILL.md step 4 |
| `skills/session-wrapup/MAINTENANCE.md` | Sample maintenance brief for the wrap-up skill: its growth rule, firm rules, and the test set a pass uses | Read at the start of a pass on this skill |
| `skills/session-wrapup/references/shared-repos.md` | Git recipes for repos several sessions share: whose-hunk checks, staging one hunk, ride-along commits, worktrees, deploy-on-push remotes | Loaded from SKILL.md step 1 when a repo holds other sessions' work |
| `skills/lessons-pass/SKILL.md` | The lessons pass: targets, the brief, pass sizes, entry shape, the ladder, the evidence bar, the one approval message, apply, diff read, ledgers | Loaded when a pass is due or the user asks for skill or setup maintenance (skill description) |
| `skills/lessons-pass/MAINTENANCE.md` | Sample maintenance brief for this skill: standing direction that only passes read | Read at the start of a pass on this skill |
| `skills/lessons-pass/INTAKE.md` | This skill's own intake file, empty | Appended to by wrap-ups; read by passes |
| `skills/lessons-pass/references/passes.md` | The signals that fire a pass, how a pass starts, who runs which role | Read by the orchestrator before starting a pass |
| `skills/lessons-pass/references/rot-modes.md` | Nine ways a skill rots with the check for each, and the structural rules that prevent them | Read for the rot sweep, the project audit, and when editing any skill |
| `skills/lessons-pass/references/pruning.md` | Policy for retiring a section, and how to run a probe | Read only when a pruning probe is asked for |
| `skills/lessons-pass/references/provenance-tags.md` | The one glossary of evidence tags (TESTED, OBSERVED, ASSERTED and the rest) | Read when a tag is written or questioned |
| `skills/lessons-pass/references/sharing.md` | How to publish a skill without leaking private details | Read only when sharing a skill |
| `skills/lessons-pass/references/evidence.md` | The figures and cases each rule of the pass rests on, one line per rule or process lesson, tagged observed, tested or asserted | Read when a rule is questioned; a pass adds its own process lessons here |
| `skills/lessons-pass/references/tooling.md` | What each script does and what to do without the ones not shipped; the tool review; the concept check; the triggering check; limits of the value guard; how to brief pass workers and the diff reviewer | Read from SKILL.md's on-demand tools table and its apply and diff-read steps |
| `skills/lessons-pass/references/quality-review.md` | The usability review of one skill: six questions, cost rules, who runs it, a one-page template | Read only when a review is asked for |
| `skills/lessons-pass/local/wiring.md` | The owner's wiring, as placeholders: deposit trigger, repo, mining and measure commands, must-survive classes, who answers the approval message | Read by passes where SKILL.md points to it |
| `skills/lessons-pass/projects/README.md` | Stub that keeps the folder for per-project case notes | Never loaded by itself |
| `skills/lessons-pass/scripts/intake_list.py` | Lists or counts every intake entry, works out the due scopes and writes them to `~/.claude/lessons-data/pass-due.json` | Wrap-up step 5 (`--counts`); the start of every pass |
| `skills/lessons-pass/scripts/light_checks.py` | Cheap checks on one scope and a light-or-heavy recommendation | The start of a triggered pass (`--scope`) |
| `skills/lessons-pass/scripts/check_values.py` | Fails when the same tuned value appears in more than one file; also reports control characters and dead pointers | After the apply, on every skill and intake file the pass touched |
| `skills/lessons-pass/scripts/skill_roots.py` | Finds the skill folders; shared by the other scripts | Imported by them |
| `tests/` | Unit tests for the four scripts | By hand, see "Try it" |

## What you must change

| Placeholder | In | Put there |
|---|---|---|
| The wrap-up trigger | your `~/.claude/CLAUDE.md` | One line, e.g.: "Every session runs the `session-wrapup` skill before it ends." The skill files themselves go under `~/.claude/skills/` |
| `<your private remote>`, `<your default branch>`, `<your public noreply address>` | `skills/lessons-pass/local/wiring.md` | Your own values; delete a line that does not apply |
| `<the command of your mining script, or "none: deposits only">`, `<the command of your measure script, or "none: wc table by hand">` | `skills/lessons-pass/local/wiring.md` | The command if you have such a script, else the quoted "none" text; SKILL.md (Inputs, Net ledger) says what a pass does without one |
| `<your wrap-up command>`, `<where you mandate it>`, `<whether a hook runs it, or "none">` | `skills/lessons-pass/local/wiring.md` | The command that ends your sessions, where you require it, and whether a hook runs it |
| `<your config folder, or "none">`, `<the files that belong to the harness and other sessions>`, `<your baselines folder>`, `<your plugins folder>` | `skills/lessons-pass/local/wiring.md` | Your own folders and files; "none" where you have no such folder |
| `<your classes, one per line>`, `<your global row cap>`, `<your project row cap>` | `skills/lessons-pass/local/wiring.md` | Your must-survive classes, and the row caps of your guard tables |
| The must-survive classes | `skills/lessons-pass/local/wiring.md` | Ask your user which kinds of rule must never be cut or left to search |
| `(the user, <date>)`, `(redesign, <date>)`, `(audit, <date>)` | `skills/lessons-pass/MAINTENANCE.md`, `skills/session-wrapup/MAINTENANCE.md` | Your first pass rewrites each line from your user's direction, with the real date and source |
| Model tiers ("a stronger model", "a cheaper model") | `skills/lessons-pass/references/passes.md` | The models you use for judging and for mechanical work |
| The agent types `worker`, `reviewer`, `advisor` (this folder ships none) | `skills/lessons-pass/references/passes.md`, `quality-review.md`, `tooling.md`, `local/wiring.md`, `MAINTENANCE.md` | Your own agent types, or a general-purpose helper agent given the brief: `worker` does the job its brief names (triage, apply, deep-mining read), edits only the files the brief names, and does not commit or start helpers. `reviewer` is a helper with read-only tools, plus writing to the one review file its brief names; it made no edits in this pass, changes nothing it reads, and returns the verdict and that file's path. `advisor` is the strongest model you have, called on escalation only for a design question; it recommends and does not apply. With no way to start helpers: one session does triage and apply, and a fresh session or the user reads the diff |
| `NEW_SHAPE_FROM` (empty) | `skills/lessons-pass/scripts/intake_list.py` | Leave it empty, or an ISO date if you have older entries without `status:` or `kept:` lines; entries dated before it count as old-shape |
| `DEFAULT_SKILLS` (empty) | `skills/lessons-pass/scripts/check_values.py` | The skill names `check_values.py` checks when run with no path; empty means a path is required |
| `GLOBAL_ALWAYS` (`CLAUDE.md`) | `skills/lessons-pass/scripts/light_checks.py` | The files every session loads in your setup, if more than the global `CLAUDE.md` |
| `~/.claude/lessons-data/dropped-ledger.md` | `skills/lessons-pass/SKILL.md` (Dropped ledger) | Where your dropped ledger lives; create it empty on the first pass that deletes a rule |

## Try it

From this folder:

```
python -m unittest discover -s tests
```

Expect every test to pass ("OK" on the last line).

Then, in Claude Code with both skill folders copied under `~/.claude/skills/`: end a
scratch session with "wrap up" and expect the "Wrap-up checklist" block and at least one
entry in a skill's `INTAKE.md`. Start a new session and say "pass due": expect the full
entry list from `intake_list.py` in the chat first, later one approval message ending in
"Reply go to take every recommendation, or name the rows to change.", and no file
changed before you reply.

## Take it out

Delete `skills/session-wrapup/` and `skills/lessons-pass/` from `~/.claude/skills/`,
remove the wrap-up trigger line from your `~/.claude/CLAUDE.md`, and delete any
`INTAKE.md` files the sweep created in other skills' folders (or keep them; they are
plain notes).

On another tool? Use "Other agents" in the card.
