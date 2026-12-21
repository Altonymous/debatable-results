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
    assert page["review"] == [{"value": ready["review_date"]}] and page["no-review"] == []
    del ready["review_date"]
    ready["review_cadence"] = ""
    page = values(ready)
    assert page["review"] == [] and page["no-review"] == [{}]


def test_each_card_has_its_own_percentage_from_the_check(ready):
    ready["items"][0]["owner"] = ""
    result = rc.check(ready)
    page = rc.page_values(ready, result, DAY)
    for item in result["items"]:
        share = round(100 * item["passed"] / item["total"])
        shown = card(page, item["id"])
        assert shown["ready_figure"] == f"{share}%" and shown["ready_done"] == ([{}] if share == 100 else [])
    assert card(page, ready["items"][0]["id"])["ready_done"] == []


def test_every_question_blocking_a_card_is_on_it_soonest_first(ready):
    later = next(item for item in ready["items"] if item["horizon"] == "later")
    ready["open_questions"] += [
        {"question": "Second?", "owner": "Ops", "due": "2027-02-01", "blocks": [ready["items"][0]["id"]]},
        {"question": "Before?", "owner": "", "due": "2027-01-01", "blocks": [ready["items"][0]["id"], later["id"]]},
    ]
    page = values(ready)
    first = card(page, ready["items"][0]["id"])
    assert [entry["question"] for entry in first["card-question"]][0] == "Before?" and first["has-card-question"] == [{}]
    assert {"question": "Before?", "owner": "—", "due": "2027-01-01"} in card(page, later["id"])["card-question"]
    ready["open_questions"] = []
    assert all(card(values(ready), item["id"])["has-card-question"] == [] for item in ready["items"] if item.get("horizon"))


def test_each_blocked_id_links_to_its_card_by_a_script_made_anchor(ready):
    ready["items"][1]["id"] = 'B"><script>'
    ready["open_questions"].append({"question": "Who?", "owner": "PM", "due": "2027-01-10", "blocks": ["roadmap", ready["items"][0]["id"], ready["items"][1]["id"], "Z"]})
    page = values(ready)
    blocked = page["question"][0]["blocked"]
    assert [entry["name"] for entry in blocked] == ["Roadmap", ready["items"][0]["id"], ready["items"][1]["id"], "Z"]
    assert [bool(entry["link"]) for entry in blocked] == [False, True, True, False]
    assert blocked[1]["anchor"] == f"item-{ready['items'][0]['id']}" and blocked[2]["anchor"] == "item-_2"
    assert card(page, ready["items"][1]["id"])["anchor"] == "item-_2"


def test_an_empty_field_says_so_and_only_other_failing_parts_are_named(ready):
    now = ready["items"][0]
    now["owner"] = ""
    now["evidence"] = []
    shown = card(values(ready), now["id"])
    assert shown["missing-owner"] == [{}] and shown["has-owner"] == []
    parts = [entry["part"] for entry in shown["part-gap"]]
    assert "Owner" not in parts and "Evidence" in parts


def test_a_field_that_is_there_but_fails_is_named(ready):
    now = ready["items"][0]
    now["problem"] = "Too short."
    shown = card(values(ready), now["id"])
    assert shown["has-problem"] == [{}] and "Problem" in [entry["part"] for entry in shown["part-gap"]]


def test_to_learn_is_named_whenever_a_next_item_has_no_question(ready):
    nxt = next(item for item in ready["items"] if item["horizon"] == "next")
    ready["open_questions"] = [entry for entry in ready["open_questions"] if nxt["id"] not in entry["blocks"]]
    shown = card(values(ready), nxt["id"])
    assert shown["has-card-question"] == [] and "To learn" in [entry["part"] for entry in shown["part-gap"]]


def test_confidence_is_its_own_value_on_a_next_card(ready):
    nxt = next(item for item in ready["items"] if item["horizon"] == "next")
    shown = card(values(ready), nxt["id"])
    assert shown["early_signal"] == nxt["early_signal"] and shown["has-confidence"] == [{}]
    nxt["confidence"] = ""
    assert card(values(ready), nxt["id"])["has-confidence"] == []
