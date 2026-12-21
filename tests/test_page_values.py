"""The values render --html hands the roadmap template (#198), checked apart from the template's markup.

The contract is agreed with the template's author; each test names the part of it it holds."""

import roadmap_check as rc

DAY = "2026-12-20"


def values(roadmap):
    return rc.page_values(roadmap, rc.check(roadmap), DAY)


def card(page, item_id):
    return next(entry for lane in ("now", "next", "later") for entry in page[lane][0]["item"] if entry["id"] == item_id)


def test_the_review_stands_apart_from_owner_audience_and_timeframe(ready):
    page = values(ready)
    assert [entry["label"] for entry in page["detail"]] == ["Owner", "Audience", "Timeframe"]
    assert page["review"] == [{"label": "Review", "known": [{"value": ready["review_date"]}], "unknown": []}]
    del ready["review_date"]
    ready["review_cadence"] = ""
    assert values(ready)["review"] == [{"label": "Review", "known": [], "unknown": [{}]}]


def test_each_card_has_its_own_percentage_from_the_check(ready):
    ready["items"][0]["owner"] = ""
    result = rc.check(ready)
    page = rc.page_values(ready, result, DAY)
    for item in result["items"]:
        share = round(100 * item["passed"] / item["total"])
        shown = card(page, item["id"])
        assert shown["figure"] == f"{share}%" and shown["done"] == ([{}] if share == 100 else [])
    assert card(page, ready["items"][0]["id"])["done"] == []


def test_every_question_blocking_a_card_is_on_it_soonest_first(ready):
    later = next(item for item in ready["items"] if item["horizon"] == "later")
    ready["open_questions"] += [
        {"question": "Second?", "owner": "Ops", "due": "2027-02-01", "blocks": [ready["items"][0]["id"]]},
        {"question": "Before?", "owner": "", "due": "2027-01-01", "blocks": [ready["items"][0]["id"], later["id"]]},
    ]
    page = values(ready)
    first = card(page, ready["items"][0]["id"])
    assert [entry["question"] for entry in first["ask"]][0] == "Before?" and first["asked"] == [{}] and first["no-ask"] == []
    assert {"question": "Before?", "owner": "—", "due": "2027-01-01"} in card(page, later["id"])["ask"]
    ready["open_questions"] = []
    assert all(card(values(ready), item["id"])["asked"] == [] for item in ready["items"] if item.get("horizon"))


def test_each_blocked_id_links_to_its_card_by_a_script_made_anchor(ready):
    ready["items"][1]["id"] = 'B"><script>'
    ready["open_questions"].append({"question": "Who?", "owner": "PM", "due": "2027-01-10", "blocks": ["roadmap", ready["items"][0]["id"], ready["items"][1]["id"], "Z"]})
    page = values(ready)
    target = page["question"][0]["target"]
    assert [entry["lead"] for entry in target] == ["", ", ", ", ", ", "]
    assert target[0]["plain"] == [{"name": "Roadmap"}] and target[3]["plain"] == [{"name": "Z"}] and target[0]["linked"] == target[3]["linked"] == []
    assert target[1]["linked"] == [{"id": ready["items"][0]["id"], "anchor": f"item-{ready['items'][0]['id']}"}]
    assert target[2]["linked"] == [{"id": ready["items"][1]["id"], "anchor": "item-_2"}]
    assert card(page, ready["items"][1]["id"])["anchor"] == "item-_2"


def test_an_empty_field_says_so_and_only_other_failing_parts_are_named(ready):
    now = ready["items"][0]
    now["owner"] = ""
    now["evidence"] = []
    now["risks"]["value"]["note"] = ""
    shown = card(values(ready), now["id"])
    assert shown["no-owner"] == [{}] and shown["has-owner"] == [] and shown["no-evidence"] == [{}] and shown["evidence"] == []
    chips = [entry["chip"] for entry in shown["chip"]]
    assert "Owner" not in chips and "Evidence" not in chips and "Risks" in chips
    assert [entry["name"] for entry in shown["risk"]] == ["Value", "Usability", "Feasibility", "Viability"] and shown["risk"][0]["note"] == "—"


def test_a_field_that_is_there_but_fails_is_named(ready):
    now = ready["items"][0]
    now["problem"] = "Too short."
    shown = card(values(ready), now["id"])
    assert shown["has-problem"] == [{}] and "Problem" in [entry["chip"] for entry in shown["chip"]]


def test_a_next_item_with_no_question_shows_the_empty_box_not_a_chip(ready):
    nxt = next(item for item in ready["items"] if item["horizon"] == "next")
    ready["open_questions"] = [entry for entry in ready["open_questions"] if nxt["id"] not in entry["blocks"]]
    shown = card(values(ready), nxt["id"])
    assert shown["no-ask"] == [{}] and "To Learn" not in [entry["chip"] for entry in shown["chip"]]


def test_confidence_is_its_own_value_on_a_next_card(ready):
    nxt = next(item for item in ready["items"] if item["horizon"] == "next")
    shown = card(values(ready), nxt["id"])
    assert shown["early_signal"] == nxt["early_signal"] and shown["confidence"] == [{"confidence": nxt["confidence"]}]
    nxt["confidence"] = ""
    assert card(values(ready), nxt["id"])["confidence"] == []


def test_a_dates_field_left_empty_reads_none_recorded_and_is_no_chip(ready):
    now = ready["items"][0]
    now["timeline"]["earliest"] = ""
    shown = card(values(ready), now["id"])
    assert shown["range"][0]["no-earliest"] == [{}] and shown["range"][0]["has-latest"] == [{}]
    assert "Dates" not in [entry["chip"] for entry in shown["chip"]]


def test_risks_recorded_nowhere_show_none_recorded(ready):
    now = ready["items"][0]
    now["risks"] = {}
    shown = card(values(ready), now["id"])
    assert shown["risk"] == [] and shown["no-risk"] == [{}] and "Risks" not in [entry["chip"] for entry in shown["chip"]]


def test_an_open_question_keeps_a_now_card_short_and_shows_in_its_box_not_a_chip(ready):
    now = ready["items"][0]
    ready["open_questions"].append({"question": "Will legal allow it?", "owner": "Legal", "due": "2027-01-10", "blocks": [now["id"]]})
    shown = card(values(ready), now["id"])
    assert shown["done"] == [] and shown["figure"] != "100%" and shown["asked"] == [{}]
    assert "Questions Answered" not in [entry["chip"] for entry in shown["chip"]]
