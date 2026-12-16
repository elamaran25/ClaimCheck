import json
import unittest
from hashlib import sha256

import pypdfium2 as pdfium

from data import generate, render


def scalars(obj, path=""):
    if isinstance(obj, list):
        for i, value in enumerate(obj):
            yield from scalars(value, f"{path}[{i}]")
    elif isinstance(obj, dict):
        if "state" in obj:
            if obj["state"] != "absent":
                yield path, obj
        else:
            for key, value in obj.items():
                yield from scalars(value, f"{path}.{key}" if path else key)


class Printing(unittest.TestCase):
    def test_boundaries(self):
        claim, _, _ = generate.pair(7, "lotus", "continuation", 0)
        pages = claim["pages"]
        for family, group in [("reserved-a", pages[:1]), ("lotus", pages[1:2]),
                              ("cedar", pages[:3])]:
            with self.assertRaises(ValueError):
                render.render(family, group)
        pages[0]["extraction"]["patient_name"]["raw"] = "A" * 100
        with self.assertRaisesRegex(ValueError, "overflow"):
            render.render("lotus", pages[:1])

    def test_determinism(self):
        for family in render.COLORS:
            claim, _, _ = generate.pair(7, family, "continuation", 0)
            pages = claim["pages"][:2]
            self.assertEqual(render.render(family, pages), render.render(family, pages))

    def test_every_printed_field(self):
        truth = generate.build()
        expected = {}
        for r in json.loads(truth["manifest.json"])["records"]:
            claim = json.loads(truth[r["path"]])
            for p in claim["pages"]:
                expected[p["page_id"]] = (r["family"], r["split"], claim["claim_id"], p)
        files = render.build()
        manifest = json.loads(files.pop("manifest.json"))
        self.assertEqual(manifest["parent_sha256"], sha256(truth["manifest.json"]).hexdigest())
        self.assertTrue(files.pop(manifest["license"]))
        for record in manifest["records"]:
            data = files.pop(record["path"])
            self.assertEqual(sha256(data).hexdigest(), record["sha256"])
            with pdfium.PdfDocument(data) as pdf:
                self.assertEqual(len(pdf), len(record["pages"]))
                for index, link in enumerate(record["pages"]):
                    family, split, claim, source = expected.pop(link["page_id"])
                    self.assertEqual((family, split, claim, source["file_id"]),
                                     tuple(record[k] for k in ("family", "split", "claim_id", "file_id")))
                    self.assertEqual(link["page_number"], index + 1)
                    self.assertEqual(source["page_number"], index + 1)
                    page = pdf[index]
                    text = page.get_textpage()
                    full = text.get_text_bounded()
                    fields = dict(scalars(source["extraction"]))
                    self.assertEqual(fields.keys(), link["fields"].keys())
                    self.assertIn(f"Page {index + 1} of {len(pdf)}", full)
                    if index + 1 < len(pdf):
                        self.assertNotIn("Total (INR)", full)
                        self.assertIn("Continued on next page", full)
                    if index:
                        self.assertIn("(continued)", full.lower())
                    for path, field in fields.items():
                        bounds = link["fields"][path]
                        actual = text.get_text_bounded(*bounds).strip()
                        self.assertEqual(actual, field["raw"] or "", (family, path, actual, field))
                        if field["state"] == "unreadable":
                            x, y, right, top = bounds
                            image = page.render().to_pil().convert("L")
                            patch = image.crop((x + 2, image.height - top + 2,
                                                right - 2, image.height - y - 2))
                            self.assertLess(patch.getextrema()[1], 80)
        self.assertFalse(expected)
        self.assertFalse(files)
