"""The save file (R39, R41): one file holds the document and the person's progress, and the script keeps the scores.

Each coach's readiness script carries the same save-file block, because claude.ai copies only a skill's own folder and
the scripts import only the standard library.
"""

import copy
import importlib.machinery
import importlib.util
import json
import sys

import pytest
import roadmap_check as rc
import task_brief_check as tb
from conftest import ROADMAP, ROADMAP_SCRIPT, ROOT, SKILLS, TASK_BRIEF, TASK_BRIEF_SCRIPT, run

COACHES = [
    pytest.param(ROADMAP_SCRIPT, rc, ROADMAP / "assets" / "example-roadmap.json", id="roadmap"),
    pytest.param(TASK_BRIEF_SCRIPT, tb, TASK_BRIEF / "assets" / "example-brief.json", id="task-brief"),
]


def harness():
    loader = importlib.machinery.SourceFileLoader("harness_run", str(ROOT / "harness" / "run"))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


def template(script, *extra):
    status, out, err = run(sys.executable, script, "template", *extra)
    assert status == 0, err
    return json.loads(out)


def write(path, document):
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def save_block(script):
    source = script.read_text(encoding="utf-8")
    start, end = source.index("# ---- Save file ("), source.index("# ---- End of save file")
    return source[start:end]


def test_every_coach_carries_the_same_save_file_block():
    scripts = sorted(SKILLS.glob("*/scripts/*_check.py"))
    assert len(scripts) == len([path for path in SKILLS.iterdir() if path.is_dir()])
    assert len({save_block(script) for script in scripts}) == 1


@pytest.mark.parametrize(("script", "module", "_example"), COACHES)
def test_the_template_starts_every_idea_not_met_with_no_baseline(script, module, _example):
    progress = template(script)["progress"]
    assert progress["ideas"] == dict.fromkeys(module.IDEAS, "not met yet")
    assert progress["baseline"] is None and progress["scores"] == [] and progress["notes"] == []
    assert progress["guide_given"] is False and progress["stages_explained"] is False


@pytest.mark.parametrize(("script", "module", "example"), COACHES)
def test_progress_never_changes_a_verdict_in_any_harness_case(script, module, example):
    run_case = harness()
    progress = template(script)["progress"]
    progress["ideas"][module.IDEAS[0]] = "Ha"
    for path in sorted((ROOT / "harness" / "cases" / example.parent.parent.name).glob("*.json")):
        document = run_case.apply(json.loads(example.read_text(encoding="utf-8")), json.loads(path.read_text(encoding="utf-8")).get("change", []))
        if not isinstance(document, dict) or "progress" in document:
            continue
        bare = run_case.run_check(script, document)
        saved = run_case.run_check(script, {**copy.deepcopy(document), "progress": progress})
        assert saved == bare, path.name


@pytest.mark.parametrize(("script", "module", "example"), COACHES)
@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("save_version", 3),
        ("guide_given", "yes"),
        ("ideas", {}),
        ("focus", "not an idea"),
        ("notes", "one note"),
        ("stopped_at", None),
        ("baseline", {"date": "2026-13-01", "readiness_pct": 10, "map_pct": 0}),
        ("baseline", {"date": "2026-12-20", "readiness_pct": 101, "map_pct": 0}),
        ("scores", [{"date": "2026-12-20", "readiness_pct": 10, "map_pct": 0}]),
    ],
)
def test_a_malformed_progress_section_is_exit_2_not_a_verdict(tmp_path, script, module, example, field, value):
    document = {**json.loads(example.read_text(encoding="utf-8")), "progress": template(script)["progress"]}
    document["progress"][field] = value
    status, _out, err = run(sys.executable, script, "check", write(tmp_path / "save.json", document))
    assert status == 2 and "progress" in err


ROADMAP_V1_IDEAS = ("outcome", "goal", "evidence", "prioritising", "sizing", "horizons")


def version_1(script, ideas):
    """A save file as version 1 wrote it, before the roadmap's map gained the reasons behind its rows (#160)."""
    document = template(script)
    document["progress"] |= {"save_version": 1, "ideas": dict.fromkeys(ideas, "Shu") | {ideas[0]: "Ri"}}
    return document


def test_a_version_1_roadmap_save_file_is_still_checked(tmp_path):
    status, _out, err = run(sys.executable, ROADMAP_SCRIPT, "check", write(tmp_path / "save.json", version_1(ROADMAP_SCRIPT, ROADMAP_V1_IDEAS)))
    assert status in (0, 1), err


def test_scoring_a_version_1_save_file_keeps_its_stages_and_starts_new_ideas_not_met(tmp_path):
    path = write(tmp_path / "save.json", version_1(ROADMAP_SCRIPT, ROADMAP_V1_IDEAS))
    status, _out, err = run(sys.executable, ROADMAP_SCRIPT, "score", path, "--date", "2026-12-20")
    progress = json.loads(path.read_text(encoding="utf-8"))["progress"]
    assert status == 0, err
    assert progress["save_version"] == rc.SAVE_VERSION
    assert progress["ideas"] == dict.fromkeys(rc.IDEAS, "not met yet") | dict.fromkeys(ROADMAP_V1_IDEAS, "Shu") | {"outcome": "Ri"}
    assert progress["scores"][-1]["map_pct"] == round(100 * (3 + 5) / (3 * len(rc.IDEAS)))


@pytest.mark.parametrize(("script", "module", "_example"), COACHES)
def test_a_version_1_save_file_with_every_idea_upgrades_unchanged(tmp_path, script, module, _example):
    document = version_1(script, module.IDEAS)
    path = write(tmp_path / "save.json", document)
    assert run(sys.executable, script, "score", path, "--date", "2026-12-20")[0] == 0
    assert json.loads(path.read_text(encoding="utf-8"))["progress"]["ideas"] == document["progress"]["ideas"]


@pytest.mark.parametrize(("script", "module", "_example"), COACHES)
def test_a_version_1_save_file_naming_an_unknown_idea_is_exit_2(tmp_path, script, module, _example):
    document = version_1(script, module.IDEAS)
    document["progress"]["ideas"]["charisma"] = "Shu"
    status, _out, err = run(sys.executable, script, "check", write(tmp_path / "save.json", document))
    assert status == 2 and "progress.ideas" in err


@pytest.mark.parametrize(("script", "module", "_example"), COACHES)
def test_an_unknown_stage_is_exit_2(tmp_path, script, module, _example):
    document = template(script)
    document["progress"]["ideas"][module.IDEAS[0]] = "mastered"
    status, _out, err = run(sys.executable, script, "check", write(tmp_path / "save.json", document))
    assert status == 2 and module.IDEAS[0] in err


@pytest.mark.parametrize(("script", "module", "example"), COACHES)
def test_the_first_score_is_the_baseline_and_later_ones_leave_it(tmp_path, script, module, example):
    path = write(tmp_path / "save.json", template(script))
    status, out, err = run(sys.executable, script, "score", path, "--date", "2026-12-20")
    assert status == 0, err
    first = json.loads(path.read_text(encoding="utf-8"))["progress"]
    assert first["baseline"]["date"] == "2026-12-20" and len(first["scores"]) == 1 and "baseline:" in out

    saved = {**json.loads(example.read_text(encoding="utf-8")), "progress": first}
    saved["progress"]["ideas"] = dict.fromkeys(module.IDEAS, "Shu") | {module.IDEAS[0]: "Ri", module.IDEAS[1]: "not yet"}
    write(path, saved)
    status, out, _err = run(sys.executable, script, "score", path, "--date", "2026-12-27")
    progress = json.loads(path.read_text(encoding="utf-8"))["progress"]
    assert status == 0 and progress["baseline"] == first["baseline"]
    expected_map = round(100 * (3 + 0 + (len(module.IDEAS) - 2)) / (3 * len(module.IDEAS)))
    assert progress["scores"][-1] == {"date": "2026-12-27", "readiness_pct": 100, "map_pct": expected_map, "with_coach": True}
    assert f"readiness 100%, understanding {expected_map}% (2026-12-27)" in out


@pytest.mark.parametrize(("script", "module", "example"), COACHES)
def test_a_document_built_without_the_coach_is_scored_against_the_baseline(tmp_path, script, module, example):
    path = write(tmp_path / "save.json", template(script))
    assert run(sys.executable, script, "score", path, "--date", "2026-12-20")[0] == 0
    status, out, _err = run(sys.executable, script, "score", path, "--document", example, "--date", "2027-01-05")
    progress = json.loads(path.read_text(encoding="utf-8"))["progress"]
    assert status == 0 and progress["scores"][-1]["with_coach"] is False and progress["scores"][-1]["readiness_pct"] == 100
    assert progress["baseline"]["date"] == "2026-12-20" and "built without the coach" in out


@pytest.mark.parametrize(("script", "module", "example"), COACHES)
def test_score_refuses_a_file_with_no_progress_or_a_bad_date(tmp_path, script, module, example):
    status, _out, err = run(sys.executable, script, "score", example)
    assert status == 2 and "no progress" in err
    path = write(tmp_path / "save.json", template(script))
    status, _out, err = run(sys.executable, script, "score", path, "--date", "next week")
    assert status == 2 and "--date" in err and json.loads(path.read_text(encoding="utf-8"))["progress"]["scores"] == []


@pytest.mark.parametrize(("script", "module", "example"), COACHES)
def test_a_new_document_keeps_the_persons_progress_but_not_the_old_session(tmp_path, script, module, example):
    old = {**json.loads(example.read_text(encoding="utf-8")), "progress": template(script)["progress"]}
    old["progress"] |= {"ideas": dict.fromkeys(module.IDEAS, "Ha"), "focus": module.IDEAS[2], "stopped_at": "Item B's size", "guide_given": True}
    old["progress"]["baseline"] = {"date": "2026-12-20", "readiness_pct": 40, "map_pct": 22}
    fresh = template(script, "--from", write(tmp_path / "old.json", old))
    assert {key: value for key, value in fresh.items() if key != "progress"} == module.TEMPLATE
    assert fresh["progress"] == old["progress"] | {"focus": "", "stopped_at": ""}


@pytest.mark.parametrize(("script", "module", "example"), COACHES)
def test_running_the_script_leaves_no_bytecode_cache_to_ship(tmp_path, script, module, example):
    run(sys.executable, script, "check", example)
    assert not list(script.parent.glob("__pycache__"))
