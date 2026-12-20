# Readiness gates

Every gate the check applies, with what closes it. The script `scripts/roadmap_check.py` is the authority; this page
explains it and is the fallback when code cannot be run. Gate numbers match the script's output.

## Roadmap gates

These apply once, to the whole roadmap.

| Gate | Passes when | Typical question to ask |
|---|---|---|
| G01 | The goal has a statement, a metric with a name, a baseline number, a different target number and how it is measured, and a deadline | "What is that number today, and where do you read it?" |
| G02 | The roadmap has an owner and a review date or a review cadence in the person's words | "Who answers for this roadmap, and how will you keep looking at it?" |
| G03 | At least one thing is listed as not being done, each with a reason | "What did you decide not to do this period, and why?" |
| G04 | The upper size estimates of all Now items add up to no more than capacity minus the buffer, in the same unit | "How many person-weeks does the team have, and how much goes to unplanned work?" |
| G05 | Every dependency is on the roadmap, none loop, and no item depends on one in a later horizon | "Can this start before that one is done?" |
| G06 | Every open question has a named owner, a due date, and the items it blocks (or `roadmap` for the whole) | "Who will find that out, by when, and what is waiting on it?" |
| G07 | Every open question is due on or before the date its blocked item needs the answer: a Now item's earliest or hard date, the first day of a Next item's quarter, or the goal's deadline for `roadmap`. Later items set no date | "Will that answer arrive before the work needs it?" |
| G08 | The roadmap has at least one item. A file with no items yet is a roadmap that is not ready, not a broken file | "What is the first problem worth putting on it?" |

## Item gates

An item is checked against the bar for the horizon it is filed under. An item the person has not placed yet has no
horizon: it fails G09 and is held to the Later bar without G12, since nobody has said it carries no date.

| Gate | Later | Next | Now | Passes when |
|---|---|---|---|---|
| G09 | | | | It has the horizon the person chose. Applies only to an item with none |
| G10 | yes | yes | yes | The problem says who has it and what it costs them (at least six words) |
| G11 | yes | yes | yes | It says how solving the problem moves the goal metric |
| G12 | yes | | | It carries no date and no quarter |
| G13 | | yes | yes | It has a solution hypothesis |
| G14 | | yes | | It has a rough size: a label such as S, M or L, or a low and high estimate |
| G15 | | yes | | It targets a quarter, written like 2027-Q2 |
| G16 | | | yes | It has a low and high estimate with a unit, and the estimate came from engineering |
| G17 | | | yes | It has its own success metric: name, baseline number, different target number, how it is measured |
| G18 | | | yes | It has at least one piece of evidence and a stated confidence (low, medium or high) |
| G19 | | | yes | All four risks have a status and a note: value, usability, feasibility, viability |
| G20 | | | yes | It has a named owner |
| G21 | | | yes | Its timeline is a range (earliest, latest, confidence of 50 to 99 percent) or a hard date with the reason it is fixed |

### The four risks (G19)

- **Value:** will customers want it? Closed by evidence of demand, not by opinion.
- **Usability:** can they work out how to use it? Closed by watching people try a prototype.
- **Feasibility:** can engineering build it with the time and technology available? Closed only by an engineering
  review. This is the one risk that cannot be marked "accepted".
- **Viability:** does it work for the business: cost, legal, security, sales, support?

Each risk is `addressed` (there is evidence) or `accepted` (known, and the team chose to go ahead), with a note saying
how. A risk nobody has looked at is neither.

### Why the timeline differs by horizon (G12, G15, G21)

Precision should match knowledge. Work that is sized and understood can carry a date range with a confidence level.
Work one or two quarters out can carry a quarter. Work beyond that carries only its place in the order. A single date
on unsized work is a guess that will be read as a promise. A hard date is allowed when something outside the team
fixes it (a contract, a regulation, an event), and then the reason is written down.

## Ready for

The check also says what each item is ready for, whatever horizon it was filed under. An item filed under Now that
fails G16 but clears the Next bar is "ready for: next". The person then chooses: close the gap, or move the item.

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
