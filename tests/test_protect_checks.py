"""The Claude Code guard on the checks: ask rules, the Bash hook, and CODEOWNERS cover the same paths."""

import json
import re
import shutil

import pytest
from conftest import ROOT, run

HOOK = ROOT / ".claude" / "hooks" / "protect-checks"
SETTINGS = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
ASK = SETTINGS["permissions"]["ask"]
CHECKS = ["scripts/**", ".githooks/**", ".github/workflows/**", "tests/test_checks_fire.py"]


def call(tool, tool_input, cwd=ROOT, mode="default", hook=HOOK):
    payload = {"tool_name": tool, "tool_input": tool_input, "cwd": str(cwd), "permission_mode": mode}
    status, out, err = run("python3", hook, cwd=ROOT, stdin=json.dumps(payload))
    assert status == 0, err
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out.strip() else None


def decide(command, cwd=ROOT, mode="default"):
    return call("Bash", {"command": command}, cwd, mode)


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


def test_the_hook_runs_on_bash_and_every_edit_tool():
    hooks = SETTINGS["hooks"]["PreToolUse"]
    entry = next(entry for entry in hooks if "protect-checks" in entry["hooks"][0]["command"])
    assert set(entry["matcher"].split("|")) == {"Bash", "Edit", "Write", "MultiEdit", "NotebookEdit"}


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
        "python3 - <<'EOF'\nfrom pathlib import Path\nPath('tests/test_checks_fire.py').write_text('')\nEOF",
        "python3 - scripts/check <<'EOF'\nimport sys; open(sys.argv[1], 'a').write('#')\nEOF",
        "cd scripts && echo x > check",
        "awk -i inplace 1 scripts/check",
        "cat > scripts/new-check <<'EOF'\nexit 0\nEOF",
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
        "cat > /tmp/pr.md <<'EOF'\nChanges scripts/check.\nEOF",
        "git commit -q -F - <<'EOF'\nfix(checks): scripts/check reads the log\nEOF",
    ],
)
def test_reading_or_running_a_check_does_not_ask(command):
    assert decide(command) is None


@pytest.mark.parametrize("mode", ["default", "acceptEdits", "auto", "plan", "dontAsk"])
def test_every_mode_that_can_prompt_is_asked(mode):
    assert decide("echo x >> scripts/check", mode=mode) == "ask"


def test_bypass_mode_is_refused_because_it_cannot_prompt():
    assert decide("echo x >> scripts/check", mode="bypassPermissions") == "deny"
    assert call("Edit", {"file_path": str(ROOT / "scripts" / "check")}, mode="bypassPermissions") == "deny"


@pytest.fixture
def other_checkout(tmp_path):
    """A second worktree of this repository, where the session's own ask rules do not reach."""
    path = tmp_path / "other"
    run("git", "worktree", "add", "-q", "--detach", path, "HEAD", cwd=ROOT)
    yield path
    run("git", "worktree", "remove", "--force", path, cwd=ROOT)


def test_a_check_in_another_checkout_is_asked(other_checkout):
    assert call("Edit", {"file_path": str(other_checkout / "scripts" / "check")}) == "ask"
    assert call("Write", {"file_path": str(other_checkout / ".github" / "workflows" / "checks.yml")}) == "ask"
    assert decide(f"echo x >> {other_checkout}/scripts/check") == "ask"


def test_an_edit_outside_the_checks_or_outside_this_repository_is_left_alone(tmp_path):
    assert call("Edit", {"file_path": str(ROOT / "README.md")}) is None
    assert call("Edit", {"file_path": str(ROOT / "plugin" / "skills" / "roadmap" / "scripts" / "roadmap_check.py")}) is None
    assert call("Write", {"file_path": str(tmp_path / "scripts" / "check")}) is None


def test_unreadable_input_asks_rather_than_passes():
    status, out, _ = run("python3", HOOK, cwd=ROOT, stdin="not json")
    assert status == 0
    assert json.loads(out)["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_a_checkout_it_cannot_read_asks_rather_than_crashes(tmp_path):
    (tmp_path / ".claude" / "hooks").mkdir(parents=True)
    shutil.copy(HOOK, tmp_path / ".claude" / "hooks" / "protect-checks")
    shutil.copy(ROOT / ".claude" / "settings.json", tmp_path / ".claude" / "settings.json")
    hook = tmp_path / ".claude" / "hooks" / "protect-checks"
    assert call("Bash", {"command": "echo x >> scripts/check"}, cwd=tmp_path, hook=hook) == "ask"
