# Example for Claude Code: a skill that makes you test a rule before and after you write it

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude Code. Read it for the mechanics and the wording. Ask your user before adapting any of it, and build the version that fits them. Where an instruction or message already fits, keep it as written.

**Credit.** The skill is adapted from the skill about writing skills in Superpowers by Jesse Vincent (obra/superpowers, MIT licence). The licence text is in `skills/test-the-rule-first/LICENSE.txt` and must stay with the skill. Most of the wording is upstream's. Added on top of it: the sections "Design for reach" and "Writing the Description" in `SKILL.md`, the sentence about audit-driven edits in its overview, the note on edits under the Iron Law, the sentence about a baseline that can read the design note in the testing reference, short notes that explain a term, say when a step does not apply (such as "(leave it out if there is no sibling skill)"), point to another section or say which results are upstream's, four checklist lines (reach table, behaviour test per role, copy source or gate, behaviour tests re-run), everything under `evals/`, and `instructions-snippet.md`.

- **Harness:** Claude Code
- **Tested as of:** 2026-12-24
- **What was run:** file by file:
  - `skills/test-the-rule-first/SKILL.md` and the two files under `references/`: the original, longer skill ran in real sessions, loaded by helpers that built skills. This copy is a cut of it. It was read by path, from a scratch copy in an empty folder, by one helper in the trial below. Parts of the text have changed since that trial: the description section, some checklist lines and the short notes. It has not been installed and loaded by name.
  - `evals/behavior/role-a-build-worker.md`: run once each way with this sample task, in Claude Code, with helpers on a cheaper model. With the skill: all four criteria pass. Without it: three of four fail. The file records both, and an earlier run with another sample task. One phrase of the brief was reworded after the run. The baseline steps were rewritten after it too, and have not been run as written. One run each is not a measurement.
  - `evals/behavior/role-b-dispatcher.md`: an earlier wording of the prompt ran once in a headless session and passed. This copy has not been run. In that run the write to the skills folder was denied, and the session wrote to its scratchpad.
  - `instructions-snippet.md`: the original line sat in the instructions of a main session. No run has shown a dispatch that followed it.
  - The pressure scenarios, the wording micro-test and the loophole steps in the skill are upstream's method. No run of them is on record in the setup this copy comes from.
- **Runs on:** the files are plain text. The runs above were on one system, and no other was tested. The role B brief uses `git` and the `claude -p` command line.
- **Needs besides this folder:** Claude Code. `git`, only for the check in the role B brief.
- **Left out:** the parts of the original about a skill's name, keywords, layout, flowcharts and code examples (the core rules for the description stay), and its quiz for which skill a request loads (so this copy tests that a rule works when loaded, not that it loads). The upstream page on the research behind the pressure types. An upstream test plan that compares four wordings of one instruction. A step that pastes shared rules from a register into new agent files. The routing of a worn-out skill to a separate maintenance skill; here an edit to an old skill follows the same steps as a new one, except that the present skill stays loaded in the baseline. The money figure in one sample scenario, reworded to say that money is being lost.
- **Narrower than the card, so follow the card here:** "Delete it" in `SKILL.md` means only the draft of the new skill you are building now, never a file of your user's without their yes. `evals/behavior/README.md` lets a failed criterion open a note for the next edit, but the card says to revise the rule and run again. This folder takes one passing baseline as the answer, but the card repeats it when your user has seen the mistake many times.

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `skills/test-the-rule-first/SKILL.md` | The method: role table, baseline run, shortest rule, run again, close loopholes, a checklist, and who runs the tests | When a request matches its description, or a dispatch names it |
| `skills/test-the-rule-first/references/testing-skills-with-subagents.md` | How to write pressure scenarios, close loopholes and test each type of skill | Read from `SKILL.md` before writing scenarios |
| `skills/test-the-rule-first/references/bulletproofing.md` | Forms for a rule that agents know and skip: closed loopholes, excuse table, red flags | Read from `SKILL.md` when the baseline failure is a discipline failure |
| `skills/test-the-rule-first/evals/behavior/README.md` | How the two behaviour tests are run and recorded | You read it before a test run |
| `skills/test-the-rule-first/evals/behavior/role-a-build-worker.md` | Behaviour test for a helper that builds a skill and cannot spawn: the brief, the grading table, recorded results | You dispatch its brief to a fresh `worker` |
| `skills/test-the-rule-first/evals/behavior/role-b-dispatcher.md` | Behaviour test for a main session asked to make a skill: the prompt, the grading table, recorded results | You run its prompt in a fresh top-level session |
| `skills/test-the-rule-first/LICENSE.txt` | The MIT licence of the upstream skill | Never loaded. Keep it with the skill |
| `instructions-snippet.md` | One line that makes a dispatching session name the skill and say who runs the tests | You paste it into your CLAUDE.md |

## What you must change

| Placeholder | In | Put there |
|---|---|---|
| `<SCRATCH>` | `role-a-build-worker.md` | An empty folder outside your `.claude` folder and outside this skill |
| `<path to this skill>` | `role-a-build-worker.md` | Where you put the skill, if the helper cannot load it by name |
| `<config-folder>` | `role-b-dispatcher.md` | The `.claude` folder in your home folder. If it is not a git repo, skip the two `git` checks |
| `worker` | both briefs, `instructions-snippet.md`, `SKILL.md` | The name of your implementing helper. This folder does not ship one. If you have none, use any general helper that can write files: the role A brief itself says not to spawn agents. That swap has not been run |
| The firmware notes in both briefs | both briefs | Keep them for a first trial. For a real test, use a task from your own work |
| `MAINTENANCE.md` | `SKILL.md`, `role-a-build-worker.md` | Any notes file you keep next to a skill. Build notes will do |

To install: copy `skills/test-the-rule-first/` into `.claude/skills/` of your project or of your home folder, and paste the line from `instructions-snippet.md` into your CLAUDE.md. Two things to know first:

- Run the role A baseline before you install. An installed skill can load by its description, and then the baseline is not a baseline. If it is installed already, `role-a-build-worker.md` says how to take it out for the run.
- The role B test needs the home-folder install, with the line in your global CLAUDE.md. It starts in an empty folder outside any project, where a project install is not loaded.

## Try it

There is no code, so there is no test command. Run the role A test:

1. Make two empty scratch folders, one for each run.
2. Dispatch the brief in `evals/behavior/role-a-build-worker.md` to a fresh `worker`: first as the baseline the file describes, with the skill not installed, then as written.
3. Grade both with the table in that file. Expect the baseline to write only a `SKILL.md`. Expect the run with the skill to write a role table, propose an edit outside the skill file, put scenarios with pass and fail conditions on disk, and report the skill untested.

If the baseline passes too, the skill adds nothing for that role in your setup. That is a result, not an error.

## Take it out

Delete `skills/test-the-rule-first/` from your `.claude/skills/` folder and remove the pasted line from your CLAUDE.md. Nothing else is touched.

On another tool? Use "Other agents" in the card.
