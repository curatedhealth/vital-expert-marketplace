import copy
import json
import os
import subprocess
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(__file__))
import variance_vs_bands as vb  # noqa: E402

OK = {
    "band_set": {"id": "BS1", "frozen_by": "Person A", "horizon": "first 12 periods"},
    "bands": [
        {"metric": "new patient starts", "period": "P1", "low": 80, "mid": 100, "high": 120},
        {"metric": "new patient starts", "period": "P2", "low": 160, "mid": 200, "high": 240},
    ],
    "actuals": [
        {"metric": "new patient starts", "period": "P1", "value": 95},
        {"metric": "new patient starts", "period": "P2", "value": 210},
    ],
    "open_signals": ["R1"],
    "pv_pointers": [{"metric": "adverse event reports", "note": "handled by pharmacovigilance"}],
}


def exit_for(doc):
    try:
        r = vb.compare(doc)
    except ValueError:
        return 2
    return 1 if (r["outside"] or r["gaps"]) else 0


def test_within_band_exits_zero_and_computes_variance():
    r = vb.compare(OK)
    assert [x["position"] for x in r["rows"]] == ["within band", "within band"]
    assert r["rows"][0]["variance_pct"] == -5.0 and r["rows"][1]["variance_abs"] == 10
    assert exit_for(OK) == 0


def test_outside_band_is_listed_not_classified():
    doc = copy.deepcopy(OK)
    doc["actuals"][0]["value"] = 70
    doc["actuals"][1]["value"] = 300
    r = vb.compare(doc)
    assert [x["position"] for x in r["rows"]] == ["below band", "above band"]
    assert len(r["outside"]) == 2 and exit_for(doc) == 1


def test_no_frozen_band_set_is_refused():
    for k in ("id", "frozen_by", "horizon"):
        doc = copy.deepcopy(OK)
        doc["band_set"][k] = ""
        with pytest.raises(ValueError):
            vb.compare(doc)
    doc = copy.deepcopy(OK)
    doc.pop("band_set")
    with pytest.raises(ValueError):
        vb.compare(doc)


def test_disordered_or_missing_band_numbers_are_refused():
    doc = copy.deepcopy(OK)
    doc["bands"][0]["low"] = 130
    with pytest.raises(ValueError):
        vb.compare(doc)
    doc = copy.deepcopy(OK)
    doc["bands"][0].pop("mid")
    with pytest.raises(ValueError):
        vb.compare(doc)


def test_pooled_band_sets_are_refused():
    doc = copy.deepcopy(OK)
    doc["bands"][1]["band_set_id"] = "BS2"
    with pytest.raises(ValueError):
        vb.compare(doc)


def test_safety_metric_is_refused_as_commercial_kpi():
    doc = copy.deepcopy(OK)
    doc["actuals"].append({"metric": "adverse event reports", "period": "P1", "value": 3})
    with pytest.raises(ValueError):
        vb.compare(doc)


def test_missing_actual_or_band_is_a_gap_and_nothing_is_filled():
    doc = copy.deepcopy(OK)
    doc["actuals"] = [{"metric": "new patient starts", "period": "P1", "value": 95}, {"metric": "other", "period": "P1", "value": 5}]
    msgs = [m for _, m in vb.compare(doc)["gaps"]]
    assert any("actual: [GAP]" in m for m in msgs) and any("band: [GAP]" in m for m in msgs)
    assert exit_for(doc) == 1


def test_zero_mid_does_not_divide():
    doc = copy.deepcopy(OK)
    doc["bands"] = [{"metric": "m", "period": "P1", "low": 0, "mid": 0, "high": 5}]
    doc["actuals"] = [{"metric": "m", "period": "P1", "value": 2}]
    assert vb.compare(doc)["rows"][0]["variance_pct"] is None


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "p.json")
        json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, vb.__file__, p], capture_output=True).returncode == 0
        bad = copy.deepcopy(OK)
        bad.pop("band_set")
        json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, vb.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    names = sorted(f[:-5] for f in os.listdir(base) if f.endswith(".json") and not f.endswith(".expected.json"))
    assert len(names) >= 3
    for case in names:
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        assert exit_for(doc) == exp["exit"], case
        if exp["exit"] != 2:
            r = vb.compare(doc)
            assert [x["position"] for x in r["rows"]] == exp["positions"], case
            assert len(r["gaps"]) == exp["gaps"], case
