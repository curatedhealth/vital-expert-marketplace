import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import charter_lint as c  # noqa: E402

OK = {
    "sponsor": "Person A",
    "required_functions": ["Medical Affairs", "Marketing", "Market Access"],
    "required_functions_set_by": "Person A",
    "criteria": {"items": ["Clear accountability", "Fit with in-line brand structure"], "set_by": "Person A"},
    "chosen_option": {"option": "Dedicated launch team under a launch lead", "decided_by": "Person A"},
    "mandate": "Lead the launch of Asset X in the markets in scope.",
    "lead": {"name": "Person B", "reports_to": "Person A"},
    "decision_rights": {"strategy": "recommend", "resourcing": "decide", "staffing": "decide"},
    "decision_rights_note": None,
    "roster": [
        {"function": "Medical Affairs", "person": "Person C", "prior_launch_experience": True},
        {"function": "Marketing", "person": "Person D", "prior_launch_experience": False},
        {"function": "Market Access", "person": "Person E", "prior_launch_experience": True},
    ],
    "global_local_split": "Global sets strategy; local adapts execution.",
    "links": {"decision_rights_matrix": "workspace page DRM-1", "forum_calendar": "workspace page FC-1"},
    "exclusions": "Excludes field force sizing, territory design and MSL deployment.",
}


def mut():
    return copy.deepcopy(OK)


def msgs(doc):
    return [m for _, m in c.lint(doc)]


def test_clean_charter_has_no_findings():
    assert c.lint(OK) == []


def test_exclusions_statement_is_not_scanned():
    assert "exclusions" in OK and c.lint(OK) == []


def test_refuses_without_sponsor():
    d = mut(); d["sponsor"] = ""
    with pytest.raises(ValueError):
        c.lint(d)


def test_refuses_without_required_functions_or_setter():
    d = mut(); d.pop("required_functions")
    with pytest.raises(ValueError):
        c.lint(d)
    d = mut(); d["required_functions_set_by"] = ""
    with pytest.raises(ValueError):
        c.lint(d)


@pytest.mark.parametrize("phrase", ["Size the field force by region", "Territory alignment plan", "Deploy MSLs to key centers"])
def test_refuses_excluded_topics(phrase):
    d = mut(); d["mandate"] = phrase
    with pytest.raises(ValueError):
        c.lint(d)


def test_missing_person_and_group_person():
    d = mut(); d["roster"][1]["person"] = ""; d["roster"][2]["person"] = "Access team and finance"
    m = msgs(d)
    assert any("Marketing: person [GAP]" in x for x in m) and any("not a group" in x for x in m)


def test_missing_required_function_row():
    d = mut(); d["roster"].pop(0)
    assert any("Medical Affairs: [GAP]" in x for x in msgs(d))


def test_unknown_experience_is_gap_not_filled():
    d = mut(); d["roster"][0]["prior_launch_experience"] = None
    assert any("prior-launch experience [GAP]" in x for x in msgs(d))


def test_lead_without_resourcing_rights_needs_a_named_reason():
    d = mut(); d["decision_rights"]["resourcing"] = "recommend"
    assert any("FM-OG-1" in x for x in msgs(d))
    d["decision_rights_note"] = {"text": "Budget stays with the in-line brand head.", "by": "Person A"}
    assert not any("FM-OG-1" in x for x in msgs(d))


def test_invalid_rights_word_and_decider_not_sponsor():
    d = mut(); d["decision_rights"]["strategy"] = "approve"; d["chosen_option"]["decided_by"] = "Person B"
    m = msgs(d)
    assert any("not one of" in x for x in m) and any("not the sponsor" in x for x in m)


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, "c.json")
        json.dump(OK, open(f, "w"))
        assert subprocess.run([sys.executable, c.__file__, f], capture_output=True).returncode == 0
        g = mut(); g["mandate"] = ""; json.dump(g, open(f, "w"))
        assert subprocess.run([sys.executable, c.__file__, f], capture_output=True).returncode == 1
        b = mut(); b["sponsor"] = ""; json.dump(b, open(f, "w"))
        assert subprocess.run([sys.executable, c.__file__, f], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps", "case3-refused"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                c.lint(doc)
            continue
        found = c.lint(doc)
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
