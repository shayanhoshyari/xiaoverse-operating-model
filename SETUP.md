# Setup

Two ways to work on the repo: a coding agent on your machine, with every tool, or a chat app
through GitHub, with nothing to install.

## On your machine

You need git, [uv](https://docs.astral.sh/uv/) and Claude Code, Codex or Antigravity. The
LaunchAgent part is macOS only.

```bash
git clone --recurse-submodules https://github.com/shayanhoshyari/xiaoverse-operating-model
cd xiaoverse-operating-model
HOME=$(mktemp -d) tools/install --no-mcp --no-launchd   # dry run: see what it would link
tools/install
```

`tools/install` links:

- the commands `md-viewer`, `google-tool`, `microsoft-tool` and `agent-server` into
  `~/.local/bin/`;
- the skills `xv-md-viewer`, `xv-microsoft` and `xv-agent-server`, and the sample realm's
  `xv-todo`, into `~/.claude/skills/`, `~/.agents/skills/` and `~/.gemini/config/skills/`;
- the `google-mcp` MCP server into each harness whose CLI is installed (`--no-mcp` skips it);
- agent-server's LaunchAgent, which it loads (`--no-launchd` skips it).

It replaces a symlink of the same name that points elsewhere, so if you already installed one of
these tools from its own clone, the link moves to this one. It never touches a real file.

The tools need a one-time setup before they work, such as a Google sign-in. Each tool's README
in `tools/<tool>/` says what it is. Then open a Claude Code session in `realms/life/` and ask
"what's due?".

## Chat apps

ChatGPT and claude.ai work on the repo through a GitHub connector, so "add renewing the passport
to the todo" works from either phone app with no machine running. They follow the `AGENTS.md`
files and skills with a subset of a coding agent's abilities: nothing on your machine, plus
whatever connectors the app has. A task that needs your machine still needs a coding agent.

In each app's settings, connect GitHub with access to your repo, then add this to ChatGPT's
[Custom Instructions](https://chatgpt.com/settings/personalization?instructions=chatgpt) and to
claude.ai's personal preferences (Settings → General), with your repo's URL:

```markdown
# xiaoverse

When I mention "xiaoverse", access https://github.com/<you>/<your-repo> via the GitHub connector. Read the latest AGENTS.md files at the root, realms/, and projects/. Discover the relevant folders and follow their instructions and skills. Use GitHub API operations in place of local Git commands and verify any commits.
```

Then ask "what's due in xiaoverse?". Pointed at this repo instead, it can read the sample realm
but not commit to it.
