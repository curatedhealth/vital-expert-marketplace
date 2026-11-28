#!/usr/bin/env python3
"""Compute the three launch hallmarks from prescriber-level counts. Never supplies a benchmark and never classifies.

Input JSON:
{"outcome_definition": {"text", "frozen_before_launch": true, "frozen_by": "<name>"},
 "benchmarks": {"breadth_pct", "return_writing_pct", "depth_pct", "depth_min_patients", "set_by": "<name>"},
 "counts": {"priority_targets", "targets_prescribing", "writers", "writers_writing_again",
            "writers_at_min_patients", "depth_min_patients_used"},
 "classification": null | {"class": "ahead|on band|below band|off track", "classified_by": "<name>", "confidence_pct": 0-100}}

Definitions used (method standards CT-1a to CT-1c; source: ZS metric definitions, verbatim-passages.json VP-E-001 to VP-E-003):
  breadth        = targets_prescribing / priority_targets   (priority targets with at least one new patient through the month)
  return_writing = writers_writing_again / writers          (writers = the month's active writers, those with at least one new patient in the month;
                                                             writers_writing_again = of those, writers who prescribed in any prior month)
  depth          = writers_at_min_patients / writers        (writers who prescribed to at least the team's patient cutoff)

Exit 0: all hallmarks computed and a class entered by a named person. Exit 1: findings (listed, each a [GAP] or a mismatch).
Exit 2: refuses (no frozen outcome definition, a benchmark missing or without a setter, inconsistent counts, or a class without a named classifier).
"""
import json
import sys

CLASSES = ("ahead", "on band", "below band", "off track")
HALLMARKS = (
    ("breadth", "breadth_pct", "targets_prescribing", "priority_targets"),
    ("return_writing", "return_writing_pct", "writers_writing_again", "writers"),
    ("depth", "depth_pct", "writers_at_min_patients", "writers"),
)


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _refuse_checks(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    od = doc.get("outcome_definition")
    if not isinstance(od, dict) or not str(od.get("text") or "").strip():
        raise ValueError("no outcome definition. The class cannot be pre-registered without one fixed before launch.")
    if od.get("frozen_before_launch") is not True or not str(od.get("frozen_by") or "").strip():
        raise ValueError("outcome definition has no freeze record (frozen_before_launch true and a named frozen_by). A definition chosen after the data is seen is refused (FM-CT-4).")
    b = doc.get("benchmarks")
    if not isinstance(b, dict):
        raise ValueError("no benchmarks. The script supplies none; the team sets them.")
    for key in ("breadth_pct", "return_writing_pct", "depth_pct"):
        if not _num(b.get(key)) or not (0 <= b[key] <= 100):
            raise ValueError("benchmark %s missing or not a percent from 0 to 100. The script never supplies a benchmark." % key)
    if not _num(b.get("depth_min_patients")) or b["depth_min_patients"] < 1:
        raise ValueError("benchmarks.depth_min_patients missing. The team sets the patient cutoff for depth.")
    if not str(b.get("set_by") or "").strip():
        raise ValueError("benchmarks have no named setter (set_by). The script does not accept unattributed benchmarks.")
    counts = doc.get("counts")
    if not isinstance(counts, dict):
        raise ValueError("input needs a 'counts' object (missing counts are allowed inside it, not the object)")
    for key, val in counts.items():
        if val is not None and (not _num(val) or val < 0):
            raise ValueError("counts.%s must be a non-negative number or null" % key)
    def le(a, b_):
        return counts.get(a) is None or counts.get(b_) is None or counts[a] <= counts[b_]
    if not (le("targets_prescribing", "priority_targets") and le("writers_writing_again", "writers") and le("writers_at_min_patients", "writers")):
        raise ValueError("inconsistent counts: a numerator exceeds its denominator")
    cl = doc.get("classification")
    if cl is not None:
        if not isinstance(cl, dict) or cl.get("class") not in CLASSES:
            raise ValueError("classification.class must be one of %s" % ", ".join(CLASSES))
        if not str(cl.get("classified_by") or "").strip():
            raise ValueError("a class without a named classifier. People classify; the script records who.")
        cp = cl.get("confidence_pct")
        if not _num(cp) or not (0 <= cp <= 100):
            raise ValueError("classification.confidence_pct must be a percent from 0 to 100")


def compute(doc):
    _refuse_checks(doc)
    b, counts = doc["benchmarks"], doc["counts"]
    result, findings = {}, []
    for name, bkey, num, den in HALLMARKS:
        n, d = counts.get(num), counts.get(den)
        if n is None or d is None:
            result[name] = {"value_pct": None, "benchmark_pct": b[bkey], "meets": None}
            findings.append((name, "%s: [GAP] counts missing (%s, %s); not estimated" % (name, num, den)))
            continue
        if d == 0:
            result[name] = {"value_pct": None, "benchmark_pct": b[bkey], "meets": None}
            findings.append((name, "%s: [GAP] denominator %s is zero" % (name, den)))
            continue
        if name == "depth" and counts.get("depth_min_patients_used") != b["depth_min_patients"]:
            result[name] = {"value_pct": None, "benchmark_pct": b[bkey], "meets": None}
            findings.append((name, "depth: [GAP] counts used a patient cutoff of %r but the team's benchmark uses %r; not comparable" % (counts.get("depth_min_patients_used"), b["depth_min_patients"])))
            continue
        value = 100.0 * n / d
        result[name] = {"value_pct": round(value, 1), "benchmark_pct": b[bkey], "meets": value >= b[bkey]}
    if doc.get("classification") is None:
        findings.append(("class", "class: [GAP] a named person classifies (ahead, on band, below band, off track)"))
    return result, findings


def main(argv):
    if len(argv) != 2:
        print("usage: hallmarks.py trajectory-input.json", file=sys.stderr)
        return 2
    try:
        with open(argv[1], encoding="utf-8") as fh:
            doc = json.load(fh)
        result, findings = compute(doc)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    for name, r in result.items():
        if r["value_pct"] is None:
            print("%s: [GAP]" % name)
        else:
            print("%s: %.1f%% vs team benchmark %s%% (%s)" % (name, r["value_pct"], r["benchmark_pct"], "at or above" if r["meets"] else "below"))
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
