from copy import deepcopy
import unittest

from data.generate import encode, pair
from ml.checks import check, classify
from ml.contracts import Claim
from ml.evaluate import evaluate


def run_checks(data, **options):
    flags = dict(encounter=True, complete=True, additive=True)
    return check(Claim.model_validate_json(encode(data)), **(flags | options))


class Checks(unittest.TestCase):
    def test_oracle_and_native_text(self):
        results = evaluate()
        self.assertEqual(set(results), {"train", "validation"})
        for counts in results.values():
            self.assertEqual(counts["native_correct"], counts["pages"])
            self.assertEqual(counts["recall"], 1)
            self.assertEqual(counts["false_alarm_rate"], 0)
            self.assertEqual(counts["oracle_accuracy"], 1)
            self.assertGreater(counts["matched_prompts"], 0)
            self.assertEqual(counts["unmatched"], 0)

    def test_headings(self):
        self.assertEqual(classify("Demo Hospital INPATIENT INVOICE (CONTINUED)"), "bill")
        self.assertEqual(classify("  LABORATORY   REPORT "), "report")
        for text in ("", "Add the prescription", "Prescription\nDischarge summary",
                     "Laboratory report requested", "Unsupported"):
            self.assertEqual(classify(text), "unknown")

    def test_inventory_and_reference(self):
        clean, missing, _ = pair(9, "lotus", "missing_report", 0)
        for options in (dict(complete=False), dict(encounter=False)):
            self.assertTrue(all(f["rule"] == "please_verify" for f in run_checks(missing, **options)))
        report = clean["pages"][-1]
        other = deepcopy(report)
        other.update(file_id="other", page_id="other")
        clean["pages"].append(other)
        self.assertEqual(run_checks(clean)[0]["rule"], "please_verify")
        missing["pages"].append(report)
        for extraction in (dict(type="unknown", reason="uncertain"),
                           dict(report["extraction"], report_id=dict(state="absent", raw=None, value=None))):
            report["extraction"] = extraction
            findings = run_checks(missing)
            self.assertTrue(findings)
            self.assertTrue(all(f["rule"] == "please_verify" for f in findings))

    def test_arithmetic_requires_complete_continuation(self):
        claim, _, _ = pair(9, "cedar", "continuation", 0)
        first = claim["pages"].pop(0)
        self.assertEqual(run_checks(claim)[0]["rule"], "please_verify")
        claim["pages"].append(first)
        self.assertEqual(run_checks(claim), [])
        bill = claim["pages"][0]["extraction"]
        bill["tax"] = dict(state="absent", raw=None, value=None)
        self.assertEqual(run_checks(claim)[0]["target"], "tax")
        self.assertEqual(run_checks(claim, additive=False)[0]["rule"], "please_verify")
        bill["items"] = []
        self.assertEqual(run_checks(claim)[0]["target"], "invoice")

    def test_free_text_cannot_prove_missing_report(self):
        _, claim, _ = pair(9, "lotus", "missing_report", 0)
        discharge = claim["pages"][-1]["extraction"]
        discharge["references"] = [dict(state="read", value="Sample test", raw="Sample test")]
        self.assertEqual(run_checks(claim)[0]["rule"], "please_verify")
        discharge["references"] = []
        self.assertEqual(run_checks(claim), [])

    def test_uncertain_identity_and_date(self):
        _, claim, _ = pair(9, "lotus", "patient_name", 0)
        self.assertEqual(run_checks(claim, encounter=False)[0]["rule"], "please_verify")
        uncertain = dict(state="ambiguous", raw="?", value=None)
        claim["pages"][1]["extraction"]["patient_name"] = uncertain
        claim["pages"][0]["extraction"]["service_end"] = uncertain
        findings = run_checks(claim)
        self.assertEqual({f["target"] for f in findings}, {"patient_name", "bill"})
        self.assertTrue(all(f["rule"] == "please_verify" for f in findings))
