"""scripts/wiki-publish plans the wiki's changes from two folders of pages, so it is tested with no network."""

import importlib.machinery
import importlib.util
import json
import sys

import pytest
from conftest import ROOT

SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))
import move_common  # noqa: E402

loader = importlib.machinery.SourceFileLoader("wiki_publish", str(SCRIPTS / "wiki-publish"))
wiki_publish = importlib.util.module_from_spec(importlib.util.spec_from_loader("wiki_publish", loader))
loader.exec_module(wiki_publish)


def test_new_pages_are_added_changed_ones_updated_and_matching_ones_left_alone():
    found = wiki_publish.plan({"Home": "new", "Shu-Ha-Ri": "same", "Roadmap-Coach": "x"}, {"Home": "old", "Shu-Ha-Ri": "same"})
    assert found == [("update", "Home"), ("add", "Roadmap-Coach")]


def test_a_wiki_page_with_no_source_is_removed_because_the_wiki_is_never_edited_by_hand():
    assert wiki_publish.plan({"Home": "a"}, {"Home": "a", "Edited-By-Hand": "b"}) == [("remove", "Edited-By-Hand")]


def test_a_page_is_served_at_its_file_name():
    assert wiki_publish.page_url("o/n", "Shu-Ha-Ri") == "https://github.com/o/n/wiki/Shu-Ha-Ri"
    assert wiki_publish.wiki_url("o/n") == "https://github.com/o/n.wiki.git"


def test_only_markdown_files_are_pages(tmp_path):
    (tmp_path / "Home.md").write_text("h", encoding="utf-8")
    (tmp_path / "logo.png").write_bytes(b"\x89PNG")
    assert wiki_publish.pages_in(tmp_path) == {"Home": "h"}


def facts(**changes):
    return {"visibility": "public", "wiki_enabled": True, "wiki_exists": True, **changes}


def test_a_private_repository_is_refused_since_github_free_has_no_wiki_for_it():
    problems = wiki_publish.preconditions(facts(visibility="private"))
    assert len(problems) == 1 and "public" in problems[0]


def test_a_wiki_that_is_off_or_has_no_first_page_is_refused_with_what_to_do():
    assert "Settings" in wiki_publish.preconditions(facts(wiki_enabled=False))[0]
    assert "first page" in wiki_publish.preconditions(facts(wiki_exists=False))[0]
    assert wiki_publish.preconditions(facts()) == []


@pytest.fixture
def publishing(monkeypatch, tmp_path):
    root, remote = tmp_path / "checkout", {"Home.md": "old home", "Stale.md": "s", "logo.png": "keep"}
    (root / "docs" / "learn").mkdir(parents=True)
    (root / "docs" / "learn" / "Home.md").write_text("new home", encoding="utf-8")
    (root / "docs" / "learn" / "Shu-Ha-Ri.md").write_text("stages", encoding="utf-8")
    calls, seen = [], {}

    def git(*arguments, cwd=None):
        calls.append(arguments)
        if arguments[0] == "clone":
            target = wiki_publish.Path(arguments[-1])
            target.mkdir(parents=True)
            for name, text in remote.items():
                (target / name).write_text(text, encoding="utf-8")
        if arguments[0] == "push":
            seen.update({path.name: path.read_text(encoding="utf-8") for path in wiki_publish.Path(cwd).iterdir()})
        return "abc1234\n" if arguments[0] == "rev-parse" else ""

    monkeypatch.setattr(move_common, "checkout_root", lambda: root)
    monkeypatch.setattr(move_common, "git", git)
    monkeypatch.setattr(move_common, "gh", lambda *a, **k: json.dumps({"visibility": "PUBLIC", "hasWikiEnabled": True}))
    return calls, seen


def kinds(calls):
    return [arguments[0] for arguments in calls]


def test_a_dry_run_clones_and_prints_but_never_commits_or_pushes(publishing, capsys):
    calls, _ = publishing
    assert wiki_publish.main(["wiki-publish", "o/n"]) == 0
    assert "commit" not in kinds(calls) and "push" not in kinds(calls)
    out = capsys.readouterr().out
    assert "would add Shu-Ha-Ri  https://github.com/o/n/wiki/Shu-Ha-Ri" in out
    assert "would update Home" in out and "would remove Stale" in out
    assert "dry run, nothing changed (3 page(s) to change)" in out


def test_apply_copies_the_pages_removes_the_stale_one_and_keeps_other_files(publishing):
    calls, seen = publishing
    assert wiki_publish.main(["wiki-publish", "--apply", "o/n"]) == 0
    assert kinds(calls)[-3:] == ["add", "commit", "push"]
    assert seen == {"Home.md": "new home", "Shu-Ha-Ri.md": "stages", "logo.png": "keep"}


def test_apply_with_nothing_to_change_pushes_nothing(publishing, monkeypatch, capsys):
    calls, _ = publishing
    monkeypatch.setattr(wiki_publish, "plan", lambda source, wiki: [])
    assert wiki_publish.main(["wiki-publish", "--apply", "o/n"]) == 0
    assert "push" not in kinds(calls)
    assert "done (0 page(s) to change)" in capsys.readouterr().out


def test_a_private_repository_stops_the_run_before_the_wiki_is_cloned(publishing, monkeypatch, capsys):
    calls, _ = publishing
    monkeypatch.setattr(move_common, "gh", lambda *a, **k: json.dumps({"visibility": "PRIVATE", "hasWikiEnabled": False}))
    assert wiki_publish.main(["wiki-publish", "--apply", "o/n"]) == 1
    assert "clone" not in kinds(calls)
    assert capsys.readouterr().err.startswith("wiki-publish: M04")


@pytest.mark.parametrize("arguments", [[], ["a/b", "c/d"], ["not-a-repo"], ["--apply"]])
def test_bad_arguments_are_refused(arguments, capsys):
    assert wiki_publish.main(["wiki-publish", *arguments]) == 1
    assert capsys.readouterr().err.startswith("wiki-publish: M01")
