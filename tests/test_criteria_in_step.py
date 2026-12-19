"""The script, the page that explains the gates, and the requirements say the same thing.

pr-body P05 refuses a change to the gates page or the requirements that does not state its decision and what enforces
it. These tests are what make that cover the script too: its gates and thresholds cannot differ from the page.
"""

import re

import roadmap_check as rc
from conftest import ROOT, SKILL

PAGE = (SKILL / "references" / "readiness-gates.md").read_text(encoding="utf-8")
REQUIREMENTS = (ROOT / "docs" / "requirements" / "README.md").read_text(encoding="utf-8")


def rows(section):
    """Table rows under a heading, as lists of cells."""
    body = PAGE.split(f"## {section}\n", 1)[1].split("\n## ", 1)[0]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in body.split("\n") if re.match(r"\| (G\d\d|[A-Z][a-z])", line)]


def test_every_roadmap_gate_is_on_the_page_and_no_other():
    assert [row[0] for row in rows("Roadmap gates") if re.fullmatch(r"G\d\d", row[0])] == [gate[0] for gate in rc.ROADMAP_GATES]


def test_every_item_gate_is_on_the_page_with_the_same_horizons():
    on_page = {}
    for gate, later, nxt, now, _passes in (row for row in rows("Item gates") if re.fullmatch(r"G\d\d", row[0])):
        on_page[gate] = {h for h, cell in (("later", later), ("next", nxt), ("now", now)) if cell == "yes"}
    assert on_page == {gate[0]: set(gate[2]) for gate in rc.ITEM_GATES}


def test_the_thresholds_on_the_page_are_the_ones_the_script_uses():
    values = {row[2]: int(row[1]) for row in rows("Thresholds") if row[1].isdigit()}
    assert values == {"G10": rc.MIN_PROBLEM_WORDS, "G21": rc.MIN_RANGE_CONFIDENCE, "W02": rc.MIN_BUFFER_PCT}


def test_every_gate_cites_a_requirement_that_exists():
    numbered = set(re.findall(r"^## (R\d+)$", REQUIREMENTS, re.MULTILINE))
    cited = {gate[1] for gate in rc.ROADMAP_GATES + rc.ITEM_GATES}
    assert cited <= numbered, f"gates cite requirements that are not written down: {sorted(cited - numbered)}"


def test_each_of_the_six_criteria_has_a_gate():
    cited = {gate[1] for gate in rc.ITEM_GATES}
    assert {"R5", "R6", "R7", "R8", "R9", "R10"} <= cited


def test_every_requirement_states_whether_the_owner_confirmed_it():
    for number, body in re.findall(r"^## (R\d+)\n(.*?)(?=^## R\d+|\Z)", REQUIREMENTS, re.MULTILINE | re.DOTALL):
        assert re.search(r"^- Status: (confirmed|proposed)", body, re.MULTILINE), f"{number} has no status line"
