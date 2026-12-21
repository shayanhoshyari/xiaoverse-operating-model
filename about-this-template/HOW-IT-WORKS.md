# How it works

The folder layout, the ideas behind it, and one item followed through the sample realm. The
[README](../README.md) says what the setup gives you, and [SETUP.md](../SETUP.md) how to install it.

## The map

The repo has three kinds of folder, and every file belongs to one of them. The split is inspired
by [PARA](https://fortelabs.com/blog/para/) (projects, areas, resources, archives), cut down to
what does the job.

- `realms/<name>/`: an ongoing area with no end date, such as the household todo or learning a
  language. A realm is knowledge and lists, plus the code its own skills run.
- `projects/YYYY-MM-slug/`: one effort with an end, such as a trip, a house repair or a
  refactor, dated by the month it started. A finished project stays as written.
- `tools/<tool>/`: a general ability usable from anywhere in the repo, with its commands and
  skills.

The split decides where a new file goes: if it has an end date it is a project, if it is code
that serves no single realm or project it is a tool, otherwise it belongs to a realm.

```text
AGENTS.md                     # the root map and the working rules
structure.toml                # settings for the structure command
tools/
  AGENTS.md                   # how to add a tool
  agent-structure/            # git submodule: the structure command
  structure/                  # setup, repo checks, git hooks and convention skills
  md-viewer/ google/ microsoft/ agent-server/    # git submodules
realms/
  AGENTS.md
  chinese/                    # sample realm: a coach for learning Chinese
  life/                       # sample realm: the household todo
  tennis/                     # sample realm: notes filed from the phone
projects/
  AGENTS.md                   # rules
  BOUNDARIES.md               # the index
  2026-12-tennis-glasses-strap/   # sample project: a purchase to compare
```

## The ideas

None of these was designed up front. Each came from using the setup, then going through the
agents' session logs for what went wrong or took too long, and changing the rule.

### How the rules were found

Once, before changing any rule, I had an agent read 302 of my past sessions and count where I
had corrected it. The top three were answers that ran too long, edits when I had only asked a
question, and `AGENTS.md` files filling up with trivia. Each became one line in the root
`AGENTS.md`. It also showed that most sessions never saw a subfolder's rules: Claude Code loads a
folder's `CLAUDE.md`, not its `AGENTS.md`. That is why every `AGENTS.md` gets a `CLAUDE.md` beside
it, a symlink to it.

### AGENTS.md is the map, a skill is a task or a set of conventions

Each folder with its own conventions has a short `AGENTS.md` in up to three sections:
Description, Boundaries (what each file is for and which skill owns it) and Guidelines. It loads whenever the agent reads a
file in that folder, so it stays short.

A skill (`SKILL.md`) holds the steps for one kind of task, such as filing the todo inbox, and
loads only when that task comes up. Its description names the situation, so a pasted list of
chores triggers it without the skill being named. In the sample realm,
[realms/life/AGENTS.md](../realms/life/AGENTS.md) says what `todo.md`, `now.md` and `done.md` are,
and [xv-todo](../realms/life/skills/xv-todo/SKILL.md) says how to add, start and finish a
row.

Some skills are references instead: the conventions for writing one kind of file, loaded when
that file is being written. `xv-structure-tool` says how a tool folder is laid out, and
[xv-structure-agents](../tools/structure/skills/xv-structure-agents/SKILL.md) how AGENTS.md files and
skills are written, with a picture of what points to what. A `DESIGN.md` beside code holds its
design and may cite a reference skill; nothing points back at an `AGENTS.md`.

A skill names who may use it: by default only the `AGENTS.md` of the folder that owns it, more
with a `visibility` list. A project can have skills too, in its own `skills/`, for a task that
only exists while the project does; they end with the project.

### A general ability is a tool, found by folder name

A tool is a folder in `tools/`, often its own repo included as a submodule. What it offers is
found by folder name, with no config file:

- `bin/<cmd>`: a command, linked into `.agents/bin/`.
- `skills/<name>/SKILL.md`: a skill, linked wherever an `AGENTS.md` depends on it. The root one
  lists the tools' skills, so they work in every folder.
- `mcp/<server>.json`: an MCP server, configured for each agent that depends on it.
- `launchd/<label>.plist`: a macOS LaunchAgent.

`structure sync` handles the first three and writes only inside the repo;
`tools/structure/bin/repo-install` runs it and adds the LaunchAgents and git hooks. Commands run
from the repo, so an edit is live without a rebuild. The rules are in
[agent-structure's DESIGN.md](../tools/agent-structure/DESIGN.md) and
[the setup one](../tools/structure/DESIGN.md).

### Skills work in Claude Code, Codex, Antigravity and chat apps

A skill is written once, in its owner's `skills/` folder. `structure sync` links it into
`.agents/skills/`, which Codex and Antigravity read, and `.claude/skills` for Claude Code, in
each folder that depends on it. Each `CLAUDE.md` is a link to the `AGENTS.md` beside it, so all
three read the same file. The links are not in git, and only sessions started inside the repo see
them. Skill names start with `xv-`, so typing `/xv` lists them.

One difference remains: Codex and Antigravity do not load a subfolder's `AGENTS.md` on their
own. The root `AGENTS.md` tells them to read it before working in a folder.

Chat apps (ChatGPT, claude.ai) reach the repo through a GitHub connector and a custom
instruction that points them at the root `AGENTS.md` ([SETUP.md](../SETUP.md#chat-apps)). A skill
that only reads and edits markdown, such as `xv-todo`, works there.

### Plans, and checks on every commit

Work bigger than one edit gets a short plan in the `plans/` folder of the realm or project it
belongs to: the spec and the steps in one file, agreed in chat before it runs, with each step
ticked as it is done and any decision made on the way written under it. The `xv-structure-plan`
skill holds the format.

A pre-commit hook runs `repo-checks`: the `AGENTS.md` files and skills only depend on what they
may, markdown links point at files and headings that exist, and a tool with code in this repo
passes its own `make lint`. A commit that breaks a rule fails, whichever agent made it, and the
`xv-structure-check` skill says how to fix it or add a check.

### Only text goes in the repo

Images, PDFs and other large files go to Google Drive and are linked from the markdown. Files
that code needs are synced from Drive with `google-tool files`, with only a small manifest in
git. The repo stays small enough to clone onto anything, and an agent can grep all of it.

## A worked example

Here is one item going through the sample realm, `realms/life/`.

The household writes into [now.md](../realms/life/now.md) from a phone, through
[md-viewer-phone](https://github.com/shayanhoshyari/md-viewer-phone), which commits the edit to
the repo. Its `## Todo inbox` holds what has not been filed yet:

```markdown
## Todo inbox

- garage door remote is dying, new battery
- ask the neighbours about watering the plants while we are away in spring
```

Asked to "file the inbox", the agent loads `xv-todo`, turns each line into a row of
[todo.md](../realms/life/todo.md), asks about anything unclear in one batch, and clears the lines.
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
it became a project, [2026-12-tennis-glasses-strap](../projects/2026-12-tennis-glasses-strap/README.md):
one README with a status, a plan and a table of options. The row links it and keeps a few words
on where it stands.

When I say it is done, the row comes off and a line goes at the top of
[done.md](../realms/life/done.md). A recurring row stays, with Last done and Due moved on. The top
line of `done.md` now:

```markdown
- 2026-12-05 Fix the squeaky bedroom door hinge: graphite powder, not oil
```

"What's due" lists overdue and upcoming rows without editing anything, and "sweep" flags rows
that have gone stale or outgrown the table.

The same `now.md` feeds other realms. Under `## Other inbox`, each realm has a `###` heading,
and its own skill files those lines: a cue typed under `### Tennis` after a game is filed into
[realms/tennis/notes.md](../realms/tennis/notes.md) by `xv-tennis-inbox`, merged with a cue that
says the same thing. One place to type on the phone, and each realm keeps its own format.
