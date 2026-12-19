# Debatable Results

*Debatable, Results.*

A set of Claude skills that coach people in every role of a software company. Each coach works the Socratic way: it
asks, one question at a time, so the person works the answer out and learns while doing it. Each ends in a document an
agent can build from, and a bundled script, not the model, decides when that document is ready.

## Coaches

**Roadmap coach** (available). Helps a product manager build a roadmap an engineering team can trust. It interviews
until there is a measurable goal and each item is written as a problem with a success metric, evidence and an honest
timeline. Its script decides whether each item is ready for Now, Next or Later and whether the roadmap is ready to
publish.

**PRD coach** (next). See `docs/roadmap.md` for the order of the others.

## Who does what

| Job | Done by | Why |
|---|---|---|
| Ask the next question, notice a vague answer, explain a gap | Claude | Needs judgement over free text |
| Decide whether an item or the roadmap is ready | `roadmap_check.py` | The same file always gets the same verdict, and nobody can talk a script round |
| Supply the goal, the numbers, the evidence and the estimates | The team | The coach never invents them |

## Install

The repository is a plugin marketplace; the plugin is the `plugin/` folder. Nothing needs building. The routes, and
what the official documentation says about each, are in `docs/decisions/0003-install-from-the-repository-as-a-plugin.md`.
In short, once the repository is public:

- **For yourself:** in Claude, add a marketplace by this repository's address, then install the plugin.
- **For an organization:** an owner lists this repository in the organization's own marketplace as a `git-subdir`
  source with the path `plugin`, or uploads a zip of the `plugin/` folder.

None of these routes has been exercised end to end yet. See `docs/roadmap.md`.

## Use

Ask Claude to help build or check a product roadmap. To check a roadmap file directly:

    python3 plugin/skills/roadmap-coach/scripts/roadmap_check.py check plugin/skills/roadmap-coach/assets/example-roadmap.json

Exit status 0 means ready to publish, 1 means gates fail, 2 means the file is not a roadmap.

## Working on it

    git config core.hooksPath .githooks
    pip install -r requirements-dev.txt
    scripts/check

`CLAUDE.md` has the map and the rules. `docs/roadmap.md` says what is done and what is not.

## Acknowledgement

The interview style, one question at a time with strict acceptance, follows the Socratic tutor skill published by Jane
Street under the MIT licence. No text from it is included.
