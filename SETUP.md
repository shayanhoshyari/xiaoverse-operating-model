# Setup

Two ways to work on the repo: a coding agent on your machine, with every tool, or a chat app
through GitHub, with nothing to install. Either way you need an account with the agent's maker,
usually a paid plan.

## On your machine

You need git, [uv](https://docs.astral.sh/uv/), [direnv](https://direnv.net) and Claude Code,
Codex or Antigravity. agent-server and the LaunchAgent step are macOS only; on anything else,
always pass `--no-launchd`.

```bash
git clone --recurse-submodules https://github.com/shayanhoshyari/xiaoverse-operating-model
cd xiaoverse-operating-model
tools/structure/bin/repo-install --no-launchd   # everything but the daemon
direnv allow                                    # puts .agents/bin on PATH in this repo
```

`repo-install` stays inside the clone with `--no-launchd`. It does three things:

- runs `structure sync`, which checks the `AGENTS.md` files and skills and generates what agents
  read: a `CLAUDE.md` beside each guide, skill links in `.agents/skills/` and `.claude/skills`,
  and the commands `md-viewer`, `google-tool`, `microsoft-tool`, `agent-server`, `structure` and
  `repo-checks` in `.agents/bin/`. Git ignores all of these;
- sets this checkout's `core.hooksPath` when unset, so local commits run `repo-checks` and pulls
  sync the generated files. Commits made through GitHub skip it;
- without `--no-launchd`, loads agent-server's LaunchAgent, a daemon that starts at login, and
  writes it to `~/Library/LaunchAgents/`. Read
  [its README](https://github.com/shayanhoshyari/agent-server) first.

Skills are found by sessions started inside the repo, not anywhere else on the machine.

### PATH

`.envrc` adds `.agents/bin` to `PATH` through direnv. Hook direnv into your shell, for
interactive use and for the non-interactive commands agents run, then open a new shell. For zsh:

```bash
echo 'eval "$(direnv hook zsh)"' >> ~/.zshrc
echo '[[ -o interactive ]] || ! command -v direnv >/dev/null || eval "$(direnv export zsh)"' >> ~/.zshenv
```

For Bash:

```bash
cat >> ~/.bashrc <<'EOF'
export BASH_ENV="$HOME/.bash_env"
eval "$(direnv hook bash)"
EOF
echo 'command -v direnv >/dev/null && eval "$(direnv export bash)"' >> ~/.bash_env
```

Start your agent from a shell inside the repo.

### First session

The tools need a one-time setup before they work, such as a Google sign-in. Each tool's README
in `tools/<tool>/` says what it is. Then open a Claude Code session in `realms/life/` and ask
"what's due?".

To undo the setup, run `tools/agent-server/uninstall` to remove the daemon, and
`git config --unset core.hooksPath` to turn off the hooks. Everything else goes with the clone.

## Coming from the old installer

Earlier versions had `tools/structure/install`, which linked commands and skills into your home
folder. Update the clone, from its root:

```bash
git pull
git submodule update --init --recursive
```

Then list the old links. This shows only symlinks that point into this clone, including any made
by a tool's own `install` run from here:

```bash
for dir in ~/.local/bin ~/.claude/skills ~/.agents/skills ~/.gemini/config/skills; do
  [ -d "$dir" ] && find "$dir" -mindepth 1 -maxdepth 1 -type l -lname "$(pwd -P)/*" -print
done
```

Check the list, then run it again with `-delete` in place of `-print`. It removes the links, not
what they point to, and no real files. If you have moved the clone, put its old path in place of
`$(pwd -P)`.

The old installer also registered the MCP servers in `tools/*/mcp/`. This template's tools ship
none; if you added one, remove it with `claude mcp remove -s user <name>`,
`codex mcp remove <name>`, and by deleting its entry in `~/.gemini/config/mcp_config.json`.

Last, run `tools/structure/bin/repo-install` as above. Without `--no-launchd` it also points
agent-server's LaunchAgent at the new commands. If it reports that a real file is where a link
belongs under `.agents/skills/`, that is a leftover of the old layout, such as downloaded data:
move what you want to keep into the matching `skills/` folder and delete the leftover.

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
