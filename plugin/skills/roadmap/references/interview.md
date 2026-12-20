# The interview

What each step of the interview is about, what it fills in the roadmap file, and when to accept what the person says.
Everything here is for the coach. The person never sees a field name, a gate number or a rule from this page: they
are asked about their customers, their product and their team, and the coach turns their reasoning into the file.
How to ask is in `SKILL.md` and wins over this page.

## The order

Each step feeds the next, so this is the usual path. It is not a fence: when the person raises an item, a request or
a question early, follow it if it serves their learning and come back (`SKILL.md`, "Following their thread").

1. **The goal.** When the opening message already gives a goal, open with one question that starts from it and tests it,
   such as what they have seen that makes them want it; never take it as it stands. When they bring none, open with one
   question: what the person already knows about the people who use their product. What they have seen, measured and
   decided comes out over the next questions, one at a time. From there, find out what they want to be different for
   those customers by the end of the period and how they would know it had happened, then narrow towards one number.
   Fills `goal.statement`, `goal.metric` (`name`, `baseline`, `target`, `unit`, `measured_by`) and `goal.deadline`.
   Items cannot be ordered without the goal, but a goal waiting on someone else's number does not hold the session:
   record the open question and go on to the candidates.
2. **The candidates.** What they are considering doing, as short titles. Do not judge them yet. Fills each item's `id`
   and `title`, with `horizon` left empty until step 4.
3. **Each candidate, most important first.** Who is stuck today and what it costs them, how fixing that would show up
   in the goal's number, what they have seen that says the problem is real, how sure they are, and how they expect to
   solve it. Fills `problem`, `moves_goal`, `evidence`, `confidence` and `solution`.
4. **How soon.** For every item, ask when they want it worked on, then ask only for what that horizon needs, as set
   out in `references/readiness-gates.md`. Fills `horizon`, and for that horizon `size`, `timeline`, `metric`, `risks`,
   `owner` and `depends_on`.
5. **Sizing, for items wanted soonest.** The estimate comes from engineering; see `SKILL.md`. First the chunks of
   work behind the approach, named at outcome level, then a range for them, and nothing deeper ("Sizing stops at the
   roadmap" in `SKILL.md`). Fills `size` with `sized_by: "engineering"`, or leaves it empty with an open question.

Then, in any order: how much engineering time the team has in the same unit as the sizes and how much of it goes to
unplanned work (`capacity`), what they decided not to do and why (`not_doing`), who answers for the roadmap (`owner`),
and how they will keep looking at it: a date (`review_date`), or a practice in their words, such as "monthly, shared
with the team" (`review_cadence`). Record what they actually do; do not press a practice into one date.

## When to accept an answer

Each rule says what the answer must hold. When it falls short, the next question is a narrower one aimed at the part
that is missing; the rule itself is never said to the person.

- **A goal** is accepted when it names one number that someone reads from a named place, with today's value, a
  different target value the person chose, and a date. A direction without a number is not yet a goal.
- **Evidence** is accepted when it says who said or did what, how many of them, and in what circumstances. An opinion,
  however widely held, is not yet evidence.
- **A problem** is accepted when it names who is stuck and what it costs them, without naming the solution. If it
  names its own solution, find out whether any other solution would count as success; if none would, it is still an
  output.
- **A timeline** for work with an estimate range is accepted as an earliest and latest date with how sure they are, or
  as a single date only when something outside the team fixes it and the reason is written down.
- **A size** is accepted only from engineering, in the same unit as capacity.
- **A risk** is accepted as addressed when there is evidence, or accepted when the team knowingly chose to go ahead,
  each with a note saying how. Feasibility is addressed only by an engineering review.

## When the person does not know

Leave the field empty. Record an open question in `open_questions` with who will find out (`owner`) and by what date
(`due`), each asked as its own question and each only as the person gave it, and which items wait on it (`blocks`, always a
list: item ids, or `["roadmap"]` for the whole), so someone can chase it. Then move on.

## The gates page

`references/readiness-gates.md` explains each gate and lists a typical question beside it. Those questions are there
to explain the gate. Ask in the person's terms, by the rules in `SKILL.md`, even where they differ. Several of them
join two asks with "and"; ask those as two questions, in two messages.
