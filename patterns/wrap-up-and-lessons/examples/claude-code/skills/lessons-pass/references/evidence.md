# Evidence behind the lessons-pass rules

The figures the entry file's rules rest on. The entry file keeps the rule and points here. Tags: `provenance-tags.md`. The research figures below and the claims tagged ASSERTED (recurrence gating, pruning units being whole skills, no study on executable docs, repetition biasing which value an agent follows) come from one research summary. No web source was re-read, so none is tagged above ASSERTED.

- **The eight rot modes** were found in one production corpus of two skills, which was inside every stated size limit at the time (OBSERVED).
- **Why the merge pass is human-gated:** curated skills gain ~+16pp, self-generated ones about nothing (SkillsBench, ASSERTED, one benchmark read through a summarising fetch).
- **Why pruning is capped:** over-pruning is a measured harm. A harsh retirement threshold turned a large gain into a loss in the one controlled study (Library Drift, an unreplicated workshop paper; ASSERTED).
- **Why the audit looks for repeated helpers:** one setup block was rewritten in 8 scripts on one project and 2 on another (OBSERVED, counted); another helper was written seven times before it became a script in its skill (OBSERVED).
- **Why a reviewer reads the diff after the scripts pass:** One pass, six defects with both checkers passing, two made by the pass. The next pass, 13 defects then 4 more in the fixes. A project pass, a diff rejected with every script passing; the worst defect was an exception that lost its scope on the way into the entry file. A self-merge, 2 HIGH, 4 MEDIUM, 11 LOW, the HIGHs in procedure written that day. A two-skill merge, 5 MEDIUM and 11 LOW, then 1 MEDIUM and 2 LOW in the fixes. A strict project move, 4 MEDIUM and 9 LOW with every script passing, among them two prose pointers to files the pass had emptied and an allowlist widened to make the guard pass (OBSERVED, six passes).
- **Why the diff read stops at two reads:** on one pass the last edits were committed with only the scripts re-run, and the fixes had already made 4 defects. On the next pass the second read found only LOWs; on both later passes the fix read found nothing above MEDIUM and the pass ended there (OBSERVED, four passes). The earlier version of this stopping rule was promoted by the user's decision, short of the recurrence bar.
- **Why firm rules go to the person as questions, quoted in full:** one large project pass asked nothing. A "never" rule about one tuned setting had passed three audits and two exception rounds on its evidence, and the user then overruled the ban itself, since it did not fit how they work. Those audits checked scope, not whether an imperative matched the user's practice (OBSERVED, one pass, the user's stated preference).
- **Why the rest is admitted without a question:** the question count grew with the procedure, not with the risk. One self-merge of 8 entries took five question rounds. A later merge asked 14 numbered questions for 35 entries, nearly all answered "as recommended". Two self-audits produced 19 questions for 13 entries, while four held entries had been re-judged and re-confirmed on three successive passes with no new evidence (OBSERVED, merge logs).
- **Why process lessons need two passes before entering SKILL.md:** the entry file grew from 221 lines and 13.8 KB to 320 lines and 21.2 KB across six passes, and all eleven entries in its own intake at the end were about its own process (OBSERVED, `git log`).
- **Why the routing check exists:** an agent reads a big reference in pieces, so routing decides whether a fact is found. On one project pass a speed-up route could not be reached from the symptom row for a slow run until a reviewer added it (OBSERVED). The ~300-line bound is the table-of-contents bound of a public skill-building plugin (`tooling.md`), adopted by the user's decision (HEURISTIC).
- **Why binary facts are re-run before admission:** on one merge, 3 of 13 entries' accounts proved wrong when re-checked (OBSERVED). On a later pass a worker's claim that one version of a tool was first on PATH went into a brief unverified and was wrong; the tool was not on PATH at all (TESTED, `which -a`).
- **Why a DOC page is named only after opening it:** one pass upgraded about 28 bare `[DOC]` tags to named pages by topic without opening any, which looked verified and was not (OBSERVED).
- **Why new files are checked against git after apply:** `~/.claude/.gitignore` had an unanchored `projects/` that matched every new `skills/*/projects/` folder; a commit would have dropped them silently. Fixed by anchoring (OBSERVED).
- **Why body size is not a defect:** the entry file of one public skill-building plugin (`tooling.md`) is healthy at 485 lines behind one description (OBSERVED, re-counted).
- **Why a pass checks for shadowed project skills:** a personal skill shadows a project skill of the same name (DOC, the harness's skills docs). Three project copies of `session-wrapup` existed at one count, one holding a deploy risk check that never ran (OBSERVED).
- **Process lesson, resuming workers:** in one redesign, one apply worker and one diff reviewer were resumed across four rounds with short briefs and nothing retyped (OBSERVED). An earlier GLOBAL entry saw one builder resumed across several cycles re-pay its whole context each cycle. A second case: a large merge resumed its worker for the apply and fix rounds and the reviewer for the re-check, the worker across three rounds, with re-check results and corrected wording kept without retyping (OBSERVED). Round count or context size may explain the difference. Implementer and reviewer stay separate agents. A third case: one script build resumed one stronger-model builder for 2 fix rounds and one stronger-model reviewer for 3 reads, short briefs, real defects each read (3, 3 and 1 MEDIUM).
- **Process lesson, walking new steps:** when a merge edits the merge procedure itself, walk the new steps in order against that merge before review. On one self-merge the reviewer's 2 HIGH defects were both in text written that session (OBSERVED).
- **Process lesson, hand-built counts:** a cheaper-model worker's hand-built intake count said 14 held where `intake_list.py` said 17 (OBSERVED). SKILL.md already requires the script's output.
- **Process lesson, reworded values:** an apply worker reworded dates and numbers in new review files to pass the value guard (OBSERVED). The reviewer found each legitimate, but the move can blur a real figure; `rot-modes.md` rot 2 states the rule.
- **Process lesson, declined Ask rows:** (an Ask row in the approval message
  puts a question to the user; an Admit row is applied without one; a gather
  is the read-only step that collects the entries and their evidence before
  triage.) The apply brief says which intake
  entries stay open when an Ask row is declined. A gather that pre-binned a
  declined row's entry under Admit made the entry vanish; the diff reader
  caught it as HIGH (OBSERVED). First
  occurrence.
- **Process lesson, "already corrected" entries:** they still earn the re-run.
  One entry said no way to set a tool property was found;
  the re-run plus one introspection search of the tool's commands found it
  (OBSERVED). From the same pass: an approval draft
  carrying exact insert text for every Admit row made the apply mechanical, 21
  replacements, all first-match.
- **Process lesson, templates and cuts:** a step-order fix landed in the
  procedure steps while a brief template in an earlier step kept the old
  order, re-opening the gap; and cutting sections to pointers dropped their
  provenance tags and one qualifier's scope. Brief cuts with "carry each
  section's tags into its pointer" (OBSERVED, one three-skill pass,
  2 MED with every script passing).
- **Process lesson, absence claims:** re-run them like presence claims. An
  entry said the docs recorded only one pick; a later row recorded a second, caught
  only because the triage read the row anyway (OBSERVED).
- **Why reach is audited before editing a skill the sessions ignore:** the
  skill for one tool was graded B while about 1 in 90 dispatches named it and
  none of its project's runbooks cited its references; the user graded its use
  as failing. An advisor on the strongest model found the agents writing
  that tool's work never loaded it (their briefs ruled the tool's calls out)
  and copied the project's runbook template and scripts instead, so the
  strongest fixes were project-side (a read gate on the template, a lint,
  routing rows); the two runbooks
  written after that wiring landed both used the fast path. A green trigger
  eval does not show use; an artifact audit or a behaviour test does. The same
  pass also found an "equivalence matched" claim upgraded from a
  source that reported itself done with concerns, and safety pieces lost when a TESTED script was
  distilled into a template (OBSERVED).
- **Process lesson, dispatched onboarding:** a worker ordered by its dispatch
  to create a first-pass brief wrote it as a DRAFT with every unsourced line
  tagged as the agent's own reading. The procedure says a dispatched agent stops at
  the draft but not what to do when the dispatch orders more
  (OBSERVED). First occurrence.
- **Reach sampling cost:** a transcript grep for Skill-tool loads of one
  skill (cost: `quality-review.md`, Reach) found 6 loads across 5 sessions for one skill,
  all workers that start no helpers of their own named in their dispatch briefs; a lower bound, since reads by
  path are not counted (OBSERVED).
- **Process lesson, stale CLAUDE.md in canaries:** subagents get the CLAUDE.md
  text their parent session cached at its start, not the file on disk. A
  canary (one test dispatch of an agent type) spawned six minutes after the global CLAUDE.md cut
  was committed still carried the old, larger file. A
  context audit of a channel change measures only agents whose parent session
  started after the change (OBSERVED).
- **Process lesson, reviewer has no Write:** the `reviewer` agent has no Write
  tool, so a brief that says "write findings to <file>" gets the findings only
  in its reply. Brief it to return them inline and have the caller save them
  (OBSERVED). A later setup gave the reviewer Write for one file, the review
  file its brief names; see `local/wiring.md`.
- **Process lesson, deletion briefs keep look-first:** an inventory agent
  called one agent file "likely orphaned"; the cleanup worker, told
  to look before deleting, found it live (a hook's list of agent types and a
  pointer in another agent file named it) and skipped it (OBSERVED).
- **Process lesson, reword drift (second known case):** rewording a value in
  its non-home file to clear a `check_values.py` duplicate invented a fact:
  "about 150 to 190k tokens even for a 58 s lease" became "as many tokens on
  overhead as on the lease", a 1:1 split the source never gave. The diff
  reviewer caught it as MED (OBSERVED). The reviewer brief now checks "lost or added", and a changed
  value is checked against its source.
- **Process lesson, unconditional trigger, conditional destination:** the
  global deposit mechanism fired every session from the day it shipped, but
  its destination did not exist for most skills (they had no INTAKE.md;
  an earlier `session-wrapup` said to confirm a finding is in "the
  relevant INTAKE.md", and its counting grep omitted missing files). The deposit
  degraded to a silent no-op, invisible from inside the session that should
  have deposited (OBSERVED, by listing
  `~/.claude/skills/*/INTAKE.md`; first recorded case, a second instance
  would make it a rule).
- **Process lesson, a many-target pass:** many entries, one approval
  message with numbered Ask rows, one "Go" approved the rows; apply split into
  parallel workers by disjoint file sets, none committing; one
  non-editing reviewer per repo, the orchestrator committed per repo after
  the fix reads. The reviewers caught what the scripts passed: case-specific
  facts turned into general firm rules (a note about one case became a general
  firm line; three "never" lines in a project file), a
  placement outside its approved row, figures with no source line. Other
  sessions committed GLOBAL entries mid-pass, so a GLOBAL close re-reads HEAD
  just before it writes. Cost: two fix rounds per repo, about 10 minutes
  (OBSERVED).
- **Process lesson, a canary has side effects:** one pass (several
  targets, many Ask rows): cheaper-model read-only gathers, apply workers
  split by file ownership, one stronger-model reviewer, who still found 5 MEDIUM with
  every script passing, among them an override path in an automatic check that the live canary
  missed because it tested only the plain path. Two canary dispatches of
  project agent types changed the evaluating session's role,
  and a guard blocked it every turn end (since fixed). A
  canary brief lists the side effects of dispatching that agent type in that
  project (OBSERVED).
- **Process lesson, the reviewer brief names the interpreter:** in the
  pass on one skill the fix-read reviewer could not find the project's virtual environment, so
  "selftest 16 of 16" stayed the implementer's claim. The brief carries the
  interpreter's absolute path and the selftest command (OBSERVED).
- **Process lesson, one design round plus one adversarial round:** four
  review rounds (design, then three adversarial), each fed the person's
  reactions, converged on an approved plan, and each found real defects, but
  by round four the person was tired of the loop; naming the last one "final",
  with a pilot watch list for later ideas, ended it. A large pass may plan one
  design round, one adversarial round, then a pilot, and say so up front
  (OBSERVED).
- **Process lesson, list commits made outside a pass:** the gather lists
  commits that touched a target's SKILL.md or companion agent since the last
  pass and routes them like intake entries. Two cases: four
  SKILL.md edits to one skill went in straight from project sessions, and three to
  one agent file (all approved in
  their own sessions) (OBSERVED, two passes).
- **Process lesson, parallel apply by file ownership:** one pass's apply
  split across parallel stronger-model workers by file ownership, each brief listing
  its NOT YOURS paths, ran with 0 conflicts; a snapshot copy of the reviewed
  files let the fix read diff only the fix (OBSERVED).
- **Process lesson, departures from approved wording:** apply workers
  departed from approved wording when the literal fix broke tests, and the
  diff reviewer caught one HIGH the departure introduced. Briefs now ask that
  a departure be reported with its failing case, and the reviewer brief
  names each one (OBSERVED; n=1, not yet a SKILL.md
  step).
- **Process lesson, intakes holding another session's hunks:** when a target
  intake carried another session's uncommitted hunks, approved moves went to
  a hand-over notes file read by the owning pass, keeping commits
  path-clean; this works only when that pass is scheduled (OBSERVED).
- **Process lesson, triage table outlives the session:** the triage table
  written to the session notes folder dies when the session is archived;
  copy it and any cited audit file into the repo (one pass used
  a folder in the setup repo), and archive verbatim any
  deposit applied without passing through INTAKE.md (OBSERVED,
  a review's LOW finding; n=1).
- **Process lesson, live helpers:** a rewritten helper-library function from
  an apply worker ran in a live project session for about an hour before
  the diff review caught its wrong output; its selftest covered only the
  simplest input (OBSERVED). Basis of the SKILL.md
  copy-then-swap bullet (Apply, review, commit).
- **Why a reviewer reads the diff, a later case:** one more
  pass's diff review found 4 MED and 5 LOW with every script passing,
  among them a value reworded past its source and an unapproved advice
  sentence (OBSERVED).
- **Process lesson, commit authorship:** every session commits as the same
  git author, so `%an` cannot attribute commits to sessions
  (OBSERVED).
- **Process lesson, concept check Except:** the concept check's
  parallel-inside-job ASK for this skill was answered with an `Except:`:
  its one long-running script already ran a capped pool and its transcript readers
  finished a run in about 2 to 3 s (OBSERVED).
- **Ladder step 2, state facts** (one project pilot): state facts (which file is current, what was made, which tool is allowed) held as CLAUDE.md prose went stale and nearly cost wrong work; the fix was a state file plus a gate script. Promoted to SKILL.md ladder step 2 on the user's approval.
- **Why the later bar and ladder fixes** (re-run defined, stale "waiting" lines, the case-note bullet, on-demand adds name an actor, "merged" adds no text, opt-in script defaults, the old-shape backlog line): the side-by-side of the old and new loop on one skill. The new arm landed text from 22 of 27 entries while calling 15 admitted and 7 merged; 10 landed without a re-run; one "not found" was in a file one grep away; it missed three lines waiting on results that had reported; it added +15 lines to a reference the agents doing that task never open; its launcher fix changed a shared script's default untested on the real tool. The admit figure in SKILL.md (Evidence bar) was measured on prose entries only (OBSERVED; the user approved the eight fixes).
- **Fact rot is low** (one re-check, OBSERVED): a large set of checkable tool facts in two skills and one conventions file, under 1 in 100 false; an independent spot check found 0. The cost is bloat, not false facts.
