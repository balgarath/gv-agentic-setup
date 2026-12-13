# The quality review: a skill judged as its user would judge it

An on-demand tool (SKILL.md, Inputs): run when an entry, the mining or the user
asks how one skill serves its users. Its recommendations become intake
entries or rows in the approval message. It was once graded and
ran every pass; the hiring read (a fresh reviewer reads the setup as a new
hire would: SKILL.md, Hiring read) then took that place on
major passes and grades were dropped.

## What it answers

A person using the skill to make a successful project with successful output
would ask six things. The review answers them in that order, one page, and
ends with ranked recommendations.

1. **Reach.** Who must use the skill, and does it reach them? Name the roles
   (writers and dispatchers count, not only the agent that runs the tool) and
   the route each loads it by: description trigger, project routing table, a
   dispatch brief naming it, a by-path read. Then sample real evidence of use:
   a transcript grep for Skill-tool loads (about 100 s per skill, a lower
   bound; OBSERVED), a dispatch ledger where the project keeps one, and two or three
   recent artifacts those roles produced, read for the skill's techniques or
   citations of its files. A procedure skill's own logs (merge logs, pass
   notes) are artifacts of use. Record what was sampled and the counts; "no
   evidence found" is a finding, not a pass.
   **Context** sits beside Reach: from the context audit when one has run, what the
   skill's users start with, the dead share against the budget in the brief,
   and any sufficiency finding (the context audit is not in this folder: SKILL.md,
   On-demand tools; with none run, write "no audit" here).
2. **Usefulness.** Does an agent with the skill reach good output faster and
   more reliably than one without? Evidence, not opinion: probe results if
   any exist, the paid-for project mistakes the skill now catches, and the
   ones it still misses (open intake entries, known gaps).
3. **Usability.** Can the fact be reached? Walk two or three real task
   phrases from the entry file to the fact and count hops. What does a
   typical task cost to read (entry file plus the reference it routes to)?
   Would a stranger understand it (owner names, undefined jargon, missing
   version)? Are the splits clean: between sibling skills, and between
   `local/`, `projects/` and general content?
4. **Efficiency.** Which text costs tokens without changing outcomes:
   textbook material a model already holds, narrative that repeats what a
   project file holds, lists that introspection replaces, duplicated facts.
   What to cut, compress or archive, and by how many tokens. Per reference
   file, ask whether it is really a script or a table: three of five
   public skills from the harness vendor that were compared
   ship no reference .md at all,
   while the corpus this was written on carried several per large skill. Not a defect on its own;
   a prompt (OBSERVED, one layout
   comparison).
5. **Maintenance.** How has the skill been maintained (passes, intake
   volume, holds, reviewer findings, questions asked), and did that effort
   change correctness or size? Source: the merge logs and `git log`.
6. **Recommendations.** At most eight, ranked by value per effort,
   each with the risk it takes on and its ladder step. Before estimating a cut, measure narrative against table and code bytes per section; a narrative-only estimate overshot about 5x on an already-compressed file (one recommendation). A recommendation that touches a pass step is checked against the current SKILL.md and its row says "conflicts with step N" when it does; two clashes rode through one approval.

## Cost rules

- At most one agent runs for the review: a full review of a skill with a named
  writer or worker role may include one behaviour probe. One dispatched worker
  gets a realistic brief that states the goal and never names the skill or its
  features, and the review grades the saved artifact on the skill's key
  techniques (briefing method: `pruning.md`). Everything else is cited from
  existing reports; a pruning probe stays a recommendation row, never run in a
  review.
- No rot sweep and no project read of its own. The review consumes what the
  pass already holds and adds only the routing walk, the load table, the
  reach sample and the maintenance read.
- Load table by command, not by reading: `wc -c` on the entry file and each
  reference, tokens as bytes/4, one row per typical task (entry file plus the
  file it routes to). A skill with one reference needs one row.
- One page. Fixed headings, about 60 to 80 lines.

## Who runs it

- A stronger-model agent that has not edited the skill this session. The
  independent diff reviewer stays separate; the review is not a substitute
  for it.
- **Reach diagnosis:** when the intake says the skill was ignored, or a
  covered mistake recurs on a second pass, the `advisor` agent (without one:
  the example's `README.md`, What you must change), on the strongest model,
  diagnoses before any edit: who loads the skill and by
  what route, what those agents copy instead, and which gate checks their
  work; it recommends skill-side and project-side fixes separately.
  (the user's decision)
- **Several reviews in one dispatch:** one advisor on the strongest model wrote three
  reviews from a fact pack, a file of the facts gathered beforehand (a few minutes), each
  recommendation tied to an intake entry by date and first words, so triage
  merged them in minutes (OBSERVED).
- **The reach sample:** whoever runs the review. **The behaviour probe:** a
  dispatched cheaper-model worker, graded by the review runner. (the user's decision)
- The person is the audience. Write it so the recommendations can be approved
  in one reply, as the first one was.

## The usage-audit route

A full usage audit (ledger-wide counts, transcript sweeps, artifact-by-artifact
reads) is its own session, not part of a
pass; the review's reach sample is the cheap version. Either way findings
travel as intake entries: what the audit learned about the target skill goes
to that skill's INTAKE.md (who failed to load it, what they copied instead,
which technique was ignored, with counts and dates); what it learned about the
maintenance method goes to lessons-pass' own INTAKE.md. The next pass on
the target consumes them like any entry, and its review cites them as reach
evidence. Fixes an audit recommends outside the skill (project templates,
routing tables, gates) are handed to that project's session, never committed
by the pass (scope rules).

## Template

```
# Review - <skill>  (<date>, by <tier>)

<One sentence.>

## Reach
<roles and routes; what was sampled (transcripts, ledger, artifacts) and the
counts>

## Context
<start load per user type against budget; dead share; sufficiency findings>

## Usefulness
<evidence: probe gains if any; mistakes now caught, with the price paid;
mistakes still missed, each pointing at an intake entry or gap>

## Usability
<routing walk: phrase -> hops; load table; stranger test; splits>

## Efficiency
<ranked list of tokens recoverable, with the files and sections>

## Maintenance
<passes, intake volume, holds, reviewer findings, questions asked; what the
effort changed>

## Recommendations (value per effort)
1. <action> (effort; value). Risk: <...>. Ladder step: <1-4>.
...
Not recommended: <...>
```

## What it does not do

It does not edit or archive anything; its output is intake entries or rows
in the approval message. It does not judge the owner's taste in `local/`. It does
not re-run snippets or past probes; the one behaviour probe above is the
exception. It does not replace the rot sweep (defects)
or the project read (mistakes); it frames them for a user and prices them.
