#!/usr/bin/env python3
"""Cascade team-entered prices through team-entered referencing rules for each candidate launch sequence. Supplies no price, rule, basket or factor; never recommends a sequence.

Input JSON:
{"asset","portfolio_lead","market_access_lead","currency",
 "markets":{"ID":{"net_price","price_set_by","caps_at_reference":true|false,
                  "rule":null | {"type":"minimum"|"average"|"lowest_three","factor":0..1 (lowest_three only),"basket":["ID",...],"source":"<Market Access file or table>"},
                  "time_to_access_days":number|null,"mfn_exposure":"yes"|"no"|"unknown"}},
 "benchmark":{"median_days":number,"source":"<text>"} | null,
 "sequences":[{"name","order":[["ID",...],...]}]}      order is a list of waves; an empty order is a defer / do-nothing sequence.
A market's referenced price comes only from basket members launched in EARLIER waves of the same sequence:
  minimum = lowest of those prices; average = mean of them; lowest_three = factor x mean of the lowest three of them (the reading of "90% of the lowest 3" is [CHECK]).
Effective price = min(net_price, referenced price) when the Market Access lead states caps_at_reference true, else net_price. Effective prices feed later waves.
Exit 0: no findings. Exit 1: findings (listed). Exit 2: refuses (missing price, setter, rule source, unknown rule type, malformed input).
"""
import json
import sys

RULES = ("minimum", "average", "lowest_three")
MFN = ("yes", "no", "unknown")


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _name(x):
    return bool(str(x or "").strip())


def parse(doc):
    if not isinstance(doc, dict):
        raise ValueError("input must be a JSON object")
    if not _name(doc.get("currency")):
        raise ValueError("currency label missing. The team states the unit; the script converts nothing.")
    mk = doc.get("markets")
    if not isinstance(mk, dict) or not mk:
        raise ValueError("input needs a non-empty 'markets' object")
    for k, v in mk.items():
        if not isinstance(v, dict):
            raise ValueError("market %r is not an object" % k)
        if not _num(v.get("net_price")) or v["net_price"] <= 0:
            raise ValueError("market %r: net_price missing or not above zero. The team enters it; the script estimates none." % k)
        if not _name(v.get("price_set_by")):
            raise ValueError("market %r: price has no named setter" % k)
        if "rule" not in v:
            raise ValueError("market %r: 'rule' must be present (null for a market that references no other price). The script assumes none." % k)
        r = v["rule"]
        if r is not None:
            if not isinstance(r, dict):
                raise ValueError("market %r: rule must be null or an object" % k)
            if r.get("type") not in RULES:
                raise ValueError("market %r: unknown rule type %r. Allowed: %s." % (k, r.get("type"), ", ".join(RULES)))
            if not _name(r.get("source")):
                raise ValueError("market %r: rule has no source. The Market Access owner hands over the cascade inputs; the script estimates none." % k)
            b = r.get("basket")
            if not isinstance(b, list) or not b or any(x not in mk or x == k for x in b) or len(set(b)) != len(b):
                raise ValueError("market %r: basket must list other known markets once each" % k)
            if r["type"] == "lowest_three":
                if not _num(r.get("factor")) or not (0 < r["factor"] <= 1):
                    raise ValueError("market %r: lowest_three needs a factor above 0 and at most 1, entered by the team" % k)
            if not isinstance(v.get("caps_at_reference"), bool):
                raise ValueError("market %r: caps_at_reference must be stated true or false by the Market Access lead" % k)
        if v.get("mfn_exposure") not in MFN:
            raise ValueError("market %r: mfn_exposure must be one of %s (use unknown if the view is not yet supplied)" % (k, ", ".join(MFN)))
        t = v.get("time_to_access_days")
        if t is not None and (not _num(t) or t < 0):
            raise ValueError("market %r: time_to_access_days must be a number or null" % k)
    bm = doc.get("benchmark")
    if bm is not None and (not isinstance(bm, dict) or not _num(bm.get("median_days")) or not _name(bm.get("source"))):
        raise ValueError("benchmark must be null or {median_days, source}")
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
        if not isinstance(order, list) or any(not isinstance(w, list) or not w for w in order):
            raise ValueError("sequence %r: order must be a list of non-empty waves (empty list = defer)" % n)
        flat = [m for w in order for m in w]
        if len(set(flat)) != len(flat) or any(m not in mk for m in flat):
            raise ValueError("sequence %r: order must list known markets once each" % n)
    return mk, bm, seqs


def _ref(rule, prices):
    got = sorted(prices[m] for m in rule["basket"] if m in prices)
    if not got:
        return None, False
    if rule["type"] == "minimum":
        return got[0], False
    if rule["type"] == "average":
        return sum(got) / len(got), False
    low = got[:3]
    return rule["factor"] * sum(low) / len(low), len(low) < 3


def compute(doc):
    mk, bm, seqs = parse(doc)
    out = []
    for s in seqs:
        prices, rows, short = {}, [], False
        for wi, wave in enumerate(s["order"], 1):
            new = {}
            for m in wave:
                v = mk[m]
                ref, few = (None, False)
                if v["rule"] is not None:
                    ref, few = _ref(v["rule"], prices)
                    short = short or (few and ref is not None)
                eff = v["net_price"]
                if ref is not None and v["caps_at_reference"] and ref < eff:
                    eff = ref
                new[m] = eff
                gap = None
                if v.get("time_to_access_days") is not None and bm:
                    gap = v["time_to_access_days"] - bm["median_days"]
                rows.append({"wave": wi, "market": m, "net_price": v["net_price"], "referenced_price": ref, "effective_price": eff,
                             "erosion_pct": round((v["net_price"] - eff) / v["net_price"] * 100, 6), "few_basket_prices": few and ref is not None,
                             "days_vs_benchmark": gap, "mfn_exposure": v["mfn_exposure"]})
            prices.update(new)
        out.append({"name": s["name"], "waves": s["order"], "rows": rows, "not_launched": sorted(set(mk) - set(prices)), "short_basket": short})
    return out


def lint(doc):
    mk, bm, seqs = parse(doc)
    f = []
    if not _name(doc.get("portfolio_lead")):
        f.append(("portfolio_lead", "portfolio_lead: [GAP]"))
    if not _name(doc.get("market_access_lead")):
        f.append(("market_access_lead", "market_access_lead: [GAP] (confirms the cascade inputs)"))
    if not any(not s["order"] for s in seqs):
        f.append(("sequences", "no defer or do-nothing sequence: [GAP] (the team must show one or record why not)"))
    sizes = [sum(len(w) for w in s["order"]) for s in seqs]
    if 1 not in sizes:
        f.append(("sequences", "no single-market sequence: [GAP] (the team must show one or record why not)"))
    if len(mk) not in sizes:
        f.append(("sequences", "no sequence that launches in every listed market: [GAP] (the team must show one or record why not)"))
    if bm is None:
        f.append(("benchmark", "benchmark: [GAP] (access-time comparison not run)"))
    for k, v in sorted(mk.items()):
        if v["mfn_exposure"] == "unknown":
            f.append((k, "mfn_exposure: [GAP] (Market Access supplies the view)"))
        if v.get("time_to_access_days") is None:
            f.append((k, "time_to_access_days: [GAP]"))
        if v["rule"] is not None and v["rule"]["type"] == "lowest_three":
            f.append((k, "lowest_three reading (factor applied to the mean of the lowest three) is [CHECK]: the abstract does not define it"))
    for r in compute(doc):
        if r["short_basket"]:
            f.append((r["name"], "a lowest_three rule had fewer than three basket prices launched earlier [CHECK]"))
    return f


def main(argv):
    if len(argv) != 2:
        print("usage: price_cascade.py cascade-input.json", file=sys.stderr)
        return 2
    try:
        doc = json.load(open(argv[1], encoding="utf-8"))
        res = compute(doc)
        findings = lint(doc)
    except (ValueError, OSError, json.JSONDecodeError, AttributeError) as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    cur = doc["currency"]
    print("Cascaded prices on the team's prices and rules (arithmetic, not a recommendation; currency %s):" % cur)
    for r in res:
        print("Sequence %s%s" % (r["name"], " (defer / do nothing)" if not r["waves"] else ""))
        for x in r["rows"]:
            ref = "no earlier reference" if x["referenced_price"] is None else "referenced %s" % round(x["referenced_price"], 6)
            gap = "" if x["days_vs_benchmark"] is None else "; access %+d days vs benchmark" % x["days_vs_benchmark"]
            print("  wave %d %s: entered %s, %s, effective %s, erosion %s%%%s; MFN %s" % (x["wave"], x["market"], x["net_price"], ref, round(x["effective_price"], 6), round(x["erosion_pct"], 4), gap, x["mfn_exposure"]))
        if r["not_launched"]:
            print("  not launched: %s" % ", ".join(r["not_launched"]))
    print("No sequence is recommended. The portfolio lead decides; the Market Access lead confirms the inputs.")
    for where, msg in findings:
        print("%s: %s" % (where, msg))
    print("findings: %d" % len(findings))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
