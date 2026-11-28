import copy
import json
import os
import subprocess
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(__file__))
import curve_align as ca  # noqa: E402

OK = {
    "analog_set": {"selected_by": "Person A", "min_analogs": 2},
    "analogs": [
        {"id": "A1", "selection_rationale": "same route of administration", "launch_t": 10, "peak_reached": True,
         "series": [{"t": 10, "value": 10}, {"t": 11, "value": 30}, {"t": 12, "value": 50}]},
        {"id": "A2", "selection_rationale": "same prescriber base", "launch_t": 0, "peak_reached": False,
         "series": [{"t": 0, "value": 20}, {"t": 1, "value": 40}, {"t": 2, "value": 60}]},
    ],
    "actual": {"launch_t": 100, "series": [{"t": 100, "value": 15}, {"t": 101, "value": 35}, {"t": 102, "value": 55}]},
}


def exit_for(doc):
    try:
        r = ca.align(doc)
    except ValueError:
        return 2
    return 1 if (r["outside"] or r["gaps"]) else 0


def test_alignment_range_median_and_gap():
    r = ca.align(OK)
    row = r["rows"][1]
    assert row["aligned_period"] == 1 and row["analog_min"] == 30 and row["analog_max"] == 40
    assert row["analog_median"] == 35 and row["gap_abs"] == 0 and row["position"] == "within analog range"
    assert exit_for(OK) == 0


def test_percent_of_peak_uses_each_analogs_own_observed_max():
    row = ca.align(OK)["rows"][0]
    assert row["pct_of_peak"] == {"A1": 20.0, "A2": 33.3}
    assert row["peak_not_reached"] == ["A2"]


def test_actual_outside_range_is_reported():
    doc = copy.deepcopy(OK)
    doc["actual"]["series"][1]["value"] = 10
    r = ca.align(doc)
    assert r["rows"][1]["position"] == "below analog range" and r["outside"] == ["period 1"]
    assert exit_for(doc) == 1


def test_censored_analog_is_named_and_min_analogs_enforced():
    doc = copy.deepcopy(OK)
    doc["analogs"][0]["series"] = doc["analogs"][0]["series"][:2]
    r = ca.align(doc)
    assert r["rows"][2]["state"] == "not compared" and r["rows"][2]["censored"] == ["A1"]
    assert any("[GAP]" in m for _, m in r["gaps"]) and exit_for(doc) == 1


def test_no_named_selector_or_team_minimum_is_refused():
    doc = copy.deepcopy(OK)
    doc["analog_set"]["selected_by"] = ""
    with pytest.raises(ValueError):
        ca.align(doc)
    doc = copy.deepcopy(OK)
    doc["analog_set"].pop("min_analogs")
    with pytest.raises(ValueError):
        ca.align(doc)


def test_analog_without_rationale_or_peak_statement_is_refused():
    doc = copy.deepcopy(OK)
    doc["analogs"][0]["selection_rationale"] = ""
    with pytest.raises(ValueError):
        ca.align(doc)
    doc = copy.deepcopy(OK)
    doc["analogs"][1].pop("peak_reached")
    with pytest.raises(ValueError):
        ca.align(doc)


def test_malformed_series_is_refused():
    doc = copy.deepcopy(OK)
    doc["actual"]["series"].append({"t": 100, "value": 1})
    with pytest.raises(ValueError):
        ca.align(doc)
    doc = copy.deepcopy(OK)
    doc["actual"]["series"][0]["t"] = 50
    with pytest.raises(ValueError):
        ca.align(doc)


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "c.json")
        json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, ca.__file__, p], capture_output=True).returncode == 0
        bad = copy.deepcopy(OK)
        bad["analog_set"].pop("min_analogs")
        json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, ca.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    names = sorted(f[:-5] for f in os.listdir(base) if f.endswith(".json") and not f.endswith(".expected.json"))
    assert len(names) >= 3
    for case in names:
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        assert exit_for(doc) == exp["exit"], case
        if exp["exit"] != 2:
            r = ca.align(doc)
            assert [x.get("position", x["state"]) for x in r["rows"]] == exp["positions"], case
            assert len(r["gaps"]) == exp["gaps"], case
