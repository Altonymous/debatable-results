# The save file

One JSON object. The save file, `brief.save.json`, holds the brief and two more top-level keys: `progress`, for the
person's understanding and the session (R39), and `page`, once the brief's page is first published. The script's `template` command (`references/checking.md`) prints an empty
one, and `assets/example-brief.json` is a full brief without `progress`; the gates never read `progress`, so a brief
gets the same verdict with or without it. Leave a field empty (`""`, `[]`) when the answer is not known; the check
reports the gap.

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
| `page` | This brief's page, `{"link", "id"}`, always a Claude artifact, and the one source of its link (R35, #186): the home page reads each document's link from here. Both "" until the first publish, then the artifact's `https://` link, as the artifact tool returns it, and its artifact id, used to republish. An empty `link` means no page yet. Absent until the first publish; the gates never read it |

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
`brief-sign-in-link.save.json`, started from the first with `template --from`, with its page beside it. Work on one
at a time.

## The page

An HTML page of the brief is printed by the script (`render --html`, see `references/checking.md`), from
`assets/brief-template.html`; nobody fills it by hand. Every value on it comes from the save file or from the script's
own check: nothing is invented. The Readiness figure is the check's `score` as a percentage of the parts that are
ready, and the draft mark shows until the brief is ready, then is gone.

No gate name or number appears on the page. A part that is ready shows nothing. A missing part shows where it is
missing: an empty value reads "none recorded" in its place (in the top bar, a scope list, an empty table or a table
cell). Only a missing part that no empty value shows is named, as a chip under the section it belongs to; a question
that blocks the work shows as its "Yes" and is not named again. The names are the script's `CHIPS`, in this order, so
the Readiness percentage always counts these ten parts.

| Part | Gate |
|---|---|
| Outcome | G01 |
| Scope | G02 |
| Start Here | G03 |
| Checks Complete | G04 |
| A Check the Agent Runs | G05 |
| Done When | G06 |
| One Task | G07 |
| Questions Owned | G08 |
| Nothing Blocking | G09 |
| Accepted By | G10 |

## Progress

`progress` belongs to the person, not the brief: it carries over to their next brief (`template --from`). The check
exits 2 when it is malformed.

| Field | Holds |
|---|---|
| `save_version` | `2`; a version 1 file is read, and each principle added since starts at "not met yet" |
| `guide_given`, `stages_explained` | `true` once the opening guide was given, and once Shu, Ha and Ri were explained |
| `ideas` | Each principle's stage, keyed `outcome`, `boundaries`, `context`, `done`, `self_check`, `one_task`: one of `not met yet`, `not yet`, `Shu`, `Ha`, `Ri` |
| `focus` | The key of the principle in current focus, or `""` |
| `notes` | What is worth keeping that the brief has no field for, in the person's words |
| `stopped_at` | Where the session stopped, in a sentence, so a resumed session starts there |
| `baseline`, `scores` | Written by the `score` command only (R41); never edit them by hand |
| `learner_id` | A random id for the person, written by the template; it names no one (R42) |
| `sending` | `not asked`, `yes` or `no`: whether the person agreed to send their score summaries (R44) |
| `summaries` | One score summary per scored session, written by the `score` command only (R42) |
