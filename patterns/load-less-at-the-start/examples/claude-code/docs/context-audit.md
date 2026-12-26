# The context audit: method, checks and measured baselines

An on-demand tool, run when a lessons note, the transcript numbers or the
user calls for it. The doctrine it applies (limits,
levers, what the vendor says goes where) is `context-engineering.md`; this
file is how an audit measures and judges.

Tags on the evidence: MEASURED and OBSERVED were seen in transcripts or on a
live display, TESTED was tried on purpose, INFERRED is reasoned from those,
HEURISTIC is a rule of thumb, DOC is the vendor's documentation.

Contents: what it answers; running it; reading the output; excess;
sufficiency; channel health; companion agents; agent review; budgets (the
worked example is `context-budgets.md`); what an audit records; evidence.

## What it answers

The audit looks at the sessions and subagents that used the target (a skill,
an agent type or the whole setup), measures what they started with and how
much of it they used, and keeps that context on subject. Dead weight is
routed so it reaches only the sessions that need it, not deleted; every
session and subagent keeps a cheap way to get any skill, context or MCP
server it needs; and the audit checks sufficiency as hard as excess.
Transcripts are read without asking once the user has allowed it; ask once and
record the answer.

## Running it

```
python -I ../scripts/context_audit.py --project <slug> --since <last audit date>
python -I ../scripts/context_audit.py --project <slug> --since <date> --agent-type <type> --all
python -I ../scripts/context_audit.py --track [--project <slug>] <main session uuid>
python -I ../scripts/context_audit.py --track --baseline --project <slug> --since <date> --type <type>
python -I ../scripts/context_audit.py --peaks --project <slug>[,<slug>] --since <date>
python -I ../scripts/reach_audit.py --project <slug> --since <date> --skill <target>
```

`<slug>` is the folder under `~/.claude/projects/` (the harness names it
after the project path). `context_audit.py` gives per type the measured
base, the split, re-read share, preload arrival, hand-back (the report a subagent returns to the main session) size and status
words, and per main session the hook injections and hook errors.
`reach_audit.py` gives which skills and skill files each agent loaded,
prompted or self-initiated, and which reference files nobody read. Both are
read-only and take seconds (TESTED). On volume, one cheaper-model worker may
read the 5 to 10 transcripts the tables point at; no fan-out.

Main-thread live checks when the audit runs interactively: `/context all`,
`/usage`, `/skill-doctor` (`context-engineering.md`, Measurement commands).

On a setup or global target, run `claude -p "/skill-doctor"` (a built-in command of the harness; if your version lacks it, skip this step and use the scripts; if your shell
changes the leading slash, the command fails; check that it arrives as typed) and
note the never-invoked skills and the five highest listing costs. Each never-invoked
skill enters as a note, never a cut: one machine's counts are below the
evidence bar, and turning a skill off conflicts with route, don't remove.

Another session's context, without screenshots: if your host has a
session-management tool that reports another session's usage (for example
a `get_usage <session id>` tool), it reads its context categories
directly (system prompt, system tools, MCP tools, skills, memory). Fallback:
find its transcript (the newest `~/.claude/projects/<slug>/*.jsonl` by write
time that matches its title) and count fixed markers per file (a tool
family's name, a connector's server id) against a known baseline session.
This is indirect: two to four times the baseline's markers for one tool
family, about six times for another, with leftover hits from the agent listing's wording
(OBSERVED).

Per-dispatch peaks: `context_audit.py --track` prints per subagent the
start, peak, turns, calls, wall minutes, image views, Write against Edit
chars and seconds per model turn by context bucket; its "skills loaded:"
line comes from the hand-back input, not the last text block. `--peaks`
gives start and peak per agent type across projects. Measured with it: model
turns at 100-200K context ran about 1.7 to 1.9 times slower than under 100K
(one specialist worker type), and split tasks ran 2.2 to 2.3 times faster in
wall time than the summed serial runs (OBSERVED).

Where skills load from: a directory-source plugin marketplace is read from
its source folder. In one case the plugin cache copy was stale (missing a
whole skill folder), yet agents read the source: a source-only sentence
appeared in a worker transcript. To check, grep a source-only phrase in a
recent subagent transcript (OBSERVED).

## Reading the output

- **Base** is the first API call's input tokens, MEASURED. The split columns
  are chars/4 estimates of each attachment (HEURISTIC; chars/4 undercounts
  paths and code). `tools+harness` is the remainder, mostly tool schemas
  (INFERRED: the 6-tool reviewer starts about 92k below the 209-tool worker
  with the same instruction block, OBSERVED).
- **Base x turns share** is how much of an agent's input was re-reading its
  start; high on short agents, so a heavy base costs most on many short spawns.
- A type whose tool count changed inside the window prints one row per tool
  count, so a trim shows as a before and after.
- Use the script, not agent self-reports: agents of one project type self-reported a
  start of 25 to 37k; the script measured a 51.2k median base for the same
  type in the same period (OBSERVED). Self-reports miss the tool schemas and system
  prompt.
- A tool result can claim a visible effect that did not happen: a subagent's
  widget tool returned "Content rendered and shown to the user" and nothing
  appeared (TESTED; `context-engineering.md`, Measured against the docs).
  For anything meant to appear in front of the person, the audit or test
  asks the person.

## Excess: loaded but unused

For each always-on or per-agent piece in the split (CLAUDE.md sections,
MEMORY.md rows, skill listing entries, MCP instructions, tool schemas,
preloads, hook echoes), ask whether the sampled agents of that type used it:
a rule they followed or cited, a skill they invoked, a tool they called, a
memory row whose topic came up. Classify the piece first:

- **Knowledge** (facts, procedures, history, taste) is judged by use.
- **Guardrails** (rules whose job is to stop a costly incident, such as a
  single-writer lock or a ban on rewriting files an app holds open; keep your
  own list in `context-budgets.md`) are judged by incident coverage, never by
  use counts; "never used" often means "working".
- **Cutting knowledge** from an always-on or per-agent channel on non-use
  needs it measured across at least 5 transcripts of the affected agent type
  spanning at least 2 task kinds, no sufficiency incident traceable to it in
  the same sample, and a named surviving on-demand route. Below that it is a
  note.

Levers for listing excess at the main thread, cheapest first:

- **Skill listing entries:** user-scope `skillOverrides`. `name-only` keeps
  the skill callable by name without its description; `user-invocable-only`
  hides it from the model so only the user's `/name` runs it. Use name-only
  for skills the sampled sessions rarely invoke and user-invocable-only for
  slash-only tools. Keep the description for any skill that must trigger from
  a plain request: in a trial where the brief named each skill, the agent
  judged that it would not have reached for a chart skill or a lookup skill
  unprompted, so those stayed full. Subagents obey the overrides; preloads
  are unaffected; plugin skills (including skills a desktop app ships as a
  plugin) are not reached (TESTED, both override values).
- **Tool schemas and MCP instructions:** the main thread as a trimmed agent
  through the user-level `agent` key, with a withheld-tool map routing each
  withheld family to a leaf (`context-engineering.md`, Subagents).
- **Descriptions:** trim agent and skill frontmatter descriptions to their
  routing facts.

## Sufficiency: needed but missing

Sample the target's agent transcripts for:

1. **Guardrail breaches.** Which channel should have carried the rule to that
   reader? Hook text does not reach subagents (`context-engineering.md`,
   Measured against the docs), so an orchestrator-only channel cannot.
2. **NEEDS_CONTEXT and BLOCKED returns** (the script lists them). Was the
   missing piece routable: a dispatch template line, a preload, a by-path
   pointer?
3. **Preload arrival.** The script compares the agent file's `skills:` with
   the bodies present before turn 1; a missing one is a finding.
4. **Recurring pastes.** A dispatch prompt that pastes what a channel should
   carry, two or more times, is a promotion candidate to the per-agent channel.
5. **Wrong guesses later corrected** by a file the dispatch did not name, and
   questions re-asked across sessions.

Each finding becomes a routing change, usually per-agent or per-dispatch,
not a note.

## Channel health

- Every hook command uses an absolute path or `$CLAUDE_PROJECT_DIR`. A
  relative script path in a UserPromptSubmit hook failed on every prompt
  once the session's shell cwd moved into a subfolder, and blocked every
  message until another session found it (OBSERVED). The script's hook-error
  table shows such failures; a hook that exits non-zero on every prompt is a
  finding even when harmless. Read each row's exit code and "last" time
  before chasing it: the desktop app appends lines to old transcripts, so
  `--since` (file mtime) can pull in old files, and the script drops hook
  events older than `--since` by their own timestamp. Stop-hook blocks are
  listed apart, since they are intentional (OBSERVED: a long list of "errors"
  turned out to be records from before a hook fix).
- Every per-prompt hook earns its cost with a live number or a must-hold rule;
  anything static moves to SessionStart (with a `compact` matcher) or to the
  file it echoes. Sized by the script in one project: each UserPromptSubmit
  injection cost about 149 tokens, and over that project's main sessions the
  injections summed to more than two main-session starts (OBSERVED).
- If your orchestration rules are stated on several surfaces (an authority
  doc, a hook echo, an enforcing hook, CLAUDE.md, a main-thread agent file),
  they still agree: same agent names, models and grant strings everywhere.
  A tool family the harness adds later needs a named carrier in the
  main-thread agent's withheld-tool map, or a gap line to the person.

## Companion agents

A skill whose users are dispatched agents ships with them. Keep a list of each skill's companion agents (file
path, `tools`, `skills:` preloads, model). Each audit checks that they still
match the skill (paths, file names, rules they restate) and runs the audit
on their transcripts. Placement: role-level static context (tools, preloads,
model, rules agents keep breaking) in the agent file; per-job context (which
runbook, which files) in the dispatch; live state (queue counts, lock
holder) in hooks. A new agent type only when a role recurs, needs different
tools or skills, and transcripts show misses without it.

## Agent review

For each agent the audit touches. Findings are routed, not removed.

1. **Tools against use.** Count calls by tool name per agent type
   (`../scripts/tool_usage.py --tool ".*" --agent-type <type>`; count per tool: an earlier counting version dropped the shell tools and missed them). Drop tools
   the agents never use, since each tool definition costs every turn; add
   tools the agents worked around. Evidence: a specialist worker type carried
   a second shell tool, 2 calls against a very large number of Bash calls in one long run, a
   definition of about 2.5K tokens paid every turn. The same run's workers
   made many until-loop or sleep calls (39.5 min, mostly real compute) and
   re-read their whole context at each one; one wait call with
   `timeout: 600000` gets most of that gain with no tool change, and Monitor
   is a small further gain.
2. **Dispatch cost per agent type.** Turns, peak, re-reads of the same
   file, largest tool results and rework causes, from `context_audit.py
   --track`. Evidence, one run of workers: of all input, 25% was base, 45%
   tool results carried, 28% own output carried. These are raw token counts:
   nearly all of them were cache reads, so the cost saving is smaller than
   the token saving. Splitting each job at about 100K was estimated to save
   about 30% of tokens net, but a mid-job split is a token win and a time
   loss, while splitting by design (independent stages as parallel workers)
   is not (OBSERVED).

## Budgets

Per-agent start budgets belong with the agent's owner: keep them next to the agent
definition, or in your own notes, recorded when the audit runs. A budget is set loose by about 5k for the chars/4 error and tagged
HEURISTIC until audits show the trend. The worked example, with measured
baselines and the frontmatter policy that goes with them, is
`context-budgets.md`.

## What an audit records

One line per audit, kept with the budgets: base per agent type against
budget, dead-share estimate, listing size, MEMORY.md index size, main-thread
fixed overhead, growth items (hook injections per session, hand-back sizes).
The trend is the point; one audit is n=1.

## Evidence

- Agents read what the dispatch names (94 to 100%) and almost nothing else:
  one project's agents opened none of the available reference files on their own. Orchestrator rules
  held in a skill failed until a per-turn hook printed the number (OBSERVED,
  two runs).
- A worker started at about 122k, about 74% tool schemas from family-prefix
  tool lists; the trim brought a worker start to about 44k by self-report
  (OBSERVED); the script measured 53.9k median for the 32-tool worker in
  the same period.
- One orchestrator session at about 1 h 40 min: about a fifth of its
  context was subagent hand-backs and about a tenth per-prompt hook echoes; its
  subagents started at about 25 to 32k (self-reported split), 15 to 20k of
  it unused CLAUDE.md, MEMORY.md and listing (OBSERVED). Asking for PASS
  lines and a 3-line self-report halved a project agent's hand-back with the same
  information (one case).
- A fresh main session in a folder with no project layer, one session per
  step: 79.6K plain, 58.1K running as a trimmed orchestrator agent, 50.8K
  after three more changes: a second trim of the orchestrator's tool list,
  shorter descriptions (8,816 to 5,933 characters), and a `skillOverrides`
  listing cut (some skills name-only, some user-invocable-only). The skills
  listing went from 9.8K to 7.4K, so the listing cut is 2.4K of that 7.3K
  (MEASURED). In each project with enough sessions before and after, the
  orchestrator agent saved about 19 to 21K per main start (medians 77.3K to
  57.9K and 84.6K to 63.2K), all in tool schemas and MCP instructions.
- What was left after that: the realistic total of further start cuts was
  about 10 to 13% of a main's fixed start (an estimate, not measured). Over a
  long session, messages (tool output and reports) still dominate, so the
  habits in `context-habits.md` matter more than this. Not worth chasing: the
  app's system prompt, built-in tool docs, MCP server instructions.
- Ops scripts that print full logs flood a project agent's context (about 35k in one
  run); scripts write logs to a file and print PASS/FAIL (OBSERVED).
- Subagent peaks run far past their starts: in one sample, worker
  median start 122K, median peak 191K, p90 356K, max over seven times the
  median start (one worker, many calls); two specialist worker types reached
  four to five times it. What
  filled the largest: whole-file rewrites, retained thinking and re-viewed
  images (MEASURED). Start budgets alone miss this; the peak is the second
  number.
