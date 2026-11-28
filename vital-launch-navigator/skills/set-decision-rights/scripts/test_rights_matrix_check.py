import copy, hashlib, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import rights_matrix_check as m  # noqa: E402

KA = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
OK = json.load(open(os.path.join(KA, "case1-complete.json")))


def clone():
    return copy.deepcopy(OK)


def msgs(doc):
    return [x for _, x in m.check(doc)]


def test_complete_matrix_has_no_findings():
    assert m.check(OK) == []


def test_refuses_without_sponsor_or_rows():
    doc = clone(); doc["sponsor"] = ""
    with pytest.raises(ValueError):
        m.check(doc)
    doc = clone(); doc["rows"] = []
    with pytest.raises(ValueError):
        m.check(doc)
    with pytest.raises(ValueError):
        m.check({"sponsor": "Person A"})


def test_refuses_a_ratified_claim():
    doc = clone(); doc["ratified"] = True
    with pytest.raises(ValueError):
        m.check(doc)
    doc = clone(); doc["ratification_status"] = "Ratified"
    with pytest.raises(ValueError):
        m.check(doc)


def test_refuses_field_force_territory_and_msl_decisions():
    for text in ("Size the field force", "Design territories", "Deploy MSL teams"):
        doc = clone(); doc["rows"][0]["decision"] = text
        with pytest.raises(ValueError):
            m.check(doc)


def test_two_deciders_or_none_is_flagged():
    doc = clone(); doc["rows"][0]["decide"] = ["Person B", "Person C"]
    assert any("exactly one Decide" in x for x in msgs(doc))
    doc = clone(); doc["rows"][0]["decide"] = ""
    assert any("decide: [GAP]" in x for x in msgs(doc))


def test_group_or_tool_decider_is_flagged():
    for who in ("Steering committee", "Person B and Person C", "AI"):
        doc = clone(); doc["rows"][0]["decide"] = who
        assert any("one named person" in x for x in msgs(doc))


def test_blank_implement_is_flagged():
    doc = clone(); doc["rows"][0]["implement"] = []
    assert any("implement: [GAP]" in x for x in msgs(doc))
    doc["rows"][0]["implement"] = ["Person E", " "]
    assert any("implement: [GAP]" in x for x in msgs(doc))


def test_agree_needs_an_escalation_target():
    doc = clone(); doc["rows"][0]["agree"] = [{"who": "Person F", "escalation_to": ""}]
    assert any("no escalation target" in x for x in msgs(doc))


def test_escalation_path_and_duplicates():
    doc = clone(); doc["rows"][1]["escalates_to"] = ""
    assert any("escalation path: [GAP]" in x for x in msgs(doc))
    doc = clone(); doc["rows"][1]["decision"] = doc["rows"][0]["decision"].upper()
    assert any("duplicate decision" in x for x in msgs(doc))


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "r.json"); json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, m.__file__, p], capture_output=True).returncode == 0
        bad = clone(); bad["rows"][0]["decide"] = ["a", "b"]; json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, m.__file__, p], capture_output=True).returncode == 1
        bad = clone(); bad["sponsor"] = ""; json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, m.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases_and_checksums():
    for line in open(os.path.join(KA, "CHECKSUMS.sha256")):
        digest, name = line.split()
        assert hashlib.sha256(open(os.path.join(KA, name), "rb").read()).hexdigest() == digest
    for case in ("case1-complete", "case2-gaps"):
        exp = json.load(open(os.path.join(KA, case + ".expected.json")))
        found = m.check(json.load(open(os.path.join(KA, case + ".json"))))
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
