# How readiness is judged

A roadmap is ready when a sceptical engineering team could plan around it without being misled. The roadmap coach
does not decide that by feel. A script reads your save file and checks each part, and its verdict is the only one the
coach will give you. This page explains what the script looks for, in plain words, so you can see why each part is
asked for.

Readiness is reported in four rows and a Readiness figure:

| Row | The question it answers |
|---|---|
| Direction | Does the roadmap know what it is for, before any item is on it? |
| Now | Is this work ready to commit to? |
| Next | Is this work worth shaping? |
| Later | Is this worth remembering? |
| Readiness | How ready is the roadmap as a whole? |

Ready is not the same as done. A risk with a plan to handle it counts as handled; an open question with an owner and
a due date counts as a known gap, not a hidden one. What the check rewards is honesty about what you know.

## Direction

Direction is what the roadmap needs before any item goes on it. Without it, every item can claim to matter and none
can be held to account. It comes in two parts, and the coach asks for them in this order.

First, what your leaders have given you. These are not yours to decide, so the coach records each as you give it:

- **The owner.** Who answers for the roadmap.
- **The audience.** Who will read it. The audience sets how much detail the roadmap needs.
- **The timeframe.** The period the roadmap covers, with a start and a later end. The goals' deadlines fall inside it,
  and the latest one reaches its end, so nothing in the period is working towards no goal.
- **The vision.** What the product is, who it is for, and why it exists. This is the test every item is held to.
- **The company goals it serves.** These are inherited, not invented: you record them as they were given to you, with
  where they come from. If nobody has given you one, that is the roadmap's first open question. The coach will never
  make one up for you.
- **The hard constraints and capacity.** What is fixed: fixed dates and budget, how much engineering time the team
  has, in a unit, and how much of it is held back for unplanned work. These are known facts, not estimates.

Then what is yours to decide:

- **One or more roadmap goals.** Each one has a measure, today's value of it, a different target, where the number is
  tracked, and a deadline. Each names the company goal or goals it serves. A goal without a number cannot tell you
  whether the roadmap worked.

The roadmap goals come last because each answers to what sits above it. A vision sits above the strategy, the strategy
above the roadmap, and the roadmap above the backlog of work. So a roadmap goal is held to the vision and the company
goals, and everything below it on the roadmap is held to the roadmap goals.

Some gaps show up on items but belong to the direction, so they count here. A Later item that names a goal the roadmap
does not have yet means the roadmap may be missing a goal. A Next item planned for a quarter that ends after its goal's
deadline means either the goal or the timeframe is incomplete.

Not here: items, sizes, dependencies, risks, or an item's own open questions. Those belong to the item's row.

The coach also asks what you decided not to do and why, how you will keep looking at the roadmap (a date, or a
practice such as "monthly, shared with the team"), and the open questions that hold up the roadmap as a whole. They
show on the page, but they count in no row and do not stop it being ready: they help people talk about the roadmap
rather than start or finish it. This holds for the first release and will be looked at again after it.

## Now: ready to commit

Work in Now is work the team is about to start. People will plan around it, so it needs the most.

- **The problem.** Who has it and what it costs them, in at least six words. A problem that starts "Build" or "Add"
  is usually a solution in disguise, and the check warns about it.
- **The goal it moves.** It names one or more of the roadmap's recorded goals and says, for each, how solving the
  problem moves it. A goal that is not written in your roadmap does not count.
- **The approach.** A solution hypothesis, and the chunks of work behind it at the level of outcomes: what has to be
  true, not how. No task list.
- **Its own success measure.** A measure with today's value, a different target, and where it is tracked. It is the
  early signal that the work is moving the goal.
- **Evidence and confidence.** At least one piece of evidence that the problem is real, and how sure you are: low,
  medium or high. Committing with low confidence earns a warning: a smaller test first is often wiser.
- **The four risks.** Each says how it is handled. The four are value (will customers want it?), usability (can they
  work out how to use it?), feasibility (can it be built with the time and technology there is?) and viability (does
  it work for the business: cost, legal, security, sales, support?). A risk is handled when there is evidence, when
  the team knowingly chose to go ahead, or when there is a plan with a date and a fallback. Feasibility cannot simply
  be accepted; it needs at least a plan.
- **A size from the people building it.** A low and a high estimate in a unit, from engineering. Your own guess, or
  the coach's, does not count, because nobody will be held to it.
- **A timeline as a range.** Optimistic and pessimistic dates with a confidence between 50 and 99 percent, or a fixed
  date with the reason it is fixed, such as a contract or an event.
- **One named owner.**
- **It waits only on Now.** Everything it depends on is on the roadmap, nothing loops back to it, and nothing it needs
  sits in Next or Later.
- **No question left open.** Work about to start should not wait on an answer: an open question that blocks a Now
  item keeps it short of 100% until the question is answered or the item moves to Next, where finding out belongs.
  While it is open it still needs an owner and a due date before the work needs the answer. It counts against this
  item, not against the direction.

Now as a whole must also fit: the high estimates of all Now items add up to no more than the team's time minus what is
held back for unplanned work. Holding back less than a fifth earns a warning, since less rarely survives a quarter.

Not here: requirements detail, a task breakdown, hours, or design. Those belong to the work itself.

## Next: worth shaping

Work in Next is likely, but not yet understood well enough to commit to. It needs enough to be shaped, and an honest
list of what it still has to learn.

- **The problem**, as for Now.
- **The goal it moves**, a recorded one. If the goal ends before the item can ship, the goal or the timeframe needs
  another look.
- **An approach idea.** A hypothesis, or two to choose between. No chunks yet.
- **An early signal and a confidence.** "Nothing yet" is allowed, and then finding one is the first thing to learn.
- **A rough size.** Small, medium or large, or a wide range.
- **A target quarter.**
- **What it must learn to reach Now.** The biggest unknown or risk, who finds out, and by when, due before the quarter
  starts. These are its open questions, and they count against Next.
- **It waits only on Now or Next.**

Not here: an engineering estimate, its own success measure, a full risk review, an owner, or dates.

## Later: worth remembering

Work in Later is a problem worth keeping in view. It needs very little, on purpose.

- **A problem, not a feature.** Who has it and what it costs them.
- **The goal it would move.** A recorded goal, or one the roadmap does not have yet, which then becomes a Direction
  question. No goal at all is a wish.
- **No date, no quarter, no size.** Work this far out is not understood well enough to size, and a date on unsized
  work is a guess that will be read as a promise.
- **Its open questions are owned.** Each has a named owner and a due date, so someone can chase it.
- **Optionally, its trigger:** what would have to happen for it to move to Next.

Not here: an approach, evidence, sizes, owners or risks.

## Why the lanes ask for different things

Precision should match knowledge. Work that is sized and understood can carry a date range with a confidence. Work a
quarter or two out can carry a quarter. Work beyond that carries only its place in the order. Asking Later for a date
would not make it more certain; it would only make the roadmap look more certain than it is.

The script also says what each item is ready for, wherever it sits. An item in Now that lacks the builders' estimate
but meets everything Next asks is "ready for: next". You then choose: close the gap, or move it. Moving an item down is
not a failure. Publishing it under Now without the evidence is.

## Ideas

Anything you raise that is not placed in a lane is an Idea. It is kept in your words, below Later, with no bar. It
meets no check and counts in no row and not in Readiness. It moves into a lane only when you say so: the coach never
moves an item for you. It asks the question that tests your choice, and the choice stays yours.

## Readiness overall

Each row's figure counts only its own row's parts. Readiness is the plain average of the rows that have parts. Direction
always counts; a lane with nothing in it is left out. So a full, polished Now lane cannot lift a roadmap whose
direction is weak: the Direction row pulls Readiness down until it is fixed.

Readiness shows no figure until at least one item is in a lane, because a roadmap with no work on it is not yet a
roadmap. A row with nothing in it shows a dash, and a row at 100 percent shows a check mark.

## Sources

The Now, Next and Later lanes are Janna Bastow's Now-Next-Later roadmap
([Why I invented the Now-Next-Later roadmap](https://www.prodpad.com/blog/invented-now-next-later-roadmap/)).
Roadmap goals with measures, and items held to the goal they serve, follow Roman Pichler's GO product roadmap
([The GO product roadmap](https://www.romanpichler.com/blog/goal-oriented-agile-product-roadmap/)) and *Product
Roadmaps Relaunched* by C. Todd Lombardo, Bruce McCarthy, Evan Ryan and Michael Connors (O'Reilly, 2017). The four
risks are Marty Cagan's ([The four big risks](https://www.svpg.com/four-big-risks/)). How the lanes are checked is
this plugin's own reading of those ideas, not theirs.
