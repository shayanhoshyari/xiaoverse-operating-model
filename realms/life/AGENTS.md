# Description

The user's running household and house admin: the todo. Life work is done from a Claude session
opened in this folder.

# Boundaries

- `todo.md`: the one running list of open items, one-off and recurring.
- `now.md`: scratch shared by the household, often written from the phone.
- `done.md`: finished items, newest first.
- `skills/`: `xv-todo` owns `todo.md` and `done.md`.
- The phone app for editing `now.md` is
  [md-viewer-phone](https://github.com/shayanhoshyari/md-viewer-phone), a separate tool.
- `plans/` holds one-off plans for this realm.

# Guidelines

- Load the `xv-todo` skill before reading dates from or editing `todo.md` or `done.md`: it holds
  their formats.
- In `now.md`, only the Todo inbox is life's, filed by `xv-todo`. Leave Other inbox alone, neither
  read nor filed: it belongs to other realms, a `###` subheading each. Never change Mind, the
  user's scratch space; committing their edits to it is fine. All three headings stay.
- A part that grows too big gets its own `.md` here.
- Link a project from its todo row.
