import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ml import browser, ocr_report, ocr_review


class Browser(unittest.TestCase):
    def test_review_refuses_substituted_report(self):
        with TemporaryDirectory() as root, patch.object(ocr_review, "RUN", Path(root)):
            (Path(root) / "report.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "Unexpected browser report"):
                ocr_review.review()

    def test_paired_sampling(self):
        records = [dict(family=k, claim=dict(claim_id=k)) for k in ("a","b")]
        reference = {k: dict(counts={"all/hits":0, "all/eligible":10}) for k in ("a","b")}
        current = dict(reference, b=dict(counts={"all/hits":10,"all/eligible":10}))
        delta = ocr_report.paired(records,current,reference)
        self.assertEqual(delta["accuracy"], dict(delta=.5, interval=[0,1]))
        self.assertIsNone(delta["recall"]["interval"])
        with self.assertRaises(ValueError):
            ocr_report.paired(records,current,{})

    def test_join_rejects_changed_hash(self):
        jobs = {"bill-abc": ("p","bill","file")}
        with TemporaryDirectory() as root:
            folder = Path(root)
            path = folder / "p.json"
            path.write_text(json.dumps(dict(id="p",sha="abc",raw=None)))
            self.assertIsNone(ocr_report.read_results(jobs,folder)["bill-abc"]["raw"])
            path.write_text(json.dumps(dict(id="p",sha="xyz",raw=None)))
            with self.assertRaises(ValueError):
                ocr_report.read_results(jobs,folder)

    def test_browser_asset_boundary(self):
        self.assertTrue(all(browser.APP in path.parents for path in browser.assets().values()))
        self.assertFalse(any(path.endswith(".json") for path in browser.assets()))
