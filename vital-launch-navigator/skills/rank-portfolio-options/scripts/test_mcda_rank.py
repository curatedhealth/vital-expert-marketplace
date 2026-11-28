import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import mcda_rank as m  # noqa: E402


def opt(oid, s1, s2, p10, p50, p90):
    return {"id": oid, "scores": {"C1": {"score": s1, "scored_by": "Person D"}, "C2": {"score": s2, "scored_by": "Person E"}},
            "value_range": {"p10": p10, "p50": p50, "p90": p90, "set_by": "Person C"}}


OK = {"decision_name": "X", "portfolio_lead": "Person B", "finance_owner": "Person C",
      "scale": {"min": 1, "max": 5, "set_by": "Person B"},
      "sensitivity": {"weight_change_fraction": 0.6, "set_by": "Person B"},
      "criteria": [{"id": "C1", "weight": 3, "weight_set_by": "Person B", "higher_is_better": True},
                   {"id": "C2", "weight": 1, "weight_set_by": "Person B", "higher_is_better": True}],
      "options": [opt("OPT1", 4, 2, 10, 20, 30), opt("OPT2", 2, 5, 40, 50, 60)]}


def doc():
    return copy.deepcopy(OK)


def test_scores_ranks_and_separate_value_rank():
    r = m.compute(doc())
    assert round(r["scores"]["OPT1"], 6) == 3.5 and round(r["scores"]["OPT2"], 6) == 2.75
    assert r["rank"] == {"OPT1": 1, "OPT2": 2}
    assert r["value_rank_p50"] == {"OPT1": 2, "OPT2": 1}
    assert round(sum(r["weights_normalized"].values()), 9) == 1


def test_sensitivity_lists_reversal():
    r = m.compute(doc())
    assert any(c["criterion"] == "C1" and c["direction"] == "down" for c in r["rank_changes"])


def test_tie_is_shown_not_broken():
    d = doc(); d["options"][1] = opt("OPT2", 4, 2, 10, 20, 30)
    r = m.compute(d)
    assert r["rank"] == {"OPT1": 1, "OPT2": 1} and r["ties"] == ["OPT1", "OPT2"]


def test_range_overlap_is_flagged():
    d = doc(); d["options"][1] = opt("OPT2", 2, 5, 25, 50, 60)
    assert m.compute(d)["range_overlaps"] == [("OPT1", "OPT2")]


def test_clean_has_no_findings():
    assert m.lint(doc()) == []


def test_missing_names_are_gaps():
    d = doc(); d["portfolio_lead"] = ""; d["finance_owner"] = ""
    assert len(m.lint(d)) == 2


@pytest.mark.parametrize("mut", [
    lambda d: d["criteria"][0].pop("weight"),
    lambda d: d["criteria"][0].update(weight=0),
    lambda d: d["criteria"][0].update(weight_set_by=""),
    lambda d: d["criteria"][0].update(higher_is_better=False),
    lambda d: d["criteria"].pop(),
    lambda d: d.pop("scale"),
    lambda d: d["scale"].update(set_by=""),
    lambda d: d.pop("sensitivity"),
    lambda d: d["sensitivity"].update(weight_change_fraction=1.5),
    lambda d: d["options"][0]["scores"].pop("C2"),
    lambda d: d["options"][0]["scores"]["C1"].update(score=9),
    lambda d: d["options"][0]["scores"]["C1"].update(scored_by=""),
    lambda d: d["options"][0].pop("value_range"),
    lambda d: d["options"][0]["value_range"].update(p10=99),
    lambda d: d["options"][0]["value_range"].update(set_by=""),
    lambda d: d["options"].pop(),
    lambda d: d["options"][1].update(id="OPT1"),
])
def test_refusals(mut):
    d = doc(); mut(d)
    with pytest.raises(ValueError):
        m.compute(d)


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "i.json")
        json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, m.__file__, p], capture_output=True).returncode == 0
        g = doc(); g["portfolio_lead"] = ""; json.dump(g, open(p, "w"))
        assert subprocess.run([sys.executable, m.__file__, p], capture_output=True).returncode == 1
        b = doc(); b["criteria"][0].pop("weight"); json.dump(b, open(p, "w"))
        out = subprocess.run([sys.executable, m.__file__, p], capture_output=True)
        assert out.returncode == 2 and b"REFUSED" in out.stderr


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        d = json.load(open(os.path.join(base, case + ".json")))
        found = m.lint(d)
        assert len(found) == exp["findings"] and (1 if found else 0) == exp["exit"]
        r = m.compute(d)
        assert [round(r["scores"][k], 6) for k in ("OPT1", "OPT2")] == exp["scores"]
        assert len(r["rank_changes"]) == exp["rank_changes"] and len(r["ties"]) == exp["ties"]
