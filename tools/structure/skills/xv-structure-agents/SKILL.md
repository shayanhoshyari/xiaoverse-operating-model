---
name: xv-structure-agents
description: Use when writing or revising an AGENTS.md or a skill in xiaoverse (in a tool, realm or project), or adding, renaming, moving or exporting a skill.
---

# AGENTS.md and skills

## Wiring

Documentation has two homes. Put guidance for agents in `AGENTS.md` or `SKILL.md` and
the design of nearby code in `DESIGN.md`. Skip a separate `docs/` layer.

`AGENTS.md` applies by location. A skill loads when relevant and can serve as a procedure,
a reference, or both. `DESIGN.md` can cite conventions from a reference skill.

```plantuml
@startuml
skinparam linetype ortho
skinparam shadowing false
skinparam defaultTextAlignment center
skinparam defaultFontSize 16
skinparam componentStyle rectangle
skinparam componentBackgroundColor white
skinparam packageFontSize 13
skinparam packageBorderColor #AABACC
skinparam componentBorderColor #42556B
skinparam nodesep 45
skinparam ArrowColor #42556B

package "Agent instructions" #E7F1FF {
  component "**AGENTS.md**\nWhat applies here?" as A
  component "**SKILL.md**\nProcedure\nHow to do X" as P
  component "**SKILL.md**\nReference\nShared conventions" as R
}

package "Content &\nsoftware" #F2F4F7 {
  component "**Content**\nFacts" as F
  component "**Code**\nWork" as C
  component "**DESIGN.md**\nLocal design" as D
}

A --> P
A --> R
P -[hidden]right- R
P --> F
P --> C
R <-- D
F -[hidden]right- C
C <-right- D
@enduml
```

A local reference skill could hold the same design information.
We use `DESIGN.md` so humans and agents can find it at a predictable path without a skill trigger.

## What goes where

- AGENTS.md: the map, plus what an agent needs before touching anything in its folder: what each
  file is for, rules and formats that more than one task needs, and which skill owns which file.
  It loads when a file in its folder is read, so it stays short. A folder with its own
  conventions gets one. `CLAUDE.md` beside it is a symlink to it.
- Skill: instructions loaded on demand. A procedure explains how to do a task. A reference
  collects conventions that apply across tasks. The description names when to load the skill
  so an implicit trigger works too.
- `README.md`: a wrapper around a folder's content for a human reader. Nothing else depends on it.
- An AGENTS.md reads as if written fresh today: how things are, not the history behind a rule or
  the mistake it prevents.
- Chat apps (ChatGPT, claude.ai) also work on the repo, through GitHub
  ([SETUP.md](../../../../SETUP.md#chat-apps)), with a subset of a coding agent's abilities:
  nothing on this machine, plus whatever connectors the app has.

## Writing a skill

- Skill names start with `xv-`. Frontmatter contains only `name` and `description`.
- A skill is a plain `SKILL.md`, no generated bloat. Skills work across harnesses and call tool
  commands by name.
- Code a skill runs sits behind a command in the tool's `bin/`, or for a realm or project skill
  beside its `SKILL.md`, referred to by path relative to `SKILL.md`.

## Where skills live

- A tool's skill lives in `tools/<tool>/skills/<name>/` and is global.
- A realm's or project's skill lives in its `.agents/skills/<name>/`, with `.claude/skills`
  linking to `../.agents/skills`, and is picked up when an agent runs from that folder.
- A realm or project exports a skill globally by listing it in `global_skills` in its
  `xiaoverse.toml`, so exporting a skill only touches its owner. A realm can also list scheduled
  tasks there; each task names a realm skill and its schedule. Tools have no `xiaoverse.toml`.

```toml
# realms/life/xiaoverse.toml
global_skills = ["xv-todo"]

[tasks.daily-digest] # Reserved for a task runner
skill = "xv-daily-digest"
schedule = "08:00"
```

Run `tools/structure/install` after adding, renaming or removing a tool skill or a
`global_skills` export.
