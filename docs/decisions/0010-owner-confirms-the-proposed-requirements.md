# 0010 The owner confirms the proposed requirements, with two rewordings

Date: 2026-12-19

## Context

Fourteen requirements were proposed by the builder and waited for the owner: R11 to R17 (the roadmap), R19 to R24
(the PRD coach, not yet built) and R26 (the scope of the plugin). A proposed rule is not a rule, so the readiness
gates citing R11 to R16 rested on rules nobody had agreed. The owner went through them one at a time (#8).

## Options considered

- Confirm each as written.
- Confirm with changes where the wording let a weak document pass, or shut out a role the plugin means to serve.
- Strike any that the owner did not want.

## Choice

All fourteen are confirmed. Two are reworded:

- **R22.** An acceptance criterion states an observable result *under named conditions (device, data, environment)*.
  The example "loads in under 2 seconds on a mid-range phone" showed the gap: "mid-range" is not a device, so two
  testers would test different things. Before, such a criterion broke only the spirit of the rule; now it breaks the
  rule.
- **R26.** Each coach ends in a document "an agent or a person can act on", not one "an agent can build from". Sales,
  finance and other roles (#30) produce plans that are acted on, not built. The README, `CLAUDE.md` and the two
  manifests now use the same words.

No gate changes. The gates for R11 to R16 already match the confirmed wording; R19 to R24 have no gates until the PRD
coach is built (#9).

## What was given up

- A stricter R13 that also fails an overdue review date. It was offered and not taken up; it can return as a new
  proposed requirement.
- R24 asks only for an owner on each open question. The roadmap's open questions also carry a due date and what they
  block (0006, 0007). Whether PRD questions should match is left to the PRD coach (#9).
