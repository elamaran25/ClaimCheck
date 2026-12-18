"""Audit the carded development snapshot. Never discover datasets by globbing."""
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path

import cv2
import numpy as np

from data import check_photos, generate, photo, render

ROOT = Path("data/generated")
RUN = "29d68363496b55b4ca5fb58b61501ebb31aee9197007c94b789b4a9ff2cc47c2"
PHOTO_HASH = "3a043dfaaf3ff3e7e2c26dd0c73fc33c6dce2b6f18505bf1b973ccf9db01ffd4"
LIMIT = 12


def fingerprint(image):
    small = cv2.resize(image, (64, 64), interpolation=cv2.INTER_AREA)
    ac = cv2.dct(small.astype(np.float32))[:16, :16].flatten()[1:]
    return int.from_bytes(np.packbits(ac > np.median(ac)), "big")


def compare(views, candidates=None):
    counts = Counter()
    closest = None
    for (a, ha), (b, hb) in combinations(views, 2):
        cross = a["split"] != b["split"]
        distance = (ha ^ hb).bit_count()
        if cross:
            candidate = distance, a["path"], b["path"]
            if closest is None or candidate < closest:
                closest = candidate
        if a["sha256"] == b["sha256"]:
            kind = "exact"
        elif distance <= LIMIT:
            kind = "near"
        else:
            continue
        if cross:
            raise ValueError(f"Cross-split {kind} match: {candidate}")
        counts[a["split"], kind] += 1
        if candidates is not None:
            candidates.append(dict(kind=kind, distance=distance, left=a["path"], right=b["path"]))
    return counts, closest


def check_family(row):
    split = row["split"]
    if split not in ("train", "validation") or row["family"] not in generate.FAMILIES[split]:
        raise ValueError("Family outside assigned development split")


def bind(owners, key, owner):
    if owners.setdefault(key, owner) != owner:
        raise ValueError(f"Conflicting ownership: {key}")


def saved(version, files):
    directory = ROOT / version / photo.digest(files["manifest.json"])
    # Use only regenerated development paths, including the font notice.
    for name, expected in files.items():
        if (directory / name).read_bytes() != expected:
            raise ValueError(f"Changed {version} file: {name}")
    return json.loads(files["manifest.json"])


def audit():
    truth = saved(generate.VERSION, generate.build())
    printed = saved(render.VERSION, render.build())
    directory = ROOT / photo.VERSION / RUN
    raw = (directory / "manifest.json").read_bytes()
    if photo.digest(raw) != PHOTO_HASH:
        raise ValueError("Photo manifest differs from reviewed card")
    owners, pairs, exact = {}, {}, {}
    stats = defaultdict(Counter)
    coverage = Counter()
    for row in truth["records"]:
        check_family(row)
        split = row["split"]
        claim = json.loads((ROOT / generate.VERSION / printed["parent_sha256"]
                            / row["path"]).read_bytes())
        pairs[claim["claim_id"]] = split, row["clean_id"]
        bind(owners, ("pair", row["clean_id"]), (split, row["family"]))
        counts = stats[split]
        counts["claims"] += 1
        counts[row["family"]] += 1
        counts["altered" if row["expected"] else "control"] += 1
        for edit in row["expected"]:
            counts[edit["rule"]] += 1
            coverage[edit["rule"]] += 1
        for page in claim["pages"]:
            fields = page["extraction"]
            counts[fields["type"]] += 1
            coverage[fields["type"]] += 1
            for key in ("patient_name", "encounter_id", "hospital", "prescriber",
                        "invoice_id", "report_id"):
                if key in fields:
                    bind(owners, (key, fields[key]["value"]), split)
    if coverage != truth["coverage"]:
        raise ValueError("Incorrect truth coverage")
    for doc in printed["records"]:
        check_family(doc)
        bind(exact, ("pdf", doc["sha256"]), pairs[doc["claim_id"]])
        stats[doc["split"]]["pdfs"] += 1

    views, samples = [], {}

    def collect(row, source, image):
        check_family(row)
        split = row["split"]
        bind(exact, ("jpeg", row["sha256"]), pairs[row["claim_id"]])
        counts = stats[split]
        counts[row["level"]] += 1
        counts["review_required"] += row["review_required"]
        counts["masked"] += row["masked"] is not None
        views.append((row, fingerprint(image)))
        key = row["family"], source["extraction"]["type"], row["page_number"]
        samples.setdefault(key, {})[row["level"]] = row["path"]

    check_photos.verify(directory, collect)
    candidates = []
    matches, closest = compare(views, candidates)
    print("Coverage", dict(stats))
    print("Unique files", Counter(kind for kind, digest in exact))
    print("JPEG pairs", matches, "near limit", LIMIT, "closest across splits", closest)
    # Keep review images local. Columns follow the generator's severity order.
    output = ROOT / "audit-dev"
    output.mkdir(exist_ok=True)
    (output / "pairs.json").write_bytes(generate.encode(candidates))
    for key, paths in samples.items():
        columns = [cv2.resize(cv2.imread(str(directory / paths[level])), (360, 510),
                              interpolation=cv2.INTER_AREA) for level in photo.LEVELS]
        name = "-".join(map(str, key)) + ".jpg"
        if not cv2.imwrite(str(output / name), np.hstack(columns)):
            raise OSError(name)
    print(len(samples), "contact sheets in", output)


if __name__ == "__main__":
    audit()
