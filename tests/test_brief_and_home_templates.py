"""The task-brief and home page templates: slots name save-file fields, chips are the gates, links reach real pages,
and every template shares the roadmap template's tokens, so a style-guide change re-syncs as one block."""

import re

import task_brief_check as tb
from conftest import ROADMAP, ROOT, TASK_BRIEF

ASSETS = TASK_BRIEF / "assets"
BRIEF = (ASSETS / "brief-template.html").read_text(encoding="utf-8")
HOME = (ASSETS / "home-template.html").read_text(encoding="utf-8")
ROADMAP_PAGE = (ROADMAP / "assets" / "roadmap-template.html").read_text(encoding="utf-8")
BRIEF_FILE = (TASK_BRIEF / "references" / "brief-file.md").read_text(encoding="utf-8")
LEARN = {path.stem: path.read_text(encoding="utf-8") for path in (ROOT / "docs" / "learn").glob("*.md")}
WIKI = "https://github.com/Altonymous/debatable-results/wiki/"
CHECK_OUTPUT = {"score", "passed", "total", "brief", "failed", "ready"}


def shown(page):
    return re.sub(r"<!--.*?-->|<style>.*?</style>", "", page, flags=re.DOTALL)


def tokens(page):
    return re.search(r':root, \[data-theme="light"\] \{.*?\n  \[data-theme="dark"\] \{.*?\n  \}', page, flags=re.DOTALL).group(0)


def chip_table():
    section = BRIEF_FILE.split("## The page", 1)[1].split("\n## ", 1)[0]
    return [tuple(cell.strip() for cell in line.strip("|").split("|")) for line in section.splitlines() if re.match(r"\| .+ \| G\d\d \|$", line)]


def test_every_field_a_brief_slot_names_is_a_save_file_field():
    named = {name for slot in re.findall(r"\[([^\]]*`[^\]]*)\]", BRIEF) for name in re.findall(r"`([^`]+)`", slot)}
    named.discard("check --json")
    missing = sorted(part for name in named for part in re.split(r"\.|\[\]", name) if part and part not in CHECK_OUTPUT and f"`{part}`" not in BRIEF_FILE)
    assert named and not missing, f"slots name fields references/brief-file.md does not have: {missing}"


def test_the_brief_page_shows_one_chip_per_gate_in_the_table_order():
    chips = re.findall(r'<span class="chip gap">([^<]+)</span>', BRIEF.split('<div class="chips">', 1)[1].split("</div>", 1)[0])
    assert chips == [chip for chip, _gate in chip_table()]
    assert [gate for _chip, gate in chip_table()] == [gate[0] for gate in tb.BRIEF_GATES]


def test_no_page_names_a_gate_or_requirement():
    for page in (BRIEF, HOME):
        assert not re.search(r"\bG\d\d\b|\bR\d\d?\b", shown(page))


def test_every_learning_link_names_a_wiki_page_and_section_that_exist():
    links = re.findall(re.escape(WIKI) + r"([A-Za-z-]+)(#[a-z-]+)?", HOME)
    assert {"Roadmap-Coach", "Task-Brief-Coach", "Shu-Ha-Ri"} <= {page for page, _anchor in links}
    for page, _anchor in links:
        assert page in LEARN, page
    for coach in ("Roadmap-Coach", "Task-Brief-Coach"):
        assert "\n## The six ideas\n" in LEARN[coach]
    assert '#the-six-ideas"' in HOME


def test_every_template_uses_the_roadmap_templates_tokens():
    for page in (BRIEF, HOME):
        assert tokens(page) == tokens(ROADMAP_PAGE)
        assert not re.search(r"#[0-9A-Fa-f]{3,8}\b", page.replace(tokens(page), "")), "a raw colour outside the token block"
