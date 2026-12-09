# How it works

The folder layout, the ideas behind it, and one item followed through the sample realm. The
[README](README.md) says what the setup gives you, and [SETUP.md](SETUP.md) how to install it.

## The map

The repo has three kinds of folder, and every file belongs to one of them. The split is inspired
by [PARA](https://fortelabs.com/blog/para/) (projects, areas, resources, archives), cut down to
what does the job.

- `realms/<name>/`: an ongoing area with no end date, such as the household todo or learning a
  language. A realm is knowledge and lists, plus the code its own skills run.
- `projects/YYYY-MM-slug/`: one effort with an end, such as a trip, a house repair or a
  refactor, dated by the month it started. A finished project stays as written.
- `tools/<tool>/`: a general ability usable from anywhere, with the commands and skills it
  registers on the machine.

The split decides where a new file goes: if it has an end date it is a project, if it is code
that serves no single realm or project it is a tool, otherwise it belongs to a realm.

```text
AGENTS.md, CLAUDE.md          # the root map and the working rules
tools/
  DESIGN.md, AGENTS.md        # the tool rules, and how install works
  install                     # links every tool's commands and skills
  md-viewer/ google/ microsoft/ agent-server/    # git submodules
realms/
  AGENTS.md
  chinese/                    # sample realm: a coach for learning Chinese
  life/                       # sample realm: the household todo
  tennis/                     # sample realm: notes filed from the phone
projects/
  AGENTS.md                   # rules and the index
  2026-12-drivers-license-renewal/   # a project with its own skill
  2026-12-tennis-glasses-strap/   # a small everyday one
```

## The ideas

None of these was designed up front. Each came from using the setup, then going through the
agents' session logs for what went wrong or took too long, and changing the rule.

### How the rules were found

In October 2026, before changing any rule, I had an agent read the 302 Claude Code session
transcripts (`~/.claude/projects/`) from one realm and count where I had corrected it:

- **Answers too long**: about 35 corrections across 30+ sessions. A rule already said "be
  concise", but it sat mid-list in a subfolder. It moved to the root `AGENTS.md`.
- **Edits when I had asked a question**: about 12 corrections, plus 64 messages where I had
  added "just answer" up front. New rule: a question gets an answer, not an edit.
- **`AGENTS.md` files gathering trivia**, a "do not X" from each past fix and links into
  archived files: about 10. New rule: an `AGENTS.md` reads as if written fresh today.
- **Folder rules missing from most sessions.** Claude Code then loaded a subfolder's
  `AGENTS.md` only when the agent opened a file there with its Read tool, not on `cat`, `sed`
  or `grep`. Of 242 sessions that worked in one folder, 67 had its rules. A twelve-line
  procedure was missing from 19 of the 27 sessions that needed it, and every repeated mistake
  with it was in those 19.

The last one changed the layout. Each folder got a one-line `CLAUDE.md` (`@AGENTS.md`), which
Claude Code loads on any read in the folder, so the rules arrive however the file is read.
Procedures like that one moved out of `AGENTS.md` into skills, which load when the task comes
up rather than when a file happens to be read. That is the split in the next section.

Tokens were not the problem: the median session peaked at 80k of context.

### AGENTS.md is the map, a skill is one kind of task

Each folder with its own conventions has a short `AGENTS.md`: what each file is for, the formats
more than one task needs, and which skill owns which file. It loads whenever the agent reads a
file in that folder, so it stays short.

A skill (`SKILL.md`) holds the steps for one kind of task, such as filing the todo inbox, and
loads only when that task comes up. Its description names the situation, so a pasted list of
chores triggers it without the skill being named. In the sample realm,
[realms/life/AGENTS.md](realms/life/AGENTS.md) says what `todo.md`, `now.md` and `done.md` are,
and [xv-todo](realms/life/.agents/skills/xv-todo/SKILL.md) says how to add, start and finish a
row.

A project can have skills too, for a task that only exists while the project does. The agent
picks them up when it works in the project's folder, and they end with the project. The sample
[driver's license renewal](projects/2026-12-drivers-license-renewal/README.md) has
[xv-license-status](projects/2026-12-drivers-license-renewal/.agents/skills/xv-license-status/SKILL.md),
which checks the DMV's status page and keeps the project's status log.

### A general ability is a tool, registered by folder name

A tool is a folder in `tools/`. What it offers is found by folder name, with no config file:

- `bin/<cmd>`: a command, linked into `~/.local/bin/`.
- `skills/<name>/SKILL.md`: a global skill.
- `mcp/<server>.json`: an MCP server, registered with each agent harness.
- `launchd/<label>.plist`: a macOS LaunchAgent.

`tools/install` walks every tool and links or registers these. It runs no tool's own scripts,
and a second run with nothing to do prints `up to date`. Commands run from the repo, so an edit
is live without a rebuild. A realm can make one of its own skills global by naming it in its
`xiaoverse.toml`. [tools/DESIGN.md](tools/DESIGN.md) has the full rules.

### Skills work in Claude Code, Codex, Antigravity and chat apps

A realm's skills live in `.agents/skills/`, which Codex and Antigravity read, and
`.claude/skills` is a symlink to it for Claude Code. Each `CLAUDE.md` is one line, `@AGENTS.md`,
so all three read the same file. `tools/install` links each global skill into all three global
skill folders. Skill names start with `xv-`, so typing `/xv` lists them.

One difference remains: Codex and Antigravity do not load a subfolder's `AGENTS.md` on their
own. The root `AGENTS.md` tells them to read it before working in a folder.

Chat apps (ChatGPT, claude.ai) reach the repo through a GitHub connector and a custom
instruction that points them at the root `AGENTS.md` ([SETUP.md](SETUP.md#chat-apps)). They
follow the same `AGENTS.md` files and skills with a subset of a coding agent's abilities:
nothing on your machine, plus whatever connectors the app has. A skill that only reads and edits
markdown, such as `xv-todo`, works there.

### Only text goes in the repo

Images, PDFs and other large files go to Google Drive and are linked from the markdown. Files
that code needs are synced from Drive with `google-tool files`, with only a small manifest in
git. The repo stays small enough to clone onto anything, and an agent can grep all of it.

## A worked example

Here is one item going through the sample realm, `realms/life/`.

The household writes into [now.md](realms/life/now.md) from a phone, through
[md-viewer-phone](https://github.com/shayanhoshyari/md-viewer-phone), which commits the edit to
the repo. Its `## Todo inbox` holds what has not been filed yet:

```markdown
## Todo inbox

- garage door remote is dying, new battery
- ask the neighbours about watering the plants while we are away in spring
```

Asked to "file the inbox", the agent loads `xv-todo`, turns each line into a row of
[todo.md](realms/life/todo.md), asks about anything unclear in one batch, and clears the lines.
The table has one row per open item, one-off and recurring:

```markdown
<!-- default-sort: Due asc -->
| Task | Cat | Every | Last done | Due | Notes |
|---|---|---|---|---|---|
| Buy an elastic strap that keeps the glasses on for tennis | 🎨 | | | 2026-12-11 | ⏳ ordered 2026-12-04, arrives ~Dec 10; try it at tennis ([project](../../projects/2026-12-tennis-glasses-strap/README.md)) |
| Clean the gutters | 🏡 | Nov, Apr | 2026-04-18 | 2026-11-01 | after the leaves are down |
| Replace the smoke detector batteries | 🏡 | 1y | 2025-12-10 | 2026-12-10 | 9V, four of them |
```

The comment line makes md-viewer open the table sorted by Due. On a recurring row, Due is
computed from Last done and Every. `⏳` marks a started item, and its Due is then the next
check-in.

The strap row started as one inbox line. Comparing straps needed more room than a Notes cell, so
it became a project, [2026-12-tennis-glasses-strap](projects/2026-12-tennis-glasses-strap/README.md):
one README with a status, a plan and a table of options. The row links it and keeps a few words
on where it stands.

When I say it is done, the row comes off and a line goes at the top of
[done.md](realms/life/done.md). A recurring row stays, with Last done and Due moved on. The top
line of `done.md` now:

```markdown
- 2026-12-05 Fix the squeaky bedroom door hinge: graphite powder, not oil
```

"What's due" lists overdue and upcoming rows without editing anything, and "sweep" flags rows
that have gone stale or outgrown the table.

The same `now.md` feeds other realms. Under `## Other inbox`, each realm has a `###` heading,
and its own skill files those lines: a cue typed under `### Tennis` after a game is filed into
[realms/tennis/notes.md](realms/tennis/notes.md) by `xv-tennis-inbox`, merged with a cue that
says the same thing. One place to type on the phone, and each realm keeps its own format.
