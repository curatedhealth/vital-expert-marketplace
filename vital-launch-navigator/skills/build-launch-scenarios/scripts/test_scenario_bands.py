import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import scenario_bands as s  # noqa: E402

OK = {"asset": "Asset X", "output_unit": "units", "formula": "a * b", "decider": "Person B", "finance_owner": "Person C",
      "drivers": {"a": {"low": 10, "base": 20, "high": 30, "owner": "Person D", "range_set_by": "Person D", "source": "note 1"},
                  "b": {"low": 2, "base": 3, "high": 4, "owner": "Person E", "range_set_by": "Person E", "source": "note 2"}},
      "scenarios": [{"name": "S1", "driver_values": {"a": 10, "b": 3}, "trigger": "event one", "move": "move one", "move_kind": "reactive", "move_owner": "Person F"}]}


def doc():
    return copy.deepcopy(OK)


def test_envelope_and_tornado_values():
    r = s.compute(doc())
    assert r["envelope"] == {"low": 20, "base": 60, "high": 120}
    assert [t["driver"] for t in r["tornado"]] == ["a", "b"]
    assert r["tornado"][0]["swing"] == 60 and r["tornado"][1]["swing"] == 40
    assert r["scenarios"][0]["value"] == 30


def test_clean_input_has_no_findings():
    assert s.lint(doc()) == []


def test_sum_formula_and_tie_order_is_by_name():
    d = doc(); d["formula"] = "a + b"
    d["drivers"]["a"].update(low=1, base=2, high=3); d["drivers"]["b"].update(low=1, base=2, high=3)
    d["scenarios"][0]["driver_values"] = {"a": 1, "b": 1}
    r = s.compute(d)
    assert [t["driver"] for t in r["tornado"]] == ["a", "b"]
    assert r["envelope"] == {"low": 2, "base": 4, "high": 6}


@pytest.mark.parametrize("mut", [
    lambda d: d["drivers"]["a"].pop("low"),
    lambda d: d["drivers"]["a"].update(base=None),
    lambda d: d["drivers"]["a"].update(low=25),
    lambda d: d["drivers"]["a"].pop("range_set_by"),
    lambda d: d.update(formula=""),
    lambda d: d.update(formula="a * zzz"),
    lambda d: d.update(formula="__import__('os')"),
    lambda d: d["scenarios"][0]["driver_values"].pop("b"),
    lambda d: d.update(drivers={}),
])
def test_refusals(mut):
    d = doc(); mut(d)
    with pytest.raises(ValueError):
        s.compute(d)


def test_missing_range_is_not_defaulted():
    d = doc(); d["drivers"]["b"].pop("high")
    with pytest.raises(ValueError) as e:
        s.lint(d)
    assert "no default" in str(e.value)


def test_trigger_without_move_and_move_without_trigger_are_flagged():
    d = doc(); d["scenarios"][0]["move"] = ""
    assert any("a trigger with no move" in m for _, m in s.lint(d))
    d = doc(); d["scenarios"][0]["trigger"] = ""
    assert any("a move with no trigger" in m for _, m in s.lint(d))


def test_gaps_are_listed():
    d = doc(); d["drivers"]["a"]["source"] = ""; d["decider"] = ""; d["finance_owner"] = ""
    m = [x for _, x in s.lint(d)]
    assert any("source: [GAP]" in x for x in m) and any("decider: [GAP]" in x for x in m) and any("finance_owner: [GAP]" in x for x in m)


def test_no_scenarios_is_a_gap():
    d = doc(); d["scenarios"] = []
    assert any("scenarios: [GAP]" in m for _, m in s.lint(d))


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "i.json")
        json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, s.__file__, p], capture_output=True).returncode == 0
        bad = doc(); bad["scenarios"][0]["move"] = ""; json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, s.__file__, p], capture_output=True).returncode == 1
        worse = doc(); worse["drivers"]["a"].pop("range_set_by"); json.dump(worse, open(p, "w"))
        assert subprocess.run([sys.executable, s.__file__, p], capture_output=True).returncode == 2
        assert subprocess.run([sys.executable, s.__file__], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        d = json.load(open(os.path.join(base, case + ".json")))
        found = s.lint(d)
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
        if "envelope" in exp:
            r = s.compute(d)
            assert r["envelope"] == exp["envelope"]
            assert [t["driver"] for t in r["tornado"]] == exp["tornado_order"]
