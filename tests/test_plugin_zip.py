"""scripts/plugin-zip, run in a throwaway git repository holding a copy of what install-unit reads, so a commit or a
stray file there never touches this checkout."""

import shutil
import subprocess
import sys
import zipfile

import pytest
from conftest import ROOT, run


def git(repo, *arguments):
    subprocess.run(["git", "-C", str(repo), *arguments], capture_output=True, text=True, check=True)


@pytest.fixture
def repo(repo_copy):
    (repo_copy / "scripts").mkdir()
    for name in ("plugin-zip", "install-unit"):
        shutil.copy2(ROOT / "scripts" / name, repo_copy / "scripts" / name)
    git(repo_copy, "init", "-q")
    git(repo_copy, "add", "-A")
    git(repo_copy, "-c", "user.name=test", "-c", "user.email=test@example.test", "commit", "-q", "-m", "copy")
    return repo_copy


def shipped(repo):
    _status, out, _err = run(sys.executable, repo / "scripts" / "install-unit", repo)
    return sorted(line.removeprefix("install-unit: ships plugin/") for line in out.splitlines() if line.startswith("install-unit: ships plugin/"))


def test_without_apply_nothing_is_written(repo):
    status, out, err = run(sys.executable, repo / "scripts" / "plugin-zip", "--out", repo / "p.zip")
    assert status == 0, err
    assert not (repo / "p.zip").exists() and "would write" in out and ".claude-plugin/plugin.json" in out and "Nothing written" in out


def test_the_zip_holds_exactly_what_install_unit_ships_with_the_manifest_at_its_root(repo):
    status, out, err = run(sys.executable, repo / "scripts" / "plugin-zip", "--apply", "--out", repo / "p.zip")
    assert status == 0, err
    with zipfile.ZipFile(repo / "p.zip") as archive:
        names = sorted(name for name in archive.namelist() if not name.endswith("/"))
        assert archive.read(".claude-plugin/plugin.json") == (repo / "plugin" / ".claude-plugin" / "plugin.json").read_bytes()
    assert names == shipped(repo) and "wrote" in out


@pytest.mark.parametrize("change", ["edit", "untracked"])
def test_an_uncommitted_change_in_the_plugin_folder_is_refused(repo, change):
    if change == "edit":
        (repo / "plugin" / "LICENSE").write_text("changed", encoding="utf-8")
    else:
        (repo / "plugin" / "skills" / "roadmap" / "references" / "new.md").write_text("x", encoding="utf-8")
    status, _out, err = run(sys.executable, repo / "scripts" / "plugin-zip", "--apply", "--out", repo / "p.zip")
    assert status == 1 and "uncommitted" in err and not (repo / "p.zip").exists()


def test_a_committed_file_install_unit_refuses_stops_the_zip(repo):
    (repo / "plugin" / "notes.txt").write_text("x", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "-c", "user.name=test", "-c", "user.email=test@example.test", "commit", "-q", "-m", "stray")
    status, _out, err = run(sys.executable, repo / "scripts" / "plugin-zip", "--apply", "--out", repo / "p.zip")
    assert status == 2 and "install-unit" in err and not (repo / "p.zip").exists()
