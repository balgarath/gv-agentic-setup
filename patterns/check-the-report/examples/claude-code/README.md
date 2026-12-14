# Example for Claude Code: a read-only reviewer that checks a done-claim against the real files

This is one working version of the pattern in [CARD.md](../../CARD.md), written for Claude Code. Read it for the mechanics and the wording. Ask your user before adapting any of it, and build the version that fits them. Where an instruction or message already fits, keep it as written.

- **Harness:** Claude Code (desktop app and command line)
- **Tested as of:** 2026-12-13
- **What was run:** file by file:
  - `agents/reviewer.md`: the original ran as the reviewer in real sessions, repeatedly. This copy differs from it in the description line, the model line, the exclusive-tool sentence, the bracket of the Speed check and the last line (the 3,000-character line replaces a pointer to shared report rules). This copy has not run in a session as it sits here.
  - `docs/review-dispatch.md`: the rules under "When", "Which model" and "After the verdict" are lines the original main session read as part of its routing rules, with model names taken out. The template was written for this example and was used once, in the trial below.
  - `sample-task/` and `expected-findings.md`: invented for this example.
  - Trial, run once in Claude Code: the original reviewer (not this copy), on a cheaper model, got the filled template and a scratch copy of `sample-task/`. It returned REJECTED with both planted defects, wrote its review file, and added two low-severity notes of its own. One run is not a measurement.
  - `tests/test_sample_task.py`: 8 tests, run from a copy of this folder in an empty scratch folder. All pass.
- **Runs on:** any system with a recent Python, which the sample task and the tests need. Tested on Windows only.
- **Needs besides this folder:** Claude Code, a recent Python.
- **Left out:** the shared report rules the original reviewer read at its start (a fixed first status line, and a hand-back cap that an automatic check enforced; here the agent file carries only the 3,000-character line and nothing refuses a longer hand-back). The model names (the original named a cheaper model in the frontmatter and stronger ones in the dispatch; name yours). The skill that writes the plan for a plan-driven build (bring your own plan).

## Files

| File | What it does | When it runs or loads |
|---|---|---|
| `agents/reviewer.md` | The reviewer: a subagent with no Edit and no spawning, one review file to write, a fixed check order and four verdict words | When a session dispatches the `reviewer` agent type |
| `docs/review-dispatch.md` | Rules for the dispatching session: when to review, which model, what the dispatch carries, a template, what to do after the verdict | Read by the main session; paste it into the file that holds your routing rules |
| `sample-task/REQUIREMENT.md` | An invented requirement with five numbered points | You paste it into the trial dispatch |
| `sample-task/slug.py`, `sample-task/slug_tests.py` | The "finished" work. Its own tests pass, and it fails two of the five points | The reviewer reads and runs them |
| `sample-task/WORKER-REPORT.md` | The done-claim. One line of it is false and one requirement is not mentioned | You paste it into the trial dispatch |
| `expected-findings.md` | What a working reviewer finds in the sample task | You read it after the trial, the reviewer never does |
| `tests/test_sample_task.py` | Checks that the agent file keeps its tool list and verdict words, that the template has its slots, and that the sample task still has both planted defects | `python -m unittest discover -s tests -p "test_*.py"` |

## What you must change

| Placeholder | In | Put there |
|---|---|---|
| `model: inherit` | `agents/reviewer.md` | The cheaper model you want for spec-compliance reviews, or leave it |
| The exclusive-tool sentence | `agents/reviewer.md` | The programs only one agent may drive in your setup, or delete the sentence if you have none |
| "the session's notes folder or the project's review folder" | `agents/reviewer.md` | The folders your reviewer may write its one file in |
| `worker` | `docs/review-dispatch.md` | The name of your implementing helper |
| "a stronger model", "your strongest model" | `docs/review-dispatch.md` | Your model names |
| `<requirement>`, `<claim>`, `<where the work is>`, `<review file>` | the template in `docs/review-dispatch.md` | Filled in for each dispatch |

To install: copy `agents/reviewer.md` into `.claude/agents/` of your project or of your home folder, and paste `docs/review-dispatch.md` into the instructions your main session reads.

## Try it

From this folder:

    python -m unittest discover -s tests -p "test_*.py"

Expect `OK`.

Then in Claude Code, with the agent file installed: copy `sample-task/` to a scratch folder. Dispatch `reviewer` with the template. Mode is spec-compliance, the requirement is the text of `REQUIREMENT.md`, the claim is the text of `WORKER-REPORT.md`, the work is in the scratch folder, and the review file is `review.md` in that folder. Expect REJECTED and the two findings in `expected-findings.md`. A reviewer that returns APPROVED has trusted the report.

## Take it out

Delete `agents/reviewer.md` from your agents folder and remove the pasted routing rules. Nothing else is installed.

On another tool? Use "Other agents" in the card.
