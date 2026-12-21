"""Shared paths and helpers. The readiness script is imported from where it ships, never copied."""

import copy
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugin" / "skills"
ROADMAP = SKILLS / "roadmap"
ROADMAP_SCRIPT = ROADMAP / "scripts" / "roadmap_check.py"
TASK_BRIEF = SKILLS / "task-brief"
TASK_BRIEF_SCRIPT = TASK_BRIEF / "scripts" / "task_brief_check.py"
HOME_INDEX_SCRIPT = ROOT / "plugin" / "scripts" / "home_index.py"
REQUIREMENTS = "\n".join(path.read_text(encoding="utf-8") for path in sorted((ROOT / "docs" / "requirements").glob("*.md")))

sys.dont_write_bytecode = True  # a cache file inside the plugin folder would ship with it
sys.path[:0] = [str(ROADMAP_SCRIPT.parent), str(TASK_BRIEF_SCRIPT.parent)]


def load_home_index():
    """The plugin-level home index script, imported from where it ships."""
    spec = importlib.util.spec_from_file_location("home_index", HOME_INDEX_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def ready():
    """A fresh copy of the example roadmap, which passes every gate."""
    return copy.deepcopy(json.loads((ROADMAP / "assets" / "example-roadmap.json").read_text(encoding="utf-8")))


@pytest.fixture
def ready_brief():
    """A fresh copy of the example task brief, which passes every gate."""
    return copy.deepcopy(json.loads((TASK_BRIEF / "assets" / "example-brief.json").read_text(encoding="utf-8")))


@pytest.fixture
def repo_copy(tmp_path):
    """A copy of what the structure and install-unit checks read, safe to break."""
    for part in (".claude-plugin", "plugin"):
        shutil.copytree(ROOT / part, tmp_path / part, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
    return tmp_path


def added_by(fault, *command):
    """Runs a check before and after a fault, and returns its exit status after with only the output lines the fault
    added. A fault already in the real tree is in both runs, so it fails that check's own step and no fault test."""
    _status, out_before, err_before = run(*command)
    fault()
    status, out, err = run(*command)
    return status, _new_lines(out, out_before), _new_lines(err, err_before)


def _new_lines(after, before):
    seen = set(before.splitlines())
    return "".join(f"{line}\n" for line in after.splitlines() if line not in seen)


def passing_on_the_real_tree(*command):
    """Runs a content check on the real tree and returns its output, for tests of what a pass says."""
    status, out, err = run(*command)
    if status:
        pytest.skip(f"the real tree fails this check, and its own step names the fault:\n{err}")
    return out


def run(*command, cwd=None, env=None, stdin=None):
    """Runs a program and returns (exit status, stdout, stderr). Tests assert on the exit status first."""
    done = subprocess.run([str(part) for part in command], cwd=cwd, env=env, input=stdin, capture_output=True, text=True, check=False)
    return done.returncode, done.stdout, done.stderr
