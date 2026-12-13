# The nine ways a skill corpus rots, and the structural rules that prevent them

Read for the rot sweep and the project audit (on-demand tools; SKILL.md,
Inputs) and when editing any skill. Rots 1 to 8 were found at real cost in one two-skill
corpus (`evidence.md`); rot 9 in later context audits. Symptom, then the check that finds it.

The core move: audit a skill against the project that uses it, in both
directions, with the project's own history as the test set. Retrieval testing
cannot do this job. Point queries find an answer and pass while four files hold
four different values; contradiction is a property of the whole corpus, so it
needs cross-file sweeps, not per-question tests.

**The project audit** (run inside the project the target serves). Read its recent artifacts and collect its paid-for
mistakes: rejected work, redone designs, wrong figures. For each, ask whether the
target as it stands would have prevented it; the ones it would not are the
top findings. Then list what the project learned that the target lacks, where
the target contradicts the project's own measurements, and any helper written
again across scripts or sessions (that belongs in the skill's `scripts/`).
Each finding is an intake entry. A gap needing knowledge no project holds
becomes a research-pass proposal in the approval message; approved, it runs
with built-in web research (without it, the user or a person they name does
the research) and deposits to the affected target's INTAKE.md.

| # | Rot | Check |
|---|---|---|
| 1 | The always-loaded entry file contradicts the corpus's own measurements | For every operational claim in SKILL.md, locate its evidence in a reference file and compare. A claim with no evidence file is also a finding |
| 2 | N different values for one parameter across N files | Grep each named parameter or number across every file. One fact in two places with two values is a defect; in two places with one value it is a pending defect. `scripts/check_values.py` finds only the second kind. A value changed to pass the guard becomes a pointer to its home or a `check_values.allow` line with a reason, never a reworded number. A brief names topics, not values ("the retry limit", not a number); a value in a brief collides with the skill that states it (OBSERVED) |
| 3 | A scoped truth stated as a universal law | For each claim ask "under what tool, mode, input or version was this measured?" If the answer is narrower than the sentence, rescope the sentence. A copied claim: diff its qualifiers and tag against the source; each hop tends to drop one, so it arrives broader and surer than measured |
| 4 | Mutually contradictory items inside one checklist | Read each checklist as a single instruction set; flag pairs that cannot both be followed |
| 5 | Code pasted in prose that has never run | Run every code block (a snippet runner where the corpus has one). Undefined names, missing imports and deprecation warnings are failures. Blocks that cannot run standalone are fenced `norun` with a stated reason |
| 6 | The same trap documented in several places | Duplicates drift into contradictions, and repetition biases which value an agent follows regardless of correctness (ASSERTED, `evidence.md`). Delete all but one canonical home; never "see also" a duplicate |
| 7 | The entry file's descriptions of its reference files have drifted | Regenerate each description from the file's actual section headings and diff |
| 8 | UNVERIFIED markers that never resolve | List every UNVERIFIED, TODO, GAP and CONFLICT marker with its age. Any older than two passes is verified, deleted, or re-dated with a stated reason |
| 9 | Context rot: the target or its channel placements break a limit, or its users carry dead weight or lack what they need | Check the target against the harness's documented size limits; the full context audit is not in this folder (SKILL.md, On-demand tools, gives what to do without it); every excess or sufficiency finding becomes an intake entry for the ladder |

## Structural rules a healthy corpus obeys

Enforce these during any edit; they make the rots structurally hard to
reintroduce.

- **Built for many projects, and to be shared.** Of every claim, at deposit
  and at merge, ask: true for every project, or one way that worked on one
  project? Only tool facts, version traps and "the output is broken if X"
  checks are stated as rules. Craft, tuned settings and workflow are
  techniques: what it is, where it worked, what else to try. One project's
  case notes go in `projects/<project>.md`; the owner's standing conventions
  go in `local/`, which says it can be deleted when sharing. New reference
  files are welcome when a topic has no good home.
- **One canonical home per fact.** Every value, trap or rule lives in exactly
  one section; everything else points there.
- **No shadowed project skills.** A project skill with a personal skill's
  exact name never runs; check when an intake's destination is a project
  skill (DOC and one case: `evidence.md`).
- **Name a skill by its frontmatter `name`,** folder in parentheses when they
  differ: an agent asked to load the folder name finds nothing
  (OBSERVED: one skill's folder and name differed, four wrong pointers,
  caught by the diff reviewer).
- **The entry file owns decisions and checks; reference files own values and
  evidence.** The always-loaded file never carries a tuned number that a
  measurement file also carries, so the two cannot disagree. Exception: binary
  identity facts (names, paths, renames) may be duplicated when a script
  checks them.
- **Scope on every claim**, in the same sentence.
- **No prose-only snippets.** Code beyond about 15 lines is a script that has
  run, or carries UNVERIFIED(date) naming what would verify it.
- **Provenance tag and date on every load-bearing claim**
  (`provenance-tags.md`), with the UNVERIFIED lifecycle from rot 8.
- **Index in the agent's words at the moment of need** (symptoms and tasks),
  not subject-matter vocabulary. Each section is reached from a row in the
  entry file; walk a few real task phrases from the entry file to the fact.
- **Entry-file size.** Decision-critical content fits the part of an invoked
  skill that is re-attached after compaction (when the harness replaces a long
conversation with a summary; the size is in
  the harness's documentation). Being under the official limits is not
  the lever: the audited skill was inside every stated limit and failed in all
  eight ways (OBSERVED, `evidence.md`). A reference past about 300
  lines gets a local index or a split; split into references inside one
  skill, not into sibling skills, since each sibling must trigger on its own
  description.
- **Reach before splitting.** A loaded skill brings only SKILL.md; a reference
  is read only when an agent follows a pointer, and a stub heading helps only
  agents that already opened the parent file. Before any split, look at which
  references agents actually opened (search the session transcripts for reads
  of each reference file; the script that counts this is not in this folder),
  and route the
  new file from a row in SKILL.md, keeping references one level deep.
  Raised before a split of one large reference: the agents
  that drive one tool opened 0 of 31 references on their own.
- **No orphan folders below references/.** Any folder below `references/`
  is routed from a SKILL.md row or archived: one skill's `references/archive/`
  held four pruned files no row reached (OBSERVED).
- **Description check.** A body far larger than its description is not itself
  a defect (`evidence.md`). Judge the description by reading it against real
  trigger phrases; run the triggering check (`tooling.md`) after editing it.
- **Companion skill.** A skill whose work needs a second skill's judgement loads
  it through a line in its own body; description-level double
  triggering is unreliable, a loaded body is followed (OBSERVED: two
  skills carry such a line).
  A pass checks that a companion line names a skill that exists, and flags a skill
  whose work needs a second skill's judgement and has no such line. Whether the handoff fires in a live session
  is untested; a few companion-skill cases run inside real tasks would show
  it.
