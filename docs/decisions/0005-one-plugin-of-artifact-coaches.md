# 0005 One plugin of artifact coaches; roadmap and PRD first

Date: 2026-12-19

## Context

The roadmap coach pairs an interview with a script that decides readiness (decision 0001). The owner wants the same
method applied to the other documents that shape what an agent builds, starting with a PRD, and later an RFC, a test
plan and others, so that people get better results from agentic development.

Agents build what the artifacts say, faster than a team can correct them. The artifact is now the limit on the result.

## Options considered

1. A separate repository and plugin per document.
2. One plugin that holds every coach, each a skill of its own under `plugin/skills/`.
3. One large skill that covers every document.

## Choice

Option 2. Each coach is its own skill with its own script, gates page and harness cases, built and checked by the
rules already in this repository. Option 3 was rejected because a skill that loads every document's rules at once
spends context on rules the person is not using, and one script judging every document cannot be tested gate by gate.

Order of work, set by the owner on 2026-12-19:

1. The first test round covers the roadmap coach and the PRD coach together.
2. Checks that follow ids from one document to the next (roadmap item to requirement to design to test) come after
   that round, not before.

Requirement R18 records this. Requirements R19 to R24 propose what a PRD is judged on; they are proposals until the
owner confirms them, and no script implements them yet.

## What was given up

- A PRD cannot yet be checked against the roadmap item it came from. Until the chain check exists, the link is a field
  the person fills in and nothing verifies.
- The plugin and repository are named for the roadmap coach. A broader name is a later decision; the name is kept out
  of identifiers so the change is cheap.
- The harness finds the readiness script by a fixed file name. A second skill needs the harness and the criteria tests
  to work per skill, which is the first piece of work for the PRD coach.
