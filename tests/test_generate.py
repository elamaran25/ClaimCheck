import json
import unittest
from hashlib import sha256

from data.generate import FAMILIES, build, pair, registry
from ml.contracts import Claim


def inspect(claim):
    """Independent checks for the generator's fixed folder structure only."""
    pages = claim.pages
    result = []

    def record(rule, target, fields, inventory=False):
        result.append(dict(rule=rule, target=target,
                           evidence=[dict(page_id=p.page_id, path=f) for p, f in fields],
                           inventory=[p.page_id for p in pages] if inventory else []))

    for field in ("patient_name", "encounter_id"):
        if len({getattr(p.extraction, field).value for p in pages}) > 1:
            record("identity", field, [(p, field) for p in pages])
    reports = {p.extraction.report_id.value for p in pages if p.extraction.type == "report"}
    amounts = []
    for p in pages:
        e = p.extraction
        for start, end in [("admitted_on", "discharged_on"), ("service_start", "service_end"),
                           ("collected_on", "reported_on")]:
            if hasattr(e, start) and getattr(e, start).value > getattr(e, end).value:
                record("date_order", e.type, [(p, start), (p, end)])
        if e.type == "discharge_summary":
            for i, ref in enumerate(e.references):
                if ref.value not in reports:
                    record("missing_paper", ref.value, [(p, f"references[{i}]")], True)
        if e.type != "bill":
            continue
        for i, item in enumerate(e.items):
            if item.amount.value != int(item.quantity.value) * item.unit_price.value:
                raise AssertionError("Inconsistent line")
            amounts.append((p, f"items[{i}].amount", item.amount.value))
        if e.subtotal.state == "absent":
            continue
        if sum(value for _, _, value in amounts) != e.subtotal.value:
            record("bill_sum", "subtotal", [(q, f) for q, f, _ in amounts] + [(p, "subtotal")])
        if e.total.state == "unreadable":
            record("please_verify", "total", [(p, "total")])
        elif e.total.value != e.subtotal.value + e.tax.value - e.discount.value:
            record("bill_sum", "total", [(p, f) for f in ("subtotal", "discount", "tax", "total")])
    return result


class Generator(unittest.TestCase):
    def test_rebuild(self):
        self.assertEqual(build(), build())
        self.assertNotEqual(build(7), build(8))
        with self.assertRaises(ValueError):
            build(repeats=0)

    def test_families(self):
        with self.assertRaises(ValueError):
            pair(1, FAMILIES["test"][0], "total", 0)
        with self.assertRaises(ValueError):
            registry(dict(train=["x"], test=["x"]))
        files = build(repeats=2)
        owners = registry(FAMILIES)
        entities = {}
        for row in json.loads(files["manifest.json"])["records"]:
            split = row["split"]
            self.assertIn(split, ("train", "validation"))
            self.assertEqual(owners[row["family"]], split)
            self.assertIn(f"{split}/{row['clean_id']}.json", files)
            for page in json.loads(files[row["path"]])["pages"]:
                for field in ("hospital", "patient_name", "encounter_id", "prescriber",
                              "invoice_id", "report_id"):
                    if field in page["extraction"]:
                        value = page["extraction"][field]["value"]
                        self.assertEqual(entities.setdefault(value, split), split)

    def test_exact_findings(self):
        files = build()
        records = json.loads(files.pop("manifest.json"))["records"]
        self.assertCountEqual(files.keys(), [row["path"] for row in records])
        cases = set()
        for row in records:
            with self.subTest(path=row["path"]):
                content = files[row["path"]]
                self.assertEqual(sha256(content).hexdigest(), row["sha256"])
                claim = Claim.model_validate_json(content)
                self.assertEqual(inspect(claim), row["expected"])
                if claim.claim_id == row["clean_id"]:
                    self.assertEqual(row["expected"], [])
                    self.assertIn("report", [p.extraction.type for p in claim.pages])
                    if row["case"] == "continuation":
                        a, b = claim.pages[:2]
                        self.assertEqual(a.file_id, b.file_id)
                        self.assertEqual(b.page_number, 2)
                        self.assertEqual(b.extraction.continuation, "continued")
                        self.assertEqual(a.extraction.total.state, "absent")
                        self.assertEqual(b.extraction.total.state, "read")
                        cases.add("continuation")
                else:
                    cases.add(row["case"])
                    self.assertEqual(len(row["expected"]), 2 if row["case"] == "combined" else 1)
        self.assertEqual(cases, {"bill", "report", "discharge_summary", "total", "line_sum",
                                 "missing_report", "combined", "patient_name", "encounter_id",
                                 "uncertain", "continuation"})
