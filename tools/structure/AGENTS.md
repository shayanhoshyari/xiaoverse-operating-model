# Description

Sets up this checkout, checks it on commit and holds the conventions for maintaining xiaoverse.

# Boundaries

- The `structure` command, which checks guidance and generates its links, is the submodule in
  `tools/agent-structure/`; its [DESIGN.md](../agent-structure/DESIGN.md) is the contract.
- [DESIGN.md](DESIGN.md) specifies what this folder adds: setup and repo checks.
- `skills/` holds the conventions for plans, tools, design docs, AGENTS.md files and skills,
  the folder cleanup workflow and the context breakdown.
- `bin/repo-install` and `scripts/repo_install.py` set up this checkout and its services.
- `bin/repo-checks` and `scripts/repo_checks.py` check the working tree.
  `git-hooks/pre-commit` passes staged paths in hook mode; the post-operation hooks sync generated outputs.
- `bin/ty-script` runs `scripts/ty_script.py` to type-check PEP 723 scripts in their own environments.
- `tests/` covers the scripts and hooks; the `Makefile` holds `make lint test`.

# Guidelines

- Set up this repo with `repo-install`. A tool's own `install` is for using that tool without this repo.
- Run `make lint test` in this folder before a commit.
