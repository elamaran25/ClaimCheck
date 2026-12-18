"""Verify saved development JPEGs against their PDF and truth parents."""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path

import cv2
import numpy as np

from data import generate, photo, render
from ml.contracts import Page


def check_view(directory, record, source, link):
    level = record["level"]
    stem = f"{record['split']}/{record['claim_id']}/{level}/{source['page_id']}"
    if record["path"] != stem + ".jpg" or record["label"] != stem + ".json":
        raise ValueError("Wrong output path")
    data = (directory / record["path"]).read_bytes()
    label = (directory / record["label"]).read_bytes()
    if photo.digest(data) != record["sha256"] or photo.digest(label) != record["label_sha256"]:
        raise ValueError("Hash mismatch")
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
    if image is None or list(image.shape[::-1]) != record["size"]:
        raise ValueError("Invalid JPEG dimensions")
    if record["review_required"] != (level != "clean"):
        raise ValueError("Invalid review state")

    matrix = np.asarray(record["pdf_to_pixel"])
    if link["fields"].keys() != record["fields"].keys():
        raise ValueError("Field inventory mismatch")
    for path, (l, b, r, t) in link["fields"].items():
        homogeneous = matrix @ np.array([[l, r, r, l], [t, t, b, b], [1] * 4])
        expected = (homogeneous[:2] / homogeneous[2]).T
        actual = np.asarray(record["fields"][path])
        if (actual.shape != (4, 2) or not np.allclose(actual, expected, atol=.001, rtol=0)
                or np.any(actual < 0) or np.any(actual >= record["size"])):
            raise ValueError(f"Invalid field projection: {path}")

    target = deepcopy(source)
    key = record["masked"]
    if level == "severe":
        if not key or target["extraction"][key]["state"] != "read":
            raise ValueError("Expected a newly masked value")
        target["extraction"][key] = dict(state="unreadable", raw=None, value=None)
        polygon = np.asarray(record["fields"][key])
        inner = polygon.mean(axis=0) + .8 * (polygon - polygon.mean(axis=0))
        polygon = np.rint(inner).astype(np.int32)
        x, y, w, h = cv2.boundingRect(polygon)
        mask = cv2.fillConvexPoly(np.zeros((h, w), np.uint8), polygon - (x, y), 1)
        if image[y:y+h, x:x+w][mask == 1].max() > 85:
            raise ValueError("Mask contains bright pixels")
    elif key is not None:
        raise ValueError("Unexpected mask")
    Page.model_validate_json(label)
    if json.loads(label) != target:
        raise ValueError("Incorrect page label")
    return image


def verify(directory, on_view=None):
    raw = (directory / "manifest.json").read_bytes()
    manifest = json.loads(raw)
    args = manifest["seed"], manifest["repeats"]
    truth = generate.build(*args)
    printed = render.build(*args)
    if manifest["parent_sha256"] != photo.digest(printed["manifest.json"]):
        raise ValueError("Wrong print parent")
    pages = {}
    for doc in json.loads(printed["manifest.json"])["records"]:
        claim = json.loads(truth[f"{doc['split']}/{doc['claim_id']}.json"])
        sources = {p["page_id"]: p for p in claim["pages"]}
        for link in doc["pages"]:
            pages[link["page_id"]] = doc, sources[link["page_id"]], link

    pending = {(pid, level) for pid in pages for level in photo.LEVELS}
    totals = Counter()
    for record in manifest["records"]:
        pid, level = record["page_id"], record["level"]
        if (pid, level) not in pending:
            raise ValueError("Duplicate or unknown view")
        pending.remove((pid, level))
        doc, source, link = pages[pid]
        if (any(record[k] != doc[k] for k in ("family", "claim_id", "split", "file_id"))
                or record["page_number"] != source["page_number"]
                or record["pdf_sha256"] != doc["sha256"]):
            raise ValueError("Source mismatch")
        image = check_view(directory, record, source, link)
        if on_view is not None:
            on_view(record, source, image)
        totals[record["split"], level] += 1
    if pending:
        raise ValueError("Missing views")
    print(photo.digest(raw), len(pages), "pages", sum(totals.values()), "views", totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    verify(parser.parse_args().directory)
