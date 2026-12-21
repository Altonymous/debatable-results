# Scoring and the understanding map

A coaching session measures two different things, and keeps them apart: how ready your document is, and how well you
understand the principles behind it. A full document you were led through is worth less than a short one you understood,
so neither figure stands in for the other.

## Readiness: a script decides

Each coach ships with a script that reads your save file and checks every part of the document. The script decides
readiness, not the coach. A persuasive person can talk a language model into "good enough"; nobody can talk a script
into it. The coach never says your document is ready unless the script said so in the same conversation.

When an answer you gave changes the score, the coach's reply opens with a short readiness line: the bar, the score
before and after, and what your answer added, such as `ready: █████░░░░░ 48% → 52%`. When the score did not change,
there is no line.

For a roadmap, the script also gives one figure per row (Direction, Now, Next and Later) and Readiness, the overall figure.
[How readiness is judged](How-Readiness-Is-Judged) explains each row. For a task brief, it gives one Readiness
percentage: the parts that pass out of all the parts a brief needs.

When you ask where you stand, the coach answers with the script's verdict in one plain sentence, such as "not yet,
three parts are open", and then asks about the most important open part. It does not read out a list of what is
missing. Finding each gap by answering is how you learn to see it next time.

Some findings are warnings, not failures: a problem that reads like something to build, too little time held back for
unplanned work, committing with low confidence, or a gap that nobody is named as closing. Warnings never block
publishing; they point at something a sceptical reader would ask about.

## Your score over time

At the end of a session the coach records a score in your save file: the date, the document's readiness, and the
understanding map's overall percentage. The first score recorded is your baseline. Each later session shows the
baseline beside today's figures, so you can see both your documents and your understanding grow.

When you start another roadmap or brief, its save file starts from the old one, so your stages, baseline and scores
carry over. You can also score a document you built without the coach against your baseline, to see what you do
unaided.

The latest score can be sent to a destination you choose in the plugin's settings. The coach shows you exactly what
would be sent and asks first. The summary holds the coach's name, a random id that names no one, the date, the two
figures, how many principles sit at each stage, your baseline, and whether the document was built with the coach. It holds
nothing of the document itself.

## The understanding map

The understanding map records where you stand on each of the principles behind a coach's document. The principles for each
coach are on its page: [Roadmap coach](Roadmap-Coach) and [Task-brief coach](Task-Brief-Coach).

Each principle sits at one stage:

| Stage | What it records |
|---|---|
| not met yet | No question has put the principle to work yet |
| not yet | You have met the principle, and no check has passed |
| Shu | You explained the principle in your own words |
| Ha | You applied it to a new case when asked, saw where it bends, or held it under pushback |
| Ri | You used it unprompted, or caught a mistake nobody pointed out |

[Shu-Ha-Ri](Shu-Ha-Ri) explains the stages in depth.

The map looks like this:

    Roadmap principles                   overall: █░░░░░░░░░ 13%
      1 Outcome, not output            [██████░░░]  Ha
      2 A measurable goal              [███░░░░░░]  Shu   <- current focus
      3 Evidence                       [███░░░░░░]  Shu
      4 Prioritising against the goal  [░░░░░░░░░]  not yet
      5 How big is each piece?                      not met yet
      6 How sure are you about when?                not met yet
      7 Direction before items         [░░░░░░░░░]  not yet
      8 What does work starting soon need?          not met yet
      9 What must you learn before it starts?       not met yet
     10 Why does later work carry no date?          not met yet

Each met principle has a bar of nine cells: none filled for not yet, three for Shu, six for Ha, nine for Ri. A principle you
have not met shows only its plain question, with no bar, so no score stands beside something you have not seen. The
overall figure is the stages earned out of the most there are, three per principle: thirty for the roadmap's ten principles and
eighteen for the task brief's six.

The coach shows the map when a stage changes, when you ask "how am I doing", and at the end of the session.

## How a stage is earned

A stage is earned only by a check, and only by the check for that stage. Checks are ordinary questions, never
announced in advance:

- **Own words:** say why something is so, without the coach's phrasing to lean on.
- **Pushback:** defend a good answer against a sceptical engineer or manager, refine it, or concede.
- **A new case:** put a principle you have met to work on a different item or request.
- **Contradiction:** a later answer of yours disagrees with an earlier one, and the coach asks about that.

Each check moves a principle up one stage at most. A failed check drops a principle one stage and sends it back to questions
on that point; passing the right check earns the stage back. Saying "I get it now" earns nothing, and neither does an
answer the coach led you to. The map measures you, not the file.

## Sources

A map of what a learner has shown, with a bar for each skill, an overall percentage and levels earned only by checks,
follows the [Socratic tutor skill](https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md)
published by Jane Street under the MIT licence; no text from it is included. The stages are Shu, Ha and Ri, from
Japanese martial arts by way of Alistair Cockburn, who brought them into software in *Agile Software Development: The
Cooperative Game* (Addison-Wesley, second edition 2006); Martin Fowler's short
[Shu Ha Ri](https://martinfowler.com/bliki/ShuHaRi.html) explains them and credits him. Leaving readiness to a script,
keeping it apart from understanding, and how a score is recorded and sent are this plugin's own choices.
