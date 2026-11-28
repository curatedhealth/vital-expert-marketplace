import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import gap_register_check as m  # noqa: E402

BASE = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")


def clean():
    return json.load(open(os.path.join(BASE, "case1-clean.json")))


def msgs(doc):
    return " | ".join(msg for _, msg in m.check(doc)["findings"])


def test_clean_register():
    r = m.check(clean())
    assert r["findings"] == [] and r["with_named_owner"] == 1


def test_no_owner_cannot_be_marked_assigned():
    d = clean(); d["gaps"][0]["owner"] = ""
    assert "cannot be marked assigned without a named owner" in msgs(d)


def test_open_gap_without_owner_is_a_gap_not_filled():
    d = clean(); d["gaps"][0].update(owner="", status="open", chosen_option=None, chosen_by="")
    assert "owner: [GAP]" in msgs(d) and d["gaps"][0]["owner"] == ""


def test_accepting_a_gap_needs_a_named_person():
    d = clean(); g = d["gaps"][0]; g.update(chosen_option="Accept the gap", status="accepted", accepted_by=None)
    assert "named person" in msgs(d)
    g["accepted_by"] = "Person A"
    assert "named person" not in msgs(d)


def test_option_set_must_include_accept_and_delay():
    d = clean(); d["gaps"][0]["options"] = ["Close with payer outreach"]; d["gaps"][0]["chosen_option"] = "Close with payer outreach"
    assert "lacks 'accept the gap'" in msgs(d) and "lacks 'delay'" in msgs(d)


def test_critical_path_needs_escalation():
    d = clean(); d["gaps"][0]["escalated_to"] = ""
    assert "escalation forum" in msgs(d)


def test_activity_closure_flagged():
    d = clean(); d["gaps"][0]["outcome_when_closed"] = "Outreach completed"
    assert "activity" in msgs(d)


def test_score_at_or_above_bar_is_not_a_gap():
    d = clean(); d["gaps"][0]["score"] = 6
    assert "not a gap by the team's own rule" in msgs(d)


def test_closed_needs_evidence():
    d = clean(); d["gaps"][0]["status"] = "closed"
    assert "closure evidence" in msgs(d)


@pytest.mark.parametrize("key", ["bars", "bars_set_by"])
def test_missing_team_bars_refuse(key):
    d = clean(); d.pop(key)
    with pytest.raises(ValueError):
        m.check(d)


def test_dimension_without_bar_refuses():
    d = clean(); d["gaps"][0]["dimension"] = "field"
    with pytest.raises(ValueError):
        m.check(d)


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "g.json"); json.dump(clean(), open(p, "w"))
        assert subprocess.run([sys.executable, m.__file__, p], capture_output=True).returncode == 0
        bad = clean(); bad.pop("bars"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, m.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    names = sorted(f[:-len(".expected.json")] for f in os.listdir(BASE) if f.endswith(".expected.json"))
    assert len(names) >= 4
    for n in names:
        exp = json.load(open(os.path.join(BASE, n + ".expected.json")))
        doc = json.load(open(os.path.join(BASE, n + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                m.check(doc)
            continue
        found = m.check(doc)["findings"]
        assert len(found) == exp["findings"] and (1 if found else 0) == exp["exit"]
