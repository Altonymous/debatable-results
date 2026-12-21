"""The learning pages in docs/learn/ stay consistent with the coaches' references, which are the authority."""

import re

import roadmap_check
import task_brief_check
from conftest import ROADMAP, ROOT, TASK_BRIEF

LEARN = ROOT / "docs" / "learn"
PAGES = {path.stem: path.read_text(encoding="utf-8") for path in sorted(LEARN.glob("*.md"))}
# The owner renamed the first row from Foundations to Direction on 2026-12-20; the pages use the new name while the
# script still says Foundations, and the mapping does nothing once the script is renamed.
ROW_NAMES = {"foundations": "Direction"}


def table(text, heading):
    """The first table after a heading, as rows of cells without the header row."""
    section = re.split(rf"^#+ {re.escape(heading)}\n", text, maxsplit=1, flags=re.MULTILINE)[1]
    lines = [line for line in section.split("\n\n## ", 1)[0].splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in lines[2:]]


def reference_ideas(skill):
    return [row[:2] for row in table((skill / "references" / "learning.md").read_text(encoding="utf-8"), "The principles")]


def test_page_names_are_wiki_addresses_and_there_is_a_home_page():
    assert "Home" in PAGES
    assert all(re.fullmatch(r"[A-Z][A-Za-z]*(?:-[A-Za-z]+)*", name) for name in PAGES), sorted(PAGES)


def test_every_link_between_pages_names_a_page_that_exists():
    links = {target for text in PAGES.values() for target in re.findall(r"\]\(([^)]+)\)", text) if "://" not in target}
    assert links <= set(PAGES), sorted(links - set(PAGES))


def test_no_page_names_a_gate_warning_or_requirement_by_number():
    hits = [f"{name}: {match}" for name, text in PAGES.items() for match in re.findall(r"\b[GWR]\d{2}\b", text)]
    assert not hits, hits


def test_each_coach_page_lists_exactly_the_ideas_its_references_name():
    assert table(PAGES["Roadmap-Coach"], "The principles") == reference_ideas(ROADMAP)
    assert table(PAGES["Task-Brief-Coach"], "The principles") == reference_ideas(TASK_BRIEF)
    assert len(reference_ideas(ROADMAP)) == len(roadmap_check.IDEAS)
    assert len(reference_ideas(TASK_BRIEF)) == len(task_brief_check.IDEAS)


def test_the_stages_are_the_ones_both_scripts_record():
    assert roadmap_check.STAGES == task_brief_check.STAGES
    assert [row[0] for row in table(PAGES["Scoring-And-The-Understanding-Map"], "The understanding map")] == list(roadmap_check.STAGES)
    assert [row[0] for row in table(PAGES["Shu-Ha-Ri"], "A record of what you have shown")] == ["Shu", "Ha", "Ri"]


def test_the_readiness_rows_are_the_scripts_rows_and_the_total():
    rows = [row[0] for row in table(PAGES["How-Readiness-Is-Judged"], "How readiness is judged")]
    assert rows == [ROW_NAMES.get(name, name.capitalize()) for name in roadmap_check.SECTIONS] + ["Readiness"]
