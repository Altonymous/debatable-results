"""scripts/release-tag decides whether a push to main is released, the way the release workflow runs it."""

import json
import os

import pytest
from conftest import ROOT, run

RELEASE_TAG = ROOT / "scripts" / "release-tag"
RELEASE_CHECK = ROOT / "scripts" / "release-check"
ZEROS = "0" * 40


@pytest.fixture
def main(tmp_path):
    """A repository on main whose plugin is at 0.4.1, tagged v0.4.1."""
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull, "HOME": str(tmp_path)}  # fmt: skip
    repo = tmp_path / "repo"
    repo.mkdir()

    def git(*arguments):
        status, out, err = run("git", *arguments, cwd=repo, env=env)
        assert status == 0, err
        return out.strip()

    def commit(message, version=None, manifest=None):
        path = repo / "plugin" / ".claude-plugin" / "plugin.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        if manifest is None:
            manifest = {"name": "p", "version": version or json.loads(path.read_text(encoding="utf-8"))["version"]}
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with (repo / "notes.md").open("a", encoding="utf-8") as notes:
            notes.write(f"{message}\n")
        git("add", ".")
        git("commit", "-q", "-m", message)
        return git("rev-parse", "HEAD")

    def decide(before, after="HEAD"):
        return run(RELEASE_TAG, before, after, cwd=repo, env=env)

    git("init", "-q", "-b", "main")
    commit("chore: release 0.4.1", "0.4.1")
    git("tag", "v0.4.1")
    return git, commit, decide, env, repo


def test_a_merge_that_leaves_the_version_alone_makes_no_tag(main):
    git, commit, decide, _env, _repo = main
    before = git("rev-parse", "HEAD")
    commit("docs: reword")
    status, out, err = decide(before)
    assert status == 0 and out == "" and "release-tag: none (version 0.4.1 unchanged)" in err


def test_a_merge_that_bumps_the_version_names_its_tag_and_the_tag_passes_release_check(main):
    git, commit, decide, env, repo = main
    before = git("rev-parse", "HEAD")
    after = commit("fix(roadmap): ask again", "0.4.2")
    status, out, err = decide(before, after)
    assert status == 0 and out.strip() == "v0.4.2" and "0.4.1 -> 0.4.2" in err
    git("tag", "v0.4.2", after)
    status, out, err = run(RELEASE_CHECK, "v0.4.2", "main", cwd=repo, env=env)
    assert status == 0 and out.strip() == "release-check: ok (v0.4.2)", err


def test_several_commits_in_one_push_are_judged_from_before_the_push(main):
    git, commit, decide, _env, _repo = main
    before = git("rev-parse", "HEAD")
    commit("feat: more", "0.5.0")
    commit("docs: after the bump")
    status, out, _err = decide(before)
    assert status == 0 and out.strip() == "v0.5.0"


def test_a_before_that_is_not_here_means_the_parent(main):
    _git, commit, decide, _env, _repo = main
    commit("fix: x", "0.4.2")
    status, out, _err = decide(ZEROS)
    assert status == 0 and out.strip() == "v0.4.2"
    commit("docs: y")
    status, out, _err = decide(ZEROS)
    assert status == 0 and out == ""


def test_a_version_already_tagged_elsewhere_is_skipped_not_an_error(main):
    git, commit, decide, _env, _repo = main
    before = git("rev-parse", "HEAD")
    commit("fix: x", "0.4.2")
    git("tag", "v0.4.2")
    commit("revert: undo", "0.4.1")
    after = commit("fix: again", "0.4.2")
    status, out, err = decide(f"{after}^", after)
    assert status == 0 and out == "" and "v0.4.2 is already on " in err
    status, out, err = decide(before, "v0.4.1")
    assert status == 0 and out == "" and "unchanged" in err


def test_a_tag_already_on_the_pushed_commit_is_named_again_so_a_rerun_finishes_the_release(main):
    git, commit, decide, _env, _repo = main
    before = git("rev-parse", "HEAD")
    commit("fix: x", "0.4.2")
    git("tag", "v0.4.2")
    status, out, err = decide(before)
    assert status == 0 and out.strip() == "v0.4.2" and "finishing its release" in err


def test_a_bump_that_fails_release_check_is_named_but_refused_there(main):
    git, commit, decide, env, repo = main
    before = git("rev-parse", "HEAD")
    after = commit("fix: backwards", "0.4.0")
    status, out, _err = decide(before, after)
    assert status == 0 and out.strip() == "v0.4.0"
    git("tag", "v0.4.0", after)
    status, _out, err = run(RELEASE_CHECK, "v0.4.0", "main", cwd=repo, env=env)
    assert status == 1 and "release-check: R04 " in err


@pytest.mark.parametrize(
    ("after", "manifest", "rule"),
    [
        ("no-such-commit", None, "T01"),
        ("HEAD", {"name": "p"}, "T02"),
        ("HEAD", {"name": "p", "version": "next"}, "T02"),
    ],
)
def test_a_push_it_cannot_judge_fails_and_names_the_rule(main, after, manifest, rule):
    git, commit, decide, _env, _repo = main
    before = git("rev-parse", "HEAD")
    if manifest:
        commit("fix: break the manifest", manifest=manifest)
    status, out, err = decide(before, after)
    assert status == 1 and out == "" and err.startswith(f"release-tag: {rule} ") and len(err.splitlines()) == 1
