"""Requirements and issue forms keep the shape their templates set."""

import re
import sys

import pytest
from conftest import REQUIREMENTS, ROOT, run


def test_requirement_numbers_run_from_r1_without_gaps_or_repeats():
    numbers = sorted(int(n) for n in re.findall(r"^## R(\d+)$", REQUIREMENTS, re.MULTILINE))
    assert numbers == list(range(1, len(numbers) + 1))


def test_every_issue_form_requires_each_field():
    forms = sorted((ROOT / ".github" / "ISSUE_TEMPLATE").glob("*.yml"))
    forms = [form for form in forms if form.name != "config.yml"]
    assert forms
    for form in forms:
        text = form.read_text(encoding="utf-8")
        assert re.search(r"^labels: \[\w[\w-]*\]$", text, re.MULTILINE), f"{form.name} sets its label"
        fields = re.findall(r"^      label: (.+)$", text, re.MULTILINE)
        assert len(fields) >= 2 and text.count("required: true") == len(fields), f"{form.name}: every field required"


GAP = "## What is not enforced or tested\n\nX.\n\n## What could go wrong\n\nY.\n\n## Done when\n\nZ.\n"


@pytest.mark.parametrize(
    ("body", "status"),
    [
        (GAP, 0),
        (GAP.replace("## ", "### "), 0),
        (GAP.replace("Y.", "_No response_"), 1),
        (GAP.replace("## Done when", "## Finished when"), 1),
        ("Something is broken.", 1),
    ],
)
def test_an_issue_must_follow_one_form(body, status):
    actual, _out, _err = run(sys.executable, ROOT / "scripts" / "issue-body", stdin=body)
    assert actual == status


def test_throwaway_fault_for_issue_13():
    assert 1 == 2
