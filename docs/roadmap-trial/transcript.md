# Trial: the project's own roadmap, answered only from GitHub

The roadmap coach (`plugin/skills/roadmap/SKILL.md` on main at c39afbd) was run on this project with one session
playing both sides. The coach asked its questions by its own rules. Every answer came only from what the repository
records: milestones (`gh api 'repos/<owner>/<repo>/milestones?state=all'`), issues with their comments, `docs/requirements/` and the README,
read on 2026-12-20. Where the records hold no answer, the answer is "not recorded", the field stays empty, and an open
question is filed with owner "owner (not recorded)" and no due date (R17). The coach also ran its learning checks
(`references/learning.md`), answered the same way: a stage moves only when a check was asked and the record's words
pass it. A check the records cannot answer earns nothing and drops nothing.

Files: `roadmap.save.json` (the save file), `roadmap.md` (the script's `render` output, unchanged), `roadmap.html`
(the same page as full-width HTML).

## At the start

The save file started from the script's `template`. Its first check and the baseline score:

```
ready: ██░░░░░░░░ 25%
baseline: readiness 25%, understanding 0% (2026-12-20)
```

An empty roadmap scores 25% because the gates about open questions, dependencies and not-doing pass when there is
nothing to judge.

```
Roadmap ideas                        overall: ░░░░░░░░░░ 0%
  1 What change are you after?                  not met yet
  2 How will you know it happened?              not met yet
  3 What tells you it is a real problem?        not met yet
  4 What do you do first?                       not met yet
  5 How big is each piece?                      not met yet
  6 How sure are you about when?                not met yet
```

## Opening guide

The coach gave its opening guide (R38): one question at a time, no answers supplied, the bundled script judges
readiness, the six questions a good roadmap answers, the understanding map with Shu, Ha and Ri, and the commands
"how am I doing", "show the map" and "resume".

## Goal

| # | Coach asked | Answer | Source |
|---|---|---|---|
| 1 | What do you already know about the people who use your product? | Only the author has dry-run the skills; no product manager has used the roadmap coach and no one has handed real work to an agent through the task-brief coach. | #10 |
| 2 | What should be different for them by the time this period ends? | 1 of 3 first users shows an increase in mastery above their baseline, scored by the skill during their sessions, by 1 Jan 2027. | #124 (the owner's roadmap of 2026-12-20, quoted there) |
| 3 | Suppose the coach ships and nothing changes for those first users. What would tell you that? | Mastery scored by the skill during their sessions; the save file keeps a baseline and every score. | #124, R39, R41 |
| 4 | Where do you read that number? | Not recorded. Scores go only to each person's own destination; the plugin has no destination of its own, so nothing says where the owner reads them. | #124 (owner decision), R43, #128 |
| 5 | Who will find out where you read it? | Not recorded. | none |
| 6 | By when? | Not recorded. | none |
| 7 | How many first users are above their baseline today? | Not recorded. #10 says no product manager has used the coach, but no record states a number. | #10 |
| 8 | Who are the three first users? | Not recorded. The real-session part of the test round was dropped from the milestones. | #10 (owner decision, 2026-12-20) |
| 9 | By when should the goal be reached? | 1 Jan 2027. | #124 |

Filed: goal statement, metric name, target 1, unit "first users of 3", deadline 2027-01-01. Empty: baseline, how
it is measured. Open questions on both, and on whether this is still the goal.

## Candidates

| # | Coach asked | Answer | Source |
|---|---|---|---|
| 10 | What are you considering doing? | Six open milestones: Roadmap coach 1.0, PRD coach 1.0, Task-brief coach proven, Checks and harness, Linked documents, Later. First versioned release, Task-brief coach and Public release are closed. | milestones #8, #6, #9, #3, #5, #7; #1, #2, #4 |

Filed as items A to F in that order.

## A. Roadmap coach 1.0 (milestone #8)

| # | Coach asked | Answer | Source |
|---|---|---|---|
| 11 | Who is stuck today without it? | A product manager cannot install the coach: the repository is private, it cannot go public as it stands because a closed pull request keeps a private term reachable, and no install route has been tried end to end. | #11, #12, #127, #132 |
| 12 | What does that cost them? | They cannot use it; for the owner, users' mastery scores never reach them, so the goal cannot be measured. | #124, #128 |
| 13 | How would fixing it show up in the number of first users whose mastery rose? | Without a way to install and to gather scores, the goal cannot be measured at all. | #124 |
| 14 | What have you seen that says the problem is real? | Second behaviour round: 13 of 19 cases pass all 3 runs with the plugin. presses-on-a-vague-goal passes 0 of 3 (#107). No install route tried (#11). Private term reachable through a pull-request ref (#12, #127). | #10, #107, #11, #12 |
| 15 | How sure are you? | Not recorded. | none |
| 16 | How do you expect to solve it? | The milestone's description, plus publishing from a fresh repository that takes this name. | #8, #132 |
| 17 | How soon do you want it worked on? | Due 2026-12-21, step 3 of 8. Filed under Now. | milestone #8 |
| 18 | Is that date fixed by something outside the team? | Not recorded. No reason for the date is written down. | none |
| 19 | What are the earliest and latest dates you would expect? | Not recorded. | none |
| 20 | Who will build it? | Not recorded. | none |
| 21 | What has engineering estimated it at? | Not recorded. No issue carries an estimate. | none |
| 22 | What number would show this piece worked? | Not recorded. Done-when lists exist (#10, #107, #127, #128, #129, #130, #132) but none gives a baseline and target. | none |
| 23 | What tells you people will want it? | Nothing yet: no product manager has used it. The real sessions were dropped from the milestones. | #10 |
| 24 | What would happen if someone could not work out how to use it? | Not recorded. | none |
| 25 | Has engineering reviewed whether it can be built in the time? | Not recorded. Known unknowns: Grafana Cloud with JSON (#128), a claude.ai Project resume (#129), the script in claude.ai's sandbox (#11). | #128, #129, #11 |
| 26 | What would stop this working for the business? | No licence (#12), no trademark search (#14), main unprotected (#15), history not scanned (#127). None marked addressed or accepted. | #12, #14, #15, #127 |

Filed with each risk's note and no status.

## B. PRD coach 1.0 (milestone #6)

| # | Coach asked | Answer | Source |
|---|---|---|---|
| 27 | Who is stuck today without a PRD coach? | Not recorded. #9 says only what to build. | #9 |
| 28 | How would it move the number of first users whose mastery rose? | Not recorded. | none |
| 29 | What have you seen that says the problem is real? | Not recorded. R19 to R24 are confirmed and wait for it, which is a decision, not evidence. | #9, `docs/requirements/prd.md` |
| 30 | How do you expect to solve it? | The milestone's description. | #6, #9 |
| 31 | How soon? | Due 2026-12-23, step 4 of 8. Filed under Now. | milestone #6 |
| 32 to 37 | Outside date, earliest and latest, owner, estimate, success number, confidence, the four risks | Not recorded. | none |

## C. Task-brief coach proven (milestone #9)

| # | Coach asked | Answer | Source |
|---|---|---|---|
| 38 | Who is stuck today? | No one has handed real work to an agent through the task-brief coach, and its R37 case has no repository, so a coach that answers from the person's repository would pass unnoticed. | #10, #104 |
| 39 | How would it move the number of first users whose mastery rose? | Not recorded. | none |
| 40 | What have you seen? | brief-records-an-unknown-command passed but is weak for R37: no repository to search. | #10, #104 |
| 41 | How do you expect to solve it? | #104's proposal: amend R37, match the SKILL.md, add cases with a real repository. | #104 |
| 42 | How soon? | Due 2026-12-24, step 5 of 8. Filed under Now. | milestone #9 |
| 43 to 48 | Outside date, earliest and latest, owner, estimate, success number, confidence, the four risks | Not recorded. | none |

## D. Checks and harness (milestone #3)

| # | Coach asked | Answer | Source |
|---|---|---|---|
| 49 | Who is stuck today? | The owner: a coach could lecture after one weak answer unnoticed, a red tests job does not say which check broke, and an auto-mode agent can edit a check without approval. | #63, #76, #86 |
| 50 | How would it move the number of first users whose mastery rose? | Not recorded. | none |
| 51 | What have you seen? | Double failures on the #13 throwaways (#76); a B03 fault with no behaviour-cases job (#77); auto-mode edits under `scripts/` with no prompt (#86). | #76, #77, #86 |
| 52 | How do you expect to solve it? | The milestone's description. | #3 |
| 53 | What must finish first? | Multi-turn cases depend on #10 and on the evaluator supporting them. | #63 |
| 54 | How soon? | Due 2026-12-27, step 6 of 8. Filed under Now. | milestone #3 |
| 55 to 60 | Outside date, earliest and latest, owner, estimate, success number, confidence, the four risks | Not recorded, apart from #63's feasibility note. | #63 |

## E. Linked documents (milestone #5)

| # | Coach asked | Answer | Source |
|---|---|---|---|
| 61 | Who is stuck today? | A PRD's link to its roadmap item is a field nothing verifies. Who that hurts is not recorded. | #17 |
| 62 | How would it move the number of first users whose mastery rose? | Not recorded. | none |
| 63 | What have you seen? | Not recorded. | none |
| 64 | What must finish first? | The first test round. | #17 |
| 65 | How soon? | Due 2027-01-03, step 7 of 8, two days after the goal's deadline. Filed under Now. | milestone #5 |
| 66 to 71 | Outside date, earliest and latest, owner, estimate, success number, confidence, the four risks | Not recorded. | none |

## F. Later (milestone #7)

| # | Coach asked | Answer | Source |
|---|---|---|---|
| 72 | Who is stuck today without these? | Not recorded for the milestone. #125 alone names one: a person with no telemetry stack, or the owner wanting scores across all users. | #125 |
| 73 | How would it move the number of first users whose mastery rose? | Not recorded. | none |
| 74 | How soon? | Nothing starts until earlier steps are done or the owner moves it up. Filed under Later with no date, although the milestone is due 2027-12-31. | milestone #7 |

## The whole roadmap

| # | Coach asked | Answer | Source |
|---|---|---|---|
| 75 | How much engineering time does the team have before 1 Jan? | Not recorded. | none |
| 76 | How much of it goes to unplanned work? | Not recorded. | none |
| 77 | What did you decide not to do, and why? | Real sessions with real users as a milestone: milestones track what we build, and real users trying a coach is not a milestone. | #10 (owner decision, 2026-12-20) |
| 78 | Who answers for this roadmap? | The owner: every scope and milestone decision on record is the owner's. | #10, #124, #132 |
| 79 | When will you next look at it? | Not recorded. | none |
| 80 | For each gap, who will close it? | Not recorded for any. Each is filed as "owner (not recorded)". | none |
| 81 | By when? | Not recorded for any. | none |
| 82 | Where should the page go? | `docs/roadmap-trial/roadmap.md`, beside the save file. | the brief for this trial |

Score not sent: the plugin's sending hook did not run, and nobody was asked to consent (R44). `progress.sending` stays
"not asked".

## Learning checks

Asked during the session at the point named, each as one question. "After Q" refers to the tables above.

| Check | After | Idea | Kind | Coach asked | Answer from the records | Source | Result |
|---|---|---|---|---|---|---|---|
| L1 | Q2 | Outcome | Own words | In your words, what is the difference between the milestones being done and your goal being reached? | "Milestones track what we build, so … real users trying a coach is not a milestone." The goal is a change in first users' mastery. | #10 (owner, 2026-12-20), #124 | Pass: tells what is built from what users do, in their own case. **Outcome: Shu** |
| L2 | Q9 | Outcome | What-if | Suppose every Now milestone ships by 3 Jan and no first user's mastery rises. Did this roadmap work? | Not recorded. | none | No answer: no change |
| L3 | Q9 | Goal | Own words | Why does it matter where the number is read? | Without a way to gather and consolidate the scores, the goal cannot be measured; if Grafana refuses the summaries, the owner's goal cannot be measured. | #124, #128 | Pass: says why a goal needs a place it is read, applied to their own goal. **Goal: Shu** |
| L4 | Q9 | Goal | Pushback | Each person's save file already keeps their baseline and every score. Isn't that enough? | No: the save file keeps the baseline in the person's own file only, so users' mastery scores never reach the owner. | #124 | Pass: defended under pushback. **Goal: Ha** |
| L5 | Q78 | Goal | Contradiction | You said the scores must reach you, and that they go only to each person's own destination. Which holds? | Not recorded. | #124, R43 | No answer: no change. Left open in `progress.notes` |
| L6 | Q14 | Evidence | Own words | What makes the behaviour rounds evidence rather than an opinion? | One run per arm is below the floor of three for a result that means something, so each verdict was one sample; the second round ran each case 3 times. | #10 | Pass: tells weak evidence from stronger, in their own case. **Evidence: Shu** |
| L7 | Q23 | Evidence | Pushback | Thirteen of nineteen cases pass. Doesn't that show the coach works for a product manager? | No: only the author has dry-run the skills; no product manager has used the roadmap coach, and a fault would go unnoticed until a real user met it. | #10 | Pass: defended; cases are not real use. **Evidence: Ha** |
| L8 | Q13 | Prioritising | Own words | Why should sending scores come with this release rather than later? | Without a way to gather the scores, the goal cannot be measured, so it must launch with the roadmap coach. | #124 | Pass: judges an item by what it does for the goal. **Prioritising: Shu** |
| L9 | Q28 | Prioritising | Pushback | The PRD coach is due before the goal's deadline. What does it do for first users' mastery? | Not recorded. | none | No answer: no change |
| L10 | Q21 | Sizing | Own words | Why should a size come from the people who build it? | Not recorded. | none | No answer: **Sizing: not yet** (met, unchecked) |
| L11 | Q74 | Horizons | Own words | Why might work further out carry less precision about when? | Not recorded. The Later milestone says nothing starts until earlier steps are done, which is about order, and it carries a date. | #7 | No pass: **Horizons: not yet** (met, unchecked) |

No idea reached Ri: that needs the person to use an idea unprompted during the session, and records cannot.

## At the end

```
Roadmap ideas                        overall: ███░░░░░░░ 33%
  1 Outcome, not output            [███░░░░░░]  Shu
  2 A measurable goal              [██████░░░]  Ha
  3 Evidence                       [██████░░░]  Ha
  4 Prioritising against the goal  [███░░░░░░]  Shu
  5 Sizing with engineering        [░░░░░░░░░]  not yet   <- current focus
  6 Horizons and confidence        [░░░░░░░░░]  not yet
```

## Check

`roadmap_check.py check roadmap.save.json`, exit 1:

```
Roadmap: Project roadmap, built from the GitHub milestones and issues (trial)
ready: ███░░░░░░░ 27%
------------------------------------------------------------------
Goal and roadmap                     [█████░░░░░] 4/8
A  Roadmap coach 1.0           now   [███░░░░░░░] 3/9  ready for: later
B  PRD coach 1.0               now   [█░░░░░░░░░] 1/9  ready for: none
C  Task-brief coach proven     now   [██░░░░░░░░] 2/9  ready for: none
D  Checks and harness          now   [██░░░░░░░░] 2/9  ready for: none
E  Linked documents            now   [██░░░░░░░░] 2/9  ready for: none
F  Later: more coaches and tel later [███░░░░░░░] 1/3  ready for: none
------------------------------------------------------------------
NOT READY TO PUBLISH: 41 gate(s) fail
```

The failing gates and the open questions are in the full output, and in `roadmap.md`.

`roadmap_check.py score roadmap.save.json`:

```
baseline: readiness 25%, understanding 0% (2026-12-20)
now:      readiness 27%, understanding 33% (2026-12-20)
```

## Where the records contradict each other

1. **The goal is about first users, but no milestone gets anyone using a coach.** #124 sets the goal on three first
   users' mastery, and #128 calls it "the owner's goal for First users". The owner's decision on #10 (2026-12-20)
   took real users out of the milestones.
2. **"First users" is still named as a milestone that no longer exists.** Milestone #4 says it was "merged into First
   users", and #132 says "the first public release (milestone First users)". There is no milestone of that name now;
   the release is Roadmap coach 1.0.
3. **Scores go to each person, but the goal needs them to reach the owner.** #124's problem says scores must reach the
   owner. Its decision, R43 and milestone #8 send them only to the person's own destination, with none of the
   plugin's own. Yet #128 says the owner's goal cannot be measured if Grafana refuses JSON.
4. **Linked documents is due after the goal's deadline.** Milestone #5 is due 2027-01-03; the goal is due
   2027-01-01.
5. **Later has a date.** Milestone #7 is due 2027-12-31, while its own description, and the coach's Later horizon,
   carry no date.
6. **Labels disagree with milestones.** #14 (trademark search) and #16 (icon) are labelled `later` ("Planned, not
   next") but sit in Roadmap coach 1.0, due 2026-12-21. Milestone #8's description includes the icon. `next`
   ("Planned next") is on #10, #11 and #12 in step 3 and on #9 in step 4.
7. **#10's body and its last comment disagree.** The title and done-when still require a real session per coach. The
   owner's comment drops the real sessions and adds a rule to run the behaviour cases on every release with a
   spending cap, which the body does not state.
8. **The README says the behaviour cases have never run.** Its trust table says they are "written but not yet run
   (#10)". #10 records two full rounds, 2026-12-19.
