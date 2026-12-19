# Requirements

Numbered product rules. Code that implements a rule cites its number.

A rule is **confirmed** when the owner stated it. A rule is **proposed** when the builder wrote it and the owner has not
yet said yes. A proposed rule is not a rule: it is the builder's best reading, kept visible so it can be confirmed,
changed or struck. Do not turn a remark from a conversation into a confirmed rule; add it as proposed and ask.

Changing this file needs a new decision record in the same pull request (`scripts/pr-rules`).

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

- Status: proposed

## R12

The upper estimates of all Now items fit within capacity less a buffer for unplanned work. A buffer under 20 percent
draws a warning.

- Status: proposed

## R13

The roadmap has an owner and a review date.

- Status: proposed

## R14

The roadmap says what is not being done and why.

- Status: proposed

## R15

Dependencies between items exist on the roadmap, do not loop, and never point to a later horizon.

- Status: proposed

## R16

Each horizon has its own bar. Beyond the six criteria, a Next or Now item has a solution hypothesis and a Now item has a
named owner. The check also reports the most committed horizon an item is ready for.

- Status: proposed

## R17

The coach asks one question at a time, does not accept a vague answer, and never invents a goal, number, piece of
evidence or estimate. When the person does not know, the gap is recorded as an open question with an owner.

- Status: proposed. This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.

## R25

An unknown is accepted into the roadmap file but never past a gate: the field stays empty and its gate fails. The
unknown is recorded as an open question with a named owner, a due date, and the items it blocks, so that someone can
chase it and the roadmap can say what each item is waiting on. The answer has to be due before the blocked work needs
it, and a gap that no open question covers is reported.

- Status: confirmed (owner, 2026-12-19)
- Pass condition, proposed: a question is due on or before a Now item's earliest or hard date, the first day of a Next
  item's quarter, or the goal's deadline when it blocks the roadmap. A gap with no open question draws a warning, not a
  second failure, because the gate that found the gap already blocks.
