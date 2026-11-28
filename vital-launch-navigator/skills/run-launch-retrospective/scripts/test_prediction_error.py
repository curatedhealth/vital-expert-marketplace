import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import prediction_error as p  # noqa: E402

OK = {
    "limits": {"min_records": 3, "tolerance_pct": 20, "set_by": "Person A"},
    "records": [
        {"id": "R1", "predicted_mid": 110, "actual": 100},
        {"id": "R2", "predicted_mid": 50, "actual": 50},
        {"id": "R3", "predicted_mid": 80, "actual": 100},
    ],
}


def test_median_ape():
    out, findings = p.compute(OK)
    assert findings == []
    assert out["per_record_ape_pct"] == {"R1": 10.0, "R2": 0.0, "R3": 20.0}
    assert out["median_ape_pct"] == 10.0
    assert out["outside_tolerance"] == []


def test_tolerance_is_strictly_greater_than():
    d = copy.deepcopy(OK); d["records"][2]["predicted_mid"] = 70
    out, _ = p.compute(d)
    assert out["outside_tolerance"] == ["R3"]


def test_open_and_zero_actual_are_gaps():
    d = copy.deepcopy(OK)
    d["records"].append({"id": "R4", "predicted_mid": 5, "actual": None})
    d["records"].append({"id": "R5", "predicted_mid": 5, "actual": 0})
    out, findings = p.compute(d)
    assert out["usable"] == 3
    assert any("R4" == w and "[GAP]" in m for w, m in findings)
    assert any("R5" == w and "undefined" in m for w, m in findings)


def test_below_minimum_reports_no_median():
    d = copy.deepcopy(OK); d["limits"]["min_records"] = 5
    out, findings = p.compute(d)
    assert out["median_ape_pct"] is None and any("below the team's minimum" in m for _, m in findings)


def test_interval_hit_rate_and_confidence():
    d = copy.deepcopy(OK)
    for r, (lo, hi) in zip(d["records"], [(100, 120), (40, 45), (70, 90)]):
        r.update({"predicted_low": lo, "predicted_high": hi, "confidence_pct": 80})
    out, _ = p.compute(d)
    assert out["interval_hit_rate_pct"] == 33.3 and out["mean_stated_confidence_pct"] == 80.0


def test_refuses_without_limits_or_setter():
    d = copy.deepcopy(OK); d.pop("limits")
    with pytest.raises(ValueError):
        p.compute(d)
    d = copy.deepcopy(OK); d["limits"]["set_by"] = ""
    with pytest.raises(ValueError):
        p.compute(d)
    d = copy.deepcopy(OK); d["limits"]["tolerance_pct"] = None
    with pytest.raises(ValueError):
        p.compute(d)


def test_refuses_bad_confidence_and_duplicate_id():
    d = copy.deepcopy(OK); d["records"][0]["confidence_pct"] = 8
    p.compute(d)  # 8 percent is a valid percent
    d["records"][0]["confidence_pct"] = 180
    with pytest.raises(ValueError):
        p.compute(d)
    d = copy.deepcopy(OK); d["records"][1]["id"] = "R1"
    with pytest.raises(ValueError):
        p.compute(d)


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "i.json")
        json.dump(OK, open(f, "w"))
        assert subprocess.run([sys.executable, p.__file__, f], capture_output=True).returncode == 0
        gap = copy.deepcopy(OK); gap["records"][0]["actual"] = None; json.dump(gap, open(f, "w"))
        assert subprocess.run([sys.executable, p.__file__, f], capture_output=True).returncode == 1
        bad = copy.deepcopy(OK); bad.pop("limits"); json.dump(bad, open(f, "w"))
        assert subprocess.run([sys.executable, p.__file__, f], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps", "case3-refused"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                p.compute(doc)
            continue
        out, found = p.compute(doc)
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
        assert out["median_ape_pct"] == exp.get("median_ape_pct")
        if "outside_tolerance" in exp:
            assert out["outside_tolerance"] == exp["outside_tolerance"]
        if "interval_hit_rate_pct" in exp:
            assert out["interval_hit_rate_pct"] == exp["interval_hit_rate_pct"]
