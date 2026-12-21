"""The roadmap page: roadmap_check.py render --html fills assets/roadmap-template.html from the save file.

Each lane's chips are its gates, one each, and every figure on the page is the script's own check --json."""

import copy
import json
import re
import sys

import pytest
import roadmap_check as rc
from conftest import ROADMAP, ROADMAP_SCRIPT, run

TEMPLATE = (ROADMAP / "assets" / "roadmap-template.html").read_text(encoding="utf-8")
SAVE_FILE = (ROADMAP / "references" / "roadmap-file.md").read_text(encoding="utf-8")
LANES = ("now", "next", "later")
DAY = "2026-12-20"
LEFT_OVER = re.compile(r"\{\{|\}\}|REPEAT|<!-- END|\[[^\]]*`")


def page_table():
    """The rows of the "Part on the card" table in references/roadmap-file.md: (part, gate, lanes)."""
    section = SAVE_FILE.split("## The page", 1)[1].split("\n## ", 1)[0]
    found = []
    for line in section.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.fullmatch(r"G\d\d", cells[1]):
            found.append((cells[0], cells[1], tuple(lane for lane, mark in zip(LANES, cells[2:], strict=True) if mark == "yes")))
    return found


def shown(page):
    return re.sub(r"<!--.*?-->|<style>.*?</style>", "", page, flags=re.DOTALL)


def text_of(page):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", shown(page)))


def page_of(tmp_path, roadmap):
    path = tmp_path / "roadmap.save.json"
    path.write_text(json.dumps(roadmap), encoding="utf-8")
    status, out, err = run(sys.executable, ROADMAP_SCRIPT, "render", path, "--html", "--date", DAY)
    assert status == 0, err
    return out, json.loads(run(sys.executable, ROADMAP_SCRIPT, "check", path, "--json")[1])


def lane(page, name):
    return page.split(f'<div class="col {name}">', 1)[1].split('<div class="col ', 1)[0].split('<section class="ideas">', 1)[0]


def cards(column):
    return column.split('<div class="card">')[1:]


@pytest.mark.parametrize("name", LANES)
def test_each_lane_shows_one_chip_per_gate_of_its_horizon(name):
    rows = [(part, gate) for part, gate, lanes in page_table() if name in lanes]
    gates = [gate for gate, _requirement, horizons, *_rest in rc.ITEM_GATES if name in horizons]
    assert sorted(gate for _part, gate in rows) == sorted(gates)
    assert list(rc.CHIPS[name].items()) == [(gate, part) for part, gate in rows if gate != rc.GOAL_LINE]


def test_the_template_names_no_gate_and_no_retired_bucket():
    assert not re.search(r"\bG\d\d\b|\bR\d\d?\b", shown(TEMPLATE)) and "Foundations" not in TEMPLATE


def test_the_example_roadmap_prints_every_section_and_its_figures(tmp_path, ready):
    page, result = page_of(tmp_path, ready)
    assert not LEFT_OVER.search(page) and "<script" not in page.lower()
    for section in ('<h2 id="panel-name">Direction</h2>', "<h2>Ideas</h2>", "<h2>Not doing</h2>", "<h2>Open questions</h2>"):
        assert section in page
    words = text_of(page)
    assert result["ready"] and "Draft" not in words and DAY in words
    assert f"Readiness {result['score']['pct']}%" in words
    for name in LANES:
        part = result["sections"][name]
        assert f"{round(100 * part['passed'] / part['total'])}%" in text_of(lane(page, name))
    for item in result["items"]:
        column = lane(page, item["horizon"])
        card = next(card for card in cards(column) if f'<span class="id">{item["id"]}</span>' in card)
        assert f"{item['passed']} of {item['total']} ready" in card
        chips = re.findall(r'<span class="chip (ok|gap)">([^<]+)</span>', card.split('<div class="chips">', 1)[1])
        failed = {entry["gate"] for entry in item["failed"]}
        assert chips == [("gap" if gate in failed else "ok", chip) for gate, chip in rc.CHIPS[item["horizon"]].items()]
    assert "next question" not in words


def test_a_failing_item_shows_its_gap_chip_and_the_draft_mark(tmp_path, ready):
    broken = copy.deepcopy(ready)
    broken["items"][0]["problem"] = ""
    page, result = page_of(tmp_path, broken)
    assert not result["ready"] and "Draft: subject to change" in text_of(page)
    first = cards(lane(page, broken["items"][0]["horizon"]))[0]
    assert '<span class="chip gap">Problem</span>' in first


def test_an_empty_roadmap_prints_dashes_and_no_total(tmp_path):
    empty = json.loads(run(sys.executable, ROADMAP_SCRIPT, "template")[1])
    page, result = page_of(tmp_path, empty)
    assert result["score"]["pct"] is None and not LEFT_OVER.search(page)
    words = text_of(page)
    assert "Readiness —" in words and "none recorded" in words
    assert "Nothing committed yet." in words and "None open." in words


def test_text_from_the_save_file_is_escaped(tmp_path, ready):
    ready["title"] = "<script>x</script> {{title}} <!-- REPEAT now -->"
    page, _ = page_of(tmp_path, ready)
    assert "<script>" not in page and "&lt;script&gt;" in page and "{{title}}" in page


def test_markdown_render_is_unchanged_without_html(tmp_path, ready):
    path = tmp_path / "roadmap.save.json"
    path.write_text(json.dumps(ready), encoding="utf-8")
    status, out, _ = run(sys.executable, ROADMAP_SCRIPT, "render", path)
    assert status == 0 and out.startswith(f"# {ready['title']}")


def test_the_page_key_is_kept_off_the_page(tmp_path, ready):
    ready["page"] = {"where": "confluence", "id": "PAGE-4471"}
    page, result = page_of(tmp_path, ready)
    assert result["ready"] and "PAGE-4471" not in page and "confluence" not in page


def test_no_link_on_the_page_takes_its_address_from_the_save_file():
    assert not re.search(r"""(?:href|src)\s*=\s*["']?[^"'>]*\{\{""", TEMPLATE)


def test_a_bad_date_is_refused(tmp_path, ready):
    path = tmp_path / "roadmap.save.json"
    path.write_text(json.dumps(ready), encoding="utf-8")
    status, out, err = run(sys.executable, ROADMAP_SCRIPT, "render", path, "--html", "--date", "2027-13-01")
    assert status == 2 and not out and "--date" in err
