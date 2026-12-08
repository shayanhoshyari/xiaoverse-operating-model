# Description

The user's running household and house admin: the todo. Life work is done from a Claude session
opened in this folder. The `xv-todo` skill holds the formats of `todo.md` and `done.md`; load it
before reading dates from or editing either.

# Boundaries

- `todo.md`: the one running list. A category legend, then one table of every open item
  (one-off and recurring).
- `now.md`: scratch shared by the household, often written from the phone. `## Todo inbox`
  lines are filed into `todo.md` by the `xv-todo` skill, then cleared. `## Other inbox` belongs to
  other realms, a `###` subheading each, filed by their own skills: life leaves it alone.
  `## Mind` is the user's scratch space, not kept up to date: agents never add, remove, tick or
  tidy anything in it. Committing their edits to it is fine. All three headings always stay.
- `done.md`: finished items, newest first. Splits into `done/<year>.md` if it grows.
- `.agents/skills/xv-todo/`: the todo and done formats, and adding, filing the Todo inbox, starting,
  finishing, what's due, sweeps. `xiaoverse.toml` makes it global, so any session can use it.
- The phone app for editing `now.md` is
  [md-viewer-phone](https://github.com/shayanhoshyari/md-viewer-phone), a separate tool.
- A part that grows too big gets its own `.md` here. Bounded work with real notes is a
  `projects/YYYY-MM-slug/` folder at the repo root, linked from its todo row.
