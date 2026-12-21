"""The HTML pages the scripts print: the task brief's (render --html) and the home page (home_index.py render).

Each page is filled from example save files and must show every section, no template part left, and every figure
equal to the script's own check --json."""

import json
import re
import sys

import pytest
import roadmap_check as rc
import task_brief_check as tb
from conftest import HOME_INDEX_SCRIPT, ROADMAP, ROADMAP_SCRIPT, TASK_BRIEF_SCRIPT, run

DAY = "2026-12-20"
LEFT_OVER = re.compile(r"\{\{|\}\}|REPEAT|<!-- END|\[[^\]]*`")


def shown(page):
    return re.sub(r"<!--.*?-->|<style>.*?</style>", "", page, flags=re.DOTALL)


def text_of(page):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", shown(page)))


def save(path, document):
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def check_json(script, path):
    return json.loads(run(sys.executable, script, "check", path, "--json")[1])


def brief_page(path):
    status, out, err = run(sys.executable, TASK_BRIEF_SCRIPT, "render", path, "--html", "--date", DAY)
    assert status == 0, err
    return out


NONE_RECORDED = '<span class="chip gap">none recorded</span>'


def named_parts(page):
    """The parts the page names as missing: every gap chip that is not a "none recorded" in a value's place."""
    return [chip for chip in re.findall(r'<span class="chip gap">([^<]+)</span>', page) if chip != "none recorded"]


def test_a_ready_brief_prints_every_section_its_figures_and_no_draft_mark(tmp_path, ready_brief):
    path = save(tmp_path / "brief.save.json", ready_brief)
    page, result = brief_page(path), check_json(TASK_BRIEF_SCRIPT, path)
    assert result["ready"] and not LEFT_OVER.search(page)
    assert '<summary class="title"><span>Scope</span></summary>' in page
    for section in ("Start Here", "Checks", "Done When", "Open Questions"):
        assert f"<summary><h2>{section}</h2></summary>" in page
    words = text_of(page)
    assert f"Readiness {round(100 * result['score']['passed'] / result['score']['total'])}%" in words and "Draft" not in words
    # A ready part shows nothing: no chip of any kind, and no footer line.
    assert 'class="chip ' not in page and "<footer" not in page
    for value in (ready_brief["outcome"], ready_brief["owner"], *ready_brief["scope"]["in"], DAY):
        assert value in words
    for check in ready_brief["checks"]:
        assert f"<td>{check['id']}</td>" in page
    assert "<script" not in page.lower()


def test_an_empty_brief_prints_a_draft_with_none_recorded_in_each_empty_place(tmp_path):
    template = json.loads(run(sys.executable, TASK_BRIEF_SCRIPT, "template")[1])
    path = save(tmp_path / "brief.save.json", template)
    page, result = brief_page(path), check_json(TASK_BRIEF_SCRIPT, path)
    assert not result["ready"] and not LEFT_OVER.search(page)
    assert "Draft: not ready to hand over" in text_of(page)
    assert f"Readiness {round(100 * result['score']['passed'] / result['score']['total'])}%" in text_of(page)
    # Accepted By, Serves, Outcome, Why, three scope lists, and the empty Start Here, Checks and Done When rows.
    assert page.count(NONE_RECORDED) == 10
    # Only the part with no value of its own is named; every other missing part already reads "none recorded".
    assert named_parts(page) == [tb.CHIPS["G05"]]
    assert "None open." in page


def test_a_missing_part_is_named_only_when_no_empty_value_shows_it(tmp_path, ready_brief):
    ready_brief["outcome"] = "Faster"
    ready_brief["done"][0]["checked_by"] = ["C9"]
    ready_brief["open_questions"][0]["due"] = "soon"
    ready_brief["checks"][2]["by"] = ""
    path = save(tmp_path / "brief.save.json", ready_brief)
    page, result = brief_page(path), check_json(TASK_BRIEF_SCRIPT, path)
    assert {entry["gate"] for entry in result["brief"]["failed"]} == {"G01", "G04", "G06", "G08"}
    # The check's empty Who reads "none recorded", so Checks Complete is not named again.
    assert page.count(NONE_RECORDED) == 1
    assert named_parts(page) == [tb.CHIPS["G01"], tb.CHIPS["G06"], tb.CHIPS["G08"]]


def test_a_blocking_question_shows_as_yes_and_is_not_named_as_a_part(tmp_path, ready_brief):
    ready_brief["open_questions"][0] |= {"blocking": True, "assumption": ""}
    path = save(tmp_path / "brief.save.json", ready_brief)
    page, result = brief_page(path), check_json(TASK_BRIEF_SCRIPT, path)
    assert [entry["gate"] for entry in result["brief"]["failed"]] == ["G09"]
    assert "<td>Yes</td><td>\u2014</td>" in page and 'class="chip ' not in page


def test_text_from_the_save_file_is_escaped_and_never_read_as_a_template_part(tmp_path, ready_brief):
    ready_brief["title"] = "<script>alert(1)</script> {{owner}}"
    ready_brief["outcome"] = "Ships <!-- REPEAT chip --> nothing"
    page = brief_page(save(tmp_path / "brief.save.json", ready_brief))
    assert "<script>" not in page and "&lt;script&gt;" in page
    assert "{{owner}}" in page and "&lt;!-- REPEAT chip --&gt;" in page


def test_a_bad_date_or_file_prints_no_page(tmp_path, ready_brief):
    path = save(tmp_path / "brief.save.json", ready_brief)
    assert run(sys.executable, TASK_BRIEF_SCRIPT, "render", path, "--html", "--date", "20 December")[0] == 2
    assert run(sys.executable, TASK_BRIEF_SCRIPT, "render", tmp_path / "missing.json", "--html")[0] == 2


def test_markdown_render_is_unchanged_without_html(tmp_path, ready_brief):
    path = save(tmp_path / "brief.save.json", ready_brief)
    status, out, _ = run(sys.executable, TASK_BRIEF_SCRIPT, "render", path)
    assert status == 0 and out.startswith(f"# {ready_brief['title']}")


@pytest.fixture
def home(tmp_path, ready_brief):
    """A folder with two save files and the index listing them."""
    roadmap = json.loads((ROADMAP / "assets" / "example-roadmap.json").read_text(encoding="utf-8"))
    progress = json.loads(run(sys.executable, TASK_BRIEF_SCRIPT, "template")[1])["progress"]
    progress["ideas"] |= {"outcome": "Shu", "done": "Ha"}
    progress["stopped_at"] = "Asked who accepts the work."
    save(tmp_path / "brief.save.json", ready_brief | {"progress": progress, "page": {"link": "https://claude.ai/artifact/x", "id": "x"}})
    save(tmp_path / "roadmap.save.json", roadmap)
    index = {
        "index_version": 2,
        "home_artifact_id": "",
        "documents": [
            {"coach": "roadmap", "title": roadmap["title"], "save_file": "roadmap.save.json", "updated": "2026-12-19"},
            {"coach": "task-brief", "title": ready_brief["title"], "save_file": "brief.save.json", "updated": DAY},
        ],
    }
    return save(tmp_path / "home.index.json", index)


def home_page(index):
    status, out, err = run(sys.executable, HOME_INDEX_SCRIPT, "render", index, "--date", DAY)
    assert status == 0, err
    return out


def card_of(page, title):
    """The document's own card: from its title line to the end of that card."""
    return page.split(f'<summary class="title"><span>{title}</span>', 1)[1].split("</details>", 1)[0]


def readiness(page, title):
    """The card's figures in the order a person reads them down the card's fields, Readiness last as the script gives it."""
    card = card_of(page, title)
    rows = re.findall(r'<dt>([^<]+)</dt><dd>([^<]+)(?:<span class="done"[^>]*>✓</span>)?<div class="bar">', card)
    return [*rows, *re.findall(r'<span class="fig-label">(Readiness)</span>([^<]+)', card)]


def lane(page, heading):
    """One lane of the page, a coach's or a kind of document's, from its heading to the next lane or section."""
    return re.split(r'<details class="(?:col|fold)" open>', page.split(f"<h3><span>{heading}</span></h3>", 1)[1], maxsplit=1)[0]


def test_the_home_page_prints_every_section_from_the_index_and_save_files(home):
    page, words = home_page(home), None
    words = text_of(page)
    assert not LEFT_OVER.search(page) and "<script" not in page.lower()
    assert re.findall(r"<summary><h2>([^<]+)</h2></summary>", page) == ["What You Understand", "Your Documents"]
    assert "Documents 2" in words
    assert '<a href="https://claude.ai/artifact/x">Open the page</a>' in page
    stages = re.findall(r'<tr><td>([^<]+)</td><td><span class="stage" data-stage="(Not met yet|Not yet|Shu|Ha|Ri)" title="\2">.*?<span class="vh">\2</span>', page)
    assert len(stages) == len(rc.IDEAS) + len(tb.IDEAS)
    assert ("Outcome, not activity", "Shu") in stages and ("Checkable done", "Ha") in stages


def test_documents_sit_under_their_kind_and_each_coach_shows_where_its_own_stopped(home):
    page = home_page(home)
    roadmap_title = json.loads((home.parent / "roadmap.save.json").read_text(encoding="utf-8"))["title"]
    brief_title = json.loads((home.parent / "brief.save.json").read_text(encoding="utf-8"))["title"]
    kinds = page.split("<h2>Your Documents</h2>", 1)[1]
    assert re.findall(r"<h3><span>([^<]+)</span></h3>", kinds) == ["Roadmaps", "Task Briefs"]
    assert roadmap_title in lane(kinds, "Roadmaps") and brief_title not in lane(kinds, "Roadmaps")
    assert brief_title in lane(kinds, "Task Briefs") and roadmap_title not in lane(kinds, "Task Briefs")
    stops = {}
    for coach in ("Roadmap Coach", "Task-Brief Coach"):
        table = lane(page, coach).split("Where You Stopped", 1)[1].split("</table>", 1)[0]
        stops[coach] = re.findall(r"<tr><td>([^<]+)</td><td>([^<]+)</td></tr>", table)
    assert stops == {"Roadmap Coach": [(roadmap_title, "—")], "Task-Brief Coach": [(brief_title, "Asked who accepts the work.")]}


def test_a_kind_lists_its_documents_newest_first_and_a_kind_with_none_has_no_lane(home, ready_brief):
    index = json.loads(home.read_text(encoding="utf-8"))
    save(home.parent / "older.save.json", ready_brief | {"title": "An older brief"})
    index["documents"] = [document for document in index["documents"] if document["coach"] == "task-brief"]
    index["documents"].insert(0, {"coach": "task-brief", "title": "An older brief", "save_file": "older.save.json", "updated": "2026-12-01"})
    page = home_page(save(home, index))
    assert "<h3><span>Roadmaps</span></h3>" not in page and "<h3><span>Roadmap Coach</span></h3>" not in page
    assert page.index(f"<span>{ready_brief['title']}</span>") < page.index("<span>An older brief</span>")


def test_the_home_pages_figures_are_each_coachs_own(home):
    page = home_page(home)
    folder = home.parent
    brief = check_json(TASK_BRIEF_SCRIPT, folder / "brief.save.json")
    roadmap = check_json(ROADMAP_SCRIPT, folder / "roadmap.save.json")
    brief_title = json.loads((folder / "brief.save.json").read_text(encoding="utf-8"))["title"]
    roadmap_title = json.loads((folder / "roadmap.save.json").read_text(encoding="utf-8"))["title"]
    assert readiness(page, brief_title) == [("Readiness", f"{round(100 * brief['score']['passed'] / brief['score']['total'])}%")]
    expected = [(name.title(), f"{round(100 * part['passed'] / part['total'])}%") for name, part in roadmap["sections"].items()]
    assert readiness(page, roadmap_title) == [*expected, ("Readiness", f"{roadmap['score']['pct']}%")]


def test_a_roadmap_with_nothing_in_a_lane_shows_no_figure(home):
    empty = json.loads(run(sys.executable, ROADMAP_SCRIPT, "template")[1])
    save(home.parent / "roadmap.save.json", empty)
    rows = dict(readiness(home_page(home), json.loads(home.read_text(encoding="utf-8"))["documents"][0]["title"]))
    assert rows["Now"] == rows["Readiness"] == "—"


def test_the_home_page_prints_nothing_when_a_file_is_missing_or_the_index_is_broken(home):
    (home.parent / "roadmap.save.json").unlink()
    assert run(sys.executable, HOME_INDEX_SCRIPT, "render", home, "--date", DAY)[0] == 2
    index = json.loads(home.read_text(encoding="utf-8"))
    save(home, index | {"index_version": 1})
    status, out, _ = run(sys.executable, HOME_INDEX_SCRIPT, "render", home)
    assert status == 1 and out == ""


def test_an_empty_index_prints_an_empty_home_page(tmp_path):
    index = save(tmp_path / "home.index.json", {"index_version": 2, "home_artifact_id": "", "documents": []})
    page = home_page(index)
    assert "No documents yet." in page and not LEFT_OVER.search(page)


@pytest.mark.parametrize("link", ["javascript:alert(1)", "brief.md", "http://example.com", "https://", "https://a b", 7])
def test_a_page_link_that_is_not_an_https_address_stops_the_home_page(home, link):
    path = home.parent / "brief.save.json"
    save(path, json.loads(path.read_text(encoding="utf-8")) | {"page": {"link": link, "id": "x"}})
    status, out, err = run(sys.executable, HOME_INDEX_SCRIPT, "render", home, "--date", DAY)
    assert status == 2 and out == "" and "page.link" in err


def test_a_save_file_with_no_page_yet_shows_no_link(home):
    page = home_page(home)
    roadmap_title = json.loads((home.parent / "roadmap.save.json").read_text(encoding="utf-8"))["title"]
    assert "Open the page" not in card_of(page, roadmap_title) and "<dt>Page</dt><dd>—</dd>" in card_of(page, roadmap_title)


def understanding(page):
    """Each coach's name, its Understanding figure and the width of the bar under it."""
    head = r'<h3><span>([^<]+)</span></h3><span class="lane-fig"><span class="fig-label">Understanding</span>([^<]+)</span></div>'
    return re.findall(head + r'\s*<div class="bar lane-bar"><span style="width:(\d+)%">', page)


def test_each_coach_shows_its_understanding_worked_out_fresh_from_the_stages(home):
    # The brief's stages are Shu (1 point) and Ha (2) out of 3 points for each of its 6 ideas: 3 of 18 is 17%.
    # The roadmap's save file has no progress yet, so its figure is a dash, whatever any recorded score says.
    # A dash has no bar to fill: its width is 0, never the dash, which a browser would read as a full bar.
    assert understanding(home_page(home)) == [("Roadmap Coach", "—", "0"), ("Task-Brief Coach", "17%", "17")]


def test_a_recorded_score_does_not_change_the_understanding_figure(home):
    path = home.parent / "brief.save.json"
    brief = json.loads(path.read_text(encoding="utf-8"))
    brief["progress"]["scores"] = [{"date": "2026-12-01", "readiness_pct": 10, "map_pct": 99, "with_coach": True}]
    save(path, brief)
    assert ("Task-Brief Coach", "17%", "17") in understanding(home_page(home))
