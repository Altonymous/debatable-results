# Project roadmap, built from the GitHub milestones and issues (trial)

> **Draft, not ready to publish.** The gaps are listed at the end.

**Owner:** the owner  
**Next review:** not set

## Goal

1 of 3 first users shows an increase in mastery above their baseline, scored by the skill during their sessions, by 1 Jan 2027.

- **Metric:** First users whose mastery rose above their own baseline
- **Measured by:** not set
- **Baseline:** not set
- **Target:** 1 first users of 3
- **Deadline:** 2027-01-01

## Now

### A. Roadmap coach 1.0

- **Problem:** A product manager cannot install the roadmap coach today: the repository is private, cannot go public as it stands because a closed pull request keeps a private term reachable, and no install route has been tried end to end.
- **Moves the goal by:** Without a way to install the coach and gather users' mastery scores, the goal cannot be measured: users' mastery scores never reach the owner.
- **Approach:** The first public release: anyone can install the plugin and build a roadmap with a coach that opens with a guide, shows a Shu Ha Ri map and a readiness line, keeps one save file and can send scores to the person's own Grafana; behaviour verified before release; licence, icon, clean history, known faults fixed. Published from a fresh repository that takes this name.
- **When:** 2026-12-21 (fixed: not set)
- **Waiting on:** owner (not recorded), by no date: Roadmap coach 1.0: what are engineering's low and high estimates, in the capacity unit?
- **Waiting on:** owner (not recorded), by no date: Roadmap coach 1.0: what number shows it succeeded, what is it today, and what should it reach?
- **Waiting on:** owner (not recorded), by no date: Roadmap coach 1.0: how sure is the team that the problem is real (low, medium or high)?
- **Waiting on:** owner (not recorded), by no date: Roadmap coach 1.0: which of the value, usability, feasibility and viability risks are addressed or accepted, and how?
- **Waiting on:** owner (not recorded), by no date: Roadmap coach 1.0: who answers for it?
- **Waiting on:** owner (not recorded), by no date: Roadmap coach 1.0: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure?

### B. PRD coach 1.0

- **Problem:** not stated
- **Moves the goal by:** not stated
- **Approach:** A third coach that turns a roadmap item into a PRD an engineering team can build from, with its own readiness script and the same guide, map, save file and scores; proven by its own cases before it ships (#9, decision 0005).
- **When:** 2026-12-23 (fixed: not set)
- **Waiting on:** owner (not recorded), by no date: PRD coach 1.0: who is stuck today without it, and what does it cost them?
- **Waiting on:** owner (not recorded), by no date: PRD coach 1.0: how would it move the number of first users whose mastery rose?
- **Waiting on:** owner (not recorded), by no date: PRD coach 1.0: what are engineering's low and high estimates, in the capacity unit?
- **Waiting on:** owner (not recorded), by no date: PRD coach 1.0: what number shows it succeeded, what is it today, and what should it reach?
- **Waiting on:** owner (not recorded), by no date: PRD coach 1.0: how sure is the team that the problem is real (low, medium or high)?
- **Waiting on:** owner (not recorded), by no date: PRD coach 1.0: which of the value, usability, feasibility and viability risks are addressed or accepted, and how?
- **Waiting on:** owner (not recorded), by no date: PRD coach 1.0: who answers for it?
- **Waiting on:** owner (not recorded), by no date: PRD coach 1.0: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure?
- **Waiting on:** owner (not recorded), by no date: PRD coach 1.0: what has anyone seen that says the problem is real?

### C. Task-brief coach proven

- **Problem:** Nobody has handed real work to an agent through the task-brief coach, and its R37 case has no repository to search, so a coach that answers from the person's repository instead of questioning them would pass unnoticed.
- **Moves the goal by:** not stated
- **Approach:** Amend R37 to the owner's wording (read the repository only to question conflicts), say the same in the task-brief SKILL.md, and add behaviour cases with a real repository in the scaffold, then run the coach's behaviour cases (#104).
- **When:** 2026-12-24 (fixed: not set)
- **Waiting on:** owner (not recorded), by no date: Task-brief coach proven: how would it move the number of first users whose mastery rose?
- **Waiting on:** owner (not recorded), by no date: Task-brief coach proven: what are engineering's low and high estimates, in the capacity unit?
- **Waiting on:** owner (not recorded), by no date: Task-brief coach proven: what number shows it succeeded, what is it today, and what should it reach?
- **Waiting on:** owner (not recorded), by no date: Task-brief coach proven: how sure is the team that the problem is real (low, medium or high)?
- **Waiting on:** owner (not recorded), by no date: Task-brief coach proven: which of the value, usability, feasibility and viability risks are addressed or accepted, and how?
- **Waiting on:** owner (not recorded), by no date: Task-brief coach proven: who answers for it?
- **Waiting on:** owner (not recorded), by no date: Task-brief coach proven: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure?

### D. Checks and harness

- **Problem:** The owner cannot rely on the checks to stop a bad coach change: a coach could lecture after one weak answer and no case would notice, a red tests job does not say which check broke, and an agent in auto mode can edit a check without the owner approving it.
- **Moves the goal by:** not stated
- **Approach:** Every coach change verified automatically: multi-turn cases, behaviour-cases as its own CI job, faults isolated per check, and check edits always stop for the owner (#63, #76, #77, #86).
- **When:** 2026-12-27 (fixed: not set)
- **Waiting on:** owner (not recorded), by no date: Checks and harness: how would it move the number of first users whose mastery rose?
- **Waiting on:** owner (not recorded), by no date: Checks and harness: what are engineering's low and high estimates, in the capacity unit?
- **Waiting on:** owner (not recorded), by no date: Checks and harness: what number shows it succeeded, what is it today, and what should it reach?
- **Waiting on:** owner (not recorded), by no date: Checks and harness: how sure is the team that the problem is real (low, medium or high)?
- **Waiting on:** owner (not recorded), by no date: Checks and harness: which of the value, usability, feasibility and viability risks are addressed or accepted, and how?
- **Waiting on:** owner (not recorded), by no date: Checks and harness: who answers for it?
- **Waiting on:** owner (not recorded), by no date: Checks and harness: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure?

### E. Linked documents

- **Problem:** A PRD's link to its roadmap item is a field nothing verifies, so a document that serves nothing upstream goes unnoticed.
- **Moves the goal by:** not stated
- **Approach:** The coaches work as a chain: ids carry from a roadmap item to its PRD and task briefs, and checks follow ids from one document to the next (#17).
- **When:** 2027-01-03 (fixed: not set)
- **Waiting on:** owner (not recorded), by no date: Linked documents: how would it move the number of first users whose mastery rose?
- **Waiting on:** owner (not recorded), by no date: Linked documents: what are engineering's low and high estimates, in the capacity unit?
- **Waiting on:** owner (not recorded), by no date: Linked documents: what number shows it succeeded, what is it today, and what should it reach?
- **Waiting on:** owner (not recorded), by no date: Linked documents: how sure is the team that the problem is real (low, medium or high)?
- **Waiting on:** owner (not recorded), by no date: Linked documents: which of the value, usability, feasibility and viability risks are addressed or accepted, and how?
- **Waiting on:** owner (not recorded), by no date: Linked documents: who answers for it?
- **Waiting on:** owner (not recorded), by no date: Linked documents: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure?
- **Waiting on:** owner (not recorded), by no date: Linked documents: what has anyone seen that says the problem is real?

## Later

### F. Later: more coaches and telemetry of our own

- **Problem:** not stated
- **Moves the goal by:** not stated
- **Approach:** Test-plan, RFC, project-instructions, decision-record and retrospective coaches, coaches for other roles, and optional telemetry of our own with consent (#25 to #30, #125).
- **Waiting on:** owner (not recorded), by no date: Later: who is stuck today without these coaches and telemetry, and what does it cost them?
- **Waiting on:** owner (not recorded), by no date: Later: how would it move the number of first users whose mastery rose?

## Not doing

- **Real sessions with real users as a milestone (the real-session part of the first test round):** Milestones track what we build; real users trying a coach is not a milestone (#10, owner decision 2026-12-20).

## Open questions

- Where does the owner read the goal's number? Scores go only to each person's own destination; the plugin has none of its own (#124, R43). (owner: owner (not recorded), due: no date, blocks: roadmap)
- How many first users are above their mastery baseline today? (owner: owner (not recorded), due: no date, blocks: roadmap)
- Is #124's first-users goal still the roadmap's goal, now that real-user sessions are not a milestone (#10)? (owner: owner (not recorded), due: no date, blocks: roadmap)
- When is this roadmap next reviewed? (owner: owner (not recorded), due: no date, blocks: roadmap)
- How much engineering time is there before the goal's deadline, and in what unit? (owner: owner (not recorded), due: no date, blocks: roadmap)
- What share of that time is held for unplanned work? (owner: owner (not recorded), due: no date, blocks: roadmap)
- Roadmap coach 1.0: what are engineering's low and high estimates, in the capacity unit? (owner: owner (not recorded), due: no date, blocks: A)
- Roadmap coach 1.0: what number shows it succeeded, what is it today, and what should it reach? (owner: owner (not recorded), due: no date, blocks: A)
- Roadmap coach 1.0: how sure is the team that the problem is real (low, medium or high)? (owner: owner (not recorded), due: no date, blocks: A)
- Roadmap coach 1.0: which of the value, usability, feasibility and viability risks are addressed or accepted, and how? (owner: owner (not recorded), due: no date, blocks: A)
- Roadmap coach 1.0: who answers for it? (owner: owner (not recorded), due: no date, blocks: A)
- Roadmap coach 1.0: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure? (owner: owner (not recorded), due: no date, blocks: A)
- PRD coach 1.0: who is stuck today without it, and what does it cost them? (owner: owner (not recorded), due: no date, blocks: B)
- PRD coach 1.0: how would it move the number of first users whose mastery rose? (owner: owner (not recorded), due: no date, blocks: B)
- PRD coach 1.0: what are engineering's low and high estimates, in the capacity unit? (owner: owner (not recorded), due: no date, blocks: B)
- PRD coach 1.0: what number shows it succeeded, what is it today, and what should it reach? (owner: owner (not recorded), due: no date, blocks: B)
- PRD coach 1.0: how sure is the team that the problem is real (low, medium or high)? (owner: owner (not recorded), due: no date, blocks: B)
- PRD coach 1.0: which of the value, usability, feasibility and viability risks are addressed or accepted, and how? (owner: owner (not recorded), due: no date, blocks: B)
- PRD coach 1.0: who answers for it? (owner: owner (not recorded), due: no date, blocks: B)
- PRD coach 1.0: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure? (owner: owner (not recorded), due: no date, blocks: B)
- PRD coach 1.0: what has anyone seen that says the problem is real? (owner: owner (not recorded), due: no date, blocks: B)
- Task-brief coach proven: how would it move the number of first users whose mastery rose? (owner: owner (not recorded), due: no date, blocks: C)
- Task-brief coach proven: what are engineering's low and high estimates, in the capacity unit? (owner: owner (not recorded), due: no date, blocks: C)
- Task-brief coach proven: what number shows it succeeded, what is it today, and what should it reach? (owner: owner (not recorded), due: no date, blocks: C)
- Task-brief coach proven: how sure is the team that the problem is real (low, medium or high)? (owner: owner (not recorded), due: no date, blocks: C)
- Task-brief coach proven: which of the value, usability, feasibility and viability risks are addressed or accepted, and how? (owner: owner (not recorded), due: no date, blocks: C)
- Task-brief coach proven: who answers for it? (owner: owner (not recorded), due: no date, blocks: C)
- Task-brief coach proven: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure? (owner: owner (not recorded), due: no date, blocks: C)
- Checks and harness: how would it move the number of first users whose mastery rose? (owner: owner (not recorded), due: no date, blocks: D)
- Checks and harness: what are engineering's low and high estimates, in the capacity unit? (owner: owner (not recorded), due: no date, blocks: D)
- Checks and harness: what number shows it succeeded, what is it today, and what should it reach? (owner: owner (not recorded), due: no date, blocks: D)
- Checks and harness: how sure is the team that the problem is real (low, medium or high)? (owner: owner (not recorded), due: no date, blocks: D)
- Checks and harness: which of the value, usability, feasibility and viability risks are addressed or accepted, and how? (owner: owner (not recorded), due: no date, blocks: D)
- Checks and harness: who answers for it? (owner: owner (not recorded), due: no date, blocks: D)
- Checks and harness: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure? (owner: owner (not recorded), due: no date, blocks: D)
- Linked documents: how would it move the number of first users whose mastery rose? (owner: owner (not recorded), due: no date, blocks: E)
- Linked documents: what are engineering's low and high estimates, in the capacity unit? (owner: owner (not recorded), due: no date, blocks: E)
- Linked documents: what number shows it succeeded, what is it today, and what should it reach? (owner: owner (not recorded), due: no date, blocks: E)
- Linked documents: how sure is the team that the problem is real (low, medium or high)? (owner: owner (not recorded), due: no date, blocks: E)
- Linked documents: which of the value, usability, feasibility and viability risks are addressed or accepted, and how? (owner: owner (not recorded), due: no date, blocks: E)
- Linked documents: who answers for it? (owner: owner (not recorded), due: no date, blocks: E)
- Linked documents: is the milestone's due date fixed by something outside the team, and if not, what are the earliest and latest dates and how sure? (owner: owner (not recorded), due: no date, blocks: E)
- Linked documents: what has anyone seen that says the problem is real? (owner: owner (not recorded), due: no date, blocks: E)
- Later: who is stuck today without these coaches and telemetry, and what does it cost them? (owner: owner (not recorded), due: no date, blocks: F)
- Later: how would it move the number of first users whose mastery rose? (owner: owner (not recorded), due: no date, blocks: F)

## Gaps to close before publishing

- Roadmap: The goal is missing a baseline number, how it is measured
- Roadmap: The roadmap is missing a review date (YYYY-MM-DD)
- Roadmap: Capacity needs the amount available, its unit, and the buffer held for unplanned work (percent)
- Roadmap: An open question is missing a due date (YYYY-MM-DD)
- A: Needs a low and high estimate with a unit
- A: The success metric is missing a metric name, a baseline number, a target number, how it is measured
- A: No stated confidence (low, medium or high)
- A: Risk not addressed (needs a status and a note saying how): value, usability, feasibility, viability
- A: No named owner
- A: A hard date needs the date and the outside commitment that fixes it
- B: The problem statement is missing or too short to say who has the problem and what it costs them (0 words)
- B: Does not say how solving this moves the goal metric
- B: Needs a low and high estimate with a unit
- B: The success metric is missing a metric name, a baseline number, a target number, how it is measured
- B: No evidence that the problem is real
- B: Risk not addressed (needs a status and a note saying how): value, usability, feasibility, viability
- B: No named owner
- B: A hard date needs the date and the outside commitment that fixes it
- C: Does not say how solving this moves the goal metric
- C: Needs a low and high estimate with a unit
- C: The success metric is missing a metric name, a baseline number, a target number, how it is measured
- C: No stated confidence (low, medium or high)
- C: Risk not addressed (needs a status and a note saying how): value, usability, feasibility, viability
- C: No named owner
- C: A hard date needs the date and the outside commitment that fixes it
- D: Does not say how solving this moves the goal metric
- D: Needs a low and high estimate with a unit
- D: The success metric is missing a metric name, a baseline number, a target number, how it is measured
- D: No stated confidence (low, medium or high)
- D: Risk not addressed (needs a status and a note saying how): value, usability, feasibility, viability
- D: No named owner
- D: A hard date needs the date and the outside commitment that fixes it
- E: Does not say how solving this moves the goal metric
- E: Needs a low and high estimate with a unit
- E: The success metric is missing a metric name, a baseline number, a target number, how it is measured
- E: No evidence that the problem is real
- E: Risk not addressed (needs a status and a note saying how): value, usability, feasibility, viability
- E: No named owner
- E: A hard date needs the date and the outside commitment that fixes it
- F: The problem statement is missing or too short to say who has the problem and what it costs them (0 words)
- F: Does not say how solving this moves the goal metric
