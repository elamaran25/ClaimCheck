from pathlib import Path
import tempfile
import unittest

import cv2
import numpy as np
import pypdfium2 as pdfium

from data import check_photos, generate, photo, render


class Photos(unittest.TestCase):
    def setUp(self):
        _, altered, _ = generate.pair(7, "lotus", "uncertain", 0)
        self.source = altered["pages"][0]
        data, links = render.render("lotus", [self.source])
        self.fields = links[0]["fields"]
        with pdfium.PdfDocument(data) as pdf:
            self.scan = pdf[0].render(scale=photo.SCALE).to_numpy().copy()

    def test_repeat_and_isolation(self):
        before = self.scan.copy()
        original = generate.encode(self.source)
        for level in photo.LEVELS:
            args = self.scan, self.source, self.fields, level
            first = photo.capture(*args, 23)
            self.assertEqual(first, photo.capture(*args, 23))
            jpeg, label, meta = first
            self.assertEqual(meta["review_required"], level != "clean")
            self.assertEqual(label["extraction"]["total"]["state"], "unreadable")
            if level != "clean":
                self.assertNotEqual(jpeg, photo.capture(*args, 24)[0])
            if level != "severe":
                self.assertEqual(label, self.source)
                self.assertIsNone(meta["masked"])
            else:
                name = meta["masked"]
                self.assertEqual(label["extraction"][name],
                                 dict(state="unreadable", raw=None, value=None))
                label["extraction"][name] = self.source["extraction"][name]
                self.assertEqual(label, self.source)
        np.testing.assert_array_equal(self.scan, before)
        self.assertEqual(generate.encode(self.source), original)

    def test_landmark_moves_with_pixels(self):
        # A synthetic black rectangle isolates the PDF origin flip and perspective.
        h, w = self.scan.shape[:2]
        marker = np.full_like(self.scan, 255)
        marker[100:160, 200:320] = 0
        pw, ph = render.A4
        fields = {"patient_name": [200 * pw / w, ph - 160 * ph / h,
                                   320 * pw / w, ph - 100 * ph / h]}
        for level in photo.LEVELS:
            data, _, meta = photo.capture(marker, self.source, fields, level, 42)
            img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
            polygon = np.rint(meta["fields"]["patient_name"]).astype(np.int32)
            mask = cv2.fillConvexPoly(np.zeros_like(img), polygon, 1)
            inside = cv2.erode(mask, np.ones((7, 7), np.uint8))
            outside = cv2.dilate(mask, np.ones((13, 13), np.uint8))
            ring = outside - cv2.dilate(mask, np.ones((7, 7), np.uint8))
            self.assertLess(img[inside == 1].mean(), 70)
            self.assertGreater(img[ring == 1].mean(), 100)

    def test_saved_view_detects_corruption(self):
        jpeg, target, meta = photo.capture(self.scan, self.source, self.fields, "severe", 8)
        labels = generate.encode(target)
        stem = "train/example/severe/" + self.source["page_id"]
        record = dict(meta, split="train", claim_id="example", path=stem + ".jpg",
                      label=stem + ".json", sha256=photo.digest(jpeg),
                      label_sha256=photo.digest(labels))
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            photo.save(root / record["path"], jpeg)
            photo.save(root / record["label"], labels)
            args = root, record, self.source, {"fields": self.fields}
            check_photos.check_view(*args)
            record["review_required"] = False
            with self.assertRaisesRegex(ValueError, "review state"):
                check_photos.check_view(*args)
            record["review_required"] = True
            original = generate.encode(self.source)
            (root / record["label"]).write_bytes(original)
            with self.assertRaisesRegex(ValueError, "Incorrect page label"):
                check_photos.check_view(root, dict(record, label_sha256=photo.digest(original)),
                                        self.source, {"fields": self.fields})
            (root / record["label"]).write_bytes(labels)
            record["fields"]["patient_name"][0][0] += 10
            with self.assertRaisesRegex(ValueError, "projection"):
                check_photos.check_view(*args)
            (root / record["label"]).write_bytes(generate.encode(self.source))
            with self.assertRaisesRegex(ValueError, "Hash mismatch"):
                check_photos.check_view(*args)

    def test_reject_bad_inputs(self):
        for level, fields in [("other", self.fields), ("clean", {"total": [-20, 0, 0, 1]})]:
            with self.assertRaises(ValueError):
                photo.capture(self.scan, self.source, fields, level, 12)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "view.jpg"
            photo.save(path, b"original")
            with self.assertRaises(ValueError):
                photo.save(path, b"changed")
            self.assertEqual(path.read_bytes(), b"original")
