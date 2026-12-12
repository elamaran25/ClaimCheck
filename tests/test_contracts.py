"""Synthetic fixtures exercise the JSON boundary, including intentional discrepancies."""

import json
import unittest
from pathlib import Path

from pydantic import ValidationError

from ml.contracts import Bill, Claim, Discharge, Page, Prescription, Report

ABSENT = dict(state="absent", raw=None, value=None)
TYPES = {Bill: "bill", Discharge: "discharge_summary",
         Report: "report", Prescription: "prescription"}


def read(value, raw=None):
    return dict(state="read", raw=raw or str(value), value=value)


def page(model=Bill, **changes):
    fields = dict.fromkeys(model.model_fields, ABSENT)
    for name in ("items", "medicines", "references"):
        if name in fields:
            fields[name] = []
    fields.update(type=TYPES[model], continuation="first", encounter_id=read("0007"))
    fields.update(changes)
    return dict(page_id="p1", file_id="f1", page_number=1, extraction=fields)


def claim(*pages):
    return Claim.model_validate_json(json.dumps(
        dict(version="1.0", claim_id="fictional", pages=pages)))


class Contracts(unittest.TestCase):
    def test_all_types(self):
        for model in TYPES:
            with self.subTest(model=model):
                first = page(model)
                second = dict(page(model, continuation="continued"),
                              page_id="p2", page_number=2)
                result = claim(first, second)
                self.assertEqual(result.pages[0].extraction.encounter_id.value, "0007")
                self.assertIsNone(result.pages[1].extraction.patient_name.value)
                del first["extraction"]["hospital"]
                with self.assertRaises(ValidationError):
                    claim(first)

    def test_preserve_planted_errors(self):
        item = dict(description=read("Room"), quantity=read("1"),
                    unit_price=read(10000, "100.00"), amount=read(10000, "100.00"))
        bill = page(items=[item], total=read(11000, "110.00"))
        self.assertEqual(claim(bill).pages[0].extraction.total.value, 11000)
        claim(page(Discharge, admitted_on=read("2026-12-10"),
                   discharged_on=read("2026-12-09"), references=[read("Lab report")]))
        claim(page(Prescription, medicines=[dict(name=read("DemoMed"),
                   quantity=read("0.5"), strength=ABSENT)]))
        claim(page(Report, test_name=read("Test A"), reported_on=read("2026-12-12")))

    def test_uncertainty(self):
        for state in ("ambiguous", "conflicting", "unreadable"):
            unclear = dict(state=state, raw="01/02/26", value=None)
            claim(page(invoice_date=unclear))
            with self.assertRaises(ValidationError):
                claim(page(invoice_date=dict(unclear, value="2026-02-01")))
        claim(dict(page(), extraction=dict(type="unknown", reason="unsupported")))

    def test_invalid(self):
        for bad in (page(total=read(2.5)), page(total=read("100")),
                    page(invoice_date=read("2026-02-30")), page(encounter_id=read(7)),
                    page(Report, total=ABSENT), page(Prescription, medicines=[{}]),
                    page(Discharge, references=[None]), page(patient_name=None),
                    dict(page(), page_number=0), dict(page(), page_id=" "),
                    page(type="other"), page(total=dict(ABSENT, raw="10"))):
            with self.subTest(bad=bad), self.assertRaises(ValidationError):
                claim(bad)

    def test_sources(self):
        for pages in ([], [page(), dict(page(), page_id="p2")],
                      [page(), dict(page(), file_id="f2")]):
            with self.assertRaises(ValidationError):
                claim(*pages)
        claim(page(), dict(page(Report), file_id="f2", page_id="p2"))

    def test_exports_match(self):
        for model in (Page, Claim):
            path = Path("schemas/v1") / f"{model.__name__.lower()}.schema.json"
            exported = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(exported.pop("$schema"), "https://json-schema.org/draft/2020-12/schema")
            self.assertEqual(exported, model.model_json_schema())
