# Hand-off, 2026-12-19

Written at the end of the session that built this repository, for whoever picks it up next: a person, or Claude Code
running in a fresh checkout. That session ran in the cloud and could not be moved to a terminal, so this file carries
what the repository's other documents do not. Delete it once its open items are closed or moved into the roadmap.

Read `CLAUDE.md`, `docs/roadmap.md` and `docs/decisions/` first. This file adds the state that is still in flight.

## Set up a fresh checkout

    git clone https://github.com/Altonymous/roadmap-coach
    cd roadmap-coach
    git config core.hooksPath .githooks
    pip install -r requirements-dev.txt
    mkdir -p ~/.config/private-terms
    $EDITOR ~/.config/private-terms/roadmap-coach     # one private term per line
    scripts/check

The private-terms file must exist and hold at least one term, or the pre-commit and commit-msg hooks refuse every
commit (the scan fails closed, exit status 2). Use your real private terms. Never commit that file or its contents.

Choose the terms with care, because of how `scripts/private-scan` matches:

- Each line is an extended regular expression, matched without regard to case, anywhere in a line. A short term
  matches inside longer words and will refuse every commit; a term with characters such as `+`, `(` or `[` can break
  the pattern. Use distinctive whole strings and escape punctuation.
- The repository owner's GitHub handle is in tracked files on purpose (the two plugin manifests, the README and this
  file). Do not put that handle in the list, or the scan fails on main.
- After setting the secret, the earlier runs do not re-run by themselves. Re-run the failed jobs or push a commit.

Tested with Python 3.13 locally and 3.12 in continuous integration, `ruff` 0.16.9 and `pytest` 9.1.1.

## What exists

- **The roadmap coach skill**, `plugin/skills/roadmap-coach/`. It interviews one question at a time and keeps the
  roadmap in one JSON file. `scripts/roadmap_check.py` gives the verdict: exit status 0 ready, 1 gates fail, 2 not a
  roadmap.
- **The harness**, `harness/run` with cases in `harness/cases/`. Every case states an exact expected verdict, and
  every gate must fail alone in at least one case.
- **The project checks**: `scripts/check` runs lint, format, tests, harness, skill-structure, install-unit and
  privacy. Continuous integration runs the same as separate jobs, plus `pr-rules` on pull requests.
- **The records**: decisions 0001 to 0004 on main; requirements R1 to R17 on main.
- **The repository is a plugin marketplace**; `plugin/` is exactly what an installer receives. `claude plugin
  validate` passed on the marketplace and the plugin on 2026-12-19.

## Branches and pull requests

Main holds one commit, the skeleton. Everything since is in four open pull requests, plus a fifth (`docs/handoff`)
that adds this file. None is merged.

| PR | Branch | Base | What it does |
|---|---|---|---|
| 1 | `docs/record-first-run` | main | Records the first CI run and two known gaps in the roadmap |
| 2 | `docs/plan-prd-coach` | main | Decision 0005 (one plugin of coaches; roadmap and PRD first), R18 confirmed, R19 to R24 proposed, roadmap reordered |
| 3 | `feat/open-questions-due-and-blocks` | main | Gate G06: an open question needs an owner, a due date and what it blocks. Decision 0006, R25 |
| 4 | `feat/open-questions-due-in-time` | PR 3's branch | Gate G07 (due before the blocked work needs the answer) and warning W04 (a gap nobody is chasing). Decision 0007 |

Counts differ by branch: main has 54 tests, 36 harness cases and 18 gates; the tip of PR 4 has 55 tests, 47 cases and
19 gates.

### Why nothing is merged

On every pull request, and on main, six jobs pass and `privacy` fails. It fails closed because the repository has no
`PRIVATE_TERMS` Actions secret. The rule is never to merge on a red check, so all four are waiting.

### Merge order, once the secret is set and the checks are green

1. PR 1.
2. PR 2. It also edits `docs/roadmap.md`, so after PR 1 merges, merge main into its branch and resolve the "Known
   gaps" and "Next" sections by keeping both sets of entries. Merge, do not rebase: a rebased branch needs a force
   push, and `.claude/settings.json` denies force pushes. Do this only after PR 1 is in; before then there is nothing
   to resolve against.
3. PR 3.
4. PR 4: change its base to main after PR 3 merges, then merge.

Decision and requirement numbers were chosen so the branches do not collide: 0005 and R18 to R24 are in PR 2, 0006
and R25 in PR 3, 0007 in PR 4.

## Blocked on the owner

1. **Set the `PRIVATE_TERMS` secret** to the real private terms, one per line:
   `gh secret set PRIVATE_TERMS -R Altonymous/roadmap-coach < ~/.config/private-terms/roadmap-coach`.
   The building session tried to set it to a made-up canary word and was not permitted to change repository settings.
2. **Confirm, change or strike the proposed requirements.** Confirmed so far: R1 to R4, R18, R25, and R5 to R10 as
   criteria only. Still proposed: the pass conditions of R5 to R10, all of R11 to R17, the pass condition of R25, and
   R19 to R24 (the PRD criteria). The thresholds in question: a problem statement of at least six words, a warning
   when the buffer is under 20 percent, and a confidence of 50 to 99 percent on a date range.
3. **Answer two open questions from the session:**
   - Do the six PRD criteria (R19 to R24) stand as written? The PRD coach is not to be built until they are confirmed.
   - Should the Socratic interview style be a confirmed requirement that every coach must follow? Today it is only
     R17, proposed, and an acknowledgement in the README.
4. **Choose a licence** before the repository goes public.
5. **Sign out of GitHub in the cloud browser** used by the building session, if it still holds a session. It was
   used once, to create this repository, because the session's GitHub access could not create one.

## Work not done

- **The gates are not proven on GitHub.** The setup guidance asks for one pull request per rule, each breaking exactly
  that rule, each refused by its intended check and by no other, then closed unmerged and recorded with the date in
  the roadmap. Seven are needed: a failing unit test; a harness case with the wrong expected verdict; broken skill
  frontmatter; a private term in a file (use a made-up canary word added to the secret for the test and removed
  afterwards, never a real term); a criteria change with no decision record; a change over the size limit; a file in
  `plugin/` that is not an allowed kind. This needs the secret first. The same faults are proven locally by
  `tests/test_checks_fire.py`.
- **The behaviour cases have never been run.** `harness/behaviour/` holds four cases and `scripts/behaviour` is
  written to run them with `claude plugin eval` (Claude Code 2.1.269 or later). Each case runs with and without the
  skill, so four cases are eight billed model runs. The script itself is untested, including its `--scaffold` flag and
  the way it copies the cases into a temporary folder, so expect to fix it on first use. Run it from the tip of PR 4,
  whose case files match the newest gates. Until they
  run, nothing shows that the model asks one question at a time, refuses to invent a number, or leaves the verdict to
  the script.
- **No install has been tried** by any of the three routes in decision 0003.
- **No product manager has used the skill.**
- **Main is not protected on the server**; see decision 0004.

## Next work, in the order the owner set

1. Unblock: the secret, then merge the four pull requests in the order above, then the seven gate-proof pull requests.
2. Build the PRD coach as a second skill, once R19 to R24 are confirmed. The first task is to make the harness, the
   criteria tests and `tests/conftest.py` work per skill: today `harness/run` and `conftest.py` find the one readiness
   script by a fixed file name, and `scripts/behaviour` takes the first skill folder it finds.
3. First test round, covering the roadmap coach and the PRD coach together: run the behaviour cases and use both in
   one real session. Record the result in the roadmap.
4. After that round: checks that follow ids from one document to the next (roadmap item, requirement, design, task,
   test).
5. Later coaches, in rough order of leverage: a task brief for an agent, a test plan, an RFC or design document, a
   project instructions file, a decision record, a retrospective.

## Decisions taken in the session that are easy to miss

- **Nothing is packaged.** The owner will make the repository public when it is ready; that is the distribution.
  Per the official documentation, an organization owner cannot point "Sync from GitHub" at a public repository: the
  synced marketplace repository must be private or internal. Other organizations list this one as a `git-subdir`
  source with the path `plugin`, or upload a zip of `plugin/`. Members can add it by its address. Decision 0003.
- **An unknown is accepted into the file, never past a gate.** The field stays empty, its gate fails, and an open
  question records who is finding out, by when, and what is waiting.
- **The script does not know today's date**, so an overdue open question is not caught. That keeps the verdict the
  same for the same file on any day. Decision 0007.
- **The unchased-gap report is a warning, not a gate**, because it can only occur alongside the gate that found the
  gap and so could never fail alone, which the harness requires of every gate. Decision 0007.
- **The older job-search repository was not used.** The conventions came from its rebuild and from the owner's pasted
  setup guidance. Not copied: the Rust workspace, the container wrapper, the size limit and the private-terms list.

## Traps met while building

- **Cache files in the plugin folder.** Importing the readiness script from a test or the harness writes
  `__pycache__` next to it, and `skill-structure` and `install-unit` then fail, correctly. `harness/run` and
  `tests/conftest.py` set `sys.dont_write_bytecode`; anything new that imports the script must do the same.
- **A new harness case can quietly prove a gate twice.** `tests/test_checks_fire.py` deletes the one case that
  isolates G20 and expects the harness to fail. A second case that isolates G20 makes that test fail. Give new cases a
  gate that already has more than one isolating case, such as G18 or G19.
- **The canary word in the tests must not be in your private-terms list.** The test file contains its own made-up
  word and passes it through the environment. If the same word is in your list, the scan flags the test file.
- **The size limit is 400 changed lines per pull request.** The open-questions work was split into PRs 3 and 4 for
  this reason. Stack a second pull request on the first, or add a `Large-change-reason:` line to a commit message.
- **A criteria change needs a new decision record in the same pull request.** Editing an existing record does not
  count; `pr-rules` looks for an added file named `docs/decisions/NNNN-...`.
- **GitHub from a cloud session**: the command-line client there could not use GraphQL (so `gh pr create` and
  `gh repo view` fail; use `gh api repos/...`), could not create a repository, and could not read or set secrets.
  A terminal signed in as the owner has none of these limits.

## One question left hanging

The owner asked where each check sits on "the Inverted Pyramid of cost", a model defined in another session. The
building session did not know that model's layers and wrote a prompt to ask for them; no answer came back. The checks
to place, in the order they fire: the skill's interview; the readiness script; the pre-commit hook; the commit-msg
hook; `scripts/check`; the pre-push hook; continuous integration on a pull request; the human rule never to merge on
red; the behaviour cases (written, never run); an end-to-end install (not done). When the definition arrives, record
the placement and any empty layer in the roadmap.
