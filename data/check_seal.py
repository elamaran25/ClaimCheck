"""Verify custody metadata and ciphertext only. No passphrase or test access."""
import json

from data.vault import ROOT
from ml.parent import SEAL_HASH, digest

EXPECTED = {
    "version": "holdout-v1",
    "sha256": "5c37531072d51fae0e13ba2aa7de8aa73820416e5655ebd80ac048c47bc449ed",
    "generator": "59ce51e8e4c31399004919a41df9a4acbe485101f7333180477ebb0c49557620",
    "development": SEAL_HASH,
}


def check(root=ROOT):
    if json.loads((root / "receipt.json").read_bytes()) != EXPECTED:
        raise ValueError("Unexpected holdout receipt")
    if digest(root / "sealed.bin") != EXPECTED["sha256"]:
        raise ValueError("Changed holdout archive")
    return EXPECTED["sha256"]


if __name__ == "__main__":
    print("Verified ciphertext", check())
