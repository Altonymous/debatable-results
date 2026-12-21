# Readiness gates

Every gate the check applies, with what closes it. The script `scripts/task_brief_check.py` is the authority; this
page explains it and is the fallback when code cannot be run. Gate numbers match the script's `check --json`.

## Gates

A brief is ready to hand to an agent when every gate passes.

| Gate | Passes when | Typical question to ask |
|---|---|---|
| G01 | The brief has a title, an outcome of at least six words saying what will be true when it is done, and a reason of at least six words (R27) | "When this is done, what can someone do that they cannot do today?" |
| G02 | At least one place in scope (a path, module or area), at least one thing out of scope, and the constraints, which may be the single entry "none" written on purpose (R28) | "Where would you be surprised to see the agent make a change?" |
| G03 | At least one starting point (a file, a document or a command), each with the reason it matters (R29) | "What would you read first if you had never seen this code?" |
| G04 | Every check has an id. A command check has the command and its expected exit status or output; a manual check has the step, the result to observe and the person who does it (R30) | "How would you know, without asking anyone, that it worked?" |
| G05 | At least one check is a command the agent can run itself, or the brief says why none can be (R30) | "Which part of that could the agent check on its own?" |
| G06 | At least one done criterion; each is at least four words and names the id of a check that exists (R31) | "What will you see when it is done, and which check shows it?" |
| G07 | At most five done criteria and at most eight places in scope, so one agent can finish it in one fresh context (R32) | "If this had to be two pieces of work, where would you cut it?" |
| G08 | Every open question has the question, a named owner, a due date, and is either blocking or says what the agent should assume until it is answered (R33) | "Until that is answered, what should the agent assume?" |
| G09 | No open question blocks the work (R33) | "Who will answer that, and can the work start without it?" |
| G10 | A named owner accepts the work: the person who answers the agent's questions and says it is done (R34) | "Who will the agent ask when it gets stuck?" |

The typical questions explain the gates. Ask in the person's terms, by the rules in `SKILL.md`; a question here that
joins two asks with "and" is asked as two questions, in two messages.

### Why a command check (G05)

An agent that can run its own check finds out it is wrong while it is still working, not after it says it is done.
A manual check still counts as a check, but it waits for a person. When no command can show the result, such as a
change only visible on a device the agent cannot reach, the brief says so in `no_command_reason`, and the gate passes.

### Why a size limit (G07)

An agent starts each task with a fresh context. A brief with many done criteria or many places to change asks it to
hold more than it can, and it finishes some parts well and others not at all. Several small briefs, each checked on
its own, are faster than one large one. The limits are thresholds, not laws; they are below so they can be argued with.

### Blocking or assumed (G08, G09)

An unknown either stops the work or does not. One that stops it blocks the brief until it is answered. One that does
not says what the agent should assume meanwhile, so the agent does not guess, and the owner can correct the
assumption when the answer arrives.

## Warnings

Warnings do not block handing over.

- **W01:** the outcome starts with an activity verb ("Refactor", "Look into", "Work on", "Investigate", "Explore",
  "Research", "Clean up", "Try"). It probably describes effort, not a result (R27).
- **W02:** a done criterion rests on a vague word ("works", "working", "clean", "cleaner", "properly", "as expected",
  "better"). Nobody can observe it (R31).
- **W03:** the outcome is joined by "and". It may be two tasks (R32).

## Thresholds

The numbers the script uses. Each one is a setting, not a law; they are kept here so they can be seen and argued with.

| Threshold | Value | Used by |
|---|---|---|
| Fewest words in an outcome | 6 | G01 |
| Fewest words in a reason | 6 | G01 |
| Fewest words in a done criterion | 4 | G06 |
| Most done criteria in one brief | 5 | G07 |
| Most places in scope in one brief | 8 | G07 |
