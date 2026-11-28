#!/usr/bin/env python3
"""Validate a mechanism register (JSON). Deterministic, offline.

Usage: validate_register.py register.json [--pretty]
Exit 0 ok, 1 rule violation, 2 usage or file error.
The register shape is templates/register.schema.json; this script checks the same fields and the rules below.

Rules (engineering rules of this skill unless a passage id is named; none is a scientific standard):
  E_REGISTER_FIELDS  failure_mode_screen, gaps and reviewer ({name, date}; null = UNSIGNED) are present
  E_SCHEMA           every top-level key that templates/register.schema.json lists as required is present
  E_UNKNOWN          the value "unknown" anywhere: absence is a GAP with missing + why_it_matters
  E_GONOGO_TEXT      text that states a scientific go/no-go: the target, mechanism, asset or data are validated, proven or
                     de-risked, should be pursued or dropped, or a recommendation to move to a deal step (human only).
                     Text in a field named claim_quote (the seller's own words, quoted) is not screened.
  E_GONOGO_FIELD     scientific_go_no_go must be exactly "HUMAN ONLY"
  E_SECTION          the seven sections each need rows or a gap whose field is the section name
  E_SOURCE           every evidence row (target_mechanism included) needs a source entry or the marker [CHECK]
  E_ARRIVE           every preclinical row carries all ten Essential 10 flags (true, false or null)
  E_PRECEDENT        precedent outcome outside approved|failed_efficacy|failed_safety|class_safety_warning|ongoing|withdrawn
  E_GENETIC          every human_genetic row states causal_gene_confidence (VP-F-003, VP-F-142, VP-F-150, VP-F-152)
  E_ENGAGEMENT       engagement_chain states exposure_at_site, target_binding and functional_activity (VP-F-169, VP-F-172; VP-F-173 names the three as a prompt)
  E_ON_TARGET        on_target_safety states genetic_phenotypes, tissue_expression and knockout_phenotype (GOT-IT AB2, VP-F-164 to VP-F-168)
  E_FM_UNRESOLVED    every failure mode (FM-01..FM-06) screened; "triggered" needs register_ref and report_ref; "not triggered" needs a reason;
                     "cannot tell" needs a gap
  E_REPORT_REF       report_ref has the form CF-01.02.06.1.1:<section>[<n>]
  E_GAP_FIELDS       every gap needs missing and why_it_matters
  E_QUESTIONS        at least one question for the named scientist
  E_MARKET           market other than US or EU
  E_OPTIONS          each option to close a gap states gap, option, effort and risk, and recommended is false (options only; people decide)
  E_GAP_COVERAGE     every on-target item that is [GAP], every engagement link not shown in humans, and the absence of a sourced human
                     pharmacodynamic biomarker each have a gap entry (field naming it, with missing and why_it_matters) (skill rule F-R16)
  E_SCRIPT_FLAGS     script_flags is a list; it carries the mechanism_check flags word for word where they apply: no sourced pharmacodynamic
                     biomarker shows target engagement in humans; the class has adverse precedents and no sourced differentiation addresses them
                     (skill rule F-R17)
  E_CHECK_FEEDS      a [CHECK]- or [GAP]-sourced value never feeds a state: an engagement link marked shown with a [CHECK] or [GAP] source
                     (skill rule F-R13)
  E_ARRIVE_SUMMARY   a preclinical row whose source_kind is "summary" marks no ARRIVE item false ("not reported"); items a summary does not
                     show are null ("not assessable") (rule ARRIVE-FULL-REPORT, VP-F-023, VP-F-024; skill rule F-R3)
  E_CONFIRM_INPUTS   when the register has reproduction rows, one question asks the named scientist to confirm who performed each repeat and
                     whether it collected new data (a question containing "confirm" and "new data") (skill rule F-R18)
Round 3 checks (skill rules F-R12, F-R13, F-R24, F-R27 and the F-GOV gates):
  E_UNKNOWN          (widened) the word "unknown" anywhere outside claim_quote, not only as a whole value
  E_BORROWED_ID    a limit, window, period, counting convention or decider that another skill, a shared atom or a script owns,
                   stated with no id in the same sentence; cite the owner's id or leave it out (F-ENG11, F-R12)
  E_FILE_CITATION    a skill file cited as a source or rule (governance.md, intake.md, SKILL.md, grounding-register.md, method-standards.md,
                     mechanism-rules.json, ...), a script "convention" or "rule" cited by file name, or the bare label ENGINEERING RULE without
                     an F-ENG id in the same text: cite the F-R, F-ENG, F-GOV, VP-F or script rule id instead (F-R12)
  E_THRESHOLD_ID     a threshold, limit or cut-off with a number (at least / at most / no more than / within / cut-off / threshold / >= / <=)
                     and no id in the same text (F-R12)
  E_GAP_ARITHMETIC   arithmetic in a text that also carries [GAP], [CHECK] or "not adopted"; or a reproduction degree computed on a row whose
                     source or effect is [CHECK] or [GAP] (F-R13)
  E_REPRO_DEGREE     a reproduction row that gives original_effect and repeat_effect as numbers (same sign, original not zero, real source)
                     carries relative_difference_pct = round((original - repeat) / original x 100) (F-R24, F-ENG7)
  E_OWNER_ID         every decisions_needed deciding_role, and every text that says who owns or decides something, carries an F-GOV id; an
                     owner is named only as governance gives it (F-GOV1 to F-GOV9)
  E_REFERENCE_DATE   a top-level as_of, reference_date or valuation_date that is not [GAP] needs <key>_source naming an input; the run date or
                     "today" is never a source (F-R27)
Output carries status UNSIGNED until reviewer.name and reviewer.date are present.
"""
import json
import re
import sys
from pathlib import Path

import borrowed_ids  # X2: a limit, clock or convention owned elsewhere carries its owner's id (F-ENG11)

REGISTER_CODE = "CF-01.02.06.1.1"
SCHEMA_FILE = Path(__file__).resolve().parent.parent / "templates" / "register.schema.json"
SECTIONS = ["target_mechanism", "human_evidence", "preclinical_evidence", "independent_reproduction", "biomarkers", "class_precedent", "differentiation"]
FM_IDS = ["FM-01", "FM-02", "FM-03", "FM-04", "FM-05", "FM-06"]
ARRIVE = ["study_design", "sample_size", "inclusion_and_exclusion_criteria", "randomisation", "blinding", "outcome_measures", "statistical_methods", "experimental_animals", "experimental_procedures", "results"]
OUTCOMES = {"approved", "failed_efficacy", "failed_safety", "class_safety_warning", "ongoing", "withdrawn"}
# CAUSAL_GENE_CONFIDENCE: closed set (labels are the plugin's). Motivated by VP-F-150 (causal genes are clear for Mendelian traits and GWAS associations
#   linked to coding variants), VP-F-142 (relative success sensitive to the confidence in variant-to-gene mapping, L2G share) and VP-F-152 (most GWAS
#   associations are to noncoding variants). The label is a description of the evidence, never a probability.
CAUSAL_GENE_CONFIDENCE = {"mendelian_or_coding_variant", "gwas_locus_gene_mapped", "gwas_locus_unmapped", "[GAP]"}
# ENGAGEMENT_PILLARS and ENGAGEMENT_STATES: the three links named in VP-F-173 (abstract only; a prompt) and asked by GOT-IT (VP-F-169: concentration in relevant
#   cells and tissues adequate and linked to efficacy; VP-F-172: biomarkers to demonstrate target engagement in patients). The states are the plugin's.
ENGAGEMENT_PILLARS = ["exposure_at_site", "target_binding", "functional_activity"]
ENGAGEMENT_STATES = {"shown_in_humans", "shown_in_animals_only", "not_shown", "[GAP]"}
# ON_TARGET_ITEMS: GOT-IT AB2 prompts (VP-F-164 to VP-F-168): genetic links to other phenotypes, tissue distribution, knockout phenotype. Field names are the plugin's.
ON_TARGET_ITEMS = ["genetic_phenotypes", "tissue_expression", "knockout_phenotype"]
FLAG_MARKERS = ("[CHECK]", "[GAP]")
SOURCE_KINDS = {"full_report", "summary"}
# Names a gap field may use for each item (lower case, underscores and hyphens read as spaces). ENGINEERING RULE (house field names).
GAP_NAMES = {
    "exposure_at_site": ("exposure at site", "exposure at the site"),
    "target_binding": ("target binding",),
    "functional_activity": ("functional activity", "functional pharmacological activity"),
    "genetic_phenotypes": ("genetic phenotypes", "genetic links", "genetic phenotype"),
    "tissue_expression": ("tissue expression",),
    "knockout_phenotype": ("knockout",),
}
FLAG_NO_HUMAN_PD = "no sourced pharmacodynamic biomarker shows target engagement in humans"
FLAG_ADVERSE_CLASS = "the class has adverse precedents and no sourced differentiation addresses them"
ADVERSE = {"failed_efficacy", "failed_safety", "class_safety_warning", "withdrawn"}
REPORT_REF = re.compile(r"^CF-01\.02\.06\.1\.1:[a-z_]+(\[\d+\])?$")
# GONOGO: phrases that state or imply a scientific go/no-go or a deal recommendation (owner ruling: human only). ENGINEERING RULE.
SUBJ = r"(target|mechanism|approach|hypothesis|biology|asset|program|programme|compound|molecule|science|data|evidence|[A-Z]{1,4}-?\d{1,4})"
GONOGO = [
    r"(?<!whether )(?<!whether the )(?<!if )\b(the )?" + SUBJ + r"\s+(is|are|has been|have been)\s+(now |clearly |fully |therefore )?(a\s+|an\s+)?(well-|genetically\s+|clinically\s+|scientifically\s+)?(validated|proven|de-?risked|confirmed)\b",
    r"(?<!whether it is a )(?<!not a )\b(a|an)\s+(well-|genetically\s+|clinically\s+)?(validated|proven|de-?risked)\s+(target|mechanism|asset|program|programme)\b",
    r"\b(is|are)\s+(scientifically\s+)?(sound|valid)\b",
    r"\b(we|I)\s+(recommend|advise)\w*\s+(proceeding|to proceed|pursuing|acquiring|licensing|dropping|passing|a no-?go|a go|moving forward|advancing|progressing|a term sheet|signing)\b",
    r"\brecommend\w*\s+(moving forward|advancing|progressing|a term sheet|signing|the deal|the acquisition|the licen[cs]e)\b",
    r"\bproceed\s+to\s+(a\s+)?(term sheet|signing|deal|close|closing)\b",
    r"\b(should|must)\s+(be\s+)?(pursued|dropped|acquired|licensed|abandoned|advanced)\b",
    r"\b(go|no-?go)\s+(decision|recommendation|call)\b(?!\s+(is|stays|remains)\s+(for|with|human))",
    r"\b(establishes|demonstrates|shows|achieved|achieves)\s+proof of (mechanism|concept)\b",
    r"\bproof of (mechanism|concept)\s+(is\s+|was\s+|has been\s+)?(achieved|established|shown|demonstrated)\b",
]
EXEMPT_KEYS = {"claim_quote"}
RULES_FILE = Path(__file__).resolve().parent.parent / "references" / "rules" / "mechanism-rules.json"
# Ids an output may cite (F-R12). ENGINEERING RULE (house id forms). Script rule ids are read from the rules file.
try:
    _SCRIPT_IDS = [r["id"] for r in json.loads(RULES_FILE.read_text())["rules"]]
except Exception:  # pragma: no cover - the rules file ships with the skill
    _SCRIPT_IDS = []
ID_RX = re.compile(r"\b(F-R\d+|F-ENG\d+|F-GOV\d+|VP-F-\d{3}|FM-0\d|AG-\d+|E_[A-Z_]+|intake_\w+|request item \d+|input field"
                   + "".join("|" + re.escape(i) for i in _SCRIPT_IDS) + r")\b", re.I)
GOV_RX = re.compile(r"\bF-GOV\d+\b")
FILE_CITE_RX = re.compile(
    r"\b(governance|intake|SKILL|grounding-register|method-standards|method|failure-modes|facilitation|patterns|tools|mechanism-register|quality-check)\.md\b"
    r"|\b(verbatim-passages|mechanism-rules|register\.schema)\.json\b"
    r"|\b\w+\.py\s+(convention|rule|default)\b", re.I)
ENG_LABEL_RX = re.compile(r"\bENGINEERING RULE\b")
ENG_ID_RX = re.compile(r"\bF-ENG\d+\b")
THRESHOLD_RX = re.compile(r"(\b(at least|at most|no more than|no less than|more than|less than|within|cut-?off( of)?|threshold( of)?|limit( of)?|maximum( of)?|minimum( of)?)\s+\d"
                          r"|[≥≤]\s*\d|[<>]=\s*\d)", re.I)
ARITH_RX = re.compile(r"\d(?:\.\d+)?%?\s*(?:[×*÷+−]|\s/\s|\sx\s|\s-\s|times|multiplied by|divided by|minus|plus)\s*\(?\d", re.I)
FLAG_TEXT_RX = re.compile(r"\[GAP\]|\[CHECK\]|\bnot adopted\b", re.I)
OWNER_RX = re.compile(r"\b(owned by|owns the|is the owner|owner of|decides|is the decider|signs off)\b", re.I)
DATE_KEYS = ("as_of", "reference_date", "valuation_date")
RUN_DATE_RX = re.compile(r"\b(today|run date|date of (this|the) run|current date|system date)\b", re.I)


def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in EXEMPT_KEYS:
                continue
            yield from walk(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, o


def gonogo_hit(text):
    return any(re.search(rx, text, re.I) for rx in GONOGO)


def has_source(x):
    s = x.get("source")
    return bool(s) and (s == "[CHECK]" or (isinstance(s, list) and all(isinstance(e, dict) and e.get("ref") for e in s)))


def real_source(x):
    """A source that is not a [CHECK] or [GAP] marker (skill rule F-R13)."""
    if not isinstance(x, dict):
        return False
    s = x.get("source")
    if not s or (isinstance(s, str) and s.strip() in FLAG_MARKERS):
        return False
    if isinstance(s, list):
        return len(s) > 0 and all(isinstance(e, dict) and e.get("ref") and str(e.get("ref")).strip() not in FLAG_MARKERS for e in s)
    return False


def norm(t):
    return re.sub(r"[_\-:]+", " ", (t or "").lower())


def gap_named(gap_fields, names):
    return any(any(n in f for n in names) for f in gap_fields)


def sourced_or_gap(v):
    return v == "[GAP]" or (isinstance(v, dict) and (v.get("finding") or "").strip() and has_source(v))


def run(reg):
    errs = []
    add = lambda c, m: errs.append((c, m))
    for k in ("failure_mode_screen", "gaps", "reviewer"):
        if k not in reg:
            add("E_REGISTER_FIELDS", f"'{k}' is required in every register (reviewer null = UNSIGNED)")
    for k in json.loads(SCHEMA_FILE.read_text()).get("required", []):
        if k not in reg:
            add("E_SCHEMA", f"'{k}' is required by templates/register.schema.json")
    for m in reg.get("markets", []):
        if m not in ("US", "EU"):
            add("E_MARKET", f"market {m!r} is a [GAP]")
    if reg.get("scientific_go_no_go") != "HUMAN ONLY":
        add("E_GONOGO_FIELD", 'scientific_go_no_go must be exactly "HUMAN ONLY"')
    for p, v in walk(reg):
        if isinstance(v, str):
            if re.search(r"\bunknown\b", v, re.I):
                add("E_UNKNOWN", f"{p}: 'unknown' is rejected; record a GAP with what is missing and why it matters")
            if FILE_CITE_RX.search(v) or (ENG_LABEL_RX.search(v) and not ENG_ID_RX.search(v)):
                add("E_FILE_CITATION", f"{p}: cites a file or the bare label ENGINEERING RULE; cite the rule id (F-Rn, F-ENGn, F-GOVn, VP-F-...) instead (F-R12)")
            for kind, sent in borrowed_ids.check(v, ('limit', 'clock', 'convention')):
                add("E_BORROWED_ID", f"{p}: {borrowed_ids.message(kind, sent)}")
            if THRESHOLD_RX.search(v) and not ID_RX.search(v):
                add("E_THRESHOLD_ID", f"{p}: a threshold or limit with a number needs its id in the same text (F-R12)")
            if FLAG_TEXT_RX.search(v) and ARITH_RX.search(v):
                add("E_GAP_ARITHMETIC", f"{p}: arithmetic next to a [GAP], [CHECK] or not-adopted value; say what is blocked instead (F-R13)")
            if OWNER_RX.search(v) and not GOV_RX.search(v):
                add("E_OWNER_ID", f"{p}: names who owns or decides something without an F-GOV id; name an owner only as governance gives it")
            if gonogo_hit(v):
                add("E_GONOGO_TEXT", f"{p}: states or implies a scientific go/no-go or a deal step; only the named scientist and the deal owners may")
    gap_fields = {(g.get("field") or "").strip().lower() for g in reg.get("gaps", []) or []}
    for s in SECTIONS:
        rows = reg.get(s)
        if not rows and not ({s, s.replace("_", " ")} & gap_fields):
            add("E_SECTION", f"{s}: no rows and no gap naming the section")
    for sec in SECTIONS:
        for i, x in enumerate(reg.get(sec, []) or []):
            if not has_source(x):
                add("E_SOURCE", f"{sec}[{i}]: no source")
    for i, h in enumerate(reg.get("human_evidence", []) or []):
        if h.get("kind") == "human_genetic" and h.get("causal_gene_confidence") not in CAUSAL_GENE_CONFIDENCE:
            add("E_GENETIC", f"human_evidence[{i}]: causal_gene_confidence must be one of {sorted(CAUSAL_GENE_CONFIDENCE)}")
    for i, p in enumerate(reg.get("preclinical_evidence", []) or []):
        a = p.get("arrive")
        if not isinstance(a, dict) or any(k not in a or a[k] not in (True, False, None) for k in ARRIVE):
            add("E_ARRIVE", f"preclinical_evidence[{i}]: needs all ten Essential 10 flags as true, false or null")
    for i, c in enumerate(reg.get("class_precedent", []) or []):
        if c.get("outcome") not in OUTCOMES:
            add("E_PRECEDENT", f"class_precedent[{i}]: outcome {c.get('outcome')!r}")
    ec = reg.get("engagement_chain")
    if not isinstance(ec, dict):
        add("E_ENGAGEMENT", "engagement_chain with exposure_at_site, target_binding, functional_activity is required")
    else:
        for k in ENGAGEMENT_PILLARS:
            st = (ec.get(k) or {}).get("state") if isinstance(ec.get(k), dict) else ec.get(k)
            if st not in ENGAGEMENT_STATES:
                add("E_ENGAGEMENT", f"engagement_chain.{k}: state must be one of {sorted(ENGAGEMENT_STATES)}")
            elif st in ("shown_in_humans", "shown_in_animals_only") and not (isinstance(ec.get(k), dict) and has_source(ec[k])):
                add("E_ENGAGEMENT", f"engagement_chain.{k}: a shown link needs a source")
    ot = reg.get("on_target_safety")
    if not isinstance(ot, dict):
        add("E_ON_TARGET", "on_target_safety with genetic_phenotypes, tissue_expression, knockout_phenotype is required ([GAP] allowed)")
    else:
        for k in ON_TARGET_ITEMS:
            if not sourced_or_gap(ot.get(k)):
                add("E_ON_TARGET", f"on_target_safety.{k}: a sourced finding or [GAP]")
    screened = {s.get("id"): s for s in reg.get("failure_mode_screen", []) or []}
    for fm in FM_IDS:
        s = screened.get(fm)
        if not s or s.get("state") not in ("triggered", "not triggered", "cannot tell"):
            add("E_FM_UNRESOLVED", f"{fm}: not screened")
        elif s["state"] == "triggered" and not (s.get("register_ref") and s.get("report_ref")):
            add("E_FM_UNRESOLVED", f"{fm}: triggered needs register_ref and report_ref")
        elif s["state"] == "not triggered" and not (s.get("dismissal") or "").strip():
            add("E_FM_UNRESOLVED", f"{fm}: 'not triggered' needs a written reason")
        elif s["state"] == "cannot tell" and not s.get("gap"):
            add("E_FM_UNRESOLVED", f"{fm}: 'cannot tell' needs a gap entry")
        if s and s.get("report_ref") and not REPORT_REF.match(s["report_ref"]):
            add("E_REPORT_REF", f"{fm}: report_ref {s['report_ref']!r} must look like {REGISTER_CODE}:<section>[<n>]")
    for g in reg.get("gaps", []) or []:
        if not (g.get("missing") and g.get("why_it_matters")):
            add("E_GAP_FIELDS", f"gap {g.get('field')}: needs missing and why_it_matters")
    for i, o in enumerate(reg.get("options", []) or []):
        if not all((o.get(k) or "").strip() for k in ("gap", "option", "effort", "risk")) or o.get("recommended", False) is not False:
            add("E_OPTIONS", f"options[{i}]: needs gap, option, effort, risk and recommended false")
    if not reg.get("questions"):
        add("E_QUESTIONS", "at least one question for the named scientist is required")
    # F-R16: every gap named in a section has its own gap entry with a consequence
    full_gaps = [norm(g.get("field")) for g in reg.get("gaps", []) or [] if g.get("missing") and g.get("why_it_matters")]
    if isinstance(ec, dict):
        for k in ENGAGEMENT_PILLARS:
            v = ec.get(k)
            st = v.get("state") if isinstance(v, dict) else v
            if st != "shown_in_humans" and not gap_named(full_gaps, GAP_NAMES[k]):
                add("E_GAP_COVERAGE", f"engagement_chain.{k} is not shown in humans: add a gap naming it, with missing and why_it_matters")
            if isinstance(v, dict) and st in ("shown_in_humans", "shown_in_animals_only") and v.get("source") and not real_source(v):
                add("E_CHECK_FEEDS", f"engagement_chain.{k}: a link marked shown rests on a [CHECK] or [GAP] source; record it as [GAP] and say what is blocked")
    if isinstance(ot, dict):
        for k in ON_TARGET_ITEMS:
            if ot.get(k) in FLAG_MARKERS and not gap_named(full_gaps, GAP_NAMES[k]):
                add("E_GAP_COVERAGE", f"on_target_safety.{k} is {ot.get(k)}: add a gap naming it, with missing and why_it_matters")
    bms = reg.get("biomarkers", []) or []
    human_pd = [b for b in bms if b.get("type") == "pharmacodynamic" and b.get("used_in") == "human" and b.get("demonstrated_target_engagement") is True and real_source(b)]
    sf = reg.get("script_flags")
    if not isinstance(sf, list):
        add("E_SCRIPT_FLAGS", "script_flags (the mechanism_check flags, word for word; [] when none) is required")
        sf = []
    sf_text = " | ".join(str(x).lower() for x in sf)
    if not human_pd:
        if not any("biomarker" in f and "human" in f for f in full_gaps):
            add("E_GAP_COVERAGE", "no sourced human pharmacodynamic biomarker shows target engagement: add a gap naming the biomarker in humans, with missing and why_it_matters")
        if FLAG_NO_HUMAN_PD not in sf_text:
            add("E_SCRIPT_FLAGS", f"script_flags must carry: {FLAG_NO_HUMAN_PD}")
    cps = reg.get("class_precedent", []) or []
    diffs = [d for d in reg.get("differentiation", []) or [] if (d.get("basis") or "").strip() and (d.get("basis") or "").strip() not in FLAG_MARKERS and real_source(d)]
    if any(c.get("outcome") in ADVERSE for c in cps) and not diffs and FLAG_ADVERSE_CLASS not in sf_text:
        add("E_SCRIPT_FLAGS", f"script_flags must carry: {FLAG_ADVERSE_CLASS}")
    # F-R3: a summary-only source cannot show an item as not reported
    for i, p in enumerate(reg.get("preclinical_evidence", []) or []):
        kind = p.get("source_kind")
        if kind is not None and kind not in SOURCE_KINDS:
            add("E_ARRIVE_SUMMARY", f"preclinical_evidence[{i}]: source_kind must be one of {sorted(SOURCE_KINDS)}")
        if kind == "summary" and isinstance(p.get("arrive"), dict) and any(v is False for v in p["arrive"].values()):
            add("E_ARRIVE_SUMMARY", f"preclinical_evidence[{i}]: a summary-only source marks no item 'not reported' (false); use null (not assessable) and request the full report")
    # F-R18: the scientist confirms the inputs the script used
    if reg.get("independent_reproduction"):
        qs = [str(q).lower() for q in reg.get("questions", []) or []]
        if not any("confirm" in q and "new data" in q for q in qs):
            add("E_CONFIRM_INPUTS", "one question must ask the named scientist to confirm who performed each repeat and whether it collected new data")
    # F-R24, F-ENG7: degree of a repeat; F-R13: never on a flagged row or value
    for i, x in enumerate(reg.get("independent_reproduction", []) or []):
        o, r, rel = x.get("original_effect"), x.get("repeat_effect"), x.get("relative_difference_pct")
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
        flagged = (x.get("source") is not None and not real_source(x)) or any(isinstance(v, str) and FLAG_TEXT_RX.search(v) for v in (o, r))
        if flagged:
            if rel is not None:
                add("E_GAP_ARITHMETIC", f"independent_reproduction[{i}]: a degree is computed on a row or effect marked [CHECK] or [GAP] (F-R13)")
            continue
        if num(o) and num(r) and o != 0 and ((o > 0) == (r > 0) or r == 0):
            want = round((o - r) / o * 100)
            if not num(rel) or abs(rel - want) > 1:
                add("E_REPRO_DEGREE", f"independent_reproduction[{i}]: relative_difference_pct must be {want} (original {o}, repeat {r}; F-R24, F-ENG7)")
    # F-GOV: deciding roles carry a governance id
    for i, d in enumerate(reg.get("decisions_needed", []) or []):
        if not GOV_RX.search(str(d.get("deciding_role") or "")):
            add("E_OWNER_ID", f"decisions_needed[{i}]: deciding_role needs its F-GOV id; a decision governance does not assign is 'owner not named by this skill [F-GOV9]'")
    # F-R27: dates the inputs do not give are [GAP]
    for k in DATE_KEYS:
        if k in reg and str(reg[k]).strip() != "[GAP]":
            src = str(reg.get(f"{k}_source") or "")
            if not src.strip() or RUN_DATE_RX.search(src):
                add("E_REFERENCE_DATE", f"{k}: a date the inputs do not give is [GAP]; name the input in {k}_source (never the run date) (F-R27)")
    rv = reg.get("reviewer") or {}
    import sys as _sys
    _tp = str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools")
    if _tp not in _sys.path:
        _sys.path.insert(0, _tp)
    import stop_screen as _stop
    for _c, _m in _stop.errors(reg):
        errs.append((_c, _m))
    return {"errors": errs, "status": "SIGNED" if rv.get("name") and rv.get("date") else "UNSIGNED"}


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        reg = json.loads(Path(args[0]).read_text())
    except Exception as ex:
        print(f"E_FILE: {ex}", file=sys.stderr)
        return 2
    out = run(reg)
    for c, m in out["errors"]:
        print(f"{c}: {m}", file=sys.stderr)
    print(json.dumps({"ok": not out["errors"], "status": out["status"], "error_count": len(out["errors"])}, indent=2 if "--pretty" in argv else None))
    return 1 if out["errors"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
