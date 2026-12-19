# Debatable Results

This file holds only what the code, the tree and the checks' own messages cannot tell you. A rule a check enforces is
not repeated here: its error message says what to do.

- Open work, known gaps and what comes next are GitHub issues, not files or a chat, so the next session finds them.
  Start with `gh issue list`.
- After cloning, run `git config core.hooksPath .githooks`. Git never turns on a repository's hooks by itself, and
  they stop private details before a commit exists, where continuous integration finds them only after a push.
- The project's name appears only in this file, the README, the skill's and plugin's display names, and the repository
  name. Keep it out of variable and file names too, so a rename touches only those.
- A decided rule stands until a pull request replaces it and names what enforces the replacement. A small project is
  no reason to simplify or swap one: each was chosen over an alternative. Put a new rule on the cheapest layer that
  holds it: codebase, static analysis, verification, and prose last.
- A product rule exists only if it is a numbered requirement the owner confirmed. Add anything else as proposed and
  ask, because no check can know whether the owner said yes.
- Anything not enforced, not tested or deferred gets an issue labelled `gap`, so it stays visible after the session
  that found it ends.
- The behaviour cases in `harness/behaviour/` are not run by any check (#10). A change to a coach's `SKILL.md` is
  unverified in behaviour until they are, so a pull request that makes one says so.
- Before calling work done, read the files in `plugin/` that `scripts/install-unit` lists. It checks their kinds, not
  what they say, and they are all an installer receives.
- A sub-session that needs a check changed waits at the owner's permission prompt, or stops and reports the change it
  needs, since only the owner can approve an edit to a check.
