# The save file

One JSON object. The save file, `roadmap.save.json`, holds the roadmap and one more top-level key, `progress`, for the
person's understanding and the session (R39). The script's `template` command (`references/checking.md`) prints one with
no items, and `assets/example-roadmap.json` is a full roadmap without `progress`; the gates never read `progress`, so a
roadmap gets the same verdict with or without it. Until the first item is added, the check fails G08. Each item carries
the horizon the person chose, and none until they choose one. Leave a field empty (`""`, `null`, `[]`) when the answer
is not known; the check reports the gap.

## Top level

| Field | Holds |
|---|---|
| `title` | Name of the roadmap |
| `owner` | The person who answers for it |
| `review_date` | When it is next reviewed, `YYYY-MM-DD`; may stay empty when `review_cadence` is set |
| `review_cadence` | How it is reviewed, in the person's words, such as `monthly, shared with the team`; may stay empty when `review_date` is set |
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

## Progress

`progress` belongs to the person, not the roadmap: it carries over to their next roadmap (`template --from`). The
check exits 2 when it is malformed.

| Field | Holds |
|---|---|
| `save_version` | `1` |
| `guide_given`, `stages_explained` | `true` once the opening guide was given, and once Shu, Ha and Ri were explained |
| `ideas` | Each idea's stage, keyed `outcome`, `goal`, `evidence`, `prioritising`, `sizing`, `horizons`: one of `not met yet`, `not yet`, `Shu`, `Ha`, `Ri` |
| `focus` | The key of the idea in current focus, or `""` |
| `notes` | What is worth keeping that the roadmap has no field for, such as a second aim, in the person's words |
| `stopped_at` | Where the session stopped, in a sentence, so a resumed session starts there |
| `baseline`, `scores` | Written by the `score` command only (R41); never edit them by hand |
| `learner_id` | A random id for the person, written by the template; it names no one (R42) |
| `sending` | `not asked`, `yes` or `no`: whether the person agreed to send their score summaries (R44) |
| `summaries` | One score summary per scored session, written by the `score` command only (R42) |
