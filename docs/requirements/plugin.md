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

The coach keeps a plain-words map of the ideas the person has shown they understand, kept apart from the document's
readiness. An idea counts as understood only after two separate checks, at least one of them not prompted by the coach
just before. The coach shows the map when it changes, when asked, and at the end of the session, so a short session
still leaves the person with what they learned. Readiness is told in plain words, and the script's full map is shown
only on request.

- Status: confirmed (owner, 2026-12-19). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
