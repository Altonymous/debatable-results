# 0004 Project checks, and the limits chosen for them

Date: 2026-12-19

## Context

The owner's setup guidance: a rule in a document is a wish; only a check that fails is a rule. It names the checks to
build and says which parts of the sibling project not to copy.

## Choice

- Checks, each a separate job in continuous integration so a failure names the rule: `lint`, `tests`, `harness`,
  `skill-structure`, `install-unit`, `privacy`, `pr-rules`. `scripts/check` runs the same set locally and stops on the
  first non-zero exit status.
- Pull request size limit: 400 changed lines, with a `Large-change-reason:` line in a commit message as the escape
  hatch. Chosen for a project this small; the sibling project's limit was not copied.
- The readiness criteria are `docs/requirements/` and the skill's `references/readiness-gates.md`. `pr-rules` refuses
  a pull request that changes either without adding a decision record. A test keeps the script's gate table and
  thresholds identical to that page, so the script's criteria cannot move without it.
- The private-terms list is outside the repository: a file under the user's configuration folder locally, a
  repository secret in continuous integration. The scan fails closed when there is no list.
- Tooling is Python with `ruff` and `pytest`, because the bundled script is Python.

## Not copied from the sibling project

The Rust workspace and dependency-graph check, the container wrapper for the toolchain, system-scale architecture,
its size limit and private-terms list, and deploy-on-merge.

## What was given up

- Server-side protection of main. Required checks on a private repository need a paid plan; until the repository is
  public the rule rests on the pre-push hook and the Claude deny rules, both of which can be bypassed.
- The harness directory is named `harness/cases` and `harness/run` as the guidance lays out, and behaviour cases live
  beside them in `harness/behaviour`, outside the plugin folder, so the evaluator needs `scripts/behaviour` to put the
  two together for a run.
