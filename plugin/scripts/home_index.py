#!/usr/bin/env python3
"""Checks the home index, the small file beside the save files that the person's home page is built from.

The index holds only what no save file can: the home page's artifact id and the list of the person's documents, each
with its coach, its save file, a link to its page and the day it was last updated. Readiness, stages and where a
session stopped are read from the save files themselves, so the index never holds a second copy of them.

Every coach writes the same index, so it lives at the plugin level beside the score sender.

Usage:
    home_index.py check home.index.json
    home_index.py template

Exit status: 0 the index holds, 1 a rule is broken, 2 the file cannot be read as a JSON object.

Rules (each failure line starts with the rule's id):
  I01  the index is an object with exactly the keys index_version, home_artifact_id and documents
  I02  index_version is 1
  I03  home_artifact_id is "" until the home page is first published, then the artifact's id
  I04  documents is a list of objects, each with exactly the keys coach, title, save_file, page and updated
  I05  coach names a coach: roadmap, task-brief or prd
  I06  title is the document's title, not empty
  I07  save_file is a file name beside the index, ending in .save.json, and no two documents share one
  I08  page is "" while the document has no page, an https:// address, or a relative path that stays beside the index
  I09  updated is a real date, YYYY-MM-DD

Standard library only.
"""

import json
import re
import sys
from datetime import date

INDEX_VERSION = 1
COACHES = ("roadmap", "task-brief", "prd")
TOP_KEYS = ("index_version", "home_artifact_id", "documents")
DOCUMENT_KEYS = ("coach", "title", "save_file", "page", "updated")
ARTIFACT_ID = re.compile(r"[A-Za-z0-9_-]{1,100}")
SAVE_FILE = re.compile(r"[\w.-]+\.save\.json")


def is_day(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def is_page(value):
    if value == "":
        return True
    if not isinstance(value, str) or value != value.strip() or not value:
        return False
    if value.startswith("https://"):
        return len(value) > len("https://") and not re.search(r"\s", value)
    if "://" in value or value.startswith("/") or "\\" in value:
        return False
    return ".." not in value.split("/")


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
        if not is_page(document["page"]):
            found.append(("I08", f'{where}: page must be "", an https:// address, or a relative path with no ..'))
        if not is_day(document["updated"]):
            found.append(("I09", f"{where}: updated must be a real date, YYYY-MM-DD"))
    return found


def template():
    return {"index_version": INDEX_VERSION, "home_artifact_id": "", "documents": []}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["template"]:
        print(json.dumps(template(), indent=2))
        return 0
    if len(argv) != 2 or argv[0] != "check":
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
        print(f"home-index: {rule} {message}")
    if found:
        return 1
    print(f"home-index: holds, {len(index['documents'])} document(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
