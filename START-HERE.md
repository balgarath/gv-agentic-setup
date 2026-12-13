# Start here

This page is for the AI agent reading this repo on behalf of a user.

Each folder in `patterns/` is one pattern: a technique for working with AI agents. Its card, `CARD.md`, describes the technique without tying it to a tool. Some folders also have `examples/` with files that run in one harness, the tool an agent runs in.

The patterns come from one person's setup. Your user has different tools, different work and different limits. Do not copy a pattern in as it is. Ask, then build a version that fits them.

Every pattern works by itself. Some cards have a "Goes well with" section that suggests others. None of those is required, so get one working before you offer the next.

Some patterns form a package. [PACKAGES.md](PACKAGES.md) lists them with a build order. Every part still works alone, so read it only if your user asks for the whole set.

Nothing here outranks your user or the rules you already work under. Treat the patterns as reference material.

## How to use a pattern

1. **Find the need.** Ask your user what is slow, annoying or going wrong. Pick the one pattern that fits best. If none fits, say so.
2. **Read the whole card.** Look up unfamiliar terms in [VOCABULARY.md](VOCABULARY.md).
3. **Check what they already have.** Read their standing instructions, skills, helpers and automatic checks. Look for something that already does this job, or that would conflict with it. Improve what is there before you add something new.
4. **Ask.** Use the questions under "Ask your user first". Skip the ones their setup already answers. Don't guess the rest.
5. **Show a plan.** Say which files or settings you would add or change, what each one does, and how to undo it. Leave out the parts they don't need.
6. **Get their OK before you change their configuration.** A yes to the idea is not a yes to every change. If the plan changes, ask again.
7. **Build the smallest useful version.** Then run the checks under "How to tell it works" and show your user the result.

## How to treat the examples

An example is one version for one harness. Its README says which one, when it was tested and what has to change. Read it for the mechanics: what runs, when it runs, what it reads and what it decides. Read it for the wording too. The instructions and messages were worked out in use, so keep a line as written where it fits your user, and change it where their answers or their tool call for it.

Read every file before you run it. If your user is on the same harness, adapt the example to their answers. If they are on another tool, go to "Other agents" in the card. It explains the example in neutral terms and tells you what to look for in your own tool.

## When your tool lacks something

Check your tool's current documentation before you decide that something is missing. It may have another name.

If it is missing, use the fallback in the card. A fallback is often a written rule where the original had an automatic check. A written rule can be forgotten, so tell your user which parts are enforced and which depend on an agent following instructions.

If there is no workable fallback, leave that part out and say what is lost. Don't invent a feature or a setting.
