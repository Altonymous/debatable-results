# The interview

What each step of the interview is about, what it fills in the roadmap file, and when to accept what the person says.
Everything here is for the coach. The person never sees a field name, a gate number or a rule from this page: they
are asked about their customers, their product and their team, and the coach turns their reasoning into the file.
How to ask is in `SKILL.md` and wins over this page.

## The order

Each step feeds the next, so this is the usual path. It is not a fence: when the person raises an item, a request or
a question early, follow it if it serves their learning and come back (`SKILL.md`, "Following their thread").

1. **Direction, before any item** (`SKILL.md`, "Direction first"). Each part is asked by the rules in `SKILL.md`,
   one question at a time, and a part waiting on someone else's answer is an open question blocking `["roadmap"]`.
   - **The goals.** When the opening message already gives a goal, open with one question that starts from it and
     tests it, such as what they have seen that makes them want it; never take it as it stands. When they bring none,
     open with one question: what the person already knows about the people who use their product. What they have
     seen, measured and decided comes out over the next questions, one at a time. From there, find out what they want
     to be different for those customers by the end of the period and how they would know it had happened, then
     narrow towards one number per goal. A roadmap may have several goals. Fills each entry of `goals`: `id`,
     `statement`, `metric` (`name`, `baseline`, `target`, `unit`, `tracked_in`), `deadline` and `serves`.
   - **The vision:** what the product is, for whom, and why; the test each item will be held to. Fills `vision`.
   - **The company goals** it serves, inherited and recorded as given, with where they come from. Fills
     `company_goals` (`id`, `statement`, `source`). None given is the first open question; never invent one.
   - **The timeframe:** the period the roadmap covers, which the goals' deadlines must reach. Fills `timeframe`.
   - **The owner and the audience**, which sets how much detail the roadmap needs. Fills `owner` and `audience`.
   - **The hard constraints:** how much engineering time the team has and how much of it goes to unplanned work, and
     any fixed dates or budget; known facts, not estimates. Fills `capacity` and `constraints`.
2. **The candidates.** What they are considering doing, as short titles, in their words. Do not judge them yet. Each
   is an Idea until they place it: fills each item's `id` and `title`, with `horizon` left empty until step 4. Anything
   they raise at another point in the session is captured the same way (`SKILL.md`, "Where an item goes").
3. **Each candidate, most important first.** Who is stuck today and what it costs them, which recorded goal it moves
   and how that would show up in the goal's number, what they have seen that says the problem is real, how sure they
   are, and how they expect to solve it. Fills `problem`, `goals` (each link's `goal` and `moves_goal`), `evidence` or `early_signal`,
   `confidence` and `solution`.
4. **How soon.** For every item, ask when they expect their team to work on it, in those plain terms, never by a
   lane's name, and map their answer to the lane. The lane is their choice: ask the question that tests it, and when
   they keep it, record it; never move an item yourself (`SKILL.md`, "Where an item goes"). Then ask only for what that
   horizon needs, as set out in `references/readiness-gates.md`. Fills `horizon`, and for that horizon `size`, `timeline`, `metric`, `risks`,
   `owner`, `depends_on`, `chunks` (Now), the open question it must learn from (Next), and `trigger` (Later, optional).
5. **Sizing, for items wanted soonest.** The estimate comes from engineering; see `SKILL.md`. First the chunks of
   work behind the approach, named at outcome level, then a range for them, and nothing deeper ("Sizing stops at the
   roadmap" in `SKILL.md`). Fills `chunks`, and `size` with `sized_by: "engineering"`, or leaves it empty with an open
   question.

Then, in any order: what they decided not to do and why (`not_doing`), and how they will keep looking at the roadmap:
a date (`review_date`), or a practice in their words, such as "monthly, shared with the team" (`review_cadence`).
Record what they actually do; do not press a practice into one date. Neither is required: no gate counts them, and
a missing one is not a gap to close (R11, amendment confirmed, option C).

## When to accept an answer

Each rule says what the answer must hold. When it falls short, the first question is an open one that lets the person
find what is missing, such as what they would need to know before their team starts building it; only when they cannot
see it does the next question narrow towards that part. The rule itself, and the name of what is missing, are never
said to the person, whatever their stage.

- **A goal** is accepted when it names one number, tracked in a named place, with today's value, a
  different target value the person chose, and a date. A direction without a number is not yet a goal.
- **Evidence** is accepted when it says who said or did what, how many of them, and in what circumstances. An opinion,
  however widely held, is not yet evidence.
- **A problem** is accepted when it names who is stuck and what it costs them, without naming the solution. If it
  names its own solution, find out whether any other solution would count as success; if none would, it is still an
  output.
- **A timeline** for work with an estimate range is accepted as an earliest and latest date with how sure they are, or
  as a single date only when something outside the team fixes it and the reason is written down.
- **A size** is accepted only from engineering, in the same unit as capacity.
- **A risk** is accepted as addressed when there is evidence, accepted when the team knowingly chose to go ahead, or
  planned when there is a plan with a date and a fallback, each with a note saying how. Ignoring a risk is none of
  these. Feasibility is addressed by an engineering review or planned, never merely accepted.
- **A goal link** is accepted when it names one goal the roadmap has recorded. "It serves another goal" is not yet a
  link; see `SKILL.md`, "Direction first".
- **A company goal** is accepted when the person gives it as written somewhere else, with where. One they make up on
  the spot is not inherited.

## When the person does not know

Leave the field empty. Record an open question in `open_questions` with who will find out (`owner`) and by what date
(`due`), each asked as its own question and each only as the person gave it, and which items wait on it (`blocks`, always a
list: item ids, or `["roadmap"]` for the whole), so someone can chase it. Then move on.

## The gates page

`references/readiness-gates.md` explains each gate and lists a typical question beside it. Those questions are there
to explain the gate. Ask in the person's terms, by the rules in `SKILL.md`, even where they differ. Several of them
join two asks with "and"; ask those as two questions, in two messages.
