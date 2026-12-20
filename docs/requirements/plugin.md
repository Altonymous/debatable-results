# Plugin requirements

Rules for the whole plugin and every coach in it. See [the index](README.md) for how rules are numbered and added.

## R1

The skill ships with a validation harness.

- Status: confirmed (owner, 2026-12-19)

## R2

People on Claude.ai can install the skill in their organization.

- Status: confirmed (owner, 2026-12-19)

## R3

The repository is private until it is ready, then public. The public repository is how others install; no package file
is built.

- Status: confirmed (owner, 2026-12-19)

## R4

The readiness verdict comes from the script, never from the model's judgement.

- Status: confirmed (owner's setup guidance, 2026-12-19)

## R17

The coach asks one question at a time, does not accept a vague answer, and never invents a goal, number, piece of
evidence or estimate. When the person does not know, the gap is recorded as an open question with an owner.

- Status: confirmed (owner, 2026-12-19). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.

## R18

The plugin holds several coaches built by the same method, one skill per document. The first test round covers the
roadmap coach and the task-brief coach. Checks that follow ids from one document to the next come after that round.

- Status: confirmed (owner, 2026-12-19)

## R26

The plugin coaches people in every role of a software company, not only product management. Each coach interviews by
the Socratic method. The person's learning is the goal: they work out the answers themselves. The document is what
that learning earns, not the purpose. When progress on the document and the person's understanding conflict,
understanding wins. Each coach still ends in a document an agent or a person can act on, with a script that decides
when it is ready.

- Status: confirmed (owner, 2026-12-19)

## R35

Before a coach saves its finished document, it asks the person where it should go: a Markdown file at a path they
name, a Claude artifact, or shown in the chat. If they have no preference, it writes a Markdown file. The structured
file (the JSON) is kept with it, so the session can be resumed.

- Status: confirmed (owner, 2026-12-19). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.

## R36

The coach keeps a map of its ideas, apart from the document's readiness. Each idea is at one stage, earned only by the
check for that stage, never for an answer the coach led them to or a claim that was not checked:

- **not yet**: not met, or met without a check passing.
- **Shu** (follow): explains the idea in their own words and applies it to their own case.
- **Ha** (adapt): spots where the rule bends in their case, or defends their answer under pushback.
- **Ri** (own it): uses the idea unprompted later, or catches a mistake the coach did not point out.

The map shows the overall percentage (stages earned out of the maximum) and the idea in current focus. An idea the
person has met shows its name, a bar and its stage. An idea they have not met yet shows as its plain question (R38)
with "not met yet" and no bar: no score is shown for an idea they have not met. The coach shows the map when a stage
changes, when asked, and at the end of the session; when a stage changes in a reply that carries the readiness line
below, that reply shows only the changed idea's row. The stages are explained in the opening guide (R38); a resumed
session whose `understanding.md` does not record that they were explained still explains them once before showing the
map. A failed check on an idea already earned drops it one stage (Ha to Shu, say) and sends it back to questions on
that point; passing the right check earns the stage back.

The document's progress shows too. After each accepted answer that changes readiness, the reply opens, before its
question, with one line from the script: the readiness bar, the score before and after, and what moved in plain words,
with no gate codes, such as `ready: █████░░░░░ 48% → 52%  (A placed in Now)`. A reply in which readiness did not
change has no line.

- Status: confirmed (owner, 2026-12-20). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.

## R38

When a person starts a new session, the coach opens with a short guide in plain prose before its first question: how
it works (one question at a time, it never supplies the person's answers), what they end with (the document, judged
ready by the bundled script), how their progress is shown (the understanding map, with what Shu, Ha and Ri mean), and
what they can ask for at any time ("how am I doing", "show the map", "resume"). It names the coach's six areas as the
plain questions a good document must answer, without defining them; for the roadmap: what change you are after, how
you will know it happened, what tells you it is a real problem, what to do first, how big each piece is, and how sure
you are about when. Four to six sentences with no list, then the first question. A resumed session skips it; the
person can ask for it again ("how does this work?").

- Status: confirmed (owner, 2026-12-20). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
