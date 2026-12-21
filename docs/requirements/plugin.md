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
- Amendment, confirmed (owner, 2026-12-20, #199), intake before coaching: after a real session the owner said "I think
  the tool might be starting too broad for things.. I think some structure is needed. For instance.. they know their
  hear to work on a roadmap.. there's some things they'll need before they can build a good one that's probably decided
  by SLT.. the focus should be on building a good roadmap given the leadership above them have given them what they
  need." and "Anything missing should help teach them how to ask for it.. ie they should come away with what they need
  from their leaders and the ability to defend their ask." and "we should teach them how to communicate with their
  leaders to close this gap."; asked to confirm the summary below, the owner answered "Yes, confirm". The roadmap coach
  works Direction in two phases. Intake first, what leadership has given (R11): it asks for each part plainly, one
  question per message, and records it as given with where it comes from, with no what-if, no testing and no pressing,
  since these parts are not the person's to decide. Setup comes first (owner: "A, setup first"): owner, audience,
  timeframe, then vision and company goals, then hard constraints and capacity. With no goal brought, the first
  question of the work, after the guide (R38), is intake's first part; the question about what the person knows of the people who use
  their product is gone. A part they do not have is coached by questions, under the same asking rules as everywhere,
  until they can make and defend the ask: what on their roadmap cannot be decided without it; who above them decides
  it; what exactly they will ask for, in their own words; a pushback check, in which the coach puts the leader's
  objection and they defend the ask; and by when they need the answer. The coach never writes the ask for them; when
  they are stuck it explains after two or three tries and has them apply it, as everywhere. The ask is stored as an
  open question blocking the roadmap, with their ask and reason in its text, who it goes to, and by when. Coaching
  second: roadmap goals, theirs, each serving a company goal, and then items, as before. For 1.0 this changes no
  script, no save-file field and nothing on the understanding map. A goal in the opening message: asked "Goal named in
  opening message: A, note it and start intake anyway?", the owner answered "A, note then intake". The coach notes the
  goal in the person's words, says in one short sentence that it is noted, and starts intake; it does not test it,
  accept it, or decide whether it is a company goal or one of the roadmap's. The goal is tested when coaching reaches
  the roadmap goals, what they do not know about it waits until then, and the person may ask to work on it first.
- Amendment, confirmed (owner, 2026-12-21, #241; see R35), a change is made as asked, for the roadmap coach: asked to
  move two statements from the company goals to the roadmap goals, the coach reworded the goals and added item links
  and open questions of its own, and the owner said "Don't modify the template.. just move them over."; the owner
  confirmed the rule with "Yes, add #241". A change the person asks for in the save file is made as asked and no
  further: nothing is reworded, and no link, item or open question is added that they did not give.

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
- Amendment, confirmed (owner, 2026-12-21, #240), a person who asks to skip the coaching, for the roadmap coach: in
  the owner's sitting a person with a roadmap asked "Could I skip the training and get to the roadmap fixes portion,
  I'm in a hurry." The owner said "I think conversion to the roadmap format and the score is enough. After that it
  shouldn't proceed with how to fix things." and "the score should show up in the template in the readiness stuff..
  when it's populated it should be self-evident. No further action should be needed.. training should be the way to
  improve it." Asked "Is that right: page carries the score and gaps, chat gives only the link and the stop line, and
  the chat list appears only where no page can be made?", the owner answered "Yes, that's right". The coach takes
  what they brought into the save file in their words, runs the check and publishes the page, the script's output
  unchanged. Its reply lists nothing: the page's link, that its readiness and what is still missing are shown there,
  that it has stopped as asked, and that "coach me" brings the coaching back. Only where no page can be made, the
  reply shows in place of the link the script's readiness figures and its list of what is missing, as printed
  (owner, shown both, "B, with missing list"). It gives no fix and no candidate answer, and asks no question. The
  task-brief coach was not asked about and is unchanged. This is model behaviour: see `harness/behaviour/`, whose
  case covers only the reply where no page can be made.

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
- Amendment, confirmed (owner, 2026-12-20, #199), when the roadmap's pages first appear: the owner said "it didn't show
  me a dashboard.. only an outdated roadmap template" and "After the intake is finished.. that's a good time to show
  the dashboard and roadmap."; asked "'Dashboard' = home page, created and shown after intake together with the
  roadmap page?", the owner answered "Yes, home page". The roadmap coach first publishes the roadmap's page when
  intake is finished (R17): every intake part has been asked and is recorded or has its open question. Unasked,
  nothing is published before that. For a person with no home index, the coach creates it at that moment with this
  roadmap as its entry, publishes the home page by the plugin's command with its output unchanged, and shows both
  links once. A person who already has a home index is still linked to it at the start. No script changes. Asked "Page
  asked for before intake is done: A, the coach says in one line it arrives after these first parts and publishes
  nothing?", the owner answered "B, publish on request": when the person asks for the roadmap's page, during intake
  too, the coach publishes it then, the script's output unchanged, and shows the link.
- Amendment, confirmed (owner, 2026-12-21, #192), the home page at the start, for every coach: asked "Is 'the home
  page is linked when a coach starts' a decided rule for both coaches?", the owner answered "for all coaches and
  future coaches". Every coach in the plugin, and any coach added later, links the person's home page when a session
  starts, where a home index sits beside the save file. The amendment above stands for the roadmap coach: a person
  with no home index has no home page to link at the start, and theirs is created and shown when intake is finished.
  Asked "Confirm the proposed part: one-line welcome back with the link before the guide, and a first-time task-brief
  person's home page created at the end?", the owner answered "Yes, confirm" (owner, 2026-12-21, #192): the link
  comes in one line of welcome back, before the guide (R38) or, in a resumed session, before the coach's question;
  and the task-brief coach first publishes a home page for a person with none when it finishes.
- Amendment, confirmed (owner, 2026-12-21, #241), the page comes only from the template, for the roadmap coach: in
  the owner's sitting the coach set about changing the page to show what was asked, and the owner said "Don't modify
  the template.. just move them over." Asked "Add #241 to the 1.0.0 gate and confirm that rule as written?", with the
  rule stated as "the page comes only from the script filling the shipped template; the coach never edits the template
  or the page's markup; a change you ask for is made as asked and no further", the owner answered "Yes, add #241". A
  request for a look the template does not have is answered by saying the page cannot show that. The script reads the
  template only from the skill's own `assets/` and takes no template from the command line, so no other template can
  be filled; that the coach leaves the template and the page's markup alone is model behaviour. The second half of the
  rule is under R17. The task-brief coach was not asked about and is unchanged.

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
- Amendment, confirmed (owner, 2026-12-20, #199; see R38): the roadmap coach's opening guide no longer explains the
  stages. It explains Shu, Ha and Ri once, the first time a stage shows, before the map, and records that in the save
  file.
- Amendment, confirmed (owner, 2026-12-21, #192), principles: "Ideas" named two things, the roadmap's items with no
  lane (R16) and the things on this map. Shown both uses and three options, the owner answered "Let's do C." (rename
  what a person learns), then "A, principles". The things on the understanding map are called principles wherever a
  person reads them: in what a coach says, the map, the pages, the learning pages and the scripts' messages. Where
  this rule and R38, R39 and R42 say "idea" of the map, read "principle". Items with no lane stay Ideas. The save
  file's key `progress.ideas`, the score summary's fields and the names of what is sent do not change, so saved
  progress and sent scores keep their shape.
- Amendment, confirmed (owner, 2026-12-21, #146), what the task brief's page shows for a missing part: shown a row of
  the missing parts' names under the outcome, the owner answered "This is not how the roadmap page shows missing
  things.", so the brief's page follows the roadmap page's rule. A part that is ready shows nothing. A value that is
  missing reads "none recorded" in the place it would be. A part's name shows, under the section it belongs to, only
  when no empty value on the page already shows it, and a blocking question shows as the "Yes" beside it, never as a
  name. This replaces the row of ten names, each marked ready or missing. Asked whether the page keeps a closing line
  at its foot, the owner answered "leave it out". Shown the page ready and not ready, built only from the roadmap
  page's parts, the owner answered "Q1 approved"; headings, column heads and part names on it are in title case, as
  on the roadmap page.
  Shown the Outcome sentence rendered as the bold headline and as the roadmap's lighter vision text, the owner
  answered "B, lighter text".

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
- Amendment, confirmed (owner, 2026-12-20, #199), the roadmap coach's guide, replacing "plain prose, no list", the
  six questions and what the guide covers: after a real session the owner said "the introduction was extremely verbose
  and didn't clearly cover what the user should know about the project", "The sentences are too technical.. they don't
  care that a script decides the Readiness figure. They should know that the goal of this is to not only give them a
  roadmap they can stand behind but the knowledge to explain and defend it.", "I think having it broken down into a
  formatted outline is better than a paragraph.", "Going right ot this makes it easy to miss that the work has
  started. Anyway to visual distinquish it? Should we give them an opportunity to get clarification before they
  begin?" and "Yes, pause then Part 1, and also give some visual distinction between the Want to read first? line and
  the Anything you'd like to ask before we start?". The guide is a short outline of four headed blocks in this order,
  with at most six short lines under them and no technical terms (no script, readiness figure, gates, parts, Shu, Ha
  or Ri, understanding map, commands, save file). Where we're headed: a roadmap you can stand behind, and the
  knowledge to explain and defend every part of it. How we'll work: one question at a time, and the coach will not
  answer for you, because what you work out yourself is what you can defend in the room. What we'll do: start with
  what your leadership has given you, and where something is missing, work out how to ask for it; build your goals and
  the work behind them; you see your roadmap take shape on its own page from the second step on. Want to read first:
  the learning pages' link. This is the content; the coach words it each time. Then a divider, and the message's one
  question, last and alone: "Anything you'd like to ask before we start?". If they ask, the coach answers briefly and
  asks again whether to begin. The work begins in the next message under a heading, such as "Part 1: What your
  leadership has given you", then the first intake question (R17); when coaching starts, a heading such as "Part 2:
  Your goals and the work behind them". Moved out of the guide, not dropped: Shu, Ha and Ri and the map are explained
  the first time a stage shows (R36); "how am I doing", "show the map" and "resume" are mentioned when relevant and on
  the learning pages; saving in a claude.ai Project is said at the end (R46); the six questions are on the learning
  pages. Where the session cannot publish an artifact, the guide still says so in one line (#183). "how does this
  work?" still gives the guide again.
- Amendment, confirmed (owner, 2026-12-21, #192), the learning pages' link in every guide: asked "Should both coaches'
  opening guides give the learning-page link?", the owner answered "yes". The task-brief coach's guide gives the link
  to its learning page too, inside its four to six sentences; the rest of its guide is unchanged.
- Amendment, confirmed (owner, 2026-12-21, #236), looking at the folder: in the owner's sitting of 2026-12-21 the
  coach looked for its files with `ls`, which fails on a file that is not there, and the app showed a failed step
  above the guide on a first session. Asked "Confirm both amendments as written?", with this one stated as "R38:
  before its first message the coach looks at the folder with the `look` command, which never fails on a missing
  file.", the owner answered "Yes, confirm both". Before its first message, where it can run commands, the coach sees
  what the folder holds with the `look` command of `plugin/scripts/home_index.py`, which names the home index and
  every save file and exits 0 when it finds none. The command's exit status is enforced by its unit tests; that the
  coach uses it is model behaviour.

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
- Amendment, confirmed (owner, 2026-12-21, #223), saving in a claude.ai Project: in the owner's sitting of 2026-12-21
  the coach said to replace a save file that was not there, and "resume" then found nothing; the owner said "The
  instructions for that should have been more clear in the message". After the save file was added, "resume" gave no
  home page link, because the home index was never handed over. Asked "Pull #223 into 1.0, with the save step handing
  over both files and the plain download-and-add wording?", the owner answered "Yes". In a claude.ai Project the coach
  tells a first save from a later one by whether it read a save file from the Project's knowledge this session, and
  what it says is steps, not one line. A first save: "I've saved your progress in `roadmap.save.json`. To keep it:
  1. Download the file below. 2. Open this Project's page and add the file to the Project's knowledge. Next time, start
  a new chat in this Project and say "resume"." A later save: "I've saved your progress in `roadmap.save.json`.
  Download it and replace the one in this Project's knowledge, so "resume" picks up from here." Each coach names its
  own save file. When a home index exists, the coach hands over `home.index.json` with the save file and the same steps
  name both: each is added when the coach did not read it from the Project's knowledge this session, and replaced when
  it did. Claude Code and a chat outside a Project are unchanged.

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
- Amendment, confirmed (owner, 2026-12-21, #228), write before saying: in the behaviour run of 2026-12-21 the
  task-brief coach said a "no" was recorded while the save file still held `not asked`. Asked "Confirm both amendments
  as written?", with this one stated as "R44: the coach writes your yes or no into the save file first, and only then
  says it is recorded.", the owner answered "Yes, confirm both". The coach writes the answer into the save file first
  and only then says it is recorded, in a resumed session too. Both coaches' `SKILL.md` say it in the same words.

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
  passes. This is model behaviour: unit tests cannot cover it. See `harness/behaviour/`.
- Verified (owner's test, 2026-12-21, #129): with plugin v0.32.0, in a claude.ai Project, a new chat read the save
  file from the Project's knowledge on "resume" with nothing attached.
- Amendment, confirmed (owner, 2026-12-20, #199; see R38): the roadmap coach says this at the end of the session, with
  the line on what to do with the save file (R40), not in the opening guide.
