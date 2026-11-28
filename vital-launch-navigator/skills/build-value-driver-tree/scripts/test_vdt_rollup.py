import json, os, subprocess, sys, tempfile, copy
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import vdt_rollup as v  # noqa: E402

OK = {"value_target": {"name": "Target A", "unit": "USD"}, "strategy_lead": "Person A", "finance_owner": "Person B",
      "leaves": [
          {"id": "L1", "dimension": "D1", "lever": "access", "name": "Covered share", "owner": "Person C", "baseline": 10, "target": 20,
           "unit_impact": 100, "low": 15, "high": 25, "source": "owner note 1", "evidence_class": "V"},
          {"id": "L2", "dimension": "D1", "lever": "access", "name": "Time to coverage", "owner": "Person D", "baseline": 0, "target": 4,
           "unit_impact": 50, "low": 2, "high": 6, "source": "owner note 2", "evidence_class": "V"},
          {"id": "L3", "dimension": "D2", "lever": "uptake", "name": "Share", "owner": "Person E", "baseline": 1, "target": 3,
           "unit_impact": 400, "low": 2, "high": 4, "source": "owner note 3", "evidence_class": "V"}]}


def test_rollup_arithmetic():
    r = v.analyze(OK)
    assert r["branches"]["D1"]["impact"] == 1000 + 200
    assert r["branches"]["D1"]["impact_low"] == 500 + 100 and r["branches"]["D1"]["impact_high"] == 1500 + 300
    assert r["branches"]["D2"]["impact"] == 800
    assert r["gaps"] == []


def test_swing_ranking_and_summary():
    r = v.analyze(OK)
    assert [q["id"] for q in r["swing_ranking"]] == ["L1", "L3", "L2"]
    assert r["swing_ranking"][0]["swing"] == 1000
    assert r["summary"].startswith("3 leaves quantified of 3; largest swing: L1")
    assert "people decide priority" in r["summary"]


def test_missing_impact_is_gap_not_estimated():
    d = copy.deepcopy(OK); d["leaves"][1].pop("unit_impact")
    r = v.analyze(d)
    assert r["quantified"] == 2 and r["total"] == 3
    assert any("impact: [GAP]" in m and "unit_impact" in m for _, m in r["gaps"])
    assert "D1" in r["branches"] and r["branches"]["D1"]["impact"] == 1000


def test_missing_source_owner_and_signers_are_gaps():
    d = copy.deepcopy(OK); d["leaves"][0]["source"] = ""; d["leaves"][2]["owner"] = None; d["finance_owner"] = None
    msgs = [m for _, m in v.analyze(d)["gaps"]]
    assert "source: [GAP]" in msgs and "owner: [GAP]" in msgs
    assert any(m.startswith("finance_owner: [GAP]") for m in msgs)


def test_refuses_without_ranges():
    d = copy.deepcopy(OK); d["leaves"][0].pop("low")
    with pytest.raises(ValueError):
        v.analyze(d)
    d2 = copy.deepcopy(OK)
    for l in d2["leaves"]:
        l.pop("unit_impact")
    with pytest.raises(ValueError):
        v.analyze(d2)


def test_refuses_priority_or_score_fields():
    for key in ("priority", "score", "weight"):
        d = copy.deepcopy(OK); d["leaves"][0][key] = 5
        with pytest.raises(ValueError):
            v.analyze(d)


def test_refuses_bad_numbers_and_inverted_range():
    d = copy.deepcopy(OK); d["leaves"][0]["target"] = "twenty"
    with pytest.raises(ValueError):
        v.analyze(d)
    d = copy.deepcopy(OK); d["leaves"][0]["low"], d["leaves"][0]["high"] = 25, 15
    with pytest.raises(ValueError):
        v.analyze(d)
    d = copy.deepcopy(OK); d["leaves"][0]["id"] = "L2"
    with pytest.raises(ValueError):
        v.analyze(d)


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "t.json")
        json.dump(OK, open(p, "w")); assert subprocess.run([sys.executable, v.__file__, p], capture_output=True).returncode == 0
        gap = copy.deepcopy(OK); gap["leaves"][1].pop("baseline"); json.dump(gap, open(p, "w"))
        assert subprocess.run([sys.executable, v.__file__, p], capture_output=True).returncode == 1
        bad = copy.deepcopy(OK); bad["leaves"][0].pop("high"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, v.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in sorted(f[:-5] for f in os.listdir(base) if f.startswith("case") and f.endswith(".json") and ".expected" not in f):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                v.analyze(doc)
            continue
        r = v.analyze(doc)
        assert (1 if r["gaps"] else 0) == exp["exit"]
        assert r["quantified"] == exp["quantified"] and r["total"] == exp["total"]
        assert r["swing_ranking"][0]["id"] == exp["top_swing_id"]
        for k, val in exp["branch_impact"].items():
            assert abs(r["branches"][k]["impact"] - val) < 1e-9
