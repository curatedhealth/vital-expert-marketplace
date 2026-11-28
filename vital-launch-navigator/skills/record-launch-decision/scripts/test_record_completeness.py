import copy, hashlib, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import record_completeness as r  # noqa: E402

KA = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
OK = json.load(open(os.path.join(KA, "case1-complete.json")))


def clone():
    return copy.deepcopy(OK)


def msgs(doc):
    return [m for _, m in r.check(doc)]


def test_complete_record_has_no_findings():
    assert r.check(OK) == []


def test_refuses_without_settings():
    doc = clone(); doc.pop("settings")
    with pytest.raises(ValueError):
        r.check(doc)


def test_refuses_settings_without_setter_or_lists():
    doc = clone(); doc["settings"]["set_by"] = ""
    with pytest.raises(ValueError):
        r.check(doc)
    doc = clone(); doc["settings"].pop("red_team_gates")
    with pytest.raises(ValueError):
        r.check(doc)


def test_refuses_weight_without_setter():
    doc = clone(); doc["record"]["criteria"][0]["weight_set_by"] = ""
    with pytest.raises(ValueError):
        r.check(doc)


def test_refuses_a_signed_record():
    doc = clone(); doc["record"]["signature_status"] = "signed"
    with pytest.raises(ValueError):
        r.check(doc)
    doc = clone(); doc["record"]["signed"] = True
    with pytest.raises(ValueError):
        r.check(doc)


def test_missing_values_are_gaps_not_filled():
    doc = clone(); doc["record"]["confidence_pct"] = None; doc["record"]["predicted"]["mid"] = None
    m = msgs(doc)
    assert any("confidence_pct: [GAP]" in x for x in m) and any("range low, mid, high: [GAP]" in x for x in m)


def test_confidence_must_be_a_percent():
    doc = clone(); doc["record"]["confidence_pct"] = 7.5 * 20
    assert any("0 to 100" in x for x in msgs(doc))


def test_range_order():
    doc = clone(); doc["record"]["predicted"].update(low=30, mid=20, high=10)
    assert any("low <= mid <= high" in x for x in msgs(doc))


def test_verdict_words_by_type():
    doc = clone(); doc["record"]["verdict"] = "Proceed"
    assert any("gate_verdict" in x for x in msgs(doc))
    doc = clone(); doc["record"]["identity"]["decision_type"] = "strategy revision"; doc["record"]["verdict"] = "Pass"
    assert any("result:" in x for x in msgs(doc))


def test_conditional_needs_conditions_with_owner():
    doc = clone(); doc["record"]["verdict"] = "Conditional"
    assert any("needs conditions" in x for x in msgs(doc))
    doc["record"]["conditions"] = [{"text": "Close item one", "owner": ""}]
    assert any("text and owner" in x for x in msgs(doc))


def test_premortem_and_red_team_follow_team_settings():
    doc = clone(); doc["record"]["premortem"] = []; doc["record"]["red_team"] = {}
    f = r.check(doc)
    assert any(w == "premortem" and "required at gate GA" in x for w, x in f)
    assert any(w == "red team" and "required at gate GA" in x for w, x in f)
    doc["settings"]["premortem_gates"] = []; doc["settings"]["red_team_gates"] = []
    assert r.check(doc) == []


def test_two_distinct_signers_one_the_decider():
    doc = clone(); doc["record"]["signers"] = ["Person B", "Person B"]
    assert any("distinct" in x for x in msgs(doc))
    doc["record"]["signers"] = ["Person A", "Person G"]
    assert any("must be the Decide" in x for x in msgs(doc))
    doc["record"]["signers"] = ["Person B"]
    assert any("exactly two" in x for x in msgs(doc))


def test_group_decider_and_tool_scorer_are_flagged():
    doc = clone(); doc["record"]["decision_rights"]["decide"] = "Steering committee"
    assert any("one named person" in x for x in msgs(doc))
    doc = clone(); doc["record"]["scores"][0]["by"] = "AI"
    assert any("AI never scores" in x for x in msgs(doc))


def test_dissent_needs_a_name_and_bias_never_clean():
    doc = clone(); doc["record"]["dissent"] = [{"person_name": "", "text": "none"}]; doc["record"]["bias_check"] = {"result": "Clean"}
    m = msgs(doc)
    assert any("person_name and text" in x for x in m) and any("never recorded as 'clean'" in x for x in m)


def test_cli_exit_codes_and_status():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "r.json"); json.dump(OK, open(p, "w"))
        run = subprocess.run([sys.executable, r.__file__, p], capture_output=True, text=True)
        assert run.returncode == 0 and "prepared for signature" in run.stdout
        bad = clone(); bad["record"]["confidence_pct"] = None; json.dump(bad, open(p, "w"))
        run = subprocess.run([sys.executable, r.__file__, p], capture_output=True, text=True)
        assert run.returncode == 1 and "signature_status: blocked" in run.stdout
        bad = clone(); bad.pop("settings"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, r.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases_and_checksums():
    for line in open(os.path.join(KA, "CHECKSUMS.sha256")):
        digest, name = line.split()
        assert hashlib.sha256(open(os.path.join(KA, name), "rb").read()).hexdigest() == digest
    for case in ("case1-complete", "case2-gaps"):
        exp = json.load(open(os.path.join(KA, case + ".expected.json")))
        found = r.check(json.load(open(os.path.join(KA, case + ".json"))))
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
        assert ("blocked" if found else "prepared for signature") == exp["signature_status"]
