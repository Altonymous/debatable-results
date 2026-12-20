"""The roadmap page template: its slots name save-file fields, and its chips are the gates, one each."""

import re

import pytest
import roadmap_check as rc
from conftest import ROADMAP

TEMPLATE = (ROADMAP / "assets" / "roadmap-template.html").read_text(encoding="utf-8")
SAVE_FILE = (ROADMAP / "references" / "roadmap-file.md").read_text(encoding="utf-8")
LANES = ("now", "next", "later")


def page_table():
    """The rows of the "Part on the card" table in references/roadmap-file.md: (part, gate, lanes)."""
    section = SAVE_FILE.split("## The page", 1)[1].split("\n## ", 1)[0]
    found = []
    for line in section.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.fullmatch(r"G\d\d", cells[1]):
            found.append((cells[0], cells[1], tuple(lane for lane, mark in zip(LANES, cells[2:], strict=True) if mark == "yes")))
    return found


def chips_in(lane):
    column = TEMPLATE.split(f'<div class="col {lane}">', 1)[1].split('<div class="col ', 1)[0]
    return re.findall(r'<span class="chip gap">([^<]+)</span>', column.split('<div class="chips">', 1)[1].split("</div>", 1)[0])


def test_every_field_a_slot_names_is_a_save_file_field():
    named = {name for slot in re.findall(r"\[([^\]]*`[^\]]*)\]", TEMPLATE) for name in re.findall(r"`([^`]+)`", slot)}
    missing = sorted(
        part for name in named if name != "check --json" for part in re.split(r"\.|\[\]", name) if part and f"`{part}`" not in SAVE_FILE and f'"{part}"' not in SAVE_FILE
    )
    assert named and not missing, f"slots name fields references/roadmap-file.md does not have: {missing}"


@pytest.mark.parametrize("lane", LANES)
def test_each_lane_shows_one_part_per_gate_of_its_horizon(lane):
    rows = [(part, gate) for part, gate, lanes in page_table() if lane in lanes]
    gates = [gate for gate, _requirement, horizons, *_rest in rc.ITEM_GATES if lane in horizons]
    assert sorted(gate for _part, gate in rows) == sorted(gates)
    assert chips_in(lane) == [part for part, gate in rows if gate != "G11"]


def test_the_page_names_no_gate_and_no_retired_bucket():
    shown = re.sub(r"<!--.*?-->|<style>.*?</style>", "", TEMPLATE, flags=re.DOTALL)
    assert not re.search(r"\bG\d\d\b|\bR\d\d?\b", shown) and "Foundations" not in TEMPLATE
