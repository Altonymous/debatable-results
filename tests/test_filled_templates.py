"""Fills the task-brief and home page templates from example save files, as a coach would, and checks the result.

Every slot must have a source: the filler knows each slot's text, so a slot added to a template without a source in
the save file, the home index or the script's output fails here. A filled page keeps every section and no "[" slot.
"""

import json
import re
import sys

import roadmap_check
import task_brief_check as tb
from conftest import ROADMAP, ROADMAP_SCRIPT, TASK_BRIEF, TASK_BRIEF_SCRIPT, run

ASSETS = TASK_BRIEF / "assets"
TODAY = "2026-12-20"
SLOT = re.compile(r"\[(?:[^\[\]]|\[\])*\]")
BLOCK = re.compile(r"<!-- REPEAT ([\w-]+)[^>]*-->(.*?)<!-- END \1 -->", re.DOTALL)
COACH_PAGE = {"roadmap": "Roadmap-Coach", "task-brief": "Task-Brief-Coach"}
KIND = {"roadmap": "Roadmap", "task-brief": "Task brief", "prd": "PRD"}


def fill(text, repeats, slots, context=()):
    """Copies each REPEAT block once per entry (with no entries, its "empty" line), then fills every slot.

    repeats maps a block name to a function of the enclosing entries that returns its entries; slots maps a slot's
    text to a function of the enclosing entries that returns its value."""

    def block(match):
        name, inner = match.group(1), match.group(2)
        return "".join(fill(inner, repeats, slots, (*context, entry)) for entry in repeats[name](context))

    text = BLOCK.sub(block, text)
    text = re.sub(r"<!-- empty: (.*?) -->", lambda m: "", text)

    def slot(match):
        if match.group(0) not in slots:
            raise AssertionError(f"no source for slot {match.group(0)}")
        return str(slots[match.group(0)](context))

    parts = re.split(r"(<!--.*?-->|<style>.*?</style>)", text, flags=re.DOTALL)
    return "".join(part if index % 2 else SLOT.sub(slot, part) for index, part in enumerate(parts))


def shown(page):
    return re.sub(r"<!--.*?-->|<style>.*?</style>", "", page, flags=re.DOTALL)


def dash(value):
    return value if value not in ("", None, []) else "—"


def check_json(script, path):
    return json.loads(run(sys.executable, script, "check", path, "--json")[1])


def test_the_brief_template_fills_from_the_example_brief(tmp_path):
    brief = json.loads((ASSETS / "example-brief.json").read_text(encoding="utf-8"))
    path = tmp_path / "brief.save.json"
    path.write_text(json.dumps(brief), encoding="utf-8")
    result = check_json(TASK_BRIEF_SCRIPT, path)
    last = lambda c: c[-1]  # noqa: E731
    check = lambda key_command, key_manual: lambda c: c[-1][key_command if c[-1]["kind"] == "command" else key_manual]  # noqa: E731
    repeats = {
        "in-scope": lambda c: brief["scope"]["in"],
        "out-of-scope": lambda c: brief["scope"]["out"],
        "constraint": lambda c: brief["scope"]["constraints"],
        "context": lambda c: brief["context"],
        "check": lambda c: brief["checks"],
        "done": lambda c: brief["done"],
        "open-question": lambda c: brief["open_questions"],
    }
    slots = {
        "[Brief title]": lambda c: brief["title"],
        "[Brief title: `title`]": lambda c: brief["title"],
        "[`owner`: the person who answers the agent's questions and says it is done]": lambda c: brief["owner"],
        '[`serves`: the issue, roadmap item or requirement, or "—"]': lambda c: dash(brief["serves"]),
        "[today's date]": lambda c: TODAY,
        "[N]": lambda c: result["score"]["passed"],
        "[M]": lambda c: result["score"]["total"],
        "[ ✓]": lambda c: " ✓" if result["ready"] else "",
        "[`outcome`: what will be true when the work is done]": lambda c: brief["outcome"],
        "[`reason`: what goes wrong today, or what it makes possible]": lambda c: brief["reason"],
        "[`scope.in[]`: a path, module or area the work may change]": last,
        "[`scope.out[]`: what the work must leave alone]": last,
        "[`scope.constraints[]`: a rule the work must respect]": last,
        "[`context[].source`]": lambda c: c[-1]["source"],
        "[`context[].why`]": lambda c: c[-1]["why"],
        "[`checks[].id`]": lambda c: c[-1]["id"],
        "[Command | By hand, from `checks[].kind`]": lambda c: "Command" if c[-1]["kind"] == "command" else "By hand",
        "[`checks[].command` | `checks[].step`]": check("command", "step"),
        "[`checks[].expect` | `checks[].observe`]": check("expect", "observe"),
        "[The agent | `checks[].by`]": lambda c: "The agent" if c[-1]["kind"] == "command" else c[-1]["by"],
        "[No check can be a command the agent runs, because `no_command_reason`]": lambda c: brief["no_command_reason"],
        "[`done[].criterion`]": lambda c: c[-1]["criterion"],
        '[`done[].checked_by`, joined with ", "]': lambda c: ", ".join(c[-1]["checked_by"]),
        "[`open_questions[].question`]": lambda c: c[-1]["question"],
        "[`open_questions[].owner`]": lambda c: dash(c[-1]["owner"]),
        "[`open_questions[].due`]": lambda c: dash(c[-1]["due"]),
        "[Yes | No, from `open_questions[].blocking`]": lambda c: "Yes" if c[-1]["blocking"] else "No",
        "[`open_questions[].assumption`]": lambda c: dash(c[-1]["assumption"]),
    }
    page = fill((ASSETS / "brief-template.html").read_text(encoding="utf-8"), repeats, slots)
    visible = shown(page)
    assert "[" not in visible, re.findall(r"\[[^\]]*\]", visible)
    for section in ("Scope", "Start here", "Checks", "Done when", "Open questions"):
        assert f"<h2>{section}</h2>" in page
    for value in (brief["outcome"], brief["owner"], *brief["scope"]["in"], *(check["id"] for check in brief["checks"])):
        assert value in visible
    assert f"{len(tb.BRIEF_GATES)} of {len(tb.BRIEF_GATES)}" in visible


def ideas(skill):
    """The idea names from a coach's references/learning.md, in order, paired with its script's keys."""
    section = (skill / "references" / "learning.md").read_text(encoding="utf-8").split("## The ideas", 1)[1].split("\n## ", 1)[0]
    return [line.split("|")[1].strip() for line in section.splitlines() if line.startswith("| ") and not line.startswith("| Idea")]


def test_the_home_template_fills_from_an_index_and_its_save_files(tmp_path):
    roadmap = json.loads((ROADMAP / "assets" / "example-roadmap.json").read_text(encoding="utf-8"))
    brief = json.loads((ASSETS / "example-brief.json").read_text(encoding="utf-8"))
    progress = json.loads(run(sys.executable, TASK_BRIEF_SCRIPT, "template")[1])["progress"]
    progress |= {"ideas": dict.fromkeys(tb.IDEAS, "not met yet") | {"outcome": "Shu", "done": "Ha"}, "stopped_at": "Asked who accepts the work."}
    brief["progress"] = progress
    (tmp_path / "roadmap.save.json").write_text(json.dumps(roadmap), encoding="utf-8")
    (tmp_path / "brief.save.json").write_text(json.dumps(brief), encoding="utf-8")
    index = {
        "index_version": 1,
        "home_artifact_id": "",
        "documents": [
            {"coach": "task-brief", "title": brief["title"], "save_file": "brief.save.json", "page": "brief.md", "updated": "2026-12-20"},
            {"coach": "roadmap", "title": roadmap["title"], "save_file": "roadmap.save.json", "page": "", "updated": "2026-12-19"},
        ],
    }
    saves = {doc["save_file"]: json.loads((tmp_path / doc["save_file"]).read_text(encoding="utf-8")) for doc in index["documents"]}
    scripts = {"roadmap": ROADMAP_SCRIPT, "task-brief": TASK_BRIEF_SCRIPT}
    results = {doc["save_file"]: check_json(scripts[doc["coach"]], tmp_path / doc["save_file"]) for doc in index["documents"]}

    def rows(doc):
        result = results[doc["save_file"]]
        if doc["coach"] == "task-brief":
            return [("Ready to hand over", f"{result['score']['passed']} of {result['score']['total']}", result["ready"])]
        found = [(name.title(), f"{round(100 * part['passed'] / part['total'])}%", part["passed"] == part["total"]) for name, part in result["sections"].items()]
        return [*found, ("Total", f"{result['score']['pct']}%", result["score"]["pct"] == 100)]

    coaches = [coach for coach in ("roadmap", "task-brief") if any(doc["coach"] == coach for doc in index["documents"])]
    skills = {"roadmap": ROADMAP, "task-brief": TASK_BRIEF}

    def stages(coach):
        latest = max((doc for doc in index["documents"] if doc["coach"] == coach), key=lambda doc: doc["updated"])
        recorded = saves[latest["save_file"]].get("progress", {}).get("ideas", {})
        keys = tb.IDEAS if coach == "task-brief" else roadmap_check.IDEAS
        return [(name, recorded.get(key, "not met yet").capitalize()) for name, key in zip(ideas(skills[coach]), keys, strict=True)]

    repeats = {
        "document": lambda c: sorted(index["documents"], key=lambda doc: doc["updated"], reverse=True),
        "readiness-row": lambda c: rows(c[-1]),
        "stopped": lambda c: sorted(index["documents"], key=lambda doc: doc["updated"], reverse=True),
        "coach": lambda c: coaches,
        "idea": lambda c: stages(c[-1]),
    }
    slots = {
        "[the number of entries in the index's `documents`]": lambda c: len(index["documents"]),
        "[today's date]": lambda c: TODAY,
        "[Roadmap | Task brief | PRD]": lambda c: KIND[c[-1]["coach"]],
        "[`title`]": lambda c: c[-1]["title"],
        "[`page`]": lambda c: c[-1]["page"],
        "[`updated`]": lambda c: c[-1]["updated"],
        "[the row's name]": lambda c: c[-1][0],
        "[the row's figure]": lambda c: c[-1][1],
        "[ ✓ when 100%]": lambda c: " ✓" if c[-1][2] else "",
        "[`progress.stopped_at`]": lambda c: dash(saves[c[-1]["save_file"]].get("progress", {}).get("stopped_at", "")),
        "[Roadmap coach | Task-brief coach | PRD coach]": lambda c: {"roadmap": "Roadmap coach", "task-brief": "Task-brief coach"}[c[0]],
        "[the coach page]": lambda c: "https://github.com/Altonymous/debatable-results/wiki/" + COACH_PAGE[c[0]],
        "[the idea's name]": lambda c: c[-1][0],
        "[its stage]": lambda c: c[-1][1],
    }
    page = fill((ASSETS / "home-template.html").read_text(encoding="utf-8"), repeats, slots)
    visible = shown(page)
    assert "[" not in visible, re.findall(r"\[[^\]]*\]", visible)
    for section in ("Your documents", "Where you stopped", "What you understand"):
        assert f"<h2>{section}</h2>" in page
    assert brief["title"] in visible and roadmap["title"] in visible and "Asked who accepts the work." in visible
    assert visible.count("Read about it") == sum(len(stages(coach)) for coach in coaches)
    assert ">Ha<" in visible and "Ready to hand over" in visible and "Direction" in visible
