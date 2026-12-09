---
name: xv-license-status
description: Check the driver's license renewal on the DMV's status page and log it in this project's README. Use when the user asks whether the license has been mailed, for the renewal status, or to check the DMV.
---

Paths are relative to the project folder, three folders up from this file.

1. Open the DMV's card status page in the browser and ask the user to fill in the lookup
   fields themselves. Never store what they type.
2. Read the status as the page words it.
3. Add a line at the top of `## Status log` in `README.md`: `- <YYYY-MM-DD>: <status>.`, in the
   page's words, shortened.
4. If the status changed since the last line, rewrite `## Status` (the current picture and the
   next check: in 3 or 4 days, or "none" once the card is mailed) and tick the plan step it
   finishes. If nothing changed, only the next check date moves.
5. Once the status says mailed, tell the user to add a todo row in `realms/life/` to look out for
   the card, if there is none.
6. Commit.

This skill exists only while the project does. When the card has arrived, the project is
finished and the skill goes with it.
