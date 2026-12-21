"""Every project check fires on the fault it exists for, and on nothing else.

A gate that has never been seen to fire is not trusted. Each test breaks one rule in a throwaway copy, runs the real
check as a program, and reads its exit status and which rule it named.
"""

import importlib.machinery
import importlib.util
import json
import os
import re
import secrets
import shutil
import sys
from functools import partial

import pytest
from conftest import ROOT, added_by, passing_on_the_real_tree, run

CANARY = f"zqx{secrets.token_hex(6)}"  # new each run, so it can never also be in the real list


def rules_named(stderr, prefix):
    return sorted(set(re.findall(rf"^{prefix}: ([A-Z]\d\d) ", stderr, re.MULTILINE)))


def skill_in(copy):
    return copy / "plugin" / "skills" / "roadmap"


def rewrite(path, old, new):
    content = path.read_text(encoding="utf-8")
    assert old in content, f"{old!r} not found in {path.name}"
    path.write_text(content.replace(old, new, 1), encoding="utf-8")


# ---- skill-structure -----------------------------------------------------------------------------------------------


def break_s01(skill):
    (skill / "references" / "extra").mkdir()
    shutil.copy(skill / "SKILL.md", skill / "references" / "extra" / "SKILL.md")


def break_s06(skill):
    rewrite(skill / "SKILL.md", "## Before starting", "See `references/missing-page.md`.\n\n## Before starting")


def break_s09(skill):
    rewrite(skill / "scripts" / "roadmap_check.py", "import argparse\n", "import argparse\nimport urllib.request\n")


def break_s10(skill):
    (skill / "scripts" / "roadmap_check.py").rename(skill / "scripts" / "roadmap.py")
    manifest = skill / "SKILL.md"
    manifest.write_text(manifest.read_text(encoding="utf-8").replace("roadmap_check.py", "roadmap.py"), encoding="utf-8")


STRUCTURE_FAULTS = {
    "S01": break_s01,
    "S02": lambda skill: rewrite(skill / "SKILL.md", "---\nname:", "---\nauthor: someone\nname:"),
    "S03": lambda skill: rewrite(skill / "SKILL.md", "name: roadmap", "name: Roadmap_Coach"),
    "S04": lambda skill: rewrite(skill / "SKILL.md", 'description: "Coaches', 'description: "<b>Coaches'),
    "S05": lambda skill: (skill / "SKILL.md").write_text((skill / "SKILL.md").read_text(encoding="utf-8") + "filler\n" * 501, encoding="utf-8"),
    "S06": break_s06,
    "S07": lambda skill: (skill / "references" / "orphan.md").write_text("# Never mentioned\n", encoding="utf-8"),
    "S08": lambda skill: rewrite(skill / "SKILL.md", "## Before starting", "Files are kept in /home/someone/roadmaps.\n\n## Before starting"),
    "S09": break_s09,
    "S10": break_s10,
}


def test_the_real_skill_is_well_formed():
    assert "well formed" in passing_on_the_real_tree(sys.executable, ROOT / "scripts" / "skill-structure")


@pytest.mark.parametrize("rule", sorted(STRUCTURE_FAULTS))
def test_each_structure_rule_fires_alone_on_its_own_fault(rule, repo_copy):
    status, _out, err = added_by(partial(STRUCTURE_FAULTS[rule], skill_in(repo_copy)), sys.executable, ROOT / "scripts" / "skill-structure", repo_copy / "plugin")
    assert status == 1 and rules_named(err, "skill-structure") == [rule]


def test_every_structure_rule_in_the_script_has_a_fault_that_proves_it():
    listed = re.findall(r"^  (S\d\d)  ", (ROOT / "scripts" / "skill-structure").read_text(encoding="utf-8"), re.MULTILINE)
    assert listed == sorted(STRUCTURE_FAULTS)


# ---- requirement-scope ---------------------------------------------------------------------------------------------


@pytest.fixture
def scope_copy(repo_copy):
    shutil.copytree(ROOT / "docs" / "requirements", repo_copy / "docs" / "requirements")
    return repo_copy


def append(path, text):
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


def recite_g01(repo, number):
    # Any number, not only the real R11, so a citation fault the tree already has at G01 does not stop this one.
    script = skill_in(repo) / "scripts" / "roadmap_check.py"
    content, count = re.subn(r'\("G01", "R\d+"', f'("G01", "{number}"', script.read_text(encoding="utf-8"), count=1)
    assert count == 1, "G01's citation not found"
    script.write_text(content, encoding="utf-8")


SCOPE_FAULTS = {
    "C01": lambda repo: append(repo / "docs" / "requirements" / "plugin.md", "\n## R5\n\nTwice.\n"),
    "C02": lambda repo: append(repo / "docs" / "requirements" / "README.md", "\n## R999\n\nNo scope.\n"),
    "C03": lambda repo: (repo / "plugin" / "skills" / "retro").mkdir(),
    "C04": lambda repo: recite_g01(repo, "R999"),
    "C05": lambda repo: recite_g01(repo, "R19"),
}


def test_the_real_citations_are_in_scope():
    assert "every citation in scope" in passing_on_the_real_tree(sys.executable, ROOT / "scripts" / "requirement-scope")


@pytest.mark.parametrize("rule", sorted(SCOPE_FAULTS))
def test_each_scope_rule_fires_alone_on_its_own_fault(rule, scope_copy):
    status, _out, err = added_by(partial(SCOPE_FAULTS[rule], scope_copy), sys.executable, ROOT / "scripts" / "requirement-scope", scope_copy)
    assert status == 1 and rules_named(err, "requirement-scope") == [rule]


def test_every_scope_rule_in_the_script_has_a_fault_that_proves_it():
    listed = re.findall(r"^  (C\d\d)  ", (ROOT / "scripts" / "requirement-scope").read_text(encoding="utf-8"), re.MULTILINE)
    assert listed == sorted(SCOPE_FAULTS)


def test_the_scope_check_has_nothing_to_check_without_requirements(tmp_path):
    status, _out, err = run(sys.executable, ROOT / "scripts" / "requirement-scope", tmp_path)
    assert status == 2 and "no requirements found" in err


# ---- install-unit --------------------------------------------------------------------------------------------------


def edit_json(path, change):
    value = json.loads(path.read_text(encoding="utf-8"))
    change(value)
    path.write_text(json.dumps(value), encoding="utf-8")


INSTALL_FAULTS = {
    "U01": lambda copy: edit_json(copy / ".claude-plugin" / "marketplace.json", lambda m: m.pop("owner")),
    "U02": lambda copy: edit_json(copy / ".claude-plugin" / "marketplace.json", lambda m: m["plugins"][0].update(source="../plugin")),
    "U03": lambda copy: edit_json(copy / "plugin" / ".claude-plugin" / "plugin.json", lambda p: p.update(version="one")),
    "U04": lambda copy: (copy / "plugin" / "notes-from-outside.txt").write_text("not part of the skill\n", encoding="utf-8"),
    "U05": lambda copy: os.symlink(copy / ".claude-plugin" / "marketplace.json", skill_in(copy) / "assets" / "linked.json"),
}


def test_the_real_install_unit_passes_and_lists_what_ships():
    out = passing_on_the_real_tree(sys.executable, ROOT / "scripts" / "install-unit")
    shipped = re.findall(r"^install-unit: ships (.+)$", out, re.MULTILINE)
    assert "plugin/.claude-plugin/plugin.json" in shipped
    assert all(path.startswith("plugin/") for path in shipped) and re.search(r"^install-unit: digest [0-9a-f]{64}$", out, re.MULTILINE)


def test_the_plugin_ships_the_repository_licence_unchanged():
    assert (ROOT / "plugin" / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()
    out = passing_on_the_real_tree(sys.executable, ROOT / "scripts" / "install-unit")
    assert "plugin/LICENSE" in re.findall(r"^install-unit: ships (.+)$", out, re.MULTILINE)


def test_a_licence_anywhere_but_the_plugin_root_does_not_ship(repo_copy):
    second = skill_in(repo_copy) / "LICENSE"
    status, _out, err = added_by(partial(second.write_text, "a second licence\n", encoding="utf-8"), sys.executable, ROOT / "scripts" / "install-unit", repo_copy)
    assert status == 1 and rules_named(err, "install-unit") == ["U04"]


def test_the_roadmap_page_template_ships_from_the_skills_assets_folder():
    status, out, _err = run(sys.executable, ROOT / "scripts" / "install-unit")
    assert status == 0 and "plugin/skills/roadmap/assets/roadmap-template.html" in re.findall(r"^install-unit: ships (.+)$", out, re.MULTILINE)


@pytest.mark.parametrize(
    "place",
    ["notes.html", "skills/roadmap/page.html", "skills/roadmap/references/page.html", "skills/roadmap/scripts/page.html", "skills/roadmap/assets/pages/page.html"],
)
def test_an_html_file_anywhere_but_a_skills_assets_folder_does_not_ship(place, repo_copy):
    page = repo_copy / "plugin" / place
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text("<!DOCTYPE html>\n", encoding="utf-8")
    status, _out, err = run(sys.executable, ROOT / "scripts" / "install-unit", repo_copy)
    assert status == 1 and rules_named(err, "install-unit") == ["U04"] and "ships only as a page template" in err


@pytest.mark.parametrize("rule", sorted(INSTALL_FAULTS))
def test_each_install_rule_fires_alone_on_its_own_fault(rule, repo_copy):
    status, _out, err = added_by(partial(INSTALL_FAULTS[rule], repo_copy), sys.executable, ROOT / "scripts" / "install-unit", repo_copy)
    assert status == 1 and rules_named(err, "install-unit") == [rule]


def test_every_install_rule_in_the_script_has_a_fault_that_proves_it():
    listed = re.findall(r"^  (U\d\d)  ", (ROOT / "scripts" / "install-unit").read_text(encoding="utf-8"), re.MULTILINE)
    assert listed == sorted(INSTALL_FAULTS)


def install_unit():
    loader = importlib.machinery.SourceFileLoader("install_unit", str(ROOT / "scripts" / "install-unit"))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    loader.exec_module(module)
    return module


def test_the_digest_depends_on_contents_and_not_on_when_or_where_the_files_were_written(repo_copy, tmp_path_factory):
    # The digest is computed straight from the script's functions, so a fault in the real tree, which makes the
    # program refuse to print one, does not fail this test as well.
    unit = install_unit()

    def digest(root):
        return unit.digest(root, unit.check(root)[1])

    original = digest(ROOT)
    assert digest(repo_copy) == original, "a fresh copy with new timestamps must give the same digest"
    for path in (repo_copy / "plugin").rglob("*"):
        os.utime(path, (0, 0))
    assert digest(repo_copy) == original
    rewrite(skill_in(repo_copy) / "references" / "roadmap-file.md", "One JSON object.", "One JSON object")
    assert digest(repo_copy) != original


# ---- harness -------------------------------------------------------------------------------------------------------


def test_the_harness_passes_on_the_real_cases():
    assert "every gate fires alone" in passing_on_the_real_tree(sys.executable, ROOT / "harness" / "run")


def test_the_harness_fails_when_a_case_expects_the_wrong_verdict(tmp_path):
    cases = tmp_path / "cases"
    shutil.copytree(ROOT / "harness" / "cases", cases)
    wrong = next(cases.glob("roadmap/*-no-review-date.json"))
    fault = partial(edit_json, wrong, lambda case: case["expect"].update(exit=0, roadmap=[]))
    status, out, _err = added_by(fault, sys.executable, ROOT / "harness" / "run", cases)
    assert status == 1 and re.findall(r"^MISMATCH (\S+):", out, re.MULTILINE) == [f"roadmap/{wrong.name}"]


@pytest.mark.parametrize(
    ("fault", "said"),
    [
        (lambda cases: shutil.rmtree(cases / "roadmap"), "harness: roadmap has no cases in"),
        (lambda cases: shutil.copytree(cases / "roadmap", cases / "retro"), "harness: retro has cases but is not a coach in plugin/skills"),
    ],
)
def test_the_harness_fails_unless_every_coach_and_only_a_coach_has_cases(fault, said, tmp_path):
    cases = tmp_path / "cases"
    shutil.copytree(ROOT / "harness" / "cases", cases)
    fault(cases)
    status, _out, err = run(sys.executable, ROOT / "harness" / "run", cases)
    assert status == 1 and said in err


def unproven_gates(cases):
    _status, out, err = run(sys.executable, ROOT / "harness" / "run", cases)
    listed = re.search(r"no case shows these gates failing alone: (.+)$", err, re.MULTILINE)
    return out, set(listed.group(1).split(", ")) if listed else set()


def test_the_harness_fails_when_a_gate_is_never_seen_to_fire_alone(tmp_path):
    cases = tmp_path / "cases"
    shutil.copytree(ROOT / "harness" / "cases", cases)
    # A case the real tree already gets wrong may still prove a gate its expect no longer names, so it is set aside.
    out, _unproven = unproven_gates(cases)
    for name in re.findall(r"^MISMATCH (\S+):", out, re.MULTILINE):
        (cases / name).unlink()
    _out, before = unproven_gates(cases)
    isolating = {}
    for path in cases.glob("roadmap/*.json"):
        expect = json.loads(path.read_text(encoding="utf-8"))["expect"]
        gates = expect.get("roadmap", []) + [gate for item in expect.get("items", {}).values() for gate in item]
        if len(gates) == 1 and gates[0] not in before:
            isolating.setdefault(gates[0], []).append(path)
    gate = sorted(isolating)[0]
    for path in isolating[gate]:
        path.unlink()
    _out, after = unproven_gates(cases)
    assert after - before == {gate}


# ---- private-scan and pr-rules, in throwaway git repositories -----------------------------------------------------


PRIVACY_VARIABLES = ("PRIVATE_TERMS", "PRIVATE_TERMS_FILE", "XDG_CONFIG_HOME")


@pytest.fixture
def stray_privacy_list(tmp_path, monkeypatch):
    stray = tmp_path / "stray-list"
    stray.write_text(f"{CANARY}\n", encoding="utf-8")
    monkeypatch.setenv("PRIVATE_TERMS_FILE", str(stray))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))


@pytest.fixture
def git_repo(tmp_path):
    inherited = {key: value for key, value in os.environ.items() if key not in PRIVACY_VARIABLES}
    env = {**inherited, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull, "PRIVATE_TERMS": CANARY, "HOME": str(tmp_path)}  # fmt: skip
    repo = tmp_path / "repo"
    (repo / "docs" / "requirements").mkdir(parents=True)
    (repo / "docs" / "requirements" / "README.md").write_text("# Requirements\n", encoding="utf-8")

    def git(*arguments):
        status, out, err = run("git", *arguments, cwd=repo, env=env)
        assert status == 0, err
        return out

    git("init", "-q", "-b", "main")
    git("add", ".")
    git("commit", "-q", "-m", "chore: start")
    git("checkout", "-q", "-b", "change")
    return repo, env, git


def test_the_privacy_scan_finds_a_private_term_and_says_only_where(git_repo):
    repo, env, git = git_repo
    status, out, _err = run(ROOT / "scripts" / "private-scan", cwd=repo, env=env)
    assert status == 0 and out.strip() == "private-scan: clean"
    (repo / "notes.md").write_text(f"first line\nsecond line mentions {CANARY.upper()} here\n", encoding="utf-8")
    git("add", "notes.md")
    status, out, err = run(ROOT / "scripts" / "private-scan", cwd=repo, env=env)
    assert status == 1 and "private-scan: private term at notes.md:2" in err
    assert CANARY not in (out + err).lower(), "the scan must never print the term it found"


def test_the_privacy_scan_reads_a_commit_message_from_stdin(git_repo):
    repo, env, _git = git_repo
    status, _out, err = run(ROOT / "scripts" / "private-scan", "--stdin", cwd=repo, env=env, stdin=f"fix: tidy\n\nfor {CANARY}\n")
    assert status == 1 and "input line 3" in err and CANARY not in err
    status, _out, _err = run(ROOT / "scripts" / "private-scan", "--stdin", cwd=repo, env=env, stdin="fix: tidy\n")
    assert status == 0


# Requesting the stray list first puts it in the environment the fixture inherits from, as a developer's shell would.
def test_the_privacy_scan_fails_closed_when_there_is_no_list(stray_privacy_list, git_repo):
    repo, env, _git = git_repo
    status, _out, err = run(ROOT / "scripts" / "private-scan", cwd=repo, env={**env, "PRIVATE_TERMS": ""})
    assert status == 2 and "no list of private terms found" in err


def test_the_privacy_scan_in_a_worktree_uses_the_main_checkouts_list(git_repo, tmp_path):
    repo, env, git = git_repo
    lists = tmp_path / ".config" / "private-terms"
    lists.mkdir(parents=True)
    (lists / repo.name).write_text(f"{CANARY}\n", encoding="utf-8")
    worktree = tmp_path / "unlike-the-main-checkout"
    git("worktree", "add", "-q", str(worktree))
    env = {**env, "PRIVATE_TERMS": ""}
    status, out, _err = run(ROOT / "scripts" / "private-scan", cwd=worktree, env=env)
    assert status == 0 and out.strip() == "private-scan: clean"
    status, _out, err = run(ROOT / "scripts" / "private-scan", "--stdin", cwd=worktree, env=env, stdin=f"fix: tidy\n\nfor {CANARY}\n")
    assert status == 1 and "input line 3" in err


@pytest.mark.parametrize(("term", "reason"), [("a(b", "not a valid extended regular expression"), ("x*", "matches an empty line"), ("REPO", "owner or name")])
def test_the_privacy_scan_refuses_a_term_that_cannot_work(git_repo, term, reason):
    repo, env, _git = git_repo
    status, _out, err = run(ROOT / "scripts" / "private-scan", cwd=repo, env={**env, "PRIVATE_TERMS": f"{CANARY}\n{term}"})
    assert status == 2 and "list line 2 " in err and reason in err and term not in err


def test_a_small_change_passes_the_pull_request_rules(git_repo):
    repo, env, git = git_repo
    (repo / "small.txt").write_text("line\n" * 400, encoding="utf-8")
    git("add", ".")
    git("commit", "-q", "-m", "feat: small")
    status, out, _err = run(ROOT / "scripts" / "pr-rules", "main", cwd=repo, env=env)
    assert status == 0 and out.strip() == "pr-rules: ok (400 changed lines)"


def test_a_change_over_the_size_limit_is_refused_unless_a_commit_says_why(git_repo):
    repo, env, git = git_repo
    (repo / "big.txt").write_text("line\n" * 401, encoding="utf-8")
    git("add", ".")
    git("commit", "-q", "-m", "feat: big")
    status, _out, err = run(ROOT / "scripts" / "pr-rules", "main", cwd=repo, env=env)
    assert status == 1 and err.startswith("pr-rules: size:")
    git("commit", "-q", "--amend", "-m", "feat: big\n\nLarge-change-reason: generated fixture")
    status, _out, _err = run(ROOT / "scripts" / "pr-rules", "main", cwd=repo, env=env)
    assert status == 0


# The reason sits in the newest commit, so it is the first thing git log prints. A matcher that stops at the first
# match closes the pipe while git log still has megabytes to write, and git log dies of SIGPIPE.
def test_the_size_reason_is_found_however_much_log_follows_it(git_repo, tmp_path):
    repo, env, git = git_repo
    message = tmp_path / "message"
    for number in range(3):
        message.write_text(f"feat: part {number}\n\n" + "a long commit message line\n" * 40_000, encoding="utf-8")
        (repo / f"part{number}.txt").write_text("line\n" * 200, encoding="utf-8")
        git("add", ".")
        git("commit", "-q", "-F", str(message))
    git("commit", "-q", "--allow-empty", "-m", "chore: say why\n\nLarge-change-reason: generated fixture")
    for _attempt in range(5):
        status, _out, err = run(ROOT / "scripts" / "pr-rules", "main", cwd=repo, env=env)
        assert status == 0, err


@pytest.mark.parametrize("criteria_file", ["docs/requirements/roadmap.md", "plugin/skills/any-skill/references/readiness-gates.md"])
def test_a_criteria_change_must_state_its_decision(criteria_file):
    body = NO_DECISION_BODY + "Requirement: R5\n"
    status, _out, err = run(ROOT / "scripts" / "pr-body", criteria_file, "harness/cases/roadmap/01-ready-example.json", stdin=body)
    assert status == 1 and rules_named(err, "pr-body") == ["P05"]


def test_the_pre_push_hook_refuses_main_and_allows_a_branch():
    hook = ROOT / ".githooks" / "pre-push"
    env = {key: value for key, value in os.environ.items() if key != "FIRST_COMMIT"}
    status, _out, err = run(hook, env=env, stdin="refs/heads/main abc refs/heads/main def\n")
    assert status == 1 and "open a pull request" in err
    status, _out, _err = run(hook, env=env, stdin="refs/heads/change abc refs/heads/change def\n")
    assert status == 0
    status, _out, _err = run(hook, env={**env, "FIRST_COMMIT": "1"}, stdin="refs/heads/main abc refs/heads/main def\n")
    assert status == 0


# ---- release-check and pr-label ------------------------------------------------------------------------------------


def set_version(repo, git, version, message):
    manifest = repo / "plugin" / ".claude-plugin" / "plugin.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text(json.dumps({"name": "p", "version": version}), encoding="utf-8")
    git("add", ".")
    git("commit", "-q", "-m", message)


def test_a_release_tag_must_match_the_manifest_be_on_main_and_move_forward(git_repo):
    repo, env, git = git_repo
    check = ROOT / "scripts" / "release-check"
    git("checkout", "-q", "main")
    set_version(repo, git, "0.2.0", "chore: release 0.2.0")
    git("tag", "v0.2.0")
    status, out, _err = run(check, "v0.2.0", "main", cwd=repo, env=env)
    assert status == 0 and out.strip() == "release-check: ok (v0.2.0)"
    for tag, rule in (("0.2.0", "R01"), ("v0.3.0", "R02")):
        if tag == "v0.3.0":
            git("tag", tag)
        status, _out, err = run(check, tag, "main", cwd=repo, env=env)
        assert status == 1 and f"release-check: {rule} " in err
    git("checkout", "-q", "change")
    set_version(repo, git, "0.4.0", "chore: unmerged")
    git("tag", "v0.4.0")
    status, _out, err = run(check, "v0.4.0", "main", cwd=repo, env=env)
    assert status == 1 and "release-check: R03 " in err
    git("checkout", "-q", "main")
    set_version(repo, git, "0.1.0", "chore: backwards")
    git("tag", "v0.1.0")
    status, _out, err = run(check, "v0.1.0", "main", cwd=repo, env=env)
    assert status == 1 and "release-check: R04 " in err


def test_a_release_tag_that_does_not_exist_is_refused_without_a_traceback(git_repo):
    repo, env, _git = git_repo
    status, out, err = run(ROOT / "scripts" / "release-check", "v9.9.9", "main", cwd=repo, env=env)
    assert status == 1 and out == ""
    assert err.startswith("release-check: R05 ") and "Traceback" not in err and len(err.splitlines()) == 1


@pytest.mark.parametrize(
    ("title", "label"),
    [
        ("feat: add a coach", "enhancement"),
        ("fix(scan): refuse x", "bug"),
        ("docs: credit", "documentation"),
        ("ci: cache", "maintenance"),
        ("feat!: rename", "breaking"),
    ],
)
def test_a_pull_request_title_maps_to_one_release_notes_label(title, label):
    status, out, _err = run(ROOT / "scripts" / "pr-label", title)
    assert status == 0 and out.strip() == label


@pytest.mark.parametrize("title", ["Update stuff", "wip: thing", "feat:no space"])
def test_a_pull_request_title_that_is_not_a_conventional_commit_is_refused(title):
    status, _out, err = run(ROOT / "scripts" / "pr-label", title)
    assert status == 1 and err.startswith("pr-label: ")


# ---- pr-body and the commit-msg hook -------------------------------------------------------------------------------

GOOD_BODY = """## What this changes

Adds a check.

Closes #37

## Why

Descriptions drifted.

## How it was checked

scripts/check: exit 0.

## Decisions

Decision: pr-body refuses a description that skips the template.
Enforced by: scripts/pr-body (static analysis)

- [x] Any changed readiness rule cites its requirement.
"""


NO_DECISION_BODY = GOOD_BODY.replace("Decision: pr-body refuses a description that skips the template.\nEnforced by: scripts/pr-body (static analysis)", "Decision: none")


@pytest.mark.parametrize(
    ("body", "rule"),
    [
        (GOOD_BODY.replace("## Why\n", ""), "P01"),
        (GOOD_BODY.replace("Descriptions drifted.", ""), "P02"),
        (GOOD_BODY.replace("Closes #37", "Related to the templates work."), "P03"),
    ],
)
def test_a_pull_request_description_must_follow_the_template(body, rule):
    status, out, _err = run(ROOT / "scripts" / "pr-body", "scripts/pr-body", stdin=GOOD_BODY)
    assert status == 0 and out.strip() == "pr-body: ok"
    status, _out, err = run(ROOT / "scripts" / "pr-body", stdin=body)
    assert status == 1 and rules_named(err, "pr-body") == [rule]


TEMPLATE_COMMENT = '<!-- One concern only. If you need the word "and" to describe it, split it. -->'


def test_template_guidance_left_in_a_description_is_caught_and_stripped_clean():
    body = GOOD_BODY.replace("Adds a check.", f"{TEMPLATE_COMMENT}\n\nAdds a check.")
    status, _out, err = run(ROOT / "scripts" / "pr-body", stdin=body)
    assert status == 1 and rules_named(err, "pr-body") == ["P07"]
    status, stripped, _err = run(ROOT / "scripts" / "pr-body", "--strip", stdin=body)
    assert status == 0 and stripped == GOOD_BODY
    assert run(ROOT / "scripts" / "pr-body", stdin=stripped)[0] == 0


def test_the_whole_template_strips_to_its_bare_headings():
    template = (ROOT / ".github" / "pull_request_template.md").read_text(encoding="utf-8")
    stripped = run(ROOT / "scripts" / "pr-body", "--strip", stdin=template)[1]
    assert "<!--" in template and "<!--" not in stripped and "## Decisions" in stripped


@pytest.mark.parametrize("quoted", ["Strips `<!-- x -->` text.", "Strips:\n\n```\n<!-- x -->\n```"])
def test_a_comment_quoted_as_code_is_kept_and_passes(quoted):
    body = GOOD_BODY.replace("Adds a check.", quoted)
    assert run(ROOT / "scripts" / "pr-body", stdin=body)[0] == 0
    assert run(ROOT / "scripts" / "pr-body", "--strip", stdin=body)[1] == body


@pytest.mark.parametrize("answer", ["No issue: a typo.", "Part of #37"])
def test_part_of_an_issue_or_no_issue_are_accepted_answers(answer):
    status, _out, _err = run(ROOT / "scripts" / "pr-body", stdin=GOOD_BODY.replace("Closes #37", answer))
    assert status == 0


@pytest.mark.parametrize(("subject", "status"), [("fix: tidy", 0), ("Merge branch 'main' into x", 0), ("tidy things", 1)])
def test_the_commit_msg_hook_wants_a_conventional_subject(tmp_path, subject, status):
    message = tmp_path / "MSG"
    message.write_text(f"{subject}\n\nbody\n", encoding="utf-8")
    actual, _out, _err = run(ROOT / ".githooks" / "commit-msg", message, cwd=ROOT, env={**os.environ, "PRIVATE_TERMS": CANARY})
    assert actual == status


# ---- text-sweep, against a fake gh ---------------------------------------------------------------------------------

FAKE_GH = """#!/usr/bin/env python3
import json, sys
path = sys.argv[-1].split("?")[0]
pages = {
    "repos/o/r/issues": [{"number": 1, "title": "clean", "body": None}, {"number": 2, "title": "pr", "body": "fine", "pull_request": {}}],
    "repos/o/r/issues/comments": [{"id": 10, "issue_url": "https://x/repos/o/r/issues/1", "body": "says CANARY"}],
    "repos/o/r/pulls/comments": [{"id": 20, "pull_request_url": "https://x/repos/o/r/pulls/2", "body": "fine"}],
    "repos/o/r/pulls/2/reviews": [{"id": 30, "body": "also CANARY"}],
}
if path not in pages:
    sys.exit(1)
print(json.dumps([pages[path]]))
"""


def fake_gh(tmp_path, word):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "gh").write_text(FAKE_GH.replace("CANARY", word), encoding="utf-8")
    (bin_dir / "gh").chmod(0o755)
    return {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "PRIVATE_TERMS": CANARY}


def test_the_text_sweep_names_every_place_a_term_hit_and_never_the_text(tmp_path):
    status, out, err = run(ROOT / "scripts" / "text-sweep", "o/r", env=fake_gh(tmp_path, CANARY))
    assert status == 1
    assert "private term in comment 10 on #1" in err and "private term in review 30 on #2" in err
    assert out.split() == ["text-sweep:", "hit", "#1", "text-sweep:", "hit", "#2"]
    assert CANARY not in (out + err).lower()


def test_the_text_sweep_is_clean_when_no_term_appears(tmp_path):
    status, out, _err = run(ROOT / "scripts" / "text-sweep", "o/r", env=fake_gh(tmp_path, "nothing private"))
    assert status == 0 and out.strip() == "text-sweep: clean"


def test_the_text_sweep_fails_closed_when_the_api_fails(tmp_path):
    status, _out, err = run(ROOT / "scripts" / "text-sweep", "other/repo", env=fake_gh(tmp_path, CANARY))
    assert status == 2 and "the GitHub API refused" in err


# ---- repo-settings, against a fake gh ------------------------------------------------------------------------------

GOOD_SETTINGS = {"squashMergeAllowed": True, "mergeCommitAllowed": False, "rebaseMergeAllowed": False, "deleteBranchOnMerge": True,
                 "squashMergeCommitTitle": "PR_TITLE", "squashMergeCommitMessage": "PR_BODY"}  # fmt: skip


def settings_gh(tmp_path, settings, **env):
    """A gh that answers the GraphQL query only, so the check cannot pass by reading the REST endpoint instead."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    answer = json.dumps({"data": {"repository": settings}})
    script = f"import sys\nif sys.argv[1:3] != ['api', 'graphql']:\n    sys.exit(1)\nprint({answer!r})\n"
    (bin_dir / "gh").write_text(f"#!/usr/bin/env python3\n{script}", encoding="utf-8")
    (bin_dir / "gh").chmod(0o755)
    base = {key: value for key, value in os.environ.items() if key not in ("GITHUB_ACTIONS", "GH_TOKEN")}
    return {**base, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", **env}


@pytest.mark.parametrize(
    ("change", "status"),
    [
        ({}, 0),
        ({"mergeCommitAllowed": True}, 1),
        ({"rebaseMergeAllowed": True}, 1),
        ({"deleteBranchOnMerge": False}, 1),
        ({"squashMergeCommitTitle": "COMMIT_OR_PR_TITLE"}, 1),
        ({"squashMergeCommitMessage": "BLANK"}, 1),
        ({"squashMergeAllowed": None}, 2),
    ],
)
def test_the_merge_settings_check_catches_drift_and_fails_closed(tmp_path, change, status):
    settings = {key: value for key, value in {**GOOD_SETTINGS, **change}.items() if value is not None}
    actual, _out, _err = run(ROOT / "scripts" / "repo-settings", "o/r", env=settings_gh(tmp_path, settings))
    assert actual == status


def test_hidden_merge_settings_fail_closed_rather_than_pass(tmp_path):
    hidden = dict.fromkeys(GOOD_SETTINGS)
    status, _out, err = run(ROOT / "scripts" / "repo-settings", "o/r", env=settings_gh(tmp_path, hidden))
    assert status == 2 and "REPO_SETTINGS_TOKEN" in err


def test_in_ci_a_missing_token_secret_fails_closed_and_says_what_to_create(tmp_path):
    env = settings_gh(tmp_path, GOOD_SETTINGS, GITHUB_ACTIONS="true", GH_TOKEN="")
    status, out, err = run(ROOT / "scripts" / "repo-settings", "o/r", env=env)
    assert status == 2 and out == ""
    assert "REPO_SETTINGS_TOKEN secret is not set" in err and "fine-grained personal access token" in err


def test_in_ci_the_settings_check_reads_with_the_token_secret():
    workflow = (ROOT / ".github" / "workflows" / "repo-settings.yml").read_text(encoding="utf-8")
    assert "GH_TOKEN: ${{ secrets.REPO_SETTINGS_TOKEN }}" in workflow
    assert "github.token" not in workflow


@pytest.mark.parametrize(
    ("body", "changed", "rule"),
    [
        (GOOD_BODY.replace("Decision: pr-body refuses a description that skips the template.", "Decision: none"), ["scripts/pr-body"], "P05"),
        (GOOD_BODY, ["scripts/check"], "P05"),
        (GOOD_BODY.replace("(static analysis)", "(vibes)"), ["scripts/pr-body"], "P05"),
        (GOOD_BODY.replace("(static analysis)", "(prose)"), ["scripts/pr-body"], "P06"),
    ],
)
def test_a_changed_check_names_what_enforces_it_and_at_which_layer(body, changed, rule):
    status, _out, err = run(ROOT / "scripts" / "pr-body", *changed, stdin=body)
    assert status == 1 and rules_named(err, "pr-body") == [rule]


def test_a_costly_layer_passes_when_it_says_why_nothing_cheaper_holds_it():
    body = GOOD_BODY.replace("(static analysis)", "(human review)\nWhy not lower: taste in naming cannot be checked.")
    assert run(ROOT / "scripts" / "pr-body", "scripts/pr-body", stdin=body)[0] == 0


def test_a_change_to_no_rule_may_say_decision_none():
    assert run(ROOT / "scripts" / "pr-body", "README.md", stdin=NO_DECISION_BODY)[0] == 0


# The old template's ticked box stays in GOOD_BODY: descriptions written to it before P04 retired must still pass.
OLD_TEMPLATE_BODY = GOOD_BODY
NEW_TEMPLATE_BODY = GOOD_BODY.replace("\n- [x] Any changed readiness rule cites its requirement.\n", "")
GATES = "plugin/skills/roadmap/references/readiness-gates.md"
SCRIPT = "plugin/skills/roadmap/scripts/roadmap_check.py"
CASE = "harness/cases/roadmap/05-no-review-date.json"
CITED = GOOD_BODY.replace("(static analysis)\n", "(static analysis)\nRequirement: R5, R12\n")


@pytest.mark.parametrize("body", [OLD_TEMPLATE_BODY, NEW_TEMPLATE_BODY, NEW_TEMPLATE_BODY.replace("- [x]", "- [ ]")])
def test_a_change_to_no_readiness_rule_needs_no_box_and_no_citation(body):
    assert run(ROOT / "scripts" / "pr-body", "scripts/pr-body", stdin=body)[0] == 0


@pytest.mark.parametrize(
    ("body", "changed"),
    [(CITED, [SCRIPT, "scripts/pr-body", CASE]), (CITED, [GATES, "scripts/pr-body", CASE]), (CITED, ["docs/requirements/roadmap.md", "scripts/pr-body"])],
)
def test_a_readiness_change_that_cites_its_requirement_and_has_a_case_passes(body, changed):
    status, out, _err = run(ROOT / "scripts" / "pr-body", *changed, stdin=body)
    assert status == 0 and out.strip() == "pr-body: ok"


@pytest.mark.parametrize(
    ("body", "changed", "rule"),
    [
        (GOOD_BODY, [SCRIPT, "scripts/pr-body", CASE], "P08"),
        (GOOD_BODY, ["docs/requirements/roadmap.md", "scripts/pr-body"], "P08"),
        (CITED.replace("R12", "R999"), [GATES, "scripts/pr-body", CASE], "P08"),
        (CITED, [SCRIPT, "scripts/pr-body"], "P09"),
        (CITED, [GATES, "scripts/pr-body"], "P09"),
    ],
)
def test_a_readiness_change_must_cite_a_real_requirement_and_change_a_case(body, changed, rule):
    status, _out, err = run(ROOT / "scripts" / "pr-body", *changed, stdin=body)
    assert status == 1 and rules_named(err, "pr-body") == [rule]


def test_a_readiness_file_moved_unedited_needs_no_citation_and_no_case():
    changed = ["scripts/pr-body", "--unedited", SCRIPT, GATES, "docs/requirements/roadmap.md"]
    status, out, err = run(ROOT / "scripts" / "pr-body", *changed, stdin=GOOD_BODY)
    assert status == 0 and out.strip() == "pr-body: ok", err


@pytest.mark.parametrize(("edited", "rule"), [(SCRIPT, "P09"), ("docs/requirements/roadmap.md", "P08")])
def test_a_readiness_file_moved_with_an_edit_still_fires(edited, rule):
    body = CITED if rule == "P09" else GOOD_BODY
    changed = ["scripts/pr-body", edited, "--unedited", GATES]
    status, _out, err = run(ROOT / "scripts" / "pr-body", *changed, stdin=body)
    assert status == 1 and rules_named(err, "pr-body") == [rule]


def test_a_check_moved_unedited_still_states_its_decision():
    status, _out, err = run(ROOT / "scripts" / "pr-body", "--unedited", "scripts/pr-body", stdin=NO_DECISION_BODY)
    assert status == 1 and rules_named(err, "pr-body") == ["P05"]


@pytest.mark.parametrize("number", ["R1", "R5", "R19"])
def test_a_citation_is_found_in_whichever_scoped_file_holds_it(number):
    body = GOOD_BODY.replace("(static analysis)\n", f"(static analysis)\nRequirement: {number}\n")
    status, _out, err = run(ROOT / "scripts" / "pr-body", "docs/requirements/plugin.md", "scripts/pr-body", stdin=body)
    assert status == 0, err


# ---- version-check -------------------------------------------------------------------------------------------------


@pytest.fixture
def plugin_repo(git_repo):
    """A repository whose main holds the real plugin at 0.3.1, tagged v0.3.1, with the branch change checked out."""
    repo, env, git = git_repo
    git("checkout", "-q", "main")
    for part in (".claude-plugin", "plugin"):
        shutil.copytree(ROOT / part, repo / part, ignore=shutil.ignore_patterns("__pycache__"))
    edit_json(repo / "plugin" / ".claude-plugin" / "plugin.json", lambda m: m.update(version="0.3.1"))
    git("add", ".")
    git("commit", "-q", "-m", "chore: release 0.3.1")
    git("tag", "v0.3.1")
    git("checkout", "-q", "-B", "change")

    def commit(message, version=None, shipped=True):
        if shipped:
            append(skill_in(repo) / "SKILL.md", "\nOne more line.\n")
        else:
            append(repo / "docs" / "requirements" / "README.md", "\nOne more line.\n")
        if version:
            edit_json(repo / "plugin" / ".claude-plugin" / "plugin.json", lambda m: m.update(version=version))
        git("add", ".")
        git("commit", "-q", "-m", message)

    def check(*arguments, title=None, body=""):
        command = ("--pull-request", "main", title) if title else arguments
        return run(sys.executable, ROOT / "scripts" / "version-check", *command, cwd=repo, env=env, stdin=body)

    return git, commit, check


def merged(git, commit, message, version=None, shipped=True):
    git("checkout", "-q", "main")
    commit(message, version, shipped)
    git("checkout", "-q", "-B", "change")


@pytest.mark.parametrize(
    ("title", "body", "version", "shipped"),
    [
        ("fix(roadmap): ask again", "", "0.3.2", True),
        ("feat(roadmap): new question", "", "0.4.0", True),
        ("refactor(skills)!: rename", "", "0.4.0", True),
        ("fix: x", "Text.\n\nBREAKING CHANGE: the field is gone\n", "0.4.0", True),
        ("docs(roadmap): reword a page", "", "0.3.2", True),
        ("feat(ci): a new check", "", None, False),
        ("chore: tidy", "", None, False),
    ],
)
def test_a_pull_request_passes_with_the_version_its_title_calls_for(plugin_repo, title, body, version, shipped):
    _git, commit, check = plugin_repo
    commit("wip", version, shipped)
    status, out, err = check(title=title, body=body)
    assert status == 0 and out.startswith(f"version-check: ok ({version or '0.3.1'} after v0.3.1,"), err


def test_a_breaking_change_after_one_point_zero_raises_major(plugin_repo):
    git, commit, check = plugin_repo
    merged(git, commit, "feat!: go stable", "1.0.0")
    git("tag", "v1.0.0")
    git("checkout", "-q", "-B", "change")
    commit("wip", "2.0.0")
    status, _out, err = check(title="fix: drop a field", body="BREAKING-CHANGE: the field is gone\n")
    assert status == 0, err


def test_a_release_tag_passes_when_main_followed_the_rules(plugin_repo):
    git, commit, check = plugin_repo
    merged(git, commit, "ci: a check", shipped=False)
    merged(git, commit, "feat(roadmap): ask more", "0.4.0")
    merged(git, commit, "docs: readme", shipped=False)
    status, out, err = check("main")
    assert status == 0 and out.startswith("version-check: ok (0.4.0 after v0.3.1, commits checked: 3)"), err


def merged_twice_untagged(git, commit):
    merged(git, commit, "fix(roadmap): one", "0.3.2")
    commit("wip", "0.3.3")


VERSION_FAULTS = {
    "V01": lambda git, commit, check: (commit("wip"), check(title="fix(roadmap): ask again"))[1],
    "V02": lambda git, commit, check: (commit("wip", "0.3.2"), check(title="feat(roadmap): new question"))[1],
    "V03": lambda git, commit, check: (merged_twice_untagged(git, commit), check(title="fix(roadmap): two"))[1],
    "V04": lambda git, commit, check: (git("tag", "-d", "v0.3.1"), check(title="chore: tidy"))[1],
    "V05": lambda git, commit, check: check("no-such-ref"),
}


@pytest.mark.parametrize("rule", sorted(VERSION_FAULTS))
def test_each_version_rule_fires_alone_on_its_own_fault(rule, plugin_repo):
    status, out, err = VERSION_FAULTS[rule](*plugin_repo)
    assert status == 1 and out == "" and rules_named(err, "version-check") == [rule] and len(err.splitlines()) == 1, err
    assert "Traceback" not in err and "; " in err


def test_every_version_rule_in_the_script_has_a_fault_that_proves_it():
    listed = re.findall(r"^  (V\d\d)  ", (ROOT / "scripts" / "version-check").read_text(encoding="utf-8"), re.MULTILINE)
    assert listed == sorted(VERSION_FAULTS)


def test_a_version_raised_with_nothing_shipped_is_refused(plugin_repo):
    _git, commit, check = plugin_repo
    commit("wip", "0.3.2", shipped=False)
    status, _out, err = check(title="chore: bump")
    assert status == 1 and rules_named(err, "version-check") == ["V02"] and "set it to 0.3.1" in err


def test_ci_checks_the_version_on_every_pull_request_and_release_tag():
    workflows = ROOT / ".github" / "workflows"
    assert 'scripts/version-check --pull-request HEAD^1 "$title"' in (workflows / "pr-meta.yml").read_text(encoding="utf-8")
    release = (workflows / "release.yml").read_text(encoding="utf-8")
    assert 'scripts/release-tag "$BEFORE" "$GITHUB_SHA"' in release
    assert 'scripts/release-check "$TAG" origin/main' in release and 'scripts/version-check "$TAG"' in release


def test_ci_labels_an_open_issue_without_a_milestone_and_clears_it_once_one_is_set():
    workflow = (ROOT / ".github" / "workflows" / "issue-check.yml").read_text(encoding="utf-8")
    assert "types: [opened, edited, milestoned, demilestoned, assigned]" in workflow
    assert 'if [ "$STATE" = open ] && [ -z "$MILESTONE" ]' in workflow
    assert "--add-label needs-milestone" in workflow and "--remove-label needs-milestone" in workflow
    assert "MILESTONE: ${{ github.event.issue.milestone.title }}" in workflow
    assert "--add-label needs-template" in workflow


@pytest.mark.parametrize(
    ("workflow", "job", "commands"),
    [
        (
            "checks.yml",
            "checks",
            [
                "ruff check .",
                "ruff format --check .",
                "pytest",
                "harness/run",
                "scripts/behaviour-cases",
                "scripts/skill-structure",
                "scripts/requirement-scope",
                "scripts/install-unit",
                "scripts/private-scan",
                "scripts/private-scan --stdin",
                "scripts/pr-rules",
            ],
        ),
        ("pr-meta.yml", "pr-meta", ["scripts/pr-label", "scripts/pr-body --strip", 'scripts/pr-body "', "scripts/version-check"]),
        ("issue-check.yml", "issue-check", ["scripts/private-scan --stdin", "scripts/issue-body", "needs-milestone"]),
    ],
)
def test_ci_runs_each_check_as_a_step_that_still_runs_and_fails_after_another_failed(workflow, job, commands):
    text = (ROOT / ".github" / "workflows" / workflow).read_text(encoding="utf-8")
    assert re.findall(r"(?m)^  ([\w-]+):\s*$", text.split("\njobs:\n", 1)[1]) == [job]
    checks = [step for step in text.split("\n      - ")[1:] if step.startswith("name: ")]
    assert checks and all("if: ${{ !cancelled() && steps." in step for step in checks)
    for command in commands:
        assert any(command in step for step in checks), command


def test_ci_runs_every_local_check_in_the_same_order():
    # python3 locally, python in CI: the interpreter name differs, the program does not.
    def program(command):
        return re.sub(r"^python3? -m ", "", command.strip())

    local = [program(command) for command in re.findall(r"(?m)^run [\w-]+ (.+)$", (ROOT / "scripts" / "check").read_text(encoding="utf-8"))]
    ci = [program(command) for command in re.findall(r"(?m)^        run: (.+)$", workflow_text("checks.yml"))]
    assert [command for command in ci if command in local] == local


def workflow_text(name):
    return (ROOT / ".github" / "workflows" / name).read_text(encoding="utf-8")


def test_an_issue_event_or_comment_starts_one_job_that_scans_its_text_and_checks_the_issue():
    issue_check, text_scan = workflow_text("issue-check.yml"), workflow_text("text-scan.yml")
    assert "  issue_comment:\n    types: [created, edited]\n" in issue_check
    triggers = text_scan.split("\non:\n", 1)[1].split("\npermissions:", 1)[0]
    assert re.findall(r"(?m)^  (\w+):", triggers) == [
        "pull_request",
        "pull_request_review",
        "pull_request_review_comment",
        "schedule",
        "workflow_dispatch",
    ]
    scan = next(step for step in issue_check.split("\n      - ")[1:] if step.startswith("name: scan"))
    assert "github.event_name == 'issue_comment'" in scan and "github.event.action == 'edited'" in scan
    checks = [step for step in issue_check.split("\n      - ")[1:] if step.startswith("name: label")]
    assert len(checks) == 2 and all("github.event_name == 'issues'" in step for step in checks)


def test_a_private_repository_runs_issue_check_only_when_an_issue_is_assigned():
    issue_check = workflow_text("issue-check.yml")
    job = issue_check.split("\njobs:\n", 1)[1].split("\n    steps:\n", 1)[0]
    assert "github.event.repository.private == false || github.event.action == 'assigned'" in job
    scan = next(step for step in issue_check.split("\n      - ")[1:] if step.startswith("name: scan"))
    assert "github.event.action == 'assigned'" in scan
    group = issue_check.split("\nconcurrency:\n", 1)[1].split("\njobs:", 1)[0]
    assert "github.event.repository.private && github.event.action != 'assigned' && github.run_id || 'run'" in group


def test_a_text_scan_is_never_cancelled_and_each_comment_or_review_waits_in_its_own_group():
    for name, keys in (
        ("issue-check.yml", ["github.event.issue.number", "github.event.comment.id"]),
        ("text-scan.yml", ["github.event.pull_request.number", "github.event.comment.id", "github.event.review.id"]),
    ):
        text = workflow_text(name)
        assert not re.search(r"(?m)^\s*cancel-in-progress:", text), name
        group = text.split("\nconcurrency:\n", 1)[1].split("\njobs:", 1)[0]
        assert all(key in group for key in keys), name


def test_release_runs_only_on_a_tag_or_a_push_that_touches_the_file_holding_the_version():
    manifest = re.search(r'^manifest="([^"]+)"$', (ROOT / "scripts" / "release-tag").read_text(encoding="utf-8"), re.M)
    assert f"    paths: [{manifest.group(1)}]\n" in workflow_text("release.yml")
    assert '    tags: ["v*"]\n' in workflow_text("release.yml")


@pytest.mark.parametrize("name", ["checks.yml", "pr-meta.yml"])
def test_a_draft_skips_the_required_checks_and_marking_it_ready_runs_them(name):
    text = workflow_text(name)
    types = re.search(r"(?m)^  pull_request:\n    types: \[([^\]]*)\]", text).group(1).split(", ")
    assert "ready_for_review" in types and "synchronize" in types
    if name == "checks.yml":
        job = text.split("\njobs:\n", 1)[1].split("\n    steps:\n", 1)[0]
        assert "(github.event_name == 'pull_request' && !github.event.pull_request.draft)" in job
        assert "(github.event_name == 'push' && github.event.repository.private == false)" in job
    else:
        assert "    if: github.event_name != 'pull_request' || !github.event.pull_request.draft\n" in text


def test_the_text_scan_still_runs_on_a_draft():
    assert "draft" not in workflow_text("text-scan.yml")
