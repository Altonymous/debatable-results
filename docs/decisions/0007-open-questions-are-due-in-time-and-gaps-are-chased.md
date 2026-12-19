# 0007 Open questions are due in time, and every gap is chased

Date: 2026-12-19

## Context

Decision 0006 left two limits, written under "What was given up": a due date was checked only for being a real date,
and nothing checked that a gap had an open question explaining it. The owner asked for both to be addressed. This
record replaces that part of 0006; the rest of 0006 stands.

## Options considered

For the due date:

1. Compare it with today's date and fail when it has passed.
2. Compare it with the date the blocked work needs the answer.

For the pairing:

3. A new gate that fails when a gap has no open question.
4. A warning that says the gap has no owner.

## Choice

Options 2 and 4.

Gate G07: a question is due on or before a Now item's earliest or hard date, the first day of a Next item's quarter, or
the goal's deadline when it blocks the roadmap. Later items carry no date, so they set none.

Warning W04: when the roadmap or an item fails a gate and no open question blocks it, the check says nobody is named as
closing the gap. The coach is told to act on this warning, not merely mention it.

Option 1 was rejected because the script would then give a different verdict on the same file on a different day, and
the harness could not state an expected verdict. Option 3 was rejected because such a gate can only fail alongside the
gate that found the gap. It could never fail alone, which the harness requires of every gate, and it would not change
the verdict, which is already "not ready".

## What was given up

- An overdue question is not caught. The script does not know today's date, by design. Whoever reviews the roadmap on
  its review date has to look at the due dates.
- The pairing is per item, not per field. One open question blocking an item silences the warning for all of that
  item's gaps.
- W04 does not change the exit status. A roadmap with unchased gaps is refused because of the gaps, not because they
  are unchased.
