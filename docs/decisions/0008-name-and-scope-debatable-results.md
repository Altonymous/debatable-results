# 0008 The plugin is named Debatable Results, for coaches across every role

Date: 2026-12-19

## Context

Decision 0005 made the plugin a set of coaches for the documents agents build from, and left "a broader name" for
later. The owner has since widened the aim: coaches for every role in a software company, each using the Socratic
method so the person learns, and each ending in a document an agent can use. The name "roadmap coach" no longer covers
it. This record replaces the naming paragraph of 0005's "What was given up"; the rest of 0005 stands.

## Options considered

Names were judged on four things: it is understood on first read, it carries both the questioning and the tangible
result, it is not already a product in this field, and it does not suggest it was built by someone else.

1. Descriptive names (`role-coaches`). Clear, but nothing to remember.
2. Greek Socratic names (Gadfly, Maieutic, Elenchus, Agora). Gadfly needs explaining; the others are obscure; Agora is
   a large software company's name.
3. Coachworks. Coaching plus a built thing, but several coaching firms already trade under it, one since at least
   1996 with a since-cancelled trademark for training services.
4. Questionable Methods. The owner's favourite, but a long-running UX methods site for product people uses the name,
   so readers in the same audience could assume the same author.
5. Debatable Results. Debate is the method, results are the output, and the surface reading is a joke on both.

## Choice

Option 5. The repository, marketplace and plugin are named `debatable-results`; the display name is "Debatable
Results" and the tagline is "Debatable, Results." Each coach keeps a role name of its own (`roadmap-coach`, then
`prd-coach`). Requirement R26 proposes the wider aim.

A web check on 2026-12-19 found no software, AI tool, Claude plugin or coaching business of that name, and the
`.com` domain unregistered. Near matches are in competitive debate: debatable.com (a debate app with AI judging) and an
old tournament-results site. Always use the full name; "Debatable" alone collides with debatable.com.

## What was given up

- No trademark database could be reached, so the check is incomplete. Before any paid or marketed use, a proper
  trademark search is needed.
- The joke lands on the results, which are what the script certifies. Someone reading the name cold may take it at
  face value; the tagline and the first line of the README carry the correction.
- The GitHub repository, its local folder and the private-terms files keyed by folder name are renamed after this
  record merges, not in the same pull request.
