"""Decision records, requirements and issue forms keep the shape their templates set."""

import re
import sys

import pytest
from conftest import ROOT, run

DECISIONS = ROOT / "docs" / "decisions"
RECORDS = sorted(DECISIONS.glob("[0-9][0-9][0-9][0-9]-*.md"))
# Options considered is left out: 0004 predates the template, and a record is replaced, never edited.
REQUIRED = ["Context", "Choice", "What was given up"]


def headings(path):
    return re.findall(r"^## (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)


def test_the_template_has_every_required_heading_in_order():
    found = headings(DECISIONS / "TEMPLATE.md")
    assert [h for h in found if h in REQUIRED] == REQUIRED


@pytest.mark.parametrize("record", RECORDS, ids=lambda path: path.name)
def test_each_decision_record_follows_the_template(record):
    text = record.read_text(encoding="utf-8")
    number = record.name[:4]
    assert re.match(rf"# {number} \S", text), "the title starts with '# ' and the record's own number"
    assert re.search(r"^Date: \d{4}-\d{2}-\d{2}$", text, re.MULTILINE), "a 'Date: YYYY-MM-DD' line"
    assert [h for h in headings(record) if h in REQUIRED] == REQUIRED, f"headings in order: {', '.join(REQUIRED)}"


def test_decision_numbers_run_from_0001_without_gaps():
    assert [int(path.name[:4]) for path in RECORDS] == list(range(1, len(RECORDS) + 1))


def test_requirement_numbers_run_from_r1_without_gaps_or_repeats():
    text = (ROOT / "docs" / "requirements" / "README.md").read_text(encoding="utf-8")
    numbers = [int(n) for n in re.findall(r"^## R(\d+)$", text, re.MULTILINE)]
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
