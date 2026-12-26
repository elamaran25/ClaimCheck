import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from data.generate import encode, pair
from ml import rows
from ml.contracts import Claim


class InvoiceRows(unittest.TestCase):
    def test_missing_continuation(self):
        record = {"claim":{"pages":[dict(file_id="file", page_number=1, page_id="page")]}}
        result = {"bill-key":dict(rows=2, text="Page 1 of 2")}
        rows.verify_sequence([record], {("routed","page"):"bill-key"}, result)
        self.assertIsNone(result["bill-key"]["rows"])

    def test_wrong_geometry_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path/"a.json").write_bytes(encode(dict(id="b",sha="hash")))
            with self.assertRaisesRegex(ValueError, "Wrong source"):
                rows.inspect({"bill-hash":("a","bill","x")}, {}, path)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(rows,"OUT",Path(tmp)):
            with patch.object(rows,"configuration",return_value={}):
                with self.assertRaises(FileExistsError):
                    rows.compare(False)

    def test_exact_evidence_and_unrelated_rules(self):
        for family in ("lotus","cedar"):
            for target in ("line_sum","total"):
                clean, changed, expected = pair(12,family,target,0)
                for data, wanted in [(clean,[]),(changed,expected)]:
                    claim = Claim.model_validate_json(encode(data))
                    counts = {p.page_id:len(p.extraction.items) for p in claim.pages
                              if p.extraction.type=="bill"}
                    actual = rows.fallback.guarded(claim,counts)
                    self.assertEqual(actual,wanted)
                    withheld = rows.fallback.guarded(claim,{})
                    self.assertEqual(rows.independent(actual),rows.independent(withheld))
                    self.assertTrue(any(f["target"]=="invoice_rows" for f in withheld))
