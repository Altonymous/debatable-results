"""What the repository-move scripts (repo-move, history-scan, secrets-copy, publish) share."""

import json
import os
import re
import subprocess
from pathlib import Path

NAME = re.compile(r"^[\w.-]+/[\w.-]+$")


class Refusal(Exception):
    def __init__(self, rule, message):
        super().__init__(message)
        self.rule = rule


def gh(*arguments, stdin=None, allow_failure=False):
    """Runs gh. A value that must not show up in a process list goes in stdin, never in the arguments."""
    done = subprocess.run(["gh", *arguments], input=stdin, capture_output=True, text=True, check=False)
    if done.returncode != 0 and not allow_failure:
        raise Refusal("M02", f"gh {' '.join(arguments[:3])} failed: {done.stderr.strip() or done.stdout.strip()}")
    return done if allow_failure else done.stdout


def gh_pages(path):
    out = gh("api", "--paginate", "--slurp", path)
    try:
        return [item for page in json.loads(out) for item in page]
    except (ValueError, TypeError) as error:
        raise Refusal("M02", f"gh api {path} returned something that is not a list of pages: {error}") from error


def git(*arguments, cwd=None):
    done = subprocess.run(["git", *arguments], cwd=cwd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise Refusal("M02", f"git {' '.join(arguments[:2])} failed: {done.stderr.strip()}")
    return done.stdout


def repo_exists(repo):
    """True only for a repository that has this name now: GitHub answers an old name with the renamed repository."""
    done = gh("api", f"repos/{repo}", "--jq", ".full_name", allow_failure=True)
    return done.returncode == 0 and done.stdout.strip().lower() == repo.lower()


def checkout_root():
    return Path(git("rev-parse", "--show-toplevel").strip())


def private_terms(root):
    """The lines of the private list, found the way scripts/private-scan finds it."""
    if os.environ.get("PRIVATE_TERMS"):
        text = os.environ["PRIVATE_TERMS"]
    else:
        common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=root).strip())
        name = common.parent.name
        config = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
        path = Path(os.environ.get("PRIVATE_TERMS_FILE") or Path(config) / "private-terms" / name)
        if not path.is_file():
            raise Refusal("M03", f"no list of private terms found (set PRIVATE_TERMS or create {path})")
        text = path.read_text(encoding="utf-8")
    terms = [line for line in text.splitlines() if line.strip()]
    if not terms:
        raise Refusal("M03", "the list of private terms is empty")
    return terms


def secrets_used(root):
    """Every repository secret the workflows read, except the token GitHub supplies itself."""
    found = set()
    for path in sorted((root / ".github" / "workflows").glob("*.yml")):
        found.update(re.findall(r"secrets\.([A-Za-z_][A-Za-z0-9_]*)", path.read_text(encoding="utf-8")))
    return sorted(found - {"GITHUB_TOKEN"})


def pull_request_checks(root):
    """The job names of every workflow that runs on each push to a pull request, the checks a merge should wait for.

    A workflow whose pull_request trigger leaves out synchronize (text-scan) never reports on a newer commit, so
    requiring it would block the merge of any pull request pushed to after it was opened.
    """
    names = []
    for path in sorted((root / ".github" / "workflows").glob("*.yml")):
        text = path.read_text(encoding="utf-8")
        trigger = re.search(r"(?m)^  pull_request:\s*\n(?:    types: \[([^\]]*)\])?", text)
        if trigger and (trigger.group(1) is None or "synchronize" in trigger.group(1)):
            names += re.findall(r"(?m)^    name: (\S+)\s*$", text)
    return names
