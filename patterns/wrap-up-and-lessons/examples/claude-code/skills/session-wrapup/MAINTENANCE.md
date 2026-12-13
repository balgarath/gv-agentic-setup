# Maintenance brief - session-wrapup

Read by `lessons-pass` at the start of every pass on this skill, and
proposed for change at the end. Normal use never loads it. Each line names its
date and source; edits are human-gated. This copy is a sample brief: the
`(<source>, <date>)` tags are placeholders, and your own first pass rewrites
the lines from your user's direction (`../lessons-pass/SKILL.md`, The brief).

## What this skill is for

- The mandatory end of every session (one line in your standing instructions). It
  is the trigger that feeds every other skill's intake, so it must stay cheap
  enough to run every time without being skipped. (the user, `<date>`)
- Its job with `lessons-pass`: deposit, do not judge. The intake sweep
  walks the session once per skill loaded and once per skill that should
  have been loaded, asks what cost time, what the skill got wrong and what
  was learned that it lacks, and deposits each answer. Asking a session
  afterwards found far more than the old single question did. (the user,
  `<date>`)
- Its own lessons appear only while it runs, so the sweep ends by asking the
  same three questions about the wrapup run and depositing to this skill's
  intake. A pass on this skill reads those entries first. (the user, `<date>`)
- The sweep covers skills. Memory notes and CLAUDE.md rules are handled by
  step 3 (docs and rules), not by intake entries. (redesign default,
  `<date>`; revisit if a wrong memory note costs a session)

## Firm rule vs technique

- Firm: commit only what this session changed, by path, in every repo it
  touched; detect the default branch and check unmerged branches with no
  remote; never push the default branch from a cloud session; never edit a
  skill's reference files during wrapup; never merge an intake during wrapup.
  (SKILL.md, `<date>`; the git steps were re-run in your setup repo)
- Technique: the wording of the five reflection questions and the three
  sweep questions. The `<date>` set replaced the originals because the user
  asked for questions that force a nameable answer; change them again when
  answers come back vague, keep them while answers name things. (the user,
  `<date>`)

## Where things go

- Growth rule (the user, `<date>`): step 1 keeps one line
  per rule; any new how-to goes to `references/shared-repos.md`; SKILL.md stays
  under ~200 lines.
- Steps and the output block: SKILL.md, under ~200 lines. One
  reference file, `references/shared-repos.md`, for git recipes; SKILL.md keeps a
  one-line bullet per rule and points there. (redesign, `<date>`)
- A project's own wrapup steps: that project's
  `.claude/skills/session-wrapup/SKILL.md`, trimmed to project-only steps,
  which step 2 of the global skill runs. A personal skill shadows a project
  skill of the same name, so the copy never runs by itself (DOC, the
  harness's skills docs). (the user, `<date>`)
- The intake counter: `lessons-pass/scripts/intake_list.py --counts`.
  It keys on the dated `## 2...` heading (INTAKE-stub.md) and the
  `**Held <date>:**` marker written by the merge pass. Renaming either
  contract means editing both skills in one commit. (the user, `<date>`)
- Deposit destinations: a personal skill's own INTAKE.md; GLOBAL for plugin
  skills, project skills and findings with no home. (SKILL.md step 4)
- The project's todo file: report N/A when a project has none; wrapup does not
  create it. Your global standing instructions are where that habit is set,
  not here. (redesign default from "keep it cheap", `<date>`)

## Pass notes

- Test set for a pass: the `Wrap-up checklist` blocks in recent transcripts,
  especially FAIL and N/A lines and hand-written qualifiers on PASS lines
  ("mine; other sessions' items left alone"), which show where practice ran
  ahead of the skill. Nearly every recent session ran the checklist; no hook
  enforces it. (audit, `<date>`)
- Every git step must also work, or report N/A with a reason, in
  a repo with no remote. Test git snippets in your setup repo, read-only.
  (audit, `<date>`)
- Deposit volume will rise with the sweep; that is the intent, and the
  triage in `lessons-pass` is what keeps it cheap to merge.
  Watch the intake counts after a few sessions and say so if a skill is
  flagged every week. (redesign, `<date>`)
- The git traps here depend on repo state, not model knowledge, so no pruning
  probe. (audit, `<date>`)
