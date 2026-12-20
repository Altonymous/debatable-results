"""scripts/repo-move plans what to copy and transfer from gh's own JSON, so it is tested with no network."""

import importlib.machinery
import importlib.util
import json
import stat

import pytest
from conftest import ROOT

SCRIPT = ROOT / "scripts" / "repo-move"
loader = importlib.machinery.SourceFileLoader("repo_move", str(SCRIPT))
repo_move = importlib.util.module_from_spec(importlib.util.spec_from_loader("repo_move", loader))
loader.exec_module(repo_move)


def label(name, color="a2eeef", description="", **extra):
    return {"id": 1, "node_id": "x", "name": name, "color": color, "description": description or None, "default": False, **extra}


def milestone(title, state="open", description="", due_on=None, number=1):
    return {"number": number, "title": title, "state": state, "description": description or None, "due_on": due_on, "open_issues": 2}


def issue(number, milestone_title=None, pull_request=False):
    found = {"number": number, "state": "open", "milestone": {"title": milestone_title} if milestone_title else None}
    if pull_request:
        found["pull_request"] = {"url": "u"}
    return found


def steps(*, labels=((), ()), milestones=((), ()), issues=()):
    return repo_move.plan(labels[0], labels[1], milestones[0], milestones[1], issues)


def test_an_empty_destination_gets_every_label_and_milestone():
    found = steps(
        labels=([label("bug", "D73A4A", "Broken")], []),
        milestones=([milestone("First users", due_on="2026-12-21T00:00:00Z")], []),
    )
    assert found == [
        {"do": "create-label", "name": "bug", "color": "d73a4a", "description": "Broken"},
        {"do": "create-milestone", "title": "First users", "description": "", "due_on": "2026-12-21", "state": "open"},
    ]


def test_a_label_or_milestone_that_already_matches_is_skipped():
    found = steps(
        labels=([label("bug", "d73a4a", "Broken")], [label("bug", "D73A4A", "Broken", id=99)]),
        milestones=([milestone("v1", "closed", "d", "2026-01-02T08:00:00Z")], [milestone("v1", "closed", "d", "2026-01-02T00:00:00Z", number=7)]),
    )
    assert found == []


def test_a_label_or_milestone_with_other_values_is_updated():
    found = steps(
        labels=([label("bug", "d73a4a", "Broken")], [label("bug", "000000", "Broken")]),
        milestones=([milestone("v1", "closed")], [milestone("v1", "open", number=7)]),
    )
    assert [step["do"] for step in found] == ["update-label", "update-milestone"]


def test_a_label_the_destination_has_and_the_source_lacks_is_left_alone():
    assert steps(labels=([], [label("bug")])) == []


def test_every_open_issue_is_transferred_with_its_milestone_and_pull_requests_are_not():
    found = steps(issues=[issue(5, "First users"), issue(6), issue(7, "Later", pull_request=True)])
    assert found == [
        {"do": "transfer-issue", "number": 5, "milestone": "First users"},
        {"do": "transfer-issue", "number": 6, "milestone": None},
    ]


def test_copies_come_before_transfers_so_a_milestone_exists_when_an_issue_needs_it():
    found = steps(labels=([label("a")], []), milestones=([milestone("m")], []), issues=[issue(1, "m")])
    assert [step["do"] for step in found] == ["create-label", "create-milestone", "transfer-issue"]


def test_a_planned_run_names_numbers_and_milestones_but_never_an_issue_title():
    text = repo_move.describe({"do": "transfer-issue", "number": 5, "milestone": "First users"})
    assert text == "transfer-issue #5 (milestone 'First users')"


class FakeGh:
    def __init__(self, replies):
        self.replies, self.calls = replies, []

    def __call__(self, *arguments):
        self.calls.append(arguments)
        for prefix, reply in self.replies.items():
            if " ".join(arguments).startswith(prefix):
                return reply if isinstance(reply, str) else json.dumps([reply])
        raise AssertionError(f"unexpected gh call {arguments}")


@pytest.fixture
def fake(monkeypatch):
    def install(source_issues, destination_labels=()):
        fake_gh = FakeGh(
            {
                "api --paginate --slurp repos/a/old/labels": [label("bug")],
                "api --paginate --slurp repos/a/old/milestones": [milestone("m")],
                "api --paginate --slurp repos/a/old/issues": source_issues,
                "api --paginate --slurp repos/a/new/labels": list(destination_labels),
                "api --paginate --slurp repos/a/new/milestones": [],
                "api -X POST": "{}",
                "issue transfer": "https://github.com/a/new/issues/1\n",
                "issue edit": "",
            }
        )
        monkeypatch.setattr(repo_move, "gh", fake_gh)
        return fake_gh

    return install


def writes(fake_gh):
    return [call for call in fake_gh.calls if call[0] == "issue" or call[:2] == ("api", "-X")]


def test_a_dry_run_reads_and_changes_nothing(fake, capsys):
    fake_gh = fake([issue(5, "m")])
    assert repo_move.main(["repo-move", "a/old", "a/new"]) == 0
    assert writes(fake_gh) == []
    assert "dry run, nothing changed (create-label 1, create-milestone 1, transfer-issue 1)" in capsys.readouterr().out


def test_apply_copies_then_transfers_then_restores_the_milestone(fake):
    fake_gh = fake([issue(5, "m")])
    assert repo_move.main(["repo-move", "--apply", "a/old", "a/new"]) == 0
    assert [call[:2] for call in writes(fake_gh)] == [("api", "-X"), ("api", "-X"), ("issue", "transfer"), ("issue", "edit")]
    assert writes(fake_gh)[2] == ("issue", "transfer", "5", "a/new", "--repo", "a/old")
    assert writes(fake_gh)[3] == ("issue", "edit", "https://github.com/a/new/issues/1", "--milestone", "m")


def test_an_issue_with_no_milestone_is_not_edited(fake):
    fake_gh = fake([issue(5)])
    repo_move.main(["repo-move", "--apply", "a/old", "a/new"])
    assert ("issue", "edit") not in [call[:2] for call in fake_gh.calls]


def test_the_run_stops_on_the_first_failure_with_its_rule(fake, monkeypatch, capsys):
    fake_gh = fake([issue(5, "m"), issue(6, "m")])

    def failing(*arguments):
        if arguments[:2] == ("issue", "transfer"):
            raise repo_move.Refusal("M02", "gh issue transfer failed: nope")
        return fake_gh(*arguments)

    monkeypatch.setattr(repo_move, "gh", failing)
    assert repo_move.main(["repo-move", "--apply", "a/old", "a/new"]) == 1
    assert "repo-move: M02 gh issue transfer failed: nope" in capsys.readouterr().err
    assert [call for call in fake_gh.calls if call[:2] == ("issue", "transfer")] == []


@pytest.mark.parametrize("arguments", [[], ["a/old"], ["a/old", "a/old"], ["a/old", "new"], ["a/old", "a/new", "extra"]])
def test_bad_arguments_are_refused_before_any_gh_call(arguments, monkeypatch, capsys):
    monkeypatch.setattr(repo_move, "gh", lambda *call: pytest.fail("gh was called"))
    assert repo_move.main(["repo-move", *arguments]) == 1
    assert "repo-move: M01" in capsys.readouterr().err


def test_the_script_is_executable():
    assert SCRIPT.stat().st_mode & stat.S_IXUSR
