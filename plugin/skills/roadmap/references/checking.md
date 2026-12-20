# Running the check

How to start, check and render the roadmap file with `scripts/roadmap_check.py`, and how to read what it prints. Run
it from the folder that holds the roadmap file, by its full path: `<skill>` below stands for this skill's base
directory, the folder this skill was loaded from. Never run it as `scripts/roadmap_check.py` from the person's
folder, where no such path exists.

## Starting a file

    python3 <skill>/scripts/roadmap_check.py template > roadmap.json

prints an empty roadmap. The format is in `references/roadmap-file.md`.

## Checking

    python3 <skill>/scripts/roadmap_check.py check roadmap.json

Do not show the readiness map unless the person asked for it ("show the map"); then show it in a code block exactly as
printed. When they asked where they stand or whether it is ready, tell them the verdict in two or three plain sentences
about their roadmap: whether it is ready, and what it still needs, in their terms. When you ran the check for yourself,
after a step or on what they brought, say nothing of its gaps: they steer your next question (`SKILL.md`, rule 5). Never
pass on a gate number, a field name or a rule's wording. Then go back to asking: the next question is about the first
gap, or about whatever idea serves their learning most.

The second line of the output, starting `ready:`, is the score, such as `ready: █████░░░░░ 48%`. Compare it with the
score from the last check you ran in this conversation. When an accepted answer changed it, open the reply with the
readiness line, in a code span, before anything else:

    ready: █████░░░░░ 48% → 52%  (A placed in Now)

The bar and the after score are the ones this run printed; the before score is the last run's. In the brackets, say
in a few plain words what the answer added, in the person's terms, never what is still missing, a gate number or a
field name. When the score did not change, there is no line. On resume, the check you run on loading the file gives
the first before score.

- Exit status 0: every gate passes.
- Exit status 1: gates fail. An item filed under Now that is only ready for Next can have its gaps closed or move
  down; offer both and let the person choose. Moving down is not a failure; publishing under Now without the evidence
  is.
- Exit status 2: the file is malformed. Fix the file rather than report it as a roadmap problem.

Mention warnings once, in plain words; they do not block. The exception is W04, a gap with no open question: ask who
will close it, then by when, as two questions, and record the answer. Before finishing, every W04 gap has been asked
about (`SKILL.md`, "Finishing").

If you cannot run code, say so, apply `references/readiness-gates.md` by hand and tell the person the verdict was not
machine-checked.

## Rendering the page

    python3 <skill>/scripts/roadmap_check.py render roadmap.json

Put its output, unchanged, where the person chose. Every destination gets the same rendered text: do not retype,
reword or reformat it, and keep the draft mark a page with failing gates carries. With no file tools there is no file
to write, and with no artifact tool there is no artifact. Keep the roadmap file beside the Markdown file, or give it
to the person in the chat when the page went to an artifact or the chat, so the session can be resumed.
