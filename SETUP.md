# Setup

Two ways to work on the repo: a coding agent on your machine, with every tool, or a chat app
through GitHub, with nothing to install. Either way you need an account with the agent's maker,
usually a paid plan.

## On your machine

You need git, [uv](https://docs.astral.sh/uv/) and Claude Code, Codex or Antigravity, with
`~/.local/bin` on your `PATH`. agent-server and the LaunchAgent step are macOS only; on anything
else, always pass `--no-launchd`.

```bash
git clone --recurse-submodules https://github.com/shayanhoshyari/xiaoverse-operating-model
cd xiaoverse-operating-model
HOME=$(mktemp -d) tools/structure/install --no-mcp --no-launchd   # dry run: see what it would link
tools/structure/install --no-launchd                              # everything but the daemon
```

Start with `--no-launchd`. Plain `tools/structure/install` also loads agent-server's LaunchAgent, a daemon
that starts at login; read [its README](https://github.com/shayanhoshyari/agent-server) first.

`tools/structure/install` links:

- the commands `md-viewer`, `google-tool`, `microsoft-tool` and `agent-server` into
  `~/.local/bin/`;
- the skills `xv-md-viewer`, `xv-google`, `xv-microsoft`, `xv-agent-server`, the
  `xv-structure-*` skills, and the sample realm's `xv-todo`, into `~/.claude/skills/`,
  `~/.agents/skills/` and `~/.gemini/config/skills/`;
- agent-server's LaunchAgent, which it loads (`--no-launchd` skips it);
- the pre-commit hook, by setting this checkout's `core.hooksPath` when unset, so local commits
  run `repo-checks`. Commits made through GitHub skip it.

It replaces a symlink of the same name that points elsewhere, so if you already installed one of
these tools from its own clone, the link moves to this one. It never touches a real file.

To undo it, run each tool's own `uninstall` (`tools/md-viewer/uninstall`, and the same in
`google`, `microsoft` and `agent-server`): it removes that tool's links and LaunchAgent. Then
delete the `xv-todo` and `xv-structure-*` links from the three skill folders by hand, and run `git config --unset core.hooksPath` to turn off the hook.

The tools need a one-time setup before they work, such as a Google sign-in. Each tool's README
in `tools/<tool>/` says what it is. Then open a Claude Code session in `realms/life/` and ask
"what's due?".

## Chat apps

ChatGPT and claude.ai work on the repo through a GitHub connector, so "add renewing the passport
to the todo" works from either phone app with no machine running. They follow the `AGENTS.md`
files and skills with a subset of a coding agent's abilities: nothing on your machine, plus
whatever connectors the app has. A task that needs your machine still needs a coding agent.

Connecting GitHub lets the app, and so its maker, read the repo, so give the connector access
to that one repo only.

In each app's settings, connect GitHub with access to your repo, then add this to ChatGPT's
[Custom Instructions](https://chatgpt.com/settings/personalization?instructions=chatgpt) and to
claude.ai's personal preferences (Settings → General), with your repo's URL:

```markdown
# xiaoverse

When I mention "xiaoverse", access https://github.com/<you>/<your-repo> via the GitHub connector. Read the latest AGENTS.md files at the root, realms/, and projects/. Discover the relevant folders and follow their instructions and skills. Use GitHub API operations in place of local Git commands and verify any commits.
```

Then ask "what's due in xiaoverse?". Pointed at this repo instead, it can read the sample realm
but not commit to it.
