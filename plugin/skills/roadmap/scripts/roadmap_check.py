#!/usr/bin/env python3
"""Decides whether a roadmap file is ready to publish.

The coach asks questions and records the answers; this script applies the gates. Keeping the decision in
code means the same roadmap always gets the same verdict, and nobody can talk their way past a gate.

Usage:
    roadmap_check.py check roadmap.json [--json]
    roadmap_check.py render roadmap.json
    roadmap_check.py template [--from old.save.json]
    roadmap_check.py score roadmap.save.json [--document other.json] [--date YYYY-MM-DD]

Exit status: 0 ready to publish, 1 one or more gates fail, 2 the file cannot be read as a roadmap.

Standard library only, so it runs wherever the skill is installed with nothing to download.
Each gate cites the requirement it implements (R numbers, from docs/requirements/ in the project repository).
"""

import argparse
import json
import re
import secrets
import sys
import time
from datetime import date

HORIZONS = ("now", "next", "later")
RISKS = ("value", "usability", "feasibility", "viability")
CONFIDENCE = ("low", "medium", "high")

# Thresholds. Each is listed in references/readiness-gates.md and rests on a requirement in docs/requirements/;
# a test keeps the three in step, so change the requirement first.
MIN_PROBLEM_WORDS = 6
MIN_BUFFER_PCT = 20
MIN_RANGE_CONFIDENCE = 50
OUTPUT_VERBS = ("add", "build", "create", "deliver", "develop", "implement", "launch", "migrate", "redesign", "release", "rewrite", "ship")


class NotARoadmap(Exception):
    """The file is not shaped like a roadmap, so no verdict can be given."""


# The understanding map's ideas, keyed in the order references/learning.md lists them (R36).
COACH = "roadmap"
IDEAS = ("outcome", "goal", "evidence", "prioritising", "sizing", "horizons")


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
            ("how it is measured", text(metric.get("measured_by"))),
        ]
    )
    if gaps is None and baseline == target:
        return "a target that differs from the baseline"
    return gaps


# ---- Roadmap gates -------------------------------------------------------------------------------------------------


def goal_is_measurable(roadmap):
    goal = obj(roadmap.get("goal"))
    gaps = [
        g
        for g in (
            missing([("a goal statement", text(goal.get("statement")))]),
            metric_gaps(goal.get("metric")),
            missing([("a deadline (YYYY-MM-DD)", day(goal.get("deadline")))]),
        )
        if g
    ]
    return "The goal is missing " + ", ".join(gaps) if gaps else None


def has_items(roadmap):
    return None if roadmap["items"] else "No items yet; add the first item, with the horizon the person chooses"


def has_owner_and_review(roadmap):
    reviewed = day(roadmap.get("review_date")) or text(roadmap.get("review_cadence"))
    gaps = missing([("an owner", text(roadmap.get("owner"))), ("a review date (YYYY-MM-DD) or cadence", reviewed)])
    return "The roadmap is missing " + gaps if gaps else None


def says_what_is_cut(roadmap):
    cut = rows(roadmap.get("not_doing"))
    if not cut:
        return "Nothing is listed as not being done; a roadmap that cuts nothing has not chosen"
    for entry in cut:
        if not text(obj(entry).get("item")) or not text(obj(entry).get("reason")):
            return "Every entry under not_doing needs the item and the reason it was cut"
    return None


def fits_capacity(roadmap):
    capacity = obj(roadmap.get("capacity"))
    available, buffer_pct, unit = number(capacity.get("available")), number(capacity.get("buffer_pct")), text(capacity.get("unit"))
    if available is None or buffer_pct is None or not unit or not 0 <= buffer_pct < 100:
        return "Capacity needs the amount available, its unit, and the buffer held for unplanned work (percent)"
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


def dependencies_hold(roadmap):
    items = {item["id"]: item for item in rows(roadmap.get("items"))}
    rank = {name: place for place, name in enumerate(HORIZONS)}
    for item in items.values():
        for other in rows(item.get("depends_on")):
            if other not in items:
                return f"Item {item['id']} depends on {other}, which is not on the roadmap"
            if placed(item) and placed(items[other]) and rank[items[other]["horizon"]] > rank[item["horizon"]]:
                return f"Item {item['id']} ({item['horizon']}) depends on {other}, which is only in {items[other]['horizon']}"
    state = {}

    def loops(name):
        if state.get(name) == "open":
            return True
        if state.get(name) == "done":
            return False
        state[name] = "open"
        found = any(loops(other) for other in rows(items[name].get("depends_on")))
        state[name] = "done"
        return found

    for name in items:
        if loops(name):
            return f"Dependencies loop back on themselves around item {name}"
    return None


def open_questions_can_be_chased(roadmap):
    known = {item["id"] for item in rows(roadmap.get("items"))} | {"roadmap"}
    for entry in rows(roadmap.get("open_questions")):
        entry = obj(entry)
        if text(entry.get("blocks")):
            written = entry["blocks"]
            return f'An open question has blocks written as text ("{written}"); blocks is always a list, such as ["{written}"]'
        gaps = missing(
            [
                ("the question", text(entry.get("question"))),
                ("a named owner", text(entry.get("owner"))),
                ("a due date (YYYY-MM-DD)", day(entry.get("due"))),
                ("what it blocks (item ids, or 'roadmap')", rows(entry.get("blocks"))),
            ]
        )
        if gaps:
            return "An open question is missing " + gaps
        for target in entry["blocks"]:
            if target not in known:
                return f"An open question blocks {target}, which is not on the roadmap"
    return None


def needed_by(roadmap, target):
    """The date by which whatever a question blocks needs its answer, with words for it; None when there is no date."""
    if target == "roadmap":
        return day(obj(roadmap.get("goal")).get("deadline")), "the goal's deadline"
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


def answers_arrive_in_time(roadmap):
    for entry in rows(roadmap.get("open_questions")):
        due = day(obj(entry).get("due"))
        for target in rows(obj(entry).get("blocks")):
            needed, what = needed_by(roadmap, target) if isinstance(target, str) else (None, "")
            if due and needed and due > needed:
                return f"An open question blocking {target} is due {due.isoformat()}, after {what} ({needed.isoformat()})"
    return None


def waiting_on(roadmap, target):
    """The open questions that block one item, or the roadmap as a whole."""
    return [obj(entry) for entry in rows(roadmap.get("open_questions")) if target in rows(obj(entry).get("blocks")) and text(obj(entry).get("question"))]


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


def traces_to_the_goal(item, _roadmap):
    return None if text(item.get("moves_goal")) else "Does not say how solving this moves the goal metric"


def later_has_no_date(item, _roadmap):
    kind = text(obj(item.get("timeline")).get("type")).lower()
    return None if kind in ("", "none") else "A Later item carries no date or quarter; a date this far out is a guess that reads as a promise"


def has_a_horizon(item, _roadmap):
    return None if placed(item) else "Not yet placed: ask how soon the person wants it worked on"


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


def risks_are_addressed(item, _roadmap):
    risks = obj(item.get("risks"))
    open_risks = []
    for name in RISKS:
        risk = obj(risks.get(name))
        accepted = ("addressed",) if name == "feasibility" else ("addressed", "accepted")
        if text(risk.get("status")).lower() not in accepted or not text(risk.get("note")):
            open_risks.append(name)
    if open_risks:
        return "Risk not addressed (needs a status and a note saying how): " + ", ".join(open_risks)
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


# id, requirement, where it applies, what it checks, the check.
# "shape" gates describe how a horizon writes its timeline; they are skipped when asking what an item would be ready for.
ROADMAP_GATES = [
    ("G01", "R11", "The goal names a metric with a baseline, a different target, a deadline and how it is measured", goal_is_measurable),
    ("G02", "R13", "The roadmap has an owner and a review date or cadence", has_owner_and_review),
    ("G03", "R14", "Something is listed as not being done, with the reason", says_what_is_cut),
    ("G04", "R12", "Now items fit the capacity left after the buffer for unplanned work", fits_capacity),
    ("G05", "R15", "Dependencies exist, do not loop, and never point to a later horizon", dependencies_hold),
    ("G06", "R25", "Every open question has an owner, a due date and what it blocks", open_questions_can_be_chased),
    ("G07", "R25", "Every open question is due before what it blocks needs the answer", answers_arrive_in_time),
    ("G08", "R25", "The roadmap has at least one item", has_items),
]
# A gate that lists no horizon applies only to an item not yet placed, which is otherwise held to the Later bar
# without its timeline shape: nobody has said it carries no date.
ITEM_GATES = [
    ("G09", "R10", (), False, "Has the horizon the person chose", has_a_horizon),
    ("G10", "R5", ("later", "next", "now"), False, "States the problem and who has it", states_the_problem),
    ("G11", "R5", ("later", "next", "now"), False, "Says how it moves the goal metric", traces_to_the_goal),
    ("G12", "R10", ("later",), True, "Carries no date or quarter", later_has_no_date),
    ("G13", "R16", ("next", "now"), False, "Has a solution hypothesis", has_a_hypothesis),
    ("G14", "R9", ("next",), False, "Has a rough size", has_a_rough_size),
    ("G15", "R10", ("next",), True, "Targets a quarter, not a date", next_targets_a_quarter),
    ("G16", "R9", ("now",), False, "Sized by engineering with a low and high estimate", sized_by_engineering),
    ("G17", "R6", ("now",), False, "Has a success metric with a baseline, a target and how it is measured", has_a_success_metric),
    ("G18", "R7", ("now",), False, "Has evidence and a stated confidence", has_evidence),
    ("G19", "R8", ("now",), False, "Value, usability, feasibility and viability risks are addressed", risks_are_addressed),
    ("G20", "R16", ("now",), False, "Has a named owner", has_an_owner),
    ("G21", "R10", ("now",), True, "Timeline is a range with a confidence level, or a hard date with its reason", now_has_an_honest_timeline),
]


def read_structure(roadmap):
    """Raises NotARoadmap when the file cannot be judged at all."""
    if not isinstance(roadmap, dict):
        raise NotARoadmap("the file must hold one JSON object")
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
        if not all(isinstance(other, str) for other in rows(item.get("depends_on"))):
            raise NotARoadmap(f"item {name}: 'depends_on' must list item ids")


def item_failures(item, roadmap, horizon, for_demotion=False):
    failed, total = [], 0
    for gate, requirement, horizons, shape, _what, check in ITEM_GATES:
        if horizon is None:
            applies = not horizons or ("later" in horizons and not shape)
        else:
            applies = horizon in horizons and not (for_demotion and shape)
        if not applies:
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
    for item in roadmap["items"]:
        words = text(item.get("problem")).split()
        if words and words[0].lower().strip(".,:") in OUTPUT_VERBS:
            found.append({"id": "W01", "message": f'Item {item["id"]}: the problem reads like something to build ("{words[0]} ..."), not a problem someone has'})
        if placed(item) == "now" and text(item.get("confidence")).lower() == "low":
            found.append({"id": "W03", "message": f"Item {item['id']}: committed to Now with low confidence; consider a smaller test first"})
    return found


def unchased(roadmap_failed, items, roadmap):
    """W04: something fails a gate and no open question says who is closing the gap."""
    found = []
    if any(f["gate"] not in ("G06", "G07") for f in roadmap_failed) and not waiting_on(roadmap, "roadmap"):
        found.append({"id": "W04", "message": "The roadmap has gaps and no open question blocking 'roadmap' says who is closing them"})
    for item in items:
        if item["failed"] and not item["waiting_on"]:
            found.append({"id": "W04", "message": f"Item {item['id']} has gaps and no open question blocking it says who is closing them"})
    return found


def check(roadmap):
    read_structure(roadmap)
    roadmap_failed = []
    for gate, requirement, _what, test in ROADMAP_GATES:
        message = test(roadmap)
        if message:
            roadmap_failed.append({"gate": gate, "requirement": requirement, "message": message})
    passed, total, items = len(ROADMAP_GATES) - len(roadmap_failed), len(ROADMAP_GATES), []
    for item in roadmap["items"]:
        failed, count = item_failures(item, roadmap, placed(item))
        passed, total = passed + count - len(failed), total + count
        items.append(
            {
                "id": item["id"],
                "title": text(item.get("title")) or "Untitled",
                "horizon": placed(item),
                "passed": count - len(failed),
                "total": count,
                "failed": failed,
                "ready_for": ready_for(item, roadmap),
                "waiting_on": [chase(entry) for entry in waiting_on(roadmap, item["id"])],
            }
        )
    return {
        "title": text(roadmap.get("title")) or "Untitled roadmap",
        "ready": not roadmap_failed and not any(item["failed"] for item in items),
        "score": {"passed": passed, "total": total},
        "roadmap": {"passed": len(ROADMAP_GATES) - len(roadmap_failed), "total": len(ROADMAP_GATES), "failed": roadmap_failed},
        "items": items,
        "waiting_on": [chase(entry) for entry in waiting_on(roadmap, "roadmap")],
        "warnings": sorted(warnings_for(roadmap) + unchased(roadmap_failed, items, roadmap), key=lambda warning: warning["id"]),
    }


def bar(passed, total, width=10):
    filled = round(width * passed / total) if total else 0
    return "\u2588" * filled + "\u2591" * (width - filled)


def report(result):
    score = result["score"]
    rule = "-" * 66
    lines = [
        f"Roadmap: {result['title']}",
        f"ready: {bar(score['passed'], score['total'])} {round(100 * score['passed'] / score['total'])}%",
        rule,
        f"{'Goal and roadmap':<30} {'':<6}[{bar(result['roadmap']['passed'], result['roadmap']['total'])}] {result['roadmap']['passed']}/{result['roadmap']['total']}",
    ]
    for item in result["items"]:
        label = f"{item['id']}  {item['title']}"[:30]
        if item["horizon"] is None:
            note = "  not yet placed"
        else:
            note = "" if item["ready_for"] == item["horizon"] else f"  ready for: {item['ready_for']}"
        lines.append(f"{label:<30} {item['horizon'] or 'unset':<6}[{bar(item['passed'], item['total'])}] {item['passed']}/{item['total']}{note}")
    lines.append(rule)
    failing = len(result["roadmap"]["failed"]) + sum(len(item["failed"]) for item in result["items"])
    lines.append("READY TO PUBLISH" if result["ready"] else f"NOT READY TO PUBLISH: {failing} gate(s) fail")
    if result["roadmap"]["failed"]:
        lines.append("Roadmap")
        lines += [f"  {f['gate']} ({f['requirement']}) {f['message']}" for f in result["roadmap"]["failed"]]
    for item in result["items"]:
        if item["failed"]:
            lines.append(f"Item {item['id']} ({item['horizon'] or 'not yet placed'})")
            lines += [f"  {f['gate']} ({f['requirement']}) {f['message']}" for f in item["failed"]]
    waits = [("Roadmap", wait) for wait in result["waiting_on"]] + [(f"Item {item['id']}", wait) for item in result["items"] for wait in item["waiting_on"]]
    if waits:
        lines.append("Waiting on")
        lines += [f"  {where}: {wait}" for where, wait in waits]
    if result["warnings"]:
        lines.append("Warnings (these do not block publishing)")
        lines += [f"  {w['id']} {w['message']}" for w in result["warnings"]]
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
    return f"{text(metric.get('name'))}: {span}, measured by {text(metric.get('measured_by'))}"


def with_unit(value, unit):
    """41% stays tight; a word unit such as person-weeks gets a space."""
    return f"{value:g}{unit}" if not unit[:1].isalpha() else f"{value:g} {unit}"


def amount(metric, field):
    value = number(metric.get(field))
    return "not set" if value is None else with_unit(value, text(metric.get("unit")))


def render(roadmap):
    """The roadmap as a page for people. A roadmap that fails its gates is still rendered, marked as a draft with the gaps."""
    result = check(roadmap)
    goal = obj(roadmap.get("goal"))
    out = [f"# {result['title']}", ""]
    if not result["ready"]:
        out += ["> **Draft, not ready to publish.** The gaps are listed at the end.", ""]
    out += [
        f"**Owner:** {shown(roadmap.get('owner'))}  ",
        review_line(roadmap),
        "",
        "## Goal",
        "",
        text(goal.get("statement")) or "Not set.",
        "",
    ]
    metric = obj(goal.get("metric"))
    out += [
        f"- **Metric:** {shown(metric.get('name'))}",
        f"- **Measured by:** {shown(metric.get('measured_by'))}",
        f"- **Baseline:** {amount(metric, 'baseline')}",
        f"- **Target:** {amount(metric, 'target')}",
        f"- **Deadline:** {shown(goal.get('deadline'))}",
    ]
    for horizon, heading in (("now", "Now"), ("next", "Next"), ("later", "Later"), (None, "Not yet placed")):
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
                f"- **Moves the goal by:** {text(item.get('moves_goal')) or 'not stated'}",
            ]
            if horizon == "now" and metric_gaps(item.get("metric")) is None:
                out.append(f"- **Success:** {measure(item.get('metric'))}")
            if text(item.get("solution")):
                out.append(f"- **Approach:** {text(item.get('solution'))}")
            if horizon in ("now", "next"):
                out.append(f"- **When:** {when(item)}")
            if text(item.get("owner")):
                out.append(f"- **Owner:** {text(item.get('owner'))}")
            out += [f"- **Waiting on:** {chase(entry)}" for entry in waiting_on(roadmap, item["id"])]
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


TEMPLATE = {
    "title": "",
    "owner": "",
    "review_date": "",
    "review_cadence": "",
    "goal": {"statement": "", "metric": {"name": "", "baseline": None, "target": None, "unit": "", "measured_by": ""}, "deadline": ""},
    "capacity": {"available": None, "unit": "", "buffer_pct": None},
    "items": [],
    "not_doing": [{"item": "", "reason": ""}],
    "open_questions": [{"question": "", "owner": "", "due": "", "blocks": []}],
}


# ---- Save file (R39, R41, R42, R44) ------------------------------------------------------------------------------
# The document plus one top-level "progress" key; the gates never read it. claude.ai copies only a skill's own folder
# and these scripts import only the standard library, so each coach carries this block; a test keeps the copies identical.

SAVE_VERSION = 1
SUMMARY_SCHEMA = 1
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
    for field in ("readiness_pct", "map_pct"):
        if not isinstance(value.get(field), int) or isinstance(value.get(field), bool) or not 0 <= value[field] <= 100:
            raise NotASaveFile(f"{where} needs {field} as a whole number from 0 to 100")
    return value


def _is_day(value):
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def read_progress(document, ideas):
    """The document's progress, checked; None when it has none (a document saved before R39)."""
    if "progress" not in document:
        return None
    progress = document["progress"]
    if not isinstance(progress, dict):
        raise NotASaveFile("progress is not an object")
    if progress.get("save_version") != SAVE_VERSION:
        raise NotASaveFile(f"progress.save_version must be {SAVE_VERSION}")
    for flag in ("guide_given", "stages_explained"):
        if not isinstance(progress.get(flag), bool):
            raise NotASaveFile(f"progress.{flag} must be true or false")
    stages = progress.get("ideas")
    if not isinstance(stages, dict) or set(stages) != set(ideas):
        raise NotASaveFile(f"progress.ideas must name exactly these ideas: {', '.join(ideas)}")
    for idea, stage in stages.items():
        if stage not in STAGES:
            raise NotASaveFile(f"progress.ideas.{idea} must be one of: {', '.join(STAGES)}")
    if progress.get("focus") not in ("", *ideas):
        raise NotASaveFile("progress.focus must be empty or one of the ideas")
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

    flat = {key: item for key, item in summary.items() if key != "stages"} | {f"stages.{key}": item for key, item in summary["stages"].items()}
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
    return (
        f"baseline: readiness {base['readiness_pct']}%, understanding {base['map_pct']}% ({base['date']})\n"
        f"now:      readiness {entry['readiness_pct']}%, understanding {entry['map_pct']}% ({entry['date']}"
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
    readiness = round(100 * result["score"]["passed"] / result["score"]["total"])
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
    checking = commands.add_parser("check", help="apply the gates and print the readiness map")
    checking.add_argument("file")
    checking.add_argument("--json", action="store_true", help="print the result as JSON")
    commands.add_parser("render", help="print the roadmap as a Markdown page").add_argument("file")
    commands.add_parser("template", help="print an empty roadmap file")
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
        roadmap = load(args.file)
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
