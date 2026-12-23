import json
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from data import check_seal, holdout, vault
from ml.diagnose import inspect_row
from ml.parent import prompt


class Offline(unittest.TestCase):
    def test_receipt_and_ciphertext_are_both_pinned(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            expected = {"sha256": holdout.photo.digest(b"practice")}
            (root / "receipt.json").write_text(json.dumps(expected))
            (root / "sealed.bin").write_bytes(b"practice")
            with patch.object(check_seal, "EXPECTED", expected):
                self.assertEqual(check_seal.check(root), expected["sha256"])
                (root / "sealed.bin").write_bytes(b"changed")
                with self.assertRaisesRegex(ValueError, "archive"):
                    check_seal.check(root)
                (root / "receipt.json").write_text("{}")
                with self.assertRaisesRegex(ValueError, "receipt"):
                    check_seal.check(root)

    def test_diagnostics_do_not_repair(self):
        raw = '{"type":"report","continuation":"first"}'
        row = dict(raw=raw, text=prompt("report"), tokens=[])
        flags = inspect_row("report", row)
        self.assertTrue({"missing", "header_only", "type_correct", "prompt_present"} <= flags)
        self.assertEqual(row["raw"], raw)
        row["raw"] = json.dumps(dict(type="report", patient_name="Example", hospital_report_id="A"))
        self.assertTrue({"merged_id", "plain_patient_name", "dict_type"} <= inspect_row("report", row))

    def test_vault_roundtrip_and_tampering(self):
        password = secrets.token_hex(24)
        with TemporaryDirectory() as folder:
            path = Path(folder) / "dummy.bin"
            data = b"fictional practice payload"
            with self.assertRaises(ValueError):
                vault.write_archive(path, data, "short")
            digest = vault.write_archive(path, data, password)
            blob = path.read_bytes()
            self.assertNotIn(data, blob)
            self.assertEqual(digest, holdout.photo.digest(blob))
            with self.assertRaises(FileExistsError):
                vault.write_archive(path, data, password)
            with self.assertRaises(ValueError):
                vault.verify(blob[:-1] + bytes([blob[-1] ^ 1]), password)
            with self.assertRaises(ValueError):
                vault.verify(blob, secrets.token_hex(24))

    def test_practice_only(self):
        from io import BytesIO
        from zipfile import ZipFile

        with self.assertRaises(ValueError):
            holdout.package(1, ("lotus", "demo"), (set(), {}))
        with patch.object(holdout.generate, "CASES", ("combined", "continuation")):
            payload = holdout.package(1, ("demo-a", "demo-b"), (set(), {}))
            with ZipFile(BytesIO(payload)) as archive:
                manifest = json.loads(archive.read("manifest.json"))
                self.assertEqual(set(manifest["templates"]), {"demo-a", "demo-b"})
                self.assertEqual(manifest["coverage"]["missing_paper"], 2)
                self.assertEqual(manifest["coverage"]["bill_sum"], 2)
                self.assertIsNone(archive.testzip())
                first = manifest["records"][0]
                for pid, digest in first["images"].items():
                    self.assertEqual(holdout.photo.digest(archive.read(pid + ".jpg")), digest)
                with self.assertRaisesRegex(ValueError, "entity overlap"):
                    holdout.package(1, ("demo-a", "demo-b"), (set(holdout.entities(first["claim"])), {}))
