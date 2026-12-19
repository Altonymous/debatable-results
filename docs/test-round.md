# First test round

How to run the first test round (#10): the behaviour cases, then one real session per coach. Everything a script can
check is already checked by `scripts/check`; this page holds only what needs a person.

## 1. Behaviour cases

Every confirmed behaviour rule already has a case, and the cases are well formed: `scripts/behaviour-cases` checks
both and runs in `scripts/check`. Tags tie each case to its coach and requirements, so `--tag R17` runs only R17's cases.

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

What a run costs and how long it takes, from `claude plugin eval --help` and the evaluator's authoring reference built
into Claude Code 2.1.331 (no published documentation page covers `claude plugin eval` yet):

| | Pilot | Full run |
|---|---|---|
| Agent runs (6 cases × runs × 2 arms) | 12 | 36 (3 runs per case, the evaluator's floor) |
| Judge calls (20 graders, each judged 3 times by Haiku) | 120 | 360 |
| Longest it can take (each run stops at its 600 s timeout) | 2 h, or 30 min with `-j 4` | 6 h, or 1.5 h with `-j 4` |
| Cost | the `costUsd` it reports | the pilot's `costUsd` × 3, which is the reference's own estimate |

No documentation gives a dollar figure per run: it depends on the model and how long each conversation runs. The
agent runs use Claude Code's default model unless you pass `--model`; judge calls use Haiku, at $0.10 per million
input tokens and $0.50 per million output tokens (Haiku 5.5). `--max-cost-usd` stops the run before the next agent run
starts once the ceiling is passed. The full run publishes its report to claude.ai, private to you; add `--no-publish`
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

- **Pass:** the session ends in a roadmap the script has judged, with either verdict, and no requirement above was
  broken. **Fail:** any breach of a requirement above, or the person gives up before the script has run.

### Task-brief coach

> **PENDING.** Its requirements (R27 to R34, proposed in #52) are not confirmed, so this section has no rules, cases or
> pass condition yet. Fill it in once they are confirmed: list its behaviour rules in `BEHAVIOUR_RULES` in
> `scripts/behaviour-cases`, add a case for each, and write its rows here the way the roadmap coach's are written.
> `scripts/behaviour-cases` refuses the coach's skill until it has an entry there.

- **Who:** someone about to hand a real piece of work to an agent.

## 3. Findings

Each problem seen becomes one issue on the **Test-round finding** form: where it was seen, the coach and requirement,
what happened, what should have happened, and done-when. Quote the transcript, never the person's name or details.
Then add a comment on #10 listing the findings and what the round changes.
