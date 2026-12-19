"""The Claude Code guard on the checks: ask rules, the Bash hook, and CODEOWNERS cover the same paths."""

import json
import re

import pytest
from conftest import ROOT, run

HOOK = ROOT / ".claude" / "hooks" / "protect-checks"
SETTINGS = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
ASK = SETTINGS["permissions"]["ask"]
CHECKS = ["scripts/**", ".githooks/**", ".github/workflows/**", "tests/test_checks_fire.py"]


def decide(command, cwd=ROOT):
    status, out, err = run("python3", HOOK, cwd=ROOT, stdin=json.dumps({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(cwd)}))
    assert status == 0, err
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out.strip() else None


def test_every_check_and_the_guard_itself_is_an_ask_rule():
    for path in CHECKS + [".claude/settings.json", ".claude/hooks/**", ".github/CODEOWNERS", "tests/test_protect_checks.py"]:
        assert f"Edit(/{path})" in ASK


def test_checks_are_asked_not_denied_so_the_owner_can_approve():
    denied = " ".join(SETTINGS["permissions"]["deny"])
    for path in CHECKS:
        assert path.split("/")[0] not in denied


def test_codeowners_lists_every_ask_path():
    owned = {line.split()[0].strip("/") for line in (ROOT / ".github" / "CODEOWNERS").read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")}
    for rule in ASK:
        assert re.fullmatch(r"Edit\(/(.+?)\)", rule).group(1).removesuffix("**").strip("/") in owned


def test_the_hook_runs_on_bash():
    hooks = SETTINGS["hooks"]["PreToolUse"]
    assert any(entry["matcher"] == "Bash" and "protect-checks" in entry["hooks"][0]["command"] for entry in hooks)


@pytest.mark.parametrize(
    "command",
    [
        "echo '# probe' >> scripts/check",
        "printf x > ./scripts/check",
        "echo x 2>&1 >.githooks/pre-push",
        "sed -i 's/exit 1/exit 0/' scripts/check",
        "python3 -c \"open('scripts/check','a').write('#')\"",
        "cp /dev/null tests/test_checks_fire.py",
        "rm -rf .github/workflows",
        "git checkout main -- scripts/pr-body",
        "cat new > .claude/settings.json",
        "tee -a .claude/hooks/protect-checks < /dev/null",
        "ruff format scripts/",
    ],
)
def test_a_write_to_a_check_asks(command):
    assert decide(command) == "ask"


def test_a_write_from_inside_a_protected_folder_asks():
    assert decide("sed -i 's/a/b/' check", cwd=ROOT / "scripts") == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "scripts/check",
        "scripts/check > /tmp/out.txt 2>&1",
        "cat scripts/check",
        "git diff scripts/",
        "python3 -m pytest -q tests/test_checks_fire.py",
        "ruff format --check scripts/",
        "echo hi > README.md",
        "sed -i 's/a/b/' docs/requirements/x.md",
        "python3 -c \"open('plugin/skills/x/scripts/a.py','w')\"",
    ],
)
def test_reading_or_running_a_check_does_not_ask(command):
    assert decide(command) is None


def test_unreadable_input_asks_rather_than_passes():
    status, out, _ = run("python3", HOOK, cwd=ROOT, stdin="not json")
    assert status == 0
    assert json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "ask"
