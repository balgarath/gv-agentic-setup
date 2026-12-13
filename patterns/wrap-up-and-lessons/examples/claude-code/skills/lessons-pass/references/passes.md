# Passes: what fires one, and who runs it

Kept out of SKILL.md (Pass sizes): in a pilot the
triage worker used neither table; the orchestrator (the session that talks to
the user and hands the pass's steps to helper agents) reads this file before
starting a pass.

## Signals

| Signal | Fires |
|---|---|
| 5 provisional entries in a project, or its CLAUDE.md +20% chars over baseline | Triggered pass on that project |
| Any provisional entry against a global always-loaded file | Triggered pass on global (a session cannot make the equal cut itself) |
| 5 actionable entries on one skill | Triggered pass on that skill |
| A project milestone ships (check by hand: no script sees it) | Triggered pass on that project, even under threshold |
| About 40 open entries in one intake file (`intake_list.py` names that file on its `total:` line; nothing goes into the due-file), or the user calls it | Major pass |
| The user repeats themselves | Not a pass: an intake entry with `recurrence_of`, written that turn |
| Calendar, session count, wrapup, handoff | Never. Wrapup and handoff are where signals are detected |

The 5, +20% and 15 are guesses, re-set after three triggered passes from their own numbers. The code
computes the 15: a due scope with more than 15 actionable entries gets size `major` in the due-file,
and `light_checks.py` then recommends heavy.

Old-shape entries (dated before the entry-shape cutoff `NEW_SHAPE_FROM` in `scripts/intake_list.py`, empty as shipped, so every dated entry counts as new-shape until you set an ISO date) are never
actionable and fire no signal. `light_checks.py` prints them as "old-shape
backlog: N open (T tool facts)" and recommends heavy, an every-pass, when N
is over 15 or T is 5 or more. Added after a loop comparison:
light_checks said "0 actionable" on a skill while it shipped a stale
value.
A note an every-pass keeps gets a `kept: <date>` line and leaves the backlog.

## Starting a pass

`intake_list.py` computes the signals on every run and writes the due scopes
to `~/.claude/lessons-data/pass-due.json`; wrapup names them and the handoff brief (the note a
session writes for the session that succeeds it) carries them. A triggered pass opens with `scripts/light_checks.py --scope
<scope>`; before the triage worker starts, the orchestrator asks the user light
or heavy (scope, why due, the check lines, the recommendation). Heavy adds the
on-demand audits the checks name. The next session then dispatches the triage
in the background and shows the approval message at a natural pause; a
wrapping session never runs a pass. Nothing actionable: no message.

## Who runs a pass

| Role | Triggered: three helpers (agents that do not start helpers of their own) in sequence | Major: its own top-level session, started in the setup folder it maintains (in one setup, `~/.claude`) |
|---|---|---|
| Runs it, writes the approval message | Triage `worker`, a stronger model, loads this skill; returns the message plus the triage file path | That session's main thread; it speaks to the user directly |
| Deep-mining readers | none | `worker` x N in parallel, a cheaper model |
| Hiring read | none | `reviewer`, fresh, a stronger model (the strongest only if the user asks) |
| Ladder triage | the triage worker | `worker` per target batch, a stronger model |
| Apply, after the user's go | `worker`, a cheaper model; the exact text is in the triage file | `worker`, a cheaper model |
| Diff read | `reviewer`, a cheaper model, given the approved table and the pre-apply copy | `reviewer`, a cheaper model; a stronger model on must-survive files |
| A design question | Triage stops and returns "needs the advisor on <question>" | `advisor`, on escalation only |

`worker`, `reviewer` and `advisor` are agent types of one setup. The
example's `README.md` (What you must change) says what each must be able to
do, and what to do in a tool without helper agents.
