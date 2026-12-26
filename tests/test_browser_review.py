from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from data.generate import encode
from ml import browser_review, parent, review_host


class BrowserReview(unittest.TestCase):
    def test_equal_pixels_retain_distinct_sources_and_exclude_labels(self):
        with TemporaryDirectory() as folder, patch.object(parent, "SOURCE", Path(folder)):
            image = Path(folder)/"demo.jpg"
            image.write_bytes(b"fixture")
            records = []
            for pid in ("first","second"):
                page = dict(page_id=pid,file_id=pid,page_number=1,extraction={"type":"bill"})
                view = dict(path=image.name,sha256=parent.digest(image),route="bill")
                records.append(dict(claim=dict(claim_id=pid,pages=[page]),images={pid:view}))
            plan, sources = review_host.prepare(records,True,False)
            self.assertEqual(len(sources),1)
            self.assertEqual(plan["aliases"],{"first":"first","second":"first"})
            self.assertEqual(plan["claims"][1]["pages"][0]["page_id"],"second")
            self.assertNotIn(b"extraction",encode(plan))
            image.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                review_host.prepare(records,True,False)

    def test_reject_wrong_archive_digest(self):
        with TemporaryDirectory() as folder, patch.object(review_host.rows,"TRAIN",Path(folder)):
            (Path(folder)/"p.json").write_bytes(encode(dict(id="p",sha="other")))
            with self.assertRaisesRegex(ValueError,"Archive mismatch"):
                review_host.archive(dict(id="p",sha="expected"),None,True)

    def test_changed_link_or_duplicate_issue_is_detectable(self):
        issue = dict(rule="identity",target="patient_name",inventory=[],
                     evidence=[dict(page_id="p",path="patient_name")])
        signatures = browser_review.signatures
        self.assertNotEqual(signatures([issue]),signatures([issue,issue]))
        self.assertNotEqual(signatures([issue]),signatures([dict(issue,evidence=[])]))

    def test_nearest_rank(self):
        self.assertEqual(browser_review.percentiles(list(range(20,0,-1))),[10,19])
