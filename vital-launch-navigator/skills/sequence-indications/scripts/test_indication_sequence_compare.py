import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import indication_sequence_compare as m  # noqa: E402


def ind(l, b, h):
    return {"low": l, "base": b, "high": h, "value_set_by": "Person C", "rule_flags": []}


OK = {"asset": "Asset X", "portfolio_lead": "Person B",
      "indications": {"IND1": ind(10, 20, 30), "IND2": ind(5, 10, 15)},
      "cannibalization": {"combine": "multiplicative", "set_by": "Person C",
                          "pairs": [{"earlier": "IND1", "later": "IND2", "coefficient": 0.2}, {"earlier": "IND2", "later": "IND1", "coefficient": 0.5}]},
      "sequences": [{"name": "S1", "order": ["IND1", "IND2"], "doctrine": "narrow-first"},
                    {"name": "S2", "order": ["IND2", "IND1"], "doctrine": "broad-first"}]}


def doc():
    return copy.deepcopy(OK)


def test_totals_and_ranks():
    r = {x["name"]: x for x in m.compute(doc())}
    assert [round(r["S1"]["totals"][b], 6) for b in m.BANDS] == [14, 28, 42]
    assert [round(r["S2"]["totals"][b], 6) for b in m.BANDS] == [10, 20, 30]
    assert r["S1"]["ranks"] == {"low": 1, "base": 1, "high": 1} and r["S2"]["ranks"]["base"] == 2
    assert not r["S1"]["rank_changes"]


def test_clean_has_no_findings():
    assert m.lint(doc()) == []


def test_tie_is_shown_not_broken():
    d = doc(); d["cannibalization"]["pairs"][0]["coefficient"] = 0.5
    d["indications"]["IND1"] = ind(10, 10, 10); d["indications"]["IND2"] = ind(10, 10, 10)
    d["cannibalization"]["pairs"][1]["coefficient"] = 0.5
    r = {x["name"]: x for x in m.compute(d)}
    assert r["S1"]["ranks"]["base"] == 1 and r["S2"]["ranks"]["base"] == 1 and r["S1"]["tied_with"] == ["S2"]


def test_rank_reversal_across_bands_is_flagged():
    d = doc()
    d["indications"]["IND1"] = ind(1, 20, 30); d["indications"]["IND2"] = ind(9, 10, 15)
    d["cannibalization"]["pairs"][0]["coefficient"] = 0.0; d["cannibalization"]["pairs"][1]["coefficient"] = 0.0
    r = {x["name"]: x for x in m.compute(d)}
    assert r["S1"]["rank_changes"] or r["S1"]["tied_with"]


def test_additive_rule_and_overflow():
    d = doc(); d["cannibalization"]["combine"] = "additive"
    r = {x["name"]: x for x in m.compute(d)}
    assert round(r["S1"]["totals"]["base"], 6) == 28
    d["indications"]["IND3"] = ind(1, 2, 3)
    d["cannibalization"]["pairs"] += [{"earlier": e, "later": "IND3", "coefficient": 0.7} for e in ("IND1", "IND2")]
    d["sequences"] = [{"name": "S3", "order": ["IND1", "IND2", "IND3"], "doctrine": "narrow-first"}]
    with pytest.raises(ValueError):
        m.compute(d)


@pytest.mark.parametrize("mut", [
    lambda d: d["indications"]["IND1"].pop("high"),
    lambda d: d["indications"]["IND1"].update(low=40),
    lambda d: d["indications"]["IND1"].update(value_set_by=""),
    lambda d: d.pop("cannibalization"),
    lambda d: d["cannibalization"].update(combine=""),
    lambda d: d["cannibalization"].update(combine="average"),
    lambda d: d["cannibalization"].update(set_by=""),
    lambda d: d["cannibalization"]["pairs"].pop(0),
    lambda d: d["cannibalization"]["pairs"][0].update(coefficient=1.5),
    lambda d: d["cannibalization"]["pairs"][0].update(coefficient=None),
    lambda d: d.update(sequences=[]),
    lambda d: d["sequences"][0].update(order=["IND1", "IND1"]),
    lambda d: d["sequences"][0].update(order=["IND1", "NOPE"]),
])
def test_refusals(mut):
    d = doc(); mut(d)
    with pytest.raises(ValueError):
        m.compute(d)


def test_zero_coefficient_is_a_valid_entry():
    d = doc(); d["cannibalization"]["pairs"][0]["coefficient"] = 0
    assert m.compute(d)


def test_single_doctrine_is_a_gap():
    d = doc(); d["sequences"][1]["doctrine"] = "narrow-first"
    assert any("broad-first: [GAP]" in x for _, x in m.lint(d))


def test_gaps_and_uncited_rule():
    d = doc(); d["portfolio_lead"] = ""; d["indications"]["IND1"]["rule_flags"] = [{"rule": "R", "source": "", "effective_date_cited": ""}]
    x = [y for _, y in m.lint(d)]
    assert any("portfolio_lead: [GAP]" in y for y in x) and any("[CHECK]" in y for y in x)


def test_omitted_indication_is_flagged():
    d = doc(); d["sequences"].append({"name": "S3", "order": ["IND1"], "doctrine": "narrow-first"})
    assert any("omits indications" in x for _, x in m.lint(d))


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "i.json")
        json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, m.__file__, p], capture_output=True).returncode == 0
        g = doc(); g["portfolio_lead"] = ""; json.dump(g, open(p, "w"))
        assert subprocess.run([sys.executable, m.__file__, p], capture_output=True).returncode == 1
        b = doc(); b["cannibalization"]["pairs"].pop(0); json.dump(b, open(p, "w"))
        out = subprocess.run([sys.executable, m.__file__, p], capture_output=True)
        assert out.returncode == 2 and b"REFUSED" in out.stderr


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        d = json.load(open(os.path.join(base, case + ".json")))
        found = m.lint(d)
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
        r = {x["name"]: x for x in m.compute(d)}
        assert [round(r["S1"]["totals"][b], 6) for b in m.BANDS] == exp["s1_totals"]
