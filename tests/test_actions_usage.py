"""scripts/actions-usage reports the month's Actions spend against the limit, and only ever reads."""

import json
import os

import pytest
from conftest import ROOT, run

SCRIPT = ROOT / "scripts" / "actions-usage"


def billing_gh(tmp_path, net_minutes, fail=False):
    """A gh that answers three GET paths and refuses anything else, so a write could never pass unnoticed."""
    summary = {
        "usageItems": [
            {
                "product": "Actions",
                "sku": "actions_linux",
                "grossQuantity": 2000 + net_minutes,
                "discountQuantity": 2000,
                "netQuantity": net_minutes,
                "netAmount": net_minutes * 0.006,
                "pricePerUnit": 0.006,
            }
        ]
    }
    usage = {"usageItems": [{"product": "actions", "unitType": "Minutes", "quantity": 2000 + net_minutes, "repositoryName": "r"}]}
    answers = {"user": {"login": "someone"}, "summary": summary, "usage": usage}
    script = (
        "import sys, json\n"
        f"answers = {json.dumps(answers)!r}\n"
        f"if {fail!r} or len(sys.argv) != 3 or sys.argv[1] != 'api':\n    sys.exit(1)\n"
        "path = sys.argv[2]\n"
        "key = 'user' if path == 'user' else 'summary' if '/usage/summary?' in path else 'usage' if '/usage?' in path else None\n"
        "if key is None:\n    sys.exit(1)\n"
        "print(json.dumps(json.loads(answers)[key]))\n"
    )
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "gh").write_text(f"#!/usr/bin/env python3\n{script}", encoding="utf-8")
    (bin_dir / "gh").chmod(0o755)
    return {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}


@pytest.mark.parametrize(("net_minutes", "status"), [(0, 0), (1000, 0), (1334, 1), (2000, 1)])
def test_the_report_warns_once_spending_reaches_eighty_percent_of_the_limit(tmp_path, net_minutes, status):
    actual, out, _err = run(SCRIPT, env=billing_gh(tmp_path, net_minutes))
    assert actual == status
    assert f"{net_minutes} billed" in out and "of the $10.00 limit" in out


def test_the_limit_can_be_set(tmp_path):
    status, out, _err = run(SCRIPT, "--limit", "100", env=billing_gh(tmp_path, 2000))
    assert status == 0 and "$12.00 of the $100.00 limit" in out


def test_an_unreadable_usage_fails_closed(tmp_path):
    status, out, err = run(SCRIPT, env=billing_gh(tmp_path, 0, fail=True))
    assert status == 2 and out == "" and "could not read" in err
