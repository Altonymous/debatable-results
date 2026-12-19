# Requirements

Numbered product rules. Code that implements a rule cites its number.

A rule is **confirmed** when the owner stated it. A rule is **proposed** when the builder wrote it and the owner has not
yet said yes. A proposed rule is not a rule: it is the builder's best reading, kept visible so it can be confirmed,
changed or struck. Do not turn a remark from a conversation into a confirmed rule; add it as proposed and ask.

A pull request that changes this file states its decision and what enforces it (`scripts/pr-body` P05).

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

## R5

An item is judged on its problem.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: the problem statement has at least six words, and the item says how solving it moves the
  goal metric. Required at every horizon.

## R6

An item is judged on its success metric.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: a Now item has a metric with a name, a baseline number, a different target number, and how
  it is measured.

## R7

An item is judged on its evidence.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: a Now item has at least one piece of evidence and a stated confidence of low, medium or
  high.

## R8

An item is judged on four risks: value, usability, feasibility and viability.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: for a Now item each risk is marked addressed or accepted, with a note saying how.
  Feasibility must be addressed; it cannot be merely accepted.

## R9

An item is judged on its engineering size.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: a Next item has a rough size. A Now item has a low and a high estimate with a unit, and the
  estimate came from engineering.

## R10

An item is judged on its time horizon.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: a Later item carries no date or quarter. A Next item targets a quarter. A Now item has a
  date range with a confidence of 50 to 99 percent, or a hard date with the reason it is fixed.

## R11

The roadmap has one measurable goal: a metric with a baseline, a different target, how it is measured, and a deadline.

- Status: confirmed (owner, 2026-12-19)

## R12

The upper estimates of all Now items fit within capacity less a buffer for unplanned work. A buffer under 20 percent
draws a warning.

- Status: confirmed (owner, 2026-12-19)

## R13

The roadmap has an owner and a review date.

- Status: confirmed (owner, 2026-12-19)

## R14

The roadmap says what is not being done and why.

- Status: confirmed (owner, 2026-12-19)

## R15

Dependencies between items exist on the roadmap, do not loop, and never point to a later horizon.

- Status: confirmed (owner, 2026-12-19)

## R16

Each horizon has its own bar. Beyond the six criteria, a Next or Now item has a solution hypothesis and a Now item has a
named owner. The check also reports the most committed horizon an item is ready for.

- Status: confirmed (owner, 2026-12-19)

## R17

The coach asks one question at a time, does not accept a vague answer, and never invents a goal, number, piece of
evidence or estimate. When the person does not know, the gap is recorded as an open question with an owner.

- Status: confirmed (owner, 2026-12-19). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.

## R18

The plugin holds several coaches built by the same method, one skill per document. The first test round covers the
roadmap coach and the task-brief coach. Checks that follow ids from one document to the next come after that round.

- Status: confirmed (owner, 2026-12-19)

## R19

A PRD is judged on its problem: who has it, what it costs them, and the evidence that it is real. It names the roadmap
item it serves when there is one.

- Status: confirmed (owner, 2026-12-19)

## R20

A PRD is judged on its goals: at least one goal with a metric, a baseline number, a different target number and how it
is measured, and at least one stated non-goal.

- Status: confirmed (owner, 2026-12-19)

## R21

A PRD is judged on its requirements: each has an id, a statement, a priority of must, should or could, and traces to a
goal.

- Status: confirmed (owner, 2026-12-19)

## R22

A PRD is judged on its acceptance criteria: every must requirement has at least one criterion that states an
observable result under named conditions (device, data, environment), so that a test can be written from it without
asking the author.

- Status: confirmed (owner, 2026-12-19)

## R23

A PRD is judged on its scope: who the users are, what is out of scope, and the constraints and dependencies the work
must respect.

- Status: confirmed (owner, 2026-12-19)

## R24

A PRD is judged on its readiness for engineering: it has an owner, a named engineering reviewer, a review date, and
every open question and risk has a named owner.

- Status: confirmed (owner, 2026-12-19)

## R25

An unknown is accepted into the roadmap file but never past a gate: the field stays empty and its gate fails. The
unknown is recorded as an open question with a named owner, a due date, and the items it blocks, so that someone can
chase it and the roadmap can say what each item is waiting on. The answer has to be due before the blocked work needs
it, and a gap that no open question covers is reported.

- Status: confirmed (owner, 2026-12-19)
- Pass condition, proposed: a question is due on or before a Now item's earliest or hard date, the first day of a Next
  item's quarter, or the goal's deadline when it blocks the roadmap. A gap with no open question draws a warning, not a
  second failure, because the gate that found the gap already blocks.

## R26

The plugin coaches people in every role of a software company, not only product management. Each coach interviews by
the Socratic method, so the person works out the answers and learns, and each ends in a document an agent or a person
can act on, with a script that decides when it is ready.

- Status: confirmed (owner, 2026-12-19)

## R27

A task brief is judged on its outcome: one change, written as what will be true when it is done, and why it is wanted.
It names what it serves (an issue, a roadmap item, a PRD requirement) when there is one.

- Status: proposed (builder, 2026-12-19)
- Pass condition, proposed: the brief has a title, an outcome of at least six words, and a reason of at least six words.
  An outcome that starts with an activity verb ("Refactor", "Look into", "Work on") draws a warning, since it
  probably describes effort, not a result.

## R28

A task brief is judged on its boundaries: where the work may change things, what is out of scope, and the constraints
it must respect.

- Status: proposed (builder, 2026-12-19)
- Pass condition, proposed: at least one place in scope (a path, module or area), at least one thing out of scope, and
  a list of constraints, which may be the single entry "none" written on purpose.

## R29

A task brief gives the agent its starting context: what to read first and why, so that an agent with a fresh context
does not have to rediscover it.

- Status: proposed (builder, 2026-12-19)
- Pass condition, proposed: at least one starting point (a file, a document or a command), each with a reason it
  matters.

## R30

A task brief says how the work will be checked. Each check is a command with its expected result, or a manual step with
the result to observe and who does it. At least one check is a command the agent can run itself, unless the brief says
why none can be.

- Status: proposed (builder, 2026-12-19)
- Pass condition, proposed: every check has an id; a command check has the command and an expected exit status or
  output; a manual check has the step, the result to observe and a named person. With no command check, a reason is
  written.

## R31

A task brief says what done looks like: each done criterion is a result someone can observe, and each is covered by at
least one check.

- Status: proposed (builder, 2026-12-19)
- Pass condition, proposed: at least one done criterion, each at least four words and naming the id of a check that
  exists. A criterion built on a vague word ("works", "clean", "properly", "as expected", "better") draws a warning.

## R32

A task brief is one task: small enough for one agent to finish in one fresh context. A bigger piece of work becomes
several briefs.

- Status: proposed (builder, 2026-12-19)
- Pass condition, proposed: at most 5 done criteria and at most 8 places in scope. Both numbers are thresholds in the
  gates page, not laws. An outcome joined by "and" draws a warning that it may be two tasks.

## R33

An unknown in a task brief is an open question with an owner and a due date. A question that blocks the work keeps the
brief from being ready. A question that does not block says what the agent should assume until it is answered.

- Status: proposed (builder, 2026-12-19)
- Pass condition, proposed: every open question has an owner, a due date, and either `blocking` or an assumption. Any
  blocking question fails the brief.

## R34

A task brief names who accepts the work: the person who answers the agent's questions and says it is done.

- Status: proposed (builder, 2026-12-19)
- Pass condition, proposed: a named owner.
