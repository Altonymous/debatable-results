"""The behaviour-case check fires on each fault it exists for, and on nothing else, without running a model."""

import os
import re
import shutil
import sys
from functools import partial

import pytest
from conftest import ROOT, added_by, passing_on_the_real_tree, run

CHECK = ROOT / "scripts" / "behaviour-cases"


@pytest.fixture
def cases_copy(tmp_path):
    for part in ("harness/behaviour", "plugin", "docs/requirements"):
        shutil.copytree(ROOT / part, tmp_path / part, ignore=shutil.ignore_patterns("__pycache__"))
    return tmp_path


def rules_named(stderr):
    return sorted(set(re.findall(r"^behaviour-cases: (B\d\d) ", stderr, re.MULTILINE)))


def rewrite(path, old, new):
    content = path.read_text(encoding="utf-8")
    assert old in content, f"{old!r} not found in {path.name}"
    path.write_text(content.replace(old, new, 1), encoding="utf-8")


def case(copy, name):
    return copy / "harness" / "behaviour" / name


def prompt(copy, name="presses-on-a-vague-goal"):
    return case(copy, name) / "prompt.md"


def empty_the_prompt(copy):
    text = prompt(copy).read_text(encoding="utf-8")
    prompt(copy).write_text(text[: text.index("---", 3) + 3] + "\n", encoding="utf-8")


def uncite_r26_everywhere(copy):
    for path in sorted((copy / "harness" / "behaviour").glob("*/prompt.md")):
        if ", R26]" in path.read_text(encoding="utf-8"):
            rewrite(path, ", R26]", "]")


FAULTS = {
    "B01": empty_the_prompt,
    "B02": lambda copy: rewrite(prompt(copy), "max_turns: 20\n", "max_turn: 20\n"),
    "B03": lambda copy: rewrite(prompt(copy), "max_turns: 20\n", "max_turns: 20\nruns: 1\n"),
    "B04": lambda copy: rewrite(prompt(copy), "tags: [roadmap,", "tags: [map,"),
    "B05": lambda copy: rewrite(prompt(copy), "R17]", "R17, R999]"),
    "B06": lambda copy: os.chmod(case(copy, "renders-a-ready-roadmap") / "place-files.sh", 0o644),
    "B07": lambda copy: rewrite(case(copy, "presses-on-a-vague-goal") / "graders" / "01-asks-one-question.md", "type: llm", "type: vibes"),
    "B08": uncite_r26_everywhere,
    "B09": lambda copy: (copy / "plugin" / "skills" / "other").mkdir(),
    "B10": lambda copy: rewrite(case(copy, "presses-on-a-vague-goal") / "graders" / "01-asks-one-question.md", "focus: trace", "focus: outcome"),
}


def test_the_real_cases_are_well_formed_and_cover_every_behaviour_rule():
    assert "every confirmed behaviour rule has a case" in passing_on_the_real_tree(sys.executable, CHECK)


@pytest.mark.parametrize("rule", sorted(FAULTS))
def test_each_behaviour_case_rule_fires_alone_on_its_own_fault(rule, cases_copy):
    status, _out, err = added_by(partial(FAULTS[rule], cases_copy), sys.executable, CHECK, cases_copy)
    assert status == 1 and rules_named(err) == [rule]


def test_every_behaviour_case_rule_in_the_script_has_a_fault_that_proves_it():
    listed = re.findall(r"^  (B\d\d)  ", CHECK.read_text(encoding="utf-8"), re.MULTILINE)
    assert listed == sorted(FAULTS)


def test_a_tag_that_is_no_skill_folder_is_not_taken_for_a_coach(cases_copy):
    fault = partial(rewrite, prompt(cases_copy), "tags: [roadmap,", "tags: [smoke, roadmap,")
    _status, _out, err = added_by(fault, sys.executable, CHECK, cases_copy)
    assert err == ""


def test_a_case_tagged_with_two_coaches_names_both(cases_copy):
    (cases_copy / "plugin" / "skills" / "other").mkdir()
    rewrite(prompt(cases_copy), "tags: [roadmap,", "tags: [other, roadmap,")
    _status, _out, err = run(sys.executable, CHECK, cases_copy)
    assert "B04 presses-on-a-vague-goal" in err and "['other', 'roadmap']" in err


def test_a_coach_whose_rules_are_not_confirmed_needs_no_case_while_pending(cases_copy):
    pending = cases_copy / "behaviour-cases"
    shutil.copy(CHECK, pending)
    rewrite(pending, "BEHAVIOUR_RULES = {\n", 'BEHAVIOUR_RULES = {\n    "other": PENDING,\n')
    _status, out, err = added_by((cases_copy / "plugin" / "skills" / "other").mkdir, sys.executable, pending, cases_copy)
    assert err == "" and "other is PENDING" in out


def requirement_file(copy, number):
    """The requirements file that holds a rule, wherever the folder's layout puts it."""
    for path in sorted((copy / "docs" / "requirements").glob("*.md")):
        if f"## {number}\n" in path.read_text(encoding="utf-8"):
            return path
    raise AssertionError(f"{number} is in no requirements file")


def test_a_proposed_requirement_cannot_stand_in_for_a_confirmed_one(cases_copy):
    holder = requirement_file(cases_copy, "R26")
    text = holder.read_text(encoding="utf-8")
    start = text.index("## R26\n")
    proposed = text[:start] + text[start:].replace("- Status: confirmed", "- Status: proposed", 1)
    status, _out, err = added_by(partial(holder.write_text, proposed, encoding="utf-8"), sys.executable, CHECK, cases_copy)
    assert status == 1 and rules_named(err) == ["B05"]


def test_a_requirement_counts_in_any_file_of_the_requirements_folder(cases_copy):
    holder = requirement_file(cases_copy, "R26")
    text = holder.read_text(encoding="utf-8")
    start = text.index("## R26\n")
    end = text.find("\n## ", start + 1)
    end = len(text) if end == -1 else end + 1
    moved = cases_copy / "docs" / "requirements" / "moved-for-test.md"

    def move():
        holder.write_text(text[:start] + text[end:], encoding="utf-8")
        moved.write_text("# Moved requirements\n\n" + text[start:end], encoding="utf-8")

    _status, _out, err = added_by(move, sys.executable, CHECK, cases_copy)
    assert requirement_file(cases_copy, "R26") == moved and err == ""
