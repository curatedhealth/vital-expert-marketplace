import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import price_cascade as m  # noqa: E402


def mk(price, rule, t=100, mfn="no", caps=True):
    d = {"net_price": price, "price_set_by": "Person C", "rule": rule, "time_to_access_days": t, "mfn_exposure": mfn}
    if rule:
        d["caps_at_reference"] = caps
    return d


def R(t, basket, f=None):
    r = {"type": t, "basket": basket, "source": "Table MA-1"}
    if f:
        r["factor"] = f
    return r


OK = {"asset": "X", "portfolio_lead": "Person B", "market_access_lead": "Person F", "currency": "UNITS",
      "markets": {"A": mk(60, None), "B": mk(80, R("minimum", ["A"])), "C": mk(90, R("average", ["A", "B"]))},
      "benchmark": {"median_days": 150, "source": "team"},
      "sequences": [{"name": "defer", "order": []}, {"name": "one", "order": [["A"]]},
                    {"name": "ABC", "order": [["A"], ["B"], ["C"]]}, {"name": "CBA", "order": [["C"], ["B"], ["A"]]}]}


def doc():
    return copy.deepcopy(OK)


def res(d=None):
    return {x["name"]: x for x in m.compute(d or doc())}


def test_minimum_and_average_cascade():
    r = res()["ABC"]["rows"]
    assert [x["effective_price"] for x in r] == [60, 60, 60]
    assert round(r[2]["erosion_pct"], 4) == 33.3333


def test_reverse_order_has_no_reference_and_no_erosion():
    r = res()["CBA"]["rows"]
    assert [x["referenced_price"] for x in r] == [None, None, None] and all(x["erosion_pct"] == 0 for x in r)


def test_same_wave_markets_do_not_reference_each_other():
    d = doc(); d["sequences"] = [{"name": "W", "order": [["A", "B"]]}]
    assert res(d)["W"]["rows"][1]["referenced_price"] is None


def test_lowest_three_uses_factor_and_flags_short_basket():
    d = doc()
    d["markets"]["D"] = mk(100, R("lowest_three", ["A", "B", "C"], 0.9))
    d["sequences"] = [{"name": "S", "order": [["A"], ["B"], ["C"], ["D"]]}, {"name": "T", "order": [["A"], ["D"]]}]
    r = res(d)
    assert round(r["S"]["rows"][3]["referenced_price"], 6) == 54.0 and not r["S"]["short_basket"]
    assert r["T"]["short_basket"]
    assert any("fewer than three" in x for _, x in m.lint(d))


def test_cap_flag_false_keeps_entered_price():
    d = doc(); d["markets"]["B"]["caps_at_reference"] = False
    assert res(d)["ABC"]["rows"][1]["effective_price"] == 80


def test_defer_sequence_is_listed_with_no_rows():
    r = res()["defer"]
    assert r["rows"] == [] and r["not_launched"] == ["A", "B", "C"]


def test_access_time_vs_benchmark():
    assert res()["one"]["rows"][0]["days_vs_benchmark"] == -50


def test_clean_has_no_findings():
    assert m.lint(doc()) == []


def test_gaps_are_listed():
    d = doc(); d["sequences"] = d["sequences"][2:]; d["market_access_lead"] = ""; d["benchmark"] = None
    d["markets"]["B"]["mfn_exposure"] = "unknown"; d["markets"]["C"]["time_to_access_days"] = None
    x = " ".join(y for _, y in m.lint(d))
    for key in ("market_access_lead: [GAP]", "no defer", "no single-market", "benchmark: [GAP]", "mfn_exposure: [GAP]", "time_to_access_days: [GAP]"):
        assert key in x


@pytest.mark.parametrize("mut", [
    lambda d: d.pop("currency"),
    lambda d: d["markets"]["A"].pop("net_price"),
    lambda d: d["markets"]["A"].update(price_set_by=""),
    lambda d: d["markets"]["A"].pop("rule"),
    lambda d: d["markets"]["B"]["rule"].update(type="median"),
    lambda d: d["markets"]["B"]["rule"].update(source=""),
    lambda d: d["markets"]["B"]["rule"].update(basket=["B"]),
    lambda d: d["markets"]["B"]["rule"].update(basket=["Z"]),
    lambda d: d["markets"]["B"].pop("caps_at_reference"),
    lambda d: d["markets"]["B"].update(mfn_exposure="maybe"),
    lambda d: d["markets"]["B"]["rule"].update(type="lowest_three"),
    lambda d: d.update(sequences=[]),
    lambda d: d["sequences"][2].update(order=[["A"], ["A"]]),
    lambda d: d["sequences"][2].update(order=[["Z"]]),
    lambda d: d["sequences"][2].update(order=[[]]),
    lambda d: d.update(benchmark={"median_days": 1}),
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
        b = doc(); b["markets"]["B"]["rule"]["type"] = "median"; json.dump(b, open(p, "w"))
        out = subprocess.run([sys.executable, m.__file__, p], capture_output=True)
        assert out.returncode == 2 and b"REFUSED" in out.stderr


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        d = json.load(open(os.path.join(base, case + ".json")))
        found = m.lint(d)
        assert len(found) == exp["findings"] and (1 if found else 0) == exp["exit"]
        r = res(d)
        assert [round(x["effective_price"], 6) for x in r["S-full-a"]["rows"]] == exp["full_a_effective"]
        assert [round(x["erosion_pct"], 4) for x in r["S-full-b"]["rows"]] == exp["full_b_erosion"]
