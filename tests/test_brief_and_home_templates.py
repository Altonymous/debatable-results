"""The task-brief and home page templates: chips are the gates, links reach real pages, and every template shares the
roadmap template's tokens, so a style-guide change re-syncs as one block."""

import re

import task_brief_check as tb
from conftest import ROADMAP, ROOT, TASK_BRIEF, load_home_index

ASSETS = TASK_BRIEF / "assets"
BRIEF = (ASSETS / "brief-template.html").read_text(encoding="utf-8")
HOME = (ASSETS / "home-template.html").read_text(encoding="utf-8")
ROADMAP_PAGE = (ROADMAP / "assets" / "roadmap-template.html").read_text(encoding="utf-8")
BRIEF_FILE = (TASK_BRIEF / "references" / "brief-file.md").read_text(encoding="utf-8")
LEARN = {path.stem: path.read_text(encoding="utf-8") for path in (ROOT / "docs" / "learn").glob("*.md")}
WIKI = "https://github.com/Altonymous/debatable-results/wiki/"


def shown(page):
    return re.sub(r"<!--.*?-->|<style>.*?</style>", "", page, flags=re.DOTALL)


def tokens(page):
    return re.search(r':root, \[data-theme="light"\] \{.*?\n  \[data-theme="dark"\] \{.*?\n  \}', page, flags=re.DOTALL).group(0)


def chip_table():
    section = BRIEF_FILE.split("## The page", 1)[1].split("\n## ", 1)[0]
    return [tuple(cell.strip() for cell in line.strip("|").split("|")) for line in section.splitlines() if re.match(r"\| .+ \| G\d\d \|$", line)]


def test_the_brief_pages_chips_are_the_gates_in_the_table_order():
    assert [gate for _chip, gate in chip_table()] == [gate[0] for gate in tb.BRIEF_GATES] == list(tb.CHIPS)
    assert [chip for chip, _gate in chip_table()] == list(tb.CHIPS.values())


def test_no_template_names_a_gate_or_requirement():
    for page in (BRIEF, HOME):
        assert not re.search(r"\bG\d\d\b|\bR\d\d?\b", shown(page))


def test_every_learning_link_names_a_wiki_page_and_section_that_exist():
    pages = {page for _kind, _name, page in load_home_index().COACH_PAGES.values()}
    links = set(re.findall(re.escape(WIKI) + r"([A-Za-z-]+)", HOME)) | pages
    assert {"Roadmap-Coach", "Task-Brief-Coach", "Shu-Ha-Ri"} <= links <= set(LEARN)
    anchors = set(re.findall(r'href="\{\{page\}\}#([a-z-]+)"', HOME))
    assert anchors == {"the-ideas"}
    for page in pages:
        assert "\n## The ideas\n" in LEARN[page]


def test_every_template_uses_the_roadmap_templates_tokens():
    for page in (BRIEF, HOME):
        assert tokens(page) == tokens(ROADMAP_PAGE)
        assert not re.search(r"#[0-9A-Fa-f]{3,8}\b", page.replace(tokens(page), "")), "a raw colour outside the token block"
