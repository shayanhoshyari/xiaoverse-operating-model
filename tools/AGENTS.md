# tools

One folder per tool: a general ability, usable from anywhere. [DESIGN.md](DESIGN.md) holds the
rules and how `install` works; read it before adding or reshaping a tool.

A tool folder holds its code (`scripts/` for PEP 723 scripts, or a `uv` package) and, by folder
name, what it registers:

- `bin/<cmd>`: a command, linked into `~/.local/bin/`.
- `skills/<name>/SKILL.md`: a global skill for Claude Code, Codex and Antigravity. It calls the
  tool's command by name.
- `mcp/<server>.json`: an MCP server registered with all three harnesses.
- `launchd/<label>.plist`: a LaunchAgent template.

A larger tool has its own `AGENTS.md`; read it before working inside that tool.
One-time setup (sign-ins, sudoers) is a script in the tool, named in the tool's README.

Run `tools/install` after adding, renaming or removing any of the four, or a realm's
`global_skills` entry. It is safe to re-run.

A published tool (`google`, `microsoft`, `agent-server`, `md-viewer`) also has its own `install`
and `uninstall`, which do for that one tool what `tools/install` does here.
