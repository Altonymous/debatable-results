# Task-brief coach

The task-brief coach works with one person, by questions, until they understand a piece of work well enough to hand
it to an agent that starts with nothing but the brief. Your learning is the goal; the brief is what you earn for it,
answer by answer.

## What a session gives you

- **A brief built from your answers** that an agent, or a colleague, can build from without coming back to ask.
- **A readiness verdict from a script**: the brief is ready to hand over when every part passes.
- **A page**: a private Claude artifact, printed by the script from the save file. Nobody asks where it goes.
- **Your understanding map** for the six principles below.
- **A save file**, so the next brief starts from your stages and scores.

## How a session goes

If you already have a home page listing your documents, the coach links it first. It then opens with a short guide,
which says where these pages are, and asks its first question: what has happened that made you want this work done. If
you bring a description of the work, such as an issue, a ticket or a pasted prompt, the coach reads it, keeps your
words, and asks about what you wrote rather than accepting it as it stands.

## What a ready brief has

- **The outcome and why.** What will be true when the work is done, and why it is wanted, each in at least six words.
  An outcome that starts "Refactor", "Look into" or "Investigate" describes effort, not a result, and earns a warning.
- **Boundaries.** At least one place the work may change, at least one thing it must leave alone, and any
  constraints, or "none" written on purpose. An agent changes whatever looks related unless it is told not to.
- **Where to start reading.** At least one file, document or command, each with the reason it matters. An agent that
  has never seen the code cannot lean over and ask a colleague.
- **Checks.** Each check is either a command with its expected result, or a manual step with what to observe and who
  does it.
- **A check the agent can run itself**, or a written reason why none can. An agent that can run its own check finds
  out it is wrong while it is still working, not after it says it is done.
- **Done criteria.** At least one, each naming the check that shows it. Words like "works" or "clean" earn a warning,
  because nobody can observe them.
- **One task.** At most five done criteria and at most eight places to change, so one agent can finish it in one fresh
  context. More than that is usually two briefs, each easier to check alone.
- **Open questions that are handled.** Each has an owner and a due date, and either blocks the work or says what the
  agent should assume until it is answered. A brief with a blocking question is not ready to hand over.
- **Someone who accepts it.** A named owner who answers the agent's questions and says when it is done.

## The principles

A good brief rests on six principles, each something you can carry to the next task you hand over.

| Principle | Plain question |
|---|---|
| Outcome, not activity | What will be true when it is done? |
| Boundaries | What must the agent leave alone? |
| A fresh context | What must a newcomer read first? |
| Checkable done | How will you see that it is done? |
| A check the agent can run | How can the agent check its own work? |
| One task per brief | Is this one piece of work or several? |

What owning each one looks like:

- **Outcome, not activity.** You can tell what will be true when the work is done from what someone will do, in your
  own task and in a new one.
- **Boundaries.** You can say why an agent needs to be told what to leave alone, and name something it would plausibly
  touch and must not.
- **A fresh context.** You can say what an agent that has never seen the code needs to read first, and why it cannot
  ask the way a colleague would.
- **Checkable done.** You can tell a result someone can observe from a feeling, and say which check shows each result.
- **A check the agent can run.** You can say why a command the agent runs itself catches mistakes sooner than a
  review, and when no command can.
- **One task per brief.** You can spot work that is more than one task, and say where to cut it so each piece can be
  checked alone.

How each stage is earned is on [Scoring and the understanding map](Scoring-And-The-Understanding-Map) and
[Shu-Ha-Ri](Shu-Ha-Ri).

## What the coach does not do

It does not write the brief's content for you, choose the outcome, the paths or the checks, or do the task itself.

## Sources

The way the coach asks, one question at a time with strict acceptance, follows the
[Socratic tutor skill](https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md) published by
Jane Street under the MIT licence; no text from it is included. The stages on the understanding map are Shu, Ha and
Ri, which Alistair Cockburn brought into software; [Shu-Ha-Ri](Shu-Ha-Ri) gives its sources. What a ready brief has,
and the six principles, are this plugin's own reading of what an agent needs when it starts with nothing but the brief.

To read further on handing work to a coding agent: Anthropic's
[Best practices for Claude Code](https://code.claude.com/docs/en/best-practices) covers telling an agent what it
cannot see and giving it a check to run, and its
[Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
explains why what an agent is given to read decides what it can do.
