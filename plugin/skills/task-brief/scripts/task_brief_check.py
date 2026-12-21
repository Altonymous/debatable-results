#!/usr/bin/env python3
"""Decides whether a task brief is ready to hand to an agent.

The coach asks questions and records the answers; this script applies the gates. Keeping the decision in
code means the same brief always gets the same verdict, and nobody can talk their way past a gate.

Usage:
    task_brief_check.py check brief.json [--json]
    task_brief_check.py render brief.json [--html [--date YYYY-MM-DD]]
    task_brief_check.py template [--from old.save.json]
    task_brief_check.py score brief.save.json [--document other.json] [--date YYYY-MM-DD]

Exit status: 0 ready to hand over, 1 one or more gates fail, 2 the file cannot be read as a task brief.

Standard library only, so it runs wherever the skill is installed with nothing to download.
Each gate cites the requirement it implements (R numbers, from docs/requirements/ in the project repository).
"""

import argparse
import html
import json
import re
import secrets
import sys
import time
from datetime import date
from pathlib import Path

CHECK_KINDS = ("command", "manual")

# Thresholds. Each is listed in references/readiness-gates.md and rests on a requirement in docs/requirements/;
# a test keeps the two in step, so change the requirement first.
MIN_OUTCOME_WORDS = 6
MIN_REASON_WORDS = 6
MIN_CRITERION_WORDS = 4
MAX_DONE_CRITERIA = 5
MAX_PLACES_IN_SCOPE = 8
ACTIVITY_VERBS = ("refactor", "look into", "work on", "investigate", "explore", "research", "clean up", "try")
VAGUE_WORDS = ("works", "working", "clean", "cleaner", "properly", "as expected", "better")
LISTS = ("context", "checks", "done", "open_questions")


class NotABrief(Exception):
    """The file is not shaped like a task brief, so no verdict can be given."""


# The understanding map's principles, keyed in the order references/learning.md lists them (R36).
COACH = "task-brief"
IDEAS = ("outcome", "boundaries", "context", "done", "self_check", "one_task")


def text(value):
    return value.strip() if isinstance(value, str) else ""


def words(value):
    return len(text(value).split())


def day(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def obj(value):
    return value if isinstance(value, dict) else {}


def rows(value):
    return value if isinstance(value, list) else []


def entries(value):
    """The entries of a list that hold text, so a list of blanks counts as empty."""
    return [text(entry) for entry in rows(value) if text(entry)]


def missing(parts):
    """Joins the names of the parts that are absent, or returns None when nothing is."""
    absent = [name for name, present in parts if not present]
    return ", ".join(absent) if absent else None


def check_ids(brief):
    return {text(obj(check).get("id")) for check in rows(brief.get("checks"))} - {""}


# ---- Gates ---------------------------------------------------------------------------------------------------------


def states_the_outcome(brief):
    gaps = missing(
        [
            ("a title", text(brief.get("title"))),
            (f"an outcome of at least {MIN_OUTCOME_WORDS} words", words(brief.get("outcome")) >= MIN_OUTCOME_WORDS),
            (f"a reason of at least {MIN_REASON_WORDS} words", words(brief.get("reason")) >= MIN_REASON_WORDS),
        ]
    )
    return "The brief is missing " + gaps if gaps else None


def draws_its_boundaries(brief):
    scope = obj(brief.get("scope"))
    gaps = missing(
        [
            ("a place in scope (a path, module or area)", entries(scope.get("in"))),
            ("something out of scope", entries(scope.get("out"))),
            ('its constraints (or the single entry "none")', entries(scope.get("constraints"))),
        ]
    )
    return "The scope is missing " + gaps if gaps else None


def gives_starting_context(brief):
    context = rows(brief.get("context"))
    if not context:
        return "No starting point: name a file, document or command the agent reads first"
    for place, entry in enumerate(context, 1):
        gaps = missing([("what to read", text(obj(entry).get("source"))), ("why it matters", text(obj(entry).get("why")))])
        if gaps:
            return f"Starting point {place} is missing {gaps}"
    return None


def check_gaps(check):
    kind = text(check.get("kind")).lower()
    if kind == "command":
        return missing([("the command", text(check.get("command"))), ("the expected exit status or output", text(check.get("expect")))])
    if kind == "manual":
        return missing([("the step", text(check.get("step"))), ("the result to observe", text(check.get("observe"))), ("who does it", text(check.get("by")))])
    return "a kind of command or manual"


def says_how_it_is_checked(brief):
    checks = rows(brief.get("checks"))
    if not checks:
        return "No checks: say how the work will be checked"
    seen = set()
    for place, check in enumerate(checks, 1):
        check = obj(check)
        name = text(check.get("id"))
        if not name:
            return f"Check {place} has no id"
        if name in seen:
            return f"Two checks share the id {name}"
        seen.add(name)
        gaps = check_gaps(check)
        if gaps:
            return f"Check {name} is missing {gaps}"
    return None


def agent_can_check_itself(brief):
    if any(text(obj(check).get("kind")).lower() == "command" for check in rows(brief.get("checks"))):
        return None
    if text(brief.get("no_command_reason")):
        return None
    return "No check is a command the agent can run itself, and no reason says why none can be"


def says_what_done_looks_like(brief):
    done = rows(brief.get("done"))
    if not done:
        return "No done criteria: say what someone will see when the work is done"
    known = check_ids(brief)
    for place, entry in enumerate(done, 1):
        entry = obj(entry)
        if words(entry.get("criterion")) < MIN_CRITERION_WORDS:
            return f"Done criterion {place} is missing or shorter than {MIN_CRITERION_WORDS} words"
        named = [text(name) for name in rows(entry.get("checked_by")) if text(name)]
        if not named:
            return f"Done criterion {place} names no check that covers it"
        absent = [name for name in named if name not in known]
        if absent:
            return f"Done criterion {place} names {', '.join(absent)}, which is not a check in the brief"
    return None


def is_one_task(brief):
    done, places = len(rows(brief.get("done"))), len(entries(obj(brief.get("scope")).get("in")))
    if done > MAX_DONE_CRITERIA:
        return f"{done} done criteria; more than {MAX_DONE_CRITERIA} is probably more than one task, so split it into several briefs"
    if places > MAX_PLACES_IN_SCOPE:
        return f"{places} places in scope; more than {MAX_PLACES_IN_SCOPE} is probably more than one task, so split it into several briefs"
    return None


def blocks(entry):
    return entry.get("blocking") is True


def open_questions_can_be_chased(brief):
    for place, entry in enumerate(rows(brief.get("open_questions")), 1):
        entry = obj(entry)
        if isinstance(entry.get("blocking"), str):
            return f'Open question {place} has blocking written as text ("{entry["blocking"]}"); it is true or false'
        gaps = missing(
            [
                ("the question", text(entry.get("question"))),
                ("a named owner", text(entry.get("owner"))),
                ("a due date (YYYY-MM-DD)", day(entry.get("due"))),
                ("blocking, or what the agent should assume until it is answered", blocks(entry) or text(entry.get("assumption"))),
            ]
        )
        if gaps:
            return f"Open question {place} is missing {gaps}"
    return None


def nothing_blocks(brief):
    blocking = [text(obj(entry).get("question")) or "an unnamed question" for entry in rows(brief.get("open_questions")) if blocks(obj(entry))]
    if blocking:
        return "Waiting on an answer that blocks the work: " + "; ".join(blocking)
    return None


def names_who_accepts(brief):
    return None if text(brief.get("owner")) else "No named owner to answer the agent's questions and accept the work"


# id, requirement, what it checks, the check.
BRIEF_GATES = [
    ("G01", "R27", "States the outcome, as a result, and why it is wanted", states_the_outcome),
    ("G02", "R28", "Says what is in scope, what is out, and the constraints", draws_its_boundaries),
    ("G03", "R29", "Gives the agent its starting context, each with a reason", gives_starting_context),
    ("G04", "R30", "Every check is complete: a command with its expected result, or a manual step with who does it", says_how_it_is_checked),
    ("G05", "R30", "At least one check is a command the agent can run, or the brief says why none can be", agent_can_check_itself),
    ("G06", "R31", "Every done criterion is observable and covered by a check that exists", says_what_done_looks_like),
    ("G07", "R32", "Small enough to be one task", is_one_task),
    ("G08", "R33", "Every open question has an owner, a due date, and is blocking or says what to assume", open_questions_can_be_chased),
    ("G09", "R33", "No open question blocks the work", nothing_blocks),
    ("G10", "R34", "Names who accepts the work", names_who_accepts),
]


def read_structure(brief):
    """Raises NotABrief when the file cannot be judged at all."""
    if not isinstance(brief, dict):
        raise NotABrief("the file must hold one JSON object")
    try:
        read_progress(brief, IDEAS)
    except NotASaveFile as error:
        raise NotABrief(str(error)) from error
    for name in LISTS:
        if name in brief and not isinstance(brief[name], list):
            raise NotABrief(f"'{name}' must be a list")
    if "scope" in brief and not isinstance(brief["scope"], dict):
        raise NotABrief("'scope' must be an object with in, out and constraints")
    for name in ("in", "out", "constraints"):
        if not isinstance(obj(brief.get("scope")).get(name, []), list):
            raise NotABrief(f"'scope.{name}' must be a list")


def starts_with_activity(outcome):
    lowered = text(outcome).lower()
    return next((verb for verb in ACTIVITY_VERBS if re.match(rf"{verb}\b", lowered)), None)


def warnings_for(brief):
    found = []
    verb = starts_with_activity(brief.get("outcome"))
    if verb:
        found.append({"id": "W01", "message": f'The outcome starts with "{verb}", which describes effort; say what will be true when it is done'})
    for place, entry in enumerate(rows(brief.get("done")), 1):
        criterion = text(obj(entry).get("criterion")).lower()
        vague = next((word for word in VAGUE_WORDS if re.search(rf"\b{word}\b", criterion)), None)
        if vague:
            found.append({"id": "W02", "message": f'Done criterion {place} rests on "{vague}"; say what someone will see'})
    if re.search(r"\band\b", text(brief.get("outcome")).lower()):
        found.append({"id": "W03", "message": 'The outcome is joined by "and"; it may be two tasks'})
    return found


def chase(entry):
    return f"{text(entry.get('owner')) or 'nobody'}, by {entry.get('due') or 'no date'}: {text(entry.get('question'))}"


def check(brief):
    read_structure(brief)
    failed = []
    for gate, requirement, _what, test in BRIEF_GATES:
        message = test(brief)
        if message:
            failed.append({"gate": gate, "requirement": requirement, "message": message})
    total = len(BRIEF_GATES)
    return {
        "title": text(brief.get("title")) or "Untitled task brief",
        "ready": not failed,
        "score": {"passed": total - len(failed), "total": total},
        "brief": {"passed": total - len(failed), "total": total, "failed": failed},
        "waiting_on": [chase(obj(entry)) for entry in rows(brief.get("open_questions")) if blocks(obj(entry))],
        "warnings": sorted(warnings_for(brief), key=lambda warning: warning["id"]),
    }


def bar(passed, total, width=10):
    filled = round(width * passed / total) if total else 0
    return "█" * filled + "░" * (width - filled)


def percent(score):
    return round(100 * score["passed"] / score["total"])


def report(result):
    score = result["score"]
    lines = [
        f"Task brief: {result['title']}",
        f"ready: {bar(score['passed'], score['total'])} {percent(score)}%",
        "-" * 66,
        "READY TO HAND OVER" if result["ready"] else f"NOT READY TO HAND OVER: {len(result['brief']['failed'])} part(s) missing",
    ]
    lines += [f"  {f['message']}" for f in result["brief"]["failed"]]
    if result["waiting_on"]:
        lines.append("Waiting on")
        lines += [f"  {wait}" for wait in result["waiting_on"]]
    if result["warnings"]:
        lines.append("Warnings (these do not block handing over)")
        lines += [f"  {w['message']}" for w in result["warnings"]]
    return "\n".join(lines)


def shown(value):
    return text(value) or "not set"


def bullets(values, empty):
    found = entries(values)
    return [f"- {value}" for value in found] if found else [f"- {empty}"]


def check_line(check):
    check = obj(check)
    name = text(check.get("id")) or "?"
    if text(check.get("kind")).lower() == "command":
        return f"- **{name}** (command): `{shown(check.get('command'))}`, expect {shown(check.get('expect'))}"
    return f"- **{name}** (manual, by {shown(check.get('by'))}): {shown(check.get('step'))}; observe {shown(check.get('observe'))}"


def question_line(entry):
    then = "blocks the work" if blocks(entry) else f"until then, assume: {shown(entry.get('assumption'))}"
    return f"- {shown(entry.get('question'))} (owner: {shown(entry.get('owner'))}, due: {shown(entry.get('due'))}; {then})"


def render(brief):
    """The brief as a page an agent and a person read. A brief that fails its gates is still rendered, marked as a draft."""
    result = check(brief)
    scope = obj(brief.get("scope"))
    out = [f"# {result['title']}", ""]
    if not result["ready"]:
        out += ["> **Draft, not ready to hand over.** The gaps are listed at the end.", ""]
    out += [f"**Accepted by:** {shown(brief.get('owner'))}  ", f"**Serves:** {text(brief.get('serves')) or 'nothing named'}", ""]
    out += ["## Outcome", "", text(brief.get("outcome")) or "Not set.", "", "## Why", "", text(brief.get("reason")) or "Not set.", ""]
    out += ["## Scope", "", "In scope:", "", *bullets(scope.get("in"), "not set"), "", "Out of scope:", "", *bullets(scope.get("out"), "not set")]
    out += ["", "Constraints:", "", *bullets(scope.get("constraints"), "not set"), "", "## Start here", ""]
    context = [obj(entry) for entry in rows(brief.get("context"))]
    out += [f"- `{shown(entry.get('source'))}`: {shown(entry.get('why'))}" for entry in context] or ["- not set"]
    out += ["", "## Checks", ""]
    out += [check_line(entry) for entry in rows(brief.get("checks"))] or ["- not set"]
    if text(brief.get("no_command_reason")):
        out += ["", f"No command check, because {text(brief.get('no_command_reason'))}"]
    out += ["", "## Done when", ""]
    done = [obj(entry) for entry in rows(brief.get("done"))]
    out += [f"- {shown(entry.get('criterion'))} (checked by {', '.join(entries(entry.get('checked_by'))) or 'no check'})" for entry in done] or ["- not set"]
    questions = [obj(entry) for entry in rows(brief.get("open_questions"))]
    if questions:
        out += ["", "## Open questions", "", *[question_line(entry) for entry in questions]]
    if not result["ready"]:
        out += ["", "## Gaps to close before handing over", "", *[f"- {f['message']}" for f in result["brief"]["failed"]]]
    return "\n".join(out) + "\n"


PAGE_TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "brief-template.html"
# One stylesheet for every coach page, so the pages cannot drift apart in look. It ships in the roadmap skill's assets.
PAGE_STYLE = PAGE_TEMPLATE.parent.parent.parent / "roadmap" / "assets" / "page-style.html"
STYLE_SLOT = "<!-- SHARED STYLE -->"
# The names of the parts, one per gate in BRIEF_GATES order; references/brief-file.md ("The page") lists the same table.
CHIPS = {
    "G01": "Outcome",
    "G02": "Scope",
    "G03": "Start Here",
    "G04": "Checks Complete",
    "G05": "A Check the Agent Runs",
    "G06": "Done When",
    "G07": "One Task",
    "G08": "Questions Owned",
    "G09": "Nothing Blocking",
    "G10": "Accepted By",
}
# Where a failing part's name shows as a chip, when no empty value on the page already reads "none recorded" for it.
# G02 and G10 fail only on an empty value, so they never need one; G09 shows as the "Yes" beside its question.
NAMED_UNDER = {"G01": "outcome-chip", "G07": "outcome-chip", "G03": "start-chip", "G04": "check-chip", "G05": "check-chip", "G06": "done-chip", "G08": "question-chip"}
NOTE = re.compile(r"<!-- TEMPLATE NOTE.*?-->\n", re.DOTALL)
PART = re.compile(r"<!-- REPEAT ([\w-]+) -->(.*?)<!-- END \1 -->|\{\{(\w+)\}\}", re.DOTALL)


def fill(page, values):
    """Copies each REPEAT block once per entry values[name] lists, and puts each {{name}} value in, escaped.

    One pass, so text from the save file is never read again as a part of the template."""

    def part(match):
        if match.group(3):
            return html.escape(str(values[match.group(3)]))
        return "".join(fill(match.group(2), {**values, **entry}) for entry in values[match.group(1)])

    return PART.sub(part, page)


def page_template():
    """The page's template with the plugin's shared stylesheet put in at its slot, so the printed page is one file."""
    page = NOTE.sub("", PAGE_TEMPLATE.read_text(encoding="utf-8"))
    return page.replace(STYLE_SLOT, PAGE_STYLE.read_text(encoding="utf-8").strip(), 1)


def one(flag):
    return [{}] if flag else []


def cells(*pairs):
    """Each value with its has-/no- flags, so an empty one can show "none recorded" in its place."""
    values = {}
    for name, value in pairs:
        values |= {name: value, f"has-{name}": one(value), f"no-{name}": one(not value)}
    return values


def gap(*rows_of_cells):
    """True when any of these values reads "none recorded" on the page."""
    return any(flag for row in rows_of_cells for name, flag in row.items() if name.startswith("no-"))


def listing(values):
    return [{"entry": "None" if value.lower() == "none" else value} for value in entries(values)]


def check_row(entry):
    kind = text(entry.get("kind")).lower()
    command = kind == "command"
    return cells(
        ("id", text(entry.get("id"))),
        ("kind", {"command": "Command", "manual": "By hand"}.get(kind, "")),
        ("run", text(entry.get("command" if command else "step"))),
        ("expect", text(entry.get("expect" if command else "observe"))),
        ("by", "The agent" if command else text(entry.get("by"))),
    )


def question_row(entry):
    # A blocking question has nothing to assume, so its dash is a value, not a gap.
    assumption = "\u2014" if blocks(entry) else text(entry.get("assumption"))
    row = cells(("question", text(entry.get("question"))), ("owner", text(entry.get("owner"))), ("due", text(entry.get("due"))), ("assumption", assumption))
    return row | {"blocking": "Yes" if blocks(entry) else "No"}


def page_values(brief, result, today):
    """Every value on the HTML page, from the brief and its check result only."""
    scope, score = obj(brief.get("scope")), result["score"]
    failed = {entry["gate"] for entry in result["brief"]["failed"]}
    outcome = cells(("outcome", text(brief.get("outcome"))), ("reason", text(brief.get("reason"))))
    lists = {name: listing(scope.get(key)) for name, key in (("in-scope", "in"), ("out-of-scope", "out"), ("constraint", "constraints"))}
    context = [cells(("source", text(entry.get("source"))), ("why", text(entry.get("why")))) for entry in map(obj, rows(brief.get("context")))]
    checks = [check_row(obj(entry)) for entry in rows(brief.get("checks"))]
    done = [
        cells(("criterion", text(entry.get("criterion"))), ("checked_by", ", ".join(entries(entry.get("checked_by"))))) for entry in map(obj, rows(brief.get("done")))
    ]
    questions = [question_row(entry) for entry in sorted(map(obj, rows(brief.get("open_questions"))), key=lambda entry: not blocks(entry))]
    reason = text(brief.get("no_command_reason"))
    shown_in_place = {
        "G01": gap(outcome),
        "G03": not context or gap(*context),
        "G04": not checks or gap(*checks),
        "G06": not done or gap(*done),
        "G08": gap(*questions),
    }
    named = {place: [] for place in NAMED_UNDER.values()}
    for gate, place in NAMED_UNDER.items():
        if gate in failed and not shown_in_place.get(gate):
            named[place].append({"chip": CHIPS[gate]})
    return {
        "title": result["title"],
        "draft": one(not result["ready"]),
        "updated": today,
        "pct": percent(score),
        "ready": one(result["ready"]),
        **cells(("owner", text(brief.get("owner"))), ("serves", text(brief.get("serves")))),
        **outcome,
        **lists,
        **{f"{flag}-{name}": one(bool(listed) == (flag == "has")) for name, listed in lists.items() for flag in ("has", "no")},
        "context": context,
        "no-context": one(not context),
        "check": checks,
        "no-check": one(not checks),
        "no-command": [{"reason": reason}] if reason else [],
        "done": done,
        "no-done": one(not done),
        "question": questions,
        "no-question": one(not questions),
        **named,
    }


def render_html(brief, today):
    """The brief as one static HTML page, from assets/brief-template.html and the shared stylesheet. The draft mark stays until it is ready."""
    return fill(page_template(), page_values(brief, check(brief), today))


TEMPLATE = {
    "title": "",
    "owner": "",
    "serves": "",
    "outcome": "",
    "reason": "",
    "scope": {"in": [], "out": [], "constraints": []},
    "context": [],
    "checks": [],
    "no_command_reason": "",
    "done": [],
    "open_questions": [],
}


# ---- Save file (R39, R41, R42, R44) ------------------------------------------------------------------------------
# The document plus one top-level "progress" key; the gates never read it. Each coach's script carries this block and
# imports only the standard library, so a coach runs from its own script alone; a test keeps the copies identical.

SAVE_VERSION = 2
SUMMARY_SCHEMA = 2
SENDING = ("not asked", "yes", "no")
STAGES = ("not met yet", "not yet", "Shu", "Ha", "Ri")
POINTS = {"not met yet": 0, "not yet": 0, "Shu": 1, "Ha": 2, "Ri": 3}


class NotASaveFile(ValueError):
    pass


def new_progress(ideas):
    return {
        "save_version": SAVE_VERSION,
        "guide_given": False,
        "stages_explained": False,
        "ideas": {idea: "not met yet" for idea in ideas},
        "focus": "",
        "notes": [],
        "stopped_at": "",
        "baseline": None,
        "scores": [],
        "learner_id": secrets.token_hex(16),
        "sending": "not asked",
        "summaries": [],
    }


def score_entry(value, where):
    if not isinstance(value, dict):
        raise NotASaveFile(f"{where} is not an object")
    if not isinstance(value.get("date"), str) or not _is_day(value["date"]):
        raise NotASaveFile(f"{where} needs a date like 2027-01-31")
    # A readiness of null is a score with no figure yet: a roadmap with nothing in a lane (owner, 2026-12-20).
    if "readiness_pct" in value and value["readiness_pct"] is None:
        fields = ("map_pct",)
    else:
        fields = ("readiness_pct", "map_pct")
    for field in fields:
        if not isinstance(value.get(field), int) or isinstance(value.get(field), bool) or not 0 <= value[field] <= 100:
            raise NotASaveFile(f"{where} needs {field} as a whole number from 0 to 100")
    return value


def _is_day(value):
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def upgrade_progress(progress, ideas):
    """Version 1 named only the principles a coach had then; a principle added since starts not met (#160)."""
    if progress.get("save_version") == 1 and isinstance(progress.get("ideas"), dict):
        for idea in ideas:
            progress["ideas"].setdefault(idea, "not met yet")
        progress["save_version"] = SAVE_VERSION


def read_progress(document, ideas):
    """The document's progress, checked; None when it has none (a document saved before R39)."""
    if "progress" not in document:
        return None
    progress = document["progress"]
    if not isinstance(progress, dict):
        raise NotASaveFile("progress is not an object")
    upgrade_progress(progress, ideas)
    if progress.get("save_version") != SAVE_VERSION:
        raise NotASaveFile(f"progress.save_version must be {SAVE_VERSION}")
    for flag in ("guide_given", "stages_explained"):
        if not isinstance(progress.get(flag), bool):
            raise NotASaveFile(f"progress.{flag} must be true or false")
    stages = progress.get("ideas")
    if not isinstance(stages, dict) or set(stages) != set(ideas):
        raise NotASaveFile(f"progress.ideas must name exactly these principles: {', '.join(ideas)}")
    for idea, stage in stages.items():
        if stage not in STAGES:
            raise NotASaveFile(f"progress.ideas.{idea} must be one of: {', '.join(STAGES)}")
    if progress.get("focus") not in ("", *ideas):
        raise NotASaveFile("progress.focus must be empty or one of the principles")
    if not isinstance(progress.get("notes"), list) or not all(isinstance(note, str) for note in progress["notes"]):
        raise NotASaveFile("progress.notes must be a list of text")
    if not isinstance(progress.get("stopped_at"), str):
        raise NotASaveFile("progress.stopped_at must be text")
    if progress.get("baseline") is not None:
        score_entry(progress["baseline"], "progress.baseline")
    scores = progress.get("scores")
    if not isinstance(scores, list):
        raise NotASaveFile("progress.scores must be a list")
    for place, entry in enumerate(scores, 1):
        score_entry(entry, f"progress.scores entry {place}")
        if not isinstance(entry.get("with_coach"), bool):
            raise NotASaveFile(f"progress.scores entry {place} needs with_coach as true or false")
    if "learner_id" in progress and not re.fullmatch(r"[0-9a-f]{32}", str(progress["learner_id"])):
        raise NotASaveFile("progress.learner_id must be 32 lowercase hex characters, as the template writes it")
    if progress.get("sending", "not asked") not in SENDING:
        raise NotASaveFile(f"progress.sending must be one of: {', '.join(SENDING)}")
    if not isinstance(progress.get("summaries", []), list) or not all(isinstance(entry, dict) for entry in progress.get("summaries", [])):
        raise NotASaveFile("progress.summaries must be a list of objects, written by the score command")
    return progress


def map_pct(progress, ideas):
    earned = sum(POINTS[progress["ideas"][idea]] for idea in ideas)
    return round(100 * earned / (3 * len(ideas)))


def stage_counts(progress, ideas):
    stages = [progress["ideas"][idea] for idea in ideas]
    return {"not_yet": sum(stage in ("not met yet", "not yet") for stage in stages), **{stage: stages.count(stage) for stage in ("Shu", "Ha", "Ri")}}


def record_score(progress, ideas, readiness_pct, day, with_coach, coach):
    """Adds one score; the first one ever recorded is also the baseline (R41). Also adds its summary (R42)."""
    entry = {"date": day, "readiness_pct": readiness_pct, "map_pct": map_pct(progress, ideas), "with_coach": with_coach}
    progress["scores"].append(entry)
    if progress["baseline"] is None:
        progress["baseline"] = {key: entry[key] for key in ("date", "readiness_pct", "map_pct")}
    progress.setdefault("learner_id", secrets.token_hex(16))
    progress.setdefault("sending", "not asked")
    progress.setdefault("summaries", []).append(
        {
            "schema": SUMMARY_SCHEMA,
            "id": secrets.token_hex(8),
            "coach": coach,
            "learner_id": progress["learner_id"],
            "date": day,
            "readiness_pct": entry["readiness_pct"],
            "map_pct": entry["map_pct"],
            "stages": stage_counts(progress, ideas),
            "baseline_readiness_pct": progress["baseline"]["readiness_pct"],
            "baseline_map_pct": progress["baseline"]["map_pct"],
            "with_coach": with_coach,
        }
    )
    return entry


def otlp_body(summary, time_unix_nano):
    """One OTLP log record whose body is the summary as JSON (OTLP/HTTP JSON encoding: int64 values as strings)."""

    def value(item):
        if isinstance(item, bool):
            return {"boolValue": item}
        if isinstance(item, int):
            return {"intValue": str(item)}
        return {"stringValue": str(item)}

    flat = {key: item for key, item in summary.items() if key != "stages" and item is not None} | {f"stages.{key}": item for key, item in summary["stages"].items()}
    return {
        "resourceLogs": [
            {
                "resource": {"attributes": [{"key": "service.name", "value": {"stringValue": "coach-scores"}}]},
                "scopeLogs": [
                    {
                        "scope": {"name": "score-summary", "version": str(summary["schema"])},
                        "logRecords": [
                            {
                                "timeUnixNano": str(time_unix_nano),
                                "severityNumber": 9,
                                "severityText": "INFO",
                                "body": {"stringValue": json.dumps(summary, sort_keys=True)},
                                "attributes": [{"key": key, "value": value(flat[key])} for key in sorted(flat)],
                            }
                        ],
                    }
                ],
            }
        ]
    }


def score_line(progress, entry):
    base = progress["baseline"]

    def readiness(score):
        return "—" if score["readiness_pct"] is None else f"{score['readiness_pct']}%"

    return (
        f"baseline: readiness {readiness(base)}, understanding {base['map_pct']}% ({base['date']})\n"
        f"now:      readiness {readiness(entry)}, understanding {entry['map_pct']}% ({entry['date']}"
        f"{'' if entry['with_coach'] else ', built without the coach'})"
    )


def carried(template, old_document, ideas):
    """A new document that keeps the person's progress: their stages, baseline and scores, not the old session's place."""
    progress = read_progress(old_document, ideas) or new_progress(ideas)
    fresh = json.loads(json.dumps(template))
    fresh["progress"] = {**progress, "focus": "", "stopped_at": ""}
    return fresh


def add_commands(commands):
    starting = commands.choices["template"]
    starting.add_argument("--from", dest="carry_from", metavar="SAVE_FILE", help="keep the person's progress from this save file")
    scoring = commands.add_parser("score", help="record this session's score in the save file; the first is the baseline")
    scoring.add_argument("file")
    scoring.add_argument("--document", help="score this document, built without the coach, against the save file's baseline")
    scoring.add_argument("--date", help="the session's date, YYYY-MM-DD; today when left out")
    showing = commands.add_parser("summary", help="print the latest score summary, exactly as it would be sent")
    showing.add_argument("file")
    showing.add_argument("--otlp", action="store_true", help="print it as the OTLP/HTTP JSON body, to push it yourself")


def template_with_progress(template, ideas, carry_from, load):
    if carry_from:
        return carried(template, load(carry_from), ideas)
    return {**json.loads(json.dumps(template)), "progress": new_progress(ideas)}


def summary_command(args, ideas, load):
    """Prints the latest summary (R44, R45). Returns the exit status: 0 printed, 2 there is none or the file is bad."""
    progress = read_progress(load(args.file), ideas)
    if not progress or not progress.get("summaries"):
        raise NotASaveFile(f"{args.file} has no score summary yet; run the score command first")
    latest = progress["summaries"][-1]
    print(json.dumps(otlp_body(latest, time.time_ns()) if args.otlp else latest, indent=2, sort_keys=True))
    return 0


def score_command(args, ideas, load, check, coach):
    """Runs the score command. Returns the exit status: 0 recorded, 2 a file could not be read or written."""
    saved = load(args.file)
    progress = read_progress(saved, ideas)
    if progress is None:
        raise NotASaveFile(f"{args.file} has no progress section; start one with the template command")
    day = args.date or date.today().isoformat()
    if not _is_day(day):
        raise NotASaveFile("--date needs a date like 2027-01-31")
    scored = load(args.document) if args.document else saved
    result = check(scored)
    # A coach whose overall is not a plain count of parts (the roadmap's average of its rows, #157) gives it as pct.
    readiness = result["score"].get("pct", round(100 * result["score"]["passed"] / result["score"]["total"]))
    entry = record_score(progress, ideas, readiness, day, with_coach=not args.document, coach=coach)
    try:
        with open(args.file, "w", encoding="utf-8") as handle:
            json.dump(saved, handle, indent=2)
            handle.write("\n")
    except OSError as error:
        raise NotASaveFile(f"cannot write {args.file}: {error.strerror}") from error
    print(score_line(progress, entry))
    return 0


# ---- End of save file ---------------------------------------------------------------------------------------------


def load(path):
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except OSError as error:
        raise NotABrief(f"cannot read {path}: {error.strerror}") from error
    except ValueError as error:
        raise NotABrief(f"{path} is not valid JSON: {error}") from error


def main(argv=None):
    parser = argparse.ArgumentParser(description="Readiness check for a task brief file.")
    commands = parser.add_subparsers(dest="command", required=True)
    checking = commands.add_parser("check", help="check readiness and print the verdict")
    checking.add_argument("file")
    checking.add_argument("--json", action="store_true", help="print the result as JSON")
    rendering = commands.add_parser("render", help="print the brief as a Markdown page, or with --html as an HTML page")
    rendering.add_argument("file")
    rendering.add_argument("--html", action="store_true", help="print the HTML page instead")
    rendering.add_argument("--date", help="the Updated date on the HTML page, YYYY-MM-DD; today by default")
    commands.add_parser("template", help="print an empty task brief file")
    add_commands(commands)
    args = parser.parse_args(argv)
    try:
        if args.command == "template":
            print(json.dumps(template_with_progress(TEMPLATE, IDEAS, args.carry_from, load), indent=2))
            return 0
        if args.command == "score":
            return score_command(args, IDEAS, load, check, COACH)
        if args.command == "summary":
            return summary_command(args, IDEAS, load)
        brief = load(args.file)
        if args.command == "render" and args.html:
            if args.date is not None and day(args.date) is None:
                print("task_brief_check: --date needs a date like 2027-01-31", file=sys.stderr)
                return 2
            sys.stdout.write(render_html(brief, args.date or date.today().isoformat()))
            return 0
        if args.command == "render":
            sys.stdout.write(render(brief))
            return 0
        result = check(brief)
    except (NotABrief, NotASaveFile) as error:
        print(f"task_brief_check: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2) if args.json else report(result))
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
