---
name: xv-structure-context
description: Break down what is in this session's context and roughly what each part costs in tokens - harness prompt, tools, AGENTS.md files, skills, conversation. Run only when the user asks for it, such as /xv-structure-context.
visibility:
  - AGENTS.md
---

# Context breakdown

1. Run `structure context FOLDER --sizes` for the session's folder. It measures the guides and
   skills that come from the repo; those rows are exact bytes.
2. Add a row for each part you can see in your context but the command can't measure, marked
   "estimate": the harness system prompt, each tool group (core, MCP servers, deferred names),
   skills listed from outside the repo, auto-attached context, and the conversation so far
   (messages, skill bodies loaded, large tool results). Measure what exists as a file, such as a
   saved tool output, with `wc -c`.
3. Answer with one table, the sections in that order with a total, and give a range for the total
   when estimates are in it. Then name the two or three biggest parts and which of them the repo
   controls.

Tokens are bytes / 4 throughout; say so. You cannot see real token counts.
