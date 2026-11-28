import copy
import json
import os
import subprocess
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(__file__))
import trigger_watch as tw  # noqa: E402

OK = {
    "triggers": [
        {"rule_id": "T1", "asset": "Asset X", "metric": "net price index", "detector": "threshold_below", "limit": 10, "limit_set_by": "Person A",
         "window": 2, "severity": "act", "response": {"owner": "Person B", "forum": "Portfolio forum"}, "arc": "arc1", "route": "commercial", "source": "Feed 1"},
        {"rule_id": "T2", "asset": "Asset X", "metric": "competitor approval", "detector": "event", "severity": "watch",
         "response": {"owner": "Person C"}, "route": "commercial", "source": "Feed 2"},
        {"rule_id": "T3", "asset": "Asset X", "metric": "adverse event rate", "route": "pv"},
    ],
    "readings": {"T1": [12, 11, 13], "T2": {"occurred": False}},
}


def exit_for(doc):
    try:
        r = tw.evaluate(doc)
    except ValueError:
        return 2
    return 1 if (r["crossed"] or r["gaps"]) else 0


def test_clean_watch_list_exits_zero_and_lists_pv_pointer():
    r = tw.evaluate(OK)
    assert r["crossed"] == [] and r["gaps"] == [] and r["pointers"] == ["T3"]
    assert exit_for(OK) == 0


def test_crossed_needs_every_period_in_window():
    doc = copy.deepcopy(OK)
    doc["readings"]["T1"] = [12, 9, 8]
    assert tw.evaluate(doc)["crossed"] == ["T1"]
    doc["readings"]["T1"] = [9, 12, 8]
    assert tw.evaluate(doc)["crossed"] == []


def test_event_trigger_crossed_when_occurred():
    doc = copy.deepcopy(OK)
    doc["readings"]["T2"] = {"occurred": True}
    assert tw.evaluate(doc)["crossed"] == ["T2"]


def test_missing_limit_window_or_setter_is_refused():
    for field in ("limit", "window", "limit_set_by"):
        doc = copy.deepcopy(OK)
        doc["triggers"][0].pop(field)
        with pytest.raises(ValueError):
            tw.evaluate(doc)


def test_unknown_detector_or_route_is_refused():
    doc = copy.deepcopy(OK)
    doc["triggers"][0]["detector"] = "magic"
    with pytest.raises(ValueError):
        tw.evaluate(doc)
    doc = copy.deepcopy(OK)
    doc["triggers"][0].pop("route")
    with pytest.raises(ValueError):
        tw.evaluate(doc)


def test_safety_metric_on_commercial_route_is_refused():
    doc = copy.deepcopy(OK)
    doc["triggers"][0]["metric"] = "adverse event rate"
    with pytest.raises(ValueError):
        tw.evaluate(doc)


def test_pv_row_with_commercial_fields_is_refused():
    doc = copy.deepcopy(OK)
    doc["triggers"][2]["severity"] = "escalate"
    with pytest.raises(ValueError):
        tw.evaluate(doc)


def test_missing_reading_severity_owner_source_are_gaps_not_filled():
    doc = copy.deepcopy(OK)
    doc["readings"] = {}
    t = doc["triggers"][1]
    t.pop("severity"); t.pop("source"); t["response"] = {}
    msgs = [m for _, m in tw.evaluate(doc)["gaps"]]
    assert any("reading: [GAP]" in m for m in msgs)
    assert any("severity: [GAP]" in m for m in msgs)
    assert any("response owner: [GAP]" in m for m in msgs)
    assert any("source" in m for m in msgs)
    assert exit_for(doc) == 1


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "w.json")
        json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, tw.__file__, p], capture_output=True).returncode == 0
        bad = copy.deepcopy(OK)
        bad["triggers"][0].pop("limit")
        json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, tw.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    names = sorted(f[:-5] for f in os.listdir(base) if f.endswith(".json") and not f.endswith(".expected.json"))
    assert len(names) >= 3
    for case in names:
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        assert exit_for(doc) == exp["exit"], case
        if exp["exit"] != 2:
            r = tw.evaluate(doc)
            assert r["crossed"] == exp["crossed"], case
            assert len(r["gaps"]) == exp["gaps"], case
            assert r["pointers"] == exp["pointers"], case
