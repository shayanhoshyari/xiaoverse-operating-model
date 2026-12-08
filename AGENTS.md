# xiaoverse

Personal monorepo: living knowledge bases, assistant tooling, and dated one-off projects.

## Map

Each folder's own `AGENTS.md` holds its detail. Before working in a folder, read its `AGENTS.md` and
look in its `.agents/skills/` for a skill that fits.

- `tools/<tool>/`: a general ability usable from anywhere, with the commands, skills, MCP servers
  and daemons it registers; `tools/install` sets them up. [tools/DESIGN.md](tools/DESIGN.md)
  holds the rules.
  Agents can assume the commands it links (`md-viewer`, `google-tool`, …) are on `PATH`.
- `realms/<name>/`: ongoing areas with no end date.
- `SETUP.md`: one-time setup of a machine and of the chat apps.
- `projects/YYYY-MM-slug/`: one folder per effort with an end, dated by the month it started.
  [projects/AGENTS.md](projects/AGENTS.md) holds the index.

## Guidelines

### Working with the user

- Chat answers are short and to the point: lead with the answer, add one caveat or example at most, stop. No multi-section write-ups or option lists unless asked. The goal is to make the important information easy to extract, not to be exhaustive.
- A question gets an answer, not an edit. A change bigger than the one asked for is proposed first.
- Ask questions in one batch, not a stream. Do not block work that does not depend on the answer.

### AGENTS.md and skills

- AGENTS.md: the map, plus what an agent needs before touching anything in its folder: what each file is for, rules and formats that more than one task needs, and which skill owns which file. It loads when a file in its folder is read, so it stays short.
- Skill: one kind of task, such as finding slots, adding a coding question, or being given a recording. It holds the steps and the detail only that task needs, and loads when the task comes up. Each skill's description names the situation, so an implicit trigger (a pasted recording) works too.
- Skill names start with `xv-`. A tool's skill lives in `tools/<tool>/skills/xv-<name>/`, is global, and calls the tool's command (from its `bin/`) by name. A realm's or project's own skill lives in its `.agents/skills/xv-<name>/`, with `.claude/skills` a link to that folder, and is picked up when an agent runs from there; the realm's `xiaoverse.toml` can list it in `global_skills` to make it global.
- Two kinds of agent work here. Coding agents (Claude Code, Codex, Antigravity) have a checkout and a shell. Chat apps (ChatGPT, claude.ai) reach the repo through a GitHub connector: they read the AGENTS.md files and skills and commit through the GitHub API, but run no code, so commands, MCP servers and saved logins are out of their reach. A skill that runs no code works in both, so a task that only reads and edits markdown keeps its skill code-free.
- A folder with its own conventions gets a short `AGENTS.md`.
- A `README.md` is a wrapper around a folder's content for a human reader. Nothing else depends on it.
- Skills are a plain `SKILL.md`, no generated bloat. Code a skill runs is a single PEP 723 script or a CLI backed by its own `uv` package, whichever fits its size: in a tool, behind a command in `bin/`; in a realm skill, beside its `SKILL.md`, named by a path relative to the `SKILL.md`.
- An AGENTS.md reads as if written fresh today: how things are, not the history behind a rule or the mistake it prevents.
- AGENTS.md files and skills record the working arrangement so far, not a spec. When one seems at odds with what the user wants, raise it with them.

### Files and git

- Markdown headings stay plain. The `xv-md-viewer` skill serves markdown in the browser and supplies section numbers and the table of contents, sorts tables by column, and takes notes left on a page.
- Only text goes in the repo. Binary and large files go on Google Drive: findings are uploaded
  and linked from the `.md`; files code needs sit in a binary folder synced with
  `google-tool files`.
- Everything an agent needs is in this repo. Do not write agent memory files; put durable facts in the file that owns them.
- A file explains itself to a human reader where that is cheap, such as a legend at the top.
- Commit directly to `main`; branch only when the user asks.

### Code

- No shared build system; each folder that runs code is its own project. Python: a `uv` project, or PEP 723 inline-metadata scripts run with `uv run`. JS: an npm project with its tools pinned in `package.json`.
- Only behavior a project's spec (its `DESIGN.md`) states is a contract. Choices an earlier agent made in passing, such as exact error codes or error body shapes, may change to a framework's defaults when refactoring; adjust the tests instead of bending the framework, and say what changed. Security rules in the spec stay deliberate.
