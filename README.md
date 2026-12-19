# Debatable Results

*Debatable, Results.*

A set of Claude skills that coach people in every role of a software company. Each coach works the Socratic way: it
asks, one question at a time, so the person works the answer out and learns while doing it. Each ends in a document an
agent or a person can act on, and a bundled script, not the model, decides when that document is ready.

## Coaches

**Roadmap coach** (available). Helps a product manager build a roadmap an engineering team can trust. It interviews
until there is a measurable goal and each item is written as a problem with a success metric, evidence and an honest
timeline. Its script decides whether each item is ready for Now, Next or Later and whether the roadmap is ready to
publish.

**PRD coach** (next). The others are open issues labelled `later`.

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

None of these routes has been exercised end to end yet (#11).

## Use

Ask Claude to help build or check a product roadmap. To check a roadmap file directly:

    python3 plugin/skills/roadmap-coach/scripts/roadmap_check.py check plugin/skills/roadmap-coach/assets/example-roadmap.json

Exit status 0 means ready to publish, 1 means gates fail, 2 means the file is not a roadmap.

## How it earns trust

Every check sits on one layer of Lauren Tan's Poteto Pyramid. Cost rises down the table, so each rule is pushed as
high as it will go.

| Layer | What sits there |
|---|---|
| Codebase | The readiness verdict is code: `roadmap_check.py`, standard library only, same file in, same verdict out |
| Static analysis | Lint and format, `skill-structure`, `install-unit`, `private-scan`, `pr-rules` |
| Verification | Unit tests and the harness cases. The behaviour cases are written but not yet run (#10), and no install has been tried end to end (#11) |
| Prose | The interview in `SKILL.md`, the rules in `CLAUDE.md`, the decision records and the requirements |
| Human review | The owner confirms requirements and merges, never on a red check |

The hooks and continuous integration are not layers. They decide when the static and verification checks run: on
commit, on push, and on every pull request.

## Working on it

    git config core.hooksPath .githooks
    pip install -r requirements-dev.txt
    scripts/check

To release, bump `version` in `plugin/.claude-plugin/plugin.json` in a pull request, then push a tag such as
`v0.2.0` on the merged commit. The release workflow refuses a tag that does not match, and writes the notes from the
merged pull requests, grouped by the label their title gets.

`CLAUDE.md` has the map and the rules. Open work and known gaps are GitHub issues.

## Acknowledgement

The interview style, one question at a time with strict acceptance, follows the Socratic tutor skill published by Jane
Street under the MIT licence. No text from it is included.

The layered view of where each check belongs comes from Lauren Tan's talk "All Code Is Slop (Except Mine)"
(https://www.youtube.com/watch?v=O_zcc6Xl12g).
