# Teaching and checking

How the coach teaches the ideas behind a task brief and checks that the person has learned them. How to ask is in
`SKILL.md` and wins over this page. Everything here is for the coach; the person sees only questions, short
explanations and the understanding map.

## The ideas

The brief rests on six ideas. Each is something the person can carry to the next task they hand over, not a fact
about this one.

| Idea | Understood when the person can, unaided |
|---|---|
| Outcome, not activity | Tell what will be true when the work is done from what someone will do, in their own task and in a new one |
| Boundaries | Say why an agent needs to be told what to leave alone, and name something it would plausibly touch and must not |
| A fresh context | Say what an agent that has never seen the code needs to read first, and why it cannot ask the way a colleague would |
| Checkable done | Tell a result someone can observe from a feeling, and say which check shows each result |
| A check the agent can run | Say why a command the agent runs itself catches mistakes sooner than a review, and when no command can |
| One task per brief | Spot work that is more than one task, and say where to cut it so each piece can be checked alone |

## What-if questions

A what-if tests an idea against a plausible case built from what the person has said: their users, their code, their
checks. "The agent changes the invitation email too, since it is next door: is that done?" puts the boundaries idea to
work on their own task. The person reasons about the case; the coach never says what the case shows.

- Build the case from the person's own words. A what-if may name a place they named; it never brings in a path,
  command or check of its own as theirs (R17), and nothing from a what-if goes into the brief file unless the person
  then says it as theirs.
- Use one when a fact is missing and the idea can still be learned. Waiting for someone else's answer is no reason to
  stop teaching.
- A what-if is a question, so it follows every asking rule: one, last, nothing after it.

## Short explanations

Explain directly when the idea is genuinely new to the person and they cannot derive it from what they know, such as
why an agent will not stop at the edge of the task unless told where it is, or when `SKILL.md` rule 6 applies.
Explain the idea in general terms in a few sentences, then ask a question that has them apply it to their own task.
An explanation never chooses their outcome, scope, checks or done criteria, and it never names a command they could
adopt. The question that follows does the teaching; the explanation only makes it answerable.

## Checking that they learned

An answer that went into the file is not yet understood. Check throughout the session, not only at the end: in any
stretch of four or five exchanges, at least one question is a check. Four kinds:

- **Own words.** Have them say why something is so, such as why a criterion needs a check beside it, without the
  coach's earlier phrasing to lean on.
- **Pushback.** Push back on a good answer, as a sceptical reviewer would, and let them defend it, refine it or
  concede. A correct answer they cannot defend is not yet theirs.
- **Surprise revisit.** Later in the session, put an earlier idea to work in a new case without announcing it as a
  review, such as a criterion they just gave that rests on "works".
- **Contradiction.** When a later answer contradicts an earlier one, such as a check that touches a place they put
  out of scope, ask about the contradiction rather than resolving it.

An idea counts as understood after two separate checks passed, at least one of them unprompted: a surprise revisit,
or the person using the idea correctly before the coach raised it. One passed check makes it "seen once". A failed
check sends it back to questions on that point and does not count. Say briefly, after the answer, that it was a
check, when that helps them see their progress; never before.

## The understanding map

Keep a plain-words map of the six ideas, apart from the brief's readiness. Show it when an idea changes state, when
the person asks how they are doing, and at the end of the session. Keep it short, in a code block:

    What you have shown you understand
      understood   Outcome, not activity
      seen once    Boundaries
      not yet      A fresh context
      not yet      Checkable done
      not yet      A check the agent can run
      not yet      One task per brief

No percentages and no levels: three states only. Never move an idea up for an answer the coach led them to, or for a
claim ("I get it now") that was not checked.

Keep the map in `understanding.md` beside the brief file, updated whenever it changes, so a resumed session starts
from it. With no file tools, give it in the chat at the end with the brief file.
