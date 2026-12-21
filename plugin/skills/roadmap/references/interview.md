# The interview

What each step of the interview is about, what it fills in the roadmap file, and when to accept what the person says.
Everything here is for the coach. The person never sees a field name, a gate number or a rule from this page: they
are asked about their customers, their product and their team, and the coach turns their reasoning into the file.
How to ask is in `SKILL.md` and wins over this page.

## The order

Each step feeds the next, so this is the usual path. It is not a fence: when the person raises an item, a request or
a question early, follow it if it serves their learning and come back (`SKILL.md`, "Following their thread").

1. **Direction, before any item** (`SKILL.md`, "Direction first"), in two phases. A part waiting on someone else's
   answer is an open question blocking `["roadmap"]`.

   **Intake: what leadership has given.** Asked plainly, in this order, one question per message, and recorded as
   given with where it comes from. No what-if, no test, no pressing: these are not the person's to decide. A part they
   do not have is coached into an ask they can make and defend ("When the person does not know", below).
   - **The owner**, who answers for the roadmap. Fills `owner`.
   - **The audience**, who reads it, which sets how much detail the roadmap needs. Fills `audience`.
   - **The timeframe:** the period the roadmap covers, which the goals' deadlines must reach. Fills `timeframe`.
   - **The vision:** what the product is, for whom, and why; the test each item will be held to. Fills `vision`.
   - **The company goals** it serves, inherited and recorded as given, with where they come from. Fills
     `company_goals` (`id`, `statement`, `source`). Never invent one.
   - **The hard constraints and capacity:** any fixed dates or budget, how much engineering time the team has and how
     much of it goes to unplanned work; known facts, not estimates. Fills `constraints` and `capacity`.

   **Coaching: the roadmap's goals.** These are the person's to decide, so every rule in `SKILL.md` applies in full.
   - **The goals.** A goal the opening message gave was noted, not tested (`SKILL.md`, rule 3); start from it now with
     one question that tests it, such as what they have seen that makes them want it, and never take it as it stands.
     With none noted, find out what they want to be different for their customers by the end of the period and how
     they would know it had happened, then narrow towards one number per goal. A roadmap may have several goals, and
     each names the company goal it serves. Fills each entry of `goals`: `id`, `statement`, `metric` (`name`,
     `baseline`, `target`, `unit`, `tracked_in`), `deadline` and `serves`.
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
- **An intake part** (owner, audience, timeframe, vision, company goals, hard constraints and capacity) is accepted as
  the person gives it, with where it comes from. It is not tested or pressed; what they do not have becomes an ask.

## When the person does not know

Leave the field empty. Record an open question in `open_questions` with who will find out (`owner`) and by what date
(`due`), each asked as its own question and each only as the person gave it, and which items wait on it (`blocks`, always a
list: item ids, or `["roadmap"]` for the whole), so someone can chase it. Then move on.

An intake part they do not have is different (`SKILL.md`, "Direction first"): the person leaves with an ask they can
make of their leaders and defend. One question per message, in this order, each by the rules in `SKILL.md`:

1. What on their roadmap cannot be decided without it.
2. Who above them decides it.
3. What exactly they will ask for, in their own words.
4. A pushback check: the coach puts the objection that leader might raise, built from what the person has said, and
   they defend the ask.
5. By when they need the answer.

The coach never writes the ask, as a draft, an example or a better wording of theirs. It is recorded as an open
question blocking `["roadmap"]`: their ask and its reason in their words (`question`), who it goes to (`owner`) and by
when (`due`). Then the next part.

## The gates page

`references/readiness-gates.md` explains each gate and lists a typical question beside it. Those questions are there
to explain the gate. Ask in the person's terms, by the rules in `SKILL.md`, even where they differ. Several of them
join two asks with "and"; ask those as two questions, in two messages.
