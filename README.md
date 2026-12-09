# xiaoverse operating model

A blueprint of how I organise my life now that coding agents can do the bookkeeping: one git
repo of markdown, worked on from Claude Code and Codex sessions or from a chat app. It replaced what I used before,
including Notion and a bullet journal.

<p align="center"><img src="docs/overview.svg" alt="Mac terminal and phone talk to a coding agent or a chat app, which works on one git repo of realms, projects and tools" width="720"></p>

## What you get

- **A todo list you talk to.** "Add: renew the passport by March", "the gutters are done",
  "what's due?". The agent keeps the table, the recurring dates and the done log.
- **A coach, not just a list.** A realm is a folder for one ongoing area of life, and it can run
  a practice: the sample [Chinese realm](realms/chinese/README.md) has a plan, a 10-minute daily
  session and spaced review. The same loop works for a habit, such as exercise or cooking.
- **Notes from the phone.** Lines typed into one file on the phone get filed into the right
  place when you ask an agent to file them. Nothing runs on a schedule.
- **Projects with a home.** A trip, a repair or a purchase to compare gets a dated folder with
  its plan and findings, linked from the todo row.
- **Everything readable.** It is plain markdown in git: you can read it in the browser with a
  table of contents and sortable tables, grep it, see what changed, and undo it.
- **Your own tools, on every agent.** A script or skill dropped in `tools/` is linked into
  Claude Code, Codex and Antigravity by one install command.
- **From a chat app too.** ChatGPT or claude.ai with a GitHub connector follow the same rules,
  so the todo works from their phone apps with no machine running.
- **No agent runtime to maintain.** The agent is Claude Code, Codex or a chat app as they ship. The repo
  holds only your content and your rules, so it gets better when they do.

This repo is a snapshot from December 2026: the rule files and the install script of my private
repo, called xiaoverse, with the personal content replaced by samples. It is not kept in sync
with the private one.

## Try it

[SETUP.md](SETUP.md) has two ways in:

- **From a chat app.** Connect GitHub in ChatGPT or claude.ai and paste one instruction. Nothing
  to install; the todo works, the tools do not.
- **On your machine.** Clone it and run `tools/install`, then work from Claude Code, Codex or
  Antigravity with every tool.

## Start your own

The rule files are a skeleton that works on its own. To start from it:

1. Copy the files into a new **private** repo of your own, leaving out the submodules you do not
   want. It will hold your life, so do not fork this one in public. A chat app you connect
   through GitHub gets access to that repo, and so does its maker.
2. Rewrite the "Working with the user" section of `AGENTS.md` for yourself.
3. Replace the sample realms and projects with your own, and update the lists in
   `realms/AGENTS.md` and `projects/AGENTS.md`.
4. Add a tool as a folder in `tools/` with a `bin/` or `skills/` folder, or as a submodule, and
   run `tools/install`.

Nothing here fetches updates. The rules are the ones that worked for me in December 2026; change them when they do not fit.

## How it works

[HOW-IT-WORKS.md](HOW-IT-WORKS.md) has the folder layout, the ideas (what goes in an
`AGENTS.md` and what in a skill, how tools register by folder name, how one skill works in three
agents), and one todo item followed from the phone inbox to the done log.

## The tools

| Tool | In this repo | What it does |
|---|---|---|
| [md-viewer](https://github.com/shayanhoshyari/md-viewer) | `tools/md-viewer` | Serves markdown in the browser with a table of contents, diagrams, math, sortable tables, git diffs and notes left from the page; checks links |
| [google-agent-tool](https://github.com/shayanhoshyari/google-agent-tool) | `tools/google` | Gmail (read and drafts), Calendar, Drive and Sheets for a personal Google account, as the `google-tool` command and an MCP server; syncs binary files with Drive |
| [microsoft-agent-tool](https://github.com/shayanhoshyari/microsoft-agent-tool) | `tools/microsoft` | Microsoft 365 for a work or school account: Outlook mail and calendar, SharePoint and OneDrive, Teams transcripts |
| [agent-server](https://github.com/shayanhoshyari/agent-server) | `tools/agent-server` | Keeps a Mac usable from the Claude phone app with the lid closed: awake on AC power, with a `claude remote-control` server running |
| [md-viewer-phone](https://github.com/shayanhoshyari/md-viewer-phone) | link only | A phone app on Cloudflare Workers to read a private GitHub repo and edit one notes file, such as `now.md`. It registers nothing on the machine, so it is not a submodule |

## License

MIT, see [LICENSE](LICENSE). It covers the files in this repo; each submodule is a separate repo
with its own terms.
