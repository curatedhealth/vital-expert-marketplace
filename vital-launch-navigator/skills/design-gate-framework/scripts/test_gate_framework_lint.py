import json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import gate_framework_lint as g  # noqa: E402

OK = {"sponsor": "Person A", "calendar": "not yet set", "gates": [{"id": "GA", "decision": "Choose direction", "decider": "Person B", "escalation_to": "Sponsor",
      "criteria": [{"text": "The value tree has finance-agreed driver logic", "owner": "Person C", "evidence": ["tree v1"], "bar": "agreed in writing", "bar_set_by": "Person B"}]}]}


def test_clean_framework_has_no_findings():
    assert g.lint(OK) == []


def test_missing_fields_are_gaps_not_filled():
    doc = json.loads(json.dumps(OK)); c = doc["gates"][0]["criteria"][0]
    c.pop("bar"); c.pop("bar_set_by"); c["owner"] = ""; c["evidence"] = []
    f = dict(g.lint(doc))
    assert "bar: [GAP]" in f.values().__iter__().__next__() or any("bar: [GAP]" in m for _, m in g.lint(doc))
    assert any("owner: [GAP]" in m for _, m in g.lint(doc)) and any("evidence list: [GAP]" in m for _, m in g.lint(doc))


def test_bar_without_setter_is_refused():
    doc = json.loads(json.dumps(OK)); doc["gates"][0]["criteria"][0].pop("bar_set_by")
    with pytest.raises(ValueError):
        g.lint(doc)


def test_group_decider_is_flagged():
    doc = json.loads(json.dumps(OK)); doc["gates"][0]["decider"] = "Steering committee"
    assert any("one named person" in m for _, m in g.lint(doc))


def test_activity_language_is_flagged():
    doc = json.loads(json.dumps(OK)); doc["gates"][0]["criteria"][0]["text"] = "Evidence plan approved"
    assert any("activity" in m for _, m in g.lint(doc))


def test_missing_sponsor_and_bad_calendar():
    doc = json.loads(json.dumps(OK)); doc["sponsor"] = ""; doc["calendar"] = [{"gate": "ZZ", "milestone": "m"}]
    msgs = [m for _, m in g.lint(doc)]
    assert any("sponsor: [GAP]" in m for m in msgs) and any("unknown gate" in m for m in msgs)


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "f.json"); json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, g.__file__, p], capture_output=True).returncode == 0
        bad = json.loads(json.dumps(OK)); bad["gates"][0]["criteria"][0].pop("bar_set_by"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, g.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        found = g.lint(doc)
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
