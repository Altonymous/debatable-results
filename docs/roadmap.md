# Roadmap

## Done

- 2026-12-19. Repository skeleton: the plugin folder, the readiness script, the harness with 36 cases, unit tests, the
  structure and install-unit checks, commit hooks, and continuous integration.
- 2026-12-19. Install route chosen from the official documentation and recorded in decision 0003. `claude plugin
  validate` passed on the marketplace and on the plugin.

## Known gaps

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
- **The private-terms list holds no real terms.** The owner has to build it from this project's own private details,
  locally and as the `PRIVATE_TERMS` secret.
- **No licence has been chosen.** One is needed before the repository goes public.
- **The plugin has no icon.** The validator reports it as a warning; it matters only for a public directory listing.
- **The skill has only been dry-run by its author.** No product manager has used it.

## Next

1. The owner confirms, changes or strikes the proposed requirements.
2. Run the behaviour cases and record the result here.
3. Install into one organization by each route in decision 0003.
4. Choose a licence, then make the repository public.

## Later

- A first real roadmap session with a product manager, and what it changes.
- A package built on tagged releases, if a single file to hand over turns out to be needed.
