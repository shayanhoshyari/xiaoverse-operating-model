---
visibility:
  - AGENTS.md
  - tools/structure/skills/xv-structure-tidy/SKILL.md
name: xv-structure-plan
description: Write, execute, review or archive a plan in a plans/ folder for a scoped piece of work, such as a change, visit, call or interview.
---

# Plans

## Write

- One short `plans/YYYY-MM-DD-topic.md` per piece of work, dated the day it was written. The spec
  and the steps are the same file. Small one-step changes need no plan.
- Bounded work that needs its own lasting notes is a `projects/YYYY-MM-slug/` folder at the repo
  root instead.
- Working files, if any, go in a `plans/YYYY-MM-DD-topic/` folder beside the plan.
- Agree on the plan in chat before executing it.

## Execute

- Mark progress as it happens, not at the end: ✅ at the start of each step when it is done
  (`1. ✅ Move install…`), and at the start of a section heading once all of it is done
  (`## ✅ Steps`).
- A decision made on the fly, because something was unexpected, is written where it happened: a
  sub-bullet under the step being executed, starting with `Decided:`.
- When built, put what proved out in the live files and set the status line at the top to
  `built, in review`. The plan stays in `plans/`.

## Review

- Reviews go at the end of the plan under `## Reviews`, one `### Review round N` per round, each a
  numbered list of findings.
- Whoever addresses a round marks each finding ✅ as it is done, and writes a decision made on the
  fly as a `Decided:` sub-bullet under that finding.

## Archive

- Once the user approves the work, update the status line and move the plan, with its working
  folder, into `plans/archive/`. If the user asked up front to execute and archive with no review,
  archive as soon as the work is done.
- Live files may link to an active plan but never into `archive/`
  ([a checked rule](../xv-structure-check/SKILL.md#what-the-checks-enforce)), so archiving removes
  the links to the plan. Plans in the same `plans/` folder may link to one another, archived or
  not.
