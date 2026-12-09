# Description

Learning Chinese: a plan, a record of what is learned, and review. Chinese work is done from a
Claude session opened in this folder.

The goal is to keep learning and improving Chinese, with the focus on hanzi, through three things
that feed each other:

- **Plan**: a rough idea of where the next few months are headed, and detail only for the current
  week.
- **Record** what is learned, lean and easy to search: words, grammar and sentences.
- **Review**: daily practice brings older material back on a schedule, and anything half-forgotten
  is a quick lookup in the record. Explanations and throwaway examples come from the agent on
  demand, so the record does not store them.

Keep it simple: plain files, and process or tooling only once real use calls for it.

# Boundaries

- `README.md`: for a human opening the folder: what the realm is for and what each file is. Keep
  it in step when files are added, renamed or removed.
- `roadmap.md`: where the user is now (rewritten at each wrap-up), the starting level, and the
  path, rough and months ahead. Nothing about the current week.
- `weeks/`: one file per week, named by its Saturday (weeks run Saturday to Friday), e.g.
  `2026-11-28.md`: the plan, a log, and a wrap-up. The newest is the current week.
- `words.md`: one table of every word learned, a small one of look-alike groups, and one of the
  parts characters are built from. Set phrases are rows too. A character worth noting on its own
  also gets a row; hanzi has no file of its own.
- `grammar.md`: one table of every grammar point learned.
- `sentences.md`: one table of sentences worth writing down and reviewing: the user's own
  corrected ones, ones the user finds interesting, and ones picked to practise a weak grammar
  point or word.
- `.agents/skills/xv-study/`: the table formats, the review schedule, the daily session, starting
  and wrapping up a week, and phone style.
- `.claude/settings.json`: a status line that shows which realm the session is in.

# The path

- The HSK 3.0 syllabus (words, characters and grammar by level) sets the order things are taught
  in, from the agent's own knowledge. Nothing from it is copied in ahead: each week takes the next
  few items from where the user is, and what goes into the record is what is taught, plus
  anything tested and missed.
- The path follows the hanzi level, one HSK level at a time. Within a level, words the user knows
  by sound but not yet by hanzi come first, then new words. Progress is counted in characters as
  well as words: HSK 1 needs about 300, and words that share a character go together.
- Words from the user's own life (family, food, home, everyday phrases) and any grammar point the
  user asks about come in whenever asked, alongside the HSK order.
- Graded reading starts early, at about 150 known characters.
- Listening and speaking happen outside this realm; the realm focuses on hanzi, vocabulary and
  grammar.
- Resources: the agent. Extras to check before recommending: Pleco for lookup, graded readers
  (such as Mandarin Companion) once the vocabulary allows.

# Guidelines

- Load the `xv-study` skill before running practice, starting or wrapping up a week, adding
  anything to the record (also when the user only asks about a word), or reading dates from or
  editing `words.md`, `grammar.md`, `sentences.md` or a week file.
- Hanzi and pinyin always appear together, in every file and in chat: hanzi never without its
  pinyin beside it, and pinyin never without its hanzi, e.g. 不好意思 bù hǎoyìsi. Pinyin has tone
  marks. Exception: in practice and quizzes, items are shown as hanzi alone, with the pinyin given
  after the answer or when the user asks.
