# 0001 The script decides readiness

Date: 2026-12-19

## Context

The skill has two jobs: interview a product manager, and say whether the roadmap is ready. A model is good at the
first. It is a poor judge for the second, because a persuasive person can talk it into "good enough", and it will not
give the same answer twice.

## Options considered

1. The model judges readiness from written criteria.
2. The model interviews and records answers in a file; a bundled script applies the criteria to the file.

## Choice

Option 2. The roadmap lives in one JSON file. `roadmap_check.py` applies every gate and its exit status is the
verdict. SKILL.md tells the model never to state readiness the script did not report (requirement R4).

The two halves are tested separately. The script is deterministic: `tests/` and `harness/run` check exact verdicts.
The interview is model behaviour: `harness/behaviour/` holds cases for the plugin evaluator. Unit tests are not claimed
to cover it.

## What was given up

Judgement the script cannot make. It can count the words in a problem statement; it cannot tell whether the problem is
real. Those calls stay with the person, prompted by the interview. A warning (W01) flags statements that read like
outputs, and that is as far as code goes.
