# Roadmap requirements

Rules for the roadmap coach, `plugin/skills/roadmap/`, and the roadmap it produces.
See [the index](README.md) for how rules are numbered and added.

## R5

An item is judged on its problem.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: the problem statement has at least six words, and the item says how solving it moves the
  goal metric. Required at every horizon.
- Amendment, confirmed (owner, 2026-12-20, #157), the goal link: an item names one recorded roadmap goal and
  says how solving the problem moves that goal; a goal that is not recorded fails ("not the goal"). A Later item may
  instead name a goal the roadmap does not have yet, which becomes a Direction open question (R11); a Later item
  with no goal at all is a wish and fails.
- Amendment, confirmed (owner, 2026-12-20), several goal links: asked "Confirm the rule: several goal links allowed,
  each with its own 'how it moves this goal', and a link without one fails?", the owner answered "Yes, confirm". An
  item may link one or more roadmap goals; every link names a recorded goal (a Later link may name one not recorded
  yet, as above) and says how solving the problem moves that goal, and a link without its own "how" fails. A file
  with a single link still reads as one link.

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
- Amendment, confirmed (owner, 2026-12-20, #157), Next: a Next item has an early signal and a stated
  confidence. "Nothing yet" is an allowed signal, and it becomes the first thing the item must learn (R16).

## R8

An item is judged on four risks: value, usability, feasibility and viability.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: for a Now item each risk is marked addressed or accepted, with a note saying how.
  Feasibility must be addressed; it cannot be merely accepted.
- Amendment, confirmed (owner, 2026-12-20, #157): each of the four risks says how it is handled. A plan with a
  date and a fallback counts; ignoring a risk does not. Feasibility needs at least a plan: addressed or planned, never
  merely accepted.

## R9

An item is judged on its engineering size.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: a Next item has a rough size. A Now item has a low and a high estimate with a unit, and the
  estimate came from engineering.
- Amendment, confirmed (owner, 2026-12-20, #157): a Next item's rough size is S, M or L, or a wide range. A
  Now item's size range comes from the people building it. A Later item carries no size.

## R10

An item is judged on its time horizon.

- Status: confirmed as a criterion (owner's setup guidance, 2026-12-19)
- Pass condition, proposed: a Later item carries no date or quarter. A Next item targets a quarter. A Now item has a
  date range with a confidence of 50 to 99 percent, or a hard date with the reason it is fixed.
- Amendment, confirmed (owner, 2026-12-20, #157): a Later item carries no date, quarter or size. A Now item
  has optimistic and pessimistic dates, or a fixed date with its reason.

## R11

The roadmap has one measurable goal: a metric with a baseline, a different target, how it is measured, and a deadline.

- Status: confirmed (owner, 2026-12-19)
- Amendment, confirmed (owner, 2026-12-20, #157), Direction, replacing the one goal: what the roadmap needs
  before any item. These parts are the Direction readiness row.
  - Vision: what the product is, for whom, and why; the test each item is held to.
  - Company goals it serves: inherited, recorded as given with their source. None is the first open question, never
    invented.
  - Roadmap goals: one or more, each with a measure, a baseline, a different target, where it is read and a deadline,
    and each naming the company goal it serves.
- Amendment, confirmed (owner, 2026-12-20), several company goals: asked "Should an item be able to serve several
  roadmap goals, and a roadmap goal several company goals, as a confirmed rule?", the owner answered "I believe that
  to be true.. does the industry disagree?"; asked then "Confirm the rule: several links allowed, each with its own
  'how it moves this goal', and a link without one fails?", the owner answered "Yes, confirm". A roadmap goal may
  name one or more company goals it serves, as a list of ids, and every one it names is a recorded company goal; the
  "how" belongs to an item's goal links only (R5). A file with a single company goal still reads as one.
  - Timeframe: the period the roadmap covers; the goals' deadlines cover it.
  - Owner and audience: the audience sets how much detail it needs.
  - Hard constraints: capacity, fixed dates, budget; known facts, not estimates.
  - Not here: items, sizes, dependencies, risks, item open questions.
- Amendment, confirmed (owner, 2026-12-20, content check, "A, tracked in" and "Yes, rename"): what a person reads as
  "where it is read" or "Measured by" says "tracked in", and the save file's `measured_by` is `tracked_in`; a file
  saved with `measured_by` is still read.
- Amendment, confirmed (owner, 2026-12-20, content check, option C), what Direction counts: told that the Direction
  row also counted the review date or cadence, the not-doing list and the open questions blocking the whole roadmap,
  the owner said "Direction feels like it should stay focused on what enables the Roadmap to be started or considered finished.
  Some of these feel like things that aren't part of direction. Not-doing list feels like it's to help with
  communication, not something that would be counted as Direction; same with open questions. Review date and Cadence
  also are checkin and signoff style things.. not direction. Let's not shove them in because of our deadline." Offered a fifth scored row (A), required to publish but in no row (B), or asked and shown but
  never required (C), the owner answered "Let's put them in C for now. We'll revisit after the release." For 1.0 the
  Direction row counts exactly the parts listed above: vision, company goals, roadmap goals, timeframe, owner and
  audience, hard constraints. The coach still asks for the three and the page still shows them, but they count in no
  row, lower no figure and do not block ready. To be revisited after the release.
- Amendment, confirmed (owner, 2026-12-20, #199, "Yes, confirm"; see R17), what leadership gives: the owner, the
  audience, the timeframe, the vision, the company goals and the hard constraints with capacity are intake parts,
  decided above the person and recorded as given with where they come from. The roadmap goals are the person's own and
  are coached. An intake part the person does not have is not invented and not left unasked: it becomes an ask of
  their leaders that they can make and defend, stored as an open question blocking the roadmap, with their ask and
  reason, who it goes to and by when. The Direction row counts the same parts as before, and no save-file field is
  added.

## R12

The upper estimates of all Now items fit within capacity less a buffer for unplanned work. A buffer under 20 percent
draws a warning.

- Status: confirmed (owner, 2026-12-19)
- Amendment, confirmed (owner, 2026-12-20, #157): the fit is part of the Now row: all Now ranges within
  capacity minus the buffer. Capacity itself is a Direction hard constraint (R11).

## R13

The roadmap has an owner and a review date.

- Status: confirmed (owner, 2026-12-19)
- Amendment, confirmed (owner, 2026-12-20, #140): the review is a date or a cadence in the person's words, such as
  "monthly, shared with the team", and the gate passes on either.
- Amendment, confirmed (owner, 2026-12-20, content check, option C; see R11): for 1.0 only the owner is required; the
  review date or cadence is asked and shown, never required. To be revisited after the release.

## R14

The roadmap says what is not being done and why.

- Status: confirmed (owner, 2026-12-19)
- Amendment, confirmed (owner, 2026-12-20, content check, option C; see R11): for 1.0 the not-doing list is asked
  and shown, never required. To be revisited after the release.

## R15

Dependencies between items exist on the roadmap, do not loop, and never point to a later horizon.

- Status: confirmed (owner, 2026-12-19)
- Amendment, confirmed (owner, 2026-12-20, #157): order is part of each item's own row. Nothing in Now waits
  on Next or Later; a Next item waits only on Now or other Next items.

## R16

Each horizon has its own bar. Beyond the six criteria, a Next or Now item has a solution hypothesis and a Now item has a
named owner. The check also reports the most committed horizon an item is ready for.

- Status: confirmed (owner, 2026-12-19)
- Amendment, confirmed (owner, 2026-12-20, #157), the buckets: the four readiness rows are Direction (R11),
  Now, Next and Later, and ready is not done: a plan for a risk counts. Each row's figure counts only its own bucket's
  parts; the Total stays the overall.
- Amendment, confirmed (owner, 2026-12-20, #157), the Total: asked "Should Total be the equal average of Foundations,
  Now, Next and Later, rather than a count of all parts?", the owner answered "Yes". The Total is the equal average of
  the rows that have parts, rounded like the rows; Direction always counts and a lane with nothing in it is left out.
- Amendment, confirmed (owner, 2026-12-20), no Total without an item: asked "Should Readiness show no figure until at
  least one item is in any lane, with empty lanes still allowed?", the owner answered "Yes". While no item is in any
  lane (Ideas do not count) the Total has no figure: the check, the page and the recorded score show "—" or null,
  never 100%. Direction still shows its own figure, and an empty lane is still allowed and left out of the average.
- Amendment, confirmed (owner, 2026-12-20), the first bucket's name: asked "Should the bucket be named Direction?",
  the owner answered "Yes". The bucket first named Foundations is Direction, in the check's output, its JSON and the
  page; quotes of earlier answers keep the word they were given in.
  - Now, ready to commit: the problem, who has it and what it costs them; the goal link (R5); an approach, a solution
    hypothesis plus the chunks of work at outcome level (#144), no tasks; its own success measure, with a baseline, a
    target and where it is read, an early signal for the goal; evidence and confidence (low, medium or high); four
    risks, each with how it is handled (R8); a size range from the people building it, and optimistic and pessimistic
    dates, or a fixed date with its reason; one named owner; it fits: all Now ranges within capacity minus the buffer,
    and nothing in Now waits on Next or Later; its open questions have an owner and are due before the work needs
    them, and they count against this item. Not here: PRD detail, task breakdown, hours, design.
  - Next, worth shaping: the problem, who has it and what it costs them; the goal link to a recorded goal, where a goal
    that ends before the item ships means the goal or the timeframe is incomplete; an approach idea, a hypothesis or
    two to choose between, no chunks yet; an early signal and confidence, where "nothing yet" is allowed and becomes
    the first thing to learn; a rough size, S, M or L, or a wide range; a target quarter; what it must learn to reach
    Now: the biggest unknown or risk, who finds out and by when, which are its open questions and count against Next;
    order: it waits only on Now or other Next items. Not here: an engineering estimate, its own success measure, a
    full risk review, an owner, dates.
  - Later, worth remembering: a problem, not a feature, who has it and what it costs them; the goal link to a recorded
    goal, or a goal the roadmap does not have yet, which becomes a Direction open question, while no goal at all is
    a wish; no date, quarter or size; optionally, the trigger that would move it to Next. Not here: approach,
    evidence, sizes, owners, risks.
- Amendment, confirmed (owner, 2026-12-20, #157,
  https://github.com/Altonymous/debatable-results/issues/157#issuecomment-7894294573), Ideas: anything the learner
  raises is captured in their words in an Ideas area, with no bar, outside the lanes and outside the score, and shown
  on the page below Later. It moves into a lane only when the learner directs it; the coach never moves an item
  itself.
- Amendment, confirmed (owner, 2026-12-20, #157,
  https://github.com/Altonymous/debatable-results/issues/157#issuecomment-7894420381, owner: "Yes, add to #157"),
  import: the coach reads a roadmap in any form it is handed and never asks for it reformatted. Each part goes in its
  slot in the document's own words, and what the document does not say stays empty as a gap. An item the document
  gives a time for goes in the matching lane; one with no time is an Idea. The save file records the source, the
  script grades the converted roadmap at once, and the coach gives its readiness rows; the person's understanding
  keeps its own baseline. Then the coach goes on with one plain question, starting with Direction.
- Amendment, confirmed (owner, 2026-12-20, content check, "Yes, Readiness"): the overall figure is called Readiness
  everywhere, in place of Total. The amendments above that say Total mean this figure.
- Recorded so nobody changes them (owner, 2026-12-20, content check): "A, keep script", the script's part counts are
  the truth; "A, only beside figure", the word "commit" is kept away only from the readiness figure, and explanatory
  text such as "Nothing committed yet." stays.
- Amendment, confirmed (owner, 2026-12-20, content check, option C; see R11): the Direction row counts only the R11
  parts; the review, the not-doing list and the roadmap's own open questions are in no row and do not block ready.
  Every open question still says what it blocks, in no row. To be revisited after the release.
- Amendment, confirmed (owner, 2026-12-20, #198, "Yes, confirm rule"): a Now item with an open question blocking it
  cannot be 100% ready (owner: "I think the Open Questions for a Card should prevent it from being 100% ready in
  Now"). It counts as one more part of a Now item, which then has 14, and it closes when the question is answered or
  the item moves to Next. Next and Later items show their open questions and lose no part for them.

## R25

An unknown is accepted into the roadmap file but never past a gate: the field stays empty and its gate fails. The
unknown is recorded as an open question with a named owner, a due date, and the items it blocks, so that someone can
chase it and the roadmap can say what each item is waiting on. The answer has to be due before the blocked work needs
it, and a gap that no open question covers is reported.

- Status: confirmed (owner, 2026-12-19)
- Pass condition, proposed: a question is due on or before a Now item's earliest or hard date, the first day of a Next
  item's quarter, or the goal's deadline when it blocks the roadmap. A gap with no open question draws a warning, not a
  second failure, because the gate that found the gap already blocks.
- Amendment, confirmed (owner, 2026-12-20, #157): an item's open questions count against that item's row; only
  a question that blocks the roadmap as a whole counts against Direction.
- Amendment, confirmed (owner, 2026-12-20, content check, option C; see R11): for 1.0 an open question that blocks
  the roadmap as a whole is asked and shown but needs no owner or due date to be ready; an item's open questions are
  unchanged. To be revisited after the release.
