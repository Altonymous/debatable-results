"""Project rules that hold across the repository rather than inside one script."""

import re
import subprocess

from conftest import ROOT


def tracked():
    # Untracked files too, so a local run sees what continuous integration will once they are committed.
    return subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()


def test_development_needs_only_pytest_and_ruff():
    lines = (ROOT / "requirements-dev.txt").read_text(encoding="utf-8").split()
    assert sorted(re.split(r"[=<>~!]", line)[0].lower() for line in lines) == ["pytest", "ruff"]


# "Debatable" alone is another product (debatable.com), so the name is always written in full.
SHORTENED = re.compile(r"debatable(?![\s-]+results|,\s+results|\.com)", re.IGNORECASE)
# This file must spell the shortened name to test for it.
EXEMPT = ("tests/test_project_rules.py",)


def test_the_name_is_never_shortened():
    hits = []
    for name in tracked():
        path = ROOT / name
        if path.suffix in {".md", ".json", ".yml", ".py", ""} and path.is_file() and not name.startswith(EXEMPT):
            text = path.read_text(encoding="utf-8", errors="ignore")
            hits += [f"{name}:{text.count(chr(10), 0, match.start()) + 1}" for match in SHORTENED.finditer(text)]
    assert not hits, f"write 'Debatable Results' in full: {hits}"


def test_the_name_stays_out_of_file_names_so_renaming_is_cheap():
    named = [name for name in tracked() if "debatable" in name.lower() and not name.startswith(EXEMPT)]
    assert not named, f"keep the name out of file names: {named}"


def test_the_shortened_name_is_told_apart_from_the_full_one():
    caught = ["Debatable is great", "try debatable today"]
    allowed = ["Debatable Results", "debatable-results", "Debatable, Results.", "Debatable\nResults", "debatable.com"]
    assert all(SHORTENED.search(text) for text in caught)
    assert not any(SHORTENED.search(text) for text in allowed)


# Agent instructions are read by a model that already follows plain prose. Capitals and rituals add no information,
# and they crowd out the reason a rule exists (Anthropic, "Unhobbling agent harnesses").
SHOUTED = re.compile(r"\b(?:IMPORTANT|CRITICAL|MUST|NEVER|ALWAYS|REQUIRED|MANDATORY)\b")
RITUAL = re.compile(r"\b(?:double|triple)[ -]check", re.IGNORECASE)


def boosters(text):
    return [*SHOUTED.finditer(text), *RITUAL.finditer(text)]


def test_agent_instructions_carry_no_boosters():
    hits = []
    for name in tracked():
        if name.rsplit("/", 1)[-1] in {"SKILL.md", "CLAUDE.md"}:
            text = (ROOT / name).read_text(encoding="utf-8")
            hits += [f"{name}:{text.count(chr(10), 0, match.start()) + 1} {match.group(0)!r}" for match in boosters(text)]
    assert not hits, f"say why the rule exists instead of raising its volume: {hits}"


def test_boosters_are_told_apart_from_plain_words():
    caught = ["IMPORTANT: read this", "You MUST ask", "NEVER guess", "Double-check the file", "triple check it"]
    allowed = ["It is important to ask", "you must ask", "never guess", "Run the check", "JSON and PR", "check twice"]
    assert all(boosters(text) for text in caught)
    assert not any(boosters(text) for text in allowed)
