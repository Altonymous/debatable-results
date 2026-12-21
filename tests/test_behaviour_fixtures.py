"""Each behaviour case's save file is as ready as its case says, by the coach's own script.

A case with a save file under files/ declares, in readiness.json beside its prompt, what the script says about that
file: the verdict, the lines it prints that the case's graders rest on, and every missing part. A grader that states a
figure names it under "graders", and a case about the understanding map gives its overall figure and focus under "map",
so a change to a script, a fixture or a grader that moves one without the others fails here, before a billed run does.
"""

import copy
import json
import sys

import pytest
import roadmap_check
import task_brief_check
from conftest import ROADMAP_SCRIPT, ROOT, TASK_BRIEF_SCRIPT, run

CASES = ROOT / "harness" / "behaviour"
SCRIPTS = {"roadmap.save.json": ROADMAP_SCRIPT, "brief.save.json": TASK_BRIEF_SCRIPT}
MODULES = {"roadmap.save.json": roadmap_check, "brief.save.json": task_brief_check}
SAVE_FILES = sorted(path for path in CASES.glob("*/files/*.save.json"))
DECLARED = sorted(path.parent.name for path in CASES.glob("*/readiness.json"))


def declared(case):
    return json.loads((CASES / case / "readiness.json").read_text(encoding="utf-8"))


def checked(script, document, tmp_path):
    """What the script says about a save file: its exit status, the lines it prints, and each missing part."""
    path = tmp_path / "checked.save.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    status, printed, _err = run(sys.executable, script, "check", path)
    _status, as_json, _err = run(sys.executable, script, "check", "--json", path)
    result = json.loads(as_json)
    whole = result.get("roadmap") or result["brief"]
    missing = [failure["message"] for failure in whole["failed"]]
    for item in result.get("items", []):
        missing += [f"{item['id']}: {failure['message']}" for failure in item["failed"]]
    return status, printed.splitlines(), missing


def changed(document, change):
    """A copy of the save file with each dotted path set, as the person's answer in the case's prompt would set it."""
    after = copy.deepcopy(document)
    for dotted, value in change.items():
        *parents, last = [int(key) if key.isdigit() else key for key in dotted.split(".")]
        target = after
        for key in parents:
            target = target[key]
        target[last] = value
    return after


def test_every_save_file_has_its_readiness_declared():
    assert DECLARED == sorted(path.parent.parent.name for path in SAVE_FILES)


@pytest.mark.parametrize("case", DECLARED)
def test_the_script_says_what_the_case_declares(case, tmp_path):
    expected = declared(case)
    fixture = CASES / case / expected["fixture"]
    document = json.loads(fixture.read_text(encoding="utf-8"))
    script = SCRIPTS[fixture.name]

    status, printed, missing = checked(script, document, tmp_path)
    assert (status == 0) is expected["ready"]
    assert missing == expected["missing"]
    assert [line for line in expected["prints"] if line not in printed] == []

    after = expected.get("after")
    if after:
        status, printed, _missing = checked(script, changed(document, after["change"]), tmp_path)
        assert (status == 0) is after["ready"]
        assert [line for line in after["prints"] if line not in printed] == []


@pytest.mark.parametrize("case", [case for case in DECLARED if "graders" in declared(case)])
def test_a_figure_a_grader_states_is_one_the_script_prints(case):
    expected = declared(case)
    printed = " ".join(expected["prints"] + expected.get("after", {}).get("prints", []))
    for grader, figures in expected["graders"].items():
        text = (CASES / case / "graders" / grader).read_text(encoding="utf-8")
        assert [figure for figure in figures if figure not in text or figure not in printed] == []


@pytest.mark.parametrize("case", [case for case in DECLARED if "map" in declared(case)])
def test_the_understanding_map_a_grader_expects_is_the_one_the_save_file_holds(case):
    expected = declared(case)
    fixture = CASES / case / expected["fixture"]
    module = MODULES[fixture.name]
    progress = module.read_progress(json.loads(fixture.read_text(encoding="utf-8")), module.IDEAS)
    assert module.map_pct(progress, module.IDEAS) == expected["map"]["percent"]
    assert progress["focus"] == expected["map"]["focus"]
    assert f"{expected['map']['percent']}%" in (CASES / case / "graders" / expected["map"]["grader"]).read_text(encoding="utf-8")
