---
name: xv-structure-tidy
description: Review a realm's (or project's) live files for what has accumulated - rules copied into the wrong place, explanations stored in the record, stale lines, a backlog nobody sees, files grown too big for a session to read - and write a cleanup plan. Use when the user asks to tidy, clean up, audit or review a realm or folder.
---

# Tidy

This skill never edits the files it reviews. It writes a plan in the folder's `plans/`, for
the user to review, and a short summary in chat.

## Scope

1. Read the folder's `AGENTS.md`: its Boundaries name the live files. Read every one of them, and
   the skills in its `.agents/skills/`.
2. Skip history: past weeks or other dated logs, `plans/archive/`, finished plans. The plan says
   what was skipped.

## Checks

- **Boundaries**: content outside its file's boundary, such as the current week in a roadmap.
- **One place per rule**: the same rule in two places, above all rules copied into data files or
  week plans. The rule stays where `AGENTS.md` or the skill puts it; the copy goes.
- **The record**: data tables gathering explanations, hooks and examples, and drift in how a
  column is written (formats, notes, typos).
- **Stale lines**: setups that are gone, links to nothing, rules a newer one replaced.
- **Process health**: more due than a session reaches (count the overdue rows), an item carried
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

Write the cleanup as a plan at `plans/YYYY-MM-DD-tidy.md` in the folder. Give each kind of
finding its own section with a short list of concrete edits (file, what goes, what it becomes).
Follow with the context budget and a `## Not now` section for work left out. In chat, give the
plan's path and three to five lines on the biggest findings.
