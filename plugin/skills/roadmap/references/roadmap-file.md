# The save file

One JSON object. The save file, `roadmap.save.json`, holds the roadmap and one more top-level key, `progress`, for the
person's understanding and the session (R39). The script's `template` command (`references/checking.md`) prints one with
no items, and `assets/example-roadmap.json` is a full roadmap without `progress`; the gates never read `progress`, so a
roadmap gets the same verdict with or without it. Until the first item is added, the check fails G08. Each item carries
the horizon the person chose; an item with none is an Idea, outside the rows and the score. Leave a field empty (`""`, `null`, `[]`) when the answer
is not known; the check reports the gap.

## Top level

| Field | Holds |
|---|---|
| `title` | Name of the roadmap |
| `page` | This roadmap's page, `{"link", "id"}`, always a Claude artifact, and the one source of its link (#183): the home page reads each document's link from here. Both "" until the first publish, then the artifact's `https://` link, as the artifact tool returns it, and its artifact id, used to republish. An empty `link` means no page yet. Absent until the first publish. Proposed, not confirmed: this shape; the script's `render` does not read it |
| `source` | What the roadmap was converted from, such as a file name or "pasted in the chat", in plain text; empty when it was built with the coach |
| `vision` | What the product is, for whom, and why, in the person's words |
| `company_goals` | List of `{ "id", "statement", "source" }`: the company goals it serves, as given, and where they come from |
| `goals` | List of roadmap goals, each `{ "id", "statement", "metric", "deadline", "serves" }`: `deadline` is `YYYY-MM-DD`; `serves` lists the ids of the company goals it serves |
| `timeframe` | `start` and `end`, `YYYY-MM-DD`: the period the roadmap covers |
| `owner` | The person who answers for it |
| `audience` | Who reads it, in the person's words |
| `review_date` | When it is next reviewed, `YYYY-MM-DD`; may stay empty when `review_cadence` is set |
| `review_cadence` | How it is reviewed, in the person's words, such as `monthly, shared with the team`; may stay empty when `review_date` is set |
| `capacity` | `available` (number), `unit` (for example `person-weeks`), `buffer_pct` (percent held for unplanned work) |
| `constraints` | List of text: other hard constraints, such as a fixed date or a budget; known facts, not estimates |
| `items` | The list of items; empty until the first is added |
| `not_doing` | List of `{ "item", "reason" }` |
| `open_questions` | List of `{ "question", "owner", "due", "blocks" }`: `due` is `YYYY-MM-DD`; `blocks` is always a list, never text: the ids of the items waiting on the answer, such as `["A", "C"]`, or `["roadmap"]` when the whole roadmap waits |

A **metric**, for each goal and for each Now item, is `{ "name", "baseline", "target", "unit", "tracked_in" }`.
`baseline` and `target` are numbers, not text: write `41`, not `"41%"`, and put `%` in `unit`.

A target given only relative to an unknown baseline, such as "10 points over today", is not a target yet. Leave
`baseline` and `target` as `null` and add an open question that names the change, for example "Confirm the target once
the baseline is known: 10 points over it", blocking `["roadmap"]` for a goal or `["A"]` for an item. The person
confirms the absolute number when the baseline arrives.

A file saved before several goals existed has one `goal` object instead of `goals`. The check reads it as a one-goal
list with the id `goal-1`, which every item serves; when you next save the file, write it as `goals`, and give the goal
the company goal it serves once the person has named it.

A file saved before several links existed has, on an item, one `goal` and one `moves_goal` instead of `goals`, and on
a roadmap goal one id in `serves` instead of a list. The check reads each as a single link; when you next save the
file, write the lists.

## An item

| Field | Holds | Needed for |
|---|---|---|
| `id` | Short unique label, such as `A` | all |
| `title` | A few words | all |
| `horizon` | `now`, `next` or `later`; empty (`""`) while it is an Idea, until the person directs it into a lane | lanes |
| `problem` | Who has the problem and what it costs them | all |
| `goals` | List of goal links, each `{ "goal", "moves_goal" }`: the id of a roadmap goal it serves (for Later, possibly a goal the roadmap does not have yet) and how solving it moves that goal. Every link needs both | all |
| `solution` | The approach the team expects to take, or two to choose between | next, now |
| `chunks` | List of the chunks of work behind the approach, at outcome level, in the person's words | now |
| `size` | `label` (S, M, L) or `low` and `high` numbers with `unit`; `sized_by` | next (rough), now (`low`, `high`, `unit`, `sized_by: "engineering"`); never later |
| `metric` | The item's own success measure | now |
| `evidence` | List of `{ "kind", "summary" }` | now |
| `early_signal` | What has been seen so far, or `nothing yet`; evidence also counts | next |
| `confidence` | `low`, `medium` or `high` | next, now |
| `risks` | `value`, `usability`, `feasibility`, `viability`, each `{ "status", "note" }` with status `addressed`, `accepted` or `planned`; a `planned` risk also has `date` (`YYYY-MM-DD`) and `fallback` | now |
| `owner` | A named person or role | now |
| `timeline` | See below | differs by horizon |
| `depends_on` | List of item ids that must finish first | optional |
| `trigger` | What would move it to Next, in the person's words | optional, later |

What a Next item must learn to reach Now is not a field: it is an open question that blocks the item.

## Timeline

- Later: `{ "type": "none" }`
- Next: `{ "type": "quarter", "quarter": "2027-Q2" }`
- Now, estimated: `{ "type": "range", "earliest": "2027-02-08", "latest": "2027-03-08", "confidence_pct": 80 }`
- Now, fixed from outside: `{ "type": "hard_date", "date": "2027-03-01", "reason": "Contract renewal for the largest customer" }`

## Sizes and capacity use one unit

The check adds the `high` estimate of every Now item and compares the total with `capacity.available` less the buffer.
The units must be the same text: use the unit the person gives for capacity, and ask for sizes in it. The template
leaves the unit and the buffer empty until the person gives them.

## The page

An HTML page of the roadmap is printed by the script (`render --html`), from `assets/roadmap-template.html`; nobody
fills it by hand. Every value on it comes from this file or from the script's own check: nothing is invented, and a
value not known yet shows as "—". The readiness figures are the script's rows, Direction, Now, Next and Later, and
Readiness, which is the average of the rows that have parts. Ideas are the items with no `horizon`. Every open question
that blocks an item is listed on its card, soonest due first, with its owner and due date. The draft mark shows until the
roadmap is ready, then is gone.

No gate name or number appears on the page. Each card carries its own percentage, the item's `passed` over `total`. A
field with nothing recorded says "none recorded" where its value would be. A chip names a part whose gate is in the
item's `failed` list (the script's `CHIPS`, in this order) only when no field on the card already shows that part empty,
so each gap is said once. Questions Answered is never a chip: the Now card's Open Questions box already lists what
blocks it. In the open questions list an item that blocks is a link to its card; the link's address is
made by the script, never taken from this file.

| Part on the card | Gate | Now | Next | Later |
|---|---|---|---|---|
| Goal line (a "Goal Link" chip when it fails) | G11 | yes | yes | yes |
| Problem | G10 | yes | yes | yes |
| Approach | G13 | yes | yes | |
| Chunks | G30 | yes | | |
| Size | G16 | yes | | |
| Size | G14 | | yes | |
| Quarter | G15 | | yes | |
| Success Metric | G17 | yes | | |
| Evidence | G18 | yes | | |
| Early Signal | G31 | | yes | |
| To Learn | G32 | | yes | |
| Risks | G19 | yes | | |
| Owner | G20 | yes | | |
| Dates | G21 | yes | | |
| No Date | G12 | | | yes |
| Order | G33 | yes | yes | |
| Questions Owned | G34 | yes | yes | yes |
| Answers in Time | G35 | yes | yes | |
| Questions Answered | G36 | yes | | |

## Progress

`progress` belongs to the person, not the roadmap: it carries over to their next roadmap (`template --from`). The
check exits 2 when it is malformed.

| Field | Holds |
|---|---|
| `save_version` | `2`; a version 1 file is read, and each principle added since starts at "not met yet" |
| `guide_given`, `stages_explained` | `true` once the opening guide was given, and once Shu, Ha and Ri were explained |
| `ideas` | Each principle's stage, keyed `outcome`, `goal`, `evidence`, `prioritising`, `sizing`, `horizons`, `direction`, `now`, `next`, `later`: one of `not met yet`, `not yet`, `Shu`, `Ha`, `Ri` |
| `focus` | The key of the principle in current focus, or `""` |
| `notes` | What is worth keeping that the roadmap has no field for, such as a second aim, in the person's words |
| `stopped_at` | Where the session stopped, in a sentence, so a resumed session starts there |
| `baseline`, `scores` | Written by the `score` command only (R41); never edit them by hand |
| `learner_id` | A random id for the person, written by the template; it names no one (R42) |
| `sending` | `not asked`, `yes` or `no`: whether the person agreed to send their score summaries (R44) |
| `summaries` | One score summary per scored session, written by the `score` command only (R42) |
