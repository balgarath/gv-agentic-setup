# Example for Claude Code: a skill that makes you test a rule before and after you write it

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude Code. Read it for the mechanics and the wording. Ask your user before adapting any of it, and build the version that fits them. Where an instruction or message already fits, keep it as written.

- **Harness:** Claude Code
- **Tested as of:** 2026-12-25
- **What was run:** The skill text was rewritten. Earlier runs used the earlier wording and do not cover this text.
  - Rewritten text: runs of the role A brief, read by path from a scratch copy, on a cheaper model. Three runs used the first rewritten text, and two passed all four criteria. Then step 3 of "Design for reach" was edited. Three runs used the edited text, and all three passed. Smaller edits made after these runs have not been run. One baseline run without the skill failed three of four. The details are in the role A file. Apart from that, no part of `SKILL.md` or the two files under `references/` has been run, and it has not been installed and loaded by name.
  - Earlier wording of the skill: a longer predecessor ran in real sessions, loaded by helpers that built skills. A later, shorter wording was read by path, from a scratch copy in an empty folder, by one helper in the role A trial. It was not installed and loaded by name.
  - `evals/behavior/role-a-build-worker.md`: run once each way with this sample task, in Claude Code, with helpers on a cheaper model. With the earlier wording of the skill: all four criteria pass. Without the skill: three of four fail. An earlier run with another sample task, also on earlier wording, passed. One phrase of the brief was reworded after the run. The baseline steps were rewritten after it too, and have not been run as written. Both helpers carried the report rules of the setup and a line against loading other skills about writing skills. One run each way is not a measurement.
  - `evals/behavior/role-b-dispatcher.md`: an earlier wording of the prompt ran once in a headless session, against an earlier wording of the skill, and passed. The present prompt has not been run. In that run the write to the skills folder was denied, and the session wrote to its scratchpad.
  - `instructions-snippet.md`: the original line sat in the instructions of a main session. No run has shown a dispatch that followed it.
  - Pressure scenarios, the wording micro-test and the loophole steps: no run of them is on record in this setup.
- **Runs on:** the files are plain text. The runs above were on one system, and no other was tested. The role B brief uses `git` and the `claude -p` command line.
- **Needs besides this folder:** Claude Code. `git`, only for the check in the role B brief.
- **Left out:** how to choose a skill's name, keywords, layout, flowcharts and code examples (rules for the description stay); a quiz for which skill a request loads (so this copy tests that a rule works when loaded, not that it loads); the research behind the pressure types; the card's table that matches the form of a rule to the failure (the skill gives examples instead); the step that asks the agent how the rule should have been written; a step that pastes shared rules into new agent files; a separate maintenance routine for worn-out skills. An edit to an old skill follows the same steps as a new one, except that the present skill stays loaded in the baseline.
- **Narrower than the card, so follow the card here:** `evals/behavior/README.md` lets a failed criterion open a note for the next edit, but the card says to revise the rule and run again.

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `skills/test-the-rule-first/SKILL.md` | The method: whether a rule is needed, reach table, grading table, baseline run, the rule and its description, the run with the rule, checklist and report | When a request matches its description, or a dispatch names it |
| `skills/test-the-rule-first/references/build-a-test-task.md` | How to match the test to the rule, add pressure when agents gain by skipping the rule, and avoid testing mistakes | Read from `SKILL.md` before you write the task |
| `skills/test-the-rule-first/references/fix-a-failing-rule.md` | Comparing wordings, finding why a run failed, blocking a new excuse, a worked illustration and when a rule holds | Read from `SKILL.md` to set the number of runs, to compare wordings, when a run with the rule fails, or on a new excuse |
| `skills/test-the-rule-first/evals/behavior/README.md` | How the two behaviour tests are run and recorded | You read it before a test run |
| `skills/test-the-rule-first/evals/behavior/role-a-build-worker.md` | Behaviour test for a helper that builds a skill and cannot spawn: the brief, the grading table, recorded results | You dispatch its brief to a fresh `worker` |
| `skills/test-the-rule-first/evals/behavior/role-b-dispatcher.md` | Behaviour test for a main session asked to make a skill: the prompt, the grading table, recorded results | You run its prompt in a fresh top-level session |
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
3. Grade both with the table in that file. The baseline may write only a `SKILL.md`, or also a notes file with test prompts. Expect the run with the skill to write a role table, propose an edit outside the skill file, put scenarios with pass and fail conditions on disk, and report the skill untested.

If the baseline passes too, the skill adds nothing for that role in your setup. That is a result, not an error.

## Take it out

Delete `skills/test-the-rule-first/` from your `.claude/skills/` folder and remove the pasted line from your CLAUDE.md. Nothing else is touched.

On another tool? Use "Other agents" in the card.
