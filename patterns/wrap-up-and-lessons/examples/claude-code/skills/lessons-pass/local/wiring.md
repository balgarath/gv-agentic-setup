# Local wiring for lessons-pass (the owner's conventions)

This copy is a template. Delete the folder, if it holds your real values, when you share the skill. SKILL.md depends on it only for the owner's end-of-session step; without this folder, name your own. The lines below are a template of your wiring, with `<...>` placeholders: put your own in before the first pass.

- **The deposit trigger** is `<your wrap-up command>`, mandated for every session by
  `<where you mandate it>`. Its intake sweep deposits to each
  skill's `INTAKE.md`, and its counts step runs
  `scripts/intake_list.py --counts`. `<whether a hook runs it, or "none">`.
- **The repo** is `<your config folder, or "none">`, remote `<your private remote>`, commits straight to `<your default branch>`.
  Stage only the files a pass touched; `<the files that belong to the harness and other sessions>`.
- **Mining and measure scripts** (the loop's every-pass inputs and net
  ledger): `<the command of your mining script, or "none: deposits only">`
  (SKILL.md, Inputs) and `<the command of your measure script, or "none: wc
  table by hand">` (SKILL.md, Net ledger). Baselines for the
  growth signal, and file copies for projects with no repo: `<your baselines folder>`.
- **Must-survive classes** (`<your classes, one per line>`).
- A trap that fires on a recognisable tool
  call is proposed as a guard row (a line in an automatic check that blocks or
  warns on that call; caps are `<your global row cap>` rows in the global guard table and `<your project row cap>` in a
  project's, starting values to adjust)
  with replay numbers (how often the row would have fired in past sessions),
  not as prose.
- **The reviewer agent** writes one file only: the review file its brief names.
  Name that file in the brief; it writes the review there and hands back the
  verdict and the path. Do not retype a review to disk.
- **Who answers the approval message:** ask your user how much they want to type. If a few words, keep the
  table short and lead each row with the recommended answer, so "go" is a
  complete reply.
- **Plugin skills are read-only:** never edit installed copies under
  `<your plugins folder>`; edit the plugin's source repo and rebuild.
- **Publishing:** the repo-local git identity for published copies is `<your public noreply address>`; method in `references/sharing.md`.
