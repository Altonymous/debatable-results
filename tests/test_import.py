"""Import (#160): a roadmap someone brings becomes a save file in its own words, with nothing invented, graded at once."""

import json
import sys

import roadmap_check as rc
from conftest import ROADMAP_SCRIPT, run

MARKDOWN = """# Checkout roadmap

**Owner:** Priya, head of payments

## Vision

One-tap checkout for returning shoppers on every device.

## Goal

More returning shoppers finish checkout.

- **Metric:** Checkout completion for returning shoppers
- **Baseline:** 61%
- **Target:** not set

## Now

### A. Saved cards

- **Problem:** Returning shoppers retype their card and a third give up.
- **Approach:** Offer the card they used last time.

## Next

- Address autocomplete

## Later

### Gift cards

- **Moves the goal by:** not stated

### Guest checkout

- **Moves the goal by:** First-time shoppers who come back skip the sign-up form.

## Someday

- Pay by bank transfer
"""

NO_TIMES = """Ideas from the planning offsite:

- Dark mode for the dashboard
- Export reports to spreadsheets
* Single sign-on for enterprise customers
"""


def imported(tmp_path, name, content, *extra):
    path = tmp_path / name
    path.write_text(content, encoding="utf-8")
    status, out, err = run(sys.executable, ROADMAP_SCRIPT, "import", path, *extra)
    assert status == 0, err
    saved = tmp_path / "roadmap.save.json"
    saved.write_text(out, encoding="utf-8")
    return json.loads(out), path, saved


def graded(saved):
    status, out, err = run(sys.executable, ROADMAP_SCRIPT, "check", saved, "--json")
    assert status in (0, 1), err
    return json.loads(out)


def test_a_markdown_roadmap_keeps_its_words_and_its_lanes(tmp_path):
    document, path, saved = imported(tmp_path, "roadmap.md", MARKDOWN)
    assert document["source"] == str(path) and document["title"] == "Checkout roadmap"
    assert document["owner"] == "Priya, head of payments"
    assert document["vision"] == "One-tap checkout for returning shoppers on every device."
    (goal,) = document["goals"]
    assert goal["statement"] == "More returning shoppers finish checkout."
    assert goal["metric"] == {"name": "Checkout completion for returning shoppers", "baseline": "61%", "target": ""}
    lanes = {item["title"]: item["horizon"] for item in document["items"]}
    assert lanes == {"Saved cards": "now", "Address autocomplete": "next", "Gift cards": "later", "Guest checkout": "later", "Pay by bank transfer": ""}
    guest = next(item for item in document["items"] if item["title"] == "Guest checkout")
    assert guest["goals"] == [{"goal": "", "moves_goal": "First-time shoppers who come back skip the sign-up form."}]
    saved_cards = document["items"][0]
    assert saved_cards == {
        "id": "A",
        "title": "Saved cards",
        "horizon": "now",
        "problem": "Returning shoppers retype their card and a third give up.",
        "solution": "Offer the card they used last time.",
    }
    result = graded(saved)
    assert [idea["title"] for idea in result["ideas"]] == ["Pay by bank transfer"]
    assert not result["ready"]


def test_where_a_metric_is_tracked_imports_under_either_label(tmp_path):
    for label in ("Tracked in", "Measured by"):
        text = MARKDOWN.replace("- **Baseline:** 61%", f"- **{label}:** Weekly funnel report\n- **Baseline:** 61%")
        document, _path, _saved = imported(tmp_path, "roadmap.md", text)
        assert document["goals"][0]["metric"]["tracked_in"] == "Weekly funnel report"


def test_what_the_document_does_not_say_stays_empty(tmp_path):
    document, _path, _saved = imported(tmp_path, "roadmap.md", MARKDOWN)
    gift_cards = next(item for item in document["items"] if item["title"] == "Gift cards")
    assert set(gift_cards) == {"id", "title", "horizon"}
    assert document["company_goals"] == [] and document["timeframe"] == {"start": "", "end": ""} and document["audience"] == ""


def test_a_roadmap_with_no_times_is_all_ideas(tmp_path):
    document, _path, saved = imported(tmp_path, "pasted.txt", NO_TIMES, "--source", "pasted")
    assert document["source"] == "pasted"
    assert [(item["title"], item["horizon"]) for item in document["items"]] == [
        ("Dark mode for the dashboard", ""),
        ("Export reports to spreadsheets", ""),
        ("Single sign-on for enterprise customers", ""),
    ]
    assert all(set(item) == {"id", "title", "horizon"} for item in document["items"])
    result = graded(saved)
    assert len(result["ideas"]) == 3 and result["items"] == []


def test_an_older_single_goal_save_file_becomes_a_goal_list(tmp_path, ready):
    old = {key: value for key, value in ready.items() if key != "goals"}
    old["goal"] = {key: value for key, value in ready["goals"][0].items() if key != "id"}
    old["items"] = [{key: value for key, value in item.items() if key != "goals"} for item in ready["items"]]
    old["items"][-1]["horizon"] = ""
    document, path, saved = imported(tmp_path, "roadmap.json", json.dumps(old))
    assert "goal" not in document and document["goals"][0]["id"] == rc.OLD_GOAL_ID
    assert document["goals"][0]["statement"] == ready["goals"][0]["statement"]
    assert all(item["goal"] == rc.OLD_GOAL_ID for item in document["items"])
    assert document["source"] == str(path)
    assert document["progress"]["ideas"] == dict.fromkeys(rc.IDEAS, "not met yet")
    assert [idea["id"] for idea in graded(saved)["ideas"]] == [old["items"][-1]["id"]]


def test_a_save_file_keeps_its_progress_and_its_source(tmp_path, ready):
    first, _path, _saved = imported(tmp_path, "roadmap.md", MARKDOWN)
    first["progress"]["ideas"]["goal"] = "Ha"
    again, _path, _saved = imported(tmp_path, "again.json", json.dumps(first))
    assert again["progress"] == first["progress"] and again["source"] == first["source"]


def test_each_goal_section_gets_its_own_id(tmp_path):
    two_goals = "# Plan\n\n## Goal: retention\n\nFewer shoppers leave.\n\n## Goal: revenue\n\nBigger baskets.\n"
    document, _path, saved = imported(tmp_path, "roadmap.md", two_goals)
    assert [(goal["id"], goal["statement"]) for goal in document["goals"]] == [("goal-1", "Fewer shoppers leave."), ("goal-2", "Bigger baskets.")]
    graded(saved)


def test_a_file_that_is_neither_is_exit_2(tmp_path):
    status, _out, err = run(sys.executable, ROADMAP_SCRIPT, "import", tmp_path / "missing.md")
    assert status == 2 and "cannot read" in err
    (tmp_path / "list.json").write_text("[1, 2]", encoding="utf-8")
    status, _out, err = run(sys.executable, ROADMAP_SCRIPT, "import", tmp_path / "list.json")
    assert status == 2 and "not one roadmap object" in err
