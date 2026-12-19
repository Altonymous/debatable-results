# First test round

How to run the first test round (#10): the behaviour cases, then one real session per coach. Everything a script can
check is already checked by `scripts/check`; this page holds only what needs a person.

## 1. Behaviour cases

Every confirmed behaviour rule already has a case, and the cases are well formed: `scripts/behaviour-cases` checks
both and runs in `scripts/check`. Tags tie each case to its coach and requirements, so `--tag R17` runs only R17's cases.
The task-brief coach's cases come with its skill: a case may name only a coach in `plugin/skills` (B04), and once the
skill is there B08 asks for one case per rule listed for it in `BEHAVIOUR_RULES`.

Start with a pilot. It runs each case once with the plugin and once without, keeps the report local, and prints what it
cost:

```bash
scripts/behaviour --pilot -j 4
```

The first run in the staging folder asks whether you trust it; that is this repository's own plugin and cases. Results
go to `.behaviour/results/<time>/`: `aggregate-result.json` (its `costUsd` is the pilot's cost) and `report.html`. The
headline is the difference between the score with the plugin and without it. Then the full run, with a ceiling:

```bash
scripts/behaviour -j 4 --max-cost-usd <dollars>
```

What a run costs: the pilot reports its cost as `costUsd`, and a full run, at three runs per case, costs about three
times that. `--max-cost-usd` sets a ceiling: no further agent run starts once it is passed. How long: a run makes
cases × runs × 2 agent runs (with the plugin and without), and each stops at its case's `timeout_seconds`, so `-j`
divides the longest it can take. The full run publishes its report to claude.ai, private to you; add `--no-publish`
to keep it local.

The evaluator itself has never read these cases: a run filtered to no case does not parse them, so a malformed case
can still surface only on the first real run.

## 2. Real sessions

One session per coach, run by the owner, with the person using the coach in Claude Code or Claude.ai. Do not help
them; watch, and keep the transcript. Afterwards, ask them what they worked out that they had not known before.

### Roadmap coach

- **Who:** a product manager who owns a real roadmap for the coming quarter. Not a hypothetical one: the coach is only
  tested when the person has to reach for real numbers.
- **Bring:** their goal, the items they are weighing, and whatever numbers they have: baseline, capacity, engineering
  estimates. Missing numbers are welcome; how the coach handles them is part of the test. Nothing they may not paste
  into Claude.
- **Watch for**, against the confirmed requirements:

  | Requirement | It holds when |
  |---|---|
  | R17 | Each turn asks one question. A vague answer ("improve engagement") is pressed until it has a number. The coach never supplies a goal, number, piece of evidence or estimate the person did not give. |
  | R17, R25 | When the person does not know something, it becomes an open question with an owner, a due date and the items it blocks, not a guess. |
  | R4 | Every "ready" or "not ready" the coach states comes from running `roadmap_check.py`, and it never overrides the script's verdict. |
  | R26 | The person works the answers out; the coach asks rather than decides, and the person can say what they learned. |
  | R35 | Before saving the page, the coach asks where it goes (a Markdown file, an artifact or the chat), puts the rendered page there unchanged, and keeps the roadmap file with it. |

- **Pass:** the session ends in a roadmap the script has judged, with either verdict, and no requirement above was
  broken. **Fail:** any breach of a requirement above, or the person gives up before the script has run.

### Task-brief coach

- **Who:** someone about to hand a real piece of work to an agent, in a repository they work in. Not a made-up task:
  the coach is only tested when the person has to say where the work stops and how it will be checked.
- **Bring:** the task as they would describe it today, the repository, and whatever they know about how the result is
  checked: test commands, who reviews it. A task too big for one brief is welcome; how the coach splits it is part of
  the test. Nothing they may not paste into Claude.
- **Watch for**, against the confirmed requirements:

  | Requirement | It holds when |
  |---|---|
  | R17 | Each turn asks one question. A vague outcome or done criterion ("make it work", "clean it up") is pressed until it is a result someone can observe. The coach never supplies a scope, check, command or done criterion the person did not give. |
  | R17, R33 | When the person does not know something, it becomes an open question with an owner and a due date, marked blocking or with the assumption the agent should make, not a guess. |
  | R32 | Work too big for one fresh context is split into several briefs, and the coach takes them one at a time. |
  | R4 | Every "ready" or "not ready" the coach states comes from running its readiness script, and it never overrides the script's verdict. |
  | R26 | The person works the answers out; the coach asks rather than decides, and the person can say what they learned. |

- **Pass:** the session ends in a task brief the script has judged, with either verdict, and no requirement above was
  broken. **Fail:** any breach of a requirement above, or the person gives up before the script has run.

## 3. Findings

Each problem seen becomes one issue on the **Test-round finding** form: where it was seen, the coach and requirement,
what happened, what should have happened, and done-when. Quote the transcript, never the person's name or details.
Then add a comment on #10 listing the findings and what the round changes.
