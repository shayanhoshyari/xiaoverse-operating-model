---
name: xv-todo
description: Keep the household and house todo in realms/life. Use when the user adds a todo or pastes a list of things to do, asks to file or clear the now.md Todo inbox, says they started something or gives a progress update, says something got done, asks what's due or overdue, or asks for a sweep of the list.
---

Paths are relative to the life realm root (`realms/life/`, three folders up from this file).

Run `git pull --rebase` before reading `now.md` or `todo.md`: the phone app commits its edits
straight to the remote.

## Formats

`todo.md` is a category legend, then one table of every open item (one-off and recurring). Table columns: `Task | Cat | Every | Last done | Due | Notes`. The
`<!-- default-sort: Due asc -->` line above the table makes md-viewer open it sorted by Due; keep
it.

- **Cat** is one emoji from the legend at the top of `todo.md`. Ask before adding a new one.
- **Every** and **Last done** only for recurring tasks. Every is written naturally (`1d`, `3w`,
  `3mo`, `1y`, `Nov, Feb`; `?` when unknown). Last done is `YYYY-MM-DD`; a `YYYY-MM` value
  counts as the first of the month.
- **Due** is `YYYY-MM-DD`. Optional on one-offs. On a recurring row it is the next due date,
  unless the user sets it earlier: Last done plus Every; for `Nov, Feb` style, the first of the next
  listed month after Last done; for `?`, empty. For tasks that need booking (doctor, letters),
  Due is when to start the process.
- **Notes** is a short note. Anything longer goes to its own `.md` in the realm (reference) or a
  `projects/YYYY-MM-slug/` folder (bounded work), and the row just links it.
- **⏳** at the start of Notes means the task is under way. On a ⏳ row, Due is the next
  check-in, not the deadline; a real deadline goes in Notes (`⏳ quote asked · deadline
  2026-12-01`). Keep the ⏳ legend line under the categories in step.
- **🤓** at the start of Notes (before any ⏳) means the task is assigned to someone else in the
  household. It is in the same legend line.
- Bills paid by hand are recurring rows with the pay-by day in Notes. Autopay bills are not
  todos.

`done.md`: one line per item, `- YYYY-MM-DD <what got done>`, newest first. It splits into `done/<year>.md` if it grows.

## Add

The user says "add X" or pastes a messy list. Add one row to the `todo.md` table per item, as in
Formats:

- Due only if they give a date. Every and Last done only if it repeats.
- Ask about any new emoji, and anything else unclear, in one batch.
- Merge an item into an existing row when it is the same task, and say so.

## Todo inbox

The user asks to file the Todo inbox, or a What's due or Sweep finds lines in it. `now.md` has
three sections, `## Todo inbox`, `## Other inbox` and `## Mind`. Other inbox belongs to other
realms: never read, file or change it. Mind is the user's scratch space: never add, remove, tick
or tidy anything in it, even when a line there is done or filed.

- Each Todo inbox line becomes a row, as in Add (merging, one batch of questions). Lines from
  others in the household are filed the same way.
- Delete the filed lines; leave any still waiting on an answer.
- All three headings stay. Put back a missing one, empty, in the order Todo inbox, Other inbox,
  Mind.

## Started

The user says they started X or gives an update on it. Put `⏳` at the start of the row's Notes, with
a few words on where it stands. Set Due to the next check-in they give; if they give none, ask.

- A one-off's Due that was a real deadline moves to Notes as `deadline YYYY-MM-DD`.
- A recurring or booking row's Due is not a deadline; the check-in replaces it, and Done
  recomputes it.
- Booking counts as started: `⏳ booked 2026-12-03`, with Due the appointment day. The row is
  done after the appointment.
- At a check-in, update the note and move Due to the next check-in.

## Done

The user says what got done (today unless they say otherwise).

- One-off: remove the row, and add `- YYYY-MM-DD <Task>` at the top of `done.md`.
- Recurring: set Last done to the date, set Due to the next due date (Formats), keep the row,
  and add a line to `done.md`, which is the log, unless Every is `1d` (too many to log).
- Either way, a `⏳` and its progress note come off, and a `deadline` in Notes goes with them.

## What's due

List by Due, overdue first, then due in the next two weeks. Recurring rows with no Due and an
Every of `?`: list them separately as "unknown". Mark ⏳ rows as check-ins, and give a deadline
from Notes when it is near. Give the date each one was due. Mention unfiled lines in the
`now.md` Todo inbox. No edits.

## Sweep

Only when asked. Flag, without editing:

- Rows whose notes have outgrown the todo: suggest a `projects/YYYY-MM-slug/` folder.
- Stale rows: open a long time with no progress, or no longer clear. Git history
  (`git log -p todo.md`) shows when a row was added.
- `?` intervals still unanswered.
- Lines waiting in the `now.md` Todo inbox.

Apply only what the user picks.
