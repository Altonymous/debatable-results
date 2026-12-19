# The interview

What each step of the interview is about, what it fills in the brief file, and when to accept what the person says.
Everything here is for the coach. The person never sees a field name, a gate number or a rule from this page: they
are asked about their work, the people it is for and how they would know it is done, and the coach turns their
reasoning into the file. How to ask is in `SKILL.md` and wins over this page.

## The order

Each step feeds the next, so this is the usual path. It is not a fence: when the person raises a check, a boundary or
a worry early, follow it if it serves their learning and come back (`SKILL.md`, "Following their thread").

1. **What prompted it.** Open with one question: what has happened that made them want this work done. From there,
   find out who is affected today, what will be true for them when the work is done, and why that matters now.
   Fills `outcome`, `reason`, `serves` and `title`.
2. **Where it stops.** Where the work may change things, what it must leave alone, and what it must respect. A good
   way in is a what-if about a change just past the edge they described. Fills `scope.in`, `scope.out` and
   `scope.constraints`.
3. **Where to start.** What someone who had never seen this code would need to read or run first, and why each
   matters. Fills `context`.
4. **How they will know.** What they would look at to see the work is done, and then how that can be checked: a
   command and what it should show, or a step someone does and what they should see. Ask whether the agent could run
   any of it itself. Fills `done`, `checks` and, when no check can be a command, `no_command_reason`.
5. **Who accepts it.** Who answers the agent's questions while it works and says it is done. Fills `owner`.

Unknowns can surface at any step; see "When the person does not know". When the work turns out to be more than one
task, see "When it is more than one task".

## When to accept an answer

Each rule says what the answer must hold. When it falls short, the next question is a narrower one aimed at the part
that is missing; the rule itself is never said to the person.

- **An outcome** is accepted when it says what will be true, for whom, when the work is done, and not what someone
  will do. "Refactor the session code" is an activity; find out what the refactor is for. An outcome that needs "and"
  may be two tasks.
- **A reason** is accepted when it says what goes wrong today or what the change makes possible, for someone named.
  "It is on the roadmap" is where it came from, not why.
- **Scope in** is accepted as places someone could find: a path, a module, a named area of the product. "The backend"
  is not yet a place.
- **Scope out** is accepted when it names something an agent might plausibly touch and must not. If the person cannot
  think of anything, a what-if about a nearby change usually shows them.
- **Constraints** are accepted as rules the work must keep, such as a limit or a dependency it may not add, or as
  "none" when the person, asked, says there are none. Never write "none" for a question not asked.
- **A starting point** is accepted when it names a file, document or command and says why it matters to this work.
- **A check** is accepted when someone could run it without asking: the exact command and what it should show, or the
  step, what to look for and who does it. "Run the tests" is not yet a command; "it should work" is not yet a result.
- **A done criterion** is accepted when someone could observe it and a check shows it. "It works" and "the code is
  clean" cannot be observed; find out what the person would see.
- **An owner** is accepted as a named person or role who will answer the agent and accept the work.

## When the person does not know

Leave the field empty. Record an open question in `open_questions` with who will find out (`owner`) and by what date
(`due`), each asked as its own question and each only as the person gave it. Then ask whether the work can go ahead
without the answer. If it cannot, it is `blocking: true`. If it can, ask what the agent should assume until the answer
arrives, and record that as `assumption`, with `blocking: false`. Then move on.

## When it is more than one task

Signs: more than five things that must be true at the end, more than eight places to change, or an outcome that
needs "and". Ask where they would cut the work so each piece could be checked on its own. The cut is theirs. Record
the piece they want first in this brief, list the others under `scope.out` so the agent leaves them alone, and offer
to start a brief for each after this one.

## The gates page

`references/readiness-gates.md` explains each gate and lists a typical question beside it. Those questions are there
to explain the gate. Ask in the person's terms, by the rules in `SKILL.md`, even where they differ.
