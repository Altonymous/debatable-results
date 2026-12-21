# Running the check

How to start, check, score and render the save file with `scripts/roadmap_check.py`, and how to read what it prints. Run
it from the folder that holds the save file, by its full path: `<skill>` below stands for this skill's base
directory, the folder this skill was loaded from. Never run it as `scripts/roadmap_check.py` from the person's
folder, where no such path exists.

## Starting a file

    python3 <skill>/scripts/roadmap_check.py template > roadmap.save.json

prints an empty save file: an empty roadmap with a fresh `progress` section. For another roadmap by the same person,

    python3 <skill>/scripts/roadmap_check.py template --from roadmap.save.json > second-roadmap.save.json

keeps their stages, baseline and scores. The format is in `references/roadmap-file.md`.

For a roadmap the person brings (`SKILL.md`, "Before starting"),

    python3 <skill>/scripts/roadmap_check.py import their-roadmap.md > roadmap.save.json

prints a save file converted from Markdown, text or JSON, such as an older save file. It reads headings and
`**Label:** value` lines: a section named Now, Next or Later puts its items in that lane, and every other item is an
Idea. What has no label it knows stays empty, so read the original for the rest. `--source pasted` records pasted text
as the source; the path is recorded otherwise. A JSON save file keeps its progress; anything else gets a fresh one.

## Checking

    python3 <skill>/scripts/roadmap_check.py check roadmap.save.json

Do not show the readiness map unless the person asked for it ("show the map"); then show it in a code block exactly as
printed. When they asked where they stand or whether it is ready, tell them the verdict in one short plain sentence about
their roadmap, such as "not yet, three parts are open", with no list of what it still needs (R17, amendment confirmed,
#142); the one question that follows asks about the most important open part, in their terms. When you ran the check for yourself,
after a step or on what they brought, say nothing of its gaps: they steer your next question (`SKILL.md`, rule 5). Never
pass on a gate number, a field name or a rule's wording. Then go back to asking: the next question is about the first
gap, or about whatever principle serves their learning most.

The second line of the output, starting `ready:`, is the score, such as `ready: █████░░░░░ 48%`. Until an item is in
a lane it has no figure, `ready: ░░░░░░░░░░ —`, and the first item gives one, such as `— → 52%`. The third gives one
figure per row, such as `Direction 60% · Now 100% ✓ · Next 40% · Later —`: each counts only its own bucket's parts,
a dash is a row with nothing in it yet, and a check mark is a row at 100% (`references/readiness-gates.md`, "The four
rows"). Show it only as part of the map; the readiness line below uses the second line. Compare it with the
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
  A Now item an open question blocks (G36) is the same choice: answer the question, or move the item to Next, where
  an open question is what it must learn (G32).
- Exit status 2: the file is malformed. Fix the file rather than report it as a roadmap problem.

Mention warnings once, in plain words; they do not block. The exception is W04, a gap with no open question: ask who
will close it, then by when, as two questions, and record the answer. Before finishing, every W04 gap has been asked
about (`SKILL.md`, "Finishing").

If you cannot run code, say so, apply `references/readiness-gates.md` by hand and tell the person the verdict was not
machine-checked.

## Scoring the session

    python3 <skill>/scripts/roadmap_check.py score roadmap.save.json

records the session's score in the save file (R41): today's date, the roadmap's readiness and the understanding map's
overall percentage from `progress`. The first score recorded is the baseline. It prints two lines, the baseline and
now; put them in the closing reply as printed. Update `progress.ideas` before scoring, since the map's percentage is
read from it. For a roadmap the person built without you, score it against their baseline:

    python3 <skill>/scripts/roadmap_check.py score roadmap.save.json --document their-roadmap.json

Exit status 2 means a file could not be read or the `progress` section is malformed; fix the file.

## Showing and sending the summary

    python3 <skill>/scripts/roadmap_check.py summary roadmap.save.json

prints the latest score summary as JSON, exactly as it would be sent: the coach, a random id for the person that names
no one, the date, readiness, the map's percentage and its count of principles at each stage, the baseline, and whether the
document was built with the coach. It holds nothing of the roadmap itself (R42). Show it in a code block, as printed.

Sending is the plugin's job, not yours: its hook sends new summaries when the save file is written and
`progress.sending` is `yes`. When sending cannot work (R45), add

    python3 <skill>/scripts/roadmap_check.py summary roadmap.save.json --otlp

and give its output in a code block with one line: POST it to their destination's URL with `/v1/logs` added, with
`Content-Type: application/json` and their own auth header in place of `<auth header>`. Never ask for the header or
the token, and never write one into any file.

## Rendering the page

    python3 <skill>/scripts/roadmap_check.py render roadmap.save.json --html

prints the HTML page, filled from `assets/roadmap-template.html` (see "The page" in `references/roadmap-file.md`).
Publish the output, unchanged, as the roadmap's Claude artifact (`SKILL.md`, "The page"): do not retype, reword or
reformat it, fill no template yourself, and keep the draft mark a page with failing gates carries. With no artifact
tool there is no page: say so in one line, and write no file as a page. Give the save file to the person in the chat
when there are no file tools, so the session can be resumed.

## The home page

The person's home page lists their documents from every coach. It is printed from the home index, `home.index.json`,
beside the save files; the format is at the top of the plugin-level script, two folders above this skill. A person
with none gets one when intake is finished (`SKILL.md`, "The page"): start it with the script's `template` command and
add this roadmap's entry. Set the entry's `updated` whenever you write the save file. Each page's link comes from its
save file's `page`, so publish the roadmap's page and set its `page` first. Then check the index and print the page:

    python3 <skill>/../../scripts/home_index.py check home.index.json
    python3 <skill>/../../scripts/home_index.py render home.index.json

Publish its output unchanged as a private Claude artifact, like the roadmap's page; with no artifact tool there is no
home page. `home_artifact_id` is "" until the first publish; after that, republish the same artifact.

To see what the folder already holds, before the session's first message, run

    python3 <skill>/../../scripts/home_index.py look

It says whether the home index is here and names every save file, and exits 0 when it finds none, as on a first
session. Never look with `ls` or another command that fails on a file that is not there (R38, amendment confirmed,
#236).
