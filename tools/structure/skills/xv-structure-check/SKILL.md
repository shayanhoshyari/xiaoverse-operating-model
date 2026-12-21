---
visibility:
  - AGENTS.md
  - tools/structure/skills/xv-structure-plan/SKILL.md
  - tools/structure/skills/xv-structure-tool/SKILL.md
name: xv-structure-check
description: Add a xiaoverse repo or folder check, or diagnose a commit blocked by the repo-checks pre-commit hook.
---

# Repo checks

Run `repo-checks` with no arguments to check the whole working tree, or pass repo-relative
changed paths to select on-change checks as the hook does.

## What the checks enforce

- Structure validates the guidance graph, visibility, format, discovery links and MCP configurations.
  Pre-commit reconciles the outputs and validates the staged guidance snapshot.
  Post-checkout, post-merge and post-rewrite sync the outputs after Git updates the checkout.
- Relative links and heading anchors in markdown resolve.
- No link points into a `tmp/` folder.
- A link into an `archive/` comes only from inside the folder that holds it:
  `realms/life/plans/x.md` may link to `plans/archive/y.md`, `realms/life/now.md` may not.
- A local `[tool.uv.sources]` path, in a `pyproject.toml` or a PEP 723 header, points to a
  directory.
- A tool with code has a `lint` target in its Makefile and `make lint` succeeds. Submodules are
  left to their own repos. A tool has code if it contains any tracked or non-ignored file outside `skills/`,
  `mcp/` and `launchd/` other than Markdown. The checker does not detect file changes
  made by the target.

## Add a check

- For a repository-wide rule, add a function in `tools/structure/scripts/repo_checks.py` and
  register it as `always` or `on-change`. Use `always` when an edit anywhere can break a
  path or invariant elsewhere. Use `on-change` when the check only needs to run for folders
  the commit touches.
- Cover it in `tools/structure/tests/`.
- For guidance discovery exclusions, set the repo-relative glob patterns in
  `[guidance] exclude` in the root `structure.toml`.

## Resolve a failed commit

Read the paths in the output. Fix the reported link, source, or lint finding, then
stage the intended fixes and retry. Generated discovery links need no staging. Fix lint findings with the linter's own fixer, run in the tool folder: for Python,
`ruff format` and `ruff check --fix` (`uv run` in a uv project, `uvx ruff@<pinned version>` in a
script tool); for npm tools, `npx biome check --write`. ty and tsc findings are fixed by hand.

An always check can flag a file outside the staged changes. Coordinate with whoever owns that
work if the fix would change a file they are editing. For partially staged files, check that the
staged diff includes the fix because content checks read the working tree. Guidance also checks the Git index.
