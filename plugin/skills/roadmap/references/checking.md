# Running the check

How to start, check and render the roadmap file with `scripts/roadmap_check.py`, and how to read what it prints. Run
the script by its full path in this skill's folder, from the folder that holds the roadmap file.

## Starting a file

    python scripts/roadmap_check.py template > roadmap.json

prints an empty roadmap. The format is in `references/roadmap-file.md`.

## Checking

    python scripts/roadmap_check.py check roadmap.json

Show the readiness map in a code block exactly as printed. Then, in plain words, say which parts are not ready yet,
and go back to asking: the next question is about the first gap, in the person's terms.

- Exit status 0: every gate passes.
- Exit status 1: gates fail. An item filed under Now that is only ready for Next can have its gaps closed or move
  down; offer both and let the person choose. Moving down is not a failure; publishing under Now without the evidence
  is.
- Exit status 2: the file is malformed. Fix the file rather than report it as a roadmap problem.

Mention warnings once; they do not block. The exception is W04, a gap with no open question: ask who will close it and
by when, and record the answer.

If you cannot run code, say so, apply `references/readiness-gates.md` by hand and tell the person the verdict was not
machine-checked.

## Rendering the page

    python scripts/roadmap_check.py render roadmap.json

Put its output, unchanged, where the person chose. Every destination gets the same rendered text: do not retype,
reword or reformat it, and keep the draft mark a page with failing gates carries. With no file tools there is no file
to write, and with no artifact tool there is no artifact. Keep the roadmap file beside the Markdown file, or give it
to the person in the chat when the page went to an artifact or the chat, so the session can be resumed.
