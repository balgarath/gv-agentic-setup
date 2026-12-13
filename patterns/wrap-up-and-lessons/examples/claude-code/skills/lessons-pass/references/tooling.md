# Tooling that already exists: use it, do not rebuild it

## A public skill-building plugin (optional)

Named in this folder's label (the example's `README.md`); nothing in the loop needs
it. Its file names below are as read in one installed copy; check them against yours.

| Script | Use here |
|---|---|
| `quick_validate.py` | Mechanical lint on any edited skill. Needs PyYAML (ran here) |
| `run_eval.py` | Triggering only: does the description fire. It cannot give a task pass rate (argument list re-read, not run; it failed to start on one setup) |
| with/without-skill subagent runs (its SKILL.md, the section on running and evaluating test cases) | No-skill baselines for a pruning probe (`pruning.md`) |
| `aggregate_benchmark.py` | Pass rate and variance across those runs |
| `run_loop.py` | After any description edit; wraps `run_eval.py` and `improve_description.py` |
| `eval-viewer/generate_review.py` | Shows results for human review |
| `agents/analyzer.md` | Its check for assertions that do not tell the arms apart finds claims that never fail |

Its eval harness has internal inconsistencies that would bend a benchmark
(ASSERTED, read in one copy, not run; re-check before relying on any one):
(1) key drift: SKILL.md points at an `assertions` field and writes it into
`eval_metadata.json`, while its schemas reference, the grader's output and
`aggregate_benchmark.py` use `expectations`. (2) Layout: `aggregate_benchmark.py`
reads `eval-N/<config>/run-K/grading.json`, but SKILL.md prescribes
`iteration-N/eval-ID/with_skill/outputs/` and never mentions `run-K/`, so the
variance analysis is not prompted anywhere, and `metadata.runs_per_configuration`
is hardcoded to 3. (3) Sign: the delta is `configs[0] - configs[1]` with configs
discovered by sorted directory name, so with an `old_skill` baseline (sorts
before `with_skill`) the delta reads old minus new, inverted; SKILL.md covers
it only with an unexplained instruction to list each with_skill version before
its baseline. Also its schemas reference documents an "executor agent" and a
`metrics.json` that no agent file produces, and a `history.json` nothing reads.
Cost if missed: an improvement reported as a regression.

## This skill's own scripts

| Script | Use |
|---|---|
| `scripts/check_values.py` | Value-duplicate guard, control-character scan, dead-pointer scan, over any paths given (with none: the skills named in its `DEFAULT_SKILLS`, empty in this copy, each found by name through `scripts/skill_roots.py`, so a library skill is read from its bundle's source repo; a default skill found nowhere is a loud WARNING and exit 1 once you fill the list; with the empty list and no path it stops with exit 2). Each corpus keeps its allowlist at `<skill>/scripts/check_values.allow`. It finds the same value repeated in two files and is blind to two files giving different values for one parameter; it checks that a pointed-to path exists and cannot check a section name or whether the target holds what the pointer promises. Details and limits in its docstring |
| `scripts/intake_list.py` | One line per intake entry across every skill plus GLOBAL, with open/held/prov; library skills listed as `<bundle>:<skill>`; `--counts` for the end-of-session summary; `--project DIR` to include a project's own skills and `.claude/INTAKE.md` (the cwd project and registered baselines are added on their own); `--no-library` to leave the library out. Reads the entry fields, counts provisional and actionable entries per target, prints one CLAUDE.md-vs-baseline line per project and a `due:` line, and writes the due scopes to `~/.claude/lessons-data/pass-due.json` on every run |
| `scripts/light_checks.py` | The opening of a triggered pass: `--scope` (`global`, `skill:<label>` or `project:<folder>`) runs the cheap model-free checks (actionable count, the old-shape backlog, check_values, dead paths, old UNVERIFIED markers, size and growth, reach) in seconds, prints one line each and `recommend: light` or `heavy (<the on-demand audit it points to>)`, and writes both into the scope's due row. This copy runs no concept-coverage, rule-edits, version or layers check: each needs a script or file that is not in this folder |
| `scripts/skill_roots.py` | Where skills live: `~/.claude/skills/*` plus every directory-source plugin marketplace's skills (from `plugins/known_marketplaces.json` and `settings.json` `extraKnownMarketplaces`; plugins from the repo's `.claude-plugin/marketplace.json`). Returns name, `<bundle>:<skill>` label and folder; never reads `plugins/cache`. Every other script here resolves skills through it |

**Scripts not in this folder,** each with what to do without it:

- *Triggering quiz builder and grader, and the live-session runner:* the method is
  in "The triggering check" below. Lost: the ready-made prompt builder, grader and
  their selftest.
- *Reach audit* (per agent type: skills loaded, skill files read, prompted or
  self-initiated): `light_checks.py` prints a `reach` line for a skill scope
  (Skill-tool loads and SKILL.md reads). For more, search the session transcripts
  under `~/.claude/projects` for Skill-tool calls naming the skill and Read calls on
  its files, and count them by agent type. Lost: start tokens per agent type and the
  prompted-or-self-initiated split, ready-made.
- *Context audit script:* cut with the context audit itself (SKILL.md, On-demand
  tools, says what to do without it). Lost: the measured start context per agent
  type and its split, re-read share, hand-back sizes, hook injections.
- *Tool-usage miner:* the by-hand method is step 2 of the Tool review below. Lost:
  the counts by agent type, wall time per call and error-looking results in one run.
- *Concept coverage:* the by-hand method is in Concept check triage below. Lost: the
  scope-by-trait matching and the one-run report.

**Transcript scans.** Each assistant `tool_use` is replayed in a later
`api-request-blob` record, so counting every line counts a call up to twice
(TESTED: 103 blocks for 52 ids in a subagent transcript). Count
`assistant` records only.

**Concept check triage** (an on-demand tool; SKILL.md, Inputs). Only for a
setup that keeps a concept register: a file with one block per rule that lives
on more than one surface (an agent file, a skill, a setup file), naming the
surfaces it applies to and its exceptions. The script that reported coverage
is not in this folder. By hand: for each block, search each in-scope surface
of the target (the skill, and each companion agent on its own) for the
rule's words and mark it PRESENT, MISSING or STALE; where the register does
not settle whether the rule applies to a surface, the row is ASK. A hit
proves the words are there, not that they are current.
STALE rows are findings. Each MISSING row goes through the ladder like any
addition: a row in the approval message when the user stated the concept for
that surface (quote the register's line and its per-turn cost); a note when
no mistake traces to the absence; a decision not to apply it becomes
an `Except:` entry in the register with the reason. Answer each ASK row in
one line. A rule the pass finds on two or more surfaces with no block gets
one proposed.

**Closing an intake** (OBSERVED: a
large close with moves to several intakes ran first time, and the reviewer's
accounting matched). One script in the scratchpad (the session's temporary
folder, outside the repo) with a PLAN table of
(heading prefix, action, landed text). It asserts each entry matches
exactly one row and each row one entry; inserts at the fence-aware
whole-line match `^## Merge log$` (a plain text match hit a quoted
'## Merge log' inside an entry and split it); keeps each
file's line endings; runs `--dry` first; and `intake_list.py` runs after every
intake write.

**Writing or changing a script here** (ASSERTED, the harness vendor's
best-practices page, advanced section): an error message lists the valid options; the
script handles its own errors instead of leaving them to the caller; every
constant carries its reason in a comment (no unexplained numbers); batch or
destructive work runs plan, validate, then execute. Applies to
`check_values.py` and any skill's checker.
A script that loops over independent units taking more than a few
seconds each runs them in a capped pool and prints wall time; below that
it stays serial and its docstring says so.

## Tool review (on-demand; SKILL.md, Inputs)

For a skill whose agents drive a tool (a CLI, an API, an MCP server, a
library, a desktop app). The aim is fewer hand-written
workarounds, not a longer features list.

1. **What the installed version can do.** `--help` and subcommand help, the
   library's introspection, an MCP server's tool list and schemas, an API's
   endpoint list, and any agent guide the vendor ships (some CLIs print
   their own). Record the version.
2. **What agents really ran.** Search the session transcripts under
   `~/.claude/projects` for every call to the tool since the last review: by
   command text for a CLI, by tool name for an MCP server (no
   miner script is in this folder). Count the calls by agent type, then
   read the samples and error samples by
   hand: retries, errors, hand-written helpers written again (count distinct
   driver scripts), flags that are always or never used, waits, calls and
   wall time per job.
   For a library called inside scripts, mine the scripts the agents wrote
   rather than the commands. Note every serial loop over independent units
   (files, pages, records, transcripts) and its wall time per job.
3. **Match and prove.** Each pain against an unused capability, then a small
   timed test on real inputs, old way against new, with identical results
   checked. Rejected candidates are listed with the reason, so the next
   review does not re-run them. A capped process pool is a candidate like
   any unused capability: time serial against parallel on real inputs and
   check the results are identical before it lands.
4. **Land it where the pain is.** A winner becomes a helper script or one
   ready command at the step of the skill where agents hit the pain, and the
   old way goes rather than sitting beside it; an unproven one stays out.
   Per-pain findings go to the
   skill's intake like any other deposit.

Worked example: the review of one library used by one worker type.
Mining that worker's recent runs showed most time going to
throwaway probe scripts measuring output, with such approximate questions
outnumbering exact ones about 3 to 1; timed tests ranked five opportunities (a narrower
query gave exact answers in under 1 s where the full computation took 11 to 17 s)
and rejected nine with reasons; six intake entries went to the tool's skill. Its
coordinator's correction is part of the lesson: the extractor flagged 27 of 62
driver runs as errors, but most returned exit 0 and the flag came from another
command chained after it, so open the error samples before quoting a failure
rate. A first finding of the same method on a command-line tool:
start plus quit is quick enough that a persistent server for it is not worth
building; the cost is in many different driver scripts written again.

## The triggering check

Run it after any description edit. No quiz script, case file or
live-session runner is in this folder; the check needs none of
them:

1. Keep a small case file per skill: a phrase a user would type, and the skill
   that should load for it (or none). Include the phrases that separate the
   skill from its nearest sibling.
2. Build one routing prompt: the name and description of every installed
   skill, then the phrases, asking for one JSON answer per phrase.
3. Dispatch one cheaper-model worker with the full text of the prompt and
   nothing else, then grade its JSON answer against the cases.

No API key is needed. It catches clear misfires only and does not test the
triage-line handoff. A failing case opens an intake entry and does not block
the commit (MAINTENANCE.md, Pass notes).

Quiz the same case set you grade against. A default case set that was not the
edited skill's gave a plausible case count; cost of the miss: one wasted quiz
on each of two passes (OBSERVED, two passes).

Two eval mechanics (OBSERVED, one project's runs):

- **Live tier, prompts that dispatch.** A live check runs the phrase in a real fresh session and looks
  at whether the skill loads. A research-shaped prompt ("find me
  three sources on ...") opened with an Agent dispatch in 3 of
  3 runs under the hooks in use, so it is NO DATA by design and a rerun will
  not help. Write live negatives that a session answers itself.
- **Quiz tier, Read-the-prompt variant.** Instead of pasting the ~21 KB
  prompt into the dispatch, a cheaper-model worker told to Read the prompt file,
  answer from its text only and Write the JSON to a named file cost 2 tool
  calls per run, and kept the prompt out of the
  orchestrator's context; scores matched across 8 such runs. An accepted
  variant of step 3's "full text of the prompt and nothing else".

**Plugin-packaged skills:** `claude plugin eval` is the documented
trigger-eval route for skills shipped in a plugin (DOC, the harness's skills
docs page; not run here).

## Falsifier notes

- **Control-character scan** in `check_values.py`: after normalising CRLF it
  fails on bytes 0x00-0x08 and 0x0B-0x1F and on a TAB after line start, across
  every `.md` in the corpus, INTAKE.md included. A non-raw Python string turns
  the backslash-t, backslash-r and backslash-05 of a path into a TAB, a CR and a control byte, a mangled path (TESTED,
  by synthetic replay).
- **Pointer scan** in `check_values.py`: fails when a backticked path under the
  scanned folders (list: `check_values.py` docstring) exists nowhere in that
  skill or a sibling (TESTED, by synthetic replay). A path that
  exists only in a sibling passes.
- **Hard-wrapped paragraphs** are read as one text, so a value split across a
  line break is still seen (TESTED). Blindness to two files giving
  different values for one parameter was TESTED, by replay.
- **Measured-value claims** ("this range works best") need a measurement
  script with a tolerance, a different artifact from a snippet check; write one
  only for the few values that gate real decisions.
- **Honesty:** no empirical study shows executable docs stay current by
  themselves (ASSERTED); the known failure is the tedium of making
  existing docs pass, so the runner must be cheap and wired into the pass.
- **A new agent file may not be dispatchable from the session that wrote it** (`Agent type '...' not found`); the first test of a new agent file belongs in a fresh session (OBSERVED, not re-run). The same holds for a canary (one test dispatch) of an edited agent file or CLAUDE.md: the session caches both at start, so a canary from the editing session tests the OLD definition. One agent's canary still reported a Skill tool after it was dropped from `tools:` (OBSERVED). Verify from a fresh session; a same-session canary proves only that preloads resolve.
- **The standalone `claude` CLI has its own login and version**, separate from the desktop app, and child processes do not inherit the app's auth. Once it was many versions behind with an expired OAuth token and a different default model; `claude update` and `/login` fixed both (OBSERVED). Before any `claude -p` run, check `claude auth status` and `claude --version`.

## Pass workers and reviewers

Techniques, OBSERVED on this skill's passes.

- **Scripts live when saved.** Scripts and helper libraries other sessions
  load by path are live the moment they are saved. Build edits in a copy and
  swap them in after the diff read; a rewritten helper ships with an
  old-vs-new test over seeded inputs on the branches it should not change; docs
  describing the new behaviour commit with the swap, never before it (one pass:
  a HIGH); a
  running session that loads it is told to hold dispatches until the commit.
- **The diff reviewer's brief** names what the scripts cannot see: dropped
  qualifiers and tags, a value reworded into a claim its source did not make,
  contradictions between files, a prose pointer to a file or section this
  pass emptied, an allowlist line without a reason, a rule deleted with no
  ledger row or no live cover. The fix-read brief also carries the approved
  rows; re-run `check_values.py` after fixes (a restored number can recreate
  a duplicate).
- **Fix-read snapshot.** For the fix read, the reviewer copies the
  changed files into a scratchpad snapshot before its first read, then diffs
  with `git diff --no-index --ignore-cr-at-eol` against it; without the flag
  the diff was about 150 KB of line-ending noise where files had CRLF line endings, on a system that writes them (OBSERVED, two
  uses).
- **Line numbers.** Re-check a subagent's quoted line numbers before using
  them: a project audit cited lines 221, 267 and 321 in a file of 192 lines,
  facts right, numbers wrong (OBSERVED).
- **Worker scripts.** Apply workers write scripts to the scratchpad and run
  them with input from a file, never a heredoc piped into an interpreter that
  waits on stdin: one such edit hung, kept running through its report and left
  a 6.7 KB temp file outside the repo (OBSERVED).
  A heredoc can also mangle paths.
- **One-shot edit scripts.** Read every input and build every output before
  the first write. A script that appended an archive file, then failed
  reading a missing input before rewriting INTAKE.md, left a half-applied
  close, and a naive rerun would have appended the old log twice
  (OBSERVED, cost one check and a second
  script).
- **Several passes from one session** (OBSERVED, three
  passes): the session ran one pass itself; one stronger-model worker per other skill ran
  the pass up to the approval message read-only and returned a draft approval message; the person
  answered every skill's Ask rows in two replies; the same workers applied
  the rows after making the pre-apply copy; a separate stronger-model reviewer per skill
  read the diff and the fix diff; the session staged and committed per skill.
  No file conflicts, one approval round per skill. A fix touching another skill's facts was caught only by
  the reviewer reading across skills, so the reviewer brief names the sibling
  skill.
