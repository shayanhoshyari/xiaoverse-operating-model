---
name: xv-study
description: Run the user's Chinese study in realms/chinese. Use when the user asks for a daily session, practice, a quiz or a review, wants to start or wrap up a week, asks to add a word, grammar point or sentence, or before reading dates from or editing words.md, grammar.md, sentences.md or a week file.
---

Paths are relative to the realm root, `realms/chinese/`, three folders up from this file, except
this skill's own files (`level.py`, `session.md`, `week.md`), which are relative to this file's
folder. The hanzi and pinyin rule is in `AGENTS.md`.

This file holds the rules everything shares: the tables, the review schedule and adding items.
Each activity has its own file; read the one the task calls for:

- [session.md](session.md): running a daily session.
- [week.md](week.md): starting a week and wrapping one up.

## Tables

`words.md`, `grammar.md` and `sentences.md` are one table each, and `words.md` has two small ones
after it, for look-alikes and for parts. What belongs in each is in
`AGENTS.md`; the columns are:

- `words.md`: Status, Hanzi, Pinyin, Meaning, Level, Learned, Last review, Next review. Level is
  the HSK 3.0 level, empty for a word outside the syllabus. It is looked up, never written from
  memory: `uv run level.py <word> ...` prints the level of each word, and
  `--check` compares the whole column in `words.md` with the list. A phrase is not in the list;
  look up its words and take the highest.
- Look-alikes, at the end of `words.md`: Group (a number), Hanzi, Pinyin. One row per group of
  characters, or whole words, the user mixes up, by shape, sound or meaning; one can be in two groups. No dates:
  reviews come from the word rows. Add a group when the user mixes two up, drop one that has stopped
  tripping the user up.
- Parts, after the look-alikes: Part, Pinyin (empty for a part that is not said on its own, like
  氵), Meaning (what it hints at: meaning, sound or both), Seen in (characters from the record that
  use it). Reference only, no dates. A part gets a row when a hook or a question uses it, and
  Seen in grows as words that use it are added.
- `grammar.md`: Status, Point, Pattern, Example (one short one), Learned, Last review, Next review.
- `sentences.md`: Status, Hanzi, Pinyin, Meaning, For (what it practises or where it came from),
  Learned, Last review, Next review.
- Learned is the date the row was added. Dates are `YYYY-MM-DD`.
- Rows are sorted by status, 🔴 first, then by Next review, earliest first, empty last.

## Review

- **Status**: 🔴 new or missed at its last review, 🟡 in progress, 🟢 passed after a gap of 14 days
  or more. 🟢 items keep coming back on their schedule.
- **Not started**: an item with an empty Next review is in the record but not in practice yet: a
  word known by sound with hanzi not started (🟡), or anything tested and missed (🔴). It gets a
  date when a week's plan takes it up.
- **This week's items**: an item in the current week's plan is practised every session, with Next
  review kept at the next day, until the wrap-up.
- **Everything else**: due when Next review is today or earlier.
  - Passed: the next gap is about double the last one (Next review minus Last review), in steps of
    1, 3, 7, 14, 30, 60 and 120 days.
  - Missed: status 🔴, back the next day.
  - Missed anywhere in a session, even after passing earlier in it, counts as missed.
  - Last review is set to the day of the review either way.
- **What a review is**:
  - Word: the hanzi is shown alone; the user gives the reading and the meaning. Both must be right.
  - Sentence: the user reads it from the hanzi, or types it in hanzi from the meaning.
  - Grammar point: the user uses it in a fresh sentence the agent asks for.

## Adding items

- The user asks about a word or phrase from life: explain it, and add it to `words.md` as 🔴, due the
  next day.
- Something is tested and missed: add it as 🔴 with no Next review, unless it belongs in this
  week.
- A grammar point or word is weak, or the user asks: add two or three good sentences for it to
  `sentences.md`, interesting ones rather than random ones, with the point named in For.
- A sentence of the user's is corrected and worth keeping, or the user finds one interesting: add it to
  `sentences.md`.
