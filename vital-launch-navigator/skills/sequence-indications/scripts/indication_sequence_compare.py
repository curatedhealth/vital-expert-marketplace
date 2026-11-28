#!/usr/bin/env python3
"""Compare team-named indication sequences on cannibalization-adjusted value. Never supplies a value, a coefficient or a combining rule; never recommends a sequence.

Input JSON:
{"asset","portfolio_lead",
 "indications":{"ID":{"low","base","high","value_set_by","rule_flags":[{"rule","source","effective_date_cited"}]}},
 "cannibalization":{"combine":"multiplicative"|"additive","set_by":"<name>",
                    "pairs":[{"earlier","later","coefficient":0..1}]},
 "sequences":[{"name","order":["ID",...],"doctrine":"broad-first"|"narrow-first"|<team label>}]}
Later indication value = stand-alone value x product of (1 - c) over earlier ones (multiplicative) or x (1 - sum of c) (additive), per band.
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refuses (missing finance value or setter, missing coefficient for a pair that occurs, no combining rule, malformed input).
"""
import json
import sys

BANDS = ("low", "base", "high")
COMBINE = ("multiplicative", "additive")
DOCTRINES = ("broad-first", "narrow-first")


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def parse(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    inds = doc.get("indications")
    if not isinstance(inds, dict) or not inds:
        raise ValueError("input needs a non-empty 'indications' object")
    for k, v in inds.items():
        if not isinstance(v, dict):
            raise ValueError("indication %r is not an object" % k)
        for b in BANDS:
            if not _num(v.get(b)) or v[b] < 0:
                raise ValueError("indication %r: %s value is missing or invalid. Finance supplies values; the script estimates none." % (k, b))
        if not (v["low"] <= v["base"] <= v["high"]):
            raise ValueError("indication %r: needs low <= base <= high as entered by finance" % k)
        if not str(v.get("value_set_by") or "").strip():
            raise ValueError("indication %r: values without a named setter. The script does not accept unattributed values." % k)
    can = doc.get("cannibalization")
    if not isinstance(can, dict):
        raise ValueError("no 'cannibalization' object. Finance enters coefficients; the script supplies none.")
    if can.get("combine") not in COMBINE:
        raise ValueError("cannibalization.combine must be one of %s, chosen by the team. The script has no default rule." % ", ".join(COMBINE))
    if not str(can.get("set_by") or "").strip():
        raise ValueError("cannibalization coefficients have no named setter. The script does not accept unattributed coefficients.")
    coef = {}
    for p in can.get("pairs") or []:
        a, l, c = p.get("earlier"), p.get("later"), p.get("coefficient")
        if a not in inds or l not in inds or a == l:
            raise ValueError("pair %r -> %r names an unknown indication or the same one twice" % (a, l))
        if not _num(c) or c < 0 or c > 1:
            raise ValueError("pair %r -> %r: coefficient must be a number between 0 and 1" % (a, l))
        coef[(a, l)] = c
    seqs = doc.get("sequences")
    if not isinstance(seqs, list) or not seqs:
        raise ValueError("no candidate sequences. The team names them; the script generates none.")
    names = set()
    for s in seqs:
        n = str(s.get("name") or "").strip()
        if not n or n in names:
            raise ValueError("every sequence needs a unique name")
        names.add(n)
        order = s.get("order")
        if not isinstance(order, list) or not order or len(set(order)) != len(order) or any(i not in inds for i in order):
            raise ValueError("sequence %r: order must list known indications once each" % n)
        for i, later in enumerate(order):
            for earlier in order[:i]:
                if (earlier, later) not in coef:
                    raise ValueError("sequence %r: no coefficient for %r then %r. Finance enters every pair that occurs; zero is a valid entry." % (n, earlier, later))
    return inds, can["combine"], coef, seqs


def _total(inds, combine, coef, order, band, seq_name):
    t = 0.0
    for i, ind in enumerate(order):
        cs = [coef[(e, ind)] for e in order[:i]]
        if combine == "multiplicative":
            f = 1.0
            for c in cs:
                f *= (1 - c)
        else:
            if sum(cs) > 1:
                raise ValueError("sequence %r: additive coefficients for %r sum above 1" % (seq_name, ind))
            f = 1 - sum(cs)
        t += inds[ind][band] * f
    return t


def compute(doc):
    inds, combine, coef, seqs = parse(doc)
    rows = []
    for s in seqs:
        rows.append({"name": s["name"], "doctrine": s.get("doctrine"), "order": list(s["order"]),
                     "totals": {b: _total(inds, combine, coef, s["order"], b, s["name"]) for b in BANDS}})
    for b in BANDS:
        for r in rows:
            r.setdefault("ranks", {})[b] = 1 + sum(1 for o in rows if round(o["totals"][b], 9) > round(r["totals"][b], 9))
    for r in rows:
        r["rank_changes"] = len({r["ranks"][b] for b in BANDS}) > 1
        r["tied_with"] = sorted(o["name"] for o in rows if o is not r and any(round(o["totals"][b], 9) == round(r["totals"][b], 9) for b in BANDS))
    return rows


def lint(doc):
    inds, combine, coef, seqs = parse(doc)
    f = []
    if not str(doc.get("portfolio_lead") or "").strip():
        f.append(("portfolio_lead", "portfolio_lead: [GAP]"))
    present = {str(s.get("doctrine") or "").strip() for s in seqs}
    for d in DOCTRINES:
        if d not in present:
            f.append(("doctrine", "%s: [GAP] (no candidate sequence follows it; the team must show both doctrines or record why not)" % d))
    for s in seqs:
        miss = sorted(set(inds) - set(s["order"]))
        if miss:
            f.append((s["name"], "sequence omits indications %s; totals are not comparable with sequences that include them" % ", ".join(miss)))
    for k, v in sorted(inds.items()):
        for fl in v.get("rule_flags") or []:
            if not str(fl.get("source") or "").strip() or not str(fl.get("effective_date_cited") or "").strip():
                f.append((k, "rule %r: source or effective date not cited [CHECK]" % fl.get("rule")))
    return f


def main(argv):
    if len(argv) != 2:
        print("usage: indication_sequence_compare.py sequence-input.json", file=sys.stderr)
        return 2
    try:
        doc = json.load(open(argv[1], encoding="utf-8"))
        rows = compute(doc)
        findings = lint(doc)
    except (ValueError, OSError, json.JSONDecodeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print("Cannibalization-adjusted totals (finance-entered values and coefficients; arithmetic, not a recommendation):")
    for r in rows:
        t = r["totals"]
        print("  %s [%s] order %s: low %s, base %s, high %s; rank low/base/high %s/%s/%s%s%s" % (
            r["name"], r["doctrine"] or "doctrine [GAP]", ">".join(r["order"]), round(t["low"], 6), round(t["base"], 6), round(t["high"], 6),
            r["ranks"]["low"], r["ranks"]["base"], r["ranks"]["high"],
            "; rank changes between bands" if r["rank_changes"] else "", ("; ties with " + ", ".join(r["tied_with"])) if r["tied_with"] else ""))
    print("No sequence is recommended. The portfolio lead decides.")
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
