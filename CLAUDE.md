# Debatable Results

A plugin of Claude skills that coach people in the roles of a software company by Socratic interview, each ending in a
document an agent or a person can act on. A bundled script per coach decides whether that document is ready. The
first coach, `plugin/skills/roadmap-coach/`, turns a product manager's answers into an outcome-based roadmap.

The name appears only here, in the README, in the skill's and plugin's display names, and in the repository name. Keep
it out of script, variable and file names so renaming is cheap.

Start a session by running `gh issue list` for what is open. State lives in the repository and its issues, not in a
chat.

## Where things are

- `plugin/` exactly what an installer receives, nothing else. The skill is `plugin/skills/<name>/`: `SKILL.md`,
  `scripts/roadmap_check.py` (the readiness script), `references/`, `assets/`.
- `.claude-plugin/marketplace.json` makes the repository installable.
- `harness/cases/` roadmaps with their expected verdicts. `harness/run` runs them all.
- `harness/behaviour/` cases for model behaviour. Not run by any check; see `scripts/behaviour`.
- `tests/` unit tests for the readiness script and for the project's own checks.
- `docs/requirements/` numbered product rules. Open work, known gaps and what comes next are GitHub issues.
- `scripts/` `check`, `skill-structure`, `install-unit`, `private-scan`, `pr-rules`, `pr-label`, `pr-body`,
  `issue-body`, `text-sweep`, `repo-settings`, `release-check`, `behaviour`.

## Rules that are enforced, not suggested

- The readiness verdict comes from the script. Every case in `harness/cases/` must produce its expected verdict, and
  every gate must fail alone in at least one case.
- The script's gates and thresholds match `references/readiness-gates.md`, and every gate cites a requirement that
  exists.
- The skill is well formed (`scripts/skill-structure`) and `plugin/` holds only files of the allowed kinds
  (`scripts/install-unit`).
- Bundled scripts use the standard library only and never the network.
- No private details in files or commit messages (`scripts/private-scan`, before every commit and in CI).
- Main changes only through a pull request whose checks have passed, squash-merged. One concern per pull request, at
  most 400 changed lines unless a commit says why.
- A pull request that changes the criteria, a script, a hook or a workflow states its decision and names the changed
  file that enforces it, with its Poteto Pyramid layer (`scripts/pr-body` P05, P06).
- An agent edits a check (`scripts/`, `.githooks/`, `.github/workflows/`, `tests/test_checks_fire.py`, and the guard
  itself) only after the owner approves that edit at the prompt. `.claude/settings.json` ask rules and the
  `.claude/hooks/protect-checks` Bash hook raise the prompt in every permission mode; a headless or `dontAsk` session
  is refused instead. A sub-session that needs a check changed waits at the prompt, or reports the change it needs.
  `.github/CODEOWNERS` names the owner for the same paths.

## Rules that need judgement

- A rule stands until a pull request replaces it, naming what enforces the new one. Do not simplify or swap a decided
  thing because the project is small. Put each rule on the cheapest layer that holds it; prose is the last resort.
- A product rule exists only if it is a numbered requirement the owner confirmed. Add anything else as proposed and
  ask.
- Anything not enforced, not tested or deferred gets an issue labelled `gap`. A pull request that finishes an issue
  says "Closes #n".
- Read exit statuses. Never judge a check by its last line of output.

## Commands

- After cloning: `git config core.hooksPath .githooks`, and `pip install -r requirements-dev.txt`.
- Before opening a pull request: `scripts/check`. It runs lint, format, tests, harness, skill-structure, install-unit
  and privacy, and stops at the first non-zero exit status.
- One readiness check by hand: `python3 plugin/skills/*/scripts/roadmap_check.py check <file>`.

## Definition of done

Every check passes; the pull request states what was and was not verified; any change to a readiness rule cites its
requirement; the harness has a case covering the change; and the contents
of `plugin/` listed by `scripts/install-unit` were read.
