import copy, json, os, subprocess, sys, tempfile
import pytest
sys.path.insert(0, os.path.dirname(__file__))
import hallmarks as h  # noqa: E402

OK = {
    "outcome_definition": {"text": "Fictional: placeholder outcome for Asset X", "frozen_before_launch": True, "frozen_by": "Person A"},
    "benchmarks": {"breadth_pct": 40, "return_writing_pct": 50, "depth_pct": 25, "depth_min_patients": 2, "set_by": "Person B"},
    "counts": {"priority_targets": 200, "targets_prescribing": 90, "writers": 90, "writers_writing_again": 54,
               "writers_at_min_patients": 27, "depth_min_patients_used": 2},
    "classification": {"class": "on band", "classified_by": "Person A", "confidence_pct": 70},
}


def mut(**changes):
    d = copy.deepcopy(OK)
    for k, v in changes.items():
        d[k] = v
    return d


def test_clean_input_computes_three_hallmarks():
    result, findings = h.compute(OK)
    assert findings == []
    assert result["breadth"]["value_pct"] == 45.0 and result["breadth"]["meets"] is True
    assert result["return_writing"]["value_pct"] == 60.0
    assert result["depth"]["value_pct"] == 30.0


def test_missing_counts_are_gaps_not_estimated():
    d = copy.deepcopy(OK); d["counts"]["writers_at_min_patients"] = None
    result, findings = h.compute(d)
    assert result["depth"]["value_pct"] is None
    assert any("depth: [GAP]" in m for _, m in findings)


def test_zero_denominator_is_gap():
    d = copy.deepcopy(OK); d["counts"].update({"writers": 0, "writers_writing_again": 0, "writers_at_min_patients": 0})
    _, findings = h.compute(d)
    assert sum("denominator" in m for _, m in findings) == 2


def test_patient_cutoff_mismatch_is_not_comparable():
    d = copy.deepcopy(OK); d["counts"]["depth_min_patients_used"] = 3
    result, findings = h.compute(d)
    assert result["depth"]["value_pct"] is None and any("not comparable" in m for _, m in findings)


def test_no_class_is_a_gap_the_script_never_picks():
    result, findings = h.compute(mut(classification=None))
    assert any(m.startswith("class: [GAP]") for _, m in findings)


def test_refuses_without_benchmarks():
    d = copy.deepcopy(OK); d.pop("benchmarks")
    with pytest.raises(ValueError):
        h.compute(d)


def test_refuses_benchmark_missing_one_value_or_setter():
    d = copy.deepcopy(OK); d["benchmarks"]["depth_pct"] = None
    with pytest.raises(ValueError):
        h.compute(d)
    d = copy.deepcopy(OK); d["benchmarks"]["set_by"] = ""
    with pytest.raises(ValueError):
        h.compute(d)


def test_refuses_unfrozen_definition():
    d = copy.deepcopy(OK); d["outcome_definition"]["frozen_before_launch"] = False
    with pytest.raises(ValueError):
        h.compute(d)


def test_refuses_class_without_name_or_bad_class():
    d = copy.deepcopy(OK); d["classification"]["classified_by"] = ""
    with pytest.raises(ValueError):
        h.compute(d)
    d = copy.deepcopy(OK); d["classification"]["class"] = "excellent"
    with pytest.raises(ValueError):
        h.compute(d)


def test_refuses_numerator_above_denominator():
    d = copy.deepcopy(OK); d["counts"]["targets_prescribing"] = 300
    with pytest.raises(ValueError):
        h.compute(d)


def test_cli_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "i.json")
        json.dump(OK, open(p, "w"))
        assert subprocess.run([sys.executable, h.__file__, p], capture_output=True).returncode == 0
        gap = copy.deepcopy(OK); gap["classification"] = None; json.dump(gap, open(p, "w"))
        assert subprocess.run([sys.executable, h.__file__, p], capture_output=True).returncode == 1
        bad = copy.deepcopy(OK); bad.pop("benchmarks"); json.dump(bad, open(p, "w"))
        assert subprocess.run([sys.executable, h.__file__, p], capture_output=True).returncode == 2


def test_known_answer_cases():
    base = os.path.join(os.path.dirname(__file__), "..", "evals", "known-answer")
    for case in ("case1-clean", "case2-gaps", "case3-refused"):
        exp = json.load(open(os.path.join(base, case + ".expected.json")))
        doc = json.load(open(os.path.join(base, case + ".json")))
        if exp["exit"] == 2:
            with pytest.raises(ValueError):
                h.compute(doc)
            continue
        result, found = h.compute(doc)
        assert len(found) == exp["findings"]
        assert (1 if found else 0) == exp["exit"]
        for name, val in exp.get("values_pct", {}).items():
            assert result[name]["value_pct"] == val
