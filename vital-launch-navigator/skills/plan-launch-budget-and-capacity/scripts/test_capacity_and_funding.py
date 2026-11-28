import copy, hashlib, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import capacity_plan as c  # noqa: E402
import staged_funding as f  # noqa: E402

KA = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")


def load(n):
    return json.load(open(os.path.join(KA, n + ".json")))


CAP = load("case1-capacity-clean")
FUND = load("case3-funding-clean")


def cl(d):
    return copy.deepcopy(d)


def cmsgs(d):
    return [m for _, m in c.check(d)[0]]


def fmsgs(d):
    return [m for _, m in f.check(d)[0]]


def test_clean_cases():
    assert c.check(CAP)[0] == []
    assert f.check(FUND)[0] == []


def test_capacity_refuses_without_named_people_unit_or_steps():
    for key in ("sponsor", "finance_owner", "unit"):
        d = cl(CAP); d[key] = ""
        with pytest.raises(ValueError):
            c.check(d)
    d = cl(CAP); d["steps"] = []
    with pytest.raises(ValueError):
        c.check(d)
    d = cl(CAP); d["sponsor"] = "AI"
    with pytest.raises(ValueError):
        c.check(d)


def test_capacity_refuses_field_force_and_claimed_approval_and_bad_numbers():
    d = cl(CAP); d["functions"][0]["name"] = "Field force sizing"
    with pytest.raises(ValueError):
        c.check(d)
    d = cl(CAP); d["status"] = "approved"
    with pytest.raises(ValueError):
        c.check(d)
    d = cl(CAP); d["steps"][0]["demand"]["Function One"] = -1
    with pytest.raises(ValueError):
        c.check(d)
    d = cl(CAP); d["steps"][0]["demand"]["Function One"] = "six"
    with pytest.raises(ValueError):
        c.check(d)


def test_over_allocation_and_gap_flagged():
    d = cl(CAP); d["steps"][0]["demand"]["Function One"] = 99
    assert any("over-allocated" in m for m in cmsgs(d))
    d = cl(CAP); d["steps"][0]["capacity"].pop("Function One")
    assert any("capacity: [GAP]" in m for m in cmsgs(d))
    d = cl(CAP); d["steps"][1]["capacity"] = {}
    assert any("sequence check stores nothing" in m for m in cmsgs(d))


def test_export_only_when_complete():
    findings, export = c.check(CAP)
    assert export and set(export[0]) == {"id", "depends_on", "capacity"}
    d = cl(CAP); d["steps"][1]["capacity"] = {}
    assert c.check(d)[1] is None


def test_unknown_function_dependency_and_head():
    d = cl(CAP); d["steps"][0]["demand"]["Nope"] = 1
    assert any("not in the function list" in m for m in cmsgs(d))
    d = cl(CAP); d["steps"][1]["depends_on"] = ["S9"]
    assert any("not a step" in m for m in cmsgs(d))
    d = cl(CAP); d["functions"][0]["head"] = ""
    assert any("head: [GAP]" in m for m in cmsgs(d))


def test_funding_refuses():
    for key in ("sponsor", "finance_owner", "currency"):
        d = cl(FUND); d[key] = ""
        with pytest.raises(ValueError):
            f.check(d)
    d = cl(FUND); d["released"] = True
    with pytest.raises(ValueError):
        f.check(d)
    d = cl(FUND); d["tranches"][0]["amount"] = -5
    with pytest.raises(ValueError):
        f.check(d)
    d = cl(FUND); d["tranches"][0]["release_rule"] = "Hire MSL teams"
    with pytest.raises(ValueError):
        f.check(d)


def test_funding_findings():
    d = cl(FUND); d["total_budget"] = 999
    assert any("sum to" in m for m in fmsgs(d))
    d = cl(FUND); d["tranches"].pop()
    assert any("no tranche" in m for m in fmsgs(d))
    d = cl(FUND); d["tranches"][0]["gate"] = "GX"
    assert any("not in the gate list" in m for m in fmsgs(d))
    d = cl(FUND); d["tranches"][0]["rule_set_by"] = ""
    assert any("rule_set_by" in m for m in fmsgs(d))


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "p.json")
        for mod, doc, bad_key in ((c, CAP, "sponsor"), (f, FUND, "sponsor")):
            json.dump(doc, open(p, "w"))
            assert subprocess.run([sys.executable, mod.__file__, p], capture_output=True).returncode == 0
            b = cl(doc); b[bad_key] = ""; json.dump(b, open(p, "w"))
            assert subprocess.run([sys.executable, mod.__file__, p], capture_output=True).returncode == 2
        b = cl(CAP); b["steps"][0]["demand"]["Function One"] = 99; json.dump(b, open(p, "w"))
        assert subprocess.run([sys.executable, c.__file__, p], capture_output=True).returncode == 1


def test_known_answer_cases_and_checksums():
    for line in open(os.path.join(KA, "CHECKSUMS.sha256")):
        digest, name = line.split()
        assert hashlib.sha256(open(os.path.join(KA, name), "rb").read()).hexdigest() == digest
    for case in ("case1-capacity-clean", "case2-capacity-gaps", "case3-funding-clean", "case4-funding-gaps"):
        exp = load(case + ".expected")
        mod = c if exp["script"] == "capacity_plan" else f
        found = mod.check(load(case))[0]
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
