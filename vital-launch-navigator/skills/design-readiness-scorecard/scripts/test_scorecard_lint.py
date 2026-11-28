import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import scorecard_lint as s  # noqa: E402

BASE = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")


def clean():
    return json.load(open(os.path.join(BASE, "case1-clean.json")))


def msgs(doc):
    return [m for _, m in s.lint(doc)]


def test_clean_scorecard_has_no_findings():
    assert s.lint(clean()) == []


def test_missing_fields_are_gaps_not_filled():
    d = clean(); d["dimensions"][0]["owner"] = ""; d["dimensions"][0]["evidence"] = []; d["dimensions"][0]["outcome"] = ""; d["dimensions"][0]["gate"] = ""
    m = " | ".join(msgs(d))
    assert "owner: [GAP]" in m and "evidence list: [GAP]" in m and "outcome statement: [GAP]" in m and "gate checkpoint: [GAP]" in m


def test_one_dimension_without_weight_is_a_gap_not_a_default():
    d = clean(); d["dimensions"][1].pop("weight"); d["dimensions"][1].pop("weight_set_by")
    assert "weight: [GAP]" in " | ".join(msgs(d))
    assert "weight" not in d["dimensions"][1]


def test_no_team_set_weights_and_bars_refuses():
    d = clean()
    for x in d["dimensions"]:
        for k in ("weight", "weight_set_by", "bar", "bar_set_by"):
            x.pop(k)
    with pytest.raises(ValueError):
        s.lint(d)


def test_bar_or_weight_without_setter_refuses():
    for f in ("bar", "weight"):
        d = clean(); d["dimensions"][0].pop(f + "_set_by")
        with pytest.raises(ValueError):
            s.lint(d)


def test_no_scale_refuses():
    d = clean(); d.pop("scale")
    with pytest.raises(ValueError):
        s.lint(d)


def test_activity_language_and_unaccepted_owner_flagged():
    d = clean(); d["dimensions"][0]["outcome"] = "Access plan completed"; d["dimensions"][1]["owner_accepted"] = False
    m = " | ".join(msgs(d))
    assert "activity" in m and "not accepted ownership" in m


def test_level_without_source_flagged():
    d = clean(); d["scale"]["levels"][0]["source"] = ""
    assert any("source: [GAP]" in m for m in msgs(d))


def test_equal_weights_prompt_a_written_confirmation():
    d = clean(); d["dimensions"][0]["weight"] = 2
    assert any("all weights are equal" in m for m in msgs(d))


def test_acceptance_not_assumed():
    d = clean(); d["accepted_by"] = None
    assert any("prepared, not accepted" in m for m in msgs(d))


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "c.json"); json.dump(clean(), open(p, "w"))
        assert subprocess.run([sys.executable, s.__file__, p], capture_output=True).returncode == 0
        bad = clean(); bad["dimensions"][0].pop("bar_set_by"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, s.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    names = sorted(f[:-len(".expected.json")] for f in os.listdir(BASE) if f.endswith(".expected.json"))
    assert len(names) >= 4
    for n in names:
        exp = json.load(open(os.path.join(BASE, n + ".expected.json")))
        doc = json.load(open(os.path.join(BASE, n + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                s.lint(doc)
            continue
        found = s.lint(doc)
        assert len(found) == exp["findings"] and (1 if found else 0) == exp["exit"]
