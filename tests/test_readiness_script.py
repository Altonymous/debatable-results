"""The readiness script: how it reads values, what it prints, and what its exit status means.

Exact verdicts for whole roadmaps are in harness/cases; these tests cover the parts underneath.
"""

import json
import re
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
    assert rc.metric_gaps(None) == "a metric name, a baseline number, a target number, where it is tracked"
    full = {"name": "Activation", "baseline": 41, "target": 48, "tracked_in": "weekly report"}
    assert rc.metric_gaps(full) is None
    assert rc.metric_gaps({**full, "target": 41}) == "a target that differs from the baseline"
    assert rc.metric_gaps({**full, "baseline": "41%"}) == "a baseline number"


def test_the_gate_tables_are_well_formed():
    ids = [gate[0] for gate in rc.ROADMAP_GATES + rc.ITEM_GATES]
    assert len(ids) == len(set(ids))
    for table in (rc.ROADMAP_GATES, rc.ITEM_GATES):
        assert [gate[0] for gate in table] == sorted(gate[0] for gate in table)
    for _gate, requirement, section, what, check in rc.ROADMAP_GATES:
        assert requirement.startswith("R") and section in (*rc.SECTIONS, None) and what and callable(check)
    for _gate, requirement, horizons, shape, what, check in rc.ITEM_GATES:
        assert requirement.startswith("R") and set(horizons) <= set(rc.HORIZONS) and isinstance(shape, bool) and what and callable(check)
    for horizon in rc.HORIZONS:
        assert any(horizon in gate[2] for gate in rc.ITEM_GATES)


def test_the_bar_for_now_includes_everything_next_asks_except_how_the_timeline_is_written(ready):
    """Moving an item down a horizon must never ask for something the higher horizon did not."""
    needs = {h: {g[0] for g in rc.ITEM_GATES if h in g[2] and not g[3]} for h in rc.HORIZONS}
    assert needs["later"] <= needs["next"]
    assert needs["next"] - {"G14", "G31"} <= needs["now"], "Now replaces the rough size (G14) with an estimate (G16), and the early signal (G31) with evidence (G18)"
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
    assert result["ready"] is True and result["score"]["passed"] == result["score"]["total"] == 14 + 14 + 13 + 10 + 4
    assert result["sections"] == {
        "direction": {"passed": 10, "total": 10},
        "now": {"passed": 29, "total": 29},
        "next": {"passed": 10, "total": 10},
        "later": {"passed": 4, "total": 4},
    }
    assert "READY TO PUBLISH" in rc.report(result) and "NOT READY" not in rc.report(result)


def test_the_report_names_each_failing_gate_with_its_requirement(ready):
    ready["items"][1]["size"]["sized_by"] = "product"
    report = rc.report(rc.check(ready))
    assert "NOT READY TO PUBLISH: 1 part(s) missing" in report
    assert "Item B (now)\n  The estimate must come from engineering" in report and "G16" not in report
    assert "ready for: next" in report


def test_a_draft_is_rendered_but_marked_and_lists_its_gaps(ready):
    page = rc.render(ready)
    assert page.startswith("# Sign-in and activation, first half of 2027") and "Draft" not in page
    for heading in ("## Vision", "## Company goals", "## Goals", "## Readiness", "## Now", "## Next", "## Later", "## Not doing", "## Open questions"):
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
    ready["owner"] = ""
    path.write_text(json.dumps(ready), encoding="utf-8")
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "check", path, "--json")
    assert status == 1 and [f["gate"] for f in json.loads(out)["roadmap"]["failed"]] == ["G02"]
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
    result = json.loads(out)
    assert status == 1 and "G08" in [f["gate"] for f in result["roadmap"]["failed"]]
    assert roadmap["not_doing"] == roadmap["open_questions"] == [] and "G06" not in [f["gate"] for f in result["roadmap"]["failed"]]
    direction = result["sections"]["direction"]
    _status, report, _err = run(sys.executable, ROADMAP_SCRIPT, "check", path)
    assert f"] {direction['passed']}/{direction['total']}" in report.split("\n")[4] and direction["total"] == 10


def test_the_template_holds_no_capacity_unit_or_buffer_the_person_did_not_give():
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "template")
    assert status == 0
    capacity = json.loads(out)["capacity"]
    assert capacity == {"available": None, "unit": "", "buffer_pct": None}


@pytest.mark.parametrize("unset", ["", None, "absent"])
def test_an_item_with_no_horizon_is_an_idea_outside_every_row_and_the_score(ready, unset):
    """#157: an Idea has no bar, sits outside the lanes and the score, and shows on the page below Later."""
    before = rc.check(ready)
    later = next(item for item in ready["items"] if item["horizon"] == "later")
    if unset == "absent":
        del later["horizon"]
    else:
        later["horizon"] = unset
    later["timeline"] = {"type": "quarter", "quarter": "2027-Q3"}
    later["goals"][0]["goal"] = "a goal nobody recorded"
    result = rc.check(ready)
    assert result["ready"] is True and later["id"] not in [item["id"] for item in result["items"]]
    assert result["ideas"] == [{"id": later["id"], "title": later["title"]}]
    assert result["sections"]["later"] == {"passed": 0, "total": 0}
    assert result["score"]["total"] == before["score"]["total"] - before["sections"]["later"]["total"]
    report = rc.report(result)
    assert f"Ideas (outside the score): {later['id']} {later['title']}" in report
    page = rc.render(ready)
    assert "## Ideas" in page and "## Later" not in page and page.index("## Ideas") > page.index("## Next")
    assert f"- {later['id']}. {later['title']}" in page and "| Later | — |" in page


def test_the_source_document_is_recorded_as_text_and_never_judged(ready):
    ready["source"] = "Q1 plan.xlsx, exported from the team's planning sheet"
    assert rc.check(ready)["ready"] is True
    ready["source"] = {"file": "Q1 plan.xlsx"}
    with pytest.raises(rc.NotARoadmap, match="'source' must be text"):
        rc.check(ready)
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "template")
    assert status == 0 and json.loads(out)["source"] == ""


def test_the_goal_section_shows_every_part_of_every_goal_or_says_it_is_not_set(ready):
    page = rc.render(ready)
    for line in (
        "### activation. More new accounts reach their first successful sign-in and first project within a week.",
        "- **Metric:** Seven-day activation rate",
        "- **Tracked in:** Weekly cohort report from product analytics",
        "- **Baseline:** 41%",
        "- **Target:** 48%",
        "- **Deadline:** 2027-06-30",
        "- **Serves:** Grow paying accounts 30% in 2027.",
        "### support. Fewer new accounts need help from support to get started.",
        "- **Baseline:** 120 tickets a month",
    ):
        assert line in page
    ready["goals"] = [{"id": "g", "statement": "More accounts activate.", "metric": {"name": "Activation", "baseline": None, "target": None}}]
    page = rc.render(ready)
    for line in ("- **Tracked in:** not set", "- **Baseline:** not set", "- **Target:** not set", "- **Deadline:** not set", "- **Serves:** not set"):
        assert line in page


def test_a_word_unit_is_spaced_from_its_number_and_a_symbol_is_not(ready):
    ready["goals"][0]["metric"].update({"baseline": 60, "target": 70, "unit": "person-weeks"})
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
    assert result["items"][3]["waiting_on"] == [wait] and result["items"][0]["waiting_on"] == [] and result["waiting_on"] == []
    assert f"\n  Item D: {wait}" in rc.report(result).split("Waiting on\n", 1)[1]
    page = rc.render(ready)
    assert f"- **Waiting on:** {wait}" in page and "(owner: Security lead, due: 2027-01-22, blocks: D)" in page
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
    assert f"**Next review:** 2027-02-15 ({cadence})" in rc.render(ready)
    del ready["review_date"]
    assert f"**Review:** {cadence}" in rc.render(ready)


def test_the_review_the_not_doing_list_and_the_roadmaps_own_questions_are_not_required(ready):
    """Owner, option C, for 1.0: "Let's put them in C for now. We'll revisit after the release." """
    before = rc.check(ready)
    del ready["review_date"]
    ready["not_doing"] = []
    ready["open_questions"].append({"question": "Which company goal comes first?", "owner": "", "due": "2099-01-01", "blocks": ["roadmap"]})
    result = rc.check(ready)
    assert result["ready"] and result["sections"] == before["sections"] and result["score"] == before["score"]
    assert "## Not doing" not in rc.render(ready)
    ready["owner"] = ""
    assert [f["gate"] for f in rc.check(ready)["roadmap"]["failed"]] == ["G02"]


# ---- Readiness buckets (#157) and readiness per row (#148) --------------------------------------------------------


def row(result, section):
    return result["sections"][section]


def test_a_roadmap_may_have_several_goals_and_each_item_names_the_one_it_serves(ready):
    assert len(ready["goals"]) == 2 and rc.check(ready)["ready"] is True
    ready["items"][1]["goals"][0]["goal"] = "support"
    assert rc.check(ready)["ready"] is True


def test_a_goal_link_that_names_no_recorded_goal_fails_at_now_and_next(ready):
    for place in (0, 2):
        ready["items"][place]["goals"][0]["goal"] = "efficiency"
    result = rc.check(ready)
    for item in (result["items"][0], result["items"][2]):
        assert [f["gate"] for f in item["failed"]] == ["G11"] and "efficiency, which is not a recorded roadmap goal" in item["failed"][0]["message"]
    assert result["roadmap"]["failed"] == []


def test_an_items_open_questions_count_against_its_own_row_not_direction(ready):
    ready["open_questions"][0]["owner"] = ""
    result = rc.check(ready)
    assert result["roadmap"]["failed"] == [] and row(result, "direction")["passed"] == row(result, "direction")["total"]
    assert [f["gate"] for f in result["items"][3]["failed"]] == ["G34"]
    assert row(result, "later")["passed"] == row(result, "later")["total"] - 1


def test_a_question_that_blocks_nothing_fails_g06_in_no_row(ready):
    ready["open_questions"].append({"question": "Which company goal comes first?", "owner": "", "due": "2027-01-15", "blocks": []})
    result = rc.check(ready)
    assert [f["gate"] for f in result["roadmap"]["failed"]] == ["G06"] and not result["ready"]
    assert all(part["passed"] == part["total"] for part in result["sections"].values())


def test_a_later_item_naming_a_missing_goal_raises_a_direction_question(ready):
    ready["items"][3]["goals"][0]["goal"] = "retention"
    result = rc.check(ready)
    assert [f["gate"] for f in result["roadmap"]["failed"]] == ["G28"]
    assert "retention" in result["roadmap"]["failed"][0]["message"] and result["items"][3]["failed"] == []
    assert row(result, "later")["passed"] == row(result, "later")["total"] and row(result, "direction")["passed"] < row(result, "direction")["total"]


def test_each_row_counts_only_its_own_bucket_and_now_can_pass_while_next_fails(ready):
    ready["items"][2]["solution"] = ""
    result = rc.check(ready)
    assert row(result, "now")["passed"] == row(result, "now")["total"] and row(result, "next")["passed"] == row(result, "next")["total"] - 1
    assert row(result, "direction")["passed"] == row(result, "direction")["total"]
    assert rc.section_line(result) == "Direction 100% ✓ · Now 100% ✓ · Next 90% · Later 100% ✓"
    assert rc.report(result).split("\n")[2] == rc.section_line(result)
    page = rc.render(ready)
    assert f"| Now | 100% {rc.DONE} |" in page and "| Next | 90% |" in page and "| **Readiness** | 98% |" in page


def test_a_row_with_nothing_in_it_shows_a_dash(ready):
    ready["items"] = [ready["items"][3]]
    ready["open_questions"] = []
    result = rc.check(ready)
    assert result["sections"]["now"] == {"passed": 0, "total": 0} and "G04" not in [f["gate"] for f in result["roadmap"]["failed"]]
    assert "Now — · Next —" in rc.section_line(result) and "| Now | — |" in rc.render(ready)


def test_direction_ignores_items_and_the_total_counts_everything(ready):
    ready["items"][0]["owner"] = ""
    result = rc.check(ready)
    sections = result["sections"]
    assert sections["direction"]["passed"] == sections["direction"]["total"]
    assert result["score"]["total"] == sum(part["total"] for part in sections.values()) + 2, "the parts count still holds G06 and G08, which no row counts"


def test_a_risk_handled_by_a_plan_needs_a_date_and_a_fallback_and_feasibility_cannot_be_accepted(ready):
    risk = {"status": "planned", "note": "Spike in week one.", "date": "2027-02-12", "fallback": "Ship the email link alone"}
    assert rc.risk_is_handled("feasibility", risk)
    assert not rc.risk_is_handled("feasibility", {**risk, "fallback": ""}) and not rc.risk_is_handled("feasibility", {**risk, "date": "soon"})
    assert not rc.risk_is_handled("feasibility", {"status": "accepted", "note": "We will see."})
    assert rc.risk_is_handled("viability", {"status": "accepted", "note": "Known, and the team chose to go ahead."})


def test_an_older_save_file_with_one_goal_is_read_as_a_one_goal_list(ready):
    old = {key: value for key, value in ready.items() if key != "goals"}
    old["goal"] = {key: value for key, value in ready["goals"][0].items() if key not in ("id", "serves")}
    for item in old["items"]:
        item["moves_goal"] = item.pop("goals")[0]["moves_goal"]
    upgraded = rc.upgraded(old)
    assert [goal["id"] for goal in upgraded["goals"]] == [rc.OLD_GOAL_ID] and "goal" not in upgraded
    assert all(item["goal"] == rc.OLD_GOAL_ID for item in upgraded["items"]) and "goal" in old and "goal" not in old["items"][0]
    result = rc.check(old)
    assert [f["gate"] for f in result["roadmap"]["failed"]] == ["G24"], "an old goal names no company goal; nothing else breaks"
    assert all(f["gate"] != "G11" for item in result["items"] for f in item["failed"])
    assert "### goal-1. More new accounts" in rc.render(old)


def test_a_metric_saved_as_measured_by_is_read_as_tracked_in(ready):
    """Owner, content check: "Yes, rename"; a save file from before it still works."""
    old = json.loads(json.dumps(ready))
    for holder in [*old["goals"], *old["items"]]:
        if "tracked_in" in holder.get("metric", {}):
            holder["metric"]["measured_by"] = holder["metric"].pop("tracked_in")
    assert "measured_by" in json.dumps(old)
    upgraded = rc.upgraded(old)
    assert "measured_by" not in json.dumps(upgraded) and "measured_by" in json.dumps(old)
    assert rc.check(old) == rc.check(ready) and rc.render(old) == rc.render(ready)
    newer = {"name": "Activation", "baseline": 41, "target": 48, "tracked_in": "new", "measured_by": "old"}
    assert rc.upgraded({**ready, "goals": [{**ready["goals"][0], "metric": newer}]})["goals"][0]["metric"]["tracked_in"] == "new"


def test_the_template_holds_every_direction_part_empty():
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "template")
    roadmap = json.loads(out)
    assert status == 0 and roadmap["vision"] == "" and roadmap["company_goals"] == [] and roadmap["goals"] == []
    assert roadmap["timeframe"] == {"start": "", "end": ""} and roadmap["audience"] == "" and "goal" not in roadmap


def test_the_total_is_the_equal_average_of_the_rows_so_a_full_lane_cannot_lift_weak_direction():
    """Owner, #157: "Should Total be the equal average of Foundations, Now, Next and Later ...?" "Yes"."""
    sections = {"direction": {"passed": 5, "total": 10}, "now": {"passed": 40, "total": 40}, "next": {"passed": 0, "total": 0}, "later": {"passed": 0, "total": 0}}
    assert rc.overall(sections) == 75, "a parts-weighted figure would be 90"
    sections["next"] = {"passed": 1, "total": 4}
    assert rc.overall(sections) == round(100 * (0.5 + 1 + 0.25) / 3)


def test_an_empty_lane_is_left_out_of_the_total(ready):
    ready["vision"] = ""
    ready["items"] = [ready["items"][3]]
    ready["open_questions"] = []
    result = rc.check(ready)
    direction, later = (rc.pct(result["sections"][name]) for name in ("direction", "later"))
    assert result["sections"]["now"]["total"] == result["sections"]["next"]["total"] == 0
    assert result["score"]["pct"] == round((100 * 9 / 10 + 100) / 2) and later == 100 and direction == 90
    assert rc.report(result).split("\n")[1].endswith(f" {result['score']['pct']}%")
    assert f"| **Readiness** | {result['score']['pct']}% |" in rc.render(ready)


def perfect_direction_and(ready, items):
    ready["items"] = items
    ready["open_questions"] = []
    return ready


def assert_no_total(roadmap, tmp_path):
    result = rc.check(roadmap)
    assert result["score"]["pct"] is None and rc.pct(result["sections"]["direction"]) == 100
    assert rc.report(result).split("\n")[1].endswith(" —") and "Direction 100% ✓" in rc.section_line(result)
    assert "| **Readiness** | — |" in rc.render(roadmap) and f"| Direction | 100% {rc.DONE} |" in rc.render(roadmap)
    path = tmp_path / "roadmap.json"
    path.write_text(json.dumps(roadmap), encoding="utf-8")
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "check", path, "--json")
    assert status == 1 and json.loads(out)["score"]["pct"] is None


def test_with_no_items_there_is_no_total_however_good_the_direction(ready, tmp_path):
    """Owner, 2026-12-20: "Should Readiness show no figure until at least one item is in any lane ...?" "Yes"."""
    assert_no_total(perfect_direction_and(ready, []), tmp_path)


def test_an_idea_alone_gives_no_total(ready, tmp_path):
    idea = {**ready["items"][3], "horizon": ""}
    assert_no_total(perfect_direction_and(ready, [idea]), tmp_path)


@pytest.mark.parametrize("lane", rc.HORIZONS)
def test_one_item_in_any_lane_gives_a_total(ready, lane):
    item = next(item for item in ready["items"] if item["horizon"] == lane)
    result = rc.check(perfect_direction_and(ready, [item]))
    assert isinstance(result["score"]["pct"], int)


def test_the_score_command_records_no_figure_while_nothing_is_in_a_lane(ready, tmp_path):
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "template")
    path = tmp_path / "roadmap.save.json"
    path.write_text(json.dumps({**perfect_direction_and(ready, []), "progress": json.loads(out)["progress"]}), encoding="utf-8")
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "score", path, "--date", "2026-12-21")
    assert status == 0 and "readiness —" in out
    progress = json.loads(path.read_text(encoding="utf-8"))["progress"]
    assert progress["scores"][-1]["readiness_pct"] is None and progress["baseline"]["readiness_pct"] is None
    assert progress["summaries"][-1]["readiness_pct"] is None
    assert run(sys.executable, ROADMAP_SCRIPT, "score", path, "--date", "2026-12-22")[0] == 0, "a saved null readiness still reads"
    record = rc.otlp_body(progress["summaries"][-1], 1)["resourceLogs"][0]["scopeLogs"][0]["logRecords"][0]
    assert "readiness_pct" not in [attribute["key"] for attribute in record["attributes"]]


def test_the_score_command_records_the_total_as_the_average(ready, tmp_path):
    ready["vision"] = ""
    status, out, _err = run(sys.executable, ROADMAP_SCRIPT, "template")
    path = tmp_path / "roadmap.save.json"
    path.write_text(json.dumps({**ready, "progress": json.loads(out)["progress"]}), encoding="utf-8")
    assert run(sys.executable, ROADMAP_SCRIPT, "score", path, "--date", "2026-12-21")[0] == 0
    saved = json.loads(path.read_text(encoding="utf-8"))["progress"]
    assert saved["scores"][-1]["readiness_pct"] == rc.check(ready)["score"]["pct"] == round((100 * 12 / 13 + 300) / 4)


def test_an_older_one_goal_file_still_scores(ready):
    old = {key: value for key, value in ready.items() if key != "goals"}
    old["goal"] = {key: value for key, value in ready["goals"][0].items() if key not in ("id", "serves")}
    for item in old["items"]:
        item["moves_goal"] = item.pop("goals")[0]["moves_goal"]
    result = rc.check(old)
    rows = [rc.pct(part) for part in result["sections"].values() if part["total"]]
    assert result["score"]["pct"] == round(sum(100 * part["passed"] / part["total"] for part in result["sections"].values() if part["total"]) / len(rows))
    assert 0 < result["score"]["pct"] < 100


SECOND_LINK = {"goal": "support", "moves_goal": "Users who sign in on the first try open fewer first-week tickets."}


def item_gates(roadmap, item_id):
    return [f["gate"] for item in rc.check(roadmap)["items"] if item["id"] == item_id for f in item["failed"]]


def test_two_goal_links_that_each_say_how_pass_and_both_show_on_the_page(ready):
    """Owner, 2026-12-20: "Confirm the rule: several goal links allowed, each with its own 'how it moves this goal',
    and a link without one fails?" "Yes, confirm"."""
    ready["items"][0]["goals"].append(SECOND_LINK)
    assert item_gates(ready, "A") == []
    page = rc.render(ready)
    for goal in ready["goals"]:
        assert f"- **Serves:** {goal['statement']}" in page
    assert f"- **Moves the goal by:** {SECOND_LINK['moves_goal']}" in page


def test_a_goal_link_without_its_own_how_fails_g11(ready):
    ready["items"][0]["goals"].append({**SECOND_LINK, "moves_goal": ""})
    assert item_gates(ready, "A") == ["G11"]


def test_a_goal_link_naming_an_unrecorded_goal_fails_g11(ready):
    ready["items"][0]["goals"].append({**SECOND_LINK, "goal": "efficiency"})
    assert item_gates(ready, "A") == ["G11"]


def test_a_single_link_and_a_single_serves_from_an_older_file_still_read(ready):
    for item in ready["items"]:
        (link,) = item.pop("goals")
        item["goal"], item["moves_goal"] = link["goal"], link["moves_goal"]
    for goal in ready["goals"]:
        (goal["serves"],) = goal["serves"]
    assert rc.check(ready)["ready"]
    assert f"- **Serves:** {ready['goals'][0]['statement']}" in rc.render(ready)
    ready["items"][0]["moves_goal"] = ""
    assert item_gates(ready, "A") == ["G11"]


def test_a_goal_may_serve_several_company_goals_and_each_must_be_recorded(ready):
    ready["company_goals"].append({**ready["company_goals"][0], "id": "efficiency"})
    ready["goals"][0]["serves"] = ["growth", "efficiency"]
    assert rc.check(ready)["roadmap"]["failed"] == []
    ready["goals"][0]["serves"] = ["growth", "retention"]
    assert [f["gate"] for f in rc.check(ready)["roadmap"]["failed"]] == ["G24"]


def test_a_warning_on_the_map_is_its_words_alone_and_its_number_stays_in_json(ready):
    ready["items"][0]["problem"] = ""
    ready["open_questions"] = []
    result = rc.check(ready)
    assert "W04" in [warning["id"] for warning in result["warnings"]]
    report = rc.report(result)
    assert "has gaps and no open question blocking it" in report and not re.search(r"\bW\d\d\b", report)


@pytest.mark.parametrize("horizon", ["now", "next", "later"])
def test_an_open_question_costs_a_part_only_in_now(ready, horizon):
    item = next(entry for entry in ready["items"] if entry["horizon"] == horizon)
    ready["open_questions"].append({"question": "Will legal allow it?", "owner": "Legal", "due": "2027-01-10", "blocks": [item["id"]]})
    shown = next(entry for entry in rc.check(ready)["items"] if entry["id"] == item["id"])
    assert ("G36" in [entry["gate"] for entry in shown["failed"]]) == (horizon == "now")
    if horizon == "now":
        assert shown["total"] == 14 and "answer it, or move the item to Next" in rc.report(rc.check(ready))
