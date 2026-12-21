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


def chips(page):
    return re.findall(r'<span class="chip (ok|gap)">([^<]+)</span>', page)


def test_a_ready_brief_prints_every_section_its_figures_and_no_draft_mark(tmp_path, ready_brief):
    path = save(tmp_path / "brief.save.json", ready_brief)
    page, result = brief_page(path), check_json(TASK_BRIEF_SCRIPT, path)
    assert result["ready"] and not LEFT_OVER.search(page)
    for section in ("Scope", "Start here", "Checks", "Done when", "Open questions"):
        assert f"<h2>{section}</h2>" in page
    words = text_of(page)
    assert f"Readiness {round(100 * result['score']['passed'] / result['score']['total'])}%" in words and "Draft" not in words
    assert chips(page) == [("ok", chip) for chip in tb.CHIPS.values()]
    for value in (ready_brief["outcome"], ready_brief["owner"], *ready_brief["scope"]["in"], DAY):
        assert value in words
    for check in ready_brief["checks"]:
        assert f"<td>{check['id']}</td>" in page
    assert "<script" not in page.lower()


def test_an_empty_brief_prints_a_draft_with_its_gaps_and_dashes(tmp_path):
    template = json.loads(run(sys.executable, TASK_BRIEF_SCRIPT, "template")[1])
    path = save(tmp_path / "brief.save.json", template)
    page, result = brief_page(path), check_json(TASK_BRIEF_SCRIPT, path)
    failed = {entry["gate"] for entry in result["brief"]["failed"]}
    assert not result["ready"] and not LEFT_OVER.search(page)
    assert "Draft: not ready to hand over" in text_of(page)
    assert f"Readiness {round(100 * result['score']['passed'] / result['score']['total'])}%" in text_of(page)
    assert chips(page) == [("gap" if gate in failed else "ok", chip) for gate, chip in tb.CHIPS.items()]
    assert "None open." in page and "—" in page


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


def readiness(page, title):
    card = page.split(title, 1)[1].split("</table>", 1)[0]
    return re.findall(r'<th scope="row">([^<]+)</th><td class="fig">([^<]+)', card)


def test_the_home_page_prints_every_section_from_the_index_and_save_files(home):
    page, words = home_page(home), None
    words = text_of(page)
    assert not LEFT_OVER.search(page) and "<script" not in page.lower()
    for section in ("Your documents", "Where you stopped", "What you understand"):
        assert f"<h2>{section}</h2>" in page
    assert "Asked who accepts the work." in words and "Documents 2" in words
    assert '<a href="https://claude.ai/artifact/x">Open the page</a>' in page
    stages = re.findall(r"<tr><td>([^<]+)</td><td>(Not met yet|Not yet|Shu|Ha|Ri)</td>", page)
    assert len(stages) == len(rc.IDEAS) + len(tb.IDEAS)
    assert ("Outcome, not activity", "Shu") in stages and ("Checkable done", "Ha") in stages
    assert page.index("Sign in from a one-time email link") < page.index("Sign-in and activation")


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
    roadmap_card = page.split("Sign-in and activation", 1)[1].split("</dl>", 1)[0]
    assert "Open the page" not in roadmap_card


def understanding(page):
    return re.findall(r'<section class="coach" aria-label="([^"]+)">.*?<span class="fig">([^<]+)</span>', page, flags=re.DOTALL)


def test_each_coach_shows_its_understanding_worked_out_fresh_from_the_stages(home):
    # The brief's stages are Shu (1 point) and Ha (2) out of 3 points for each of its 6 ideas: 3 of 18 is 17%.
    # The roadmap's save file has no progress yet, so its figure is a dash, whatever any recorded score says.
    assert understanding(home_page(home)) == [("Roadmap coach", "—"), ("Task-brief coach", "17%")]


def test_a_recorded_score_does_not_change_the_understanding_figure(home):
    path = home.parent / "brief.save.json"
    brief = json.loads(path.read_text(encoding="utf-8"))
    brief["progress"]["scores"] = [{"date": "2026-12-01", "readiness_pct": 10, "map_pct": 99, "with_coach": True}]
    save(path, brief)
    assert ("Task-brief coach", "17%") in understanding(home_page(home))
