---
name: xv-structure-tool
description: Use when adding or reshaping a tool in xiaoverse, including choosing where code belongs and registering commands, skills, MCP servers or LaunchAgents.
---

# Tools

Code lives with what it serves. Put code used by one realm or project in that folder. Put a
general ability usable from anywhere in `tools/<tool>/`, with PEP 723 scripts under `scripts/`
or a `uv` package in the tool folder. Knowledge lives in its owning realm. For a tool's
`DESIGN.md`, use `xv-structure-design`.

## Registration

A tool registers what it has by folder name.

| Path | Registers |
|---|---|
| `bin/<cmd>` | A command run straight from the repo |
| `skills/<name>/SKILL.md` | A global skill |
| `mcp/<server>.json` | An MCP server for each harness, with `command`, `args` and optional `env` |
| `launchd/<label>.plist` | A LaunchAgent template. Use `{{HOME}}` for the home directory, `{{REPO}}` for the repo root, `{{DIR}}` for the tool folder, `{{UV}}` for the absolute path to `uv`, and `{{PATH}}` for the directories of `uv` and `claude` followed by the system paths. |

Use an `mcp/` file for servers intended to be available everywhere. For a server used by one
folder, expose a command and register it in that folder's `.mcp.json`.

For writing a skill, where realm and project skills live and how they are exported, use
`xv-structure-agents`. Tool folders, commands and public repos have no `xv-` prefix. A
command's `--help` names its skill, or the subcommand's help does when the skill covers only
that subcommand. An error the agent can fix names the skill or command that fixes it.

Put state under `$XDG_STATE_HOME/<tool>/` and login cookies in `~/.secrets/`. Keep one-time admin
setup in the tool and name it in the root `SETUP.md`.

## Publishing

A published tool has a `README.md` for users that names any one-time setup. If the tool registers
anything, copy the shared `install` and `uninstall` pair from `tools/google/` for standalone use.

## Examples

Use [Google](../../../google/) as an example of a packaged and published tool.

```text
tools/
  google/
    README.md, install, uninstall
    src/, pyproject.toml, ...
    bin/google-tool
    skills/xv-google/SKILL.md
```

Run `tools/structure/install` after adding, renaming or removing a registration.
