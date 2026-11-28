import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import readiness_rollup as r  # noqa: E402

BASE = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")


def clean():
    return json.load(open(os.path.join(BASE, "case1-clean.json")))


def test_clean_rollup_has_no_findings_and_shows_weakest_alone():
    rep = r.rollup(clean())
    assert rep["findings"] == []
    assert rep["below_bar"] == ["access"] and rep["weakest"] == ["access"]
    assert "verdict" not in rep and "Pass" not in json.dumps(rep) and "Hold" not in json.dumps(rep)


def test_median_and_spread():
    d = clean(); d["scores"].append({"dimension": "access", "scorer_name": "Person E", "score": 8, "evidence_class": "M"}); d["owners"]["access"] = "Person B"
    row = [x for x in r.rollup(d)["dimensions"] if x["dimension"] == "access"][0]
    assert row["median"] == 6 and row["spread"] == 4


@pytest.mark.parametrize("key", ["weights", "weights_set_by", "bars", "bars_set_by", "scale"])
def test_missing_team_inputs_refuse(key):
    d = clean(); d.pop(key)
    with pytest.raises(ValueError):
        r.rollup(d)


def test_weights_and_bars_must_cover_same_dimensions():
    d = clean(); d["bars"].pop("field")
    with pytest.raises(ValueError):
        r.rollup(d)


def test_ai_scorer_refused():
    d = clean(); d["scores"][0]["scorer_name"] = "AI assistant"
    with pytest.raises(ValueError):
        r.rollup(d)


def test_score_outside_team_scale_refused():
    d = clean(); d["scores"][0]["score"] = 11
    with pytest.raises(ValueError):
        r.rollup(d)


def test_unknown_evidence_class_refused():
    d = clean(); d["scores"][0]["evidence_class"] = "guess"
    with pytest.raises(ValueError):
        r.rollup(d)


def test_gaps_are_listed_not_filled():
    d = clean(); d["owners"].pop("field"); d["scores_locked_before_discussion"] = False; d["scores"][1]["evidence_class"] = "none"
    msgs = " | ".join(r.rollup(d)["findings"])
    assert "owner: [GAP]" in msgs and "locked before discussion" in msgs and "evidence: none" in msgs


def test_sensitivity_has_five_steps_and_notes_weights_do_not_move_below_bar_set():
    s = r.rollup(clean())["sensitivity"]
    assert s["factors"] == [0.8, 0.9, 1.0, 1.1, 1.2] and s["below_bar_set_changes"] is False
    assert s["index_min"] <= s["index_max"] and "index_below_team_bar_flips" in s


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "s.json")
        json.dump(clean(), open(p, "w"))
        assert subprocess.run([sys.executable, r.__file__, p], capture_output=True).returncode == 0
        bad = clean(); bad.pop("weights"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, r.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    names = sorted(f[:-len(".expected.json")] for f in os.listdir(BASE) if f.endswith(".expected.json"))
    assert len(names) >= 4
    for n in names:
        exp = json.load(open(os.path.join(BASE, n + ".expected.json")))
        doc = json.load(open(os.path.join(BASE, n + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                r.rollup(doc)
            continue
        rep = r.rollup(doc)
        assert len(rep["findings"]) == exp["findings"]
        assert (1 if rep["findings"] else 0) == exp["exit"]
        assert rep["below_bar"] == exp["below_bar"] and rep["weakest"] == exp["weakest"]
