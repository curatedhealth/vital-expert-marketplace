import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import watchlist_lint as w  # noqa: E402

OK = {"watch_list_limit": 3, "limit_set_by": "Person A", "rules_known": ["R1"],
      "rows": [{"id": "A", "feed": "Feed one", "source": "System X", "owner": "Person B", "cadence": "team cadence", "rule_ids": ["R1"], "route": "commercial"},
               {"id": "B", "feed": "Adverse event reports", "source": "PV system", "owner": "Person C", "cadence": "owner cadence", "rule_ids": [], "route": "pv"}]}


def test_clean():
    assert w.lint(OK) == []


def test_refuses_without_limit_or_setter():
    d = copy.deepcopy(OK); d.pop("watch_list_limit")
    with pytest.raises(ValueError):
        w.lint(d)
    d = copy.deepcopy(OK); d["limit_set_by"] = ""
    with pytest.raises(ValueError):
        w.lint(d)


def test_over_limit_and_gaps():
    d = copy.deepcopy(OK); d["watch_list_limit"] = 1; d["rows"][0]["owner"] = ""; d["rows"][0]["rule_ids"] = []
    m = [x for _, x in w.lint(d)]
    assert any("exceed" in x for x in m) and any("owner: [GAP]" in x for x in m) and any("no linked rule" in x for x in m)


def test_safety_in_commercial_route_is_flagged():
    d = copy.deepcopy(OK); d["rows"][1]["route"] = "commercial"; d["rows"][1]["rule_ids"] = ["R1"]
    assert any("route it to pv" in x for _, x in w.lint(d))


def test_pv_row_with_rule_is_flagged():
    d = copy.deepcopy(OK); d["rows"][1]["rule_ids"] = ["R1"]
    assert any("no commercial rule" in x for _, x in w.lint(d))


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "f.json"); json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, w.__file__, p], capture_output=True).returncode == 0
        bad = copy.deepcopy(OK); bad.pop("watch_list_limit"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, w.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        found = w.lint(json.load(open(os.path.join(base, case + ".json"))))
        assert len(found) == exp["findings"] and (1 if found else 0) == exp["exit"]
