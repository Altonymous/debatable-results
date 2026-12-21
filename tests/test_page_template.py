"""The roadmap page: roadmap_check.py render --html fills assets/roadmap-template.html from the save file.

A card's chips are the parts it still fails, and every figure on the page is the script's own check --json."""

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
    return page.split(f'<details class="col {name}"', 1)[1].split('<details class="col ', 1)[0].split('<details class="questions fold"', 1)[0]


def cards(column):
    return column.split('<details class="card" open>')[1:]


def card_of(page, item):
    return next(card for card in cards(lane(page, item["horizon"])) if f'<span class="id">{item["id"]}</span>' in card)


def chips(card):
    return re.findall(r'<span class="chip gap">([^<]+)</span>', card.split('<div class="chips">', 1)[1].split("</div>", 1)[0])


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
    values = rc.page_values(ready, rc.check(ready), DAY)
    assert not LEFT_OVER.search(page) and "<script" not in page.lower()
    for section in ('<h2 id="panel-name">Direction</h2>', "<h2>Ideas</h2>", "<h2>Not Doing</h2>", "<h2>Open Questions</h2>"):
        assert section in page
    words = text_of(page)
    assert result["ready"] and "Draft" not in words and DAY in words
    assert f"Readiness {result['score']['pct']}%" in words
    for name in LANES:
        part = result["sections"][name]
        assert f"{round(100 * part['passed'] / part['total'])}%" in text_of(lane(page, name))
    for item in result["items"]:
        card = card_of(page, item)
        shown = next(entry for entry in values[item["horizon"]][0]["item"] if entry["id"] == item["id"])
        assert f'<span class="card-anchor" id="{shown["anchor"]}"></span>' in card and f'<span class="card-fig">{shown["figure"]}' in card
        assert chips(card) == [entry["chip"] for entry in shown["chip"]]
        assert ("✓" in card.split("</summary>", 1)[0]) == (item["passed"] == item["total"])
    assert "next question" not in words


def test_a_question_links_only_to_an_item_on_the_page(tmp_path, ready):
    item = ready["items"][0]
    ready["open_questions"] = [{"question": "Which?", "owner": "Ana", "due": "2027-01-01", "blocks": [item["id"], "roadmap", "Z"]}]
    page, _ = page_of(tmp_path, ready)
    table = page.split('<details class="questions fold"', 1)[1]
    assert f'<a href="#item-{item["id"]}">{item["id"]}</a>, Roadmap, Z' in table
    assert f'<span class="card-anchor" id="item-{item["id"]}"></span>' in page
    assert re.findall(r'href="#([^"]+)"', table) == [f"item-{item['id']}"]


def test_a_failing_item_shows_its_gap_chip_and_the_draft_mark(tmp_path, ready):
    broken = copy.deepcopy(ready)
    broken["items"][0]["problem"] = ""
    page, result = page_of(tmp_path, broken)
    assert not result["ready"] and "Draft: subject to change" in text_of(page)
    first = cards(lane(page, broken["items"][0]["horizon"]))[0]
    assert '<span class="chip gap">none recorded</span>' in first.split("<dt>Problem</dt>", 1)[1].split("</dd>", 1)[0]
    assert "Problem" not in chips(first)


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
    """The one filled link is an in-page anchor the script makes, never save-file text."""
    links = re.findall(r"""(?:href|src)\s*=\s*["']?[^"'>]*\{\{[^}]*\}\}[^"'>]*""", TEMPLATE)
    assert links and set(links) == {'href="#{{anchor}}'}


def test_a_bad_date_is_refused(tmp_path, ready):
    path = tmp_path / "roadmap.save.json"
    path.write_text(json.dumps(ready), encoding="utf-8")
    status, out, err = run(sys.executable, ROADMAP_SCRIPT, "render", path, "--html", "--date", "2027-13-01")
    assert status == 2 and not out and "--date" in err
