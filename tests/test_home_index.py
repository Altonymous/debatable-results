"""The home index (plugin/scripts/home_index.py): which indexes hold, which rule each broken one fails, and its exit status."""

import copy
import json
import re
import sys

import pytest
from conftest import HOME_INDEX_SCRIPT, load_home_index, run

SCRIPT = HOME_INDEX_SCRIPT

hi = load_home_index()

GOOD = {
    "index_version": 1,
    "home_artifact_id": "0b6c1f0e-5d2a-4c39-9d7e-2f1a8b3c4d5e",
    "documents": [
        {"coach": "roadmap", "title": "Sign-in, first half of 2027", "save_file": "roadmap.save.json", "page": "https://claude.ai/artifact/abc", "updated": "2026-12-20"},
        {"coach": "task-brief", "title": "Sign in from an email link", "save_file": "brief-sign-in-link.save.json", "page": "brief.md", "updated": "2026-12-19"},
    ],
}


def rules(index):
    return sorted({rule for rule, _message in hi.problems(index)})


def broken(change):
    index = copy.deepcopy(GOOD)
    change(index)
    return index


def test_a_full_index_and_the_template_hold():
    assert hi.problems(GOOD) == []
    assert hi.problems(hi.template()) == []


@pytest.mark.parametrize(
    ("change", "rule"),
    [
        (lambda i: i.pop("home_artifact_id"), "I01"),
        (lambda i: i.update(extra=1), "I01"),
        (lambda i: i.update(index_version=2), "I02"),
        (lambda i: i.update(index_version=True), "I02"),
        (lambda i: i.update(home_artifact_id="has spaces"), "I03"),
        (lambda i: i.update(home_artifact_id=None), "I03"),
        (lambda i: i.update(documents={}), "I04"),
        (lambda i: i["documents"][0].pop("page"), "I04"),
        (lambda i: i["documents"][0].update(stage="Shu"), "I04"),
        (lambda i: i["documents"].append("roadmap.save.json"), "I04"),
        (lambda i: i["documents"][0].update(coach="sprint"), "I05"),
        (lambda i: i["documents"][0].update(coach="prd"), "I05"),
        (lambda i: i["documents"][0].update(title="  "), "I06"),
        (lambda i: i["documents"][0].update(save_file="roadmap.json"), "I07"),
        (lambda i: i["documents"][0].update(save_file="drafts/roadmap.save.json"), "I07"),
        (lambda i: i["documents"][1].update(save_file="roadmap.save.json"), "I07"),
        (lambda i: i["documents"][0].update(page="http://example.com/page"), "I08"),
        (lambda i: i["documents"][0].update(page="../other/brief.md"), "I08"),
        (lambda i: i["documents"][0].update(page="/home/someone/brief.md"), "I08"),
        (lambda i: i["documents"][0].update(page="https://"), "I08"),
        (lambda i: i["documents"][0].update(page="javascript:alert(1)"), "I08"),
        (lambda i: i["documents"][0].update(page="data:text/html,x"), "I08"),
        (lambda i: i["documents"][0].update(updated="2026-02-30"), "I09"),
        (lambda i: i["documents"][0].update(updated="20 December"), "I09"),
    ],
)
def test_each_broken_index_fails_its_rule_alone(change, rule):
    assert rules(broken(change)) == [rule]


def test_the_docstring_lists_rules_i01_to_i09():
    documented = sorted(set(re.findall(r"^  (I\d\d) ", hi.__doc__, flags=re.MULTILINE)))
    assert documented == [f"I{n:02d}" for n in range(1, 10)]


def test_the_exit_status_says_holds_broken_or_unreadable(tmp_path):
    path = tmp_path / "home.index.json"
    path.write_text(json.dumps(GOOD), encoding="utf-8")
    status, out, _ = run(sys.executable, SCRIPT, "check", path)
    assert status == 0 and "2 document(s)" in out
    path.write_text(json.dumps(broken(lambda i: i.update(index_version=2))), encoding="utf-8")
    status, out, _ = run(sys.executable, SCRIPT, "check", path)
    assert status == 1 and out.startswith("home-index: I02")
    path.write_text("[]", encoding="utf-8")
    assert run(sys.executable, SCRIPT, "check", path)[0] == 2
    path.write_text("{not json", encoding="utf-8")
    assert run(sys.executable, SCRIPT, "check", path)[0] == 2
    assert run(sys.executable, SCRIPT, "check", tmp_path / "missing.json")[0] == 2
    assert run(sys.executable, SCRIPT)[0] == 2


def test_the_template_command_prints_an_index_that_holds():
    status, out, _ = run(sys.executable, SCRIPT, "template")
    assert status == 0 and hi.problems(json.loads(out)) == []
