# Roadmap

## Done

- 2026-12-19. Repository skeleton: the plugin folder, the readiness script, the harness with 36 cases, unit tests, the
  structure and install-unit checks, commit hooks, and continuous integration.
- 2026-12-19. Install route chosen from the official documentation and recorded in decision 0003. `claude plugin
  validate` passed on the marketplace and on the plugin.
- 2026-12-19. The private repository was created and the first commit pushed to main. First run of continuous
  integration: `lint`, `tests`, `harness`, `skill-structure` and `install-unit` passed; `privacy` failed closed, as
  designed, because the `PRIVATE_TERMS` secret is not set; `pr-rules` did not run because it runs only on pull requests.
- 2026-12-19. Every check was seen to fire on its own fault and on no other, locally, by `tests/test_checks_fire.py`:
  nine structure rules, five install-unit rules, a harness case with the wrong expected verdict, a gate with no case
  that isolates it, a private term (a made-up canary word) in a file and in a commit message, a missing private list, a
  change over the size limit, a criteria change with no new decision record, and a push to main refused by the
  pre-push hook. The harness itself requires each of the 18 readiness gates to fail alone in at least one case.
- 2026-12-19. The owner built the private-terms list from real private details, kept outside the repository, and set
  it as the `PRIVATE_TERMS` secret. The failed runs were re-run: every check passed on main and on pull requests 1 to
  4.
- 2026-12-19. Pull requests 1 to 4 merged. The plugin was named Debatable Results, for coaches across every role
  (decision 0008, proposed requirement R26).
- 2026-12-19. The GitHub repository was renamed to `debatable-results`; the old address redirects, and the
  `PRIVATE_TERMS` secret moved with it. The local folder and the private-terms files keyed by its name followed.

## Known gaps

- **The name has no trademark search.** No trademark database could be reached on 2026-12-19. Needed before any paid
  or marketed use.
- **The gates have not been proven on the server.** The guidance asks for one pull request per rule, each refused by
  its intended check and no other, then closed unmerged. Seven are needed. The one for the privacy rule must not use
  a real term: add a made-up canary word to the list and the secret for that pull request, and remove it afterwards.
- **Requirements R5 to R10 have confirmed criteria but proposed pass conditions, and R11 to R17 are wholly proposed.**
  The owner has not said yes to the thresholds or to the roadmap-level gates. Every gate in the script that cites one
  of these rests on a proposal.
- **The behaviour cases have never been run.** `harness/behaviour/` holds four cases for the plugin evaluator and
  `scripts/behaviour` is written to run them, but they are billed model runs and none has been made. Nothing shows yet
  that the model asks one question at a time or refuses to invent a number (R17).
- **No install has been exercised end to end.** The manifests validate; nobody has installed the plugin into a real
  organization by any of the three routes in decision 0003.
- **Main is not protected on the server.** See decision 0004. A pull request with failing checks can still be merged
  by hand.
- **No licence has been chosen.** One is needed before the repository goes public.
- **The plugin has no icon.** The validator reports it as a warning; it matters only for a public directory listing.
- **The skill has only been dry-run by its author.** No product manager has used it.

## Next

1. The owner confirms, changes or strikes the proposed requirements: R5 to R17 for the roadmap coach, R19 to R24 for
   the PRD coach, and R26 for the wider aim.
2. Build the PRD coach as a second skill (decision 0005). First make the harness and the criteria tests work per
   skill.
3. First test round, covering the roadmap coach and the PRD coach: run the behaviour cases, and use both in one real
   session. Record the result here.
4. Install into one organization by each route in decision 0003.
5. Choose a licence, then make the repository public.

## Later

- Checks that follow ids from one document to the next: roadmap item, requirement, design, task, test.
- Further coaches, in rough order of leverage: a task brief for an agent, a test plan, an RFC or design document, a
  project instructions file, a decision record, a retrospective. Then coaches for roles beyond product and engineering
  (R26).
- A package built on tagged releases, if a single file to hand over turns out to be needed.
