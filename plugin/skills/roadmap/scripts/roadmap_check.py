#!/usr/bin/env python3
"""Decides whether a roadmap file is ready to publish.

The coach asks questions and records the answers; this script applies the gates. Keeping the decision in
code means the same roadmap always gets the same verdict, and nobody can talk their way past a gate.

Usage:
    roadmap_check.py check roadmap.json [--json]
    roadmap_check.py render roadmap.json [--html [--date YYYY-MM-DD]]
    roadmap_check.py template [--from old.save.json]
    roadmap_check.py score roadmap.save.json [--document other.json] [--date YYYY-MM-DD]

Exit status: 0 ready to publish, 1 one or more gates fail, 2 the file cannot be read as a roadmap.

Standard library only, so it runs wherever the skill is installed with nothing to download.
Each gate cites the requirement it implements (R numbers, from docs/requirements/ in the project repository).
"""

import argparse
import copy
import html
import json
import re
import secrets
import sys
import time
from datetime import date, timedelta
from pathlib import Path

HORIZONS = ("now", "next", "later")
RISKS = ("value", "usability", "feasibility", "viability")
CONFIDENCE = ("low", "medium", "high")
# The readiness rows (R16 amendment, #157). An item with no horizon is an Idea: outside the rows and the score.
SECTIONS = ("direction", "now", "next", "later")
OLD_GOAL_ID = "goal-1"

# Thresholds. Each is listed in references/readiness-gates.md and rests on a requirement in docs/requirements/;
# a test keeps the three in step, so change the requirement first.
MIN_PROBLEM_WORDS = 6
MIN_BUFFER_PCT = 20
MIN_RANGE_CONFIDENCE = 50
OUTPUT_VERBS = ("add", "build", "create", "deliver", "develop", "implement", "launch", "migrate", "redesign", "release", "rewrite", "ship")


class NotARoadmap(Exception):
    """The file is not shaped like a roadmap, so no verdict can be given."""


# The understanding map's principles, keyed in the order references/learning.md lists them (R36).
COACH = "roadmap"
IDEAS = ("outcome", "goal", "evidence", "prioritising", "sizing", "horizons", "direction", "now", "next", "later")


def text(value):
    return value.strip() if isinstance(value, str) else ""


def number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None


def day(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def obj(value):
    return value if isinstance(value, dict) else {}


def placed(item):
    """The horizon the person chose for the item, or None when they have not chosen one yet."""
    horizon = obj(item).get("horizon")
    return horizon if horizon in HORIZONS else None


def rows(value):
    return value if isinstance(value, list) else []


def missing(parts):
    """Joins the names of the parts that are absent, or returns None when nothing is."""
    absent = [name for name, present in parts if not present]
    return ", ".join(absent) if absent else None


def metric_gaps(metric):
    metric = obj(metric)
    baseline, target = number(metric.get("baseline")), number(metric.get("target"))
    gaps = missing(
        [
            ("a metric name", text(metric.get("name"))),
            ("a baseline number", baseline is not None),
            ("a target number", target is not None),
            ("where it is tracked", text(metric.get("tracked_in"))),
        ]
    )
    if gaps is None and baseline == target:
        return "a target that differs from the baseline"
    return gaps


# ---- Roadmap gates -------------------------------------------------------------------------------------------------


def goals(roadmap):
    return [obj(goal) for goal in rows(roadmap.get("goals"))]


def goal_ids(roadmap):
    return {text(goal.get("id")) for goal in goals(roadmap)} - {""}


def goal_links(item):
    """An item's links as (goal id, how it moves that goal). A file saved before several links has one `goal` and
    one `moves_goal`, read as a single link."""
    if isinstance(item.get("goals"), list):
        return [(text(obj(link).get("goal")), text(obj(link).get("moves_goal"))) for link in item["goals"]]
    return [(text(item.get("goal")), text(item.get("moves_goal")))] if text(item.get("goal")) or text(item.get("moves_goal")) else []


def served(goal):
    """The company goal ids a roadmap goal serves; a single id, as files saved before several were allowed hold, is
    read as one."""
    value = goal.get("serves")
    names = value if isinstance(value, list) else [value]
    return [text(name) for name in names if text(name)]


def goal_named(roadmap, name):
    return next((goal for goal in goals(roadmap) if text(goal.get("id")) == name), None)


def goals_are_measurable(roadmap):
    if not goals(roadmap):
        return "No roadmap goal yet; a roadmap needs at least one"
    for place, goal in enumerate(goals(roadmap), 1):
        gaps = [
            g
            for g in (
                missing([("an id", text(goal.get("id"))), ("a goal statement", text(goal.get("statement")))]),
                metric_gaps(goal.get("metric")),
                missing([("a deadline (YYYY-MM-DD)", day(goal.get("deadline")))]),
            )
            if g
        ]
        if gaps:
            return f"Goal {text(goal.get('id')) or place} is missing " + ", ".join(gaps)
    return None


def has_a_vision(roadmap):
    return None if text(roadmap.get("vision")) else "No vision yet: what the product is, for whom, and why"


def company_goals_have_sources(roadmap):
    inherited = [obj(goal) for goal in rows(roadmap.get("company_goals"))]
    if not inherited:
        return "No company goal recorded; record the ones it serves as given, or an open question asking for them"
    for place, goal in enumerate(inherited, 1):
        gaps = missing([("an id", text(goal.get("id"))), ("the goal as given", text(goal.get("statement"))), ("its source", text(goal.get("source")))])
        if gaps:
            return f"Company goal {text(goal.get('id')) or place} is missing " + gaps
    return None


def goals_serve_company_goals(roadmap):
    known = {text(obj(goal).get("id")) for goal in rows(roadmap.get("company_goals"))} - {""}
    for place, goal in enumerate(goals(roadmap), 1):
        names = served(goal)
        unknown = [name for name in names if name not in known]
        if not names or unknown:
            named = f" ({', '.join(unknown)} {'is' if len(unknown) == 1 else 'are'} not a recorded company goal)" if unknown else ""
            return f"Goal {text(goal.get('id')) or place} does not name the company goal it serves{named}"
    return None


def timeframe_is_covered(roadmap):
    timeframe = obj(roadmap.get("timeframe"))
    start, end = day(timeframe.get("start")), day(timeframe.get("end"))
    if not start or not end or not start < end:
        return "The timeframe needs a start and a later end (YYYY-MM-DD)"
    deadlines = [(text(goal.get("id")), day(goal.get("deadline"))) for goal in goals(roadmap) if day(goal.get("deadline"))]
    for name, deadline in deadlines:
        if deadline < start:
            return f"Goal {name}'s deadline ({deadline.isoformat()}) is before the timeframe starts ({start.isoformat()})"
    if deadlines and max(deadline for _name, deadline in deadlines) < end:
        return f"No goal's deadline reaches the end of the timeframe ({end.isoformat()}); the goals do not cover it"
    return None


def has_an_audience(roadmap):
    return None if text(roadmap.get("audience")) else "No audience yet: who reads this roadmap sets how much detail it needs"


def capacity_is_known(roadmap):
    capacity = obj(roadmap.get("capacity"))
    available, buffer_pct, unit = number(capacity.get("available")), number(capacity.get("buffer_pct")), text(capacity.get("unit"))
    if available is None or buffer_pct is None or not unit or not 0 <= buffer_pct < 100:
        return "Capacity needs the amount available, its unit, and the buffer held for unplanned work (percent)"
    return None


def later_goals_are_recorded(roadmap):
    for item in rows(roadmap.get("items")):
        for named, _how in goal_links(item):
            if placed(item) == "later" and named and named not in goal_ids(roadmap):
                return f"Item {item['id']} names a goal the roadmap does not have yet ({named}); record it as a goal, or as an open question blocking the roadmap"
    return None


def quarter_end(quarter):
    found = re.fullmatch(r"(\d{4})-Q([1-4])", quarter)
    if not found:
        return None
    year, number_ = int(found.group(1)), int(found.group(2))
    return (date(year + 1, 1, 1) if number_ == 4 else date(year, 3 * number_ + 1, 1)) - timedelta(days=1)


def next_ships_before_its_goal_ends(roadmap):
    for item in rows(roadmap.get("items")):
        ships = quarter_end(text(obj(item.get("timeline")).get("quarter")))
        for named, _how in goal_links(item):
            goal = goal_named(roadmap, named)
            deadline = day(obj(goal).get("deadline"))
            if placed(item) == "next" and goal and ships and deadline and ships > deadline:
                return f"Item {item['id']} ships by {ships.isoformat()}, after goal {goal['id']} ends ({deadline.isoformat()}); the goal or the timeframe is incomplete"
    return None


def has_items(roadmap):
    return None if any(placed(item) for item in roadmap["items"]) else "No items in a lane yet; an Idea moves into one only when the person directs it"


def roadmap_has_an_owner(roadmap):
    return None if text(roadmap.get("owner")) else "The roadmap is missing an owner"


def fits_capacity(roadmap):
    capacity = obj(roadmap.get("capacity"))
    available, buffer_pct, unit = number(capacity.get("available")), number(capacity.get("buffer_pct")), text(capacity.get("unit"))
    if capacity_is_known(roadmap):
        return "Cannot confirm the fit until capacity is known"
    needed = 0
    for item in rows(roadmap.get("items")):
        if obj(item).get("horizon") != "now":
            continue
        size = obj(item.get("size"))
        high = number(size.get("high"))
        if high is None:
            return f"Cannot confirm the fit: item {item.get('id')} has no upper size estimate"
        if text(size.get("unit")).lower() != unit.lower():
            return f"Cannot confirm the fit: item {item.get('id')} is sized in {text(size.get('unit')) or 'no unit'}, capacity is in {unit}"
        needed += high
    usable = available * (1 - buffer_pct / 100)
    if needed > usable:
        return f"Now items need {needed:g} {unit}; {usable:g} are available after the {buffer_pct:g}% buffer"
    return None


def question_gaps(entry):
    return missing([("the question", text(entry.get("question"))), ("a named owner", text(entry.get("owner"))), ("a due date (YYYY-MM-DD)", day(entry.get("due")))])


def open_questions_say_what_they_block(roadmap):
    """Every question says what it blocks, so an item's questions can be found (G34, G35). A question blocking the
    roadmap is asked and shown but not required to have an owner or a due date (owner, option C, for 1.0)."""
    known = {item["id"] for item in rows(roadmap.get("items"))} | {"roadmap"}
    for entry in rows(roadmap.get("open_questions")):
        entry = obj(entry)
        if text(entry.get("blocks")):
            written = entry["blocks"]
            return f'An open question has blocks written as text ("{written}"); blocks is always a list, such as ["{written}"]'
        if not rows(entry.get("blocks")):
            return "An open question is missing what it blocks (item ids, or 'roadmap')"
        for target in entry["blocks"]:
            if target not in known:
                return f"An open question blocks {target}, which is not on the roadmap"
    return None


def needed_by(roadmap, target):
    """The date by which the item a question blocks needs its answer, with words for it; None when there is no date."""
    item = next((item for item in rows(roadmap.get("items")) if item.get("id") == target), {})
    timeline = obj(item.get("timeline"))
    kind = text(timeline.get("type")).lower()
    if item.get("horizon") == "now" and kind == "range":
        return day(timeline.get("earliest")), f"{target}'s earliest date"
    if item.get("horizon") == "now" and kind == "hard_date":
        return day(timeline.get("date")), f"{target}'s hard date"
    quarter = re.fullmatch(r"(\d{4})-Q([1-4])", text(timeline.get("quarter")))
    if item.get("horizon") == "next" and kind == "quarter" and quarter:
        return date(int(quarter.group(1)), 3 * int(quarter.group(2)) - 2, 1), f"the start of {target}'s quarter"
    return None, ""


def late_answer(roadmap, target):
    for entry in waiting_on(roadmap, target):
        due = day(entry.get("due"))
        needed, what = needed_by(roadmap, target)
        if due and needed and due > needed:
            return f"An open question blocking {target} is due {due.isoformat()}, after {what} ({needed.isoformat()})"
    return None


def waiting_on(roadmap, target, asked_only=True):
    """The open questions that block one item, or the roadmap as a whole."""
    found = [obj(entry) for entry in rows(roadmap.get("open_questions")) if target in rows(obj(entry).get("blocks"))]
    return [entry for entry in found if text(entry.get("question"))] if asked_only else found


def question_line(entry):
    blocks = ", ".join(str(target) for target in rows(entry.get("blocks"))) or "nothing named"
    return f"- {text(entry.get('question'))} (owner: {text(entry.get('owner')) or 'none'}, due: {entry.get('due') or 'no date'}, blocks: {blocks})"


def chase(entry):
    return f"{text(entry.get('owner')) or 'nobody'}, by {entry.get('due') or 'no date'}: {text(entry.get('question'))}"


# ---- Item gates ----------------------------------------------------------------------------------------------------


def states_the_problem(item, _roadmap):
    words = len(text(item.get("problem")).split())
    if words < MIN_PROBLEM_WORDS:
        return f"The problem statement is missing or too short to say who has the problem and what it costs them ({words} words)"
    return None


def traces_to_the_goal(item, roadmap):
    """Every link names a goal and says how it moves it (owner, 2026-12-20); a Later link may name a goal not recorded
    yet, which G28 raises as a Direction question."""
    links = goal_links(item)
    if not any(named for named, _how in links):
        return "Names no roadmap goal; an item with no goal is a wish"
    for named, how in links:
        if not named:
            return "A goal link names no roadmap goal"
        if named not in goal_ids(roadmap) and placed(item) not in ("later", None):
            return f"Names {named}, which is not a recorded roadmap goal"
        if not how:
            return f"Does not say how solving this moves goal {named}"
    return None


def later_has_no_date(item, _roadmap):
    kind = text(obj(item.get("timeline")).get("type")).lower()
    if kind not in ("", "none"):
        return "A Later item carries no date or quarter; a date this far out is a guess that reads as a promise"
    size = obj(item.get("size"))
    if text(size.get("label")) or number(size.get("low")) is not None or number(size.get("high")) is not None:
        return "A Later item carries no size; nobody has looked closely enough to size it"
    return None


def has_a_hypothesis(item, _roadmap):
    return None if text(item.get("solution")) else "No solution hypothesis yet"


def has_a_rough_size(item, _roadmap):
    size = obj(item.get("size"))
    sized = text(size.get("label")) or (number(size.get("low")) is not None and number(size.get("high")) is not None)
    return None if sized else "No rough size (a label such as S/M/L, or a low and high estimate)"


def next_targets_a_quarter(item, _roadmap):
    timeline = obj(item.get("timeline"))
    if text(timeline.get("type")).lower() == "quarter" and re.fullmatch(r"\d{4}-Q[1-4]", text(timeline.get("quarter"))):
        return None
    return "A Next item targets a quarter (for example 2027-Q2), not a date"


def sized_by_engineering(item, _roadmap):
    size = obj(item.get("size"))
    low, high = number(size.get("low")), number(size.get("high"))
    if low is None or high is None or not 0 < low <= high or not text(size.get("unit")):
        return "Needs a low and high estimate with a unit"
    if text(size.get("sized_by")).lower() != "engineering":
        return "The estimate must come from engineering (sized_by: engineering); ask them, do not guess"
    return None


def has_a_success_metric(item, _roadmap):
    gaps = metric_gaps(item.get("metric"))
    return "The success metric is missing " + gaps if gaps else None


def has_evidence(item, _roadmap):
    evidence = [entry for entry in rows(item.get("evidence")) if text(obj(entry).get("summary"))]
    if not evidence:
        return "No evidence that the problem is real"
    if text(item.get("confidence")).lower() not in CONFIDENCE:
        return "No stated confidence (low, medium or high)"
    return None


def risk_is_handled(name, risk):
    status = text(risk.get("status")).lower()
    if not text(risk.get("note")):
        return False
    if status == "planned":
        return bool(day(risk.get("date")) and text(risk.get("fallback")))
    return status in (("addressed",) if name == "feasibility" else ("addressed", "accepted"))


def risks_are_addressed(item, _roadmap):
    risks = obj(item.get("risks"))
    open_risks = [name for name in RISKS if not risk_is_handled(name, obj(risks.get(name)))]
    if open_risks:
        return "Risk not handled (a note saying how, and addressed, accepted, or planned with a date and a fallback): " + ", ".join(open_risks)
    return None


def names_the_chunks(item, _roadmap):
    chunks = [chunk for chunk in rows(item.get("chunks")) if text(chunk)]
    return None if chunks else "No chunks of work named at outcome level behind the approach"


def has_an_early_signal(item, _roadmap):
    seen = text(item.get("early_signal")) or any(text(obj(entry).get("summary")) for entry in rows(item.get("evidence")))
    if not seen:
        return 'No early signal yet; "nothing yet" is an answer, and becomes the first thing to learn'
    if text(item.get("confidence")).lower() not in CONFIDENCE:
        return "No stated confidence (low, medium or high)"
    return None


def says_what_it_must_learn(item, roadmap):
    if waiting_on(roadmap, item["id"]):
        return None
    return "Does not say what it must learn to reach Now: the biggest unknown, who finds out and by when, as an open question"


def waits_only_on_earlier_work(item, roadmap):
    items = {other["id"]: other for other in rows(roadmap.get("items"))}
    allowed = {"now": ("now",), "next": ("now", "next")}.get(placed(item), HORIZONS)
    for other in rows(item.get("depends_on")):
        if other not in items:
            return f"Depends on {other}, which is not on the roadmap"
        if placed(items[other]) not in allowed:
            return f"Depends on {other}, which is in {placed(items[other]) or 'no horizon yet'}; a {placed(item)} item waits only on {' or '.join(allowed)} work"
    seen, todo = set(), list(rows(item.get("depends_on")))
    while todo:
        name = todo.pop()
        if name == item["id"]:
            return "Its dependencies loop back to it"
        if name in seen or name not in items:
            continue
        seen.add(name)
        todo += rows(items[name].get("depends_on"))
    return None


def its_questions_can_be_chased(item, roadmap):
    for entry in waiting_on(roadmap, item["id"], asked_only=False):
        gaps = question_gaps(entry)
        if gaps:
            return "An open question blocking it is missing " + gaps
    return None


def its_answers_arrive_in_time(item, roadmap):
    return late_answer(roadmap, item["id"])


def nothing_open_blocks_it(item, roadmap):
    if waiting_on(roadmap, item["id"], asked_only=False):
        return "An open question blocks it; answer it, or move the item to Next"
    return None


def has_an_owner(item, _roadmap):
    return None if text(item.get("owner")) else "No named owner"


def now_has_an_honest_timeline(item, _roadmap):
    timeline = obj(item.get("timeline"))
    kind = text(timeline.get("type")).lower()
    if kind == "range":
        earliest, latest, confidence = day(timeline.get("earliest")), day(timeline.get("latest")), number(timeline.get("confidence_pct"))
        if earliest and latest and earliest < latest and confidence is not None and MIN_RANGE_CONFIDENCE <= confidence < 100:
            return None
        return f"A range needs an earliest date, a later latest date, and a confidence between {MIN_RANGE_CONFIDENCE} and 99 percent"
    if kind == "hard_date":
        if day(timeline.get("date")) and text(timeline.get("reason")):
            return None
        return "A hard date needs the date and the outside commitment that fixes it"
    return "Needs a date range with a confidence level, or a hard date with the reason it is fixed"


# id, requirement, the row it counts in, what it checks, the check. G05 is retired: order is now each item's own gate
# (G33). G03 and G07 are retired, and G02 lost the review: the not-doing list, the review and the roadmap's own open
# questions are asked and shown but required by no gate (owner, option C, for 1.0, to revisit after the release).
# G04 counts in Now and applies only once something is in Now; G06 and G08 count in no row, since neither is a
# Direction part and no single bucket owns them; while G08 fails there is no Readiness figure.
ROADMAP_GATES = [
    ("G01", "R11", "direction", "Every roadmap goal names a measure with a baseline, a different target, where it is tracked and a deadline", goals_are_measurable),
    ("G02", "R13", "direction", "The roadmap has an owner", roadmap_has_an_owner),
    ("G04", "R12", "now", "Now items fit the capacity left after the buffer for unplanned work", fits_capacity),
    ("G06", "R25", None, "Every open question says what it blocks", open_questions_say_what_they_block),
    ("G08", "R25", None, "The roadmap has at least one item", has_items),
    ("G22", "R11", "direction", "Has a vision: what the product is, for whom, and why", has_a_vision),
    ("G23", "R11", "direction", "Records the company goals it serves, each with its source", company_goals_have_sources),
    ("G24", "R11", "direction", "Every roadmap goal names the company goal it serves", goals_serve_company_goals),
    ("G25", "R11", "direction", "Has a timeframe that the goals' deadlines cover", timeframe_is_covered),
    ("G26", "R11", "direction", "Names its audience", has_an_audience),
    ("G27", "R11", "direction", "Capacity is known: the amount, its unit and the buffer", capacity_is_known),
    ("G28", "R5", "direction", "Every goal a Later item names is a recorded goal", later_goals_are_recorded),
    ("G29", "R16", "direction", "No Next item ships after the goal it serves ends", next_ships_before_its_goal_ends),
]
# "shape" gates describe how a horizon's own record is written, such as its timeline or what a Next item must still learn;
# they are skipped when asking what an item filed elsewhere would be ready for.
# G09 is retired: an item with no horizon is an Idea and meets no gate (#157).
ITEM_GATES = [
    ("G10", "R5", ("later", "next", "now"), False, "States the problem and who has it", states_the_problem),
    ("G11", "R5", ("later", "next", "now"), False, "Names a recorded roadmap goal and how it moves it", traces_to_the_goal),
    ("G12", "R10", ("later",), True, "Carries no date, quarter or size", later_has_no_date),
    ("G13", "R16", ("next", "now"), False, "Has a solution hypothesis", has_a_hypothesis),
    ("G14", "R9", ("next",), False, "Has a rough size", has_a_rough_size),
    ("G15", "R10", ("next",), True, "Targets a quarter, not a date", next_targets_a_quarter),
    ("G16", "R9", ("now",), False, "Sized by engineering with a low and high estimate", sized_by_engineering),
    ("G17", "R6", ("now",), False, "Has a success metric with a baseline, a target and where it is tracked", has_a_success_metric),
    ("G18", "R7", ("now",), False, "Has evidence and a stated confidence", has_evidence),
    ("G19", "R8", ("now",), False, "Value, usability, feasibility and viability risks are each handled", risks_are_addressed),
    ("G20", "R16", ("now",), False, "Has a named owner", has_an_owner),
    ("G21", "R10", ("now",), True, "Timeline is a range with a confidence level, or a hard date with its reason", now_has_an_honest_timeline),
    ("G30", "R16", ("now",), False, "Names the chunks of work behind the approach", names_the_chunks),
    ("G31", "R7", ("next",), False, "Has an early signal and a stated confidence", has_an_early_signal),
    ("G32", "R16", ("next",), True, "Says what it must learn to reach Now, as an open question", says_what_it_must_learn),
    ("G33", "R15", ("next", "now"), False, "Waits only on work in its own or an earlier horizon, with no loop", waits_only_on_earlier_work),
    ("G34", "R25", ("later", "next", "now"), False, "Its open questions have an owner and a due date", its_questions_can_be_chased),
    ("G35", "R25", ("next", "now"), False, "Its open questions are due before the work needs them", its_answers_arrive_in_time),
    ("G36", "R16", ("now",), False, "No open question blocks it", nothing_open_blocks_it),
]


def upgraded(roadmap):
    """A roadmap saved before #157 had one `goal`; it becomes a one-goal list that every item served. A metric saved
    with `measured_by` gets it as `tracked_in`, the owner's name for it."""
    if not isinstance(roadmap, dict):
        return roadmap
    roadmap = copy.deepcopy(roadmap)
    if "goals" not in roadmap and isinstance(roadmap.get("goal"), dict):
        roadmap["goals"] = [{"id": OLD_GOAL_ID, **roadmap.pop("goal")}]
        for item in rows(roadmap.get("items")):
            if isinstance(item, dict) and not text(item.get("goal")) and "goals" not in item:
                item["goal"] = OLD_GOAL_ID
    for holder in rows(roadmap.get("goals")) + rows(roadmap.get("items")):
        metric = holder.get("metric") if isinstance(holder, dict) else None
        if isinstance(metric, dict) and "measured_by" in metric:
            metric.setdefault("tracked_in", metric["measured_by"])
            del metric["measured_by"]
    return roadmap


def read_structure(roadmap):
    """Raises NotARoadmap when the file cannot be judged at all."""
    if not isinstance(roadmap, dict):
        raise NotARoadmap("the file must hold one JSON object")
    if not isinstance(roadmap.get("source", ""), str):
        raise NotARoadmap("'source' must be text: what the roadmap was converted from, or empty")
    for key in ("goals", "company_goals"):
        if key in roadmap and not (isinstance(roadmap[key], list) and all(isinstance(entry, dict) for entry in roadmap[key])):
            raise NotARoadmap(f"'{key}' must be a list of objects")
    names = [text(goal.get("id")) for goal in rows(roadmap.get("goals")) if text(goal.get("id"))]
    if len(names) != len(set(names)):
        raise NotARoadmap("two goals share an id")
    try:
        read_progress(roadmap, IDEAS)
    except NotASaveFile as error:
        raise NotARoadmap(str(error)) from error
    items = roadmap.get("items")
    if not isinstance(items, list):
        raise NotARoadmap("'items' must be a list")
    seen = set()
    for place, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise NotARoadmap(f"item {place} must be an object")
        name = item.get("id")
        if not isinstance(name, str) or not name.strip():
            raise NotARoadmap(f"item {place} needs a text 'id'")
        if name in seen:
            raise NotARoadmap(f"two items share the id {name}")
        seen.add(name)
        if item.get("horizon") not in HORIZONS + (None, ""):
            raise NotARoadmap(f"item {name} needs a 'horizon' of now, next or later, or none until the person chooses one")
        if "goals" in item and not (isinstance(item["goals"], list) and all(isinstance(link, dict) for link in item["goals"])):
            raise NotARoadmap(f"item {name}: 'goals' must be a list of {{goal, moves_goal}} objects")
        if not all(isinstance(other, str) for other in rows(item.get("depends_on"))):
            raise NotARoadmap(f"item {name}: 'depends_on' must list item ids")


def item_failures(item, roadmap, horizon, for_demotion=False):
    failed, total = [], 0
    for gate, requirement, horizons, shape, _what, check in ITEM_GATES:
        if horizon not in horizons or (for_demotion and shape):
            continue
        total += 1
        message = check(item, roadmap)
        if message:
            failed.append({"gate": gate, "requirement": requirement, "message": message})
    return failed, total


def ready_for(item, roadmap):
    """The most committed horizon whose bar the item clears, whatever horizon it was filed under."""
    for horizon in HORIZONS:
        failed, _total = item_failures(item, roadmap, horizon, for_demotion=horizon != placed(item))
        if not failed:
            return horizon
    return "none"


def warnings_for(roadmap):
    found = []
    buffer_pct = number(obj(roadmap.get("capacity")).get("buffer_pct"))
    if buffer_pct is not None and buffer_pct < MIN_BUFFER_PCT:
        found.append({"id": "W02", "message": f"The buffer for unplanned work is {buffer_pct:g}%; under {MIN_BUFFER_PCT}% rarely survives a quarter"})
    for item in (item for item in roadmap["items"] if placed(item)):
        words = text(item.get("problem")).split()
        if words and words[0].lower().strip(".,:") in OUTPUT_VERBS:
            found.append({"id": "W01", "message": f'Item {item["id"]}: the problem reads like something to build ("{words[0]} ..."), not a problem someone has'})
        if placed(item) == "now" and text(item.get("confidence")).lower() == "low":
            found.append({"id": "W03", "message": f"Item {item['id']}: committed to Now with low confidence; consider a smaller test first"})
    return found


def unchased(roadmap_failed, items, roadmap):
    """W04: something fails a gate and no open question says who is closing the gap."""
    found = []
    if any(f["gate"] != "G06" for f in roadmap_failed) and not waiting_on(roadmap, "roadmap"):
        found.append({"id": "W04", "message": "The roadmap has gaps and no open question blocking 'roadmap' says who is closing them"})
    for item in items:
        if item["failed"] and not item["waiting_on"]:
            found.append({"id": "W04", "message": f"Item {item['id']} has gaps and no open question blocking it says who is closing them"})
    return found


def overall(sections):
    """Readiness: the equal average of the rows that have parts (owner, #157), so a full lane cannot lift weak
    Direction. Direction always has parts; an empty lane is left out. With no item in any lane there is no Readiness
    figure (owner, 2026-12-20): Direction alone would read as a ready roadmap with nothing on it."""
    if not any(sections[lane]["total"] for lane in HORIZONS):
        return None
    counted = [part["passed"] / part["total"] for part in sections.values() if part["total"]]
    return round(100 * sum(counted) / len(counted))


def check(roadmap):
    roadmap = upgraded(roadmap)
    read_structure(roadmap)
    sections = {name: {"passed": 0, "total": 0} for name in SECTIONS}
    roadmap_failed, passed, total, items = [], 0, 0, []

    def count(section, gates, failures):
        nonlocal passed, total
        passed, total = passed + gates - failures, total + gates
        if section:
            sections[section]["passed"] += gates - failures
            sections[section]["total"] += gates

    has_now = any(placed(item) == "now" for item in roadmap["items"])
    for gate, requirement, section, _what, test in ROADMAP_GATES:
        if section == "now" and not has_now:
            continue
        message = test(roadmap)
        if message:
            roadmap_failed.append({"gate": gate, "requirement": requirement, "message": message})
        count(section, 1, 1 if message else 0)
    roadmap_passed = sum(1 for gate in ROADMAP_GATES if gate[2] != "now" or has_now) - len(roadmap_failed)
    for item in (item for item in roadmap["items"] if placed(item)):
        failed, gates = item_failures(item, roadmap, placed(item))
        count(placed(item), gates, len(failed))
        items.append(
            {
                "id": item["id"],
                "title": text(item.get("title")) or "Untitled",
                "horizon": placed(item),
                "passed": gates - len(failed),
                "total": gates,
                "failed": failed,
                "ready_for": ready_for(item, roadmap),
                "waiting_on": [chase(entry) for entry in waiting_on(roadmap, item["id"])],
            }
        )
    return {
        "title": text(roadmap.get("title")) or "Untitled roadmap",
        "ready": not roadmap_failed and not any(item["failed"] for item in items),
        "score": {"passed": passed, "total": total, "pct": overall(sections)},
        "sections": sections,
        "roadmap": {"passed": roadmap_passed, "total": roadmap_passed + len(roadmap_failed), "failed": roadmap_failed},
        "items": items,
        "ideas": [{"id": item["id"], "title": text(item.get("title")) or "Untitled"} for item in roadmap["items"] if not placed(item)],
        "waiting_on": [chase(entry) for entry in waiting_on(roadmap, "roadmap")],
        "warnings": sorted(warnings_for(roadmap) + unchased(roadmap_failed, items, roadmap), key=lambda warning: warning["id"]),
    }


def bar(passed, total, width=10):
    filled = round(width * passed / total) if total else 0
    return "\u2588" * filled + "\u2591" * (width - filled)


def pct(part):
    """A row's figure, or None for a row with nothing in it yet, which shows as a dash."""
    return round(100 * part["passed"] / part["total"]) if part["total"] else None


def figure(value):
    return "—" if value is None else f"{value}%"


def readiness_rows(result):
    named = [(name.capitalize(), result["sections"][name]) for name in SECTIONS]
    return [(label, pct(part)) for label, part in named] + [("Readiness", result["score"]["pct"])]


def section_line(result):
    shown = [f"{label} {figure(value)}{' ✓' if value == 100 else ''}" for label, value in readiness_rows(result)[:-1]]
    return " · ".join(shown)


def report(result):
    score, direction = result["score"], result["sections"]["direction"]
    rule = "-" * 66
    lines = [
        f"Roadmap: {result['title']}",
        f"ready: {bar(score['pct'] or 0, 100)} {figure(score['pct'])}",
        section_line(result),
        rule,
        f"{'Direction':<30} {'':<6}[{bar(direction['passed'], direction['total'])}] {direction['passed']}/{direction['total']}",
    ]
    for item in result["items"]:
        label = f"{item['id']}  {item['title']}"[:30]
        note = "" if item["ready_for"] == item["horizon"] else f"  ready for: {item['ready_for']}"
        lines.append(f"{label:<30} {item['horizon']:<6}[{bar(item['passed'], item['total'])}] {item['passed']}/{item['total']}{note}")
    if result["ideas"]:
        lines.append("Ideas (outside the score): " + "; ".join(f"{idea['id']} {idea['title']}" for idea in result["ideas"]))
    lines.append(rule)
    failing = len(result["roadmap"]["failed"]) + sum(len(item["failed"]) for item in result["items"])
    lines.append("READY TO PUBLISH" if result["ready"] else f"NOT READY TO PUBLISH: {failing} part(s) missing")
    if result["roadmap"]["failed"]:
        lines.append("Roadmap")
        lines += [f"  {f['message']}" for f in result["roadmap"]["failed"]]
    for item in result["items"]:
        if item["failed"]:
            lines.append(f"Item {item['id']} ({item['horizon']})")
            lines += [f"  {f['message']}" for f in item["failed"]]
    waits = [("Roadmap", wait) for wait in result["waiting_on"]] + [(f"Item {item['id']}", wait) for item in result["items"] for wait in item["waiting_on"]]
    if waits:
        lines.append("Waiting on")
        lines += [f"  {where}: {wait}" for where, wait in waits]
    if result["warnings"]:
        lines.append("Warnings (these do not block publishing)")
        lines += [f"  {w['message']}" for w in result["warnings"]]
    return "\n".join(lines)


def shown(value):
    return text(value) or "not set"


def review_line(roadmap):
    cadence = text(roadmap.get("review_cadence"))
    if cadence and not day(roadmap.get("review_date")):
        return f"**Review:** {cadence}"
    line = f"**Next review:** {shown(roadmap.get('review_date'))}"
    return f"{line} ({cadence})" if cadence else line


def when(item):
    timeline = obj(item.get("timeline"))
    kind = text(timeline.get("type")).lower()
    if kind == "range":
        sure = number(timeline.get("confidence_pct"))
        confidence = "confidence not set" if sure is None else f"{sure:g}% confidence"
        return f"{shown(timeline.get('earliest'))} to {shown(timeline.get('latest'))} ({confidence})"
    if kind == "hard_date":
        return f"{shown(timeline.get('date'))} (fixed: {shown(timeline.get('reason'))})"
    if kind == "quarter":
        return shown(timeline.get("quarter"))
    return "not set"


def measure(metric):
    metric = obj(metric)
    unit = text(metric.get("unit"))
    span = f"{with_unit(number(metric.get('baseline')), unit)} to {with_unit(number(metric.get('target')), unit)}"
    return f"{text(metric.get('name'))}: {span}, tracked in {text(metric.get('tracked_in'))}"


def with_unit(value, unit):
    """41% stays tight; a word unit such as person-weeks gets a space."""
    return f"{value:g}{unit}" if not unit[:1].isalpha() else f"{value:g} {unit}"


def amount(metric, field):
    value = number(metric.get(field))
    return "not set" if value is None else with_unit(value, text(metric.get("unit")))


DONE = '<span class="done" aria-label="ready">✓</span>'


def readiness_table(result):
    """One row per bucket, then Readiness; a row at 100% carries the check mark and no words (#157)."""
    out = ["## Readiness", "", "| Part | Ready |", "|---|---|"]
    for label, value in readiness_rows(result):
        shown_figure = figure(value) + (f" {DONE}" if value == 100 else "")
        out.append(f"| {f'**{label}**' if label == 'Readiness' else label} | {shown_figure} |")
    return out


def goal_lines(roadmap, goal):
    metric = obj(goal.get("metric"))
    statements = {text(obj(entry).get("id")): text(obj(entry).get("statement")) for entry in rows(roadmap.get("company_goals"))}
    serves = "; ".join(statements.get(name) or name for name in served(goal)) or "not set"
    return [
        "",
        f"### {shown(goal.get('id'))}. {text(goal.get('statement')) or 'Not set.'}",
        "",
        f"- **Metric:** {shown(metric.get('name'))}",
        f"- **Tracked in:** {shown(metric.get('tracked_in'))}",
        f"- **Baseline:** {amount(metric, 'baseline')}",
        f"- **Target:** {amount(metric, 'target')}",
        f"- **Deadline:** {shown(goal.get('deadline'))}",
        f"- **Serves:** {serves}",
    ]


def render(roadmap):
    """The roadmap as a page for people. A roadmap that fails its gates is still rendered, marked as a draft with the gaps."""
    result = check(roadmap)
    roadmap = upgraded(roadmap)
    timeframe = obj(roadmap.get("timeframe"))
    out = [f"# {result['title']}", ""]
    if not result["ready"]:
        out += ["> **Draft, not ready to publish.** The gaps are listed at the end.", ""]
    out += [
        f"**Owner:** {shown(roadmap.get('owner'))}  ",
        f"**Audience:** {shown(roadmap.get('audience'))}  ",
        f"**Timeframe:** {shown(timeframe.get('start'))} to {shown(timeframe.get('end'))}  ",
        review_line(roadmap),
        "",
        "## Vision",
        "",
        text(roadmap.get("vision")) or "Not set.",
        "",
        "## Company goals",
        "",
    ]
    inherited = [obj(entry) for entry in rows(roadmap.get("company_goals")) if text(obj(entry).get("statement"))]
    out += [f"- {text(entry.get('statement'))} (source: {shown(entry.get('source'))})" for entry in inherited] or ["Not set."]
    out += ["", "## Goals"]
    for goal in goals(roadmap):
        out += goal_lines(roadmap, goal)
    if not goals(roadmap):
        out += ["", "Not set."]
    out += [""] + readiness_table(result)
    capacity = obj(roadmap.get("capacity"))
    facts = [text(entry) for entry in rows(roadmap.get("constraints")) if text(entry)]
    if number(capacity.get("available")) is not None or facts:
        out += ["", "## Constraints", ""]
        if number(capacity.get("available")) is not None:
            buffer_pct = number(capacity.get("buffer_pct"))
            held = "buffer not set" if buffer_pct is None else f"{buffer_pct:g}% held for unplanned work"
            out.append(f"- **Capacity:** {with_unit(capacity['available'], text(capacity.get('unit')) or 'units')}, {held}")
        out += [f"- {fact}" for fact in facts]
    for horizon, heading in (("now", "Now"), ("next", "Next"), ("later", "Later")):
        chosen = [item for item in roadmap["items"] if placed(item) == horizon]
        if not chosen:
            continue
        out += ["", f"## {heading}"]
        for item in chosen:
            out += [
                "",
                f"### {item['id']}. {text(item.get('title'))}",
                "",
                f"- **Problem:** {text(item.get('problem')) or 'not stated'}",
            ]
            for named, how in goal_links(item) or [("", "")]:
                out += [
                    f"- **Serves:** {text(obj(goal_named(roadmap, named)).get('statement')) or named or 'not stated'}",
                    f"- **Moves the goal by:** {how or 'not stated'}",
                ]
            if horizon == "now" and metric_gaps(item.get("metric")) is None:
                out.append(f"- **Success:** {measure(item.get('metric'))}")
            if text(item.get("solution")):
                out.append(f"- **Approach:** {text(item.get('solution'))}")
            chunks = [text(chunk) for chunk in rows(item.get("chunks")) if text(chunk)]
            if horizon == "now" and chunks:
                out.append(f"- **Chunks:** {'; '.join(chunks)}")
            if horizon == "next" and text(item.get("early_signal")):
                out.append(f"- **Early signal:** {text(item.get('early_signal'))}")
            if horizon in ("now", "next"):
                out.append(f"- **When:** {when(item)}")
            if text(item.get("owner")):
                out.append(f"- **Owner:** {text(item.get('owner'))}")
            if horizon == "later" and text(item.get("trigger")):
                out.append(f"- **Moves to Next when:** {text(item.get('trigger'))}")
            out += [f"- **Waiting on:** {chase(entry)}" for entry in waiting_on(roadmap, item["id"])]
    if result["ideas"]:
        out += ["", "## Ideas", ""] + [f"- {idea['id']}. {idea['title']}" for idea in result["ideas"]]
    cut = [entry for entry in rows(roadmap.get("not_doing")) if text(obj(entry).get("item"))]
    if cut:
        out += ["", "## Not doing", ""] + [f"- **{text(entry.get('item'))}:** {shown(entry.get('reason'))}" for entry in cut]
    questions = [entry for entry in rows(roadmap.get("open_questions")) if text(obj(entry).get("question"))]
    if questions:
        out += ["", "## Open questions", ""] + [question_line(entry) for entry in questions]
    if not result["ready"]:
        out += ["", "## Gaps to close before publishing", ""]
        out += [f"- Roadmap: {f['message']}" for f in result["roadmap"]["failed"]]
        out += [f"- {item['id']}: {f['message']}" for item in result["items"] for f in item["failed"]]
    return "\n".join(out) + "\n"


PAGE_TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "roadmap-template.html"
# One stylesheet for every coach page, so the pages cannot drift apart in look. It ships in this skill's assets.
PAGE_STYLE = PAGE_TEMPLATE.parent / "page-style.html"
STYLE_SLOT = "<!-- SHARED STYLE -->"
NOTE = re.compile(r"<!-- TEMPLATE NOTE.*?-->\n", re.DOTALL)
PART = re.compile(r"<!-- REPEAT ([\w-]+) -->(.*?)<!-- END \1 -->|\{\{(\w+)\}\}", re.DOTALL)
# The chips each lane's cards show, in order, by gate; the goal line stands for G11. references/roadmap-file.md
# ("The page") lists the same table, and a test keeps the two and ITEM_GATES in step.
CHIPS = {
    "now": {
        "G10": "Problem",
        "G13": "Approach",
        "G30": "Chunks",
        "G16": "Size",
        "G17": "Success Metric",
        "G18": "Evidence",
        "G19": "Risks",
        "G20": "Owner",
        "G21": "Dates",
        "G33": "Order",
        "G34": "Questions Owned",
        "G35": "Answers in Time",
        "G36": "Questions Answered",
    },
    "next": {
        "G10": "Problem",
        "G13": "Approach",
        "G14": "Size",
        "G15": "Quarter",
        "G31": "Early Signal",
        "G32": "To Learn",
        "G33": "Order",
        "G34": "Questions Owned",
        "G35": "Answers in Time",
    },
    "later": {"G10": "Problem", "G12": "No Date", "G34": "Questions Owned"},
}
GOAL_LINE = "G11"
DASH = "—"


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


def dash(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f"{value:g}"
    return text(value) or DASH


def listed(value):
    return [text(entry) for entry in rows(value) if text(entry)]


def one(flag):
    return [{}] if flag else []


def page_figure(value):
    """A readiness row as the page shows it: the figure, its bar, and a tick at 100."""
    return {"figure": figure(value), "pct": value or 0, "done": one(value == 100)}


def hue(order, prefix):
    return f"{prefix}-{order}" if order <= 9 else ""


def question_for(entry):
    blocks = listed(obj(entry).get("blocks"))
    return "Roadmap" if "roadmap" in blocks else ", ".join(blocks) or DASH


SAFE_ID = re.compile(r"[A-Za-z0-9]+")


def anchor_for(item_id, place):
    """A card's in-page anchor. Only letters and digits from the save file reach it; any other id gets one made from its
    place, with an underscore no plain id has, so no anchor is ever built from free text."""
    return f"item-{item_id}" if SAFE_ID.fullmatch(item_id) else f"item-_{place}"


def present(name, value):
    """A card field's has-/no- flags, so an empty field can show "none recorded" in its place."""
    empty = value in (None, "", [])
    return {f"has-{name}": one(not empty), f"no-{name}": one(empty)}


# The card fields that show each part, by gate; a failing part one of whose fields is empty already reads "none
# recorded" there, so only the others are named as chips. G33, G34, G35 and G12 have no field.
FIELDS = {
    "G10": ("problem",),
    "G13": ("solution",),
    "G30": ("chunk",),
    "G16": ("size",),
    "G14": ("size",),
    "G17": ("success", "tracked_in"),
    "G20": ("owner",),
    "G21": ("earliest", "latest", "date"),
    "G15": ("quarter",),
    "G31": ("early_signal",),
    "G32": ("ask",),
    "G18": ("evidence",),
    "G19": ("risk",),
}
# A Now card's Open Questions box is how G36 shows: it fails only while the box lists a question, so no chip repeats it.
SHOWN_BY_ITS_BOX = {"G36"}


def page_values(roadmap, result, today):
    """Every value on the roadmap page, from the save file and its check result only."""
    roadmap = upgraded(roadmap)
    timeframe, capacity = obj(roadmap.get("timeframe")), obj(roadmap.get("capacity"))
    company = [obj(entry) for entry in rows(roadmap.get("company_goals"))]
    company_order = {text(entry.get("id")): n for n, entry in enumerate(company, 1)}
    goal_order = {text(goal.get("id")): n for n, goal in enumerate(goals(roadmap), 1)}

    def detail(label, value):
        return {"label": label, "known": [{"value": value}] if value else [], "unknown": one(not value)}

    start, end = text(timeframe.get("start")), text(timeframe.get("end"))
    review = text(roadmap.get("review_date")) or text(roadmap.get("review_cadence"))
    available = number(capacity.get("available"))
    buffer = number(capacity.get("buffer_pct"))

    def company_served(goal):
        return [
            {"co": hue(company_order[name], "co"), "label": f"C{company_order[name]}", "words": text(company[company_order[name] - 1].get("statement"))}
            for name in served(goal)
            if name in company_order
        ]

    goal_rows = []
    for goal in goals(roadmap):
        metric = obj(goal.get("metric"))
        order = goal_order[text(goal.get("id"))]
        links = company_served(goal)
        goal_rows.append(
            {
                "hue": hue(order, "hue"),
                "label": f"R{order}",
                "statement": dash(goal.get("statement")),
                "served": links,
                "serves-none": one(not links),
                "baseline": dash(metric.get("baseline")),
                "target": dash(metric.get("target")),
                "unit": dash(metric.get("unit")),
                "measure": dash(metric.get("name")),
                "deadline": dash(goal.get("deadline")),
                "tracked_in": dash(metric.get("tracked_in")),
            }
        )

    checked = {entry["id"]: entry for entry in result["items"]}
    questions = [obj(entry) for entry in rows(roadmap.get("open_questions")) if text(obj(entry).get("question"))]
    cut = [obj(entry) for entry in rows(roadmap.get("not_doing")) if text(obj(entry).get("item"))]

    def card(item):
        horizon = placed(item)
        item_id = text(item.get("id"))
        found = checked[item_id]
        failed = {entry["gate"] for entry in found["failed"]}
        links = []
        for name, _moves in goal_links(item):
            if name in goal_order:
                order = goal_order[name]
                links.append({"hue": hue(order, "hue"), "label": f"R{order}", "words": text(goal_named(roadmap, name).get("statement"))})
            elif name:
                links.append({"hue": "", "label": name, "words": "not on this roadmap yet"})
        blocking = sorted((entry for entry in questions if item_id in listed(entry.get("blocks"))), key=lambda entry: text(entry.get("due")) or "9999")
        share = round(100 * found["passed"] / found["total"]) if found["total"] else 0
        empty = set()

        def field(name, value):
            if value in (None, "", []):
                empty.add(name)
            return present(name, value)

        values = {
            "id": item_id,
            "anchor": anchors[item_id],
            "title": dash(item.get("title")),
            "goal-gap": one(GOAL_LINE in failed),
            "served": links,
            "figure": f"{share}%",
            "pct": share,
            "done": one(share == 100),
            "ask": [{"question": dash(entry.get("question")), "owner": dash(entry.get("owner")), "due": dash(entry.get("due"))} for entry in blocking],
            "asked": one(bool(blocking)),
            "no-ask": one(not blocking),
            "waits": [{"ids": ", ".join(listed(item.get("depends_on")))}] if listed(item.get("depends_on")) else [],
            "problem": dash(item.get("problem")),
            **field("problem", text(item.get("problem"))),
        }
        if not blocking:
            empty.add("ask")
        size, timeline = obj(item.get("size")), obj(item.get("timeline"))
        if horizon == "now":
            metric = obj(item.get("metric"))
            moves = [f"R{goal_order[name]}: {how}" if name in goal_order else how for name, how in goal_links(item) if how]
            success = ""
            if text(metric.get("name")):
                success = f"{text(metric.get('name'))}: {dash(metric.get('baseline'))} → {dash(metric.get('target'))} {text(metric.get('unit'))}".rstrip()
            low, high = number(size.get("low")), number(size.get("high"))
            fixed = timeline.get("type") == "hard_date"
            sized = f"{low:g}–{high:g} {text(size.get('unit'))}, sized by {dash(size.get('sized_by'))}" if low is not None and high is not None else ""
            chunks = listed(item.get("chunks"))
            values |= {
                "moves": [{"moves": how} for how in moves] or [{"moves": DASH}],
                "solution": dash(item.get("solution")),
                "chunk": [{"chunk": chunk} for chunk in chunks],
                "success": success or DASH,
                "tracked_in": dash(metric.get("tracked_in")),
                "size": sized or DASH,
                "owner": dash(item.get("owner")),
                "confidence": [{"confidence": text(item.get("confidence"))}] if text(item.get("confidence")) else [],
                **field("solution", text(item.get("solution"))),
                **field("chunk", chunks),
                **field("success", success),
                **field("tracked_in", text(metric.get("tracked_in"))),
                **field("size", sized),
                **field("owner", text(item.get("owner"))),
            }
            evidence = [obj(entry) for entry in rows(item.get("evidence")) if text(obj(entry).get("summary")) or text(obj(entry).get("kind"))]
            risks = obj(item.get("risks"))
            recorded = any(text(obj(risks.get(name)).get("status")) or text(obj(risks.get(name)).get("note")) for name in RISKS)
            values |= {
                "evidence": [{"kind": dash(entry.get("kind")), "summary": dash(entry.get("summary"))} for entry in evidence],
                "no-evidence": one(not evidence),
                "risk": [
                    {"name": name.capitalize(), "status": dash(obj(risks.get(name)).get("status")), "note": dash(obj(risks.get(name)).get("note"))} for name in RISKS
                ]
                if recorded
                else [],
                "no-risk": one(not recorded),
            }
            if not evidence:
                empty.add("evidence")
            if not recorded:
                empty.add("risk")
            if fixed:
                values |= {"range": [], "fixed": [{"date": dash(timeline.get("date")), "reason": dash(timeline.get("reason"))}]}
                if not text(timeline.get("date")):
                    empty.add("date")
            else:
                window = {"earliest": dash(timeline.get("earliest")), "latest": latest(timeline)}
                window |= field("earliest", text(timeline.get("earliest"))) | field("latest", text(timeline.get("latest")))
                values |= {"range": [window], "fixed": []}
        elif horizon == "next":
            low, high = number(size.get("low")), number(size.get("high"))
            rough = text(size.get("label")) or (f"{low:g}–{high:g} {text(size.get('unit'))}".rstrip() if low is not None and high is not None else "")
            values |= {
                "solution": dash(item.get("solution")),
                "early_signal": dash(item.get("early_signal")),
                "confidence": [{"confidence": text(item.get("confidence"))}] if text(item.get("confidence")) else [],
                "size": rough or DASH,
                "quarter": dash(timeline.get("quarter")),
                **field("solution", text(item.get("solution"))),
                **field("early_signal", text(item.get("early_signal"))),
                **field("size", rough),
                **field("quarter", text(timeline.get("quarter"))),
            }
        else:
            values |= {"trigger": [{"trigger": text(item.get("trigger"))}] if text(item.get("trigger")) else []}
        values["chip"] = [
            {"chip": part} for gate, part in CHIPS[horizon].items() if gate in failed and gate not in SHOWN_BY_ITS_BOX and not empty & set(FIELDS.get(gate, ()))
        ]
        return values

    def latest(timeline):
        sure = number(timeline.get("confidence_pct"))
        return dash(timeline.get("latest")) + (f" ({sure:g}% sure)" if sure is not None else "")

    items = [obj(item) for item in rows(roadmap.get("items"))]
    anchors = {text(item.get("id")): anchor_for(text(item.get("id")), place) for place, item in enumerate(items, 1)}
    on_page = {text(item.get("id")) for item in items if placed(item)}
    lanes = {}
    for horizon in HORIZONS:
        own = [card(item) for item in items if placed(item) == horizon]
        section = result["sections"][horizon]
        lanes[horizon] = [{**page_figure(pct(section)), "item": own, "no-item": one(not own)}]
    direction = result["sections"]["direction"]

    def target(entry):
        names = ["Roadmap" if name == "roadmap" else name for name in listed(entry.get("blocks"))]
        return [
            {
                "lead": ", " if place else "",
                "linked": [{"id": name, "anchor": anchors[name]}] if name in on_page else [],
                "plain": [] if name in on_page else [{"name": name}],
            }
            for place, name in enumerate(names)
        ]

    ordered = sorted(questions, key=lambda entry: (question_for(entry) != "Roadmap", question_for(entry)))
    constraints = listed(roadmap.get("constraints"))
    return {
        "title": result["title"],
        "draft": one(not result["ready"]),
        "detail": [
            detail("Owner", text(roadmap.get("owner"))),
            detail("Audience", text(roadmap.get("audience"))),
            detail("Timeframe", f"{start} to {end}" if start and end else ""),
        ],
        "review": [detail("Review", review)],
        "capacity": [{"available": f"{available:g} {text(capacity.get('unit'))}".rstrip(), "held": [{"buffer": f"{buffer:g}"}] if buffer is not None else []}]
        if available is not None
        else [],
        "no-capacity": one(available is None),
        "updated": today,
        "constraint": [{"constraint": entry} for entry in constraints],
        "no-constraint": one(not constraints),
        **page_figure(result["score"]["pct"]),
        "direction": [
            {
                **page_figure(pct(direction)),
                "vision": dash(roadmap.get("vision")),
                "company-goal": [
                    {"co": hue(n, "co"), "label": f"C{n}", "statement": dash(entry.get("statement")), "source": dash(entry.get("source"))}
                    for n, entry in enumerate(company, 1)
                ],
                "no-company-goal": one(not company),
                "goal": goal_rows,
                "no-goal": one(not goal_rows),
            }
        ],
        **lanes,
        "idea": [{"idea": dash(item.get("title"))} for item in items if placed(item) is None],
        "no-idea": one(not any(placed(item) is None for item in items)),
        "not-doing": [{"item": text(entry.get("item")), "reason": dash(entry.get("reason"))} for entry in cut],
        "no-not-doing": one(not cut),
        "question": [
            {
                "for": question_for(entry),
                "target": target(entry),
                "question": dash(entry.get("question")),
                "owner": dash(entry.get("owner")),
                "due": dash(entry.get("due")),
            }
            for entry in ordered
        ],
        "no-question": one(not questions),
    }


def render_html(roadmap, today):
    """The roadmap as one static HTML page, from assets/roadmap-template.html and the shared stylesheet. The draft mark stays until it is ready."""
    return fill(page_template(), page_values(roadmap, check(roadmap), today))


TEMPLATE = {
    "title": "",
    "source": "",
    "vision": "",
    "company_goals": [],
    "goals": [],
    "timeframe": {"start": "", "end": ""},
    "owner": "",
    "audience": "",
    "review_date": "",
    "review_cadence": "",
    "capacity": {"available": None, "unit": "", "buffer_pct": None},
    "constraints": [],
    "items": [],
    "not_doing": [],
    "open_questions": [],
}


# ---- Import (#160) ------------------------------------------------------------------------------------------------
# A first pass over a roadmap someone brings: their words go in the slots whose labels say so, and everything else stays
# empty to show as a gap. The coach reads what this leaves out from the source itself, by the same rule.

ITEM_LABELS = {"problem": "problem", "approach": "solution", "solution": "solution", "owner": "owner", "chunks": "chunks"}
ITEM_LABELS |= {"early signal": "early_signal", "moves to next when": "trigger"}
GOAL_LABELS = {"metric": "name", "tracked in": "tracked_in", "measured by": "tracked_in", "baseline": "baseline", "target": "target"}
TOP_LABELS = {"owner": "owner", "audience": "audience"}
UNSTATED = {"", "not stated", "not set", "none", "n/a", "tbd", "?"}
LABELLED = re.compile(r"^[-*]?\s*\*\*([^*]+?):?\*\*:?\s*(.*?)\s*$")
NAMED = re.compile(r"^([A-Z]{1,2}|\d{1,3})[.)]\s+(.+)$")


def stated(value):
    return "" if value.strip().lower() in UNSTATED else value.strip()


def lane_of(heading):
    """The lane a heading names in so many words; any other time ("Q1", "after launch") is the coach's to read."""
    words = re.findall(r"[a-z]+", heading.lower())
    return next((lane for lane in HORIZONS if lane in words), None)


def imported_text(source_text):
    roadmap = copy.deepcopy(TEMPLATE)
    section, item, goal, prose = "", None, None, []

    def new_item(title, horizon):
        named = NAMED.match(title)
        number = str(len(roadmap["items"]) + 1)
        entry = {"id": named.group(1) if named else number, "title": named.group(2) if named else title, "horizon": horizon or ""}
        roadmap["items"].append(entry)
        return entry

    for line in source_text.splitlines():
        heading = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", line)
        labelled = LABELLED.match(line.strip())
        if heading and len(heading.group(1)) == 1 and not roadmap["title"]:
            roadmap["title"] = heading.group(2)
        elif heading and len(heading.group(1)) == 2:
            section, item, goal = heading.group(2).strip().lower(), None, None
            if section.startswith("goal"):
                goal = {"id": f"goal-{len(roadmap['goals']) + 1}", "statement": "", "metric": {}, "deadline": ""}
                roadmap["goals"].append(goal)
        elif heading:
            item = new_item(heading.group(2), lane_of(section)) if section != "vision" and not section.startswith("goal") else item
        elif labelled:
            label, value = labelled.group(1).strip().lower(), stated(labelled.group(2))
            if item is not None and label == "moves the goal by" and value:
                # The document says how, not which goal: the link's goal stays empty for the person to name (#166).
                item.setdefault("goals", []).append({"goal": "", "moves_goal": value})
            elif item is not None and label in ITEM_LABELS and value:
                item[ITEM_LABELS[label]] = [part.strip() for part in value.split(";")] if label == "chunks" else value
            elif goal is not None and label in GOAL_LABELS:
                goal["metric"][GOAL_LABELS[label]] = value
            elif goal is not None and label == "deadline":
                goal["deadline"] = value
            elif item is None and goal is None and label in TOP_LABELS:
                roadmap[TOP_LABELS[label]] = value
        elif (
            re.match(r"^\s{0,1}[-*]\s+\S", line)
            and item is None
            and section not in ("vision", "not doing", "open questions", "constraints", "company goals")
            and not section.startswith(("goal", "gaps"))
        ):
            new_item(re.sub(r"^\s*[-*]\s+", "", line).strip(), lane_of(section))
        elif line.strip() and not line.startswith((">", "|", "-", "*", " ")):
            if section == "vision":
                prose.append(line.strip())
            elif goal is not None and not goal["statement"]:
                goal["statement"] = line.strip()
    roadmap["vision"] = " ".join(prose)
    return roadmap


def imported(path, source):
    """A save file converted from the roadmap at path, graded by check like any other; its progress starts fresh."""
    try:
        with open(path, encoding="utf-8") as handle:
            raw = handle.read()
    except OSError as error:
        raise NotARoadmap(f"cannot read {path}: {error.strerror}") from error
    try:
        document = upgraded(json.loads(raw))
    except ValueError:
        document = imported_text(raw)
    if not isinstance(document, dict):
        raise NotARoadmap(f"{path} holds JSON that is not one roadmap object")
    document = {**copy.deepcopy(TEMPLATE), **document}
    document["source"] = text(document.get("source")) or source or path
    document.setdefault("progress", new_progress(IDEAS))
    return document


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
        raise NotARoadmap(f"cannot read {path}: {error.strerror}") from error
    except ValueError as error:
        raise NotARoadmap(f"{path} is not valid JSON: {error}") from error


def main(argv=None):
    parser = argparse.ArgumentParser(description="Readiness check for a roadmap file.")
    commands = parser.add_subparsers(dest="command", required=True)
    checking = commands.add_parser("check", help="check readiness and print the readiness map")
    checking.add_argument("file")
    checking.add_argument("--json", action="store_true", help="print the result as JSON")
    rendering = commands.add_parser("render", help="print the roadmap as a Markdown page, or with --html as an HTML page")
    rendering.add_argument("file")
    rendering.add_argument("--html", action="store_true", help="print the HTML page instead")
    rendering.add_argument("--date", help="the Updated date on the HTML page, YYYY-MM-DD; today by default")
    commands.add_parser("template", help="print an empty roadmap file")
    importing = commands.add_parser("import", help="print a save file converted from a roadmap in Markdown, text or JSON")
    importing.add_argument("file")
    importing.add_argument("--source", help='what to record as the source, such as "pasted"; the file path when left out')
    add_commands(commands)
    args = parser.parse_args(argv)
    try:
        if args.command == "import":
            print(json.dumps(imported(args.file, args.source), indent=2))
            return 0
        if args.command == "template":
            print(json.dumps(template_with_progress(TEMPLATE, IDEAS, args.carry_from, load), indent=2))
            return 0
        if args.command == "score":
            return score_command(args, IDEAS, load, check, COACH)
        if args.command == "summary":
            return summary_command(args, IDEAS, load)
        roadmap = load(args.file)
        if args.command == "render" and args.html:
            if args.date is not None and day(args.date) is None:
                print("roadmap_check: --date needs a date like 2027-01-31", file=sys.stderr)
                return 2
            sys.stdout.write(render_html(roadmap, args.date or date.today().isoformat()))
            return 0
        if args.command == "render":
            sys.stdout.write(render(roadmap))
            return 0
        result = check(roadmap)
    except (NotARoadmap, NotASaveFile) as error:
        print(f"roadmap_check: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2) if args.json else report(result))
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
