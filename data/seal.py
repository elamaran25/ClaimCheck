"""Content-address the audited development subset. Never enumerate other runs."""
import json
from pathlib import Path

import pypdfium2 as pdfium

from data import audit, generate, photo, render
from ml.checks import classify

SPLITS = {"train": ("lotus", "cedar"), "validation": ("indigo", "saffron")}
SOURCE = audit.ROOT / photo.VERSION / audit.RUN
SEAL = Path("runs/clean-v1")


def eligible(row):
    if row["family"] not in SPLITS.get(row["split"], ()):
        raise ValueError("Outside approved development families")
    return row["level"] == "clean" and row["review_required"] is False and row["masked"] is None


def freeze(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f"Seal conflict: {path}")
    else:
        with path.open("xb") as stream:
            stream.write(content)
    return photo.digest(content)


def build():
    truth = generate.build()
    printed = render.build()
    raw = (SOURCE / "manifest.json").read_bytes()
    if photo.digest(raw) != audit.PHOTO_HASH:
        raise ValueError("Unreviewed manifest")
    manifest = json.loads(raw)
    if (manifest["parent_sha256"] != photo.digest(printed["manifest.json"])
            or json.loads(printed["manifest.json"])["parent_sha256"] != photo.digest(truth["manifest.json"])):
        raise ValueError("Unreviewed parent")
    views = {}
    for row in manifest["records"]:
        if eligible(row):
            pid = row["page_id"]
            if pid in views:
                raise ValueError("Duplicate clean page")
            data = (SOURCE / row["path"]).read_bytes()
            if photo.digest(data) != row["sha256"]:
                raise ValueError("Changed pixels")
            views[pid] = row
    routes = {}
    for doc in json.loads(printed["manifest.json"])["records"]:
        with pdfium.PdfDocument(printed[doc["path"]]) as pdf:
            for index, link in enumerate(doc["pages"]):
                routes[link["page_id"]] = classify(pdf[index].get_textpage().get_text_bounded())
    splits = {key: [] for key in SPLITS}
    for entry in json.loads(truth["manifest.json"])["records"]:
        split = entry["split"]
        claim = json.loads(truth[entry["path"]])
        images = {}
        for page in claim["pages"]:
            pid = page["page_id"]
            view = views.pop(pid)
            if (view["split"], view["family"], view["claim_id"]) != (split, entry["family"], claim["claim_id"]):
                raise ValueError("Broken lineage")
            images[pid] = dict(path=view["path"], sha256=view["sha256"], route=routes.pop(pid))
        splits[split].append(dict(claim=claim, images=images, expected=entry["expected"],
                                  family=entry["family"], clean_id=entry["clean_id"]))
    if views or routes:
        raise ValueError("Unlinked pages")
    return splits


def seal():
    splits = build()
    index = dict(version="clean-v1", seed=generate.SEED, source=audit.PHOTO_HASH,
                 test="excluded", hashes={})
    for split, records in splits.items():
        targets = {}
        differences = 0
        for record in records:
            for page in record["claim"]["pages"]:
                view = record["images"][page["page_id"]]
                label = page["extraction"]
                if targets.setdefault(view["sha256"], label) != label:
                    raise ValueError("Conflicting targets for identical pixels")
                differences += view["route"] != label["type"]
        index["hashes"][split] = freeze(SEAL / (split + ".json"), generate.encode(records))
        pages = sum(len(row["images"]) for row in records)
        print(split, len(records), "claims", pages, "pages", len(targets), "unique images",
              differences, "route differences")
    print(index, freeze(SEAL / "manifest.json", generate.encode(index)))


if __name__ == "__main__":
    seal()
