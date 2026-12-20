from collections import Counter
from copy import deepcopy
import json
import unittest

from data.generate import encode, pair
from ml.contracts import Claim
from ml.scoring import ratio, score_claim, score_findings, score_pages


class Scoring(unittest.TestCase):
    def setUp(self):
        _, data, self.expected = pair(10, "lotus", "combined", 0)
        self.claim = Claim.model_validate_json(encode(data))
        self.outputs = {p.page_id: p.extraction.model_dump_json() for p in self.claim.pages}
        self.pid = self.claim.pages[0].page_id

    def score(self, outputs):
        return score_pages(self.claim, outputs, "lotus", "clean")

    def test_failures_keep_denominator(self):
        gold = self.score(self.outputs)
        for status, raw in (("missing", ""), ("timeout", None), ("invalid", "{"),
                            ("invalid", '{"type":"bill","type":"unknown","reason":"uncertain"}'),
                            ("invalid", self.claim.pages[0].model_dump_json()),
                            ("wrong_type", self.outputs[self.claim.pages[1].page_id]),
                            ("abstention", '{"type":"unknown","reason":"uncertain"}')):
            with self.subTest(status=status):
                predictions = dict(self.outputs)
                if status == "missing":
                    del predictions[self.pid]
                else:
                    predictions[self.pid] = raw
                result = self.score(predictions)
                self.assertEqual(result["status/" + status], 1)
                self.assertEqual(result["all/eligible"], gold["all/eligible"])
                self.assertEqual(result["all/hits"], gold["all/hits"] - gold["type/bill/eligible"])
        with self.assertRaises(ValueError):
            self.score({"alien": "{}"})
        self.assertIsNone(ratio(Counter(), "matched", "planted"))

    def test_end_to_end_abstention(self):
        options = dict(encounter=True, complete=True, additive=True)
        result, _ = score_claim(self.claim, self.outputs, self.expected, "lotus", "clean", **options)
        self.assertEqual(result["matched"], len(self.expected))
        self.outputs[self.pid] = "{"
        result, findings = score_claim(self.claim, self.outputs, self.expected,
                                       "lotus", "clean", **options)
        self.assertEqual(result["matched"], 0)
        self.assertEqual(result["missed"], len(self.expected))
        self.assertTrue(findings)
        self.assertTrue(all(f["rule"] == "please_verify" for f in findings))

    def test_normalisation_and_fixed_row_order(self):
        bill = json.loads(self.outputs[self.pid])
        bill["items"][0]["quantity"]["value"] += ".00"
        bill["hospital"]["value"] = bill["hospital"]["value"].replace(" ", "  ")
        bill["items"].append(deepcopy(bill["items"][0]))
        bill["continuation"] = "continued"
        self.outputs[self.pid] = encode(bill)
        score = self.score(self.outputs)
        self.assertEqual(score["all/hits"], score["all/eligible"])
        self.assertEqual(score["extra_rows"], 1)
        self.assertEqual(score["continuation_errors"], 1)
        bill["items"].reverse()
        bill["items"][0], bill["items"][1] = bill["items"][1], bill["items"][0]
        bill["invoice_id"]["value"] = "0" + bill["invoice_id"]["value"]
        self.outputs[self.pid] = encode(bill)
        score = self.score(self.outputs)
        self.assertEqual(score["field/items[0].description/hits"], 0)
        self.assertEqual(score["field/invoice_id/hits"], 0)

    def test_populated_nonread(self):
        for case, key in (("continuation", "absent"), ("uncertain", "uncertain")):
            clean, changed, _ = pair(8, "cedar", case, 0)
            claim = Claim.model_validate_json(encode(changed or clean))
            page = claim.pages[0]
            guess = page.extraction.model_dump(mode="json")
            guess["total"] = dict(state="read", raw="1.00", value=100)
            score = score_pages(claim, {page.page_id: encode(guess)}, "cedar", "clean")
            self.assertEqual(score["populated_" + key], 1)
            self.assertEqual(score["field/total/hits"], 0)

    def test_match_once_exact_inventory_and_links(self):
        total, missing = self.expected
        duplicate = deepcopy(total)
        duplicate["evidence"].reverse()
        wrong = deepcopy(missing)
        wrong["inventory"].pop()
        bad_link = deepcopy(total)
        bad_link["evidence"][0]["path"] = "invoice_id"
        prompt = dict(missing, rule="please_verify")
        score = score_findings(self.expected, [duplicate, total, wrong, bad_link, prompt])
        self.assertEqual(score["matched"], 1)
        self.assertEqual(score["unmatched"], 3)
        self.assertEqual(score["wrong_links"], 2)
        self.assertEqual(score["prompts"], 1)
        self.assertEqual(score_findings([], [total, total])["false_alarms"], 1)
        self.assertEqual(score_findings([], [prompt])["false_alarms"], 0)
