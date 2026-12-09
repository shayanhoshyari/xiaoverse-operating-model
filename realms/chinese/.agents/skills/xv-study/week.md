# Weeks

A week runs Saturday to Friday. Its file is named by the date of its Saturday, e.g.
`weeks/2026-11-21.md` for Saturday 2026-11-21 to Friday 2026-11-27, and it is the working place
for that week. `roadmap.md` holds only the longer view.

## Starting a week

1. Read `roadmap.md`, the last week's `## Wrap-up`, and the tables.
2. Pick the chunk, following the path in `AGENTS.md`: words from the lowest Level not finished,
   first its 🟡 rows with no Next review, then its 🔴 rows with no Next review, then new words of
   that level. At most one or two grammar points, with two or three sentences each in
   `sentences.md`. The size follows the last wrap-up; the first weeks are small, about 8 to 25 words.
3. Create the file:
   - `# Week of <Saturday>`
   - `## Plan`: the words, the grammar, anything carried over, and anything else for the week. It
     can be high level. Lists go one item per bullet, never run together in a sentence.
   - `## Log`: empty.
4. Set Next review of the chunk's items to the first practice day.
5. Commit and push.

## Wrapping up

On Friday, or in the first session after it:

1. Run a check of all this week's items.
2. Give this week's items their schedule: passed in the check, Next review in 3 days; missed,
   🔴 and due the next day.
3. Add `## Wrap-up` to the week file: what held, what slipped, what to bring back, and the pace
   for next week: bigger if the week held easily, smaller if much slipped.
4. Rewrite `## Now` in `roadmap.md`: the stage, the words known by hanzi (🟢) and in practice (other
   rows with a Next review), the distinct characters across both, and the pace. If a pattern
   across weeks changes the longer view, update the path too.
5. After the wrap-up the file is not edited again. Start the next week.
