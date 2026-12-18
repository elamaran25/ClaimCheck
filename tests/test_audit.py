import unittest

import cv2
import numpy as np

from data.audit import bind, check_family, compare, fingerprint


class Audit(unittest.TestCase):
    def test_leaked_family_and_entity(self):
        check_family(dict(split="train", family="lotus"))
        for split in ("validation", "unknown"):
            with self.assertRaisesRegex(ValueError, "Family"):
                check_family(dict(split=split, family="lotus"))
        owners = {}
        bind(owners, ("patient_name", "Demo A"), "train")
        with self.assertRaisesRegex(ValueError, "ownership"):
            bind(owners, ("patient_name", "Demo A"), "validation")

    def test_duplicate_outside_pair(self):
        owners = {}
        for _ in range(2):
            bind(owners, ("pdf", "same"), ("train", "pair-a"))
        with self.assertRaisesRegex(ValueError, "ownership"):
            bind(owners, ("pdf", "same"), ("train", "pair-b"))

    def test_exact_and_recompressed_cross_split(self):
        image = np.full((512, 384), 255, np.uint8)
        for y in range(50, 350, 40):
            cv2.putText(image, str(y), (30, y), cv2.FONT_HERSHEY_SIMPLEX, 1, 0, 2)
        _, jpeg = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 80])
        copy = cv2.imdecode(jpeg, cv2.IMREAD_GRAYSCALE)
        self.assertFalse(np.array_equal(image, copy))
        a = dict(split="train", path="a", sha256="original")
        b = dict(a, split="validation", path="b")
        original = a, fingerprint(image)
        with self.assertRaisesRegex(ValueError, "exact"):
            compare([original, (b, fingerprint(image))])
        b["sha256"] = "recompressed"
        with self.assertRaisesRegex(ValueError, "near"):
            compare([original, (b, fingerprint(copy))])
        b["split"] = "train"
        counts, _ = compare([original, (b, fingerprint(copy))])
        self.assertEqual(counts["train", "near"], 1)

    def test_different_images(self):
        a = dict(split="train", path="a", sha256="a")
        b = dict(split="validation", path="b", sha256="b")
        counts, closest = compare([(a, 0), (b, 65535)])
        self.assertFalse(counts)
        self.assertEqual(closest, (16, "a", "b"))
