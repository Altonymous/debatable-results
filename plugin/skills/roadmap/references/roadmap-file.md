# The roadmap file

One JSON object. The script's `template` command (`references/checking.md`) prints an empty one with no items, and
`assets/example-roadmap.json` is a full example. Until the first item is added, the check fails G08. Each item
carries the horizon the person chose, and none until they choose one. Leave a field empty (`""`, `null`, `[]`) when
the answer is not known; the check reports the gap.

## Top level

| Field | Holds |
|---|---|
| `title` | Name of the roadmap |
| `owner` | The person who answers for it |
| `review_date` | When it is next reviewed, `YYYY-MM-DD` |
| `goal` | `statement`, `metric`, `deadline` (`YYYY-MM-DD`) |
| `capacity` | `available` (number), `unit` (for example `person-weeks`), `buffer_pct` (percent held for unplanned work) |
| `items` | The list of items; empty until the first is added |
| `not_doing` | List of `{ "item", "reason" }` |
| `open_questions` | List of `{ "question", "owner", "due", "blocks" }`: `due` is `YYYY-MM-DD`; `blocks` is always a list, never text: the ids of the items waiting on the answer, such as `["A", "C"]`, or `["roadmap"]` when the whole roadmap waits |

A **metric**, for the goal and for each Now item, is `{ "name", "baseline", "target", "unit", "measured_by" }`.
`baseline` and `target` are numbers, not text: write `41`, not `"41%"`, and put `%` in `unit`.

A target given only relative to an unknown baseline, such as "10 points over today", is not a target yet. Leave
`baseline` and `target` as `null` and add an open question that names the change, for example "Confirm the target once
the baseline is known: 10 points over it", blocking `["roadmap"]` for the goal or `["A"]` for an item. The person
confirms the absolute number when the baseline arrives.

## An item

| Field | Holds | Needed for |
|---|---|---|
| `id` | Short unique label, such as `A` | all |
| `title` | A few words | all |
| `horizon` | `now`, `next` or `later`; empty (`""`) until the person chooses one | all |
| `problem` | Who has the problem and what it costs them | all |
| `moves_goal` | How solving it moves the goal metric | all |
| `solution` | The approach the team expects to take | next, now |
| `size` | `label` (S, M, L) or `low` and `high` numbers with `unit`; `sized_by` | next (rough), now (`low`, `high`, `unit`, `sized_by: "engineering"`) |
| `metric` | The item's own success metric | now |
| `evidence` | List of `{ "kind", "summary" }` | now |
| `confidence` | `low`, `medium` or `high` | now |
| `risks` | `value`, `usability`, `feasibility`, `viability`, each `{ "status", "note" }` with status `addressed` or `accepted` | now |
| `owner` | A named person or role | now |
| `timeline` | See below | differs by horizon |
| `depends_on` | List of item ids that must finish first | optional |

## Timeline

- Later: `{ "type": "none" }`
- Next: `{ "type": "quarter", "quarter": "2027-Q2" }`
- Now, estimated: `{ "type": "range", "earliest": "2027-02-08", "latest": "2027-03-08", "confidence_pct": 80 }`
- Now, fixed from outside: `{ "type": "hard_date", "date": "2027-03-01", "reason": "Contract renewal for the largest customer" }`

## Sizes and capacity use one unit

The check adds the `high` estimate of every Now item and compares the total with `capacity.available` less the buffer.
The units must be the same text: use the unit the person gives for capacity, and ask for sizes in it. The template
leaves the unit and the buffer empty until the person gives them.
