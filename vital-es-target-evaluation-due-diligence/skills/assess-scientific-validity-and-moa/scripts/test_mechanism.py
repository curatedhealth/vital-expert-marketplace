import copy
import json
import tempfile
import unittest
from pathlib import Path

import mechanism_check as mc

HERE = Path(__file__).resolve().parent
FIX = HERE.parent / "evals" / "fixtures"
GOOD = json.loads((FIX / "good-mechanism-input.v2.json").read_text())
ITEMS = ["study_design", "sample_size", "inclusion_and_exclusion_criteria", "randomisation", "blinding", "outcome_measures", "statistical_methods", "experimental_animals", "experimental_procedures", "results"]


def out(inp):
    return mc.run(inp)


class TestChain(unittest.TestCase):
    def test_human_genetic_link(self):
        self.assertEqual(out(GOOD)["evidence_chain"]["link"], "human_genetic")

    def test_clinical_pharmacology_when_no_genetic(self):
        g = copy.deepcopy(GOOD)
        g["human_evidence"][0]["kind"] = "clinical_pharmacology"
        self.assertEqual(out(g)["evidence_chain"]["link"], "clinical_pharmacology")

    def test_unsourced_human_evidence_does_not_count(self):
        g = copy.deepcopy(GOOD)
        g["human_evidence"][0].pop("source")
        o = out(g)
        self.assertEqual(o["evidence_chain"]["link"], "preclinical_only")
        self.assertTrue(any("preclinical evidence alone" in x["consequence"] for x in o["gaps"]))

    def test_none_when_nothing_sourced(self):
        o = out({"target": {"name": "T"}})
        self.assertEqual(o["evidence_chain"]["link"], "none")
        self.assertTrue(any("no sourced evidence" in x["consequence"] for x in o["gaps"]))

    def test_target_required(self):
        with self.assertRaises(mc.InputError):
            mc.run({})

    def test_go_no_go_is_human_only(self):
        o = out(GOOD)
        self.assertEqual(o["scientific_go_no_go"], "HUMAN ONLY")
        self.assertEqual(o["status"], "UNSIGNED")


class TestArrive(unittest.TestCase):
    def test_counts_reported_missing_and_not_assessable(self):
        a = {r["id"]: r for r in out(GOOD)["preclinical_arrive"]}
        self.assertEqual((a["P1"]["reported"], a["P1"]["of"]), (8, 10))
        self.assertEqual(a["P1"]["not_reported"], ["blinding"])
        self.assertEqual(a["P1"]["not_assessable"], ["inclusion_and_exclusion_criteria"])
        self.assertEqual(a["P2"]["reported"], 10)

    def test_not_assessable_becomes_gap(self):
        self.assertTrue(any("inclusion_and_exclusion_criteria" in g["field"] for g in out(GOOD)["gaps"]))

    def test_unknown_item_name_rejected(self):
        g = copy.deepcopy(GOOD)
        g["preclinical"][0]["arrive"]["housing"] = True
        with self.assertRaises(mc.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_ARRIVE")

    def test_ten_items_exactly(self):
        rules = json.loads((HERE.parent / "references" / "rules" / "mechanism-rules.json").read_text())["rules"]
        self.assertEqual([r for r in rules if r["id"] == "ARRIVE-ESSENTIAL-10"][0]["items"], ITEMS)

    def test_disabled_rule_not_applied(self):
        rules = json.loads((HERE.parent / "references" / "rules" / "mechanism-rules.json").read_text())
        for r in rules["rules"]:
            if r["id"] == "ARRIVE-ESSENTIAL-10":
                r["status"] = "[CHECK]"
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(rules, f)
        o = mc.run(GOOD, f.name)
        self.assertIn("not assessed", o["preclinical_arrive"][0]["arrive"])
        self.assertTrue(any("ARRIVE-ESSENTIAL-10" in m for m in o["checks"]))


class TestReproduction(unittest.TestCase):
    def test_independent_partial(self):
        r = {x["id"]: x for x in out(GOOD)["reproduction"]}
        self.assertEqual(r["P1"]["status"], "independently partial")

    def test_originator_only_is_not_independent(self):
        r = {x["id"]: x for x in out(GOOD)["reproduction"]}
        self.assertEqual(r["P2"]["status"], "reproduced by the originator only")

    def test_independence_claim_by_originator_rejected(self):
        g = copy.deepcopy(GOOD)
        g["reproductions"][1]["independent_of_originator"] = True
        with self.assertRaises(mc.InputError) as c:
            out(g)
        self.assertEqual(c.exception.code, "E_REPRO")

    def test_no_reproduction_is_gap(self):
        g = copy.deepcopy(GOOD)
        g["reproductions"] = []
        o = out(g)
        self.assertEqual(o["reproduction"][0]["status"], "no reproduction supplied")
        self.assertTrue(any("single report" in x["consequence"] for x in o["gaps"]))

    def test_bad_result_rejected(self):
        g = copy.deepcopy(GOOD)
        g["reproductions"][0]["result"] = "sort of"
        with self.assertRaises(mc.InputError):
            out(g)


class TestBiomarkers(unittest.TestCase):
    def test_animal_only_engagement_is_flagged(self):
        b = out(GOOD)["biomarkers"]
        self.assertEqual(b["pharmacodynamic_in_humans_with_engagement"], [])
        self.assertIn("no sourced pharmacodynamic biomarker", b["flag"])

    def test_human_pd_biomarker_clears_flag(self):
        g = copy.deepcopy(GOOD)
        g["biomarkers"][0].update(used_in="human")
        b = out(g)["biomarkers"]
        self.assertEqual(b["pharmacodynamic_in_humans_with_engagement"], ["FICTIONAL phospho-substrate in blood"])
        self.assertNotIn("flag", b)

    def test_non_pd_type_does_not_count(self):
        g = copy.deepcopy(GOOD)
        g["biomarkers"][0].update(used_in="human", type="other")
        self.assertIn("flag", out(g)["biomarkers"])

    def test_bad_type_rejected(self):
        g = copy.deepcopy(GOOD)
        g["biomarkers"][0]["type"] = "magic"
        with self.assertRaises(mc.InputError):
            out(g)


class TestClass(unittest.TestCase):
    def test_adverse_precedents_without_differentiation_flagged(self):
        c = out(GOOD)["class"]
        self.assertEqual(c["counts"]["failed_efficacy"], 1)
        self.assertEqual(c["counts"]["class_safety_warning"], 1)
        self.assertEqual(len(c["flags"]), 2)

    def test_sourced_differentiation_clears_first_flag_not_the_safety_one(self):
        g = copy.deepcopy(GOOD)
        g["differentiation"] = [{"versus": "C1", "claim": "FICTIONAL selectivity", "basis": "FICTIONAL panel", "source": [{"ref": "F-7"}]}]
        c = out(g)["class"]
        self.assertEqual(len(c["flags"]), 1)
        self.assertIn("class-wide safety warning", c["flags"][0])

    def test_no_precedents_is_gap(self):
        g = copy.deepcopy(GOOD)
        g["class_precedents"] = []
        self.assertTrue(any("class risk cannot be judged" in x["consequence"] for x in out(g)["gaps"]))

    def test_bad_outcome_rejected(self):
        g = copy.deepcopy(GOOD)
        g["class_precedents"][0]["outcome"] = "flopped"
        with self.assertRaises(mc.InputError):
            out(g)


class TestContext(unittest.TestCase):
    def test_context_note_says_no_probability(self):
        self.assertIn("no probability is computed", out(GOOD)["context_note"])

    def test_no_numeric_probability_in_output(self):
        s = json.dumps(out(GOOD))
        self.assertNotIn("probability_of_success", s)
        self.assertNotIn("2.6", s)

    def test_every_rule_has_status_and_passage(self):
        for r in json.loads((HERE.parent / "references" / "rules" / "mechanism-rules.json").read_text())["rules"]:
            self.assertIn(r["status"], ("VERIFIED", "PARTIAL", "[CHECK]"))
            self.assertTrue(r["passage"])

    def test_contested_rule_is_disabled(self):
        rules = json.loads((HERE.parent / "references" / "rules" / "mechanism-rules.json").read_text())["rules"]
        self.assertEqual([r for r in rules if r["id"] == "SEOK-MOUSE-HUMAN-R2"][0]["status"], "[CHECK]")



class TestRegisteredPassages(unittest.TestCase):
    """Rules and constants must match the registered verbatim passages (references/verbatim-passages.json)."""

    @classmethod
    def setUpClass(cls):
        cls.reg = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}

    def test_arrive_items_match_registered_table_rows(self):
        items = json.loads((HERE.parent / "references" / "rules" / "mechanism-rules.json").read_text())["rules"][0]["items"]
        ids = [f"VP-F-{n:03d}" for n in range(12, 22)]
        self.assertEqual(len(items), 10)
        for item, pid in zip(items, ids):
            self.assertTrue(self.reg[pid].lower().startswith(item.replace("_", " ")), (item, self.reg[pid][:40]))

    def test_rule_passage_ids_resolve(self):
        for r in json.loads((HERE.parent / "references" / "rules" / "mechanism-rules.json").read_text())["rules"]:
            self.assertTrue(r["passage_ids"], r["id"])
            for pid in r["passage_ids"]:
                self.assertIn(pid, self.reg, r["id"])

    def test_best_definition_matches_passage(self):
        self.assertIn("A response biomarker that indicates biologic activity", self.reg["VP-F-075"])

    def test_engineering_constants_are_labeled(self):
        src = (HERE / "mechanism_check.py").read_text()
        for name in ("HUMAN_KINDS", "OUTCOMES", "REPRO", "BIOMARKER_TYPES"):
            i = src.index(name + " =")
            self.assertIn("#", src[max(0, i - 500):i], name)
        self.assertIn("ENGINEERING RULES", src)

class TestGroundingLaneChecks(unittest.TestCase):
    """Rules added 7 November 2026: replicability needs new data, pseudoreplication, class-warning basis."""

    @classmethod
    def setUpClass(cls):
        reg = json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"] for e in reg["passages"]}

    def test_passages_carry_the_sources_wording(self):
        self.assertIn("each of which has obtained its own data", self.p["VP-F-100"])
        self.assertIn("binary pass/fail", self.p["VP-F-101"])
        self.assertIn("pseudoreplication", self.p["VP-F-110"])
        self.assertIn("Experimental unit", self.p["VP-F-111"])
        self.assertIn("including any independent replications", self.p["VP-F-112"])
        self.assertIn("does not prove identical toxicity across compounds", self.p["VP-F-121"])
        self.assertIn("not proof of uniform class toxicity", self.p["VP-F-123"])
        self.assertIn("multiple application holders", self.p["VP-F-131"])
        self.assertIn("RS was highest for Online Mendelian Inheritance in Man", self.p["VP-F-141"])
        self.assertIn("highly sensitive to the choice of trait-indication similarity cutoff", self.p["VP-F-151"])
        self.assertIn("AB1: target–disease linkage", self.p["VP-F-161"])
        self.assertIn("causal linkage of the drug target with the disease", self.p["VP-F-162"])

    def test_rules_enabled_and_point_to_registered_passages(self):
        rules = json.loads((HERE.parent / "references" / "rules" / "mechanism-rules.json").read_text())["rules"]
        by = {r["id"]: r for r in rules}
        for rid in ("REPLICABILITY-DEF", "PSEUDOREPLICATION", "CLASS-EXTRAPOLATION", "SLC-MULTI-HOLDER"):
            self.assertEqual(by[rid]["status"], "VERIFIED")
            for pid in by[rid]["passage_ids"]:
                self.assertIn(pid, self.p)

    def test_reproduction_needs_new_data_flag(self):
        d = copy.deepcopy(GOOD)
        d["reproductions"][0].pop("new_data_collected")
        with self.assertRaises(mc.InputError):
            mc.run(d)

    def test_independent_requires_new_data(self):
        d = copy.deepcopy(GOOD)
        d["reproductions"][0]["new_data_collected"] = False
        o = mc.run(d)
        r = [x for x in o["reproduction"] if x["id"] == "P1"][0]
        self.assertEqual(r["status"], "not independently tested")
        self.assertEqual(r["independent_results"], [])

    def test_pseudoreplication_flag_and_gap(self):
        d = copy.deepcopy(GOOD)
        d["preclinical"][1]["n_counts_experimental_units"] = False
        o = mc.run(d)
        flags = [x.get("flag", "") for x in o["pseudoreplication"]]
        self.assertTrue(any("pseudoreplication risk" in f for f in flags))
        o = mc.run(GOOD)
        self.assertTrue(any("cannot be excluded" in x.get("flag", "") for x in o["pseudoreplication"]))

    def test_class_warning_basis(self):
        d = copy.deepcopy(GOOD)
        for c in d["class_precedents"]:
            c.pop("evidence_basis", None)
        o = mc.run(d)
        self.assertTrue(any("evidence basis" in g["field"] for g in o["gaps"]))
        d["class_precedents"][1]["evidence_basis"] = "guess"
        with self.assertRaises(mc.InputError):
            mc.run(d)

    def test_class_warning_text_says_vigilance_not_proof(self):
        o = mc.run(GOOD)
        text = " ".join(o["class"]["flags"])
        self.assertIn("does not prove identical toxicity", text)
        self.assertIn("labeling_context", o["class"])
        self.assertIn("DRAFT", o["class"]["labeling_context"])

    def test_context_note_names_variation_with_source(self):
        o = mc.run(GOOD)
        self.assertIn("Mendelian", o["context_note"])


class TestMethodGapsClosed(unittest.TestCase):
    """Genetic confidence, exposure-to-engagement chain, on-target safety (added 9 November 2026)."""

    @classmethod
    def setUpClass(cls):
        reg = json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())
        cls.p = {e["id"]: e["text"] for e in reg["passages"]}

    def test_passages_carry_the_wording(self):
        self.assertIn("confidence in variant-to-gene mapping", self.p["VP-F-142"])
        self.assertIn("noncoding variants", self.p["VP-F-152"])
        self.assertIn("concentration in relevant cells and tissues is adequate and linked to its efficacy", self.p["VP-F-169"])
        self.assertIn("demonstrate target engagement in patients", self.p["VP-F-172"])
        self.assertIn("three Pillars of survival", self.p["VP-F-173"])
        self.assertIn("not genetically linked to other diseases", self.p["VP-F-164"])
        self.assertIn("loss-of-function or gain-of-function mutations", self.p["VP-F-166"])
        self.assertIn("different phenotype to that induced by pharmacological means", self.p["VP-F-167"])
        self.assertIn("the broader the target expression, the higher the risk", self.p["VP-F-168"])

    def test_constants_match(self):
        self.assertEqual(mc.ENGAGEMENT_PILLARS, ("exposure_at_site", "target_binding", "functional_activity"))
        self.assertIn("[GAP]", mc.CAUSAL_GENE_CONFIDENCE)
        for name in ("CAUSAL_GENE_CONFIDENCE", "ENGAGEMENT_PILLARS", "ON_TARGET_ITEMS"):
            src = (HERE / "mechanism_check.py").read_text()
            i = src.index(name + " =")
            self.assertIn("#", src[max(0, i - 600):i], name)

    def test_genetic_confidence_reported_and_gap(self):
        o = mc.run(GOOD)
        self.assertEqual(o["genetic_confidence"][0]["causal_gene_confidence"], "mendelian_or_coding_variant")
        d = copy.deepcopy(GOOD)
        d["human_evidence"][0].pop("causal_gene_confidence")
        o = mc.run(d)
        self.assertTrue(any("causal-gene confidence" in g["field"] for g in o["gaps"]))
        d["human_evidence"][0]["causal_gene_confidence"] = "gwas_locus_unmapped"
        self.assertTrue(any("variant-to-gene mapping" in g["field"] for g in mc.run(d)["gaps"]))
        d["human_evidence"][0]["causal_gene_confidence"] = "strong"
        with self.assertRaises(mc.InputError):
            mc.run(d)

    def test_genetic_confidence_never_a_probability(self):
        s = json.dumps(mc.run(GOOD)["genetic_confidence"])
        self.assertNotIn("probability", s)
        self.assertNotIn("%", s)

    def test_engagement_chain(self):
        o = mc.run(GOOD)
        self.assertEqual(o["engagement_chain"]["functional_activity"], "not_shown")
        self.assertFalse(o["engagement_chain"]["all_shown_in_humans"])
        self.assertTrue(any("engagement chain" in g["field"] for g in o["gaps"]))
        d = copy.deepcopy(GOOD)
        for k in mc.ENGAGEMENT_PILLARS:
            d["engagement"][k] = {"state": "shown_in_humans", "source": [{"ref": "X"}]}
        o = mc.run(d)
        self.assertTrue(o["engagement_chain"]["all_shown_in_humans"])
        self.assertFalse(any("engagement chain" in g["field"] for g in o["gaps"]))

    def test_engagement_unsourced_shown_becomes_gap_and_bad_state_rejected(self):
        d = copy.deepcopy(GOOD)
        d["engagement"]["target_binding"] = {"state": "shown_in_humans"}
        self.assertEqual(mc.run(d)["engagement_chain"]["target_binding"], "[GAP]")
        d["engagement"]["target_binding"] = {"state": "probably"}
        with self.assertRaises(mc.InputError):
            mc.run(d)

    def test_on_target_safety(self):
        o = mc.run(GOOD)
        self.assertEqual(o["on_target_safety"]["knockout_phenotype"], "[GAP]")
        self.assertEqual(o["on_target_safety"]["tissue_expression"], "sourced")
        self.assertTrue(any("on-target safety: knockout phenotype" in g["field"] for g in o["gaps"]))

    def test_old_input_still_runs_with_gaps(self):
        old = json.loads((FIX / "good-mechanism-input.json").read_text())
        o = mc.run(old)
        self.assertTrue(any("on-target safety" in g["field"] for g in o["gaps"]))


class TestRound2(unittest.TestCase):
    """Skill rules F-R3 (summary-only sources), F-R8 (conflicts as disclosed), F-R13 ([CHECK] never feeds), F-R15 (base rate is context), F-R17 (flags)."""

    def test_check_sourced_human_evidence_does_not_grade_the_chain(self):
        g = copy.deepcopy(GOOD)
        g["human_evidence"][0]["source"] = "[CHECK]"
        o = out(g)
        self.assertEqual(o["evidence_chain"]["link"], "preclinical_only")
        self.assertTrue(any("does not count toward the evidence-chain grade" in x["consequence"] for x in o["gaps"]))
        g["human_evidence"][0]["source"] = [{"ref": "[GAP]"}]
        self.assertEqual(out(g)["evidence_chain"]["link"], "preclinical_only")

    def test_check_sourced_engagement_is_not_shown(self):
        g = copy.deepcopy(GOOD)
        g["engagement"]["target_binding"] = {"state": "shown_in_humans", "source": "[CHECK]"}
        o = out(g)
        self.assertEqual(o["engagement_chain"]["target_binding"], "[GAP]")
        self.assertTrue(any("not counted as shown" in x["consequence"] for x in o["gaps"]))

    def test_check_sourced_on_target_finding_is_check_not_sourced(self):
        g = copy.deepcopy(GOOD)
        g["on_target_safety"]["tissue_expression"]["source"] = "[CHECK]"
        o = out(g)
        self.assertEqual(o["on_target_safety"]["tissue_expression"], "[CHECK]")

    def test_check_sourced_biomarker_and_differentiation_do_not_count(self):
        g = copy.deepcopy(GOOD)
        g["biomarkers"] = [{"name": "FICTIONAL marker", "type": "pharmacodynamic", "used_in": "human", "demonstrated_target_engagement": True, "source": "[CHECK]"}]
        g["differentiation"] = [{"versus": "C2", "claim": "FICTIONAL selectivity", "basis": "FICTIONAL panel", "source": "[CHECK]"}]
        o = out(g)
        self.assertIn("flag", o["biomarkers"])
        self.assertEqual(o["class"]["sourced_differentiation_items"], 0)
        g["differentiation"][0]["source"] = [{"ref": "F-8"}]
        g["differentiation"][0]["basis"] = "[GAP]"
        self.assertEqual(out(g)["class"]["sourced_differentiation_items"], 0)

    def test_check_sourced_reproduction_is_not_independent(self):
        g = copy.deepcopy(GOOD)
        g["reproductions"][0]["source"] = "[CHECK]"
        o = out(g)
        self.assertFalse(o["reproduction"][0]["status"].startswith("independently"))
        g["reproductions"][0].pop("source")
        self.assertFalse(out(g)["reproduction"][0]["status"].startswith("independently"))

    def test_summary_only_items_are_not_assessable(self):
        g = copy.deepcopy(GOOD)
        g["preclinical"][0]["source_kind"] = "summary"
        g["preclinical"][0]["arrive"] = {i: False for i in ITEMS}
        g["preclinical"][0]["arrive"]["outcome_measures"] = True
        row = out(g)["preclinical_arrive"][0]
        self.assertEqual(row["not_reported"], [])
        self.assertEqual(len(row["not_assessable"]), 9)
        self.assertEqual(row["items"]["outcome_measures"], "reported")
        self.assertEqual(row["items"]["blinding"], "not assessable")
        self.assertTrue(any("full study report" in x["field"] for x in out(g)["gaps"]))
        self.assertTrue(any("summary-only source" in f for f in out(g)["script_flags"]))

    def test_full_report_keeps_not_reported(self):
        g = copy.deepcopy(GOOD)
        g["preclinical"][0]["source_kind"] = "full_report"
        row = out(g)["preclinical_arrive"][0]
        self.assertEqual(row["not_reported"], ["blinding"])
        self.assertEqual(row["items"]["blinding"], "not reported")

    def test_source_kind_unset_is_a_gap_and_bad_kind_rejected(self):
        self.assertEqual(out(GOOD)["preclinical_arrive"][0]["source_kind"], "[GAP]")
        g = copy.deepcopy(GOOD)
        g["preclinical"][0]["source_kind"] = "slide"
        with self.assertRaises(mc.InputError):
            out(g)

    def test_every_study_shows_all_ten_items(self):
        for row in out(GOOD)["preclinical_arrive"]:
            self.assertEqual(list(row["items"]), ITEMS)

    def test_script_flags_collect_biomarker_and_class_flags(self):
        f = out(GOOD)["script_flags"]
        self.assertIn("no sourced pharmacodynamic biomarker shows target engagement in humans", f)
        self.assertIn("the class has adverse precedents and no sourced differentiation addresses them", f)

    def test_context_note_covers_base_rate_and_quotes_conflicts(self):
        n = out(GOOD)["context_note"]
        self.assertIn("VP-F-001", n)
        self.assertIn("never combined", n)
        self.assertIn("VP-F-005", n)
        self.assertNotIn("funder", n.lower())
        self.assertNotIn("10%", json.dumps(out(GOOD)))

    def test_arrive_full_report_passages_registered(self):
        reg = {e["id"]: e for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        self.assertIn("basic minimum to include in a manuscript", reg["VP-F-023"]["text"])
        self.assertIn("should be included in any manuscript that reports in vivo experiments", reg["VP-F-024"]["text"])
        self.assertEqual(reg["VP-F-024"]["cue"], "should")
        rules = {r["id"]: r for r in json.loads((HERE.parent / "references" / "rules" / "mechanism-rules.json").read_text())["rules"]}
        self.assertEqual(rules["ARRIVE-FULL-REPORT"]["status"], "VERIFIED")
        self.assertIn("VP-F-001", rules["MINIKEL-CONTEXT"]["passage_ids"])

    def test_minikel_disclosure_is_quoted_not_described(self):
        reg = {e["id"]: e["text"] for e in json.loads((HERE.parent / "references" / "verbatim-passages.json").read_text())["passages"]}
        self.assertNotIn("fund", reg["VP-F-005"].lower())
        root = HERE.parent
        banned = ("funder of target-genetics", "funders of the work", "funder of the work", "fund target-genetics", "investors that fund")
        for f in list(root.glob("*.md")) + list(root.glob("references/**/*.md")) + list(root.glob("references/**/*.json")) + list(root.glob("templates/*")) + list(root.glob("examples/*.md")) + list(root.glob("tasks/*.md")):
            t = f.read_text().lower()
            for b in banned:
                self.assertNotIn(b, t, (f.name, b))

    def test_disabled_full_report_rule_leaves_flags_as_given(self):
        import tempfile as _t
        rules = json.loads((HERE.parent / "references" / "rules" / "mechanism-rules.json").read_text())
        for r in rules["rules"]:
            if r["id"] == "ARRIVE-FULL-REPORT":
                r["status"] = "[CHECK]"
        with _t.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
            json.dump(rules, fh)
        g = copy.deepcopy(GOOD)
        g["preclinical"][0]["source_kind"] = "summary"
        o = mc.run(g, fh.name)
        self.assertEqual(o["preclinical_arrive"][0]["not_reported"], ["blinding"])
        self.assertTrue(any("ARRIVE-FULL-REPORT" in m for m in o["checks"]))
        Path(fh.name).unlink()



class TestRound3(unittest.TestCase):
    """Skill rules F-R22 (request facts are inputs), F-R23 (inputs as given), F-R24 (degree), F-ENG7 (formula), F-R12 (no file names)."""

    def repro(self, **kw):
        g = copy.deepcopy(GOOD)
        g["reproductions"][0].update(kw)
        return out(g)["reproduction"][0]

    def test_degree_relative_difference(self):
        d = self.repro(original_effect=80, repeat_effect=36)["degree"][0]
        self.assertEqual(d["relative_difference_pct"], 55)
        self.assertEqual(d["ratio"], 0.45)
        self.assertIn("55% smaller than the original [F-ENG7]", d["direction"])
        d = self.repro(original_effect=50, repeat_effect=21)["degree"][0]
        self.assertEqual(d["relative_difference_pct"], 58)

    def test_degree_larger_repeat(self):
        d = self.repro(original_effect=20, repeat_effect=30)["degree"][0]
        self.assertEqual(d["relative_difference_pct"], -50)
        self.assertIn("50% larger", d["direction"])

    def test_degree_never_on_flagged_values(self):
        d = self.repro(original_effect=80, repeat_effect="[GAP]")["degree"][0]
        self.assertIsNone(d["relative_difference_pct"])
        d = self.repro(original_effect=80, repeat_effect=36, source="[CHECK]")["degree"][0]
        self.assertIsNone(d["relative_difference_pct"])
        self.assertIn("F-R13", d["note"])

    def test_degree_opposite_direction_or_zero_not_computed(self):
        self.assertIsNone(self.repro(original_effect=40, repeat_effect=-5)["degree"][0]["relative_difference_pct"])
        self.assertIsNone(self.repro(original_effect=0, repeat_effect=5)["degree"][0]["relative_difference_pct"])

    def test_no_effects_no_degree(self):
        self.assertNotIn("degree", out(GOOD)["reproduction"][0])

    def test_request_item_source_counts(self):
        r = self.repro(source=[{"ref": "request item 6 (intake_6_reproductions[0])"}])
        self.assertTrue(r["status"].startswith("independently"))

    def test_biomarker_type_gap_accepted_not_counted(self):
        g = copy.deepcopy(GOOD)
        g["biomarkers"] = [{"name": "FICTIONAL marker", "type": "[GAP]", "used_in": "human", "demonstrated_target_engagement": True, "source": [{"ref": "F-9"}]}]
        o = out(g)
        self.assertEqual(o["biomarkers"]["pharmacodynamic_in_humans_with_engagement"], [])
        self.assertIn("no sourced pharmacodynamic biomarker shows target engagement in humans", o["script_flags"])

    def test_script_output_cites_no_files(self):
        import re
        rx = re.compile(r"\b[\w-]+\.(md|json)\b|ENGINEERING RULE")
        self.assertIsNone(rx.search(json.dumps(out(GOOD))))


if __name__ == "__main__":
    unittest.main()
