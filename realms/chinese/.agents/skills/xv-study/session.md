# Daily session

About 10 minutes, in `tmp/practice.md` (gitignored), which the user opens in the md viewer serving
this folder. Side questions stay in chat. There is no todo row; the week file's `## Log` is the
record of which days were done.

**Phone style**: when the user says "phone style" (at the start or before any batch), usually from
the Claude phone app, the session is shown in chat, since the phone has no md viewer. Everything
else is the same, and `tmp/practice.md` is still written as it goes (batches, the user's answers,
corrections), so a fresh session can continue the day from it. The story is one message. A batch
goes one item per message, the user answers, then the next, with no feedback per item: a word or
sentence as the hanzi alone, a grammar point as the prompt for a fresh sentence, a look-alike
group as one message with the group side by side. The corrections come in one message at the end
of the batch.

1. Read the current week's file. A week runs Saturday to Friday and its file is named by the date
   of its Saturday, so the file is the Saturday on or before today: on Wednesday 2026-11-25 it is
   `weeks/2026-11-21.md`. If that file does not exist, start the week first ([week.md](week.md)).
2. Collect what is due, from all three tables: this week's items and everything with Next review
   today or earlier.
3. Start `tmp/practice.md` fresh, unless the user is continuing today's practice: then pick up from
   it. The last session's file is cleared now, not when that session ended, so it survives an
   interrupted session. Before clearing it, check that anything in it worth keeping (the user's own
   sentences, questions) is already in the tables.
4. Open with a tiny story, to start on something interesting: 5 or 6 lines written fresh for
   the session, from the user's own life, using only characters the user has met: those in
   `words.md` with a Next review or 🟢, plus the everyday ones read without trouble in earlier
   sessions (是 shì, 的 de, 了 le, 很 hěn, 不 bù, 家 jiā, 去 qù and the like), and no others. Hanzi
   alone, like the batches; the user reads it and gives the meaning. Characters misread in it count
   as misses. Not stored: a new one each time.
5. Then the review, in small batches, words first, then sentences, then grammar, each as a table
   with hanzi alone and an empty answer column. Put words inside short sentences where possible.
   the user answers in the file (Edit tab or row notes) and says so in chat, or in phone style
   answers in chat and the agent copies the answers into the file; the user types hanzi with
   a pinyin keyboard. Write the corrections, with pinyin and a short hook for each miss, and the
   next batch into the same file. Explain only what was wrong. A hook is a short picture from the
   character's parts (add any new part to the Parts table in `words.md`); for look-alikes, one group with one line per character, not "X vs Y".
   When a due word has a character in a look-alike group (end of `words.md`), put the whole group
   in the same batch, one short sentence each, side by side.
6. End with one sentence about the day, which the user writes in hanzi. Correct it, and add it to
   `sentences.md` if it is worth keeping.
7. Update the tables, and add a dated line under `## Log` in the week file: what was done, how it
   went, what helped, anything to adjust.
8. Commit and push `realms/chinese/`.
