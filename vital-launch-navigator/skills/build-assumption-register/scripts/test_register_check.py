import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import register_check as r  # noqa: E402

SP = {"text": "Coverage decision published", "threshold": "set by owner", "threshold_set_by": "Person C", "feed": "access tracker", "rule_ref": "SR-A"}
OK = {"min_count": 2, "decider": "Person A", "assumptions": [
    {"id": "A1", "statement": "Payers cover the product", "driver": "Access", "evidence_class": "V", "evidence_basis": "note 1", "important": True,
     "vulnerable": True, "owner": "Person C", "status": "monitored", "signposts": [SP], "shaping_action": "early dialogue", "hedging_action": "second pricing plan"},
    {"id": "A2", "statement": "Prescribers adopt in the first cohort", "driver": "Uptake", "evidence_class": "V", "evidence_basis": "note 2", "important": True,
     "vulnerable": False, "owner": "Person D", "status": "proposed", "signposts": [dict(SP, text="Early prescribing count")]}]}


def test_clean_register():
    f, n, c = r.check(OK)
    assert f == [] and c["triggers_wired"] == 2 and c["with_signpost"] == 2


def test_missing_signpost_and_monitored_status():
    d = copy.deepcopy(OK); d["assumptions"][0]["signposts"] = []
    msgs = [m for _, m in r.check(d)[0]]
    assert any("no signpost" in m for m in msgs) and any("status is monitored" in m for m in msgs)
    assert r.check(d)[2]["without_signpost"] == ["A1"]


def test_trigger_not_instrumented():
    d = copy.deepcopy(OK); d["assumptions"][0]["signposts"][0].pop("feed")
    f, _, c = r.check(d)
    assert any("not instrumented" in m for _, m in f) and c["triggers_wired"] == 1


def test_refuses_without_min_count_or_setter():
    d = copy.deepcopy(OK); d.pop("min_count")
    with pytest.raises(ValueError):
        r.check(d)
    d = copy.deepcopy(OK); d["assumptions"][0]["signposts"][0].pop("threshold_set_by")
    with pytest.raises(ValueError):
        r.check(d)


def test_gaps_are_listed_not_filled():
    d = copy.deepcopy(OK); a = d["assumptions"][0]; a["owner"] = ""; a["evidence_basis"] = None; a["important"] = None; a["hedging_action"] = ""
    msgs = [m for _, m in r.check(d)[0]]
    for expect in ("owner: [GAP]", "evidence_basis: [GAP]", "important flag: [GAP]"):
        assert expect in msgs
    d2 = copy.deepcopy(OK); d2["assumptions"][0]["hedging_action"] = ""
    assert "hedging action: [GAP]" in [m for _, m in r.check(d2)[0]]


def test_count_below_team_minimum_and_duplicates():
    d = copy.deepcopy(OK); d["min_count"] = 5
    assert any("minimum of 5" in m for _, m in r.check(d)[0])
    d = copy.deepcopy(OK); d["assumptions"][1]["statement"] = "payers cover the product"; d["assumptions"][1]["id"] = "A1"
    msgs = [m for _, m in r.check(d)[0]]
    assert "duplicate assumption id" in msgs and any("same statement" in m for m in msgs)


def test_shared_signpost_is_a_note_not_a_finding():
    d = copy.deepcopy(OK); d["assumptions"][1]["signposts"] = [copy.deepcopy(SP)]
    f, notes, _ = r.check(d)
    assert f == [] and any("shared signpost" in n for n in notes)


def test_missing_decider():
    d = copy.deepcopy(OK); d["decider"] = None
    assert any("decider: [GAP]" in m for _, m in r.check(d)[0])


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "r.json")
        json.dump(OK, open(p, "w")); assert subprocess.run([sys.executable, r.__file__, p], capture_output=True).returncode == 0
        g = copy.deepcopy(OK); g["assumptions"][1]["signposts"] = []; json.dump(g, open(p, "w"))
        assert subprocess.run([sys.executable, r.__file__, p], capture_output=True).returncode == 1
        b = copy.deepcopy(OK); b.pop("min_count"); json.dump(b, open(p, "w"))
        assert subprocess.run([sys.executable, r.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in sorted(f[:-5] for f in os.listdir(base) if f.startswith("case") and f.endswith(".json") and ".expected" not in f):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                r.check(doc)
            continue
        f, _, c = r.check(doc)
        assert len(f) == exp["findings"] and (1 if f else 0) == exp["exit"]
        assert c["triggers_wired"] == exp["triggers_wired"]
