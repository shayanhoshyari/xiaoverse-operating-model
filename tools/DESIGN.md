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
3. **One-time admin setup is a script or command in the tool, named in the tool's README**: a
   sign-in, the agent server's sudoers entry.
4. **A published tool also carries what a stranger needs**: a `README.md` as its front page, and
   its own `install` and `uninstall`, which do for one tool what `tools/install` does here.
   `uninstall` removes only the links, MCP entries and LaunchAgents that are that tool's.
5. **Realm and project skills live in `.agents/skills/`.** Each `.claude/skills` is a link to it.
6. **A realm's `xiaoverse.toml` says what it exports**: the skills that are global.
   `tools/install` reads every realm's file, so exporting a skill touches nothing outside the
   realm. A project that exports something has one too. Tools have none.
7. **Skills name no harness.** A tool's skill calls its command by name. A realm skill's own
   scripts are not on `PATH`; it names them by a path relative to its `SKILL.md`. Frontmatter is
   only `name` and `description`.
8. **Skill names start with `xv-`**, global and realm ones alike, so `/xv` lists them. Tool
   folders, commands and public repos have no prefix. A published tool's skill keeps it.
9. **MCP only where it earns it.** A server that should not be everywhere has no `mcp/` file: it
   is just a command, and a folder that wants it names it in its own `.mcp.json`.
10. **Tool state goes in `$XDG_STATE_HOME/<tool>/`**: config, logs, state. Login cookies stay in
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
  .claude/skills -> ../.agents/skills
```

```toml
# realms/life/xiaoverse.toml
global_skills = ["xv-todo"]
```

## How tools/install works

Run `tools/install` from anywhere; it finds the repo from its own location and honours `HOME`.

| What | Where it goes |
|---|---|
| `tools/*/bin/<cmd>` | symlink `~/.local/bin/<cmd>` |
| `tools/*/skills/<name>/` (with a `SKILL.md`) | symlinks `~/.claude/skills/<name>`, `~/.agents/skills/<name>` (Codex), `~/.gemini/config/skills/<name>` (Antigravity) |
| `global_skills` in `realms/*/xiaoverse.toml` and `projects/*/xiaoverse.toml` | the same three skill folders, linked from that folder's skills folder |
| `tools/*/mcp/<server>.json` | MCP server `<server>` in each harness |
| `tools/*/launchd/<label>.plist` | filled in and copied to `~/Library/LaunchAgents/<label>.plist` |

A skill or command name used twice, or a `global_skills` entry with no matching skill, is an
error: the rest still runs, and the script exits non-zero at the end.

An MCP server is registered with each harness whose CLI is installed, and only when its entry
differs from the file. A LaunchAgent template has its placeholders filled in, is copied to
`~/Library/LaunchAgents/`, and is reloaded only when it changed. A symlink that points into this
repo and is no longer wanted is removed; real files, and links pointing elsewhere, are never
touched. The docstring of [install](install) has the detail.

Re-running is safe: a run with nothing to do prints `up to date` and changes nothing. Re-run after
adding, renaming or removing a command, skill, MCP file, daemon or `global_skills` entry.
`--no-mcp` and `--no-launchd` leave the harness configs and launchd alone, for trying it against a
temporary `HOME`.
