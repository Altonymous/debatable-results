# Requirements

Numbered product rules. Code that implements a rule cites its number.

## Where a rule lives

The file gives a rule's scope; its number is its id.

| File | Rules for |
|---|---|
| [plugin.md](plugin.md) | the whole plugin and every coach in it |
| [roadmap.md](roadmap.md) | the roadmap coach |
| [prd.md](prd.md) | the PRD coach |
| [task-brief.md](task-brief.md) | the task-brief coach |

Each coach `plugin/skills/<name>-coach/` has its own file, `<name>.md`. Its readiness script and gates page may cite
only rules in `plugin.md` and in that file (`scripts/requirement-scope`).

Numbers are unique across all the files and are never reused or changed when a rule moves between them. This index
holds no rule.

## How a rule gets added

A rule is **confirmed** when the owner stated it. A rule is **proposed** when the builder wrote it and the owner has not
yet said yes. A proposed rule is not a rule: it is the builder's best reading, kept visible so it can be confirmed,
changed or struck. Do not turn a remark from a conversation into a confirmed rule; add it as proposed and ask.

A new rule takes the next number after the highest in any file, goes in the file for its scope, and has a status line.

A pull request that changes these files states its decision and what enforces it (`scripts/pr-body` P05).
