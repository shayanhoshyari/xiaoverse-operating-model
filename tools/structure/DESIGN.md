# Installer

Run `tools/structure/install` from anywhere. It finds the repo from its own location and honours
`HOME`. It links or registers tools and global skill exports and runs no tool's scripts.
Tool layout and template placeholders are defined in [xv-structure-tool](skills/xv-structure-tool/SKILL.md#registration).

| What | Where it goes |
|---|---|
| `tools/*/bin/<cmd>` | symlink `~/.local/bin/<cmd>` |
| `tools/*/skills/<name>/` (with a `SKILL.md`) | symlinks `~/.claude/skills/<name>`, `~/.agents/skills/<name>` (Codex), `~/.gemini/config/skills/<name>` (Antigravity) |
| `global_skills` in `realms/*/xiaoverse.toml` and `projects/*/xiaoverse.toml` | the same three skill folders, linked from that folder's skills folder |
| `tools/*/mcp/<server>.json` | MCP server `<server>` in each harness, below |
| `tools/*/launchd/<label>.plist` | filled in and copied to `~/Library/LaunchAgents/<label>.plist`, below |
| `tools/structure/git-hooks/` | this checkout's `core.hooksPath`, if unset |

The installer ignores other tables in `xiaoverse.toml`, including scheduled tasks.

A skill or command name used twice, or a `global_skills` entry with no matching skill, is an
error: the rest still runs, and the script exits non-zero at the end.

MCP servers. A bare `command` that is one of the linked `bin/` commands is registered as
`~/.local/bin/<cmd>`, so it does not depend on the harness's `PATH`. Each harness is skipped, with
a one-line note, when its CLI is not on `PATH` or its config folder is missing. For each server
the current entry is read and compared on command, args and env; only a difference is written:

| Harness | Reads | Writes |
|---|---|---|
| Claude Code (user scope) | `mcpServers` in `~/.claude.json` | `claude mcp remove -s user`, then `claude mcp add-json -s user` |
| Codex | `codex mcp get <name> --json` | `codex mcp remove`, then `codex mcp add <name> --env K=V -- <cmd> <args>` |
| Antigravity | `mcpServers` in `~/.gemini/config/mcp_config.json` | `agy mcp add --env K=V <name> -- <cmd> <args>`, which replaces an entry |

Servers without an `mcp/` file are never touched, so removing a file leaves its registration in
place.

The installer fills in the documented LaunchAgent template placeholders and copies the resulting
plist because macOS can refuse a symlink. It loads or reloads the job when the installed file
differs or the job is unloaded. The repo-wide installer keeps existing LaunchAgents installed,
even if their templates are removed. A published tool's `uninstall` removes its own LaunchAgents.

Stale links. In the three skill folders and `~/.local/bin`, a symlink that points into this repo
and is not one this run creates is removed, with a line printed. Real files and folders, and links
pointing outside the repo, are never touched.

Re-running against a current installation is a no-op and prints `up to date`.
`--no-mcp` and `--no-launchd` leave the harness configs and launchd alone, for trying it against a
temporary `HOME`.

## Repo checks

`repo-checks` checks the xiaoverse working tree. With no arguments it checks every folder.
The pre-commit hook passes NUL-separated, repo-relative staged paths. A staged rename supplies
both paths. Staged paths select which on-change checks run. Every check reads the working tree,
so a fix in the working tree can pass even when it is missing from a partially staged commit.

Repo checks are functions in `bin/repo-checks`. Each runs in one of two modes.

| Mode | Checks |
|---|---|
| Always | Ensure every tracked or non-ignored `AGENTS.md` has a sibling `CLAUDE.md` symlink to it. Create missing symlinks and fail with a message to stage them and retry. Report incorrect existing entries. |
| Always | Check paths throughout the repo outside individual projects, including the root, `realms/` and `tools/`. |
| On-change | Check paths throughout each touched project, including links and sources that point outside it. |

Path checks use md-viewer's relative Markdown link and heading rules. They reject links into
`tmp/` and links into an `archive/` from outside its owning folder. They also check that local
paths under `[tool.uv.sources]` in a `pyproject.toml` or PEP 723 script point to directories.
A link to a file listed in a `files.toml` manifest of an enclosing folder passes even when
the file isn't pulled.
The root `md-viewer.toml` supplies the path check's ignore list, including `.repos` external clones.

Folder checks always run on-change. A realm or project can set a top-level
`check = "relative/path/to/script"` in its `xiaoverse.toml`. The executable script runs from
the owning folder. A non-zero exit fails the commit.
