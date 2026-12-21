# xiaoverse (small universe) operating model

One git repo of markdown that holds the running parts of a life: the todo, what you are
learning, habits, projects. You talk to an AI agent in plain words, and it reads and edits the
files, following rules that are written in the same repo. The agent is any coding agent that
reads `AGENTS.md` (Claude Code, Codex, Antigravity) or a chat app that can connect to GitHub
(ChatGPT, claude.ai). I use it in place of Notion and a bullet journal.

This repo is a working sample: try it as it is, or copy it to start your own.

## What using it looks like

**Talk to it, and it keeps the files:** Ask or tell it in plain words, in any area: "what's due
this week?", "let's do today's Chinese", "had the rice bowl for lunch". The agent reads the
repo's rules, opens the right files, answers, and writes back what changed. Below, the todo.
Every change is a git commit you can read and undo.

<p align="center"><img src="about-this-template/demo-1-markdown.svg" alt="A chat app asked what is due this week in xiaoverse: it goes through the GitHub connector to the repo, reads AGENTS.md, then realms/life/todo.md, and answers. Told the gutters are done, it edits todo.md and done.md, shown as a diff." width="880"></p>

**The rules are yours:** How the agent behaves is plain sentences in the same repo. Say what
bothers you once and it becomes a rule, or edit the file yourself. There is no other software
to maintain: the agent is an off-the-shelf coding agent or chat app, unmodified.

<p align="center"><img src="about-this-template/demo-2-rules.svg" alt="Told its answers are too long and to make that a rule, the agent adds one plain sentence to AGENTS.md. Asked why the dentist is due on a date, it answers from the todo skill file, which is also plain markdown." width="880"></p>

**One realm per area of life:** A realm is a folder for something ongoing, and it can coach,
not only keep a list. The sample [Chinese realm](realms/chinese/README.md) runs a plan, a
10-minute daily session and spaced review. The weight realm beside it shows one you could add;
it is not in this repo.

<p align="center"><img src="about-this-template/demo-3-realms.svg" alt="Two chats side by side: a Chinese study session that corrects a mistake and schedules the word for review in words.md, and a weight realm asked what to eat for lunch, which logs the meal." width="880"></p>

**From wherever you are:** Three ways in, strongest first.

- **At your machine:** a coding agent with every tool, and the files open in the browser.
- **Phone, driving your machine:** a phone app remote-controls a session on your machine, for
  example the Claude app's remote control, so it can do the same things.
- **Phone, chat app alone:** a chat app through its GitHub connector, with no machine running. It reads and edits the files, but has none of the tools.

<p align="center"><img src="about-this-template/demo-4-anywhere.svg" alt="The same question asked at the Mac in Claude Code with md-viewer open, and on the phone in a chat app with md-viewer-phone, both working on one git repo of markdown." width="880"></p>

## How it is put together

### One repo, three kinds of folder

A coding agent on the Mac, or a chat app from the phone, works on one git repo. Every file in it
belongs to one of three kinds of folder:

- **`realms/<name>/`:** an ongoing area with no end date, such as the todo or learning a language.
- **`projects/YYYY-MM-slug/`:** one effort with an end, such as a trip, a repair or a purchase to
  compare, with its plan and findings.
- **`tools/<tool>/`:** an ability the agent can use from anywhere, such as reading mail or
  serving these files in the browser. The [table below](#the-tools) lists them.

<p align="center"><img src="about-this-template/overview.svg" alt="Mac terminal and phone talk to a coding agent or a chat app, which works on one git repo of realms, projects and tools" width="720"></p>

### Instructions, content and code

The agent's instructions sit apart from what it works on:

- **`AGENTS.md`:** one per folder, telling the agent what is in it and how to work there.
- **Skills:** loaded when relevant; either the steps for one kind of task or the conventions for
  writing one kind of file.
- **`DESIGN.md`:** beside code, that code's design. It may cite a skill's conventions; nothing
  points back at an `AGENTS.md`.

<p align="center"><img src="about-this-template/agents-wiring.svg" alt="Agent instructions (AGENTS.md, procedure and reference skills) point down to content, code and DESIGN.md; DESIGN.md cites reference skills" width="520"></p>

The agent's own rules for writing these files are in the
[xv-structure-agents](tools/structure/skills/xv-structure-agents/SKILL.md) skill.

### More detail

To keep this README short, [HOW-IT-WORKS.md](about-this-template/HOW-IT-WORKS.md) has the
philosophy behind this layout, and one todo item followed from the phone to the done log.

This README and everything in `about-this-template/` are for people getting to know the
template. The repo does not need them: the `AGENTS.md` files and skills are self-contained, and
no agent reads these. If you start your own repo from this one, leave out this `README.md` and
`about-this-template/`.

## Try it

[SETUP.md](SETUP.md) has two ways in:

- **From a chat app:** connect GitHub in ChatGPT or claude.ai and paste one instruction. Nothing
  to install; the todo works, the tools do not.
- **On your machine:** clone it with its submodules and run `tools/structure/bin/repo-install`,
  then work from Claude Code, Codex or Antigravity inside the repo, with every tool.

What you get is a snapshot from December 2026 of my private repo, called xiaoverse: its rule
files and setup scripts, with the personal content replaced by samples. It is not kept in sync
with the private one.

## Start your own

The rule files are a skeleton that works on its own:

1. Copy the files into a new **private** repo of your own and add the submodules you want.
   Keep `agent-structure`, which checks and links the rules, and `md-viewer`, which the commit
   checks use. If you drop another tool, also drop its skill from the top of `AGENTS.md` and fix
   the links `repo-checks` reports. It will hold your life, so do not fork this one in public. A
   chat app you connect through GitHub gets access to that repo, and so does its maker.
   `README.md` and `about-this-template/` explain this repo to a reader; nothing depends on
   them, so leave them out or write your own.
2. Rewrite the "Working with the user" section of `AGENTS.md` for yourself.
3. Replace the sample realms and projects with your own, and update the lists in
   `realms/AGENTS.md` and `projects/BOUNDARIES.md`.
4. Add a tool as a folder or a submodule in `tools/`, with a `bin/` or `skills/` folder, name its
   skill in an `AGENTS.md`, and run `structure sync`.

Nothing here fetches updates. The rules are the ones that worked for me in December 2026; change
them when they do not fit.

## The tools

Each is its own repo; all but the last are included here as git submodules.

| Tool | In this repo | What it does |
|---|---|---|
| [agent-structure](https://github.com/shayanhoshyari/agent-structure) | `tools/agent-structure` | The `structure` command: checks how `AGENTS.md` files and skills depend on each other, and generates the links that agents read |
| [md-viewer](https://github.com/shayanhoshyari/md-viewer) | `tools/md-viewer` | Serves markdown in the browser with a table of contents, diagrams, math, sortable tables, git diffs and notes left from the page; checks links |
| [google-agent-tool](https://github.com/shayanhoshyari/google-agent-tool) | `tools/google` | Gmail (read and drafts), Calendar, Drive and Sheets for a personal Google account, as the `google-tool` command and a skill; syncs binary files with Drive |
| [microsoft-agent-tool](https://github.com/shayanhoshyari/microsoft-agent-tool) | `tools/microsoft` | Microsoft 365 for a work or school account: Outlook mail and calendar, SharePoint and OneDrive, Teams transcripts |
| [agent-server](https://github.com/shayanhoshyari/agent-server) | `tools/agent-server` | Keeps a Mac usable from the Claude phone app with the lid closed: awake on AC power, with `claude remote-control` and `codex remote-control` servers running |
| [md-viewer-phone](https://github.com/shayanhoshyari/md-viewer-phone) | link only | A phone app on Cloudflare Workers to read a private GitHub repo and edit one notes file, such as `now.md`. It registers nothing on the machine, so it is not a submodule |

## License

MIT, see [LICENSE](LICENSE). It covers the files in this repo; each submodule is a separate repo
with its own terms.
