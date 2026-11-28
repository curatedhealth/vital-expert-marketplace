import copy, hashlib, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import gate_pack_check as g  # noqa: E402

KA = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
OK = json.load(open(os.path.join(KA, "case1-complete.json")))


def clone():
    return copy.deepcopy(OK)


def msgs(doc):
    return [m for _, m in g.check(doc)[0]]


def test_complete_pack_has_no_findings_and_answer_first_line():
    findings, summary = g.check(OK)
    assert findings == []
    assert summary.startswith("gate GA decision on the table:") and "independent scores locked: yes" in summary


def test_refuses_without_settings_or_item_list():
    doc = clone(); doc.pop("settings")
    with pytest.raises(ValueError):
        g.check(doc)
    doc = clone(); doc["settings"]["required_items"] = []
    with pytest.raises(ValueError):
        g.check(doc)
    doc = clone(); doc["settings"]["set_by"] = ""
    with pytest.raises(ValueError):
        g.check(doc)
    doc = clone(); doc["settings"].pop("premortem_gates")
    with pytest.raises(ValueError):
        g.check(doc)


def test_refuses_a_verdict_given_by_a_tool():
    doc = clone(); doc["gate"]["verdict_by"] = "AI"
    with pytest.raises(ValueError):
        g.check(doc)


def test_missing_item_is_a_gap_not_filled():
    doc = clone(); doc["gate"]["pack"]["scorecard"] = {"present": False, "ref": ""}
    assert any("scorecard: [GAP]" in m for m in msgs(doc))


def test_premortem_and_red_team_required_only_where_team_lists_the_gate():
    doc = clone(); doc["gate"]["pack"].pop("premortem"); doc["gate"]["pack"].pop("red_team")
    m = msgs(doc)
    assert any("premortem: [GAP]" in x for x in m) and any("red_team: [GAP]" in x for x in m)
    doc["settings"]["premortem_gates"] = []; doc["settings"]["red_team_gates"] = []
    assert g.check(doc)[0] == []


def test_present_item_needs_a_pointer():
    doc = clone(); doc["gate"]["pack"]["criteria"]["ref"] = ""
    assert any("no pointer" in m for m in msgs(doc))


def test_group_decider_flagged_and_decision_required():
    doc = clone(); doc["gate"]["decider"] = "Steering committee"; doc["gate"]["decision_on_the_table"] = ""
    m = msgs(doc)
    assert any("one named person" in x for x in m) and any("status meeting" in x for x in m)


def test_scores_must_be_locked_before_a_verdict():
    doc = clone(); doc["gate"]["scores_locked_before_discussion"] = False
    m = msgs(doc)
    assert any("locked before discussion: no" in x for x in m) and any("before scores were locked" in x for x in m)
    doc["gate"]["scores_locked_before_discussion"] = None
    assert any("locked before discussion: [GAP]" in x for x in msgs(doc))


def test_verdict_words_and_giver():
    doc = clone(); doc["gate"]["verdict"] = "Proceed"
    assert any("one of Pass" in m for m in msgs(doc))
    doc = clone(); doc["gate"]["verdict_by"] = "Person C"
    assert any("is not the decider" in m for m in msgs(doc))


def test_conditional_needs_a_full_remediation_register():
    doc = clone(); doc["gate"]["conditions"] = []
    assert any("remediation register" in m for m in msgs(doc))
    doc["gate"]["conditions"] = [{"action": "Close item one", "owner": "Person E", "closure_evidence": "", "deadline_set_by_team": ""}]
    m = msgs(doc)
    assert any("closure_evidence: [GAP]" in x for x in m) and any("deadline_set_by_team: [GAP]" in x for x in m)


def test_dissent_line_required_once_a_verdict_is_entered():
    doc = clone(); doc["gate"]["dissent"] = {}
    assert any("dissent line" in m for m in msgs(doc))
    doc["gate"]["verdict"] = None; doc["gate"]["conditions"] = []
    assert not any("dissent" in m for m in msgs(doc))


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "g.json"); json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, g.__file__, p], capture_output=True).returncode == 0
        bad = clone(); bad["gate"]["pack"]["criteria"]["present"] = False; json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, g.__file__, p], capture_output=True).returncode == 1
        bad = clone(); bad.pop("settings"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, g.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases_and_checksums():
    for line in open(os.path.join(KA, "CHECKSUMS.sha256")):
        digest, name = line.split()
        assert hashlib.sha256(open(os.path.join(KA, name), "rb").read()).hexdigest() == digest
    for case in ("case1-complete", "case2-gaps"):
        exp = json.load(open(os.path.join(KA, case + ".expected.json")))
        found = g.check(json.load(open(os.path.join(KA, case + ".json"))))[0]
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
