import json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import hardstop_table as h  # noqa: E402

OK = {
    "decision_question": "Proceed with launch in Market 1?", "decider": "Person D",
    "markets": [{"market": "Market 1", "options": ["Go", "Hold", "Withdraw"]}],
    "hard_stops": [{"id": "H1", "text": "Supply cover is confirmed in writing by supply lead", "set_by": "Person S",
                    "state": "clear", "state_evidence": ["supply letter v2"], "state_checked_by": "Person A"}],
    "plan_b": {"text": "Delay Market 1 and start Market 2 first", "named_by": "Person D"},
    "pointers": {"pre_mortem": "pre-mortem register v1", "red_team": "red-team summary v1"},
}


def clone(d=OK):
    return json.loads(json.dumps(d))


def test_clean_memo_has_no_findings_and_blank_decision_slot():
    h.validate(OK)
    assert h.findings(OK) == []
    out = h.render(OK)
    assert "Decision: ________" in out and "no recommendation" in out


def test_no_hard_stops_is_first_line_and_a_finding():
    d = clone(); d["hard_stops"] = []
    h.validate(d)
    assert h.render(d).splitlines()[0].startswith("No hard stops defined")
    assert any("no hard stops defined" in m for _, m in h.findings(d))


def test_hard_stop_without_setter_is_refused():
    d = clone(); d["hard_stops"][0]["set_by"] = ""
    with pytest.raises(ValueError):
        h.validate(d)


def test_bad_state_and_duplicate_ids_are_refused():
    d = clone(); d["hard_stops"][0]["state"] = "maybe"
    with pytest.raises(ValueError):
        h.validate(d)
    d = clone(); d["hard_stops"].append(dict(d["hard_stops"][0]))
    with pytest.raises(ValueError):
        h.validate(d)


def test_missing_state_evidence_and_checker_are_gaps_not_filled():
    d = clone(); hs = d["hard_stops"][0]; hs["state_evidence"] = []; hs["state_checked_by"] = ""
    msgs = [m for _, m in h.findings(d)]
    assert any("no evidence" in m for m in msgs) and any("state_checked_by: [GAP]" in m for m in msgs)
    d = clone(); d["hard_stops"][0].pop("state")
    assert any("state: [GAP]" in m for _, m in h.findings(d))


def test_markets_need_hold_and_withdraw_options():
    d = clone(); d["markets"][0]["options"] = ["Go"]
    msgs = [m for _, m in h.findings(d)]
    assert any("'hold'" in m for m in msgs) and any("'withdraw'" in m for m in msgs)


def test_plan_b_decider_and_pointers_are_gaps():
    d = clone(); d["plan_b"] = None; d["decider"] = ""; d["pointers"] = {}
    msgs = [m for _, m in h.findings(d)]
    assert any("plan B: [GAP]" in m for m in msgs) and any("decider: [GAP]" in m for m in msgs)
    assert any("pre-mortem pointer" in m for m in msgs) and any("red team pointer" in m for m in msgs)


def test_script_adds_no_verdict_or_recommendation():
    out = h.render(clone()).lower()
    for w in ("recommend go", "pass", "no-go:", "approved"):
        assert w not in out


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "m.json"); json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, h.__file__, p], capture_output=True).returncode == 0
        bad = clone(); bad["hard_stops"][0]["set_by"] = ""; json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, h.__file__, p], capture_output=True).returncode == 2
        gap = clone(); gap["plan_b"] = None; json.dump(gap, open(p, "w"))
        assert subprocess.run([sys.executable, h.__file__, p], capture_output=True).returncode == 1


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for name in sorted(n for n in os.listdir(base) if n.endswith(".expected.json")):
        case = name[: -len(".expected.json")]
        exp = json.load(open(os.path.join(base, name)))
        doc = json.load(open(os.path.join(base, case + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                h.validate(doc)
            continue
        h.validate(doc)
        found = h.findings(doc)
        assert len(found) == exp["findings"], case
        assert (1 if found else 0) == exp["exit"], case
        first = h.render(doc).splitlines()[0]
        assert exp["first_line_starts"] in first, case
