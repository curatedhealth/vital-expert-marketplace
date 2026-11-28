import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import erosion_apply as e  # noqa: E402

OK = {"asset": "Brand X", "unit": "units", "brand_lead": "Person B", "legal_confirmed_by": "Person L",
      "baseline": [{"period": p, "value": 100} for p in ("Y1", "Y2", "Y3", "Y4")],
      "loe_period": "Y3", "loe_stated_by": "Person L",
      "curves": [{"name": "Analog A", "chosen_by": "Person B", "source": "file v1", "retained": [0.8, 0.5]}]}


def doc():
    return copy.deepcopy(OK)


def test_erosion_values():
    r = e.compute(doc())[0]
    assert dict(r["series"]) == {"Y1": 100, "Y2": 100, "Y3": 80, "Y4": 50}
    assert abs(r["value_lost"] - 70) < 1e-9 and abs(r["total_covered"] - 330) < 1e-9 and r["gap_periods"] == []


def test_clean_has_no_findings():
    assert e.lint(doc()) == []


def test_curve_shorter_than_series_is_gap_not_extrapolated():
    d = doc(); d["loe_period"] = "Y2"
    r = e.compute(d)[0]
    assert r["gap_periods"] == ["Y4"] and dict(r["series"])["Y4"] is None
    assert abs(r["total_covered"] - (100 + 80 + 50)) < 1e-9
    assert any("[GAP]" in m and "Y4" in m for _, m in e.lint(d))


def test_two_curves_side_by_side():
    d = doc(); d["curves"].append({"name": "Analog B", "chosen_by": "Person B", "source": "file v2", "retained": [0.9, 0.9]})
    r = e.compute(d)
    assert len(r) == 2 and r[1]["value_lost"] < r[0]["value_lost"]


@pytest.mark.parametrize("mut", [
    lambda d: d.update(baseline=[]),
    lambda d: d["baseline"][0].update(value=-1),
    lambda d: d["baseline"][1].update(period="Y1"),
    lambda d: d.update(loe_period=""),
    lambda d: d.update(loe_period="Z9"),
    lambda d: d.update(loe_stated_by=""),
    lambda d: d.update(curves=[]),
    lambda d: d["curves"][0].update(chosen_by=""),
    lambda d: d["curves"][0].update(retained=[1.2]),
    lambda d: d["curves"][0].update(retained=[]),
])
def test_refusals(mut):
    d = doc(); mut(d)
    with pytest.raises(ValueError):
        e.compute(d)


def test_gaps_listed():
    d = doc(); d["brand_lead"] = ""; d["legal_confirmed_by"] = ""; d["curves"][0]["source"] = ""
    m = [x for _, x in e.lint(d)]
    assert any("brand_lead: [GAP]" in x for x in m) and any("legal_confirmed_by: [GAP]" in x for x in m) and any("source: [GAP]" in x for x in m)


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "i.json")
        json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, e.__file__, p], capture_output=True).returncode == 0
        g = doc(); g["brand_lead"] = ""; json.dump(g, open(p, "w"))
        assert subprocess.run([sys.executable, e.__file__, p], capture_output=True).returncode == 1
        b = doc(); b["loe_stated_by"] = ""; json.dump(b, open(p, "w"))
        assert subprocess.run([sys.executable, e.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        d = json.load(open(os.path.join(base, case + ".json")))
        found = e.lint(d)
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
        assert abs(e.compute(d)[0]["value_lost"] - exp["value_lost_first_curve"]) < 1e-9
