# Roadmap requirements

Rules for the roadmap coach, `plugin/skills/roadmap/`, and the roadmap it produces.
See [the index](README.md) for how rules are numbered and added.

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
- Amendment, confirmed (owner, 2026-12-20, #140): the review is a date or a cadence in the person's words, such as
  "monthly, shared with the team", and the gate passes on either.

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

## R25

An unknown is accepted into the roadmap file but never past a gate: the field stays empty and its gate fails. The
unknown is recorded as an open question with a named owner, a due date, and the items it blocks, so that someone can
chase it and the roadmap can say what each item is waiting on. The answer has to be due before the blocked work needs
it, and a gap that no open question covers is reported.

- Status: confirmed (owner, 2026-12-19)
- Pass condition, proposed: a question is due on or before a Now item's earliest or hard date, the first day of a Next
  item's quarter, or the goal's deadline when it blocks the roadmap. A gap with no open question draws a warning, not a
  second failure, because the gate that found the gap already blocks.
