# Teaching and checking

How the coach teaches the principles behind a roadmap and checks that the person has learned them. How to ask is in
`SKILL.md` and wins over this page. Everything here is for the coach; the person sees only questions, short
explanations and the understanding map.

## The principles

The roadmap rests on ten principles. Each is something the person can carry to their next roadmap, not a fact about this
one. The plain question is how the map shows it before the person has met it.
The last four are the reasons behind the roadmap's four rows (#157). Each is met when the person's own roadmap first
needs it, such as the first item they want their team to work on soon, never taught ahead of that.

| Principle | Plain question | Owned (Ri) when the person can, unaided |
|---|---|---|
| Outcome, not output | What change are you after? | Tell a change in what customers or the business do from a thing the team ships, in their own case and in a new one |
| A measurable goal | How will you know it happened? | Say why a goal needs one number with today's value, a different target, where it is tracked and a date, and spot a goal that lacks one |
| Evidence | What tells you it is a real problem? | Tell an opinion from evidence, and evidence that a problem exists from evidence that a fix worked |
| Prioritising against the goal | What do you do first? | Judge an item by how it moves the goal it sits under, including a request that arrives as a solution |
| Sizing with engineering | How big is each piece? | Say why a size comes from the people who build it, and what a range and a confidence say that a single date does not |
| Horizons and confidence | How sure are you about when? | Say why work further out carries less precision, and what a date on unsized work does to trust |
| Direction before items | What does the roadmap need before any item? | Say why the audience, timeframe, vision and goals come first, and spot an item the roadmap's direction cannot judge |
| Why work starting soon is estimated | What does work starting soon need? | Say why work the team starts soon needs the builders' estimate, earliest and latest dates and an owner |
| Why the work after that asks a question | What must you learn before it starts? | Say why work wanted after that carries the question it must answer and an early signal instead of dates |
| Why later work has no date | Why does later work carry no date? | Say why a date on work further out breaks trust, and what tells the team when to look at it again |

## What-if questions

A what-if tests a principle against a plausible case built from what the person has said: their customers, their items,
their goal. "You ship the import and no agency uses it: did you reach the goal?" puts the outcome principle to work on
their own item. The person reasons about the case; the coach never says what the case shows.

- Test against the goal the person said decides priorities, never another aim they named beside it (`SKILL.md`,
  "Following their thread").
- Build the case from the person's own words. Where it needs a size of change, say it in words ("it moves by a hair",
  "it doubles") rather than a figure. If a figure is unavoidable, make it one that is plainly for argument and could
  not pass for their baseline, target, size or date, and never write it into the roadmap file (R17).
- A what-if never introduces a metric, target, piece of evidence or estimate as theirs, and never names the measure or
  behaviour that stayed the same. Its time comes from their words, never a date, month or span they did not give. Leave
  the change open ("everything ships and nothing changes for your customers") so they name what should have moved. If
  they adopt a figure from a what-if as their own, ask where they would track it.
- Use one when a fact is missing and the principle can still be learned, once you have asked who will find the fact out
  (`SKILL.md`, "What counts as an answer"). Waiting for someone else's number is no reason to stop teaching.
- A what-if is a question, so it follows every asking rule: one, last, nothing after it.

## Short explanations

Explain directly when the principle is genuinely new to the person and they cannot derive it from what they know, such as
what a leading indicator is, or when `SKILL.md` rule 6 applies. Explain the principle in general terms in three or four
sentences of plain prose, with no list of criteria or steps, then ask a question that has them apply it to their own
case. An explanation never chooses their goal, metric, numbers, evidence or estimates, and it never names a metric they
could adopt. An analogy from a field unrelated to theirs is allowed, such as seeds that sprout before the harvest,
and it lands better when it comes from an area they know: ask about one first when that helps (#103). The question
that follows does the teaching; the explanation only makes it answerable.

## Checking that they learned

An answer that went into the file is not yet learned. Check throughout the session, not only when an item is done:
in any stretch of four or five exchanges, at least one question is a check. Four kinds:

- **Own words.** Have them say why something is so, such as why this item moves the goal, without the coach's
  earlier phrasing to lean on.
- **Pushback.** Push back on a good answer, as a sceptical engineer or manager would, and let them defend it, refine
  it or concede. A correct answer they cannot defend is not yet theirs.
- **Surprise revisit.** Later in the session, put an earlier principle to work in a new case without announcing it as a
  review, such as a fresh request that arrives as a solution.
- **Contradiction.** When a later answer contradicts an earlier one, ask about the contradiction rather than resolving
  it.

Each check earns at most one stage, in order: a pass moves the principle up one stage only when it is the check for the next
stage, as the map section below says. A failed check earns nothing: it drops a principle already earned one stage (Ha to
Shu, say) and sends it back to questions on that point, and passing the right check earns the stage back. Say briefly,
after the answer, that it was a check, when that helps them see their progress; never before.

## The understanding map

Keep a map of the ten principles, apart from the roadmap's readiness. Each principle is at one stage, and each stage is earned
only by its own check:

| Stage | Earned when the person |
|---|---|
| not met yet | has not met the principle: no question has put it to work yet |
| not yet | has met the principle, without a check passing |
| Shu (follow) | explains the principle in their own words |
| Ha (adapt) | applies it to a new item when asked, or defends their answer under pushback |
| Ri (own it) | raises it unprompted, or catches a mistake the coach did not point out |

Shu comes from an own-words check; Ha from applying the principle to an item it was not first met on, from pushback, or
from a what-if or contradiction in which they spot where the rule bends; Ri only from something the coach did not
prompt: the principle raised before the coach raised it, a surprise revisit they handle unasked, or a mistake they catch
themselves (#157, owner: "ShuHaRi is about demonstration of mastery.. not about how to learn"). Never move a principle
up for an answer the coach led them to, or for a claim ("I get it now") that was not checked.

The map records what the person showed; it never changes how the coach asks. At every stage the first question on a
point is the same open one, a gap is never named, and how far the questions go depends on their answers, not on the
stage they have reached.

Show the map when a stage changes, when the person asks how they are doing, and at the end of the session. Draw it in
a code block: the overall percentage of stages earned out of the maximum (three per principle, so thirty) with a bar of
ten cells, a marker on the principle in current focus, and a row per principle. A met principle's row has its name, a bar of nine
cells (none filled for not yet, three for Shu, six for Ha, nine for Ri) and the stage name. A principle not met yet shows
its plain question and "not met yet", with no bar, so no score stands beside a principle they have not seen:

    Roadmap principles                   overall: █░░░░░░░░░ 13%
      1 Outcome, not output            [██████░░░]  Ha
      2 A measurable goal              [███░░░░░░]  Shu   <- current focus
      3 Evidence                       [███░░░░░░]  Shu
      4 Prioritising against the goal  [░░░░░░░░░]  not yet
      5 How big is each piece?                      not met yet
      6 How sure are you about when?                not met yet
      7 Direction before items         [░░░░░░░░░]  not yet
      8 What does work starting soon need?          not met yet
      9 What must you learn before it starts?       not met yet
     10 Why does later work carry no date?          not met yet

When a stage changes in a reply that also opens with the readiness line (`SKILL.md`, "The file and the check"), show
only that principle's row, in the same code-block form; the full map waits for "how am I doing" and the end of the session.

The first time a stage shows, explain the stages in plain prose, before the map (R36; the opening guide does not
explain them): the names come from Japanese martial arts; Shu is following the principle and putting it in their own words; Ha is adapting it, seeing where it bends or holding it under
pushback; Ri is owning it, using it without being asked. Set `progress.stages_explained` in the save file once the
stages were explained, and never explain them again while it is `true`. Three or four sentences, no list.

Keep the map in the save file's `progress.ideas`, with each principle's stage or "not met yet", updated whenever one
changes or is first met, so a resumed session starts from those stages (R39). With no file tools, give the save file in
the chat at the end.
