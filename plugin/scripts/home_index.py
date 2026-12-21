#!/usr/bin/env python3
"""Checks the home index, the small file beside the save files that the person's home page is built from.

The index holds only what no save file can: the home page's artifact id and the list of the person's documents, each
with its coach, its save file and the day it was last updated. Each page's link, readiness, stages and where a session
stopped are read from the save files themselves, so the index never holds a second copy of them (R35, #186).

Every coach writes the same index, so it lives at the plugin level beside the score sender.

Usage:
    home_index.py check home.index.json
    home_index.py render home.index.json [--date YYYY-MM-DD]
    home_index.py template
    home_index.py look [folder]

render prints the home page as one static HTML page, filled from the coach skills' assets/home-template.html with
the index, each save file it lists (beside the index) and each coach's own check; the coach never writes into it.
A save file's page.link that is neither "" nor an https:// address stops the page, so no other link is ever printed.

look prints whether the home index and any save file are in the folder (this one unless named). Finding nothing is
the ordinary first session, so it always exits 0 and a coach looks with it, never with a command that fails on a file
that is not there.

Exit status: 0 the index holds (or the page was printed, or look ran), 1 a rule is broken, 2 a file cannot be read.

Rules (each failure line starts with the rule's id):
  I01  the index is an object with exactly the keys index_version, home_artifact_id and documents
  I02  index_version is 2; version 1 also held each document's page, which now lives in its save file
  I03  home_artifact_id is "" until the home page is first published, then the artifact's id
  I04  documents is a list of objects, each with exactly the keys coach, title, save_file and updated
  I05  coach names a coach: roadmap or task-brief
  I06  title is the document's title, not empty
  I07  save_file is a file name beside the index, ending in .save.json, and no two documents share one
  I08  retired; a page's link is now the save file's page.link, checked when the page is printed
  I09  updated is a real date, YYYY-MM-DD

Standard library only.
"""

import html
import importlib.util
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True  # importing a coach's script must not leave a cache inside the plugin

SKILLS = Path(__file__).resolve().parent.parent / "skills"
PAGE_TEMPLATE = SKILLS / "task-brief" / "assets" / "home-template.html"
# One stylesheet for every coach page, so the pages cannot drift apart in look. It ships in the roadmap skill's assets.
PAGE_STYLE = SKILLS / "roadmap" / "assets" / "page-style.html"
STYLE_SLOT = "<!-- SHARED STYLE -->"
WIKI = "https://github.com/Altonymous/debatable-results/wiki/"
# Each coach's heading over its documents, its own name and its wiki page.
COACH_PAGES = {"roadmap": ("Roadmaps", "Roadmap Coach", "Roadmap-Coach"), "task-brief": ("Task Briefs", "Task-Brief Coach", "Task-Brief-Coach")}
SCRIPTS = {"roadmap": "roadmap_check", "task-brief": "task_brief_check"}
NOTE = re.compile(r"<!-- TEMPLATE NOTE.*?-->\n", re.DOTALL)
PART = re.compile(r"<!-- REPEAT ([\w-]+) -->(.*?)<!-- END \1 -->|\{\{(\w+)\}\}", re.DOTALL)

INDEX_VERSION = 2
COACHES = ("roadmap", "task-brief")
TOP_KEYS = ("index_version", "home_artifact_id", "documents")
DOCUMENT_KEYS = ("coach", "title", "save_file", "updated")
ARTIFACT_ID = re.compile(r"[A-Za-z0-9_-]{1,100}")
SAVE_FILE = re.compile(r"[\w.-]+\.save\.json")
INDEX_NAME = "home.index.json"


def is_day(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def page_link(save):
    """The save file's page.link (#183): "" with no page yet, else the artifact's https:// address; None when broken."""
    page = save.get("page", {"link": ""})
    link = page.get("link") if isinstance(page, dict) else None
    if link == "":
        return ""
    if isinstance(link, str) and link.startswith("https://") and len(link) > len("https://") and not re.search(r"\s", link):
        return link
    return None


def problems(index):
    """The broken rules, as (rule, message) pairs; empty when the index holds."""
    if set(index) != set(TOP_KEYS):
        return [("I01", f"the index needs exactly the keys {', '.join(TOP_KEYS)}; it has {', '.join(sorted(index)) or 'none'}")]
    found = []
    if index["index_version"] != INDEX_VERSION or isinstance(index["index_version"], bool):
        found.append(("I02", f"index_version must be {INDEX_VERSION}"))
    home = index["home_artifact_id"]
    if not isinstance(home, str) or (home and not ARTIFACT_ID.fullmatch(home)):
        found.append(("I03", 'home_artifact_id must be "" or the home page\'s artifact id'))
    documents = index["documents"]
    if not isinstance(documents, list):
        return [*found, ("I04", "documents must be a list")]
    seen = set()
    for number, document in enumerate(documents):
        where = f"documents[{number}]"
        if not isinstance(document, dict) or set(document) != set(DOCUMENT_KEYS):
            found.append(("I04", f"{where} needs exactly the keys {', '.join(DOCUMENT_KEYS)}"))
            continue
        if document["coach"] not in COACHES:
            found.append(("I05", f"{where}: coach must be one of {', '.join(COACHES)}"))
        if not isinstance(document["title"], str) or not document["title"].strip():
            found.append(("I06", f"{where}: title must not be empty"))
        save_file = document["save_file"]
        if not isinstance(save_file, str) or not SAVE_FILE.fullmatch(save_file):
            found.append(("I07", f"{where}: save_file must be a file name ending in .save.json, with no folder"))
        elif save_file in seen:
            found.append(("I07", f"{where}: {save_file} is already listed"))
        else:
            seen.add(save_file)
        if not is_day(document["updated"]):
            found.append(("I09", f"{where}: updated must be a real date, YYYY-MM-DD"))
    return found


class CannotRender(Exception):
    """A file the home page needs cannot be read, so no page is printed."""


def fill(page, values):
    """Copies each REPEAT block once per entry values[name] lists, and puts each {{name}} value in, escaped.

    One pass, so text from a save file is never read again as a part of the template."""

    def part(match):
        if match.group(3):
            return html.escape(str(values[match.group(3)]))
        return "".join(fill(match.group(2), {**values, **entry}) for entry in values[match.group(1)])

    return PART.sub(part, page)


def page_template():
    """The page's template with the plugin's shared stylesheet put in at its slot, so the printed page is one file."""
    page = NOTE.sub("", PAGE_TEMPLATE.read_text(encoding="utf-8"))
    return page.replace(STYLE_SLOT, PAGE_STYLE.read_text(encoding="utf-8").strip(), 1)


def coach_script(coach):
    name = SCRIPTS[coach]
    spec = importlib.util.spec_from_file_location(name, SKILLS / coach / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def idea_names(coach):
    """The principles' names, in order, from the coach's references/learning.md ("The principles"), which its IDEAS keys follow."""
    section = (SKILLS / coach / "references" / "learning.md").read_text(encoding="utf-8").split("## The principles", 1)[1].split("\n## ", 1)[0]
    return [line.split("|")[1].strip() for line in section.splitlines() if line.startswith("| ") and not line.startswith("| Principle")]


def row(name, passed, total):
    if not total:
        return {"name": name, "figure": "\u2014", "pct": 0, "done": []}
    pct = round(100 * passed / total)
    return {"name": name, "figure": f"{pct}%", "pct": pct, "done": [{}] if passed == total else []}


def readiness_rows(coach, result):
    """The coach's own figures from its check: the roadmap's rows and its Readiness, or the brief's Readiness."""
    if coach == "task-brief":
        score = result["score"]
        return [row("Readiness", score["passed"], score["total"])]
    rows = [row(name.title(), part["passed"], part["total"]) for name, part in result["sections"].items()]
    pct = result["score"]["pct"]
    total = (
        {"name": "Readiness", "figure": "\u2014", "pct": 0, "done": []}
        if pct is None
        else {"name": "Readiness", "figure": f"{pct}%", "pct": pct, "done": [{}] if pct == 100 else []}
    )
    return [*rows, total]


def page_values(index, folder, today):
    """Every value on the home page, from the index, the save files it lists and each coach's check."""
    documents = sorted(index["documents"], key=lambda document: document["updated"], reverse=True)
    scripts, saves, cards = {}, {}, []
    for document in documents:
        coach = document["coach"]
        module = scripts.setdefault(coach, coach_script(coach))
        path = folder / document["save_file"]
        try:
            saves[document["save_file"]] = save = module.load(str(path))
            result = module.check(save)
        except Exception as error:  # each coach raises its own "not a document" and "not a save file" errors
            raise CannotRender(f"{document['save_file']}: {error}") from error
        page = page_link(save)
        if page is None:
            raise CannotRender(f'{document["save_file"]}: page.link must be "" or an https:// address')
        *rows, readiness = readiness_rows(coach, result)
        cards.append(
            {
                "coach": coach,
                "title": document["title"],
                "page": [{"href": page}] if page else [],
                "no-page": [] if page else [{}],
                "updated": document["updated"],
                "readiness": [readiness],
                "row": rows,
                "has-rows": [{}] if rows else [],
            }
        )
    coaches = []
    for coach in COACHES:
        own = [document for document in documents if document["coach"] == coach]
        if not own:
            continue
        module, latest = scripts[coach], own[0]["save_file"]
        try:
            progress = module.read_progress(saves[latest], module.IDEAS)
        except Exception as error:  # the coach's own "not a save file" error
            raise CannotRender(f"{latest}: {error}") from error
        stages = progress["ideas"] if progress else {}
        # Worked out fresh from the stages, as the score command does, never copied from a recorded score.
        pct = module.map_pct(progress, module.IDEAS) if progress else 0
        understanding = f"{pct}%" if progress else "\u2014"
        link = WIKI + COACH_PAGES[coach][2]
        ideas = [{"idea": name, "stage": str(stages.get(key, "not met yet")).capitalize()} for name, key in zip(idea_names(coach), module.IDEAS, strict=True)]
        stopped = []
        for document in own:
            last = saves[document["save_file"]].get("progress")
            where = last.get("stopped_at", "") if isinstance(last, dict) else ""
            stopped.append({"title": document["title"], "stopped": where.strip() if isinstance(where, str) and where.strip() else "\u2014"})
        coaches.append({"coach": COACH_PAGES[coach][1], "page": link, "understanding": understanding, "pct": pct, "idea": ideas, "stopped": stopped})
    groups = [
        {"kinds": COACH_PAGES[coach][0], "document": [card for card in cards if card["coach"] == coach]}
        for coach in COACHES
        if any(card["coach"] == coach for card in cards)
    ]
    return {
        "count": len(documents),
        "updated": today,
        "kind-group": groups,
        "coach": coaches,
        "no-documents": [] if documents else [{}],
    }


def render(index, folder, today):
    return fill(page_template(), page_values(index, folder, today))


def template():
    return {"index_version": INDEX_VERSION, "home_artifact_id": "", "documents": []}


def look(folder):
    try:
        names = sorted(entry.name for entry in Path(folder).iterdir() if entry.is_file())
    except OSError as error:
        return [f"cannot look in {folder}: {error}"]
    saves = [name for name in names if SAVE_FILE.fullmatch(name)]
    return [
        f"{INDEX_NAME}: {'here' if INDEX_NAME in names else 'not here'}",
        f"save files: {', '.join(saves) if saves else 'none here'}",
    ]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["template"]:
        print(json.dumps(template(), indent=2))
        return 0
    if argv[:1] == ["look"] and len(argv) <= 2:
        for line in look(argv[1] if len(argv) == 2 else "."):
            print(f"home-index: {line}")
        return 0
    today = date.today().isoformat()
    if argv[:1] == ["render"] and len(argv) == 4 and argv[2] == "--date":
        if not is_day(argv[3]):
            print("home-index: --date needs a date like 2027-01-31", file=sys.stderr)
            return 2
        argv, today = argv[:2], argv[3]
    if len(argv) != 2 or argv[0] not in ("check", "render"):
        print(__doc__.split("Usage:", 1)[1].split("Exit status", 1)[0].rstrip(), file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as handle:
            index = json.load(handle)
    except (OSError, ValueError) as error:
        print(f"home-index: cannot read {argv[1]}: {error}", file=sys.stderr)
        return 2
    if not isinstance(index, dict):
        print(f"home-index: {argv[1]} is not a JSON object", file=sys.stderr)
        return 2
    found = problems(index)
    for rule, message in found:
        print(f"home-index: {rule} {message}", file=sys.stderr if argv[0] == "render" else sys.stdout)
    if found:
        return 1
    if argv[0] == "render":
        try:
            sys.stdout.write(render(index, Path(argv[1]).resolve().parent, today))
        except CannotRender as error:
            print(f"home-index: cannot read {error}", file=sys.stderr)
            return 2
        return 0
    print(f"home-index: holds, {len(index['documents'])} document(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
