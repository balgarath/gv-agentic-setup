# Maintenance brief - lessons-pass

Read by `lessons-pass` at the start of every pass on this skill, and
proposed for change at the end. Normal use never loads it. Each line names its
date and source; edits are human-gated. This copy is a sample brief: the
`(<source>, <date>)` tags are placeholders, and your own first pass rewrites
the lines from your user's direction (SKILL.md, The brief).

## What this skill is for

- Keeping every skill useful, usable and efficient, and tuned as it goes,
  from what projects learn. This skill is judged by the same three words, and
  it must not create too much work for the user or for the agent. (the user, `<date>`)
- Skills serve many projects and should one day be shareable with other
  people. The procedure addresses "the person"; the owner's wiring lives in
  `local/`. (the user, `<date>`)
- Creating a skill, or making agents comply with a rule they rationalise
  around, is a different job and not this skill's. (SKILL.md triage, carried forward)
- The scope grew from skills to three target types: a skill, a
  project's setup and the global setup (CLAUDE.md, memory, agents, hooks,
  settings, the `~/.claude` folder), applying current skill and context
  practice to every target, this skill included. Live dead weight is routed
  to the sessions that need it; transcripts are read without asking once the
  user has allowed it. (the user, `<date>`) The every-pass context
  audit of that design became an on-demand tool, and is not in this folder.

## Firm rule vs technique

- Firm: the ladder, stopped at the first step that covers the entry; the
  evidence bar; one approval message before anything is applied; a checkable
  claim re-run before admission; the independent diff read, one read plus
  one fix read; a ledger line for every deleted rule; the net ledger closing
  every pass; firm statements in any skill only for tool facts, version
  traps and broken-output checks. (the user, `<date>`;
  evidence in `references/evidence.md`)
- Notes under the bar are never re-judged; one is dropped after two
  `kept:` lines with `seen` still 1. A provisional entry is never
  dropped that way. (the user, `<date>`)
- A lesson about this skill's own process is a line in
  `references/evidence.md` and enters SKILL.md only through the evidence
  bar. (the user, `<date>`, from the 221-to-320-line growth over six passes)
- Technique: how to brief a reviewer, how to run a pruning probe, how to
  restructure a large skill. Stated with where it worked; no "always".
  (redesign, `<date>`)

## Where things go

- Procedure in SKILL.md, with no tuned number a reference also carries and
  no line cap. Rot checks and structural rules:
  `references/rot-modes.md`. Tags: `references/provenance-tags.md`. The on-demand
  usability review: `references/quality-review.md`.
  Pruning: `references/pruning.md`. Tooling: `references/tooling.md`.
  Where skills live, an optional library layout included:
  `scripts/skill_roots.py`. (redesign, `<date>`)
- `scripts/intake_list.py` is the one intake lister and counter; it replaced
  the bash counter in `session-wrapup`, which calls it with `--counts`.
  (the user, `<date>`)
- Merge logs: the latest only, in INTAKE.md; git holds the older ones.
- The mining and measure scripts live outside the skill
  (`local/wiring.md`); the dropped ledger is
  `~/.claude/lessons-data/dropped-ledger.md`; the due scopes are a cache at
  `~/.claude/lessons-data/pass-due.json`.
- Publishing method: `references/sharing.md`; the owner's addresses stay in
  `local/`.

## Pass notes

- Every run lists every intake entry in chat, every skill plus GLOBAL, via
  `intake_list.py`. (the user, `<date>`)
- A first pass on a skill with no brief is onboarding: draft a brief from the
  skill and from what the current conversation already says about it,
  explain the loop briefly to the person (who may not be the owner), ask only
  about the gaps, then write it. A dispatched agent stops after the draft.
  (the user, `<date>`)
- A pass on this skill does not include `session-wrapup`. The two share only
  the intake entry format, the held marker and `intake_list.py`; a change to
  any of those touches the other skill's one dependent line. (the user,
  `<date>`)
- Passes run on the signals in references/passes.md, never on a calendar;
  the one count signal is about 40 open entries in one intake file for a major pass
  (named on `intake_list.py`'s `total:` line, not written to the due-file). (the user,
  `<date>`)
- Triggering check: run it after any description edit
  (`references/tooling.md`); a failing case
  opens an intake entry and does not block the commit.
- Run `check_values.py` over every skill a pass touched, naming the paths.
- When this skill audits itself, run under the stricter of the old and
  proposed wording.
- Companion agents: none. Its passes run in the session that names them, or
  in dispatched `worker` agents; a pass on this skill may propose one.
