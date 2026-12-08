# tools

How code that agents use is laid out in this repo, and how `tools/install` makes it available to
Claude Code, Codex and Antigravity (`agy`).

## Rules

1. **Code lives with what it serves.** Code for one realm or project sits in it, e.g. a skill's
   script beside the skill. Code that is a general ability, usable from anywhere, is a tool, in
   `tools/<tool>/`. Knowledge lives in the realm that owns it.
2. **A tool registers what it has by folder name**, with no config file. The nesting is the same
   for every tool, even a one-script one.
   - `bin/<cmd>`: a command, run straight from the repo, so edits are live and nothing is built.
   - `skills/<name>/`: a skill, always global.
   - `mcp/<server>.json`: an MCP server registered with every harness. The file holds the command
     and its arguments, as an `.mcp.json` entry does: `{"command": ..., "args": [...]}`, with an
     optional `"env"`.
   - `launchd/<label>.plist`: a daemon.

   `tools/install` links or registers these and does nothing else: it runs no tool's scripts.
3. **One-time admin setup is a script or command in the tool, named in the root `SETUP.md`**
   (the machine's one-time steps, left out of this snapshot): a sign-in, the agent server's
   sudoers entry.
4. **A published tool also carries what a stranger needs**: a `README.md` as its front page, and
   its own `install` and `uninstall`, which do for one tool what `tools/install` does here. A
   tool with nothing for `tools/install` to register has no pair. The README names any one-time
   setup. None of the three is used inside xiaoverse.

   The pair is generic and byte-identical in every published tool: `install` treats its own
   folder as the one tool and adds `--repo PATH` for `{{REPO}}`, and `uninstall` runs
   `install --uninstall`, which removes only links, MCP entries and LaunchAgents that are this
   folder's.
5. **Realm and project skills live in `.agents/skills/`.** Each `.claude/skills` is a link to it.
6. **A realm's `xiaoverse.toml` says what it exports**: the skills that are global, and its
   scheduled tasks. `tools/install` reads every realm's file, so adding either touches nothing
   outside the realm. A project that exports something has one too. Tools have none.
7. **A task is a realm skill with a schedule**, listed in that file. Tools have no tasks.
   `tools/install` ignores tasks until there is a runner.
8. **Skills name no harness.** A tool's skill calls its command by name. A realm skill's own
   scripts are not on `PATH`; it names them by a path relative to its `SKILL.md`. Frontmatter is
   only `name` and `description`.
9. **Skill names start with `xv-`**, global and realm ones alike, so `/xv` lists them. Tool
   folders, commands and public repos have no prefix. A published tool's skill keeps it.
10. **MCP only where it earns it.** A server that should not be everywhere has no `mcp/` file: it
    is just a command, and a folder that wants it names it in its own `.mcp.json`.
11. **Tool state goes in `$XDG_STATE_HOME/<tool>/`**: config, logs, state. Login cookies stay in
    `~/.secrets/`.

## Layout

```text
tools/
  DESIGN.md
  install                       # links commands, skills and daemons; registers MCP servers
  google/
    README.md, install, uninstall   # because it is published
    src/, pyproject.toml, ...
    bin/google-tool
    mcp/google-mcp.json
  agent-server/
    README.md, install, uninstall
    scripts/...
    bin/agent-server
    skills/xv-agent-server/SKILL.md
    launchd/com.xiaoverse.agent-server.plist
realms/life/
  xiaoverse.toml
  .agents/skills/
    xv-todo/SKILL.md
    xv-daily-digest/
      SKILL.md
      scripts/...
  .claude/skills -> ../.agents/skills
```

```toml
# realms/life/xiaoverse.toml
global_skills = ["xv-todo"]

[tasks.daily-digest]            # shape only: no runner yet
skill = "xv-daily-digest"
schedule = "08:00"
```

## How tools/install works

Run `tools/install` from anywhere; it finds the repo from its own location and honours `HOME`.

| What | Where it goes |
|---|---|
| `tools/*/bin/<cmd>` | symlink `~/.local/bin/<cmd>` |
| `tools/*/skills/<name>/` (with a `SKILL.md`) | symlinks `~/.claude/skills/<name>`, `~/.agents/skills/<name>` (Codex), `~/.gemini/config/skills/<name>` (Antigravity) |
| `global_skills` in `realms/*/xiaoverse.toml` and `projects/*/xiaoverse.toml` | the same three skill folders, linked from that folder's skills folder |
| `tools/*/mcp/<server>.json` | MCP server `<server>` in each harness, below |
| `tools/*/launchd/<label>.plist` | filled in and copied to `~/Library/LaunchAgents/<label>.plist`, below |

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

LaunchAgents. A template's placeholders are filled in: `{{HOME}}`, `{{REPO}}`, `{{DIR}}` (the
tool's folder), `{{UV}}` (absolute path to `uv`) and `{{PATH}}` (the folders of `uv` and
`claude`, then the system ones). The result is copied, not linked, since macOS can refuse a
symlinked plist, and the job is reloaded only when the file changed or the job is not loaded.
It never removes a LaunchAgent; a published tool's `uninstall` does.

Stale links. In the three skill folders and `~/.local/bin`, a symlink that points into this repo
and is not one this run creates is removed, with a line printed. Real files and folders, and links
pointing outside the repo, are never touched.

Re-running is safe: a run with nothing to do prints `up to date` and changes nothing. Re-run after
adding, renaming or removing a command, skill, MCP file, daemon or `global_skills` entry.
`--no-mcp` and `--no-launchd` leave the harness configs and launchd alone, for trying it against a
temporary `HOME`.
