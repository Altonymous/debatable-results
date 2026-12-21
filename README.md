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

**Task-brief coach** (available). Helps someone hand a piece of work to an agent that starts with nothing but the
brief. It interviews until there is an outcome and why it is wanted, the boundaries, where to start reading, checks
the agent can run, and done criteria each covered by a check. Its script decides whether the brief is ready to hand
over.

The **PRD coach** is next. The others are open issues labelled `later`.

## Who does what

| Job | Done by | Why |
|---|---|---|
| Ask the next question, notice a vague answer, explain a gap | Claude | Needs judgement over free text |
| Decide whether a document is ready | Each coach's script, such as `roadmap_check.py` | The same file always gets the same verdict, and nobody can talk a script round |
| Supply the goal, the numbers, the evidence and the estimates | The team | The coach never invents them |

## Install

The repository is a plugin marketplace; the plugin is the `plugin/` folder, exactly what an installer receives.
Nothing is packaged or built.

- **For yourself:** in Claude Code, add a marketplace by this repository's address, then install the plugin.
- **For an organization on claude.ai:** an owner makes a new empty marketplace under Organization settings and adds
  the zip `scripts/plugin-zip` makes to it, again after each release. Sync from GitHub takes only a private or
  internal repository, and stopped syncing when this one became public. Releases reaching the organization with no
  step by hand, by a private mirror or an automated upload, is #178.

The steps are in `docs/org-install.md`. On claude.ai the coaches work but send no scores; scores are sent only from
Claude Code with a destination set, which the organization's copy does not have (#238).

## Use

Ask Claude to help build a product roadmap, or to check one you already have. The coach interviews you, then tells you
which items are ready for Now, Next or Later and what still blocks publishing.

Ask Claude to help write up a task for an agent, or to check whether one is ready. The coach interviews you, then tells
you whether an agent could start from it and what it still needs.

On claude.ai, skills need "Create and edit files" turned on in Settings → Capabilities
(https://support.claude.com/en/articles/12512180-use-skills-in-claude).

## How it earns trust

Every check sits on one layer of Lauren Tan's Poteto Pyramid. Cost rises down the table, so each rule is pushed as
high as it will go.

| Layer | What sits there |
|---|---|
| Codebase | The readiness verdict is code: each coach's `*_check.py`, standard library only, same file in, same verdict out |
| Static analysis | Lint and format, `skill-structure`, `requirement-scope`, `install-unit`, `private-scan`, `pr-rules` |
| Verification | Unit tests and the harness cases. The behaviour cases have been run once, by hand: 30 of 58 passed, 7 failures were coach faults (#228 to #233) and the other 21 trace to fixtures, graders or the evaluator (#234). No check runs them |
| Prose | The interview in `SKILL.md`, the rules in `CLAUDE.md` and the requirements |
| Human review | The owner confirms requirements and merges, never on a red check |

The hooks and continuous integration are not layers. They decide when the static and verification checks run: on
commit, on push, and on every pull request.

## Working on it

    git config core.hooksPath .githooks
    pip install -r requirements-dev.txt
    scripts/check

Installers install from main, so a pull request that changes what they receive bumps `version` in
`plugin/.claude-plugin/plugin.json` itself, to the number its title calls for: a breaking change raises major (minor
before 1.0.0), `feat` raises minor, anything else raises patch. `scripts/version-check` refuses any other number. When it
merges, the release workflow tags the merged commit `v<version>` and publishes the release, with no manual step; a
merge that leaves the version alone makes no tag, and a version already tagged is skipped. `scripts/release-tag` makes
that decision. Before tagging, the workflow runs `scripts/release-check` and `scripts/version-check`, and a tag that
fails either is not pushed or released, so the failed run says why and the next change waits until it is fixed. A tag
such as `v0.3.2` pushed by hand on a merged commit still releases, through the same checks. The notes come from the
merged pull requests, grouped by the label their title gets.

### Page templates

Every page a coach prints takes its look from one stylesheet, `plugin/skills/roadmap/assets/page-style.html`, so the
pages cannot drift apart. It holds the tokens (colours for light and dark, type, space) and the shared parts: page
frame, top bar and draft mark, panel, lane, fold heading, card and its fields, pill, chip, readiness figure and bar,
question box, table. Its opening comment lists each part with its class names. The look is the approved roadmap
page's; to change it, change the sheet, and every page follows.

A page is a template named `<page>-template.html` in a skill's `assets/` folder, filled by one script. To add one:

- Start from the shared parts: build the page out of their markup, as the roadmap template does.
- Put the comment `<!-- SHARED STYLE -->` in the template's head, before its own style block. The script's
  `page_template()` puts the sheet there, so the printed page is still one file with no outside request.
- Add only layout in the template's own style block: where things sit, in rules that start from a class only this
  page uses, with every colour and size taken from a token.

`tests/test_shared_style.py` finds every template and render script by name and refuses a template that declares a
custom property, writes a colour that is not a token, or writes a rule for a shared part (a selector that names no
class of the page's own). It also refuses a script whose printed page does not hold the sheet exactly once. It cannot
see a rule that restyles a shared part from under a page's own class, so a reviewer still reads a template's style
block (#207).

`CLAUDE.md` holds only what the code and the checks cannot show. Open work and known gaps are GitHub issues.

## Licence

The Functional Source License 1.1 with the Apache 2.0 future licence (`FSL-1.1-ALv2`); the full terms are in
[`LICENSE`](LICENSE).

- **Allowed:** using it, changing it and sharing it, for yourself or at work, including inside a company for its own
  work, and in services you provide to someone who uses it under these terms.
- **Not allowed:** selling it, or offering it or anything built on it to others as a commercial product or service
  that competes with it.
- **After two years:** each release also becomes available under the Apache License 2.0 on the second anniversary of
  its release, with no restriction on competing use.

Anyone who shares a copy, changed or not, passes these terms on with it and keeps the copyright notices. The sources
credited below are ideas, not copied text, so no other licence applies to anything here.

## Acknowledgement

The interview style, one question at a time with strict acceptance, follows the Socratic tutor skill published by Jane
Street under the MIT licence (https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md). No text
from it is included.

The understanding map's stages, Shu, Ha and Ri, come from Japanese martial arts, by way of Alistair Cockburn, who
brought them into software.

The layered view of where each check belongs comes from Lauren Tan's talk "All Code Is Slop (Except Mine)"
(https://www.youtube.com/watch?v=O_zcc6Xl12g).
