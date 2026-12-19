---
name: xv-structure-check
description: Add a xiaoverse repo or folder check, or diagnose a commit blocked by the repo-checks pre-commit hook.
---

# Repo checks

The [repo checks contract](../../DESIGN.md#repo-checks) lists what runs. Run `repo-checks`
with no arguments to check the whole working tree, or pass repo-relative changed paths to
select on-change checks as the hook does.

## Add a check

- For a repository-wide rule, add a function in `tools/structure/bin/repo-checks` and
  register it as `always` or `on-change`. Use `always` when an edit anywhere can break a
  path or invariant elsewhere. Use `on-change` when the check only needs to run for folders
  the commit touches.
- For a realm or project rule, put the executable script in that folder and add
  `check = "relative/path/to/script"` to its `xiaoverse.toml`. It runs from that folder on
  changes to the folder and exits non-zero on failure.

## Resolve a failed commit

Read the paths in the output. Fix the reported link, source or folder check, then stage the
intended fixes and retry. If the hook created `CLAUDE.md` symlinks, review and stage those
links. An always check can flag a file outside the staged changes. Coordinate with whoever
owns that work if the fix would change a file they are editing. For partially staged files,
check that the staged diff includes the fix because the hook reads the working tree.
