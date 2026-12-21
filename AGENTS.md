---
extra-skills:
  - xv-google
  - xv-microsoft
  - xv-md-viewer
  - xv-agent-server
  - xv-structure-context
---

# Description

xiaoverse is a personal monorepo with living knowledge bases, assistant tooling, and dated one-off projects.

# Boundaries

Each folder's own `AGENTS.md` holds its detail. Before working in a folder, read its `AGENTS.md` and
load the applicable skills declared by its guidance.

- `tools/<tool>/`: a general ability usable from anywhere. Their commands are linked into
  `.agents/bin`, which agents can assume is on `PATH`.
- `realms/<name>/`: ongoing areas with no end date.
- `projects/YYYY-MM-slug/`: one folder per effort with an end.
  [projects/BOUNDARIES.md](projects/BOUNDARIES.md) holds the index.
- `SETUP.md`: one-time setup of a machine and of the chat apps.

# Guidelines

## Working with the user

- Chat answers are short: lead with the answer, add one caveat or example at most, stop. No multi-section write-ups or option lists unless asked.
- A question gets an answer, not an edit. A change bigger than the one asked for is proposed first.
- Ask questions in one batch, not a stream. Do not block work that does not depend on the answer.

## AGENTS.md and skills

- Use `xv-structure-agents` when writing, revising or reviewing where guidance belongs across AGENTS.md, skills, DESIGN.md and README.
- Use `xv-structure-plan` when writing, executing, reviewing or archiving a plan in `plans/`.
- Use `xv-structure-tidy` when reviewing a folder for cleanup.
- AGENTS.md files and skills record the working arrangement so far, not a spec. When one seems at odds with what the user wants, raise it with them.

## Chat apps only

Find a named skill at `**/<name>/SKILL.md`, respecting the guidance exclusions in
`structure.toml`. Consider skills declared in `extra-skills` front matter. Follow direct visibility rules and inherited dependencies for the folder the task concerns.

## Files and git

- Local commits run `repo-checks` through a pre-commit hook. Git also syncs generated guidance after checkout, merge and rewrite. Use `xv-structure-check` when adding a check or when a commit fails a check.
- Markdown headings stay plain: the `xv-md-viewer` skill supplies section numbers and the table of contents.
- Only text goes in the repo. Binary and large files go on Google Drive and are linked from the `.md`; files code needs
  are synced with `google-tool files`.
- Everything an agent needs is in this repo. Do not write agent memory files; put durable facts in the file that owns them.
- A file explains itself to a human reader where that is cheap, such as a legend at the top.
- Commit directly to `main`; branch only when the user asks.

## Code

- No shared build system; each folder that runs code is its own project. Python: a `uv` project, or PEP 723 inline-metadata scripts run with `uv run`. Wrappers and shebangs pass `uv run --quiet`, so uv's install and warning lines stay out of agent output. JS: an npm project with its tools pinned in `package.json`.
- Only behavior stated in `DESIGN.md` is a contract. When it changes,
  [update DESIGN.md first](tools/structure/skills/xv-structure-agents/SKILL.md#writing-a-designmd). Behavior it does not state may change in a refactor; update the tests and say what changed.
