# xiaoverse

Personal monorepo: living knowledge bases, assistant tooling, and dated one-off projects.

## Map

Each folder's own `AGENTS.md` holds its detail. Before working in a folder, read its `AGENTS.md` and
look in its `.agents/skills/` for a skill that fits.

- `tools/<tool>/`: a general ability usable from anywhere. Agents can assume the commands it links
  (`md-viewer`, `google-tool`, …) are on `PATH`.
- `realms/<name>/`: ongoing areas with no end date.
- `SETUP.md`: one-time setup of a machine and of the chat apps.
- `projects/YYYY-MM-slug/`: one folder per effort with an end.
  [projects/AGENTS.md](projects/AGENTS.md) holds the index.

## Guidelines

### Working with the user

- Chat answers are short: lead with the answer, add one caveat or example at most, stop. No multi-section write-ups or option lists unless asked.
- A question gets an answer, not an edit. A change bigger than the one asked for is proposed first.
- Ask questions in one batch, not a stream. Do not block work that does not depend on the answer.

### AGENTS.md and skills

- Use `xv-structure-agents` when writing or revising an AGENTS.md or a skill.
- A skill named in the instructions is at `tools/<tool>/skills/<name>/SKILL.md` for a tool, or in the realm's or project's `.agents/skills/<name>/`.
- Use `xv-structure-plan` when writing, executing or archiving a plan in `plans/`.
- AGENTS.md files and skills record the working arrangement so far, not a spec. When one seems at odds with what the user wants, raise it with them.

### Files and git

- Local commits run `repo-checks` through a pre-commit hook. Use `xv-structure-check` when adding a check or when a commit fails a check.
- Markdown headings stay plain: the `xv-md-viewer` skill supplies section numbers and the table of contents.
- Only text goes in the repo. Binary and large files go on Google Drive and are linked from the `.md`; files code needs
  are synced with `google-tool files`.
- Everything an agent needs is in this repo. Do not write agent memory files; put durable facts in the file that owns them.
- A file explains itself to a human reader where that is cheap, such as a legend at the top.
- Commit directly to `main`; branch only when the user asks.

### Code

- No shared build system; each folder that runs code is its own project. Python: a `uv` project, or PEP 723 inline-metadata scripts run with `uv run`. Wrappers and shebangs pass `uv run --quiet`, so uv's install and warning lines stay out of agent output. JS: an npm project with its tools pinned in `package.json`.
- Only behavior a project's `DESIGN.md` states is a contract. Use `xv-structure-design` when changing code that has one.
