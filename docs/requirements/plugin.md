# Plugin requirements

Rules for the whole plugin and every coach in it. See [the index](README.md) for how rules are numbered and added.

## R1

The skill ships with a validation harness.

- Status: confirmed (owner, 2026-12-19)

## R2

People on Claude.ai can install the skill in their organization.

- Status: confirmed (owner, 2026-12-19)

## R3

The repository is private until it is ready, then public. The public repository is how others install; no package file
is built.

- Status: confirmed (owner, 2026-12-19)

## R4

The readiness verdict comes from the script, never from the model's judgement.

- Status: confirmed (owner's setup guidance, 2026-12-19)

## R17

The coach asks one question at a time, does not accept a vague answer, and never invents a goal, number, piece of
evidence or estimate. When the person does not know, the gap is recorded as an open question with an owner.

- Status: confirmed (owner, 2026-12-19). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
- Amendment, confirmed (owner, 2026-12-20, #142), Now before Next: while a Now item fails any gate, the roadmap coach
  works on Now. When the person raises a Next item, the coach notes it in their words in the save file, says in one
  short sentence that it is noted, and returns to Now with one question. If the person says they want to work on Next
  anyway, they decide, and the coach follows.
- Amendment, confirmed (owner, 2026-12-20, #142), a plain answer to "is it ready?": the coach answers in one short plain
  sentence, such as "not yet, three parts are open", then asks one plain question about the most important open part. It
  gives no list, no field or gate names, and never "the script says". When the coach has drifted from the work, it says
  so as its own choice, or not at all, and never puts it on the person.
- Amendment, confirmed (owner, 2026-12-20, #103), analogies: an explanation may use an analogy from outside the
  person's field, and the coach may first ask about an area they know outside their work to build it from. A measure
  from their own product or field, in an analogy or anywhere else, is still handing them the answer. A what-if leaves
  the measure for the person to name (#107).
- Amendment, confirmed (owner, 2026-12-20, #144), chunks before size: before asking for a size, the roadmap coach checks
  that the person can name the chunks of work behind the approach at outcome level, such as "installed in the org" or
  "scores reach Grafana". If they cannot, it asks one question that gets them to name the chunks, records them in their
  words, and never supplies them. Once the chunks are named, it asks for a range and goes no deeper: detail about how
  the work is done or its steps is recorded once as a note for the PRD or the task brief, and the coach asks nothing
  about it. If they cannot size yet, the item stays unsized with its open question, and the coach does not ask when they
  will know.
- Amendment, confirmed (owner, 2026-12-20, #157), Direction first: the roadmap coach works Direction (R11)
  before it takes any item, and asks for each part by the rules it already follows: one question at a time, never an
  answer of its own.
- Amendment, confirmed (owner, 2026-12-20, #157,
  https://github.com/Altonymous/debatable-results/issues/157#issuecomment-7894294573, owner: "Yes, replace it"), plain
  terms, placement and gaps: the roadmap coach asks in the person's terms and never names a lane, field or gate; it asks
  where an item goes as "When do you expect your team to work on this?" and maps the answer itself. Anything the person
  raises is captured in their words as an Idea, and moves into a lane only when they direct it: the coach never moves an
  item. It asks the question that tests their choice, narrows on a vague answer, and stops when their reasoning holds or
  they keep their choice. A gap starts with an open question, such as "what would you need to know before your team
  starts building this?", narrows only when they cannot see it, and is never named. It coaches this way at every stage.
- Amendment, confirmed (owner, 2026-12-20, PR #159), a second aim and Direction first: a second aim the person names is
  explored by Socratic questioning, never by a plain "is this a goal?" (owner: "I don't think it should ask so plainly..
  but socratic method should apply"). The person may override Direction first, as with Now before Next (owner: "Yes").

## R18

The plugin holds several coaches built by the same method, one skill per document. The first test round covers the
roadmap coach and the task-brief coach. Checks that follow ids from one document to the next come after that round.

- Status: confirmed (owner, 2026-12-19)

## R26

The plugin coaches people in every role of a software company, not only product management. Each coach interviews by
the Socratic method. The person's learning is the goal: they work out the answers themselves. The document is what
that learning earns, not the purpose. When progress on the document and the person's understanding conflict,
understanding wins. Each coach still ends in a document an agent or a person can act on, with a script that decides
when it is ready.

- Status: confirmed (owner, 2026-12-19)

## R35

Before a coach saves its finished document, it asks the person where it should go: a Markdown file at a path they
name, a Claude artifact, or shown in the chat. If they have no preference, it writes a Markdown file. The save file
(R39) is kept with it, so the session can be resumed.

- Status: confirmed (owner, 2026-12-19); the save file replaced the separate JSON file (owner, 2026-12-20). This is
  model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
- Amendment, confirmed (owner, 2026-12-20, #141), where the page lives: the roadmap coach settles the page's place at
  the start of the session, with the opening guide (R38), offering only places the session can reach. When the person
  asks for the page mid-session, the coach publishes it there; the end of the session updates the same place and never
  asks again (owner: "Yes, confirm"). The shared page is the HTML page, with the Markdown page where a session cannot
  publish HTML (owner: "Yes, HTML template"). The script fills the page, and the coach publishes its output unchanged
  and never writes into a page (owner: "Yes", #181). The draft mark shows until the script says the roadmap is ready
  (owner: "Yes"). The page also updates when the readiness line or a stage changes and at the end, silently: the coach
  shows the link only at the first publish, when a row first reaches ready, when asked, and at the end with a one-line
  summary. The save file records the page, so every later session republishes the same one, and a session that picks
  up a save file says when it was last saved. A home page beside the save files is linked at the start and refreshed
  at the end. Amendment, confirmed (owner, 2026-12-20, option "A, save file"): the save file's top-level `page` is the
  one source of the page's link; the coach updates it at every publish, the home page reads each link from the save
  files, and the home index becomes only a list of save files. Replaced by the next amendment: a proposed `page` of
  `{"where", "id"}`, where `where` was a path, `"artifact"` or `"chat"`.
- Amendment, confirmed (owner, 2026-12-20, #183, "B, artifact only", asked "What if we just made it Claude Artifact
  always in 1.0?"): for Roadmap coach 1.0 the roadmap's page is always a Claude artifact. There is no choice of place,
  no prompt and no question about it, at the start or the end. Where the session cannot publish an artifact, the coach
  says in one line that it cannot make a page here, and writes no file as a page. This replaces, in the amendment
  above, settling the page's place at the start from the places the session can reach, and the Markdown page where a
  session cannot publish HTML; the rest of it stands. Proposed, not confirmed: `page` is `{"link", "id"}`, both ""
  until the first publish, then the artifact's `https://` link, as the artifact tool returns it, and its artifact id,
  used to republish; the link is `link`, and an empty one means no page yet. The coach's text no longer names
  `render`'s Markdown page as a destination; the script keeps the command. The task-brief coach and the home page
  were not asked about and are unchanged.
- Amendment, confirmed (owner, 2026-12-20, #186, "A.", asked whether the task brief's page, written for a coding
  agent, is an artifact only or is also shown as text in the chat; other places wait for a later milestone, #188): the
  task-brief coach's page and the home page are always a Claude artifact too, and where none can be published the coach
  says so in one line and hands over only the save file. This replaces the last sentence of the amendment above.
  Proposed, not confirmed: the brief's save file carries the same `page` of `{"link", "id"}`.

## R36

The coach keeps a map of its ideas, apart from the document's readiness. Each idea is at one stage, earned only by the
check for that stage, never for an answer the coach led them to or a claim that was not checked:

- **not yet**: not met, or met without a check passing.
- **Shu** (follow): explains the idea in their own words and applies it to their own case.
- **Ha** (adapt): spots where the rule bends in their case, or defends their answer under pushback.
- **Ri** (own it): uses the idea unprompted later, or catches a mistake the coach did not point out.

The map shows the overall percentage (stages earned out of the maximum) and the idea in current focus. An idea the
person has met shows its name, a bar and its stage. An idea they have not met yet shows as its plain question (R38)
with "not met yet" and no bar: no score is shown for an idea they have not met. The coach shows the map when a stage
changes, when asked, and at the end of the session; when a stage changes in a reply that carries the readiness line
below, that reply shows only the changed idea's row. The stages are explained in the opening guide (R38); a resumed
session whose save file does not record that they were explained still explains them once before showing the
map. A failed check on an idea already earned drops it one stage (Ha to Shu, say) and sends it back to questions on
that point; passing the right check earns the stage back.

The document's progress shows too. After each accepted answer that changes readiness, the reply opens, before its
question, with one line from the script: the readiness bar, the score before and after, and what moved in plain words,
with no gate codes, such as `ready: █████░░░░░ 48% → 52%  (A placed in Now)`. A reply in which readiness did not
change has no line.

- Amendment, confirmed (owner, 2026-12-20, #157), readiness per row: the roadmap coach's readiness has one row
  per bucket, Direction, Now, Next and Later, each counting only its own bucket's parts, and a Total that stays the
  overall. Every figure comes from the script. A row at 100% shows a check mark with no words.
- Amendment, confirmed (owner, 2026-12-20, #157,
  https://github.com/Altonymous/debatable-results/issues/157#issuecomment-7894294573, owner: "Yes, replace it"), stages
  record only what was shown: explaining an idea in their own words is Shu, applying it to a new item when asked is Ha,
  raising it unprompted is Ri, and the stage never changes how the coach asks. The reason behind each of the roadmap's
  four rows is an idea on its map, met when the person's own item first needs it.
- Amendment, confirmed (owner, 2026-12-20, #186), readiness reads alike: asked "Count with 'parts' (A), percentage
  for both (B), or leave (C)?", the owner answered "B, percentage for both", so the task brief's readiness is a
  percentage like the roadmap's, on its readiness line, its page and the home page, and what a person reads says
  "parts", never "gates". Asked about "Readiness everywhere, replacing Total in the list and the learning pages too",
  the owner answered "Yes, Readiness". Asked "Show an overall understanding percentage on the home page (A), or stages
  only (B)?", the owner answered "A, show percentage": the home page shows one understanding figure per coach, worked
  out by the script from the save file's stages, never by the coach and never taken from a recorded score.

- Status: confirmed (owner, 2026-12-20). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
- Amendment, confirmed (owner, 2026-12-20, content check, "Yes, Readiness"): the roadmap coach's overall figure is
  called Readiness, in place of Total.

## R38

When a person starts a new session, the coach opens with a short guide in plain prose before its first question: how
it works (one question at a time, it never supplies the person's answers), what they end with (the document, judged
ready by the bundled script), how their progress is shown (the understanding map, with what Shu, Ha and Ri mean), and
what they can ask for at any time ("how am I doing", "show the map", "resume"). It names the coach's six areas as the
plain questions a good document must answer, without defining them; for the roadmap: what change you are after, how
you will know it happened, what tells you it is a real problem, what to do first, how big each piece is, and how sure
you are about when. Four to six sentences with no list, then the first question. A resumed session skips it; the
person can ask for it again ("how does this work?").

- Status: confirmed (owner, 2026-12-20). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
- Amendment, confirmed (owner, 2026-12-20, #141, #147): for the roadmap coach the guide also covers where the
  roadmap's page will live (R35) and links the learning pages. Amendment, confirmed (owner, 2026-12-20, #141, option
  "A"): the guide shows the valid places from what the session can reach, marks the default, and leaves picking
  optional; it then asks the first coaching question in the same reply. If the person ignores the choices the default
  stands, and they can change it any time; with only one place available the coach states it. Amendment, confirmed
  (owner, 2026-12-20, #183, "B, button prompt"): where the session has a choice-prompt tool, such as Claude Code's
  AskUserQuestion, the coach shows the valid places as a real choice prompt, with the default marked, so coaching
  starts one step later there; where it has none, as in a claude.ai chat, the prose sentence stands and coaching
  starts in reply one. Only reachable places are offered, one place is stated with no prompt, and the place is never
  asked again at the end. Proposed, not confirmed: the rule keys on whether the tool is available, not on the
  product's name; the prompt comes first, alone, before any text, and the guide and the first coaching question follow
  in the same reply once it is answered. Replaced, with option "A" above, by the next amendment.
- Amendment, confirmed (owner, 2026-12-20, #183, "B, artifact only"): the guide states in one sentence that the
  roadmap's page is a Claude artifact, or, where the session cannot publish one, that it cannot make a page here. It
  asks nothing about the page, and coaching starts in reply one everywhere.

## R39

Each coach keeps a person's progress in one save file: the document, with a `progress` section holding each idea's
stage, whether the opening guide was given and the stages explained, the idea in focus, where the session stopped, the
baseline (R41) and every score. Open questions stay in the document. "Resume" with that file alone restores the session.
The save file replaces the separate document file and `understanding.md`; the readiness script reads it and gives the
same verdict with or without the `progress` section.

- Status: confirmed (owner, 2026-12-20). Enforced by the coaches' `scripts/save_file.py` and its unit tests.

## R40

The coach writes the save file before the session ends and, in a claude.ai chat, at each stage change, and says in one
line what to do with it: in Claude Code, nothing, as it stays in the folder; in a claude.ai Project, replace the save
file in the Project's knowledge; in a chat outside a Project, download it and attach it next time.

- Status: confirmed (owner, 2026-12-20). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.

## R41

At the end of each session the readiness script records a score in the save file: the date, the document's readiness
and the understanding map's overall percentage. The first score recorded is the person's baseline. A document the
person built without the coach is scored against that baseline when they bring it with their save file, and the score
says it was built without the coach. A new document started from the save file keeps the person's stages, baseline and
scores.

- Status: confirmed (owner, 2026-12-20). Enforced by the coaches' `scripts/save_file.py` and its unit tests.

## R42

At the end of each session the coach's script writes one score summary into the save file: schema version, coach, a
random id for the person that the coach generates and keeps in the save file, date, readiness percentage, the map's
overall percentage and its count of ideas at each stage (not yet, Shu, Ha, Ri), the baseline's readiness and map
percentage, and whether the document was built with the coach. It holds no document content and no idea's wording, and
the id identifies no one.

- Status: confirmed (owner, 2026-12-20). Enforced by the coaches' readiness scripts (`score`, `summary`) and
  their unit tests.

## R43

The plugin declares one destination setting in `plugin.json` `userConfig`, used by every coach: an OTLP/HTTP base URL
and, as a sensitive option, the headers it needs. One plugin-level sending script, run by a plugin hook each time the
coach writes the save file, sends each new score summary as an OTLP log record. Nothing is sent unless the person set
the URL; the plugin has no destination of its own. The token is never written to the save file, the document, the chat
or any other file the coach writes.

- Status: confirmed (owner, 2026-12-20). Enforced by `plugin/.claude-plugin/plugin.json` (`userConfig`),
  `plugin/hooks/hooks.json`, `plugin/scripts/send_scores.py` and their unit tests. Sending to Grafana Cloud is not
  verified yet (#128).

## R44

Before the first summary goes to a destination, the coach shows the summary exactly as it will be sent and the
destination's host, never the headers, and asks whether to send it. The answer is kept in the save file, and the hook
sends only when it says yes. A "no" stops sending for that save file until the person says otherwise.

- Status: confirmed (owner, 2026-12-20). The hook's half is enforced by `plugin/scripts/send_scores.py` and its unit
  tests; showing and asking is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.

## R45

Where no destination is set, the coach cannot send (a claude.ai chat), or a send fails, the coach shows the score
summary in the chat as a JSON block and says in one line that the person can push it to their own destination
themselves, with the request's shape: the URL path, the content type and a placeholder for their auth header. It never
asks for the token.

- Status: confirmed (owner, 2026-12-20). This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
  The failure note comes from `plugin/scripts/send_scores.py`.

## R46

In a claude.ai chat with no save file visible, the opening guide (R38) adds one sentence: progress carries over only in
a claude.ai Project with the save file in its knowledge, and how to add it there. A chat in that Project then resumes
from the file without an attachment.

- Status: confirmed (owner, 2026-12-20), on condition that the owner's real test of a resume in a claude.ai Project
  passes; until then it is not verified. This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
