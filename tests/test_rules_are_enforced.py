"""Every rule in a coach's own requirements file is enforced: by a gate in its readiness script, or, for model
behaviour no script can judge, by being in that coach's BEHAVIOUR_RULES, where scripts/behaviour-cases B08 requires a
behaviour case for it. The list is read from that script, so wording in a rule cannot excuse it from both."""

import importlib.machinery
import importlib.util
import re

import pytest
from conftest import ROOT, SKILLS


def load(path, name):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


BEHAVIOUR_RULES = load(ROOT / "scripts" / "behaviour-cases", "behaviour_cases").BEHAVIOUR_RULES
COACHES = sorted(path.name for path in SKILLS.iterdir() if path.is_dir())


@pytest.mark.parametrize("coach", COACHES)
def test_every_rule_of_a_coach_has_a_gate_or_a_required_behaviour_case(coach):
    own = set(re.findall(r"^## (R\d+)$", (ROOT / "docs" / "requirements" / f"{coach}.md").read_text(encoding="utf-8"), re.MULTILINE))
    (script,) = (SKILLS / coach / "scripts").glob("*_check.py")
    module = load(script, script.stem)
    gated = {gate[1] for name, table in vars(module).items() if name.endswith("_GATES") for gate in table}
    behaviour = set(BEHAVIOUR_RULES.get(coach) or ())
    assert not own - gated - behaviour, f"{coach}: rules with neither a gate nor a required behaviour case: {sorted(own - gated - behaviour)}"
