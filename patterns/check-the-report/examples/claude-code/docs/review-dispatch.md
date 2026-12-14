# When and how to dispatch the reviewer

Rules for the session that hands out work. Put them where that session reads its routing rules. `worker` stands for whatever helper agent does your implementation work.

## When

- High-stakes results get don't-trust-the-report verification: `reviewer` reads the actual artifact.
- Plan-driven builds: one fresh `worker` per task with the task's full text pasted; the worker runs the task's own checks. One `reviewer` read over the whole change at the end, covering spec and quality. Add a review after a single task only when the user asks for one.

## Which model

| Review | Dispatch |
|---|---|
| Spec-compliance review | `reviewer` (the cheaper model you name in its frontmatter) |
| Routine code review | `reviewer`, dispatch overrides to a stronger model |
| Deep review: high-stakes or user-facing diffs | `reviewer`, dispatch overrides to your strongest model |

## What the dispatch carries

- The claim (report, diff or artifact) PLUS the original requirement.
- The mode. With no mode the reviewer does spec-compliance and says it defaulted.
- A `reviewer` brief names the one review file to write (or a notes or review folder it may write one file in).

Template:

    Mode: <spec-compliance | quality>
    Requirement (the original text, not your summary of it):
    <requirement>
    Claim (the implementer's report, the diff, or the path of the artifact):
    <claim>
    Where the work is: <where the work is>
    Review file: <review file>

## After the verdict

- The reviewer reports, never fixes. Review findings go to a `worker`.
- APPROVED_WITH_CONCERNS: you decide whether the concerns block.
- NEEDS_CONTEXT: send what it lists, in a fresh dispatch.
- Never retype a hand-back to disk: it puts the same text in your context twice.
- A gate loop (fix, then gates, then commit, then fresh reviewer, up to 3 rounds) that breaks after round 3 without a final fix leaves the last findings unfixed. Plan a follow-up cleanup workflow, or make round N's fix agent run before the break.
