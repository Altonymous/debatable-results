# Running the check

How to start, check, score and render the save file with `scripts/task_brief_check.py`, and how to read what it prints.
Run it from the folder that holds the save file, by its full path: `<skill>` below stands for this skill's base
directory, the folder this skill was loaded from. Never run it as `scripts/task_brief_check.py` from the person's
folder, where no such path exists.

## Starting a file

    python3 <skill>/scripts/task_brief_check.py template > brief.save.json

prints an empty save file: an empty brief with a fresh `progress` section. For another brief by the same person,

    python3 <skill>/scripts/task_brief_check.py template --from brief.save.json > brief-sign-in-link.save.json

keeps their stages, baseline and scores. The format is in `references/brief-file.md`.

## Checking

    python3 <skill>/scripts/task_brief_check.py check brief.save.json

Do not show the readiness map unless the person asked for it ("show the map"); then show it in a code block exactly as
printed. When they asked where they stand or whether it is ready, tell them the verdict in two or three plain sentences
about their work: whether an agent could start from it, and what it still needs, in their terms. When you ran the check
for yourself, after a step or on what they brought, say nothing of its gaps: they steer your next question (`SKILL.md`,
rule 5). Never pass on a gate number, a field name or a rule's wording. Then go back to asking: the next question is
about the first gap, or about whatever principle serves their learning most.

The second line of the output, starting `ready:`, is the score, such as `ready: ████████░░ 80%`. Compare it
with the score from the last check you ran in this conversation. When an accepted answer changed it, open the reply with the
readiness line, in a code span, before anything else:

    ready: █████████░ 80% → 90%  (who accepts it is named)

The bar and the after score are the ones this run printed; the before score is the last run's. In the brackets, say
in a few plain words what the answer added, in the person's terms, never what is still missing, a gate number or a
field name. When the score did not change, there is no line. On resume, the check you run on loading the file gives
the first before score.

- Exit status 0: every gate passes.
- Exit status 1: gates fail. When the brief is too big for one task, ask the person where they would cut it, and
  start a brief for each piece. Splitting is not a failure; handing an agent two tasks as one is.
- Exit status 2: the file is malformed. Fix the file rather than report it as a problem with the brief.

Mention warnings once, in plain words; they do not block. Each points at a principle worth a question: an outcome that
reads as effort (W01), a done criterion nobody could observe (W02), or an outcome that may be two tasks (W03). Ask
about it; never reword the person's answer to make the warning go away.

If you cannot run code, say so, apply `references/readiness-gates.md` by hand and tell the person the verdict was not
machine-checked.

## Scoring the session

    python3 <skill>/scripts/task_brief_check.py score brief.save.json

records the session's score in the save file (R41): today's date, the brief's readiness and the understanding map's
overall percentage from `progress`. The first score recorded is the baseline. It prints two lines, the baseline and
now; put them in the closing reply as printed. Update `progress.ideas` before scoring, since the map's percentage is
read from it. For a brief the person wrote without you, score it against their baseline:

    python3 <skill>/scripts/task_brief_check.py score brief.save.json --document their-brief.json

Exit status 2 means a file could not be read or the `progress` section is malformed; fix the file.

## Showing and sending the summary

    python3 <skill>/scripts/task_brief_check.py summary brief.save.json

prints the latest score summary as JSON, exactly as it would be sent: the coach, a random id for the person that names
no one, the date, readiness, the map's percentage and its count of principles at each stage, the baseline, and whether the
document was built with the coach. It holds nothing of the brief itself (R42). Show it in a code block, as printed.

Sending is the plugin's job, not yours: its hook sends new summaries when the save file is written and
`progress.sending` is `yes`. When sending cannot work (R45), add

    python3 <skill>/scripts/task_brief_check.py summary brief.save.json --otlp

and give its output in a code block with one line: POST it to their destination's URL with `/v1/logs` added, with
`Content-Type: application/json` and their own auth header in place of `<auth header>`. Never ask for the header or
the token, and never write one into any file.

## Rendering the page

The page is always a private Claude artifact (R35), printed by the script from `assets/brief-template.html` and the
save file (see "The page" in `references/brief-file.md`):

    python3 <skill>/scripts/task_brief_check.py render brief.save.json --html

Publish its output unchanged: do not retype, reword or reformat it, and keep the draft mark a page with failing gates
carries. Write no page file and show no page in the chat. With no artifact tool, say in one line that no page can be
made here; the save file is what the person keeps, so the session can be resumed. Without `--html` the script prints
the brief as Markdown, which no destination uses for now (#188).

## The home page

The person's home page lists their documents from every coach. It is printed from the home index, `home.index.json`,
beside the save files; the format is at the top of the plugin-level script, two folders above this skill. Add the
brief's entry when the session starts it and set `updated` whenever you write the save file. Each page's link comes
from its save file's `page` (`references/brief-file.md`), so set the brief's `page` when you first publish its page.
Then check the index and print the page, from `assets/home-template.html`:

    python3 <skill>/../../scripts/home_index.py check home.index.json
    python3 <skill>/../../scripts/home_index.py render home.index.json

Publish its output unchanged as a private Claude artifact, like the brief's page; with no artifact tool there is no
home page. `home_artifact_id` is "" until the first publish; after that, republish the same artifact.

To see what the folder already holds, before the session's first message, run

    python3 <skill>/../../scripts/home_index.py look

It says whether the home index is here and names every save file, and exits 0 when it finds none, as on a first
session. Never look with `ls` or another command that fails on a file that is not there (R38, amendment confirmed,
#236).
