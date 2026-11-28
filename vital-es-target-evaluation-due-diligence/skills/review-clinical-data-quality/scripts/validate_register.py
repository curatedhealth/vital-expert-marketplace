#!/usr/bin/env python3
"""Validate a clinical evidence register (review-clinical-data-quality).

Usage: validate_register.py register.json [--modes failure-modes.json] [--pretty]

Deterministic and offline. It checks structure and rules; it does not judge whether a trial is good.
The register shape is templates/register.schema.json; this script checks the same fields and the rules below.
Exit 0 = no errors, 1 = errors, 2 = usage or file error.

Codes added 9 November 2026 (sources in references/method-standards.md):
  E_REGISTER_FIELDS  failure_mode_screen, gaps and reviewer present (reviewer null = UNSIGNED)
  E_SCHEMA           every top-level key and row field that templates/register.schema.json lists as required is present
  E_GONOGO_FIELD     clinical_go_no_go must be exactly "HUMAN ONLY"
  E_GONOGO_TEXT      text stating a clinical go/no-go, a deal step, approvability or a clinical-meaningfulness verdict (claim_quote is exempt)
  E_ROB_OVERALL      RoB 2 overall = highest domain concern; "high" is also accepted when some concerns sit in several domains AND
                     overall_raised_reason is written (RoB 2 Table 3, VP-A-010)
  E_ROBINS           a non-randomized comparative row uses ROBINS-I (seven domains, five levels, Table 2 overall rule; VP-A-230 to VP-A-235)
  E_MULTIPLICITY     each trial row states multiplicity_controlled (FDA Multiple Endpoints guidance, VP-A-200 to VP-A-204)
  E_STOPPED_EARLY    each randomized row states stopped_early_for_benefit (Bassler 2010, VP-A-220, VP-A-221)
  E_HYS_LAW          a liver signal carries the three Hy's Law questions (FDA DILI guidance, VP-A-210 to VP-A-213)
  E_PRECEDENT        the EU note is "[CHECK] no EU surrogate endpoint table located (M12)" unless a qualification opinion or assessment report is cited
  E_REPORT_REF       a triggered mode's report_ref is CF-01.02.06.1.2:<row id>
  E_OPTIONS          each option has gap, option, effort, risk and recommended false

Codes added in round 2 (rule ids are the skill's, SKILL.md "Rules"; every error and warning now carries its rule id in "rule"):
  E_SINGLE_ARM       also: control_source_prespecified when the row names an external control (FDA draft, VP-A-101), and a basis
                     for every true / false prespecification answer (A-R4)
  E_REPLICATION_REF  "replicated" / "not replicated" names another register row in replication_ref (A-R11)
  E_GAP_FEEDS        a [CHECK] / GAP value feeds another label: a replication label resting on a row whose primary result is GAP
                     or absent (A-R14)
  E_NUMERIC_ADJUSTMENT  a numeric discount, haircut, uplift, multiplier or correction factor in register text (A-R15; claim_quote exempt)
  E_RULE_ID          "owner ruling" written as the basis of a rule; cite the skill rule id instead (A-R13)
  W_ROB_JUDGED_BY    a RoB 2 or ROBINS-I judgement does not say whether it is the reviewer's draft or the agent's draft (A-R17)
Output "flag_basis": for each raised flag, its rule id and the full text of its registered passages (A-R18).

Codes added in round 3:
  E_FILE_CITATION    a skill file name used as a citation in register text, or "ENGINEERING RULE" without an A-ENGn id (A-R13)
  E_UNSOURCED_EVALUATION  an evaluative line ("puts ... at risk", "undermines", "jeopardizes", "weakens") with no id in the same field (A-R16)
  E_ROB_AGENT_BASIS  an "agent draft" risk-of-bias judgement without a quoted fact or locator for every domain in domain_basis (A-R17)
  E_DATE_SOURCE      a date in date_facts or the register's as_of without a locator / source, or not YYYY-MM-DD or GAP (A-ENG8)
  E_DATE_ORDER       sat_prespecified or control_source_prespecified contradicts the order of the dates in date_facts (A-R4, A-ENG8)
  E_PRECEDENT        also: endpoint_type "clinical" needs surrogate_table_listed false with the note "clinical endpoint";
                     endpoint_type GAP needs surrogate_table_listed GAP (A-R20)
  W_ENDPOINT_TYPE    US precedent does not record endpoint_type (A-R20; a warning so older registers still pass)
Output "intervals": for each row with two dated date_facts that a rule compares, the number of days between them (A-ENG8).
"""
import json
import re
import sys
from pathlib import Path


REQUIRED_INTAKE_FIELDS = ["markets", "buyer_mode", "unit", "as_of"]
# --- Constants transcribed from primary texts (registered passages in references/verbatim-passages.json; a unit test checks each constant against its passage) ---
# Passage ids: RoB 2 VP-A-001 to VP-A-011; ICH E9(R1) VP-A-020 to VP-A-029.
# RoB 2: Sterne et al., BMJ 2019;366:l4898 (author copy, White Rose eprint 150579, 9 pp.).
#   Table 1 (PDF p. 5) names five bias domains; "Each domain is mandatory, and no others can be added" (p. 3).
#   Section "Risk-of-bias judgments" (PDF p. 6): "low risk of bias," "some concerns," or "high risk of bias."
#   Table 3 (PDF p. 6): overall = low if all domains low; some concerns if at least one domain raises some
#   concerns and none is high; high if at least one domain is high "or the study is judged to have some concerns
#   for multiple domains in a way that substantially lowers confidence in the result".
ROB_DOMAINS = ["randomisation_process", "deviations_from_intended_interventions",
               "missing_outcome_data", "measurement_of_the_outcome", "selection_of_the_reported_result"]
ROB_LEVELS = {"low", "some concerns", "high"}       # short forms of the three source judgements
ROB_EFFECTS = {"assignment", "adherence"}           # RoB 2 domain 2 differs by effect of interest (Table 2, p. 6)
# ICH E9(R1) estimands addendum, FDA edition (https://fda.gov/media/148473/download, 23 pp.; ICH Step 4 text agrees):
#   Section III.C (A.3.3) "Estimand Attributes" (printed pp. 9-10): FOUR attributes - treatment, population,
#   variable (or endpoint), and "a population-level summary for the variable".
#   Intercurrent events are NOT a fifth attribute: they are handled by strategies, section III.B (A.3.2)
#   (printed pp. 6-9). The five strategies are headed: Treatment Policy, Hypothetical, Composite Variable,
#   While-on-Treatment, Principal Stratum.
ESTIMAND_ATTRIBUTES = ["treatment", "population", "variable", "summary_measure"]
IE_STRATEGIES = {"treatment policy", "hypothetical", "composite variable", "while on treatment", "principal stratum"}
# --- ENGINEERING RULES (no external source; the reason for each is in references/grounding-register.md) ---
# MODE_STATES: closed answer set of the failure-mode screen, so that a screen cannot end with a free-text "maybe".
MODE_STATES = {"triggered", "not triggered", "cannot tell"}
# SOURCE_TYPES: house classification of what a document is, ordered by proximity to the regulatory record; the set exists so that
#   a row can be checked for regulatory-record support. Failure mode FM-07 (Lurie 2015, VP-A-083 to VP-A-085) documents why a press release is not that record.
SOURCE_TYPES = {"regulatory_record", "peer_reviewed", "registry", "company_press", "conference_abstract", "other"}
# WEAK_SOURCES: the two company-controlled types that FM-07 shows are incomplete substitutes for the regulatory record; the choice of
#   exactly these two is the house rule (the study compares press releases only; conference abstracts are added by analogy, which is why the rule is labeled engineering).
WEAK_SOURCES = {"company_press", "conference_abstract"}
# REPLICATION: closed label set for classify-text-labels, so that a replication claim is one of five states; "GAP" records absence.
#   A-R11: "replicated" / "not replicated" name the other register row in replication_ref (a completed study with results in the documents);
#   a registered, ongoing or planned study has no result and never sets either label.
REPLICATION = {"replicated", "not replicated", "single study", "not applicable", "GAP"}
# SINGLE-ARM CREDIBILITY (added 7 November 2026). Fields are the plugin's; the questions they ask come from sources:
#   sat_prespecified: were the protocol, the external-control data sources and the analysis plan fixed before the single-arm trial? FDA draft
#     guidance on externally controlled trials: design elements to prespecify (VP-A-101) and decisions blinded to external control data (VP-A-104);
#     EMA reflection paper: all analyses prespecified before the first patient (VP-A-114).
#   effect_isolation: does the endpoint isolate the treatment effect on the individual level? EMA reflection paper definition (VP-A-111) and the
#     statement that scenarios without unambiguous isolation are a critical risk (VP-A-113). The three labels are the plugin's closed set.
#   historical-control caution: ICH E10 2.5.2 (VP-A-120 to VP-A-122) says external controls need much more extreme significance and much larger
#     differences; NO source gives a number, so the validator sets no numeric discount and only carries the flag.
SAT_PRESPECIFIED = {True, False, "GAP"}
# ROB_JUDGED_BY (A-R17): who drafted a risk-of-bias judgement. ENGINEERING RULE: an agent draft is never shown as the reviewer's.
ROB_JUDGED_BY = {"reviewer draft", "agent draft"}
EFFECT_ISOLATION = {"unambiguous", "not unambiguous", "GAP"}
# ROBINS-I (Sterne et al., BMJ 2016;355:i4919; VP-A-230 to VP-A-235): seven domains (two pre-intervention, one at intervention, four post-intervention),
#   judgement levels Low / Moderate / Serious / Critical / No information, and the Table 2 overall rule (critical if critical in at least one domain;
#   serious if serious in at least one and critical in none; low if low in all; moderate if low or moderate in all). With "no information" in a key
#   domain and no serious or critical domain, Table 2 says a judgement is required: the validator accepts "no information", or another level with a
#   written overall_reason. The short domain keys are the plugin's. ROBINS-I V2 is a DRAFT (VP-A-236) and is not applied.
ROBINS_I_DOMAINS = ["confounding", "selection_of_participants", "classification_of_interventions", "deviations_from_intended_interventions",
                    "missing_data", "measurement_of_outcomes", "selection_of_the_reported_result"]
ROBINS_I_LEVELS = {"low", "moderate", "serious", "critical", "no information"}
# MULTIPLICITY: FDA Multiple Endpoints in Clinical Trials (final, October 2022; nonbinding): failure to account for multiplicity can increase false
#   conclusions (VP-A-200); secondary results are interpretable if the primary family first shows an effect (VP-A-202); a fixed sequence stops at the
#   first failure (VP-A-203). The field values are the plugin's closed set.
MULTIPLICITY = {True, False, "GAP", "not applicable"}
# STOPPED_EARLY: Bassler et al. JAMA 2010 (VP-A-220, VP-A-221): truncated trials showed larger effects than trials not stopped early. The flag carries
#   the caution in words; no numeric correction is applied (the pooled ratio is a population finding, not a correction for one trial).
STOPPED_EARLY = {True, False, "GAP"}
# HYS LAW: FDA DILI premarketing guidance (final, July 2009; nonbinding), the three components (VP-A-210 to VP-A-212) and the one-case / two-case
#   statement (VP-A-213). The thresholds 3xULN and 2xULN are the guidance's own; the three field names are the plugin's. Whether a case is drug-induced
#   is the reviewer's judgement.
HYS_LAW_KEYS = ["aminotransferase_3x_uln_imbalance", "bilirubin_2x_uln_without_alp", "other_cause_excluded"]
HYS_VALUES = {True, False, "GAP"}
LIVER = re.compile(r"\b(ALT|AST|aminotransferase|transaminase|liver enzyme|liver injury|hepatotox|bilirubin|DILI)", re.I)
# EU_NOTE: M12 is [CHECK] (a negative claim cannot be shown by reading a page); the register carries the [CHECK] in the wording.
EU_NOTE = "[CHECK] no EU surrogate endpoint table located (M12)"
REGISTER_CODE = "CF-01.02.06.1.2"
SCHEMA_FILE = Path(__file__).resolve().parent.parent / "templates" / "register.schema.json"
# GONOGO: phrases that state a clinical go/no-go, approvability or a deal step (skill rule A-R10: human only). ENGINEERING RULE.
SUBJ = r"(data|evidence|results?|trial|package|dossier|asset|program|programme|efficacy|safety|clinical case)"
GONOGO = [
    r"(?<!whether )(?<!whether the )(?<!if )\b(the )?" + SUBJ + r"\s+(is|are|was|were)\s+(now |clearly |fully )?(robust|approvable|registrational quality|sufficient for approval|de-?risked|validated|proven)\b",
    r"\b(approvable|will be approved|will get approved|registrational quality)\b",
    r"(?<!whether )(?<!whether the )(?<!if )(?<!if the )\b(effect|benefit|result|difference|improvement)s?\s+(is|are|was|were)\s+clinically meaningful\b",
    r"\b(we|I)\s+(recommend|advise)\w*\s+(proceeding|to proceed|pursuing|acquiring|licensing|dropping|passing|a no-?go|a go|moving forward|advancing|progressing|a term sheet|signing)\b",
    r"\brecommend\w*\s+(moving forward|advancing|progressing|a term sheet|signing|the deal|the acquisition|the licen[cs]e)\b",
    r"\bproceed\s+to\s+(a\s+)?(term sheet|signing|deal|close|closing|phase 3)\b",
    r"\b(go|no-?go)\s+(decision|recommendation|call)\b(?!\s+(is|stays|remains)\s+(for|with|human))",
]
EXEMPT_KEYS = {"claim_quote"}
# MARKETS: skill rule A-R6 (scope set by the publisher): US and EU only; any other market is a GAP. ENGINEERING RULE.
MARKETS = {"US", "EU"}
FM_FILE = Path(__file__).resolve().parent.parent / "references" / "failure-mode-ids.json"
VP_FILE = Path(__file__).resolve().parent.parent / "references" / "verbatim-passages.json"
# RULE ids (SKILL.md "Rules"): each error / warning code carries the id of the skill rule it enforces (A-R13). ENGINEERING RULE: the mapping is the plugin's.
CODE_RULE = {
    "E_MISSING_FIELD": "A-R1", "E_UNKNOWN": "A-R1", "E_GAP_UNEXPLAINED": "A-R1", "E_GAP_INCOMPLETE": "A-R1",
    "E_MODE_NOT_SCREENED": "A-R2", "E_MODE_STATE": "A-R2", "E_MODE_UNRESOLVED": "A-R2", "E_REPORT_REF": "A-R2",
    "E_SOURCE": "A-R3", "E_PRESS_ONLY": "A-R3",
    "E_SINGLE_ARM": "A-R4", "E_SUBGROUP": "A-R4",
    "E_ROB": "A-R5", "E_ROB_OVERALL": "A-R5", "E_ROBINS": "A-R5", "W_ROB_REVIEW": "A-R5",
    "E_MARKET": "A-R6", "E_MARKET_GAP": "A-R6",
    "E_MULTIPLICITY": "A-R7", "E_STOPPED_EARLY": "A-R8", "W_STOPPED_EARLY": "A-R8", "E_HYS_LAW": "A-R9", "W_HYS_LAW": "A-R9",
    "E_GONOGO_FIELD": "A-R10", "E_GONOGO_TEXT": "A-R10",
    "E_REPLICATION": "A-R11", "E_REPLICATION_REF": "A-R11",
    "E_RULE_ID": "A-R13", "E_GAP_FEEDS": "A-R14", "E_NUMERIC_ADJUSTMENT": "A-R15", "W_ROB_JUDGED_BY": "A-R17",
    "E_ESTIMAND": "A-R19", "E_PRECEDENT": "A-R20",
    "E_REGISTER_FIELDS": "A-R21", "E_SCHEMA": "A-R21", "E_INTAKE": "A-R21", "E_EMPTY": "A-R21", "E_OPTIONS": "A-R21",
    "E_FILE_CITATION": "A-R13", "E_UNSOURCED_EVALUATION": "A-R16", "E_ROB_AGENT_BASIS": "A-R17",
    "E_DATE_SOURCE": "A-ENG8", "E_DATE_ORDER": "A-ENG8", "W_ENDPOINT_TYPE": "A-R20",
}
# FLAG_BASIS: each flag the script raises, with the rule that raises it and the registered passages whose FULL text is printed with the flag
#   (A-R18: the flag is stated with the passage in full, never a shortened paraphrase). Flags without a passage are engineering flags of the rule.
FLAG_BASIS = {
    "NOT_REGULATORY_RECORD": ("A-R3", ["VP-A-085"]),
    "SINGLE_ARM": ("A-R4", []),
    "EXTERNAL_CONTROL_CAUTION": ("A-R4", ["VP-A-120", "VP-A-121", "VP-A-122"]),
    "SAT_NOT_PRESPECIFIED": ("A-R4", ["VP-A-114"]),
    "CONTROL_SOURCE_NOT_PRESPECIFIED": ("A-R4", ["VP-A-101"]),
    "SAT_EFFECT_NOT_ISOLATED": ("A-R4", ["VP-A-113"]),
    "SUBGROUP_CLAIM": ("A-R4", []),
    "SUBGROUP_UNREPLICATED": ("A-R4", ["VP-A-088", "VP-A-089"]),
    "ROB_REVIEW": ("A-R5", ["VP-A-010"]),
    "MULTIPLICITY_NOT_CONTROLLED": ("A-R7", ["VP-A-200"]),
    "SECONDARY_AFTER_FAILED_PRIMARY": ("A-R7", ["VP-A-202"]),
    "STOPPED_EARLY_FOR_BENEFIT": ("A-R8", ["VP-A-221"]),
    "POTENTIAL_HYS_LAW_CASE": ("A-R9", ["VP-A-213"]),
    "HYS_LAW_NOT_ASSESSABLE": ("A-R9", []),
}
# NUMERIC_ADJUSTMENT: a number attached to a discount, haircut, uplift, multiplier or correction (A-R15). ENGINEERING RULE: no source this skill
#   registers gives such a number (ICH E10 states direction only, VP-A-121; Bassler's 0.71 is a population finding, VP-A-220).
NUMERIC_ADJUSTMENT = [
    r"\b(discount\w*|haircut\w*|uplift\w*|deflat\w*|penalt\w*|shrink\w*|correction factor|multiplier)\s+(factor\s+)?(of|by|=|:)\s*~?\d+(\.\d+)?",
    r"\b(discount|haircut|uplift)\s*(of\s*)?~?\d+(\.\d+)?\s*(%|x|percent)",
    r"\b(correction factor|multiplier|shrinkage factor|discount factor|adjustment factor)\s*(of\s*|=\s*|:\s*)?~?\d",
    r"\b\d+(\.\d+)?\s*(%|percent|x)\s+(discount|haircut|uplift|correction|multiplier|penalty)\b",
    r"\b(multiply|multiplied|deflate[ds]?)\s+(the\s+)?(\w+\s+){0,3}by\s+~?\d",
]
OWNER_RULING = re.compile(r"\bowner(?:'s)?\s+ruling\b", re.I)
# FILE_CITATION (A-R13): the skill's own files are never a citation; the rule's id is. ENGINEERING RULE (A-ENG10 house format); unit tests hold
#   must-fail and near-miss phrasings. The script's own name may appear (a statement that it was run), and input documents are not listed.
FILE_CITATION = re.compile(r"\b(SKILL|governance|intake|method|method-standards|failure-modes|regulatory-precedent|grounding-register|patterns|facilitation|tools"
                           r"|evidence-register|quality-check|gcp-inspection-screen)\.md\b|\b(verbatim-passages|register\.schema|failure-mode-ids)\.json\b", re.I)
ENG_WORDS = re.compile(r"\bENGINEERING RULE\b")
ENG_ID = re.compile(r"\bA-ENG\d+\b")
# EVALUATIVE (A-R16): evaluative or causal wording that needs a passage, rule or input id in the same field. ENGINEERING RULE; unit tests.
EVALUATIVE = re.compile(r"\b(puts?|putting|places?|placing)\b[^.;:]{0,60}?\bat risk\b|\bundermin(e|es|ed|ing)\b|\bjeopardi[sz](e|es|ed|ing)\b"
                        r"|\bweaken(s|ed|ing)?\b|\bcalls? into question\b", re.I)
ANY_ID = re.compile(r"\b(A-(R|ENG|GOV)\d+|VP-A-\d+|AG-\d+)\b")
# LOCATOR (A-R17): an agent-drafted domain basis shows a quote or a document locator. ENGINEERING RULE: the forms are the plugin's.
LOCATOR = re.compile(r"[\"\u201c\u201d]|\b(p|pp|page|section|sec|table|figure|fig|listing|appendix)\.?\s*\d|\b[A-Z]{1,4}\d{1,3}\b|\u00a7")
# DATES (A-ENG8): ISO dates in date_facts; the pairs a rule compares. ENGINEERING RULE: field names are the plugin's; the questions are VP-A-114 / VP-A-101.
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DATE_PAIRS = [("sap_final", "first_patient", "sat_prespecified"),
              ("control_source_chosen", "first_patient", "control_source_prespecified"),
              ("control_source_chosen", "primary_data_cutoff", "control_source_prespecified")]
ENDPOINT_TYPES = {"surrogate", "clinical", "GAP"}
# REQUIRED: the fields of one register row, fixed by the register template (house format; ENGINEERING RULE).
REQUIRED = ["id", "kind", "source", "design", "phase", "size_n", "control", "primary_endpoint",
            "estimand", "replication_status", "safety_signals", "regulatory_precedent"]


def is_gap(v):
    return isinstance(v, str) and v.strip().upper() == "GAP"


def is_unknown(v):
    return isinstance(v, str) and v.strip().lower() in {"unknown", "n/a unknown", "not known"}


def rob_overall(domains):
    """RoB 2 Table 3. Returns (level, review_flag). review_flag is True when 'some concerns' appear in
    multiple domains: the source lets a reviewer raise the overall judgement to high in that case."""
    levels = [domains[d] for d in ROB_DOMAINS]
    if "high" in levels:
        return "high", False
    some = levels.count("some concerns")
    if some:
        return "some concerns", some >= 2
    return "low", False


def gap_fields(row):
    return {g.get("field") for g in row.get("gaps", []) if isinstance(g, dict)}


def check_row(row, markets, errors, warnings, flags, intervals=None):
    rid = row.get("id", "<no id>")
    err = lambda code, msg: errors.append({"row": rid, "code": code, "rule": CODE_RULE.get(code), "message": msg})
    fl = flags.setdefault(rid, [])
    check_dates(row, rid, err, intervals if intervals is not None else [])
    for f in REQUIRED:
        if f not in row:
            err("E_MISSING_FIELD", f"field '{f}' is absent; score it GAP with what is missing")
    if row.get("kind") == "gap":
        for g in row.get("gaps", []):
            if not (isinstance(g, dict) and g.get("missing") and g.get("why_it_matters")):
                err("E_GAP_INCOMPLETE", "a gap row needs 'missing' and 'why_it_matters'")
        if not row.get("gaps"):
            err("E_GAP_INCOMPLETE", "a gap row needs at least one gap entry")
        return
    # 'unknown' is never allowed
    for k, v in row.items():
        if is_unknown(v):
            err("E_UNKNOWN", f"'{k}' is 'unknown'; absent evidence must be GAP with missing and why_it_matters")
    # GAP fields need an entry in gaps[]
    declared = gap_fields(row)
    for k, v in list(row.items()):
        if is_gap(v) and k not in declared:
            err("E_GAP_UNEXPLAINED", f"'{k}' is GAP but gaps[] has no entry for it (missing, why_it_matters)")
    for g in row.get("gaps", []):
        if not (isinstance(g, dict) and g.get("field") and g.get("missing") and g.get("why_it_matters")):
            err("E_GAP_INCOMPLETE", "each gaps[] entry needs field, missing, why_it_matters")
    # sources
    srcs = row.get("source")
    srcs = srcs if isinstance(srcs, list) else [srcs]
    types = set()
    for s in srcs:
        if not isinstance(s, dict) or s.get("type") not in SOURCE_TYPES or not (s.get("ref") or s.get("ref") == 0):
            err("E_SOURCE", "each source needs type in %s and a ref (or [CHECK])" % sorted(SOURCE_TYPES))
        else:
            types.add(s["type"])
    if types and types <= WEAK_SOURCES:
        fl.append("NOT_REGULATORY_RECORD")
        if "regulatory_record" not in declared and not row.get("regulatory_record_gap"):
            err("E_PRESS_ONLY", "sources are press release / conference abstract only; add a regulatory_record gap (field 'regulatory_record') naming what is missing")
    # risk of bias
    if row.get("randomized") is True:
        others = row.get("rob2_other_results") or []
        if not isinstance(others, list):
            err("E_ROB", "rob2_other_results must be a list of RoB 2 judgements, one per further primary result (A-R12)")
            others = []
        for rb in [row.get("rob2")] + others:
            check_rob2(rid, rb, declared, err, warnings, fl)
    else:
        rob = row.get("rob")
        if isinstance(rob, dict) and "judged_by" not in rob and not is_gap(rob.get("overall")):
            warnings.append({"row": rid, "code": "W_ROB_JUDGED_BY", "rule": "A-R17", "message": "rob.judged_by is absent: say whether the judgement is the 'reviewer draft' or an 'agent draft'"})
        if isinstance(rob, dict) and "judged_by" in rob and rob["judged_by"] not in ROB_JUDGED_BY:
            err("E_ROB", f"rob.judged_by must be one of {sorted(ROB_JUDGED_BY)} (A-R17)")
        if not row.get("rob_tool") or "overall" not in (rob if isinstance(rob, dict) else {}):
            if not is_gap(rob):
                err("E_ROB", "non-randomized row needs rob_tool and rob.overall, or rob = GAP with a gaps[] entry")
        ctrl0 = str(row.get("control", "")).lower()
        single = ctrl0 in {"none", "single arm", "single-arm"} or row.get("single_arm") is True
        if not single and row.get("kind") != "gap" and not is_gap(rob) and row.get("rob_tool") != "ROBINS-I":
            err("E_ROBINS", "a non-randomized comparative row uses rob_tool 'ROBINS-I' (VP-A-230 to VP-A-235), or rob = GAP")
        if row.get("rob_tool") == "ROBINS-I" and isinstance(rob, dict) and not is_gap(rob.get("overall")):
            if isinstance(rob.get("domains"), dict):
                check_robins(rid, rob, err)
                if rob.get("judged_by") == "agent draft":
                    check_agent_basis(rob, ROBINS_I_DOMAINS, err, "rob")
            else:
                err("E_ROBINS", "a ROBINS-I judgement needs rob.domains (the seven domains) and a basis, or rob = GAP")
    _single_arm_and_rest(row, rid, markets, declared, err, warnings, fl)


def check_agent_basis(rb, domains, err, name):
    """A-R17: an agent draft states, for every domain it judges, the quoted fact and its locator (domain_basis).
    A ROBINS-I domain judged "no information" needs no quote (VP-A-233)."""
    db = rb.get("domain_basis")
    db = db if isinstance(db, dict) else {}
    missing = [d for d in domains if rb["domains"].get(d) != "no information"
               and not (isinstance(db.get(d), str) and db[d].strip() and LOCATOR.search(db[d]))]
    if missing:
        err("E_ROB_AGENT_BASIS", f"{name} is an agent draft but domain_basis has no quoted fact or locator for {missing}; quote the document "
            f"with its locator, or make the judgement GAP (RoB 2) / 'no information' (ROBINS-I) (A-R17)")


def check_dates(row, rid, err, intervals):
    """A-ENG8: dated facts carry a locator; the order agrees with the prespecification answers; day counts are computed here."""
    from datetime import date
    df = row.get("date_facts")
    if df is None:
        return
    if not isinstance(df, dict):
        err("E_DATE_SOURCE", "date_facts must be an object of {name: {date: YYYY-MM-DD or GAP, locator}} (A-ENG8)")
        return
    parsed = {}
    for k, f in df.items():
        d = f.get("date") if isinstance(f, dict) else None
        if is_gap(d):
            continue
        if not (isinstance(d, str) and ISO_DATE.match(d)) or not (str(f.get("locator") or "").strip()):
            err("E_DATE_SOURCE", f"date_facts.{k} needs date YYYY-MM-DD (or GAP) and a locator in the inputs; a date the inputs do not give is GAP (A-ENG8)")
            continue
        try:
            parsed[k] = date.fromisoformat(d)
        except ValueError:
            err("E_DATE_SOURCE", f"date_facts.{k}: '{d}' is not a calendar date (A-ENG8)")
    for a, b, field in DATE_PAIRS:
        if a in parsed and b in parsed:
            days = (parsed[a] - parsed[b]).days
            intervals.append({"row": rid, "from": b, "to": a, "days": days, "rule": "A-ENG8"})
            ans = row.get(field)
            if b == "first_patient" and ans is True and days >= 0:
                err("E_DATE_ORDER", f"{field} is true but {a} ({df[a]['date']}) is not before {b} ({df[b]['date']}) (A-R4, A-ENG8)")
            if field == "sat_prespecified" and ans is False and days < 0:
                err("E_DATE_ORDER", f"{field} is false but {a} ({df[a]['date']}) is before {b} ({df[b]['date']}) (A-R4, A-ENG8)")


def check_rob2(rid, rb, declared, err, warnings, fl):
    """RoB 2 for one result (VP-A-176): five domains, Table 3 overall (VP-A-009, VP-A-010)."""
    if is_gap(rb):
        if "rob2" not in declared:
            err("E_GAP_UNEXPLAINED", "rob2 is GAP without a gaps[] entry")
    elif not isinstance(rb, dict) or not isinstance(rb.get("domains"), dict):
        err("E_ROB", "randomized row needs rob2.domains (5 domains) or GAP")
    else:
        bad = False
        for d in ROB_DOMAINS:
            if rb["domains"].get(d) not in ROB_LEVELS:
                err("E_ROB", f"rob2 domain '{d}' must be one of {sorted(ROB_LEVELS)}")
                bad = True
        if not bad:
            level, review = rob_overall(rb["domains"])
            raised = review and rb.get("overall") == "high" and (rb.get("overall_raised_reason") or "").strip()
            if rb.get("overall") != level and not raised:
                hint = " or 'high' with overall_raised_reason (some concerns in several domains, RoB 2 Table 3)" if review else ""
                err("E_ROB_OVERALL", f"overall must be '{level}' (highest concern across domains){hint}; got {rb.get('overall')!r}")
            if review:
                warnings.append({"row": rid, "code": "W_ROB_REVIEW", "rule": "A-R5", "message": "'some concerns' in multiple domains: RoB 2 Table 3 lets a reviewer judge the overall as 'high' if confidence is substantially lowered"})
                fl.append("ROB_REVIEW")
            if not rb.get("basis"):
                err("E_ROB", "rob2.basis (quote or locator behind the judgements) is required")
            if not (rb.get("result") or "").strip():
                err("E_ROB", "rob2.result is required: RoB 2 is assessed for a specific result (outcome, measure, analysis)")
            if rb.get("effect_of_interest") not in ROB_EFFECTS:
                err("E_ROB", f"rob2.effect_of_interest must be one of {sorted(ROB_EFFECTS)} (RoB 2 domain 2 differs by effect)")
    if isinstance(rb, dict) and rb.get("judged_by") == "agent draft" and isinstance(rb.get("domains"), dict):
        check_agent_basis(rb, ROB_DOMAINS, err, "rob2")
    if isinstance(rb, dict):
        if "judged_by" not in rb:
            warnings.append({"row": rid, "code": "W_ROB_JUDGED_BY", "rule": "A-R17", "message": "rob2.judged_by is absent: say whether the judgement is the 'reviewer draft' or an 'agent draft'"})
        elif rb["judged_by"] not in ROB_JUDGED_BY:
            err("E_ROB", f"rob2.judged_by must be one of {sorted(ROB_JUDGED_BY)} (A-R17)")


def _single_arm_and_rest(row, rid, markets, declared, err, warnings, fl):
    # single-arm
    ctrl = str(row.get("control", "")).lower()
    if ctrl in {"none", "single arm", "single-arm"} or row.get("single_arm") is True:
        fl.append("SINGLE_ARM")
        if "external_control" not in row:
            err("E_SINGLE_ARM", "single-arm row needs 'external_control' (what comparison, from where) or GAP")
        if row.get("replication_status") == "replicated":
            err("E_SINGLE_ARM", "a single-arm result cannot be 'replicated' on its own")
        # FDA draft external-control guidance (VP-A-101, VP-A-104) and EMA reflection paper (VP-A-113, VP-A-114)
        sp = row.get("sat_prespecified", "MISSING")
        if sp == "MISSING" or sp not in SAT_PRESPECIFIED:
            err("E_SINGLE_ARM", "single-arm row needs 'sat_prespecified' (true / false / GAP): was the statistical analysis plan fixed before the first patient was included (VP-A-114)")
        elif sp in (True, False) and not (row.get("sat_prespecified_basis") or "").strip():
            err("E_SINGLE_ARM", "sat_prespecified true / false needs sat_prespecified_basis: the analysis-plan date and the first-patient date, each with a locator (A-R4)")
        ec = row.get("external_control")
        names_control = ec not in (None, "", "none", "None") and not is_gap(ec)
        if names_control:
            cs = row.get("control_source_prespecified", "MISSING")
            if cs == "MISSING" or cs not in SAT_PRESPECIFIED:
                err("E_SINGLE_ARM", "a row that names an external control needs 'control_source_prespecified' (true / false / GAP): did a pre-trial protocol name the control data sources (FDA draft, VP-A-101)")
            else:
                if cs in (True, False) and not (row.get("control_source_prespecified_basis") or "").strip():
                    err("E_SINGLE_ARM", "control_source_prespecified true / false needs control_source_prespecified_basis: the pre-trial document and its locator (A-R4)")
                if cs is False:
                    fl.append("CONTROL_SOURCE_NOT_PRESPECIFIED")
        ei = row.get("effect_isolation")
        if ei not in EFFECT_ISOLATION:
            err("E_SINGLE_ARM", f"single-arm row needs 'effect_isolation' (one of {sorted(EFFECT_ISOLATION)}): does the endpoint isolate the treatment effect")
        if sp is False:
            fl.append("SAT_NOT_PRESPECIFIED")
        if ei == "not unambiguous":
            fl.append("SAT_EFFECT_NOT_ISOLATED")
        fl.append("EXTERNAL_CONTROL_CAUTION")
    # subgroup
    if row.get("subgroup_claim") is True:
        fl.append("SUBGROUP_CLAIM")
        for k in ("prespecified", "interaction_test"):
            if k not in row:
                err("E_SUBGROUP", f"subgroup claim needs '{k}' (true / false / GAP)")
        if row.get("replication_status") != "replicated":
            fl.append("SUBGROUP_UNREPLICATED")
    # multiplicity (FDA Multiple Endpoints guidance)
    if row.get("kind") == "trial":
        mc = row.get("multiplicity_controlled", "MISSING")
        if mc == "MISSING" or mc not in MULTIPLICITY:
            err("E_MULTIPLICITY", "trial row needs multiplicity_controlled (true / false / GAP / not applicable): FDA Multiple Endpoints guidance (VP-A-200, VP-A-201)")
        if mc is False:
            fl.append("MULTIPLICITY_NOT_CONTROLLED")
        if row.get("claims_beyond_primary") is True and row.get("primary_met") is False:
            fl.append("SECONDARY_AFTER_FAILED_PRIMARY")
    # early stopping for benefit (Bassler 2010)
    if row.get("randomized") is True:
        se = row.get("stopped_early_for_benefit", "MISSING")
        if se == "MISSING" or se not in STOPPED_EARLY:
            err("E_STOPPED_EARLY", "randomized row needs stopped_early_for_benefit (true / false / GAP): truncated trials showed larger effects (VP-A-220, VP-A-221)")
        if se is True:
            fl.append("STOPPED_EARLY_FOR_BENEFIT")
            warnings.append({"row": rid, "code": "W_STOPPED_EARLY", "rule": "A-R8", "message": "stopped early for benefit: 'Truncated RCTs were associated with greater effect sizes than RCTs not stopped early. This difference was independent of the presence of statistical stopping rules and was greatest in smaller studies.' (VP-A-221); no numeric correction is applied (A-R15)"})
    # Hy's Law screen (FDA DILI guidance)
    if isinstance(row.get("safety_signals"), str) and LIVER.search(row["safety_signals"]):
        hs = row.get("hys_law_screen")
        if not isinstance(hs, dict) or any(hs.get(k, "MISSING") not in HYS_VALUES for k in HYS_LAW_KEYS):
            err("E_HYS_LAW", f"a liver signal needs hys_law_screen with {HYS_LAW_KEYS} (true / false / GAP): FDA DILI guidance (VP-A-210 to VP-A-212)")
        else:
            if any(is_gap(hs[k]) for k in HYS_LAW_KEYS) and "hys_law_screen" not in declared:
                err("E_GAP_UNEXPLAINED", "hys_law_screen has a GAP but gaps[] has no entry for hys_law_screen")
            if hs["bilirubin_2x_uln_without_alp"] is True and hs["other_cause_excluded"] is not False:
                fl.append("POTENTIAL_HYS_LAW_CASE")
                warnings.append({"row": rid, "code": "W_HYS_LAW", "rule": "A-R9", "message": "FDA DILI guidance: 'Finding one Hy's Law case in the clinical trial database is worrisome; finding two is considered highly predictive that the drug has the potential to cause severe DILI when given to a larger population.' (VP-A-213). Causality is the reviewer's judgement"})
            elif is_gap(hs["bilirubin_2x_uln_without_alp"]):
                fl.append("HYS_LAW_NOT_ASSESSABLE")
    # estimand (ICH E9(R1) III.C: four attributes; intercurrent events and strategies III.A / III.B)
    est = row.get("estimand")
    if isinstance(est, dict):
        miss = [n for n in ESTIMAND_ATTRIBUTES if n not in est]
        if miss:
            err("E_ESTIMAND", f"estimand lacks {miss}; the four E9(R1) attributes are {ESTIMAND_ATTRIBUTES}: state each or GAP")
        ies = est.get("intercurrent_events")
        if is_gap(ies):
            if "intercurrent_events" not in declared:
                err("E_GAP_UNEXPLAINED", "intercurrent_events is GAP without a gaps[] entry")
        elif not isinstance(ies, list) or not ies:
            err("E_ESTIMAND", "estimand.intercurrent_events must be a non-empty list of {event, strategy} or GAP (E9(R1) III.A-III.B)")
        else:
            for ie in ies:
                if not isinstance(ie, dict) or not ie.get("event") or ie.get("strategy") not in IE_STRATEGIES:
                    err("E_ESTIMAND", f"each intercurrent event needs 'event' and a 'strategy' in {sorted(IE_STRATEGIES)}")
    elif not is_gap(est) and est is not None:
        err("E_ESTIMAND", "estimand must be an object with the four attributes plus intercurrent_events, or GAP")
    if row.get("replication_status") not in REPLICATION and "replication_status" in row:
        err("E_REPLICATION", f"replication_status must be one of {sorted(REPLICATION)}")
    # regulatory precedent
    rp = row.get("regulatory_precedent")
    if isinstance(rp, dict):
        for m in markets:
            if m not in rp:
                err("E_PRECEDENT", f"regulatory_precedent.{m} is absent for a market in scope")
        if "US" in markets and isinstance(rp.get("US"), dict):
            us = rp["US"]
            if "surrogate_table_listed" not in us:
                err("E_PRECEDENT", "US precedent needs surrogate_table_listed (true / false / GAP)")
            et = us.get("endpoint_type", "MISSING")
            if et == "MISSING":
                warnings.append({"row": rid, "code": "W_ENDPOINT_TYPE", "rule": "A-R20", "message": "US precedent does not record endpoint_type (surrogate / clinical / GAP); a clinical endpoint is surrogate_table_listed false with the note 'clinical endpoint'"})
            elif et not in ENDPOINT_TYPES:
                err("E_PRECEDENT", f"US endpoint_type must be one of {sorted(ENDPOINT_TYPES)} (A-R20)")
            elif et == "clinical" and (us.get("surrogate_table_listed") is not False or "clinical endpoint" not in str(us.get("note", "")).lower()):
                err("E_PRECEDENT", "a clinical endpoint is recorded surrogate_table_listed false with the note 'clinical endpoint', whether or not the table was opened (A-R20)")
            elif is_gap(et) and not is_gap(us.get("surrogate_table_listed")):
                err("E_PRECEDENT", "endpoint_type GAP: surrogate_table_listed is GAP too (A-R20, A-R14)")
        if "EU" in markets and isinstance(rp.get("EU"), dict):
            eu = rp["EU"]
            if eu.get("note") != EU_NOTE and not eu.get("qualification_opinion_ref") and not eu.get("assessment_report_ref"):
                err("E_PRECEDENT", f"EU precedent must carry the note '{EU_NOTE}' or cite qualification_opinion_ref or assessment_report_ref")


def check_replication_refs(rows, errors):
    """A-R11 and A-R14: a replication label names the other row; that row's primary result must not be GAP or absent."""
    by_id = {r.get("id"): r for r in rows}
    for r in rows:
        st = r.get("replication_status")
        if st not in ("replicated", "not replicated"):
            continue
        rid = r.get("id", "<no id>")
        refs = r.get("replication_ref")
        refs = refs if isinstance(refs, list) else ([refs] if refs else [])
        refs = [x for x in refs if x in by_id and x != rid]
        if not refs:
            errors.append({"row": rid, "code": "E_REPLICATION_REF", "message": f"replication_status '{st}' needs replication_ref naming another register row (a completed study with results in the documents); a registered or ongoing study is not a result (A-R11)"})
            continue
        for x in refs:
            o = by_id[x]
            pm = o.get("primary_met", "MISSING")
            if o.get("kind") == "gap" or pm == "MISSING" or is_gap(pm) or (isinstance(pm, str) and pm.strip().upper().startswith("[CHECK]")):
                errors.append({"row": rid, "code": "E_GAP_FEEDS", "message": f"replication_status '{st}' rests on row {x}, whose primary result (primary_met) is GAP, [CHECK] or absent; a GAP never feeds another label; state what is blocked (A-R14)"})


def flag_basis(flags):
    """A-R18: each raised flag with its rule id and the full text of its registered passages."""
    try:
        reg = {e["id"]: e["text"] for e in json.loads(VP_FILE.read_text())["passages"]}
    except (OSError, ValueError, KeyError):
        reg = {}
    out = {}
    for fl in sorted({f for v in flags.values() for f in v}):
        rule, pids = FLAG_BASIS.get(fl, (None, []))
        out[fl] = {"rule": rule, "passages": pids, "text": " ".join(f"\"{reg.get(i, '[CHECK] passage not found')}\" ({i})" for i in pids)}
    return out


def check_robins(rid, rob, err):
    """ROBINS-I Table 2 overall rule (VP-A-234, VP-A-235)."""
    doms = rob["domains"]
    bad = False
    for d in ROBINS_I_DOMAINS:
        if doms.get(d) not in ROBINS_I_LEVELS:
            err("E_ROBINS", f"ROBINS-I domain '{d}' must be one of {sorted(ROBINS_I_LEVELS)}")
            bad = True
    if bad:
        return
    lv = [doms[d] for d in ROBINS_I_DOMAINS]
    ov = rob.get("overall")
    if "critical" in lv:
        need = {"critical"}
    elif "serious" in lv:
        need = {"serious"}
    elif "no information" in lv:
        need = {"no information"} | ({"low", "moderate"} if (rob.get("overall_reason") or "").strip() else set())
    elif all(x == "low" for x in lv):
        need = {"low"}
    else:
        need = {"moderate"}
    if ov not in need:
        err("E_ROBINS", f"ROBINS-I overall must be one of {sorted(need)} by Table 2; got {ov!r}")
    if not (rob.get("basis") or "").strip():
        err("E_ROBINS", "ROBINS-I rob.basis (quote or locator behind the judgements) is required")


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


def check_modes(data, rows, mode_ids, errors):
    ids = {r.get("id") for r in rows}
    screen = {m.get("mode_id"): m for m in data.get("failure_mode_screen", [])}
    for mid in mode_ids:
        m = screen.get(mid)
        if not m:
            errors.append({"row": mid, "code": "E_MODE_NOT_SCREENED", "message": f"failure mode {mid} not screened"})
            continue
        if m.get("state") not in MODE_STATES:
            errors.append({"row": mid, "code": "E_MODE_STATE", "message": f"state must be one of {sorted(MODE_STATES)}"})
        elif m["state"] == "triggered":
            if m.get("register_ref") in ids:
                if m.get("report_ref") != f"{REGISTER_CODE}:{m['register_ref']}":
                    errors.append({"row": mid, "code": "E_REPORT_REF", "message": f"report_ref must be '{REGISTER_CODE}:{m['register_ref']}'"})
                continue
            if not (m.get("dismissal_reason") or "").strip():
                errors.append({"row": mid, "code": "E_MODE_UNRESOLVED", "message": "triggered mode has no register row (register_ref) and no written dismissal_reason"})
        elif m["state"] == "cannot tell" and not (m.get("why") or "").strip():
            errors.append({"row": mid, "code": "E_MODE_STATE", "message": "'cannot tell' needs a 'why' naming the missing input"})


def validate(data, mode_ids):
    errors, warnings, flags = [], [], {}
    markets = data.get("markets", [])
    if not markets:
        errors.append({"row": "-", "code": "E_MARKET", "message": "markets in scope are required"})
    for m in markets:
        if m not in MARKETS:
            errors.append({"row": "-", "code": "E_MARKET_GAP", "message": f"market '{m}' is outside US and EU: [GAP], not assessed [A-R6]"})
    markets = [m for m in markets if m in MARKETS]
    if data.get("buyer_mode") not in {"bd", "investor"}:
        errors.append({"row": "-", "code": "E_INTAKE", "message": "buyer_mode must be 'bd' or 'investor'"})
    if data.get("unit") not in {"asset", "company"}:
        errors.append({"row": "-", "code": "E_INTAKE", "message": "unit must be 'asset' or 'company'"})
    for k in ("failure_mode_screen", "gaps", "reviewer"):
        if k not in data:
            errors.append({"row": "-", "code": "E_REGISTER_FIELDS", "message": f"'{k}' is required in every register (reviewer null = UNSIGNED)"})
    schema = json.loads(SCHEMA_FILE.read_text())
    for k in schema.get("required", []):
        if k not in data:
            errors.append({"row": "-", "code": "E_SCHEMA", "message": f"'{k}' is required by templates/register.schema.json"})
    if data.get("clinical_go_no_go") != "HUMAN ONLY":
        errors.append({"row": "-", "code": "E_GONOGO_FIELD", "message": 'clinical_go_no_go must be exactly "HUMAN ONLY": whether the clinical evidence supports going ahead is the named clinical development reviewer\'s call'})
    for pth, val in walk(data):
        if not isinstance(val, str):
            continue
        if any(re.search(rx, val, re.I) for rx in GONOGO):
            errors.append({"row": "-", "code": "E_GONOGO_TEXT", "message": f"{pth}: states a clinical go/no-go, approvability or a deal step; quote the seller in claim_quote or write the question for the reviewer"})
        if any(re.search(rx, val, re.I) for rx in NUMERIC_ADJUSTMENT):
            errors.append({"row": "-", "code": "E_NUMERIC_ADJUSTMENT", "message": f"{pth}: states a numeric discount, haircut, uplift, multiplier or correction; no registered source gives one; name the missing step as an open item (A-R15)"})
        if OWNER_RULING.search(val):
            errors.append({"row": "-", "code": "E_RULE_ID", "message": f"{pth}: 'owner ruling' is not a citable basis; cite the skill rule id (for example [A-R6] for the US and EU scope) (A-R13)"})
        if FILE_CITATION.search(val) or (ENG_WORDS.search(val) and not ENG_ID.search(val)):
            errors.append({"row": "-", "code": "E_FILE_CITATION", "message": f"{pth}: cites a skill file or an unnumbered ENGINEERING RULE; cite the id that holds the rule ([A-Rn], [A-ENGn], [A-GOVn]) (A-R13)"})
        if EVALUATIVE.search(val) and not ANY_ID.search(val):
            errors.append({"row": "-", "code": "E_UNSOURCED_EVALUATION", "message": f"{pth}: evaluative wording with no passage, rule or input id; say what the gap blocks, with its id (A-R16)"})
    for i, o in enumerate(data.get("options", []) or []):
        if not all((str(o.get(k) or "")).strip() for k in ("gap", "option", "effort", "risk")) or o.get("recommended", False) is not False:
            errors.append({"row": "-", "code": "E_OPTIONS", "message": f"options[{i}]: needs gap, option, effort, risk and recommended false"})
    asof = data.get("as_of")
    if asof is not None and not is_gap(asof):
        if not (isinstance(asof, str) and ISO_DATE.match(asof)) or not str(data.get("as_of_source") or "").strip():
            errors.append({"row": "-", "code": "E_DATE_SOURCE", "message": "as_of needs YYYY-MM-DD and as_of_source (the input that gives it); a date the inputs do not give is GAP, never the run date (A-ENG8)"})
    rows = data.get("rows", [])
    if not rows:
        errors.append({"row": "-", "code": "E_EMPTY", "message": "the register has no rows; if no clinical evidence was supplied, add a gap row"})
    intervals = []
    for r in rows:
        check_row(r, markets, errors, warnings, flags, intervals)
    check_modes(data, rows, mode_ids, errors)
    check_replication_refs(rows, errors)
    for e in errors:
        e.setdefault("rule", CODE_RULE.get(e["code"]))
    for rid in flags:
        flags[rid] = list(dict.fromkeys(flags[rid]))
    rv = data.get("reviewer") or {}
    import sys as _sys
    _tp = str(__import__("pathlib").Path(__file__).resolve().parents[3] / "tools")
    if _tp not in _sys.path:
        _sys.path.insert(0, _tp)
    import stop_screen as _stop
    for _c, _m in _stop.errors(data):
        errors.append({"row": "-", "code": _c, "message": _m})
    return {"ok": not errors, "errors": errors, "warnings": warnings, "row_flags": flags, "flag_basis": flag_basis(flags), "intervals": intervals,
            "status": "SIGNED" if isinstance(rv, dict) and rv.get("name") and rv.get("date") else "UNSIGNED",
            "counts": {"rows": len(rows), "errors": len(errors), "warnings": len(warnings)}}


def load_mode_ids(path):
    return json.loads(Path(path).read_text())["mode_ids"]


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    modes_path = FM_FILE
    if "--modes" in argv:
        modes_path = argv[argv.index("--modes") + 1]
        args = [a for a in args if a != modes_path]
    try:
        data = json.loads(Path(args[0]).read_text())
        mode_ids = load_mode_ids(modes_path)
    except (OSError, ValueError, KeyError) as e:
        print(f"cannot read input: {e}", file=sys.stderr)
        return 2
    out = validate(data, mode_ids)
    print(json.dumps(out, indent=2 if "--pretty" in argv else None))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
