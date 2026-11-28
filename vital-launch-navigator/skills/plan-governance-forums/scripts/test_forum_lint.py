import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import forum_lint as f  # noqa: E402

OK = {"frequency_set_by": "Person A", "forums": [
    {"id": "F1", "purpose": "Decide on gate outcomes", "authority": "decide", "decider": "Person B", "owner": "Person C", "members": ["Person B", "Person D"],
     "inputs": ["gate pack"], "outputs": ["decision record"], "frequency": "as the team set", "escalation_to": "Person A"},
    {"id": "F2", "purpose": "Share regional learning", "authority": "advise", "owner": "Person E", "members": ["Person F"],
     "inputs": ["regional notes"], "outputs": ["learning list"], "frequency": "as the team set", "escalation_to": "Person B"}]}


def test_clean():
    assert f.lint(OK) == []


def test_refuses_frequency_without_setter():
    d = copy.deepcopy(OK); d["frequency_set_by"] = ""
    with pytest.raises(ValueError):
        f.lint(d)


def test_placeholder_frequency_is_gap_not_refusal():
    d = copy.deepcopy(OK); d["frequency_set_by"] = ""
    for x in d["forums"]: x["frequency"] = "[team sets]"
    assert all("frequency: [GAP]" in m for _, m in f.lint(d))


def test_missing_authority_fields_and_group_decider():
    d = copy.deepcopy(OK); d["forums"][0]["decider"] = "Steering committee"; d["forums"][1]["inputs"] = []
    m = [x for _, x in f.lint(d)]
    assert any("not a group" in x for x in m) and any("inputs: [GAP]" in x for x in m)


def test_decide_without_decider():
    d = copy.deepcopy(OK); d["forums"][0].pop("decider")
    assert any("decider: [GAP]" in x for _, x in f.lint(d))


def test_duplicate_remit():
    d = copy.deepcopy(OK); d["forums"][1]["purpose"] = "decide on gate outcomes."
    assert any("same remit" in x for _, x in f.lint(d))


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "f.json"); json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, f.__file__, p], capture_output=True).returncode == 0
        bad = copy.deepcopy(OK); bad["frequency_set_by"] = ""; json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, f.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        found = f.lint(json.load(open(os.path.join(base, case + ".json"))))
        assert len(found) == exp["findings"] and (1 if found else 0) == exp["exit"]
