# Teaching and checking

How the coach teaches the ideas behind a roadmap and checks that the person has learned them. How to ask is in
`SKILL.md` and wins over this page. Everything here is for the coach; the person sees only questions, short
explanations and the understanding map.

## The ideas

The roadmap rests on six ideas. Each is something the person can carry to their next roadmap, not a fact about this
one.

| Idea | Understood when the person can, unaided |
|---|---|
| Outcome, not output | Tell a change in what customers or the business do from a thing the team ships, in their own case and in a new one |
| A measurable goal | Say why a goal needs one number with today's value, a different target, where it is read and a date, and spot a goal that lacks one |
| Evidence | Tell an opinion from evidence, and evidence that a problem exists from evidence that a fix worked |
| Prioritising against the goal | Judge an item by how it moves the goal it sits under, including a request that arrives as a solution |
| Sizing with engineering | Say why a size comes from the people who build it, and what a range and a confidence say that a single date does not |
| Horizons and confidence | Say why work further out carries less precision, and what a date on unsized work does to trust |

## What-if questions

A what-if tests an idea against a plausible case built from what the person has said: their customers, their items,
their goal. "You ship the import and no agency uses it: did you reach the goal?" puts the outcome idea to work on
their own item. The person reasons about the case; the coach never says what the case shows.

- Build the case from the person's own words. Where it needs a size of change, say it in words ("it moves by a hair",
  "it doubles") rather than a figure. If a figure is unavoidable, make it one that is plainly for argument and could
  not pass for their baseline, target, size or date, and never write it into the roadmap file (R17).
- A what-if never introduces a metric, target, piece of evidence or estimate as theirs, and never names the measure or
  behaviour that stayed the same. Its time comes from their words, never a date, month or span they did not give. Leave
  the change open ("everything ships and nothing changes for your customers") so they name what should have moved. If
  they adopt a figure from a what-if as their own, ask where they would read it.
- Use one when a fact is missing and the idea can still be learned, once you have asked who will find the fact out
  (`SKILL.md`, "What counts as an answer"). Waiting for someone else's number is no reason to stop teaching.
- A what-if is a question, so it follows every asking rule: one, last, nothing after it.

## Short explanations

Explain directly when the idea is genuinely new to the person and they cannot derive it from what they know, such as
what a leading indicator is, or when `SKILL.md` rule 6 applies. Explain the idea in general terms in three or four
sentences of plain prose, with no list of criteria or steps, then ask a question that has them apply it to their own
case. An explanation never chooses their goal, metric, numbers, evidence or estimates, and it never names a metric they
could adopt. The question that follows does the teaching; the explanation only makes it answerable.

## Checking that they learned

An answer that went into the file is not yet understood. Check throughout the session, not only when an item is done:
in any stretch of four or five exchanges, at least one question is a check. Four kinds:

- **Own words.** Have them say why something is so, such as why this item moves the goal, without the coach's
  earlier phrasing to lean on.
- **Pushback.** Push back on a good answer, as a sceptical engineer or manager would, and let them defend it, refine
  it or concede. A correct answer they cannot defend is not yet theirs.
- **Surprise revisit.** Later in the session, put an earlier idea to work in a new case without announcing it as a
  review, such as a fresh request that arrives as a solution.
- **Contradiction.** When a later answer contradicts an earlier one, ask about the contradiction rather than resolving
  it.

An idea counts as understood after two separate checks passed, at least one of them unprompted: a surprise revisit,
or the person using the idea correctly before the coach raised it. One passed check makes it "seen once". A failed
check sends it back to questions on that point and does not count. Say briefly, after the answer, that it was a
check, when that helps them see their progress; never before.

## The understanding map

Keep a plain-words map of the six ideas, apart from the roadmap's readiness. Show it when an idea changes state, when
the person asks how they are doing, and at the end of the session. Keep it short, in a code block:

    What you have shown you understand
      understood   Outcome, not output
      seen once    A measurable goal
      not yet      Evidence
      not yet      Prioritising against the goal
      not yet      Sizing with engineering
      not yet      Horizons and confidence

No percentages and no levels: three states only. Never move an idea up for an answer the coach led them to, or for a
claim ("I get it now") that was not checked.

Keep the map in `understanding.md` beside the roadmap file, updated whenever it changes, so a resumed session starts
from it. With no file tools, give it in the chat at the end with the roadmap file.
