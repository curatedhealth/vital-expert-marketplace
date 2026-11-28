import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import signal_rules_eval as s  # noqa: E402

R1 = {"rule_id": "R1", "feed": "Feed one", "kind": "series", "detector": "point_beyond", "params": {"k": 2},
      "limits": {"center": 10, "sigma": 1, "set_by": "Person A"}, "severity": "act", "route": "commercial",
      "owner": "Person B", "response": "review by Person B", "arc": "arc1"}
OK = {"safety_feeds": ["Adverse event reports"], "rules": [R1], "series": {"Feed one": [10, 10.5, 13, 10]}, "baseline": {"Feed one": [10, 9.5, 10.2, 9.8]}}


def test_hit_and_zero_false_alarms():
    r = s.evaluate(OK)
    assert r["hits"]["R1"] == [2] and r["false_alarms"]["R1"] == 0 and r["findings"] == []


def test_m_of_n_and_run_detectors():
    xs = [10, 12.5, 10, 12.5, 10]
    assert s.hits({"detector": "m_of_n_beyond", "params": {"m": 2, "n": 3, "k": 2}, "limits": {"center": 10, "sigma": 1}}, xs) == [3]
    assert s.hits({"detector": "run_same_side", "params": {"n": 3}, "limits": {"center": 10, "sigma": 1}}, [11, 12, 11, 9, 9, 9]) == [2, 5]


@pytest.mark.parametrize("mut", ["limits", "setter", "detector", "param"])
def test_refuses_missing_team_numbers(mut):
    d = copy.deepcopy(OK); r = d["rules"][0]
    if mut == "limits": r.pop("limits")
    if mut == "setter": r["limits"]["set_by"] = ""
    if mut == "detector": r["detector"] = "auto"
    if mut == "param": r["params"] = {}
    with pytest.raises(ValueError):
        s.evaluate(d)


def test_safety_feed_in_commercial_route_is_flagged():
    d = copy.deepcopy(OK); d["rules"][0]["feed"] = "Adverse event reports"; d["series"]["Adverse event reports"] = [1]; d["baseline"]["Adverse event reports"] = [1]
    assert any("routed to pv" in m for _, m in s.evaluate(d)["findings"])


def test_pv_row_with_severity_is_flagged():
    d = copy.deepcopy(OK); d["rules"].append({"rule_id": "P1", "feed": "Adverse event reports", "kind": "event", "route": "pv", "severity": "escalate"})
    assert any("pv pointer row" in m for _, m in s.evaluate(d)["findings"])


def test_event_rule_logged_by_hand():
    d = copy.deepcopy(OK); d["rules"].append({"rule_id": "E1", "feed": "Competitor news", "kind": "event", "route": "commercial", "severity": "watch", "owner": "Person C", "response": "note", "arc": "arc2"})
    assert s.evaluate(d)["logged_by_hand"] == ["E1"]


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "f.json"); json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, s.__file__, p], capture_output=True).returncode == 0
        bad = copy.deepcopy(OK); bad["rules"][0].pop("limits"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, s.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-safety-route", "case3-no-limits"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                s.evaluate(doc)
            continue
        r = s.evaluate(doc)
        assert len(r["findings"]) == exp["findings"] and (1 if r["findings"] else 0) == exp["exit"]
        assert r["hits"] == exp["hits"] and r["false_alarms"] == exp["false_alarms"]
