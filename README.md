# xiaoverse operating model

One git repo of markdown that holds the running parts of a life: the todo, what you are
learning, habits, projects. You talk to an AI agent in plain words, and it reads and edits the
files, following rules that are written in the same repo. I use it in place of Notion and a
bullet journal.

<p align="center"><img src="docs/overview.svg" alt="Mac terminal and phone talk to a coding agent or a chat app, which works on one git repo of realms, projects and tools" width="720"></p>

This repo is a working sample you can try as it is, or copy to start your own.

## What using it looks like

**Talk to it, and it keeps the files:** Ask or tell it in plain words, in any area: "what's due
this week?", "let's do today's Chinese", "had the rice bowl for lunch". The agent reads the
repo's rules, opens the right files, answers, and writes back what changed. Below, the todo.
Every change is a git commit you can read and undo.

<p align="center"><img src="docs/demo-1-markdown.svg" alt="A chat app asked what is due this week in xiaoverse: it goes through the GitHub connector to the repo, reads AGENTS.md, then realms/life/todo.md, and answers. Told the gutters are done, it edits todo.md and done.md, shown as a diff." width="880"></p>

**The rules are yours:** How the agent behaves is plain sentences in the same repo. Say what
bothers you once and it becomes a rule, or edit the file yourself. There is no other software
to maintain: the agent is Claude Code, Codex or a chat app, as shipped.

<p align="center"><img src="docs/demo-2-rules.svg" alt="Told its answers are too long and to make that a rule, the agent adds one plain sentence to AGENTS.md. The rules are markdown files you can read and change." width="880"></p>

**One realm per area of life:** A realm is a folder for something ongoing, and it can coach,
not only keep a list. The sample [Chinese realm](realms/chinese/README.md) runs a plan, a
10-minute daily session and spaced review. The weight realm beside it shows one you could add;
it is not in this repo. Something with an end, such as a trip or a repair, gets a dated project
folder.

<p align="center"><img src="docs/demo-3-realms.svg" alt="Two chats side by side: a Chinese study session that corrects a mistake and schedules the word for review in words.md, and a weight realm asked what to eat for lunch, which logs the meal." width="880"></p>

**From wherever you are:** Three ways in, strongest first.

- **At your machine:** a coding agent with every tool, and the files open in the browser.
- **Phone, driving your machine:** the Claude app remote-controls a session on the Mac, so it can
  do the same things.
- **Phone, chat app alone:** ChatGPT or claude.ai through a GitHub connector, with no machine
  running. It reads and edits the files, but has none of the tools.

<p align="center"><img src="docs/demo-4-anywhere.svg" alt="The same question asked at the Mac in Claude Code with md-viewer open, and on the phone in a chat app with md-viewer-phone, both working on one git repo of markdown." width="880"></p>

## Try it

The sample is a snapshot from December 2026 of my private repo, called xiaoverse: its rule files
and install script, with the personal content replaced by samples. It is not kept in sync with
the private one.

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
