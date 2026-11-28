#!/usr/bin/env python3
"""Evidence-chain checks for a mechanism register (skill F). Deterministic, offline.

Usage: mechanism_check.py input.json [--pretty] [--rules PATH]
Exit 0 ok, 1 input rule violation (E_*), 2 usage or file error.

What it computes (no probability, no score, no go/no-go):
  - the link from target to disease, graded by the best human evidence supplied (human_genetic, clinical_pharmacology, none) and
    whether the chain rests on preclinical evidence alone;
  - ARRIVE 2.0 Essential 10 completeness per animal study (reported / not reported / not assessable);
  - independence of each reproduction (an organization different from the originator, F-ENG1) and, where the inputs give both effects as
    numbers on the same measure, its degree: both results and the relative difference (F-ENG7, skill rule F-R24);
  - whether target engagement was shown with a pharmacodynamic biomarker in humans (BEST glossary definition);
  - class precedent coverage: failures and class safety warnings that the differentiation must address;
  - causal-gene confidence of each human genetic row (a description of the evidence, never a probability);
  - the exposure-to-engagement chain: exposure at the site of action, target binding, functional activity, each shown in humans or not;
  - on-target (target-related) safety prompts from human and animal biology: genetic phenotypes, tissue expression, knockout phenotype;
  - script_flags: every flag above in one list, to be copied word for word into the register (skill rule F-R17).
A row whose source is [CHECK] or [GAP] is recorded but never counted (skill rule F-R13): it does not raise the evidence-chain grade, make an
engagement link "shown", make an on-target item sourced, count as a human pharmacodynamic biomarker, an independent reproduction or a
sourced differentiation. ARRIVE items missing from a summary-only source (source_kind "summary") are not assessable, not "not reported"
(rule ARRIVE-FULL-REPORT, skill rule F-R3).
A rule computes only if its status in references/rules/mechanism-rules.json is VERIFIED; otherwise
the script prints a [CHECK] message and does not apply it. The scientific go/no-go is HUMAN ONLY.
"""
import json
import sys
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["target.name"]
HERE = Path(__file__).resolve().parent
DEFAULT_RULES = HERE.parent / "references" / "rules" / "mechanism-rules.json"
# --- ENGINEERING RULES (no external source; each has an F-ENG id in SKILL.md, and an output cites that id, never this file) ---
# HUMAN_KINDS: the two kinds of human evidence that the chain grade recognizes; a house taxonomy that separates genetic association
#   (the evidence type studied in VP-F-001 to VP-F-003) from human pharmacology; anything else is graded "preclinical_only" or "none".
HUMAN_KINDS = ("human_genetic", "clinical_pharmacology")
# OUTCOMES: closed set for class-precedent outcomes, so that adverse precedents (failed, withdrawn, class warning) can be counted; the
#   class-warning outcome reflects the documented case in VP-F-050 and VP-F-051.
OUTCOMES = ("approved", "failed_efficacy", "failed_safety", "class_safety_warning", "ongoing", "withdrawn")
# REPRO: closed set for the result of a reproduction attempt; partial exists because VP-F-041 and VP-F-042 show replications can match in direction but not in size.
REPRO = ("reproduced", "not reproduced", "partial")
# BIOMARKER_TYPES: the only type the engagement check counts is "pharmacodynamic", defined in VP-F-075 (verified); "other" holds every other marker.
#   "[GAP]" (added round 3): the inputs do not say what type the marker is; it is never set to "other" or "pharmacodynamic" by the person
#   building the input (skill rule F-R23) and it does not count as a pharmacodynamic marker.
BIOMARKER_TYPES = ("pharmacodynamic", "other", "[GAP]")
# EVIDENCE_BASIS (added 7 November 2026): closed set naming what a class safety warning rests on for one agent. The three values are the plugin's;
#   they separate a randomized safety trial, pharmacovigilance or pooled analyses, and extrapolation from shared mechanism, because the review in VP-F-122 says
#   the strongest causal evidence is molecule-specific while signals for other agents come mainly from pharmacovigilance and less comparable data.
EVIDENCE_BASIS = ("randomized_safety_trial", "pharmacovigilance_or_pooled", "mechanistic_extrapolation")
# CAUSAL_GENE_CONFIDENCE: closed set naming how clearly a genetic association points to this gene. The labels are the plugin's; the distinction rests on
#   VP-F-150 (causal genes clear for Mendelian traits and coding variants), VP-F-142 (sensitivity to variant-to-gene mapping confidence) and VP-F-152
#   (most GWAS associations are to noncoding variants). Never converted into a probability.
CAUSAL_GENE_CONFIDENCE = ("mendelian_or_coding_variant", "gwas_locus_gene_mapped", "gwas_locus_unmapped", "[GAP]")
# ENGAGEMENT_PILLARS / ENGAGEMENT_STATES: the three links of the chain from dose to effect. Named together in VP-F-173 (abstract only, PARTIAL; a prompt);
#   the question is asked in open full text by GOT-IT (VP-F-169 exposure linked to efficacy via target engagement; VP-F-172 engagement in patients).
#   The four states are the plugin's.
ENGAGEMENT_PILLARS = ("exposure_at_site", "target_binding", "functional_activity")
ENGAGEMENT_STATES = ("shown_in_humans", "shown_in_animals_only", "not_shown", "[GAP]")
# ON_TARGET_ITEMS: GOT-IT AB2 target-related safety prompts (VP-F-164 to VP-F-168); the field names are the plugin's.
ON_TARGET_ITEMS = ("genetic_phenotypes", "tissue_expression", "knockout_phenotype")
# SOURCE_KINDS: what a preclinical source is. "full_report" (study report or full paper: the manuscript ARRIVE grades, VP-F-023, VP-F-024) or "summary"
#   (slide, abstract, poster, deck, notes). The two labels are the plugin's.
SOURCE_KINDS = ("full_report", "summary")
FLAG_MARKERS = ("[CHECK]", "[GAP]")
# F-ENG7 (degree of a repeat): relative difference = (original effect - repeat effect) / original effect x 100, rounded to a whole percent
#   (Python round, half to even); ratio = repeat / original to two decimals. Computed only when both effects are numbers on the same measure taken
#   from the inputs, both have the same sign and the original is not zero; never from a [CHECK] or [GAP] value or row (F-R13). Basis: the result
#   of a replication is a degree, not pass/fail (VP-F-101), and replication effect sizes are compared with the original as a percentage smaller
#   (VP-F-041); the formula and the rounding are the plugin's.
DEGREE_RULE = "F-ENG7"


def real_source(x):
    """True when x carries a source that is not a [CHECK] or [GAP] marker (skill rule F-R13: flagged values never feed a count or a state)."""
    if not isinstance(x, dict):
        return False
    s = x.get("source")
    if not s or (isinstance(s, str) and s.strip() in FLAG_MARKERS):
        return False
    if isinstance(s, list):
        return all(isinstance(e, dict) and e.get("ref") and str(e.get("ref")).strip() not in FLAG_MARKERS for e in s) and len(s) > 0
    return True


class InputError(Exception):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


class Rules:
    def __init__(self, path):
        data = json.loads(Path(path).read_text())
        self.rules = {r["id"]: r for r in data["rules"]}
        self.messages = []

    def get(self, rid):
        r = self.rules.get(rid)
        if r is None or r.get("status") != "VERIFIED":
            msg = f"[CHECK] rule {rid} is disabled (status {r.get('status') if r else 'absent'}); not applied"
            if msg not in self.messages:
                self.messages.append(msg)
            return None
        return r


def evidence_chain(inp, gaps):
    items = [h for h in inp.get("human_evidence", []) or [] if h.get("kind") in HUMAN_KINDS and real_source(h)]
    flagged = [h for h in inp.get("human_evidence", []) or [] if h.get("kind") in HUMAN_KINDS and h.get("source") and not real_source(h)]
    for h in flagged:
        gaps.append({"field": f"human evidence {h.get('id')} source", "consequence": "the source is marked [CHECK] or [GAP]; the row is recorded but does not count toward the evidence-chain grade until a person traces it (F-R13)"})
    kinds = {h["kind"] for h in items}
    pre = [p for p in inp.get("preclinical", []) or [] if real_source(p)]
    if "human_genetic" in kinds:
        link = "human_genetic"
    elif "clinical_pharmacology" in kinds:
        link = "clinical_pharmacology"
    elif pre:
        link = "preclinical_only"
        gaps.append({"field": "human_evidence", "consequence": "the link from target to disease rests on preclinical evidence alone; translation to patients is untested in the evidence supplied"})
    else:
        link = "none"
        gaps.append({"field": "human_evidence and preclinical", "consequence": "no sourced evidence links the target to the disease; the rationale cannot be assessed"})
    return {"link": link, "human_evidence_items": len(items), "kinds": sorted(kinds)}


def genetic_confidence(inp, rules, gaps):
    """Causal-gene confidence per sourced human genetic row (rule GENETIC-CONFIDENCE). A description, not a grade of the asset."""
    r = rules.get("GENETIC-CONFIDENCE")
    out = []
    for h in inp.get("human_evidence", []) or []:
        if h.get("kind") != "human_genetic":
            continue
        c = h.get("causal_gene_confidence")
        if c is not None and c not in CAUSAL_GENE_CONFIDENCE:
            raise InputError("E_GENETIC", f"human evidence {h.get('id')}: causal_gene_confidence {c!r}")
        if r is None:
            out.append({"id": h.get("id"), "causal_gene_confidence": "not assessed: rule disabled"})
            continue
        c = c or "[GAP]"
        out.append({"id": h.get("id"), "causal_gene_confidence": c})
        if c == "[GAP]":
            gaps.append({"field": f"human evidence {h.get('id')} causal-gene confidence", "consequence": "whether the association points to this gene (Mendelian or coding variant) or only to a locus cannot be told; genetic support was weaker where gene mapping was less certain (VP-F-142, VP-F-150)"})
        elif c == "gwas_locus_unmapped":
            gaps.append({"field": f"human evidence {h.get('id')} variant-to-gene mapping", "consequence": "the association is to a locus not mapped to this gene; most GWAS associations are to noncoding variants (VP-F-152)"})
    return out


def engagement_chain(inp, rules, gaps):
    """Exposure at the site of action, target binding and functional activity (rule EXPOSURE-ENGAGEMENT)."""
    r = rules.get("EXPOSURE-ENGAGEMENT")
    if r is None:
        return {"status": "not assessed: rule disabled"}
    chain = inp.get("engagement") or {}
    out = {}
    for k in ENGAGEMENT_PILLARS:
        item = chain.get(k) or {}
        st = item.get("state", "[GAP]")
        if st not in ENGAGEMENT_STATES:
            raise InputError("E_ENGAGEMENT", f"engagement.{k}: state {st!r}")
        if st in ("shown_in_humans", "shown_in_animals_only") and not real_source(item):
            if item.get("source"):
                gaps.append({"field": f"engagement chain: {k.replace('_', ' ')} source", "consequence": "the link is claimed as shown but its source is marked [CHECK] or [GAP]; it is not counted as shown (F-R13)"})
            st = "[GAP]"
        out[k] = st
        if st != "shown_in_humans":
            gaps.append({"field": f"engagement chain: {k.replace('_', ' ')} in humans", "consequence": "if the clinical data are negative it may not be possible to tell whether the mechanism was tested; GOT-IT asks that tissue concentration be adequate and linked to efficacy and that target engagement be shown in patients (VP-F-169, VP-F-172)"})
    out["all_shown_in_humans"] = all(out[k] == "shown_in_humans" for k in ENGAGEMENT_PILLARS)
    return out


def on_target_safety(inp, rules, gaps):
    """GOT-IT AB2 target-related safety prompts (rule GOTIT-AB2-ON-TARGET): what human and animal biology says about modulating the target."""
    r = rules.get("GOTIT-AB2-ON-TARGET")
    if r is None:
        return {"status": "not assessed: rule disabled"}
    ot = inp.get("on_target_safety") or {}
    out = {}
    for k in ON_TARGET_ITEMS:
        item = ot.get(k)
        ok = isinstance(item, dict) and (item.get("finding") or "").strip() and real_source(item)
        flagged = isinstance(item, dict) and (item.get("finding") or "").strip() and item.get("source") and not ok
        out[k] = "sourced" if ok else ("[CHECK]" if flagged else "[GAP]")
        if flagged:
            gaps.append({"field": f"on-target safety: {k.replace('_', ' ')} source", "consequence": "a finding is given but its source is marked [CHECK] or [GAP]; it is not counted as a sourced finding (F-R13)"})
        if not ok:
            gaps.append({"field": f"on-target safety: {k.replace('_', ' ')}", "consequence": "a target-related safety risk from modulating the target is not examined in the evidence supplied (GOT-IT AB2, VP-F-164 to VP-F-168); class precedent alone does not cover it"})
    return out


def arrive(inp, rules, gaps):
    r = rules.get("ARRIVE-ESSENTIAL-10")
    out = []
    studies = inp.get("preclinical", []) or []
    for s in studies:
        if r is None:
            out.append({"id": s.get("id"), "arrive": "not assessed: rule disabled"})
            continue
        items = r["items"]
        flags = dict(s.get("arrive") or {})
        bad = [k for k in flags if k not in items]
        if bad:
            raise InputError("E_ARRIVE", f"study {s.get('id')}: item names outside the Essential 10: {bad}")
        kind = s.get("source_kind")
        if kind is not None and kind not in SOURCE_KINDS:
            raise InputError("E_ARRIVE", f"study {s.get('id')}: source_kind {kind!r} (one of {list(SOURCE_KINDS)})")
        summary_only = []
        if kind == "summary":
            full = rules.get("ARRIVE-FULL-REPORT")
            if full is not None:
                summary_only = [i for i in items if flags.get(i) is False]
                for i in summary_only:
                    flags[i] = None
        reported = [i for i in items if flags.get(i) is True]
        missing = [i for i in items if flags.get(i) is False]
        not_assessed = [i for i in items if flags.get(i) is None]
        grid = {i: ("reported" if flags.get(i) is True else "not reported" if flags.get(i) is False else "not assessable") for i in items}
        row = {"id": s.get("id"), "reported": len(reported), "of": len(items), "not_reported": missing, "not_assessable": not_assessed, "items": grid}
        if kind == "summary":
            row["source_kind"] = "summary"
            row["note"] = "summary-only source: items it does not show are not assessable, not 'not reported'; the full study report is needed (ARRIVE-FULL-REPORT, F-R3)"
            gaps.append({"field": f"preclinical {s.get('id')} full study report", "consequence": "only a summary was supplied; the ARRIVE items it does not show cannot be judged until the full report is read (VP-F-023, VP-F-024)"})
        elif kind is None:
            row["source_kind"] = "[GAP]"
        if not_assessed:
            gaps.append({"field": f"preclinical {s.get('id')} ARRIVE items {not_assessed}", "consequence": "the methodological quality of this study cannot be judged on those items"})
        out.append(row)
    return out


def pseudoreplication(inp, rules, gaps):
    """ARRIVE 2.0 E&E item 1b and item 2 (VP-F-110 to VP-F-112). Fields are the plugin's: experimental_unit (text), n_counts_experimental_units (true/false/null)."""
    r = rules.get("PSEUDOREPLICATION")
    out = []
    for s in inp.get("preclinical", []) or []:
        if r is None:
            out.append({"id": s.get("id"), "pseudoreplication": "not assessed: rule disabled"})
            continue
        unit = (s.get("experimental_unit") or "").strip()
        counts = s.get("n_counts_experimental_units")
        row = {"id": s.get("id"), "experimental_unit": unit or "[GAP]"}
        if not unit or counts is None:
            row["flag"] = "experimental unit or what n counts is not stated; pseudoreplication cannot be excluded"
            gaps.append({"field": f"preclinical {s.get('id')} experimental unit", "consequence": "if n counts subsamples rather than experimental units the variability is underestimated and false positives are likelier"})
        elif counts is False:
            row["flag"] = "n counts subsamples or repeated measurements, not experimental units: pseudoreplication risk (ARRIVE item 1b)"
        if s.get("independent_replications_reported") is None:
            gaps.append({"field": f"preclinical {s.get('id')} independent replications reported", "consequence": "ARRIVE asks that n be given per experiment including any independent replications; not stated"})
        out.append(row)
    return out


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def degree(x, flagged):
    """Degree of one repeat against the original (F-ENG7, F-R24). Returns a dict; never a pass/fail."""
    o, r = x.get("original_effect"), x.get("repeat_effect")
    if o is None and r is None:
        return None
    d = {"performed_by": x.get("performed_by"), "original_effect": o, "repeat_effect": r, "measure": x.get("effect_measure") or "[GAP]", "rule": DEGREE_RULE}
    if flagged or not (_num(o) and _num(r)):
        d["relative_difference_pct"] = None
        d["note"] = "not computed: an effect or the row's source is missing or marked [CHECK] or [GAP] (F-R13)"
        return d
    if o == 0 or (o > 0) != (r > 0) and r != 0:
        d["relative_difference_pct"] = None
        d["note"] = "not computed: the original effect is zero or the repeat is in the opposite direction; both results are stated as given"
        return d
    rel = round((o - r) / o * 100)
    d["relative_difference_pct"] = rel
    d["ratio"] = round(r / o, 2)
    if rel > 0:
        d["direction"] = f"same direction; the repeat effect is {rel}% smaller than the original [F-ENG7]"
    elif rel < 0:
        d["direction"] = f"same direction; the repeat effect is {-rel}% larger than the original [F-ENG7]"
    else:
        d["direction"] = "same direction; the repeat effect equals the original (rounded) [F-ENG7]"
    return d


def reproduction(inp, gaps):
    out = []
    repros = inp.get("reproductions", []) or []
    for s in inp.get("preclinical", []) or []:
        rs = [x for x in repros if x.get("finding_id") == s.get("id")]
        orig = (s.get("originator") or "").strip().lower()
        # independent = new data (National Academies definition of replicability, VP-F-100) AND a different organization (F-ENG1)
        indep = [x for x in rs if x.get("independent_of_originator") is True and x.get("new_data_collected") is True
                 and (x.get("performed_by") or "").strip().lower() not in ("", orig) and real_source(x)]
        for x in rs:
            if not real_source(x):
                gaps.append({"field": f"reproduction of {s.get('id')} by {x.get('performed_by')}: source", "consequence": "the repeat has no source, or its source is marked [CHECK] or [GAP]; it is not counted as an independent reproduction (F-R4, F-R13)"})
        for x in rs:
            if "new_data_collected" not in x:
                raise InputError("E_REPRO", f"reproduction of {s.get('id')}: new_data_collected (true / false) is required: replicability means a study with its own data (VP-F-100)")
            if x.get("result") not in REPRO:
                raise InputError("E_REPRO", f"reproduction of {s.get('id')}: result {x.get('result')!r}")
            if x.get("independent_of_originator") is True and (x.get("performed_by") or "").strip().lower() == orig:
                raise InputError("E_REPRO", f"reproduction of {s.get('id')}: marked independent but performed by the originator")
        if indep:
            res = sorted({x["result"] for x in indep})
            status = "independently " + "/".join(res)
        elif rs:
            status = "reproduced by the originator only" if any(x["result"] == "reproduced" for x in rs) else "not independently tested"
            gaps.append({"field": f"independent reproduction of {s.get('id')}", "consequence": "the finding rests on the originating group alone"})
        else:
            status = "no reproduction supplied"
            gaps.append({"field": f"reproduction of {s.get('id')}", "consequence": "the finding rests on a single report"})
        degrees = [d for d in (degree(x, not real_source(x)) for x in rs) if d]
        row = {"id": s.get("id"), "status": status, "independent_results": [x["result"] for x in indep]}
        if degrees:
            row["degree"] = degrees
        out.append(row)
    return out


def biomarkers(inp, rules, gaps):
    r = rules.get("BEST-PD-DEF")
    items = inp.get("biomarkers", []) or []
    for b in items:
        if b.get("type") not in BIOMARKER_TYPES:
            raise InputError("E_BIOMARKER", f"biomarker {b.get('name')}: type {b.get('type')!r}")
    human_pd = [b for b in items if b.get("type") == "pharmacodynamic" and b.get("used_in") == "human" and b.get("demonstrated_target_engagement") is True and real_source(b)]
    out = {"pharmacodynamic_in_humans_with_engagement": [b["name"] for b in human_pd], "definition_applied": r is not None}
    if not human_pd:
        out["flag"] = "no sourced pharmacodynamic biomarker shows target engagement in humans"
        gaps.append({"field": "target engagement biomarker in humans", "consequence": "whether the drug engages the target at the doses in the clinical data is not shown by the evidence supplied"})
    if r is None:
        out["flag_rule"] = "classification of a biomarker as pharmacodynamic rests on the BEST glossary definition; rule disabled"
    return out


def precedents(inp, gaps):
    ps = inp.get("class_precedents", []) or []
    for p in ps:
        if p.get("outcome") not in OUTCOMES:
            raise InputError("E_PRECEDENT", f"precedent {p.get('agent')}: outcome {p.get('outcome')!r}")
    counts = {o: sum(1 for p in ps if p["outcome"] == o) for o in OUTCOMES}
    diff = [d for d in inp.get("differentiation", []) or [] if d.get("basis") and str(d.get("basis")).strip() not in FLAG_MARKERS and real_source(d)]
    flags = []
    for p in ps:
        if p["outcome"] == "class_safety_warning":
            b = p.get("evidence_basis")
            if b is not None and b not in EVIDENCE_BASIS:
                raise InputError("E_PRECEDENT", f"precedent {p.get('agent')}: evidence_basis {b!r}")
            if b is None:
                gaps.append({"field": f"class warning for {p.get('agent')}: evidence basis", "consequence": "whether the warning rests on a trial of this agent, on pharmacovigilance, or on extrapolation from shared mechanism is not stated"})
    if not ps:
        gaps.append({"field": "class precedent", "consequence": "successes and failures of the same target or mechanism are not on record; class risk cannot be judged"})
    adverse = counts["failed_efficacy"] + counts["failed_safety"] + counts["class_safety_warning"] + counts["withdrawn"]
    if adverse and not diff:
        flags.append("the class has adverse precedents and no sourced differentiation addresses them")
    if counts["class_safety_warning"]:
        flags.append("a class-wide safety warning exists; the safety section of the differentiation must address it. A class-wide warning is regulatory extrapolation from shared mechanism: it supports class-wide vigilance and does not prove identical toxicity across compounds (VP-F-121, VP-F-123); the evidence basis per agent is stated in each precedent")
    return {"counts": counts, "sourced_differentiation_items": len(diff), "flags": flags}


def run(inp, rules_path=None):
    rules = Rules(rules_path or DEFAULT_RULES)
    if not (inp.get("target") or {}).get("name"):
        raise InputError("E_TARGET", "target.name is required")
    gaps = []
    out = {"target": inp["target"]["name"], "status": "UNSIGNED", "scientific_go_no_go": "HUMAN ONLY",
           "evidence_chain": evidence_chain(inp, gaps), "preclinical_arrive": arrive(inp, rules, gaps), "reproduction": reproduction(inp, gaps),
           "biomarkers": biomarkers(inp, rules, gaps), "class": precedents(inp, gaps), "gaps": gaps}
    out["pseudoreplication"] = pseudoreplication(inp, rules, gaps)
    out["genetic_confidence"] = genetic_confidence(inp, rules, gaps)
    out["engagement_chain"] = engagement_chain(inp, rules, gaps)
    out["on_target_safety"] = on_target_safety(inp, rules, gaps)
    if rules.get("CLASS-EXTRAPOLATION") and out["class"]["counts"]["class_safety_warning"] and rules.get("SLC-MULTI-HOLDER"):
        out["class"]["labeling_context"] = ("FDA's draft guidance (September 2025, DRAFT, not final) describes how a safety labeling change that applies to several application holders is reviewed "
                                            "and harmonized; it does not use the word 'class'. Context only; no rule is derived from it.")
    ctx = rules.get("MINIKEL-CONTEXT")
    if ctx:
        out["context_note"] = ("Population-level findings (for example that mechanisms with genetic support succeeded more often than those without in the studied set) are context, "
                               "not a probability for this asset; no probability is computed here. The strength of genetic support varies with the source and the confidence in the causal gene "
                               "(it was highest for Mendelian conditions, and the estimate for genome-wide association evidence was sensitive to the similarity threshold used): "
                               "VP-F-003, VP-F-140, VP-F-141, VP-F-150, VP-F-151. A base rate of approval across clinical programmes (VP-F-001) is population-level context in the same way "
                               "and is never combined with a relative figure (F-R15). Competing interests are quoted as the papers disclose them (VP-F-005), "
                               "with nothing added about the named companies (F-R8).")
    out["checks"] = rules.messages
    flags = []
    if out["biomarkers"].get("flag"):
        flags.append(out["biomarkers"]["flag"])
    flags.extend(out["class"]["flags"])
    for row in out["pseudoreplication"]:
        if row.get("flag"):
            flags.append(f"preclinical {row.get('id')}: {row['flag']}")
    for row in out["preclinical_arrive"]:
        if row.get("note"):
            flags.append(f"preclinical {row.get('id')}: {row['note']}")
    out["script_flags"] = flags
    return out


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    rp = None
    if "--rules" in argv:
        rp = argv[argv.index("--rules") + 1]
        args = [a for a in args if a != rp]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        out = run(json.loads(Path(args[0]).read_text()), rp)
    except InputError as ex:
        print(ex, file=sys.stderr)
        return 1
    except Exception as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2 if "--pretty" in argv else None))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
