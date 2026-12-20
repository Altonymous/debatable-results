"""The task-brief readiness script: what it prints, what its exit status means, and that its gates page agrees.

Exact verdicts for whole briefs are in harness/cases/task-brief; these tests cover the parts underneath.
"""

import json
import re
import sys

import pytest
import task_brief_check as tb
from conftest import REQUIREMENTS, TASK_BRIEF, TASK_BRIEF_SCRIPT, run

PAGE = (TASK_BRIEF / "references" / "readiness-gates.md").read_text(encoding="utf-8")
OWN_RULES = (TASK_BRIEF.parents[2] / "docs" / "requirements" / "task-brief.md").read_text(encoding="utf-8")


def table(section):
    body = PAGE.split(f"## {section}\n", 1)[1].split("\n## ", 1)[0]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in body.split("\n") if re.match(r"\| (G\d\d|[A-Z][a-z])", line)]


def test_the_gate_table_is_well_formed():
    ids = [gate[0] for gate in tb.BRIEF_GATES]
    assert len(ids) == len(set(ids)) and ids == sorted(ids)
    for _gate, requirement, what, check in tb.BRIEF_GATES:
        assert re.fullmatch(r"R\d+", requirement) and what and callable(check)


def test_every_gate_is_on_the_page_with_its_requirement_and_no_other():
    on_page = {row[0]: re.findall(r"\(R(\d+)\)", row[1]) for row in table("Gates") if re.fullmatch(r"G\d\d", row[0])}
    assert on_page == {gate: [requirement[1:]] for gate, requirement, _what, _check in tb.BRIEF_GATES}


def test_the_thresholds_on_the_page_are_the_ones_the_script_uses():
    values = sorted((row[2], int(row[1])) for row in table("Thresholds") if row[1].isdigit())
    assert values == sorted(
        [("G01", tb.MIN_OUTCOME_WORDS), ("G01", tb.MIN_REASON_WORDS), ("G06", tb.MIN_CRITERION_WORDS), ("G07", tb.MAX_DONE_CRITERIA), ("G07", tb.MAX_PLACES_IN_SCOPE)]
    )


def test_the_warning_words_on_the_page_are_the_ones_the_script_uses():
    warnings = PAGE.split("## Warnings\n", 1)[1].split("\n## ", 1)[0]
    listed = {word.lower() for word in re.findall(r'"([^"]+)"', warnings)}
    assert set(tb.ACTIVITY_VERBS) | set(tb.VAGUE_WORDS) | {"and"} == listed


def test_every_requirement_of_the_coach_has_a_gate_unless_it_is_model_behaviour():
    sections = re.findall(r"^## (R\d+)\n(.*?)(?=^## |\Z)", OWN_RULES, re.MULTILINE | re.DOTALL)
    own = {number for number, body in sections if "This is model behaviour" not in body}
    cited = {gate[1] for gate in tb.BRIEF_GATES}
    assert own == cited and cited <= set(re.findall(r"^## (R\d+)$", REQUIREMENTS, re.MULTILINE))


def test_a_ready_brief_reports_ready_and_counts_every_gate(ready_brief):
    result = tb.check(ready_brief)
    assert result["ready"] is True and result["score"] == {"passed": 10, "total": 10} and result["waiting_on"] == []
    assert "READY TO HAND OVER" in tb.report(result) and "NOT READY" not in tb.report(result)


def test_the_report_names_each_failing_gate_with_its_requirement_and_who_it_waits_on(ready_brief):
    ready_brief["open_questions"][0]["blocking"] = True
    report = tb.report(tb.check(ready_brief))
    assert "NOT READY TO HAND OVER: 1 gate(s) fail" in report and "  G09 (R33) Waiting on an answer that blocks the work" in report
    assert "Waiting on\n  Security lead, by 2027-01-22: Should a link sign in a user whose account is locked?" in report


def test_a_draft_is_rendered_but_marked_and_lists_its_gaps(ready_brief):
    page = tb.render(ready_brief)
    assert page.startswith("# Sign in from a one-time email link") and "Draft" not in page
    for heading in ("## Outcome", "## Why", "## Scope", "## Start here", "## Checks", "## Done when", "## Open questions"):
        assert heading in page
    assert "- **C1** (command): `make test`, expect exits 0" in page
    ready_brief["owner"] = ""
    draft = tb.render(ready_brief)
    assert "**Draft, not ready to hand over.**" in draft and "## Gaps to close before handing over" in draft
    assert "- No named owner to answer the agent's questions and accept the work" in draft


def test_an_empty_brief_renders_every_section_as_not_set():
    page = tb.render(tb.TEMPLATE)
    assert page.count("- not set") == 6 and "Not set." in page and "## Open questions" not in page


@pytest.mark.parametrize("bad", [[], "text", {"checks": "make test"}, {"done": {}}, {"scope": "app/"}, {"scope": {"in": "app/"}}])
def test_a_file_that_is_not_shaped_like_a_brief_gets_no_verdict(bad):
    with pytest.raises(tb.NotABrief):
        tb.check(bad)


def test_the_exit_status_is_the_verdict(ready_brief, tmp_path):
    path = tmp_path / "brief.json"
    path.write_text(json.dumps(ready_brief), encoding="utf-8")
    status, out, _err = run(sys.executable, TASK_BRIEF_SCRIPT, "check", path)
    assert status == 0 and "READY TO HAND OVER" in out
    ready_brief["scope"]["out"] = []
    path.write_text(json.dumps(ready_brief), encoding="utf-8")
    status, out, _err = run(sys.executable, TASK_BRIEF_SCRIPT, "check", path, "--json")
    assert status == 1 and [f["gate"] for f in json.loads(out)["brief"]["failed"]] == ["G02"]
    path.write_text("{not json", encoding="utf-8")
    status, out, err = run(sys.executable, TASK_BRIEF_SCRIPT, "check", path)
    assert status == 2 and out == "" and "is not valid JSON" in err
    status, _out, err = run(sys.executable, TASK_BRIEF_SCRIPT, "check", tmp_path / "absent.json")
    assert status == 2 and "cannot read" in err
    status, _out, _err = run(sys.executable, TASK_BRIEF_SCRIPT, "render", path)
    assert status == 2


def test_the_template_is_a_brief_that_fails_its_gates(tmp_path):
    status, out, _err = run(sys.executable, TASK_BRIEF_SCRIPT, "template")
    assert status == 0 and json.loads(out) == tb.TEMPLATE
    path = tmp_path / "brief.json"
    path.write_text(out, encoding="utf-8")
    status, out, _err = run(sys.executable, TASK_BRIEF_SCRIPT, "check", path, "--json")
    assert status == 1 and [f["gate"] for f in json.loads(out)["brief"]["failed"]] == ["G01", "G02", "G03", "G04", "G05", "G06", "G10"]


def test_an_activity_verb_is_a_whole_word_at_the_start():
    assert tb.starts_with_activity("Refactor the session store") == "refactor"
    assert tb.starts_with_activity("Look into the failures") == "look into"
    assert tb.starts_with_activity("Trying a link signs the user in") is None
    assert tb.starts_with_activity("A user can refactor nothing") is None


def test_the_shipped_example_is_the_one_the_harness_starts_from():
    status, _out, _err = run(sys.executable, TASK_BRIEF_SCRIPT, "check", TASK_BRIEF / "assets" / "example-brief.json")
    assert status == 0
