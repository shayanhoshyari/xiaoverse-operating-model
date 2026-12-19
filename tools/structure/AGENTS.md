# structure

- `skills/` holds the conventions for plans, tools, design docs, AGENTS.md files and skills, and
  the folder cleanup workflow.
- `install` registers tools and global skill exports for the whole repo. [DESIGN.md](DESIGN.md)
  specifies its behavior.
- `bin/repo-checks` checks the working tree. `git-hooks/pre-commit` passes it the staged paths.
- `repo_checks_test.py` tests the checker and hook. From the repo root, run
  `uv run --quiet --with pytest pytest tools/structure/repo_checks_test.py`.
- `install_test.py` tests the repo-wide installer and the published install pair. From the repo
  root, run `uv run --quiet --with pytest pytest tools/structure/install_test.py`.

Each published tool that registers something carries the same byte-identical `install` and
`uninstall` pair. `install` operates on its own tool folder and accepts `--repo PATH` for
`{{REPO}}` in LaunchAgent templates. `uninstall` runs `install --uninstall`, which removes that
tool's links, MCP entries and LaunchAgents. To change the pair, edit one copy, copy it to the
other published tools (`google`, `microsoft`, `agent-server` and `md-viewer`), and run the tests.
