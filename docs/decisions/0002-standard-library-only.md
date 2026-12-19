# 0002 Standard library only

Date: 2026-12-19

## Context

The skill is installed into other people's organizations and runs wherever their Claude runs code. A script that needs
a package installed fails where installs are blocked, and one that reaches the network is something an administrator
has to review.

## Options considered

1. Use libraries where convenient (a schema validator, a YAML reader).
2. Python's standard library only, in the bundled script and in the project's own check scripts.

## Choice

Option 2. `scripts/skill-structure` rule S09 refuses a bundled script that imports anything outside the standard
library or any module that reaches the network. The roadmap file is JSON because the standard library reads it. The
project's checks need `pytest` and `ruff` to develop, and nothing else.

## What was given up

A formal schema for the roadmap file, comments inside the roadmap file, and a full YAML parser for frontmatter. The
structure check reads frontmatter with a deliberately strict reader (one `key: value` per line) and refuses anything
else.
