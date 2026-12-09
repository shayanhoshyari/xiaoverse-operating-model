---
name: xv-tennis-inbox
description: File tennis cues captured from the phone into realms/tennis/notes.md. Use when the user asks to file or clear the tennis inbox, or says they jotted tennis notes on the phone.
---

Paths are relative to `realms/`, four folders up from this file.

The cues are in `life/now.md`, under `## Other inbox`, in the `### Tennis` subheading: its lines
up to the next heading. This skill touches only those lines; the rest of `now.md`, including
`## Todo inbox` and `## Mind`, belongs to life.

## Check first

Stop and ask the user, changing nothing, if:

- `now.md` has no `## Other inbox`, or no `### Tennis` under it;
- tennis cues seem to sit elsewhere in `now.md` (the Todo inbox, Mind, another subheading).

An empty `### Tennis` means nothing to file.

## File

- Each cue goes into `tennis/notes.md` as in `tennis/AGENTS.md`: under the matching heading or
  a new one, merged into a cue that says the same thing, typos fixed. Ask about unclear cues in
  one batch.
- Delete the filed lines from `### Tennis`; leave any still waiting on an answer. The
  subheading itself stays, empty.
- Say what went where, and which cues were merged.
