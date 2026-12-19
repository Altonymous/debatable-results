# 0009 Project state lives in GitHub issues; pull requests are squash-merged

Date: 2026-12-19

## Context

`docs/roadmap.md` held what was done, the known gaps, and what came next. Keeping it current took pull requests of its
own: on 2026-12-19, two of seven pull requests existed only to update it. Its "Done" section repeated what git and
merged pull requests already record. The owner also wants versioned releases with notes generated from merged work.

## Options considered

1. Keep the file as it was.
2. Slim the file to known gaps and what comes next.
3. Move the roadmap into GitHub issues, with labels.

## Choice

Option 3. Each open item is an issue. Labels say what kind: `gap` (not enforced, not tested, or deferred), `next`,
`later`, and `owner` (needs the owner's decision or action). A pull request that finishes an item closes its issue
with "Closes #n". Done work is the closed issues and merged pull requests. `docs/roadmap.md` is deleted.

Pull requests are squash-merged only: the pull request's title becomes the commit on main, and the commit messages of
the branch, trailers included, become its body. Merged branches are deleted automatically. Main gets one commit per
pull request, which is also what release notes are built from.

## What was given up

- Project state no longer travels with the code. A fresh session reads it with `gh issue list`, which needs GitHub
  access; `CLAUDE.md` says so.
- No check can see the known gaps; the rule to record them was judgement before and remains so.
- `scripts/private-scan` covers files and commit messages, not issue text. Until a scan of issues exists (#20), issue
  text must be kept free of private details by hand.
- Issues have no order. What comes first among the `next` items is not recorded by labels alone.
