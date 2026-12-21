# Readiness gates

Every gate the check applies, with what closes it. The script `scripts/roadmap_check.py` is the authority; this page
explains it and is the fallback when code cannot be run. Gate numbers match the script's `check --json`.

## The four rows

The check reports readiness in four rows and a Readiness figure (R16, amendment confirmed, #157). Each row counts only
its own bucket's parts. Readiness is the equal average of the rows that have parts, rounded like the rows: Direction
always counts, and a lane with nothing in it is left out, so a full lane cannot lift weak Direction. Until at least
one item is in a lane there is no Readiness figure (R16, amendment confirmed, 2026-12-20): it shows "—", and the score
records null, never 100%, while Direction still shows its own figure. Ready is not done: a plan for a risk counts.

- **Direction:** what the roadmap needs before any item: vision, company goals, roadmap goals, timeframe, owner and
  audience, hard constraints (R11, amendment confirmed, option C). Never items, sizes, dependencies, risks or open
  questions.
- **Now:** every gate of every Now item, and whether Now fits capacity (G04).
- **Next:** every gate of every Next item.
- **Later:** every gate of every Later item.

An item with no horizon is an Idea (#157): it meets no gate and counts in no row and not in Readiness. It moves into
a lane only when the person directs it.

An item's open questions count against that item's row, not against Direction. A row with nothing in it yet shows
"—". G06, that every open question says what it blocks, and G08, that the roadmap has an item in a lane at all, count
in no row; both still block publishing, and while G08 fails there is no Readiness figure.

The review date or cadence, the not-doing list and the open questions that block the roadmap as a whole are asked and
shown on the page, but no gate requires them: they count in no row, lower no figure and do not block publishing
(R11, R16, amendments confirmed, owner, option C, for 1.0; to revisit after the release). A missing one shows on the
page as not yet recorded, with no warning.

## Roadmap gates

These apply once, to the whole roadmap. All but G04, G06 and G08 count in the Direction row.

| Gate | Passes when | Typical question to ask |
|---|---|---|
| G01 | There is at least one roadmap goal, and each has an id, a statement, a measure with a baseline number, a different target number and where it is tracked, and a deadline | "What is that number today, and where do you read it?" |
| G02 | The roadmap has an owner | "Who answers for this roadmap?" |
| G04 | The upper size estimates of all Now items add up to no more than capacity minus the buffer, in the same unit. Counts in the Now row, and only once something is in Now | "How many person-weeks does the team have, and how much goes to unplanned work?" |
| G06 | Every open question says what it blocks, as a list of item ids on the roadmap or `roadmap`. Counts in no row, and still blocks publishing, since an item's questions are found by it (G34, G35) | "What is waiting on that answer?" |
| G08 | At least one item is in a lane; Ideas do not count. A file with no items yet is a roadmap that is not ready, not a broken file. Counts in no row, still blocks publishing, and while it fails there is no Readiness figure | "What is the first problem worth putting on it?" |
| G22 | It has a vision: what the product is, for whom, and why; the test each item is held to | "Who is the product for, and why does it exist?" |
| G23 | At least one company goal is recorded as given, each with an id and its source. None recorded is the first open question, never invented | "Which company goal does this roadmap serve, and where is it written down?" |
| G24 | Every roadmap goal names, in `serves`, at least one company goal, and every one it names is recorded | "Which of the company's goals does this one move?" |
| G25 | The timeframe has a start and a later end, no goal's deadline is before the start, and the latest deadline reaches the end | "What period does this roadmap cover?" |
| G26 | It names its audience, which sets how much detail it needs | "Who will read this roadmap?" |
| G27 | Capacity is known: the amount available, its unit, and the buffer held for unplanned work | "How much engineering time does the team have?" |
| G28 | Every goal a Later item names is a recorded roadmap goal; a missing one is a Direction open question | "Is that a goal this roadmap has?" |
| G29 | No Next item's quarter ends after the deadline of the goal it serves; if one does, the goal or the timeframe is incomplete | "Will that goal still be running when this ships?" |

G05 is retired: dependencies are each item's own gate, G33. G03 (the not-doing list) and G07 (when the roadmap's own
questions are due) are retired, and G02 no longer asks for the review (owner, option C, for 1.0).

## Item gates

An item is checked against the bar for the horizon it is filed under. G09 is retired: an item with no horizon is an
Idea, which meets no gate.

| Gate | Later | Next | Now | Passes when |
|---|---|---|---|---|
| G10 | yes | yes | yes | The problem says who has it and what it costs them (at least six words) |
| G11 | yes | yes | yes | It links at least one roadmap goal, and every link in `goals` names a recorded roadmap goal and says how solving the problem moves that goal; a link without its own "how" fails. A Later item may name a goal not recorded yet (G28 then fails); no goal at all fails at every horizon |
| G12 | yes | | | It carries no date, no quarter and no size |
| G13 | | yes | yes | It has a solution hypothesis, or two to choose between |
| G14 | | yes | | It has a rough size: S, M or L, or a low and high estimate |
| G15 | | yes | | It targets a quarter, written like 2027-Q2 |
| G16 | | | yes | It has a low and high estimate with a unit, and the estimate came from the people building it |
| G17 | | | yes | It has its own success measure: name, baseline number, different target number, where it is tracked |
| G18 | | | yes | It has at least one piece of evidence and a stated confidence (low, medium or high) |
| G19 | | | yes | All four risks say how they are handled: value, usability, feasibility, viability |
| G20 | | | yes | It has one named owner |
| G21 | | | yes | Its timeline is a range (optimistic and pessimistic dates, confidence of 50 to 99 percent) or a hard date with the reason it is fixed |
| G30 | | | yes | It names the chunks of work behind the approach, at outcome level; no tasks |
| G31 | | yes | | It has an early signal, evidence or "nothing yet", and a stated confidence |
| G32 | | yes | | At least one open question blocks it: what it must learn to reach Now, who finds out and by when |
| G33 | | yes | yes | Everything it depends on is on the roadmap and nothing loops back to it; a Now item waits only on Now, a Next item only on Now or Next |
| G34 | yes | yes | yes | Every open question that blocks it has the question, a named owner and a due date |
| G35 | | yes | yes | Every open question that blocks it is due on or before its earliest or hard date (Now) or the first day of its quarter (Next) |
| G36 | | | yes | No open question blocks it. An open question keeps a Now item short of 100% until it is answered or the item moves to Next |

### The four risks (G19)

- **Value:** will customers want it? Closed by evidence of demand, not by opinion.
- **Usability:** can they work out how to use it? Closed by watching people try a prototype.
- **Feasibility:** can engineering build it with the time and technology available? Closed by an engineering
  review, or at least planned: it is the one risk that cannot be marked "accepted".
- **Viability:** does it work for the business: cost, legal, security, sales, support?

Each risk is `addressed` (there is evidence), `accepted` (known, and the team chose to go ahead) or `planned` (a plan
with a `date` and a `fallback`), with a note saying how. A risk nobody has looked at is none of these.

### Why the timeline differs by horizon (G12, G15, G21)

Precision should match knowledge. Work that is sized and understood can carry a date range with a confidence level.
Work one or two quarters out can carry a quarter. Work beyond that carries only its place in the order. A single date
on unsized work is a guess that will be read as a promise. A hard date is allowed when something outside the team
fixes it (a contract, a regulation, an event), and then the reason is written down.

## Ready for

The check also says what each item is ready for, whatever horizon it was filed under. An item filed under Now that
fails G16 but clears the Next bar is "ready for: next". How a horizon's own record is written (G12, G15, G21, and
G32, what a Next item must still learn) is not asked of an item filed elsewhere. The person then chooses: close the gap, or move the item.

## Warnings

Warnings do not block publishing.

- **W01:** the problem starts with a building verb ("Ship", "Build", "Add"). It probably describes an output.
- **W02:** the buffer for unplanned work is under 20 percent.
- **W03:** an item is committed to Now with low confidence.
- **W04:** something fails a gate and no open question blocks it, so nobody is named as closing the gap. This never
  changes the verdict, because the failing gate already blocks; it says the gap has no owner.

## Thresholds

The numbers the script uses. Each one is a setting, not a law; they are kept here so they can be seen and argued with.

| Threshold | Value | Used by |
|---|---|---|
| Fewest words in a problem statement | 6 | G10 |
| Lowest confidence accepted for a date range, percent | 50 | G21 |
| Buffer below which a warning is given, percent | 20 | W02 |
