"""The scripts the owner runs for the repository move (history-scan, secrets-copy, publish) decide from facts that
are passed in, so they are tested with no network, no git remote and no real secret."""

import importlib.machinery
import importlib.util
import json
import re
import subprocess
import sys

import pytest
from conftest import ROOT

SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import move_common  # noqa: E402

SECRET = "zebrafish"


def load(name):
    loader = importlib.machinery.SourceFileLoader(name.replace("-", "_"), str(SCRIPTS / name))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


history_scan, secrets_copy, publish = load("history-scan"), load("secrets-copy"), load("publish")


@pytest.fixture
def workflows(tmp_path):
    folder = tmp_path / ".github" / "workflows"
    folder.mkdir(parents=True)
    (folder / "checks.yml").write_text(
        "on:\n  pull_request:\n  push:\njobs:\n  lint:\n    name: lint\n    env:\n      A: ${{ secrets.PRIVATE_TERMS }}\n"
        "  tests:\n    name: tests\n    env:\n      T: ${{ secrets.GITHUB_TOKEN }}\n",
        encoding="utf-8",
    )
    (folder / "release.yml").write_text("on:\n  push:\njobs:\n  release:\n    name: release\n    env:\n      A: ${{ secrets.REPO_SETTINGS_TOKEN }}\n", encoding="utf-8")
    (folder / "text-scan.yml").write_text("on:\n  pull_request:\n    types: [opened, edited]\njobs:\n  scan:\n    name: scan\n", encoding="utf-8")
    return tmp_path


def test_secrets_used_lists_every_secret_but_the_one_github_supplies(workflows):
    assert move_common.secrets_used(workflows) == ["PRIVATE_TERMS", "REPO_SETTINGS_TOKEN"]


def test_the_required_checks_are_the_jobs_of_workflows_that_run_on_each_pull_request_push(workflows):
    assert move_common.pull_request_checks(workflows) == ["lint", "tests"]


def test_a_workflow_that_runs_on_each_pull_request_push_counts_when_its_types_say_synchronize(workflows):
    (workflows / ".github" / "workflows" / "meta.yml").write_text(
        "on:\n  pull_request:\n    types: [opened, synchronize]\njobs:\n  meta:\n    name: meta\n", encoding="utf-8"
    )
    assert move_common.pull_request_checks(workflows) == ["lint", "tests", "meta"]


def test_this_repository_requires_its_two_single_job_workflows():
    assert move_common.pull_request_checks(ROOT) == ["checks", "pr-meta"]


def test_a_renamed_repository_is_not_taken_for_the_one_that_has_its_old_name(monkeypatch):
    answer = lambda *a, **k: subprocess.CompletedProcess(a, 0, "o/new-archive\n", "")  # noqa: E731
    monkeypatch.setattr(move_common, "gh", answer)
    assert move_common.repo_exists("o/new") is False
    assert move_common.repo_exists("o/new-archive") is True


def test_private_terms_come_from_the_environment_first(monkeypatch):
    monkeypatch.setenv("PRIVATE_TERMS", f"{SECRET}\n\nother\n")
    assert move_common.private_terms(ROOT) == [SECRET, "other"]


def test_a_missing_list_is_refused(monkeypatch, tmp_path):
    monkeypatch.delenv("PRIVATE_TERMS", raising=False)
    monkeypatch.setenv("PRIVATE_TERMS_FILE", str(tmp_path / "none"))
    with pytest.raises(move_common.Refusal) as caught:
        move_common.private_terms(ROOT)
    assert caught.value.rule == "M03"


# history-scan


def test_a_term_that_is_not_a_regular_expression_or_matches_everything_is_refused():
    for bad in ("(", "x*"):
        with pytest.raises(move_common.Refusal) as caught:
            history_scan.compile_terms(["fine", bad])
        assert "list line 2" in str(caught.value)
        assert bad not in str(caught.value)


def test_the_log_is_counted_per_commit_and_matching_ignores_case():
    pattern = history_scan.compile_terms([SECRET])
    one, two = "a" * 40, "b" * 40
    log = [f"commit {one}", "+ ZebraFish here", "+ and zebrafish again", f"commit {two}", "+ clean"]
    assert history_scan.scan_log(log, pattern) == {one: 2}


def test_records_are_located_by_number_or_id_never_by_their_text():
    pattern = history_scan.compile_terms([SECRET])
    issues = [{"number": 7, "title": f"about {SECRET}", "body": ""}, {"number": 8, "title": "fine", "body": None}]
    comments = [{"id": 99, "issue_url": "https://api.github.com/repos/o/r/issues/12", "body": SECRET}]
    labels = [{"id": 5, "name": SECRET, "description": None}]
    assert history_scan.scan_records(issues, "issue or pull request", ("title", "body"), pattern) == [("issue or pull request #7", 1)]
    assert history_scan.scan_records(comments, "comment", ("body",), pattern) == [("comment 99 on #12", 1)]
    assert history_scan.scan_records(labels, "label", ("name",), pattern) == [("label #5", 1)]


@pytest.fixture
def scanning(monkeypatch, tmp_path):
    sha = "c" * 40
    monkeypatch.setattr(move_common, "checkout_root", lambda: tmp_path)
    monkeypatch.setattr(move_common, "private_terms", lambda root: [SECRET])
    monkeypatch.setattr(
        move_common, "git", lambda *a, cwd=None: f"commit {sha}\n+ {SECRET}\n" if a[0] == "log" else "refs/heads/main\n" if a[0] == "for-each-ref" else ""
    )
    monkeypatch.setattr(move_common, "gh_pages", lambda path: [{"number": 3, "title": SECRET, "body": ""}] if path.startswith("repos/o/r/issues?") else [])


def test_the_report_names_where_and_never_what(scanning, capsys):
    assert history_scan.main(["history-scan", "o/r"]) == 1
    seen = capsys.readouterr()
    assert "1 hit(s) in commit cccccccccc (in refs/heads/main)" in seen.out
    assert "1 hit(s) in issue or pull request #3" in seen.out
    assert SECRET not in seen.out + seen.err


def test_a_clean_history_exits_zero(scanning, monkeypatch, capsys):
    monkeypatch.setattr(move_common, "git", lambda *a, cwd=None: "")
    monkeypatch.setattr(move_common, "gh_pages", lambda path: [])
    assert history_scan.main(["history-scan", "o/r"]) == 0
    assert "clean" in capsys.readouterr().out


def test_the_default_scan_covers_main_and_tags_and_all_covers_every_ref(scanning, monkeypatch):
    calls = []
    monkeypatch.setattr(move_common, "git", lambda *a, cwd=None: calls.append(a) or "")
    monkeypatch.setattr(move_common, "gh_pages", lambda path: [])
    history_scan.main(["history-scan", "o/r"])
    history_scan.main(["history-scan", "--all", "o/r"])
    logs = [call for call in calls if call[0] == "log"]
    assert logs[0][1:3] == ("refs/heads/main", "--tags=v*")
    assert logs[1][1] == "--all"
    assert any(call[:2] == ("fetch", "-q") and "+refs/pull/*/head:refs/pull/*" in call for call in calls)


# secrets-copy


class Recorder:
    def __init__(self, existing=()):
        self.existing, self.calls = existing, []

    def __call__(self, *arguments, stdin=None, allow_failure=False):
        self.calls.append((arguments, stdin))
        if arguments[:2] == ("secret", "list"):
            return json.dumps([{"name": name} for name in self.existing])
        return ""


@pytest.fixture
def copying(monkeypatch, workflows):
    recorder = Recorder(existing=["PRIVATE_TERMS"])
    monkeypatch.setattr(move_common, "checkout_root", lambda: workflows)
    monkeypatch.setattr(move_common, "repo_exists", lambda repo: True)
    monkeypatch.setattr(move_common, "private_terms", lambda root: [SECRET, "other"])
    monkeypatch.setattr(move_common, "gh", recorder)
    monkeypatch.delenv("REPO_SETTINGS_TOKEN", raising=False)
    return recorder


def sets(recorder):
    return [call for call in recorder.calls if call[0][:2] == ("secret", "set")]


def test_a_dry_run_says_what_it_would_set_and_asks_for_nothing(copying, monkeypatch, capsys):
    monkeypatch.setattr(secrets_copy.getpass, "getpass", lambda *a: pytest.fail("prompted"))
    assert secrets_copy.main(["secrets-copy", "o/new"]) == 0
    out = capsys.readouterr().out
    assert "would set PRIVATE_TERMS in o/new (replacing)" in out
    assert "would set REPO_SETTINGS_TOKEN in o/new\n" in out
    assert sets(copying) == []


def test_apply_pipes_each_value_through_stdin_and_prints_none(copying, monkeypatch, capsys):
    monkeypatch.setattr(secrets_copy.getpass, "getpass", lambda *a: "tok-from-prompt")
    assert secrets_copy.main(["secrets-copy", "--apply", "o/new"]) == 0
    assert sets(copying) == [
        (("secret", "set", "PRIVATE_TERMS", "--repo", "o/new"), f"{SECRET}\nother"),
        (("secret", "set", "REPO_SETTINGS_TOKEN", "--repo", "o/new"), "tok-from-prompt"),
    ]
    shown = capsys.readouterr()
    for value in (SECRET, "tok-from-prompt"):
        assert value not in shown.out + shown.err
        assert all(value not in " ".join(arguments) for arguments, _ in copying.calls)


def test_an_environment_variable_is_used_before_the_prompt(copying, monkeypatch):
    monkeypatch.setenv("REPO_SETTINGS_TOKEN", "tok-from-env")
    monkeypatch.setattr(secrets_copy.getpass, "getpass", lambda *a: pytest.fail("prompted"))
    secrets_copy.main(["secrets-copy", "--apply", "o/new"])
    assert sets(copying)[1][1] == "tok-from-env"


def test_an_empty_value_stops_the_run_before_anything_is_set_for_it(copying, monkeypatch, capsys):
    monkeypatch.setattr(secrets_copy.getpass, "getpass", lambda *a: "  ")
    assert secrets_copy.main(["secrets-copy", "--apply", "o/new"]) == 1
    assert "M03 REPO_SETTINGS_TOKEN has no value" in capsys.readouterr().err
    assert len(sets(copying)) == 1


def test_a_missing_target_is_refused(copying, monkeypatch, capsys):
    monkeypatch.setattr(move_common, "repo_exists", lambda repo: False)
    assert secrets_copy.main(["secrets-copy", "--apply", "o/new"]) == 1
    assert "M02" in capsys.readouterr().err
    assert sets(copying) == []


# publish


def state(**changes):
    base = {
        "archive_exists": False, "new_exists": False, "main_matches_origin": True, "open_pull_requests": 0, "pushed": False,
        "open_issues": 0, "visibility": None, "protected": False, "missing_secrets": [], "checks": ["lint", "tests"],
    }  # fmt: skip
    return {**base, **changes}


def kinds(found):
    return [kind for kind, _ in found]


def test_a_fresh_start_renames_creates_and_pushes_in_that_order():
    assert kinds(publish.steps_for("o/n", state(), False)) == ["rename", "create", "push"]


def test_steps_already_done_are_left_out_so_a_stopped_run_resumes():
    assert kinds(publish.steps_for("o/n", state(archive_exists=True), False)) == ["create", "push"]
    assert kinds(publish.steps_for("o/n", state(archive_exists=True, new_exists=True), False)) == ["push"]
    assert publish.steps_for("o/n", state(archive_exists=True, new_exists=True, pushed=True), False) == []


def test_going_public_skips_what_is_done():
    both = state(archive_exists=True, new_exists=True, visibility="private")
    assert kinds(publish.steps_for("o/n", both, True)) == ["make-public", "protect-main"]
    assert kinds(publish.steps_for("o/n", {**both, "visibility": "public"}, True)) == ["protect-main"]
    assert publish.steps_for("o/n", {**both, "visibility": "public", "protected": True}, True) == []


def test_the_rename_is_refused_with_an_open_pull_request_or_a_stale_main():
    problems = publish.preconditions("o/n", state(open_pull_requests=2, main_matches_origin=False), False)
    assert len(problems) == 2
    assert publish.preconditions("o/n", state(archive_exists=True, open_pull_requests=2), False) == []


def test_going_public_is_refused_while_issues_or_secrets_are_not_moved():
    problems = publish.preconditions("o/n", state(new_exists=True, open_issues=3, missing_secrets=["PRIVATE_TERMS"]), True)
    assert len(problems) == 2 and "repo-move" in problems[0] and "secrets-copy" in problems[1]


def test_protection_requires_every_check_and_leaves_review_rules_off():
    body = publish.protection_body(["lint", "tests"])
    assert body["required_status_checks"]["contexts"] == ["lint", "tests"]
    assert body["required_pull_request_reviews"] is None


@pytest.fixture
def publishing(monkeypatch, workflows):
    calls = []
    monkeypatch.setattr(move_common, "checkout_root", lambda: workflows)
    monkeypatch.setattr(publish, "read_state", lambda repo, root: facts["state"])
    monkeypatch.setattr(publish, "read_state_in_place", lambda repo, root: facts["state"])
    monkeypatch.setattr(move_common, "gh", lambda *a, **k: calls.append(("gh", *a)) or "")
    monkeypatch.setattr(move_common, "git", lambda *a, cwd=None: calls.append(("git", *a)) or "")
    facts = {"state": state(), "scan": 0, "scan_out": "", "scan_err": ""}

    def run(cmd, **k):
        calls.append(("run", *cmd))
        if cmd[0].endswith("history-scan"):
            return subprocess.CompletedProcess(cmd, facts["scan"], facts["scan_out"], facts["scan_err"])
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(publish.subprocess, "run", run)
    return calls, facts


def test_a_dry_run_changes_nothing(publishing, capsys):
    calls, _ = publishing
    assert publish.main(["publish", "o/n"]) == 0
    assert calls == []
    assert re.search(r"would rename o/n to o/n-archive\nwould create o/n as a private repository\nwould push main and the v\* tags", capsys.readouterr().out)


def test_apply_scans_first_then_renames_creates_and_pushes_only_main_and_tags(publishing):
    calls, _ = publishing
    assert publish.main(["publish", "--apply", "o/n"]) == 0
    assert calls[0][0] == "run" and calls[0][1].endswith("scripts/history-scan")
    assert calls[1:] == [
        ("gh", "repo", "rename", "n-archive", "--repo", "o/n", "--yes"),
        ("gh", "repo", "create", "o/n", "--private"),
        ("git", "push", "https://github.com/o/n.git", "refs/heads/main:refs/heads/main", "refs/tags/v*:refs/tags/v*"),
    ]


def test_a_scan_with_hits_stops_before_the_rename(publishing, capsys):
    calls, facts = publishing
    facts["scan"] = 1
    assert publish.main(["publish", "--apply", "o/n"]) == 1
    assert "M04" in capsys.readouterr().err
    assert [call[0] for call in calls] == ["run"]


def test_go_public_makes_public_and_protects_main(publishing):
    calls, facts = publishing
    facts["state"] = state(archive_exists=True, new_exists=True, pushed=True, visibility="private")
    assert publish.main(["publish", "--apply", "--go-public", "o/n"]) == 0
    assert ("gh", "repo", "edit", "o/n", "--visibility", "public", "--accept-visibility-change-consequences") in calls
    assert any(call[:4] == ("run", "gh", "api", "-X") and "protection" in call[5] for call in calls)


def test_going_public_refused_with_open_issues_changes_nothing(publishing, capsys):
    calls, facts = publishing
    facts["state"] = state(archive_exists=True, new_exists=True, open_issues=1)
    assert publish.main(["publish", "--apply", "--go-public", "o/n"]) == 1
    assert calls == []
    assert "M04" in capsys.readouterr().err


# publish --in-place


def here(**changes):
    base = {
        "exists": True, "main_matches_origin": True, "open_pull_requests": 0, "visibility": "private", "protected": False,
        "missing_secrets": [], "checks": ["lint", "tests"],
    }  # fmt: skip
    return {**base, **changes}


MAKE_PUBLIC = ("gh", "repo", "edit", "o/n", "--visibility", "public", "--accept-visibility-change-consequences")
PLACE = "cccccccccc (in refs/pull/5)"


def hits(*counts):
    """What history-scan prints for one place per count, as (stdout, stderr)."""
    return "".join(f"history-scan: {count} hit(s) in commit {PLACE}\n" for count in counts), f"history-scan: {len(counts)} place(s) hold a private term\n"


def scans(calls):
    return [call for call in calls if call[0] == "run" and call[1].endswith("history-scan")]


def protections(calls):
    return [call for call in calls if call[:4] == ("run", "gh", "api", "-X") and call[5] == "repos/o/n/branches/main/protection"]


def test_in_place_a_private_repository_is_made_public_and_then_protected(publishing, capsys):
    calls, facts = publishing
    facts["state"] = here()
    assert publish.main(["publish", "--in-place", "--apply", "o/n"]) == 0
    assert scans(calls) == [("run", scans(calls)[0][1], "--all", "o/n")]
    assert calls[1] == MAKE_PUBLIC and protections(calls) == [calls[2]] and len(calls) == 3
    out = capsys.readouterr().out
    assert re.search(r"history scan: clean\nmake o/n public\nprotect main on o/n: require 2 pull-request checks\n", out)
    assert re.search(r"1\. turn on the wiki.*\n  2\. run scripts/wiki-publish o/n.*\n  3\. check the organisation's claude\.ai marketplace.*#171", out)


def test_in_place_a_dry_run_scans_prints_the_plan_and_changes_nothing(publishing, capsys):
    calls, facts = publishing
    facts["state"] = here()
    assert publish.main(["publish", "--in-place", "o/n"]) == 0
    assert calls == scans(calls) and len(calls) == 1
    out = capsys.readouterr().out
    assert "would make o/n public\nwould protect main on o/n" in out and "dry run, nothing changed (2 step(s) to do)" in out


def test_in_place_an_already_public_repository_is_only_protected_and_not_scanned(publishing):
    calls, facts = publishing
    facts["state"] = here(visibility="public")
    assert publish.main(["publish", "--in-place", "--apply", "o/n"]) == 0
    assert calls == protections(calls) and len(calls) == 1


def test_in_place_with_everything_done_does_nothing(publishing, capsys):
    calls, facts = publishing
    facts["state"] = here(visibility="public", protected=True)
    assert publish.main(["publish", "--in-place", "--apply", "o/n"]) == 0
    assert calls == []
    assert "done (0 step(s) to do)" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("facts_changed", "said"),
    [
        ({"exists": False}, "o/n does not exist"),
        ({"open_pull_requests": 2}, "2 pull request(s) are open"),
        ({"main_matches_origin": False}, "local main is not origin's main"),
        ({"missing_secrets": ["PRIVATE_TERMS"]}, "o/n lacks secret(s) PRIVATE_TERMS"),
    ],
)
def test_in_place_each_precondition_refuses_before_the_scan_and_any_change(publishing, capsys, facts_changed, said):
    calls, facts = publishing
    facts["state"] = here(**facts_changed)
    assert publish.main(["publish", "--in-place", "--apply", "o/n"]) == 1
    assert calls == []
    assert f"publish: M04 {said}" in capsys.readouterr().err


def test_in_place_every_failed_precondition_is_named_at_once():
    problems = publish.in_place_preconditions("o/n", here(open_pull_requests=1, main_matches_origin=False, missing_secrets=["A"]))
    assert len(problems) == 3


def test_in_place_hits_are_refused_when_none_were_accepted(publishing, capsys):
    calls, facts = publishing
    facts["state"], facts["scan"] = here(), 1
    facts["scan_out"], facts["scan_err"] = hits(1)
    assert publish.main(["publish", "--in-place", "--apply", "o/n"]) == 1
    assert calls == scans(calls)
    assert "M04 scripts/history-scan --all found 1 hit(s) in 1 place(s) and no --accept-hits was given" in capsys.readouterr().err


def test_in_place_the_accepted_number_of_hits_goes_ahead_and_never_shows_where(publishing, capsys):
    calls, facts = publishing
    facts["state"], facts["scan"] = here(), 1
    facts["scan_out"], facts["scan_err"] = hits(2, 1)
    assert publish.main(["publish", "--in-place", "--accept-hits", "3", "--apply", "o/n"]) == 0
    assert MAKE_PUBLIC in calls and len(protections(calls)) == 1
    seen = capsys.readouterr()
    assert "history scan: 3 hit(s) in 2 place(s), accepted by --accept-hits 3" in seen.out
    assert PLACE not in seen.out + seen.err


@pytest.mark.parametrize("accepted", ["1", "4"])
def test_in_place_a_different_number_of_hits_is_refused_with_both_numbers(publishing, capsys, accepted):
    calls, facts = publishing
    facts["state"], facts["scan"] = here(), 1
    facts["scan_out"], facts["scan_err"] = hits(2, 1)
    assert publish.main(["publish", "--in-place", "--accept-hits", accepted, "--apply", "o/n"]) == 1
    assert calls == scans(calls)
    seen = capsys.readouterr()
    assert f"found 3 hit(s) in 2 place(s), but --accept-hits {accepted} accepts exactly {accepted} hit(s)" in seen.err
    assert PLACE not in seen.out + seen.err


@pytest.mark.parametrize(
    ("code", "out", "err"),
    [
        (2, "", "history-scan: M03 no list of private terms found\n"),
        (1, "", "history-scan: M01 usage\n"),
        (1, hits(1)[0], "history-scan: 2 place(s) hold a private term\n"),
        (1, "history-scan: found one in commit x\n", hits(1)[1]),
        (3, *hits(1)),
    ],
)
def test_in_place_a_scan_that_cannot_be_read_is_refused_even_with_hits_accepted(publishing, capsys, code, out, err):
    calls, facts = publishing
    facts["state"], facts["scan"], facts["scan_out"], facts["scan_err"] = here(), code, out, err
    assert publish.main(["publish", "--in-place", "--accept-hits", "1", "--apply", "o/n"]) == 1
    assert calls == scans(calls)
    assert f"M04 scripts/history-scan --all could not be read as clean or as a count of hits (exit {code})" in capsys.readouterr().err


def test_the_hit_count_is_read_from_what_history_scan_really_prints(scanning, capsys):
    assert history_scan.main(["history-scan", "--all", "o/r"]) == 1
    seen = capsys.readouterr()
    assert publish.scan_verdict(1, seen.out, seen.err, 2) == (True, "history scan: 2 hit(s) in 2 place(s), accepted by --accept-hits 2")


@pytest.mark.parametrize(
    "arguments",
    [
        ["--in-place", "--go-public", "o/n"],
        ["--accept-hits", "1", "o/n"],
        ["--go-public", "--accept-hits", "1", "o/n"],
        ["--in-place", "--accept-hits", "o/n"],
        ["--in-place", "--accept-hits", "0", "o/n"],
        ["--in-place", "o/n", "--accept-hits"],
    ],
)
def test_in_place_arguments_that_do_not_fit_are_refused_before_any_call(publishing, capsys, arguments):
    calls, _ = publishing
    assert publish.main(["publish", "--apply", *arguments]) == 1
    assert calls == []
    assert "publish: M01" in capsys.readouterr().err


@pytest.mark.parametrize("script", [history_scan, secrets_copy, publish])
def test_a_bad_name_is_refused_before_any_call(script, monkeypatch, capsys):
    monkeypatch.setattr(move_common, "gh", lambda *a, **k: pytest.fail("gh was called"))
    monkeypatch.setattr(move_common, "git", lambda *a, **k: pytest.fail("git was called"))
    assert script.main(["x", "no-slash"]) == 1
    assert "M01" in capsys.readouterr().err
