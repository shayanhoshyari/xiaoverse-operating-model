---
visibility:
  - AGENTS.md
name: xv-structure-tidy
description: Review a tool, realm or project's live files for duplication, stale guidance, misplaced content and context costs. Use when the user asks to tidy, clean up or audit a folder and write a cleanup plan.
---

# Tidy

This skill never edits the files it reviews. It writes a plan in the folder's `plans/`, for
the user to review, and a short summary in chat.

## Scope

1. Read the folder's `AGENTS.md` and the live files and skills named in Boundaries.
   If the user asks for a narrower review, follow that scope.
2. Skip history: past weeks or other dated logs, `plans/archive/`, finished plans. The plan says
   what was skipped.

## Checks

- **Boundaries**: content outside its file's boundary, such as the current week in a roadmap.
- **One place per rule**: use [What goes where](../xv-structure-agents/SKILL.md#what-goes-where)
  to identify the owner and [Dependencies](../xv-structure-agents/SKILL.md#dependencies) for how
  others reach it. Flag copied rules in data files or week plans.
- **The record**: data tables gathering explanations, hooks and examples, and drift in how a
  column is written (formats, notes, typos).
- **Stale lines**: setups that are gone, links to nothing, rules a newer one replaced.
- **Process health**: for queues or recurring sessions, look for more due than a session reaches (count the overdue rows), an item carried
  week after week, a step in a skill that the logs show is never done.
- **The folder's own small rules** from its `AGENTS.md`, such as hanzi always with pinyin.

## Context budget

Measure what a normal task reads (for a realm, its daily session): per file, lines and rough
tokens (characters / 4 for English, about 1 token per hanzi). Near about 10k tokens for one file,
or 30k for the whole read, propose a fix:

- a script that prints only what is needed, such as the due rows;
- a part split off that is rarely read;
- a rule to read only part of a file.

## Output

Use [xv-structure-plan](../xv-structure-plan/SKILL.md) to write, execute, review and
archive the plan. Use the topic `tidy`. Give each kind of finding its own section with
concrete edits naming the file, what goes and what replaces it. Follow with the context
budget and a `## Not now` section for work left out. In chat, give the plan's path and
three to five lines on the biggest findings.
