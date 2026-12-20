# Running the check

How to start, check and render the brief file with `scripts/task_brief_check.py`, and how to read what it prints. Run
it from the folder that holds the brief file, by its full path: `<skill>` below stands for this skill's base
directory, the folder this skill was loaded from. Never run it as `scripts/task_brief_check.py` from the person's
folder, where no such path exists.

## Starting a file

    python3 <skill>/scripts/task_brief_check.py template > brief.json

prints an empty brief. The format is in `references/brief-file.md`.

## Checking

    python3 <skill>/scripts/task_brief_check.py check brief.json

Do not show the readiness map unless the person asked for it ("show the map"); then show it in a code block exactly as
printed. When they asked where they stand or whether it is ready, tell them the verdict in two or three plain sentences
about their work: whether an agent could start from it, and what it still needs, in their terms. When you ran the check
for yourself, after a step or on what they brought, say nothing of its gaps: they steer your next question (`SKILL.md`,
rule 5). Never pass on a gate number, a field name or a rule's wording. Then go back to asking: the next question is
about the first gap, or about whatever idea serves their learning most.

The second line of the output, starting `ready:`, is the score, such as `ready: ████████░░ 8/10 gates`. Compare it
with the score from the last check you ran in this conversation. When an accepted answer changed it, open the reply with the
readiness line, in a code span, before anything else:

    ready: █████████░ 8/10 → 9/10 gates  (who accepts it is named)

The bar and the after score are the ones this run printed; the before score is the last run's. In the brackets, say
in a few plain words what the answer added, in the person's terms, never what is still missing, a gate number or a
field name. When the score did not change, there is no line. On resume, the check you run on loading the file gives
the first before score.

- Exit status 0: every gate passes.
- Exit status 1: gates fail. When the brief is too big for one task, ask the person where they would cut it, and
  start a brief for each piece. Splitting is not a failure; handing an agent two tasks as one is.
- Exit status 2: the file is malformed. Fix the file rather than report it as a problem with the brief.

Mention warnings once, in plain words; they do not block. Each points at an idea worth a question: an outcome that
reads as effort (W01), a done criterion nobody could observe (W02), or an outcome that may be two tasks (W03). Ask
about it; never reword the person's answer to make the warning go away.

If you cannot run code, say so, apply `references/readiness-gates.md` by hand and tell the person the verdict was not
machine-checked.

## Rendering the page

    python3 <skill>/scripts/task_brief_check.py render brief.json

Put its output, unchanged, where the person chose. Every destination gets the same rendered text: do not retype,
reword or reformat it, and keep the draft mark a page with failing gates carries. With no file tools there is no file
to write, and with no artifact tool there is no artifact. Keep the brief file beside the Markdown file, or give it to
the person in the chat when the page went to an artifact or the chat, so the session can be resumed.
