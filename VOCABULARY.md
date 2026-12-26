# Vocabulary

What the patterns mean by these words. Your tool may use other names, so match on what a thing does.

## The basics

- **Agent**: an AI model that can take actions, such as reading files, running commands and editing. Your tool may call it an assistant.
- **Harness**: the program an agent runs in. It gives the agent its tools, loads its instructions and asks the user for permission. The cards often just say "your tool".
- **Session**: one continuous conversation with an agent, from its first message until it is closed or replaced. Your tool may call it a chat, a thread or a conversation.
- **Project**: one body of work with its own folder, files and instructions. Your tool may call it a workspace or a repository.

## What an agent knows

- **Context**: everything the agent can see at this moment, including instructions, messages, files it has read and tool output. Space is limited, and a very full context can make an agent slower and less reliable.
- **Starting context**: the part of the context that is already filled before the user's first request. It holds standing instructions, tool descriptions and lists of skills, and every new session pays for it again.
- **Standing instruction file**: a file the tool loads by itself at the start of every session. Your tool may call it a rules file, project instructions or custom instructions.
- **Skill**: written instructions for one kind of task, loaded only when that task comes up. If your tool has nothing like it, use a plain document and one line in the standing instruction file that says when to read it.
- **Automatic check**: a small program the tool runs by itself at a set moment, for example before an action or at the end of a session. It can add information or block the action, and your tool may call it a hook, a trigger or a guard.

## Splitting up work

- **Orchestrator**: the agent that talks to the user, decides what happens next and hands out tasks. It keeps its own context for decisions and leaves the detailed work to others. Your tool may call it the main or lead agent.
- **Leaf**: one kind of helper. It gets one task, does it itself and reports back. It does not start helpers of its own. Your tool may call it a subagent, a worker or a background task.
- **Helper**: an agent a session starts to do one task and report back. It belongs to the session that started it. Most helpers are leaves. A pattern may let one kind of helper start leaves.
- **Dispatch**: giving a task to a helper, and the message that does it. The message has to carry everything the helper needs, because a helper usually can't see the conversation it came from.
- **Report**: the short message a helper sends back when it is done. It has the result and where to find the details, not the details themselves.
- **Exclusive tool**: a program that only one agent can safely drive at a time, because two would collide. The Unity Editor is one example. Another is any program an agent runs by controlling the desktop, since there is only one mouse and keyboard.
- **Exclusive-tool work**: a task that drives an exclusive tool. One agent does all of it, never hands part of it on, and anyone else who needs the tool waits for their turn.
- **Lane**: one stream of work with its own goal and its own files, usually in its own session. Lanes can run side by side when they don't change the same things. A helper lane is the same idea inside one session: one parallel stream of helper work. Your tool may call this a track or a parallel task.

## Keeping work going

- **Session wrap-up**: a fixed checklist run before a session ends. It makes sure work is saved, notes are current, nothing is still running unnoticed, and lessons are written down. A handoff runs a cut version of it, without the lessons sweep.
- **Handoff**: ending one session on purpose and continuing the work in a fresh one. The new session starts from a written brief, not from the old conversation.
- **Handoff brief**: the document the new session reads first. It says what is done, what is still running, what comes next, and what the user has decided.
- **Successor**: the fresh session that continues the work after a handoff. It starts from the handoff brief.
- **Rolling handoff**: a handoff made while helpers are still running. The successor starts at once, and the old session stays open only to forward each helper's result until all have reported.
- **Supervising another session**: one session starts or follows another, gets short reports from it and corrects its course. The supervising session stays out of the detailed work. If your tool's sessions can't message each other, they can use a shared file, or the user can carry messages between them.
- **Coordinator**: the session doing the supervising. It starts or adopts another session, holds the results file, gets short reports and corrects the course.
- **Results file**: the file of a run's results and measurements. The coordinator owns it and writes it.
- **Corpus**: the files a skill or setup holds, with the numbers measured from them.
- **Package**: a group of patterns that suit each other and have a suggested build order. [PACKAGES.md](PACKAGES.md) lists each package. A package adds an order, not a requirement.
- **Part**: one pattern in a package. A part works alone, and none needs another part to work.
- **Lessons loop**: a routine for learning from mistakes. A lesson is noted when it happens, and later checked and worked into the skill, instruction or automatic check that would have prevented the mistake.

## Checks before an action

- **Trap**: a mistake that can be recognised from the text of one command, before the command runs.
- **Guard table**: the data file that lists the known traps, one row each.
- **Guard row**: one trap in the table: the tool, the pattern or named check, deny or warn, the one-line rule, and the evidence.
- **Named check**: a small function in the check's code that a row calls by name, for a trap one pattern cannot express.
- **Replay**: running a row's pattern over the commands of past sessions to count hits and false hits before the row goes live.
- **False block**: a command a deny row would refuse although it would have run correctly.
- **Inline script**: program text passed inside a shell command and not saved as a file first.
- **Inline document**: a block of text passed to a command inside the command itself. An inline script is one kind.
- **Fail open**: when an automatic check has a fault or cannot finish, it lets the action through. It may say so, but some faults give no sign. The opposite, fail closed, refuses the action.
- **Secret scanner**: a command-line program that searches files or git history for strings that look like keys, tokens or passwords, and reports each one with the file and the id of the rule that matched.
- **Unpushed commits**: the commits reachable from the current branch head that no remote-tracking branch has. In git: `HEAD --not --remotes`.
- **Redact**: the scanner replaces the secret's value in its output with a placeholder.
- **Remote**: another copy of the repository that commits are pushed to, usually on a host.
- **Remote-tracking branch**: your repository's local record of where a branch on a remote stood at the last contact.
- **Structured output**: results in a fixed format that a program can read, such as JSON.
- **Allow-list**: a list of what an automatic check lets through. For the secret scanner, the matches it is told to ignore. For helpers, the leaf types a helper may start.

## Testing a rule

- **Rule**: any written instruction meant to change what an agent does: a skill, an agent's own instruction file, or a line in the standing instruction file.
- **Fresh agent**: an agent that starts with none of the current conversation. It still gets the standing instructions your tool loads, and it can open any file it can reach.
- **Brief**: the text of one dispatch: the task, the limits and what to send back.
- **Baseline run**: the task given to a fresh agent without the rule, to see what goes wrong. When you edit a rule, the baseline is the rule as it stands.
- **Design note**: the plan someone wrote for the rule before or while building it. An agent that reads it knows what the rule wants.
- **Control**: the no-rule arm of a wording test. The same thing as a baseline run, repeated next to each wording.
- **Pressure scenario**: a test task built to make the agent want to break the rule, with several pressures at once and a forced choice.
- **Role**: one kind of agent by what it does with the rule: builds with it, dispatches the build, writes instructions for others, and so on.
- **Behaviour test**: a role's real instructions given to a fresh agent, graded on a short table of pass and fail conditions.
- **Copy source**: the file a role copies from when it does not read the rule, such as a template or the last job's output.
