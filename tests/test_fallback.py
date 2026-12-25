import unittest
from unittest.mock import patch
from data.generate import encode, pair
from ml.contracts import Claim
from ml.fallback import guarded, close_readings
from ml import fallback_review


def run(data, count=3):
    claim = Claim.model_validate_json(encode(data))
    return guarded(claim, {claim.pages[0].page_id: count})


class Fallback(unittest.TestCase):
    def test_reject_unpinned_report(self):
        with patch("ml.parent.digest", return_value="changed"):
            with self.assertRaisesRegex(ValueError, "Unexpected fallback report"):
                fallback_review.review()

    def test_dropped_row_requires_review(self):
        clean, changed, expected = pair(12, "lotus", "line_sum", 0)
        clean["pages"][0]["extraction"]["items"].pop()
        findings = run(clean)
        self.assertEqual([f["rule"] for f in findings], ["please_verify"])
        self.assertEqual(findings[0]["evidence"][0]["path"], "items")
        self.assertEqual(run(changed), expected)
        self.assertFalse(any(f["rule"]=="bill_sum" for f in run(changed,None)))

    def test_separate_total_equation(self):
        _, changed, expected = pair(12, "cedar", "total", 0)
        changed["pages"][0]["extraction"]["items"].pop()
        self.assertIn(expected[0], run(changed))

    def test_ambiguous_ids_do_not_create_fixes(self):
        self.assertTrue(close_readings(["IP-001O","IP-0010"]))
        self.assertFalse(close_readings(["IP-12345","IP-98765"]))
        clean, changed, expected = pair(12, "lotus", "missing_report", 0)
        self.assertEqual(run(changed), expected)
        report = clean["pages"][-1]["extraction"]["report_id"]
        report["raw"] = report["value"] = "LAB-OTHER"
        result = run(clean)
        self.assertEqual(result[0]["rule"], "please_verify")
        self.assertIn("report_id",[e["path"] for e in result[0]["evidence"]])
        self.assertEqual(report["value"], "LAB-OTHER")

    def test_close_identity_preserves_evidence(self):
        clean, changed, expected = pair(12, "cedar", "encounter_id", 0)
        self.assertEqual(run(changed), expected)
        page = clean["pages"][1]["extraction"]
        value = page["encounter_id"]["value"][:-1]+"O"
        page["encounter_id"] = dict(state="read", raw=value, value=value)
        result = run(clean)
        self.assertEqual(result[0]["rule"], "please_verify")
        self.assertEqual(len(result[0]["evidence"]),len(clean["pages"]))
