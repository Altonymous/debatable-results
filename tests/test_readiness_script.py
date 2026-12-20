"""The readiness script: how it reads values, what it prints, and what its exit status means.

Exact verdicts for whole roadmaps are in harness/cases; these tests cover the parts underneath.
"""

import json
import sys

import pytest
import roadmap_check as rc
from conftest import ROADMAP, ROADMAP_SCRIPT, run


def test_numbers_are_numbers_and_not_text_or_booleans():
    assert rc.number(41) == 41 and rc.number(4.5) == 4.5 and rc.number(0) == 0
    assert rc.number("41") is None and rc.number("41%") is None and rc.number(True) is None and rc.number(None) is None


def test_a_day_is_a_real_calendar_date_written_in_full():
    assert rc.day("2027-02-28") is not None
    assert rc.day("2027-02-30") is None and rc.day("2027-2-8") is None and rc.day("March 12") is None and rc.day(20270228) is None


def test_a_metric_reports_every_missing_part_and_a_target_that_moves_nothing():
    assert rc.metric_gaps(None) == "a metric name, a baseline number, a target number, how it is measured"
    full = {"name": "Activation", "baseline": 41, "target": 48, "measured_by": "weekly report"}
    assert rc.metric_gaps(full) is None
    assert rc.metric_gaps({**full, "target": 41}) == "a target that differs from the baseline"
    assert rc.metric_gaps({**full, "baseline": "41%"}) == "a baseline number"


def test_the_gate_tables_are_well_formed():
    ids = [gate[0] for gate in rc.ROADMAP_GATES + rc.ITEM_GATES]
    assert len(ids) == len(set(ids)) and ids == sorted(ids)
    for _gate, requirement, horizons, shape, what, check in rc.ITEM_GATES:
        assert requirement.startswith("R") and set(horizons) <= set(rc.HORIZONS) and isinstance(shape, bool) and what and callable(check)
    for horizon in rc.HORIZONS:
        assert any(horizon in gate[2] for gate in rc.ITEM_GATES)


def test_the_bar_for_now_includes_everything_next_asks_except_how_the_timeline_is_written(ready):
    """Moving an item down a horizon must never ask for something the higher horizon did not."""
    needs = {h: {g[0] for g in rc.ITEM_GATES if h in g[2] and not g[3]} for h in rc.HORIZONS}
    assert needs["later"] <= needs["next"]
    assert needs["next"] - {"G14"} <= needs["now"], "Now replaces the rough size (G14) with an engineering estimate (G16)"
    item = ready["items"][0]
    assert rc.ready_for(item, ready) == "now"
    item["owner"] = ""
    assert rc.ready_for(item, ready) == "next"
    item["solution"] = ""
    assert rc.ready_for(item, ready) == "later"
    item["problem"] = ""
    assert rc.ready_for(item, ready) == "none"


def test_a_ready_roadmap_reports_ready_and_counts_every_gate(ready):
    result = rc.check(ready)
    assert result["ready"] is True and result["score"]["passed"] == result["score"]["total"] == 8 + 9 + 9 + 5 + 3
    assert "READY TO PUBLISH" in rc.report(result) and "NOT READY" not in rc.report(result)


def test_the_report_names_each_failing_gate_with_its_requirement(ready):
    ready["items"][1]["size"]["sized_by"] = "product"
    report = rc.report(rc.check(ready))
    assert "NOT READY TO PUBLISH: 1 gate(s) fail" in report
    assert "Item B (now)\n  G16 (R9) The estimate must come from engineering" in report
    assert "ready for: next" in report


def test_a_draft_is_rendered_but_marked_and_lists_its_gaps(ready):
    page = rc.render(ready)
    assert page.startswith("# Sign-in and activation, Q1 2027") and "Draft" not in page
    for heading in ("## Goal", "## Now", "## Next", "## Later", "## Not doing", "## Open questions"):
        assert heading in page
    assert "- **Baseline:** 41%" in page and "2027-02-08 to 2027-03-08 (80% confidence)" in page
    del ready["items"][0]["owner"]
    draft = rc.render(ready)
    assert "**Draft, not ready to publish.**" in draft and "## Gaps to close before publishing" in draft and "- A: No named owner" in draft


@pytest.mark.parametrize("bad", [[], "text", {"items": "A"}, {"items": ["A"]}, {"items": [{"horizon": "now"}]}, {"items": [{"id": "A", "horizon": "soon"}]}])
def test_a_file_that_is_not_shaped_like_a_roadmap_gets_no_verdict(bad):
    with pytest.raises(rc.NotARoadmap):
        rc.check(bad)


def test_the_exit_status_is_the_verdict(ready, tmp_path):
    path = tmp_path / "roadmap.json"
    path.write_text(json.dumps(ready), encoding="utf-8")
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "check", path)
    assert status == 0 and "READY TO PUBLISH" in out
    ready["not_doing"] = []
    path.write_text(json.dumps(ready), encoding="utf-8")
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "check", path, "--json")
    assert status == 1 and [f["gate"] for f in json.loads(out)["roadmap"]["failed"]] == ["G03"]
    path.write_text("{not json", encoding="utf-8")
    status, out, err = run(sys.executable, ROADMAP_SCRIPT, "check", path)
    assert status == 2 and out == "" and "is not valid JSON" in err
    status, _out, err = run(sys.executable, ROADMAP_SCRIPT, "check", tmp_path / "absent.json")
    assert status == 2 and "cannot read" in err
    status, _out, _err = run(sys.executable, ROADMAP_SCRIPT, "render", path)
    assert status == 2


def test_the_template_holds_no_placeholder_item_and_is_a_roadmap_that_fails_its_gates(tmp_path):
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "template")
    assert status == 0
    roadmap = json.loads(out)
    assert roadmap["items"] == []
    path = tmp_path / "roadmap.json"
    path.write_text(out, encoding="utf-8")
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "check", path, "--json")
    assert status == 1 and "G08" in [f["gate"] for f in json.loads(out)["roadmap"]["failed"]]


def test_the_template_holds_no_capacity_unit_or_buffer_the_person_did_not_give():
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "template")
    assert status == 0
    capacity = json.loads(out)["capacity"]
    assert capacity == {"available": None, "unit": "", "buffer_pct": None}


@pytest.mark.parametrize("unset", ["", None, "absent"])
def test_an_item_with_no_horizon_is_not_yet_placed_and_never_treated_as_later(ready, unset):
    later = next(item for item in ready["items"] if item["horizon"] == "later")
    if unset == "absent":
        del later["horizon"]
    else:
        later["horizon"] = unset
    result = rc.check(ready)
    item = next(item for item in result["items"] if item["id"] == later["id"])
    assert result["ready"] is False and item["horizon"] is None
    assert [f["gate"] for f in item["failed"]] == ["G09"] and "Not yet placed" in item["failed"][0]["message"]
    assert item["passed"] < item["total"]
    report = rc.report(result)
    assert f"Item {later['id']} (not yet placed)" in report and "ready for: later" not in report
    page = rc.render(ready)
    assert "## Not yet placed" in page and "## Later" not in page


def test_the_goal_section_shows_every_part_of_the_goal_or_says_it_is_not_set(ready):
    page = rc.render(ready)
    for line in (
        "- **Metric:** Seven-day activation rate",
        "- **Measured by:** Weekly cohort report from product analytics",
        "- **Baseline:** 41%",
        "- **Target:** 48%",
        "- **Deadline:** 2027-03-31",
    ):
        assert line in page
    ready["goal"] = {"statement": "More accounts activate.", "metric": {"name": "Activation", "baseline": None, "target": None}}
    page = rc.render(ready)
    for line in ("- **Measured by:** not set", "- **Baseline:** not set", "- **Target:** not set", "- **Deadline:** not set"):
        assert line in page


def test_a_word_unit_is_spaced_from_its_number_and_a_symbol_is_not(ready):
    ready["goal"]["metric"].update({"baseline": 60, "target": 70, "unit": "person-weeks"})
    page = rc.render(ready)
    assert "- **Baseline:** 60 person-weeks" in page and "- **Target:** 70 person-weeks" in page
    ready["items"][0]["metric"]["unit"] = "%"
    assert "First sign-in failure rate: 20% to 10%" in rc.render(ready)


def test_blocks_written_as_text_is_named_as_text_not_as_missing(ready):
    ready["open_questions"][0]["blocks"] = "roadmap"
    failed = rc.check(ready)["roadmap"]["failed"]
    assert [f["gate"] for f in failed] == ["G06"]
    assert 'blocks is always a list, such as ["roadmap"]' in failed[0]["message"]


def test_the_shipped_example_is_the_one_the_harness_starts_from():
    status, _out, _err = run(sys.executable, ROADMAP_SCRIPT, "check", ROADMAP / "assets" / "example-roadmap.json")
    assert status == 0


def test_an_item_shows_who_it_is_waiting_on_and_by_when(ready):
    wait = "Security lead, by 2027-01-22: Will the security review accept sign-in links for enterprise accounts?"
    result = rc.check(ready)
    assert result["items"][0]["waiting_on"] == [wait] and result["items"][1]["waiting_on"] == [] and result["waiting_on"] == []
    assert f"Waiting on\n  Item A: {wait}" in rc.report(result)
    page = rc.render(ready)
    assert f"- **Waiting on:** {wait}" in page and "(owner: Security lead, due: 2027-01-22, blocks: A)" in page
    ready["open_questions"][0]["blocks"] = ["roadmap"]
    assert rc.check(ready)["waiting_on"] == [wait] and f"  Roadmap: {wait}" in rc.report(rc.check(ready))


def test_no_field_line_on_the_page_is_empty_and_a_missing_value_reads_not_set(ready):
    ready["items"][0]["timeline"] = {"type": "range", "earliest": "2027-02-08", "latest": "", "confidence_pct": None}
    ready["items"][1]["timeline"] = {"type": "hard_date", "date": "2027-03-01", "reason": ""}
    ready["not_doing"][0]["reason"] = ""
    page = rc.render(ready)
    assert "- **When:** 2027-02-08 to not set (confidence not set)" in page
    assert "- **When:** 2027-03-01 (fixed: not set)" in page
    assert "- **Redesign of the settings area:** not set" in page


def test_the_review_is_a_date_or_a_cadence_in_the_persons_words(ready):
    """R13 amendment, proposed in #140: a continuous review practice is not a missing review date."""
    cadence = "monthly, shared with the team"
    ready["review_cadence"] = cadence
    assert rc.has_owner_and_review(ready) is None and f"**Next review:** 2027-02-15 ({cadence})" in rc.render(ready)
    del ready["review_date"]
    assert rc.has_owner_and_review(ready) is None and f"**Review:** {cadence}" in rc.render(ready)
    ready["review_cadence"] = "  "
    assert rc.has_owner_and_review(ready) == "The roadmap is missing a review date (YYYY-MM-DD) or cadence"
