import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import reference_class as rc  # noqa: E402


def an(i, f, a, tp="year 1"):
    return {"id": i, "forecast": f, "actual": a, "timepoint": tp, "source": "analog note " + i}


OK = {"min_n": 4, "metric": "year-1 sales", "value": 100, "criteria_set_by": "Person A", "analogs_chosen_by": "Person B",
      "analogs": [an("a1", 100, 50), an("a2", 100, 80), an("a3", 100, 120), an("a4", 100, 150)]}


def test_distribution_and_position():
    out, f = rc.analyze(OK)
    assert f == [] and out["n"] == 4
    assert out["ratio"]["min"] == 0.5 and out["ratio"]["max"] == 1.5 and abs(out["ratio"]["median"] - 1.0) < 1e-9
    assert out["share_below_forecast_percent"] == 50.0
    assert out["value_percent_rank_among_analog_actuals"] == 50.0
    assert abs(out["error_percent"]["min"] + 50.0) < 1e-9


def test_percentile_interpolation():
    assert rc.pct([1, 2, 3, 4], 50) == 2.5
    assert rc.pct([1, 2, 3, 4], 0) == 1 and rc.pct([1, 2, 3, 4], 100) == 4
    assert rc.pct([7], 40) == 7


def test_team_levels_are_arithmetic_only():
    d = copy.deepcopy(OK); d["percentile_levels"] = [25, 75]
    out, _ = rc.analyze(d)
    assert set(out["ratio_at_team_levels"]) == {"25", "75"}
    assert "not a recommended adjustment" in out["level_note"]
    assert "ratio_at_team_levels" not in rc.analyze(OK)[0]


def test_refuses_without_minimum_or_too_few():
    d = copy.deepcopy(OK); d.pop("min_n")
    with pytest.raises(ValueError):
        rc.analyze(d)
    d = copy.deepcopy(OK); d["min_n"] = 5
    with pytest.raises(ValueError):
        rc.analyze(d)
    d = copy.deepcopy(OK); d["analogs"] = []; d["min_n"] = 1
    with pytest.raises(ValueError):
        rc.analyze(d)


def test_refuses_analog_without_source_or_bad_numbers():
    d = copy.deepcopy(OK); d["analogs"][0]["source"] = ""
    with pytest.raises(ValueError):
        rc.analyze(d)
    d = copy.deepcopy(OK); d["analogs"][0]["forecast"] = 0
    with pytest.raises(ValueError):
        rc.analyze(d)
    d = copy.deepcopy(OK); d["analogs"][0]["actual"] = "fifty"
    with pytest.raises(ValueError):
        rc.analyze(d)
    d = copy.deepcopy(OK); d["analogs"][1]["id"] = "a1"
    with pytest.raises(ValueError):
        rc.analyze(d)
    d = copy.deepcopy(OK); d["percentile_levels"] = [0, 120]
    with pytest.raises(ValueError):
        rc.analyze(d)


def test_gaps_listed_and_mixed_timepoints_flagged():
    d = copy.deepcopy(OK); d["criteria_set_by"] = ""; d["analogs"][0]["timepoint"] = ""; d["analogs"][1]["timepoint"] = "year 2"
    msgs = [m for _, m in rc.analyze(d)[1]]
    assert "criteria_set_by: [GAP]" in msgs and any("timepoint: [GAP]" in m for m in msgs) and any("mix timepoints" in m for m in msgs)


def test_no_uplift_constant_in_source():
    src = open(rc.__file__).read().lower()
    assert "uplift =" not in src and "uplift_constant" not in src


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "a.json")
        json.dump(OK, open(p, "w")); assert subprocess.run([sys.executable, rc.__file__, p], capture_output=True).returncode == 0
        g = copy.deepcopy(OK); g["analogs_chosen_by"] = ""; json.dump(g, open(p, "w"))
        assert subprocess.run([sys.executable, rc.__file__, p], capture_output=True).returncode == 1
        b = copy.deepcopy(OK); b["min_n"] = 9; json.dump(b, open(p, "w"))
        assert subprocess.run([sys.executable, rc.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in sorted(f[:-5] for f in os.listdir(base) if f.startswith("case") and f.endswith(".json") and ".expected" not in f):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                rc.analyze(doc)
            continue
        out, f = rc.analyze(doc)
        assert (1 if f else 0) == exp["exit"] and out["n"] == exp["n"]
        assert abs(out["ratio"]["median"] - exp["median_ratio"]) < 1e-9
        assert abs(out["value_percent_rank_among_analog_actuals"] - exp["rank_percent"]) < 1e-9
