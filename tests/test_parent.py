import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from data.generate import encode, pair
from data.seal import eligible, freeze
from ml import parent
from ml.replay import diagnose, replay


class Parent(unittest.TestCase):
    def test_shape_diagnostic(self):
        self.assertEqual(diagnose('{"patient_name":"Demo"}'), "plain patient_name string")
        self.assertEqual(diagnose('{"patient_name":{}}'), "other object")
        self.assertEqual(diagnose('{"x":0,"x":1}'), "parse failure or repeated key")

    def test_replay_rejects_another_parent(self):
        with TemporaryDirectory() as folder, patch.object(parent, "OUT", Path(folder)):
            freeze(parent.OUT / "settings.json", encode(dict(seal=parent.SEAL_HASH, revision="other")))
            with self.assertRaisesRegex(ValueError, "parent"):
                replay()

    def test_eligibility(self):
        row = dict(family="lotus", split="train", level="clean", review_required=False, masked=None)
        self.assertTrue(eligible(row))
        for change in [dict(level="mild"), dict(review_required=True), dict(masked="total")]:
            self.assertFalse(eligible(row | change))
        for change in [dict(family="indigo"), dict(split="test")]:
            with self.assertRaises(ValueError):
                eligible(row | change)

    def test_seal_refuses_overwrite_and_changed_split(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            data = root / "validation.json"
            expected = freeze(data, b"[]")
            self.assertEqual(freeze(data, b"[]"), expected)
            with self.assertRaises(ValueError):
                freeze(data, b"[1]")
            seal = freeze(root / "manifest.json", encode(dict(hashes=dict(validation=expected))))
            with patch.object(parent, "SEAL_HASH", seal):
                self.assertEqual(parent.validation(root), [])
                data.write_bytes(b"[1]")
                with self.assertRaisesRegex(ValueError, "split"):
                    parent.validation(root)
            with self.assertRaisesRegex(ValueError, "seal"):
                parent.validation(root)

    def test_route_separation_and_reuse(self):
        clean, altered, ledger = pair(1, "indigo", "total", 0)
        records = []
        answers = {}
        for claim, expected in [(clean, []), (altered, ledger)]:
            images = {}
            for page in claim["pages"]:
                kind = page["extraction"]["type"]
                pid = page["page_id"]
                digest = pid if kind == "bill" else kind
                images[pid] = dict(route=kind, sha256=digest, path=pid)
                answers[kind + "-" + digest] = dict(pid=pid, raw=json.dumps(page["extraction"]), seconds=1)
            records.append(dict(images=images, claim=claim, expected=expected, family="indigo"))
        jobs, lookup = parent.requests(records)
        self.assertEqual(set(jobs), set(answers))
        self.assertLess(len(jobs), sum(len(r["images"]) for r in records))
        scores, _ = parent.summarize(records, lookup, answers)
        self.assertEqual(scores["routed"], scores["gold_type"])
        self.assertEqual(scores["routed"]["recall"], 1)
        pid = altered["pages"][0]["page_id"]
        records[-1]["images"][pid]["route"] = "report"
        jobs, lookup = parent.requests(records)
        self.assertNotEqual(lookup["routed", pid], lookup["gold_type", pid])
        answers[lookup["routed", pid]] = dict(pid=pid, raw="bad", seconds=1)
        scores, _ = parent.summarize(records, lookup, answers)
        self.assertEqual(scores["routed"]["status/invalid"], 1)
        self.assertEqual(scores["routed"]["recall"], 0)
        self.assertEqual(scores["gold_type"]["accuracy"], 1)
