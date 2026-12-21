---
name: xv-structure-tool
visibility: [tools/AGENTS.md]
description: Use when adding or reshaping a tool in xiaoverse, including choosing where code belongs and registering commands, skills, MCP servers or LaunchAgents.
---

# Tools

Code lives with what it serves. Put code used by one realm or project in that folder. Put a
general ability usable from anywhere in `tools/<tool>/`, with PEP 723 scripts under `scripts/`
or a `uv` package in the tool folder. Knowledge lives in its owning realm. For a tool's
`DESIGN.md`, use `xv-structure-agents`.

## Code layout

- Python lives in `.py` files. Every `bin/<cmd>` is a short sh wrapper, never a symlink.
- A script tool's wrapper resolves its own path, so relative paths in the script's header
  resolve even when run through `.agents/bin`:

  ```sh
  #!/bin/sh
  exec uv run --quiet --script "$(dirname "$(dirname "$(realpath "$0")")")/scripts/<name>.py" "$@"
  ```

- Every `.py` in a script tool, tests and helpers included, has a PEP 723 header listing what it
  imports.

## Lint

A [tool with code](../xv-structure-check/SKILL.md#what-the-checks-enforce) needs a
`make lint` target. It must never rewrite files, including lockfiles. A submodule runs its own
lint in its own repo.

- In a uv project, run `ruff check`, `ruff format --check` and `ty check` through
  `uv run --locked`.
- For Python scripts, pin Ruff and ty. Run `uvx ruff@<version> check .` and
  `uvx ruff@<version> format --check .`. Pass every
  `.py` to `../structure/bin/ty-script` with `TY="uvx ty@<version>"`.
- In an npm project, run `npx --no-install biome check .` and
  `npx --no-install tsc --noEmit` with the project's pinned tools.
- For shell scripts, use the interpreter's syntax check, such as `zsh -n statusline.sh`.

## Registration

A tool registers what it has by folder name.

| Path | Registers |
|---|---|
| `bin/<cmd>` | A command run straight from the repo |
| `skills/<name>/SKILL.md` | A skill source, linked wherever guidance depends on it |
| `mcp/<server>.json` | A canonical MCP server definition, with stdio command or remote URL |
| `launchd/<label>.plist` | A LaunchAgent template. Use `{{HOME}}` for the home directory, `{{REPO}}` for the repo root, `{{DIR}}` for the tool folder, `{{UV}}` for the absolute path to `uv`, and `{{PATH}}` for the checkout's .agents/bin, directories of `uv` and `claude`, and system paths. |

Define each server once in an `mcp/` file. Server names start with `xv-`. Declare dependencies
in the guide’s YAML `extra-mcp` list. `structure sync` delivers inherited dependencies to each
harness. Its `visibility` works as for a skill.

For writing a skill, where skill sources live and how they are discovered, use
`xv-structure-agents`. Tool folders, commands and public repos have no `xv-` prefix. A
command's `--help` names its skill, or the subcommand's help does when the skill covers only
that subcommand. An error the agent can fix names the skill or command that fixes it.

Put state under `$XDG_STATE_HOME/<tool>/` and login cookies in `~/.secrets/`. Keep one-time admin
setup in the tool and name it in the root `SETUP.md`.

## A tool with its own repo

Add it as a git submodule under `tools/`. Its own `.gitignore` covers the generated links
(`CLAUDE.md`, `.agents/skills/`, `.claude/skills`, MCP configurations), so a sync here does not
leave it with untracked files.

## Examples

[Google](../../../google/) shows a packaged tool in its own repo. A script tool is smaller:

```text
tools/
  <tool>/
    scripts/<name>.py
    bin/<cmd>
    Makefile
    skills/xv-<name>/SKILL.md
```

Git hooks sync generated commands, skills and MCP configurations. Run `structure sync`
to apply edits immediately. Run
`tools/structure/bin/repo-install` after changing service registration.
