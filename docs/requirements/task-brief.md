# Task-brief requirements

Rules for the task-brief coach and the task brief it produces (#31). See [the index](README.md) for how rules are
numbered and added.

## R27

A task brief is judged on its outcome: one change, written as what will be true when it is done, and why it is wanted.
It names what it serves (an issue, a roadmap item, a PRD requirement) when there is one.

- Status: confirmed (owner, 2026-12-19)
- Pass condition: the brief has a title, an outcome of at least six words, and a reason of at least six words.
  An outcome that starts with an activity verb ("Refactor", "Look into", "Work on") draws a warning, since it
  probably describes effort, not a result.

## R28

A task brief is judged on its boundaries: where the work may change things, what is out of scope, and the constraints
it must respect.

- Status: confirmed (owner, 2026-12-19)
- Pass condition: at least one place in scope (a path, module or area), at least one thing out of scope, and
  a list of constraints, which may be the single entry "none" written on purpose.

## R29

A task brief gives the agent its starting context: what to read first and why, so that an agent with a fresh context
does not have to rediscover it.

- Status: confirmed (owner, 2026-12-19)
- Pass condition: at least one starting point (a file, a document or a command), each with a reason it
  matters.

## R30

A task brief says how the work will be checked. Each check is a command with its expected result, or a manual step with
the result to observe and who does it. At least one check is a command the agent can run itself, unless the brief says
why none can be.

- Status: confirmed (owner, 2026-12-19)
- Pass condition: every check has an id; a command check has the command and an expected exit status or
  output; a manual check has the step, the result to observe and a named person. With no command check, a reason is
  written.

## R31

A task brief says what done looks like: each done criterion is a result someone can observe, and each is covered by at
least one check.

- Status: confirmed (owner, 2026-12-19)
- Pass condition: at least one done criterion, each at least four words and naming the id of a check that
  exists. A criterion built on a vague word ("works", "clean", "properly", "as expected", "better") draws a warning.

## R32

A task brief is one task: small enough for one agent to finish in one fresh context. A bigger piece of work becomes
several briefs.

- Status: confirmed (owner, 2026-12-19)
- Pass condition: at most 5 done criteria and at most 8 places in scope. Both numbers are thresholds in the
  gates page, not laws. An outcome joined by "and" draws a warning that it may be two tasks.

## R33

An unknown in a task brief is an open question with an owner and a due date. A question that blocks the work keeps the
brief from being ready. A question that does not block says what the agent should assume until it is answered.

- Status: confirmed (owner, 2026-12-19)
- Pass condition: every open question has an owner, a due date, and either `blocking` or an assumption. Any
  blocking question fails the brief.

## R34

A task brief names who accepts the work: the person who answers the agent's questions and says it is done.

- Status: confirmed (owner, 2026-12-19)
- Pass condition: a named owner.

## R37

The task-brief coach does not search the person's repository for answers. What is in scope, how the work is checked
and what done looks like are theirs to say. The coach reads a file only when the person points to it, and then only to
understand their answer.

- Status: confirmed (owner, 2026-12-19). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
