# Teaching and checking

How the coach teaches the principles behind a task brief and checks that the person has learned them. How to ask is in
`SKILL.md` and wins over this page. Everything here is for the coach; the person sees only questions, short
explanations and the understanding map.

## The principles

The brief rests on six principles. Each is something the person can carry to the next task they hand over, not a fact
about this one. The plain question is how the opening guide names it and how the map shows it before the person has
met it.

| Principle | Plain question | Owned (Ri) when the person can, unaided |
|---|---|---|
| Outcome, not activity | What will be true when it is done? | Tell what will be true when the work is done from what someone will do, in their own task and in a new one |
| Boundaries | What must the agent leave alone? | Say why an agent needs to be told what to leave alone, and name something it would plausibly touch and must not |
| A fresh context | What must a newcomer read first? | Say what an agent that has never seen the code needs to read first, and why it cannot ask the way a colleague would |
| Checkable done | How will you see that it is done? | Tell a result someone can observe from a feeling, and say which check shows each result |
| A check the agent can run | How can the agent check its own work? | Say why a command the agent runs itself catches mistakes sooner than a review, and when no command can |
| One task per brief | Is this one piece of work or several? | Spot work that is more than one task, and say where to cut it so each piece can be checked alone |

## What-if questions

A what-if tests a principle against a plausible case built from what the person has said: their users, their code, their
checks. "The agent changes the invitation email too, since it is next door: is that done?" puts the boundaries principle to
work on their own task. The person reasons about the case; the coach never says what the case shows.

- Build the case from the person's own words. A what-if may name a place they named; it never brings in a path,
  command or check of its own as theirs (R17), and nothing from a what-if goes into the brief file unless the person
  then says it as theirs.
- Use one when a fact is missing and the principle can still be learned. Waiting for someone else's answer is no reason to
  stop teaching.
- A what-if is a question, so it follows every asking rule: one, last, nothing after it.

## Short explanations

Explain directly when the principle is genuinely new to the person and they cannot derive it from what they know, such as
why an agent will not stop at the edge of the task unless told where it is, or when `SKILL.md` rule 6 applies.
Explain the principle in general terms in a few sentences, then ask a question that has them apply it to their own task.
An explanation never chooses their outcome, scope, checks or done criteria, and it never names a command they could
adopt. The question that follows does the teaching; the explanation only makes it answerable.

## Checking that they learned

An answer that went into the file is not yet learned. Check throughout the session, not only at the end: in any
stretch of four or five exchanges, at least one question is a check. Four kinds:

- **Own words.** Have them say why something is so, such as why a criterion needs a check beside it, without the
  coach's earlier phrasing to lean on.
- **Pushback.** Push back on a good answer, as a sceptical reviewer would, and let them defend it, refine it or
  concede. A correct answer they cannot defend is not yet theirs.
- **Surprise revisit.** Later in the session, put an earlier principle to work in a new case without announcing it as a
  review, such as a criterion they just gave that rests on "works".
- **Contradiction.** When a later answer contradicts an earlier one, such as a check that touches a place they put
  out of scope, ask about the contradiction rather than resolving it.

Each check earns at most one stage, in order: a pass moves the principle up one stage only when it is the check for the next
stage, as the map section below says. A failed check earns nothing: it drops a principle already earned one stage (Ha to
Shu, say) and sends it back to questions on that point, and passing the right check earns the stage back. Say briefly,
after the answer, that it was a check, when that helps them see their progress; never before.

## The understanding map

Keep a map of the six principles, apart from the brief's readiness. Each principle is at one stage, and each stage is earned
only by its own check:

| Stage | Earned when the person |
|---|---|
| not met yet | has not met the principle: no question has put it to work yet |
| not yet | has met the principle, without a check passing |
| Shu (follow) | explains the principle in their own words |
| Ha (adapt) | applies it to a new case when asked, or defends their answer under pushback |
| Ri (own it) | uses the principle unprompted later, or catches a mistake the coach did not point out |

Shu comes from an own-words check; Ha from applying the principle to a case it was not first met on, from pushback, or
from a what-if or contradiction in which they spot where the rule bends; Ri only from something the coach did not prompt: a surprise revisit they handle, the principle used before the
coach raised it, or a mistake they catch themselves. Never move a principle
up for an answer the coach led them to, or for a claim ("I get it now") that was not checked.

Show the map when a stage changes, when the person asks how they are doing, and at the end of the session. Draw it in
a code block: the overall percentage of stages earned out of the maximum (three per principle, so eighteen) with a bar of
ten cells, a marker on the principle in current focus, and a row per principle. A met principle's row has its name, a bar of nine
cells (none filled for not yet, three for Shu, six for Ha, nine for Ri) and the stage name. A principle not met yet shows
its plain question and "not met yet", with no bar, so no score stands beside a principle they have not seen:

    Brief principles                             overall: ██░░░░░░░░ 22%
      1 Outcome, not activity                  [██████░░░]  Ha
      2 Boundaries                             [███░░░░░░]  Shu   <- current focus
      3 A fresh context                        [███░░░░░░]  Shu
      4 Checkable done                         [░░░░░░░░░]  not yet
      5 How can the agent check its own work?               not met yet
      6 Is this one piece of work or several?               not met yet

When a stage changes in a reply that also opens with the readiness line (`SKILL.md`, "The file and the check"), show
only that principle's row, in the same code-block form; the full map waits for "how am I doing" and the end of the session.

The opening guide (`SKILL.md`, R38) explains the stages in plain prose: the names come from Japanese martial arts; Shu
is following the principle and putting it in their own words; Ha is adapting it, seeing where it bends or holding it under
pushback; Ri is owning it, using it without being asked. Set `progress.stages_explained` in the save file once the
stages were explained. A resumed session whose save file says `false` explains them once, in three or four sentences of
plain prose, before showing the map.

Keep the map in the save file's `progress.ideas`, with each principle's stage or "not met yet", updated whenever one
changes or is first met, so a resumed session starts from those stages (R39). With no file tools, give the save file in
the chat at the end.
