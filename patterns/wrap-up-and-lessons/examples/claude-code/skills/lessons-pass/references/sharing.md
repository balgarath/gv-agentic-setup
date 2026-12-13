# Publishing a skill publicly

OBSERVED (two publishes); technique, not rule.

- Copy into a staging folder by explicit allowlist; never copy-then-delete.
- Strip `local/` and `projects/`, but ship empty stub READMEs so the intake
  loop keeps its destinations.
- `scripts/light_checks.py` has no owner paths: `--memory-index` has no default (no memory-index
  line unless you name a file), and `GLOBAL_ALWAYS` lists only `CLAUDE.md`; a shared copy sets its own.
- Run `check_values.py`'s pointer scan on the staged copy for dead links.
- Grep for personal strings with an exception list (the scrub nearly mangled
  an unrelated word that contains a personal string). Regex secret scan when gitleaks or
  trufflehog is not installed.
- Commit identity: agent commits inherit the global git identity, and no
  content scan sees commit metadata or earlier blobs. Delete `.git`, re-init,
  set a repo-local `user.email` to the owner's public noreply address (the
  addresses themselves live in `local/`, not here), commit once fresh, and
  have the final reviewer run `git log -p --all`.
- A fresh reviewer with no prior conclusions loops until CLEAN. The first
  publish took 3 review rounds plus a cleanup;
  each round found leaks the greps missed: private file names, research
  finding IDs, setup details, sentence breaks left by the scrub.
