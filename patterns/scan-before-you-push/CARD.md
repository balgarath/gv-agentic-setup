# Scan the unpushed commits for secrets before every push

Your agent can commit a key, a token or a password and push it within seconds, often without knowing the file held one. Once a secret is on a remote, the history keeps it.
Before a push that it recognizes, an automatic check scans the commits that already exist and are not yet pushed. If the scanner finds something, the check refuses the push and names the file and the rule that matched, without showing the secret.

## The problem
Your agent can commit a key, a token or a password and push it within seconds, often without knowing the file held one. You find out later, from a warning by the host or a stranger using the key.
Once a secret is on a remote (another copy of the repository that commits are pushed to, usually on a host), the history keeps it. Taking it out means rewriting history and replacing the secret.

## The idea
A written rule ("never commit secrets") does not stop this, because the agent often does not know that a file it staged holds a secret. So an automatic check runs before each shell command of the agent. An automatic check is a small program the tool runs by itself at a set moment; your tool may call it a hook, a trigger or a guard. When the command is a `git push`, the check runs a secret scanner over the current branch's commits that no remote has yet, and over nothing else. It sees those commits as they are before the command runs, so a commit made by the same command is not among them. A secret scanner is a command-line program that searches files or git history for strings that look like keys, tokens or passwords. It reports each one with the file and the id of the rule that matched. If it finds something, the push is refused, and the agent is told how many findings there are and the file and rule id of each, up to a set number. The message never holds the secret itself. A clean scan says nothing. Because only unpushed commits are scanned, a normal push needs a small scan, and old findings already on the remote are not reported again. In our version, a scan that cannot finish lets the push go ahead with a one-line warning, and a few failures of the check itself give no line at all. That choice has a cost, described under "What went wrong for us".

## How it works
Every "If your tool cannot do this" version below is untested. The main versions were seen in tests with a stand-in scanner, in one trial with a real scanner on a scratch repository, or in real sessions. Some details were only read from the code, not seen run, such as the 20 MB output limit, a version text the check cannot read, a scan part that cannot be loaded, and several `-C` options in one command. We have no record of the check blocking a real secret in use.

- **Spot the push.** The check looks at each shell command before it runs. A cheap first test asks whether the text holds the word "push". Then a stricter pattern, where upper and lower case matter, looks for these parts in order:
  - the start of the command, or one of `;`, `&`, `|`, a line break, `(` or `{`, then optional spaces
  - any number of `NAME=value` assignments, where the value may be quoted
  - `git`, with or without a program file extension
  - any number of `-C <path>` or `-c <setting>` pairs, where quoted values are allowed
  - spaces, then `push` as a whole word that is not followed by a hyphen

  Quotes around a whole argument are not parsed. This relies on an automatic check that runs before each shell command and can read the command text. If your tool cannot do this: use a git pre-push hook, a script in the repository that git itself runs before a push. Or put a line in the standing instruction file, the file your tool loads by itself at the start of every session: "before any push, run the scanner over the unpushed commits and stop on a finding". The line is weaker, because the agent can forget it.
- **Find the right repository.** The check scans the repository the push targets: the last `-C <path>` among that git call's own options if there is one, else the folder the command runs in. When several `-C` pairs are given, only the last is used. Git itself combines relative ones, so this can pick the wrong folder. When you build yours, resolve a relative `-C` path from the command's working folder. This is an improvement that the example does not have, so it is untested. It relies on being told the command's working folder. If your tool cannot do this: in a git pre-push hook, the folder is already the repository.
- **Scan only what is unpushed.** Unpushed commits are the commits reachable from the current branch head that no remote-tracking branch has. A remote-tracking branch is your repository's local record of where a branch on a remote stood at the last contact. In git's words, the range is `HEAD --not --remotes`. This relies on a scanner that accepts a commit range. If your scanner cannot do this: scan the whole history. That is slower, and it reports old findings again.
- **Call the scanner.** First comes a version call. Then the scan runs in the target repository, with the subcommand for scanning git history, the range `HEAD --not --remotes`, no banner, redaction on, and exit code 2 for findings. It writes a JSON report to standard output, so no report file is left behind. Take the option names from your scanner's own help. This relies on a scanner with these options. If your scanner lacks one: the bullets around this one give the weaker versions.
- **Never show the secret.** The scanner always runs with its redact option, which replaces the secret's value in the output with a placeholder. The message is built from three fields only: count, file and rule id. This relies on a scanner with a redact option and structured output, which means results in a fixed format that a program can read, such as JSON. If your scanner has no redact option: read only the file and rule fields and drop the rest.
- **Refuse with a useful reason.** On findings, the check refuses the push with this message: `Push blocked: <scanner> found N possible secret(s) in unpushed commits: <file> (<rule id>), ... Remove them from the history, then push again.` N counts all findings. The list holds each different file and rule pair once, at most 5, then ", and M more" for the other pairs. A missing file or rule shows as "?". This relies on a check that can refuse a command and give a reason the agent reads. If your tool can only warn: print the same message as a warning, and tell the agent in the standing instruction file to stop on it. Whether an agent that is refused removes the secret from the history, or tries another way to push, is untested.
- **Tell findings from errors.** The scanner is asked to exit with code 2 for findings. Code 0 is clean. Code 2 with a list that can be read and is not empty means findings. Anything else means the scan failed. This relies on a scanner whose exit code for findings can be set. If your scanner cannot do this: treat any non-zero exit with a readable findings list as findings.
- **Fail open.** Failing open means that when the check itself cannot finish, the action is allowed. If the scanner is missing, gives an error, writes findings the check cannot read, or passes the time limit or the output limit (20 MB), or if the scan itself breaks, the push is allowed. The agent gets one line that starts "Push secret scan skipped:" with one of five reasons:
  - the scanner was not found (also said when the version call fails or passes its time limit)
  - it timed out or failed to run
  - it returned an error
  - its output was not readable
  - internal error

  Some failures give no line at all: input the check cannot read, a scan part that cannot be loaded, and possibly a check that the tool stops at its own time limit. This relies on a check that can add a line to the agent's context (everything it can see at that moment) without refusing. If your tool cannot do this: fail closed, which means refusing when the scan cannot finish. Our version does not do that.
- **Limit the time.** The scanner's version call gets 4 s, the scan gets 20 s, and the tool's configuration gives the check as a whole 30 s. This relies on time limits for the programs the check starts. If you cannot set them: go without. A slow scan then holds the push until it ends.
- **Handle older scanners.** The check reads the scanner's version. It uses the newer subcommand for scanning git history when there is one, else the older scan command, pointed at the current folder as a git repository. A version text it cannot read counts as new. This relies on a version call. If your scanner has none: support one scanner version only. The older subcommand was covered only by a test with the stand-in scanner, never with a real old version.
- **Scan by hand after a skip.** When the warning line appears, a person or the agent scans the range by hand, as described under "How to tell it works". This relies on having the scanner on the command line. If your agent cannot run it: it hands the command to the user.

**What is missing here.** In our setup the scan is one part of a larger check that also runs other rules on each command, and the scan ran only after those other rules had let the command through. Only the scan is described here, with its own small starting script, and nothing of the scan is lost. Our setup also has no instruction that tells the agent what to do when it sees the "scan skipped" warning. You lose nothing compared with ours, but you should add one: step 5 under "Build it" does.

**Also untested:**
- The first push of a repository with no remote-tracking branches. The unpushed range is then the whole history, so the scan may be slow.
- Large repositories, large commits and binary files.
- Any scanner or system other than the ones the example was run with.
- Whether the tool gives any sign when it stops the check at its own time limit.
- The habit "commit first, push separately" as an instruction to an agent.

A push made outside the agent's shell tool, by the user or by another program, is not seen by the check.

## What you need
Must have:
- git.
- A secret scanner on the command line that can scan a commit range, redact its output, write structured findings, and set its exit code for findings.
- An automatic check that runs before each shell command, reads the command text and its working folder, and can refuse the command with a reason. Without it, use a git pre-push hook or an instruction line. The line is weaker, because the agent can forget it.

Nice to have:
- A way for the check to add one line to the agent's context without refusing. Without it, a skipped scan is silent, and failing closed is the safer choice.
- A runtime for the check's script.

## Build it
These steps are the plan; read the last step before you change anything.

1. Look at what your user already has: a secret scanner, a check that runs before shell commands, a git pre-push hook, a rule about secrets in the standing instruction file. An example for one harness is in [examples/](examples/). Read it for the mechanics and the wording, then fit it to your user.
2. Plan the smallest version that helps. The check sees `git push`, runs the scanner with redaction over the unpushed range in the push's repository, and refuses on findings with count, file and rule id. This is meant to stop the common case. Commit first and push in a separate command, or the new commit is not scanned.
3. Add the warning line with its reason for a scan that could not finish, or decide to fail closed. This makes a skipped scan visible.
4. Add the time limit on the scan. This keeps a slow scan from holding every push.
5. Add one line to the standing instruction file: when the "scan skipped" warning shows, scan the range by hand before doing anything else. Before the push, that is the unpushed range. After the push, it is the `<old>..<new>` range that the push printed, or the whole branch if the branch is new. This is meant to catch a skipped scan afterwards. Our setup does not have this line, so its wording is untested. The same file is a place for "commit first, push in a separate command", also untested.
6. Add the exit-code split between findings and errors, and the version check, if your scanner needs them.
7. Stop before you change anything. Go through "Ask your user first", fit the steps above to the answers, show your user the plan, and build once they agree.

## Ask your user first
1. **If the scan cannot finish, should the push go ahead with a warning, or be refused?** Fail open: a broken or slow scanner never stops work, but a secret can pass unscanned with one warning line. Fail closed: a scan that cannot finish refuses the push, so a missing scanner or a slow scan stops every push until someone fixes it. Fail closed does not cover the pushes under "What went wrong for us" that are not seen, or are scanned in the wrong place or range. It also has to handle the failures that give no line. Fail closed suits a repository that is public or holds real credentials.
2. **Which scanner do you use or want, and which rules should it follow?** The check passes on the scanner's verdict. The scanner's own rule file or allow-list (its list of matches it is told to ignore) decides what counts as a secret. The answer also decides whether you need the exit-code split and the version check.
3. **How long may a push wait for the scan?** We use 20 s. A longer limit means fewer skipped scans and slower pushes. It must stay below the limit your tool gives the whole check (30 s for us), with room for the version call. If you use the example, one of its tests demands the 20 s value, so change that test together with the limit.
4. **Should this cover every project, or only one?** The answer decides where you install the check.
5. **Do you push in ways the check would miss?** Ask about each of these:
   - a commit and a push in one command
   - other options between `git` and `push`
   - a push after a wrapper word such as `time`, inside quoted text for another shell, or through a git alias
   - `cd` into another repository and then push
   - pushes of other branches or tags
   - several pushes in one command
   - pushing the same commits first to a private remote and then to a public one

   Each case you want covered needs new code that our version does not have.
6. **How many findings should the refusal list?** We list 5 pairs, then a count of the rest. The answer sets that number.

## Other agents
The example runs before each shell command of the agent. It reads the command and the working folder from the tool's input. If the text holds "push" and matches the push pattern, it asks the scanner for its version, with a 4 s limit. Then it runs the scanner in the push's repository over `HEAD --not --remotes`, with redaction, structured output, exit code 2 for findings and a 20 s limit. It then decides:
- Exit 0: no output, and the push runs.
- Exit 2 with a readable list that is not empty: it refuses, with the count, the "file (rule id)" pairs and the instruction to remove them from the history.
- Any other result of the scan: it allows the push, with one "Push secret scan skipped:" line.

How far it was run:
- The scan part ran in real sessions, inside our larger check.
- The scan part and its small starting script ran in one trial with a real scanner, outside a session.
- The handling of unreadable input and the older-subcommand branch are covered only by tests.
- The configuration lines have not been run as written in the example.

In your own tool, look for:
- a moment before a shell command runs where your own program can start
- the command text and the working folder in what that program receives
- a way to refuse the command with a reason the agent reads
- a way to add a line for the agent without refusing
- a setting for how long that program may run

If there is no such moment, look at a git pre-push hook, then at the standing instruction file. Neither was tested. A pre-push hook should not miss a commit made in the same command as the push, because git runs it after the commit exists.

## What went wrong for us
- **The scan was skipped on two pushes.** The check was installed and the scanner was present, but the scan was skipped on both, and both pushes went out without it. A scanner timeout is one possible cause, but it is not proven: the check's message, "timed out or failed to run", is the same for a time limit and for a scanner that fails to start. A later timing of the same scan on a small repository took under one second, so we could not reproduce it. It is not fixed. The lesson we drew was to scan the pushed range by hand. We have no record of whether that was done, and none of a leak.
- **The warning is easy to pass over.** It is one line among the output of a push that succeeded. We think it was passed over in the case above, but that is not proven. Nothing in our setup makes the agent act on it, which is why step 5 under "Build it" adds a line.
- **Some pushes are missed or scanned wrongly.** None of the kinds below is fixed, and there may be others.
  1. A commit and a push in one command, such as `git add . && git commit -m x && git push`. The check runs before the whole command, so the new commit does not exist yet. The scan covers the older commits, says nothing if they are clean, and the new commit goes out unscanned. The same holds for an amend and a push in one command. We saw this once, in a scratch repository with a real scanner, calling the scan part directly and not through an agent session. With a fake token staged, both one-command forms gave no refusal and no warning. After the commit, a plain `git push` was refused. The habit that closes this gap: commit first, then push in a separate command. The check does not enforce it.
  2. `git --no-pager push`, or any other option between `git` and `push` except `-C` and `-c`, is not seen as a push. Nothing is scanned. We saw this in a probe of the check.
  3. A push that does not stand where the pattern looks is not seen: after a word such as `time` or `then`, inside a command passed as quoted text to another shell, or through a git alias. We saw this in probes.
  4. `cd other-repo && git push` is seen, but the scan runs in the folder the command started in, not in `other-repo`. We saw this in a probe.
  5. `git push origin other-branch`, a push of all branches and a push of tags scan the current branch, not what is pushed. We read this from the scan range, which starts at the current branch head.
  6. A commit that is already on any remote is skipped. After a push to a private remote, a push of the same commits to a public remote scans none of them. A hand scan of the unpushed range is empty too. We saw this in a scratch repository with two local remotes and a stand-in scanner.
  7. With two pushes in one command, only the first one's repository is scanned. We saw this in a probe.
- **A `-C` path the check cannot open makes the scanner fail to start.** Examples are a home-folder shorthand, a variable, or a path form the system does not know. The push goes ahead with the "timed out or failed to run" warning, although the scanner is there. We saw this with a real scanner. A relative `-C` path is resolved from the folder the check itself runs in, not from the command's working folder, so it can point at the wrong place. We read that from the code.

## How to tell it works
- **Run the example's tests, if you use the example.** Expect all to pass. No real scanner is needed.
- **Push something clean.** In a scratch repository with a remote, commit a clean file and let the agent push. Expect the push to run and the check to say nothing.
- **Push a fake token.** Commit a file with a fake token in a format your scanner knows. Then, in a separate command, let the agent push. Expect a refusal that names the file and the rule id, with the token nowhere in the message.
- **Scan a range by hand.** Before a push, run the scanner over `HEAD --not --remotes` with redaction and no time limit. If the fake token is still committed and unpushed, expect the finding, redacted. After a push that range is empty, because the remote now has the commits. Use the `<old>..<new>` range that the push printed. A new branch has no such line, so scan the whole branch. If a scan finds a real secret that is already pushed, replace the secret first, then clean the history.
- **Signs that it is NOT working:**
  - The line "Push secret scan skipped:" appears. The scan did not run, so scan by hand as above.
  - A push of a planted fake token goes through.
  - A refusal message holds a secret value.

## Goes well with
This pattern works by itself. None of these is required.
- "Turn a repeated mistake into a guard", `patterns/turn-a-mistake-into-a-guard/`: a table of known traps checked before each command. It adds a place for a rule that refuses a push with another option between `git` and `push`, such as `--no-pager`, while `-C` and `-c` stay allowed. That covers one of the missed cases above. This rule was not built or tested.
- "A session wrap-up checklist that feeds a human-approved lessons loop", `patterns/wrap-up-and-lessons/`: end-of-session checks and filed lessons. It adds a moment where a "scan skipped" warning that was passed over is noticed and turned into a fix.

## As of
2026-12-24. The scanner's subcommands, options and exit codes are likely to go stale first.
