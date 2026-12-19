# 0006 Open questions carry a due date and what they block

Date: 2026-12-19

## Context

The coach accepts "we don't know" as an answer, because the alternative is a guess that looks like a fact once it is
written down. The empty field fails its gate, so an unknown is never scored as a pass. The unknown was also recorded as
an open question with an owner.

That record was too weak to act on. A question had no date, so it could sit with its owner indefinitely, and nothing
tied it to the gap it explained, so the roadmap could not say what an item was waiting on. The owner asked for both to
be tightened.

## Options considered

1. Leave open questions as a question and an owner.
2. Require a due date and the items the question blocks, and show them against each item.
3. As option 2, and also refuse to publish while any open question blocks a Now item.

## Choice

Option 2. Gate G06 now requires every open question to have an owner, a due date, and a list of what it blocks: item
ids, or `roadmap` for the whole. A blocked item that is not on the roadmap fails the gate. The check prints a "Waiting
on" section and the rendered page shows "Waiting on" under each blocked item. The rule is requirement R25, which
replaces the open-question half of R14.

Option 3 was not taken. An item with an unknown in a gated field already fails that field's gate, so the extra block
would only catch questions about things no gate covers, and the owner did not ask for it.

## What was given up

- A due date is checked for being a real date, not for being soon enough. A question due after the item it blocks is
  meant to start is not caught.
- Nothing checks that an empty gated field has an open question explaining it. The coach is told to record one; the
  script does not enforce the pairing.
