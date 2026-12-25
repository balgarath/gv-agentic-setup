---
name: test-the-rule-first
description: "Use when creating a new skill (project skill or agent file included) or turning a lesson or repeated explanation into one; when checking a skill is actually loaded and used by the agents that need it; when agents keep ignoring a rule. Triggers: \"make a skill\", \"write a skill for\", \"turn this into a skill\", \"nobody uses the skill\", \"agents ignore this\", \"baseline test\", \"pressure test\"."
---

# Test the Rule First

Adapted from the skill about writing skills in Superpowers by Jesse Vincent (obra/superpowers, MIT licence). This is a cut of it for one job: testing a rule before and after you write it. The licence text is in LICENSE.txt in this folder.

## Overview

**Writing skills IS Test-Driven Development applied to process documentation.**

An audit-driven edit meets the Iron Law below when its audit (the project's real
mistakes, checked against the skill as it stands) runs before any edit: those
mistakes are the failing test.

You write test cases (pressure scenarios with subagents), watch them fail (baseline behavior), write the skill (documentation), watch tests pass (agents comply), and refactor (close loopholes).

**Core principle:** If you didn't watch an agent fail without the skill, you don't know if the skill teaches the right thing.

Pairs well with a test-driven-development skill if one is installed; the cycle is restated below.

## What is a Skill?

A **skill** is a reference guide for proven techniques, patterns, or tools. Skills help future agents find and apply effective approaches.

**Skills are:** Reusable techniques, patterns, tools, reference guides

**Skills are NOT:** Narratives about how you solved a problem once

## TDD Mapping for Skills

| TDD Concept | Skill Creation |
|-------------|----------------|
| **Test case** | Pressure scenario with subagent |
| **Production code** | Skill document (SKILL.md) |
| **Test fails (RED)** | Agent violates rule without skill (baseline) |
| **Test passes (GREEN)** | Agent complies with skill present |
| **Refactor** | Close loopholes while maintaining compliance |
| **Write test first** | Run baseline scenario BEFORE writing skill |
| **Watch it fail** | Document exact rationalizations agent uses |
| **Minimal code** | Write skill addressing those specific violations |
| **Watch it pass** | Verify agent now complies |
| **Refactor cycle** | Find new rationalizations → plug → re-verify |

The entire skill creation process follows RED-GREEN-REFACTOR.

## When to Create a Skill

**Create when:**
- Technique wasn't intuitively obvious to you
- You'd reference this again across projects
- Pattern applies broadly (not project-specific)
- Others would benefit

**Don't create for:**
- One-off solutions
- Standard practices well-documented elsewhere
- Project-specific conventions (put in your instructions file)
- Mechanical constraints (if it's enforceable with regex/validation, automate it—save documentation for judgment calls)

## Design for reach (before the baseline test)

A skill can be right in every line and still fail, because it loads in the
wrong session or loads where nobody can act on it. Before the baseline
test, fill in one row per role in the skill's MAINTENANCE.md (or the build
notes):

| Role | Calls the tool itself? | How it loads the skill | What it copies if it does not | Where the key technique must also live |
|---|---|---|---|---|

1. List every role whose work the skill should change. Include roles that
   never call the tool: agents that write briefs, runbooks, templates or
   harnesses for others to run, and the session that dispatches them.
2. For each role, name its load route: trigger words that role would type,
   a routing row in the project's CLAUDE.md, or a dispatch brief that names
   the file by path. A role told "no X calls" will not load a skill
   described as driving X, so give it a route that does not depend on the
   description.
3. For each role, name what it copies when it skips the skill: a project
   template, a script, the last job's output. Those are read every time, so
   the key technique goes there too, or a gate (a lint or a ready check,
   meaning a check that runs before the finished work is accepted) rejects
   the old form. New skill text does not displace a working file on
   disk.
4. Write one behaviour test per role: a fresh agent given that role's real
   brief, graded on the two to four techniques that matter. Run it before
   writing and after. A trigger eval (a quiz that checks which skill a
   request loads) shows the skill loads; it does not show the skill is used.
5. Name who runs the tests. A worker that cannot spawn agents writes the
   scenarios and grading list to `<skill>/evals/behavior/` and returns them;
   its caller runs them. Until they run, the report says the skill is
   untested.

Evidence: in one project the agents that wrote work for others to run in a
program only one agent may drive never loaded that program's skill and copied
the project's runbook template; what changed their output was a read gate (a
required step that says to read the skill first) in that template, a
ready-check lint and a dispatch rule. Three workers that built skills from
the earlier, longer version of this skill could not run its baseline test,
because none could spawn agents.

## Writing the Description

A skill's `description` says when to load the skill and what it covers:
trigger phrases in the words a user or a dispatch brief would use, the
symptoms, and one line naming the sibling skill for near misses (leave it out if there is no sibling skill). It starts
"Use when...", is written in third person, and never summarizes the skill's
steps, because an agent that reads a workflow summary follows it instead of
reading the skill. Length follows the triggers, up to the 1024-character
limit. Agents undertrigger (miss a skill they should load) more often than they overtrigger (load one they should not): in live trigger
evals every miss was an undertrigger.

## The Iron Law (Same as TDD)

```
NO SKILL WITHOUT A FAILING TEST FIRST
```

This applies to NEW skills AND EDITS to existing skills.

For an edit, "without the skill" means without the change: the present skill
stays loaded, only the plan for the change is off-limits, and an edit made too
early is the only thing you undo (inference, untested).

Write skill before testing? Delete it. Start over.
Edit skill without testing? Same violation.

("Delete" here means only the draft of the new skill you are building now. Never delete a file of your user's without their yes.)

**No exceptions:**
- Not for "simple additions"
- Not for "just adding a section"
- Not for "documentation updates"
- Don't keep untested changes as "reference"
- Don't "adapt" while running tests
- Delete means delete

Pairs well with a test-driven-development skill if one is installed; the cycle is restated below.

## Testing All Skill Types

Discipline skills (rules and requirements), technique skills (how-to guides),
pattern skills (mental models) and reference skills (documentation and APIs)
each need a different test. Before writing scenarios, read "Testing All Skill Types" in
[references/testing-skills-with-subagents.md](references/testing-skills-with-subagents.md).

## Common Rationalizations for Skipping Testing

| Excuse | Reality |
|--------|---------|
| "Skill is obviously clear" | Clear to you ≠ clear to other agents. Test it. |
| "It's just a reference" | References can have gaps, unclear sections. Test retrieval. |
| "Testing is overkill" | Untested skills have issues. Always. 15 min testing saves hours. |
| "I'll test if problems emerge" | Problems = agents can't use skill. Test BEFORE deploying. |
| "Too tedious to test" | Testing is less tedious than debugging bad skill in production. |
| "I'm confident it's good" | Overconfidence guarantees issues. Test anyway. |
| "Academic review is enough" | Reading ≠ using. Test application scenarios. |
| "No time to test" | Deploying untested skill wastes more time fixing it later. |

**All of these mean: Test before deploying. No exceptions.**

The table is upstream's wording. Its time figures and "always" were not
measured for this copy.

## Match the Form to the Failure

Before writing guidance, classify the baseline failure. The form that bulletproofs one failure type measurably backfires on another.

The wording tests cited in this section are upstream's. None was run for this copy.

| Baseline failure | Right form | Wrong form |
|---|---|---|
| Skips/violates a rule under pressure (knows better, does it anyway) | Prohibition + rationalization table + red flags (see references/bulletproofing.md) | Soft guidance ("prefer...", "consider...") |
| Complies, but output has the wrong shape (bloated prompt, buried verdict, restated spec) | Positive recipe or contract: state what the output IS — its parts, in order | Prohibition list ("don't restate", "never narrate") |
| Omits a required element from something they already produce | Structural: REQUIRED field or slot in the template they fill in | Prose reminders near the template |
| Behavior should depend on a condition | Conditional keyed to an observable predicate ("if the brief exists, reference it") | Unconditional rule + exemption clauses |

**Why prohibitions backfire on shaping problems:** under a competing incentive ("make the prompt self-contained"), agents negotiate with "don't X". In head-to-head wording tests on dispatch-prompt guidance, the prohibition arm produced clearly more of the unwanted content than the recipe arm (fully separated distributions), and trended worse than even the no-guidance control — micro-test your own case rather than assuming, but never reach for the prohibition by default. A recipe leaves nothing to negotiate: the output matches the stated shape or it doesn't.

**Rules for whichever form you pick:**
- **No nuance clauses.** "Don't X unless it matters" reopens the negotiation — appending a single nuance clause to a winning recipe degraded it from consistent to noisy in the same wording tests. Express a real exception as its own conditional on an observable predicate.
- **Exemption clauses don't scope.** "This limit doesn't apply to code blocks" still suppresses code blocks. If part of the output must be exempt, restructure so the rule can't reach it.

## Bulletproofing Against Rationalization

When the baseline failure is a discipline failure, read
[references/bulletproofing.md](references/bulletproofing.md) before you write
the guidance: closing loopholes, the spirit-vs-letter line, the
rationalization table, and the red-flags list.

## RED-GREEN-REFACTOR for Skills

Follow the TDD cycle:

### RED: Write Failing Test (Baseline)

Run pressure scenario with subagent WITHOUT the skill. Document exact behavior:
- What choices did they make?
- What rationalizations did they use (verbatim)?
- Which pressures triggered violations?

This is "watch the test fail" - you must see what agents naturally do before writing the skill.

(No failure? Write no rule, or leave the present rule as it is. But if your user has seen the mistake many times, one passing run is not the answer. Make the task closer to a real case and repeat, up to 5 fresh runs. If any run fails, that is the baseline, and you run with the skill as many times. If all pass, write no rule now and tell your user. Repeating is inference, untested.)

### GREEN: Write Minimal Skill

Write skill that addresses those specific rationalizations. Don't add extra content for hypothetical cases.

Run same scenarios WITH skill. Agent should now comply.

(A criterion failed? Revise the skill and run again. A note for a later edit is not enough. Do not call the skill tested until it passes.)

### REFACTOR: Close Loopholes

Agent found new rationalization? Add explicit counter. Re-test until bulletproof.

### Micro-Test Wording Before Full Scenarios

Full pressure-scenario runs are the final gate, but they are slow and expensive per iteration. Verify the wording itself first with micro-tests:

1. **One fresh-context sample per call** — a raw API call, or a single-shot subagent if you don't have API access. System prompt = the realistic context the guidance will live in (the full skill or prompt template, not the guidance in isolation); user message = a task that tempts the failure.
2. **Always include a no-guidance control.** If the control doesn't exhibit the failure, there is nothing to fix — stop, don't author the guidance.
3. **5+ reps per variant.** Single samples lie.
4. **Manually read every flagged match.** Score programmatically if you like, but template echoes and quoted counter-examples masquerade as hits; automated counts alone overstate both failure and success.
5. **Variance is a metric.** When guidance lands, reps converge on the same shape. Five different interpretations across five reps means the wording isn't binding — tighten the form before adding words.

Micro-tests verify wording; they do not replace pressure scenarios for discipline skills.

**Testing methodology:** See [references/testing-skills-with-subagents.md](references/testing-skills-with-subagents.md) for the complete testing methodology:
- How to write pressure scenarios
- Pressure types (time, sunk cost, authority, exhaustion)
- Plugging holes systematically
- Meta-testing techniques

## STOP: Before Moving to Next Skill

**After writing ANY skill, you MUST STOP and complete the deployment process.**

**Do NOT:**
- Create multiple skills in batch without testing each
- Move to next skill before current one is verified
- Skip testing because "batching is more efficient"

**The deployment checklist below is MANDATORY for EACH skill.**

Deploying untested skills = deploying untested code. It's a violation of quality standards.

## Skill Creation Checklist (TDD Adapted)

**IMPORTANT: Create a todo for EACH checklist item below.**

**RED Phase - Write Failing Test:**
- [ ] Reach table filled: every role, its load route, what it copies (Design for reach)
- [ ] One behaviour test per role run WITHOUT the skill, or written to `evals/behavior/` and handed to the caller if you cannot spawn agents
- [ ] Create pressure scenarios (3+ combined pressures for discipline skills)
- [ ] Run scenarios WITHOUT skill - document baseline behavior verbatim
- [ ] Identify patterns in rationalizations/failures

**GREEN Phase - Write Minimal Skill:**
- [ ] Description starts with "Use when..." and includes specific triggers/symptoms
- [ ] Description written in third person
- [ ] Clear overview with core principle
- [ ] Address specific baseline failures identified in RED
- [ ] Guidance form matches the failure type (see Match the Form to the Failure)
- [ ] For behavior-shaping guidance: wording micro-tested against a no-guidance control (5+ reps, every flagged match read manually) — N/A for pure reference skills
- [ ] Key techniques placed in each role's copy source or gate, not only in the skill
- [ ] Behaviour tests re-run WITH the skill and the copy-source changes
- [ ] Run scenarios WITH skill - verify agents now comply

**REFACTOR Phase - Close Loopholes:**
- [ ] Identify NEW rationalizations from testing
- [ ] Add explicit counters (if discipline skill)
- [ ] Build rationalization table from all test iterations
- [ ] Create red flags list
- [ ] Re-test until bulletproof

**Quality Checks:**
- [ ] No narrative storytelling

**Deployment:**
- [ ] Commit the skill to git, if you keep skills in git and your brief allows a commit
