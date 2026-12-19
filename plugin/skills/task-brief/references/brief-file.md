# The brief file

One JSON object. The script's `template` command (`references/checking.md`) prints an empty one, and
`assets/example-brief.json` is a full example. Leave a field empty (`""`, `[]`) when the answer is not known; the
check reports the gap.

## Fields

| Field | Holds |
|---|---|
| `title` | A few words that name the task |
| `owner` | The person who answers the agent's questions and says the work is done |
| `serves` | What the task serves, such as an issue, a roadmap item or a PRD requirement; `""` when there is none |
| `outcome` | What will be true when the work is done, as a result, not an activity |
| `reason` | Why it is wanted: what goes wrong today, or what it makes possible |
| `scope` | `in`: places the work may change (paths, modules, areas); `out`: what it must leave alone; `constraints`: rules the work must respect, or `["none"]` when the person said there are none |
| `context` | List of `{ "source", "why" }`: a file, document or command the agent reads or runs first, and why it matters |
| `checks` | List of checks, below |
| `no_command_reason` | Why no check can be a command the agent runs itself; `""` when one can |
| `done` | List of `{ "criterion", "checked_by" }`: a result someone can observe, and the ids of the checks that show it |
| `open_questions` | List of `{ "question", "owner", "due", "blocking", "assumption" }`, below |

All lists are lists, never text: `"in": ["app/auth/"]`, not `"in": "app/auth/"`.

## A check

Each check has an `id`, such as `C1`, that done criteria name in `checked_by`, and a `kind`:

- A command: `{ "id": "C1", "kind": "command", "command": "make test", "expect": "exits 0" }`. `expect` is the exit
  status or output the person said shows success.
- A manual step: `{ "id": "C2", "kind": "manual", "step": "...", "observe": "...", "by": "..." }`: what to do, the
  result to look for, and the named person who does it.

## An open question

`due` is `YYYY-MM-DD`. `blocking` is `true` when the work cannot start or finish without the answer, and `false`
otherwise; it is never text. A question that does not block has an `assumption`: what the person said the agent should
assume until the answer arrives.

    { "question": "Should a link sign in a locked account?", "owner": "Security lead", "due": "2027-01-22",
      "blocking": false, "assumption": "No: a locked account sees the locked-account page." }

## Several briefs

When the work is more than one task, each piece gets its own file, named after it in a few words, such as
`brief-sign-in-link.json`, with its page and `understanding.md` beside them. Work on one at a time.
