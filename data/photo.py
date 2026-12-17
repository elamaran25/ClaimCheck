"""Create reproducible local camera views of development PDFs only."""
import argparse
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path

import cv2
import numpy as np
import pypdfium2 as pdfium

from data import generate, render
from ml.contracts import Page

VERSION = "photo-dev-v1"
LEVELS = ("clean", "mild", "moderate", "severe")
SCALE = 2
cv2.setNumThreads(1)


def digest(data):
    return sha256(data).hexdigest()


def project(matrix, points):
    return cv2.perspectiveTransform(np.array([points], np.float64), matrix)[0]


def geometry(width, height, level, rng):
    corners = np.float32([[0, 0], [width, 0], [width, height], [0, height]])
    if level == "clean":
        return np.eye(3)
    strength = 1 if level == "mild" else 2
    angle = rng.uniform(-2, 2) * strength
    rotation = cv2.getRotationMatrix2D((width / 2, height / 2), angle, 1 - .09 * strength)
    jitter = rng.uniform(-.012, .012, (4, 2)) * strength * [width, height]
    target = corners @ rotation[:, :2].T + rotation[:, 2] + jitter
    if np.any(target < 0) or np.any(target >= [width, height]):
        raise ValueError("Page outside frame")
    return cv2.getPerspectiveTransform(corners, target.astype(np.float32))


def illuminate(image, rng, strong, matrix):
    # Build broad light, cast shadow and a narrow fold on a small grid.
    h, w = image.shape[:2]
    y, x = np.mgrid[0:1:512j, 0:1:384j].astype(np.float32)
    light = rng.uniform(.72, .92) if strong else rng.uniform(.92, .99)
    gain = light + .08 * (x - y)
    paper = np.zeros_like(x)
    corners = project(matrix, [(0, 0), (w, 0), (w, h), (0, h)])
    outline = np.rint(corners * [paper.shape[1] / w, paper.shape[0] / h]).astype(np.int32)
    cv2.fillConvexPoly(paper, outline, 1)
    shade = cv2.GaussianBlur(paper, (25, 25), 4)
    gain -= .42 * (1 - paper) * np.roll(shade, (4, 3), axis=(0, 1))
    if strong:
        edge = x + rng.uniform(-.7, .7) * (y - .5) - rng.uniform(.15, .85)
        gain -= .24 * (1 + np.tanh(edge * 18)) / 2
        crease = y - rng.uniform(.25, .75) + rng.uniform(-.15, .15) * x
        gain += paper * .10 * np.exp(-((crease - .006) / .005) ** 2)
        gain -= paper * .19 * np.exp(-(crease / .009) ** 2)
    gain += rng.normal(0, .008, gain.shape)
    lightmap = cv2.resize(gain, (w, h))
    image = cv2.multiply(image, cv2.merge([lightmap] * 3), dtype=cv2.CV_8U)
    return cv2.GaussianBlur(image, (5, 5), .72 if strong else .42)


def capture(image, source, fields, level, seed):
    if level not in LEVELS:
        raise ValueError("Unknown level")
    target = deepcopy(source)
    label = target["extraction"]
    rng = np.random.default_rng(seed)
    h, w = image.shape[:2]
    matrix = geometry(w, h, level, rng)
    # PDF points start at bottom left. PDFium scales to its rounded bitmap size.
    pdf_to_pixel = matrix @ np.array([[w / render.A4[0], 0, 0],
                                      [0, -h / render.A4[1], h], [0, 0, 1]])
    polygons = {}
    for name, (l, b, r, t) in fields.items():
        points = project(pdf_to_pixel, [(l, t), (r, t), (r, b), (l, b)])
        if np.any(points < 0) or np.any(points >= [w, h]):
            raise ValueError("Field outside frame")
        polygons[name] = points.round(3).tolist()

    masked = None
    if level == "severe":
        # Remove the source pixels before interpolation, blur or JPEG encoding.
        candidates = [k for k in fields if k in label and isinstance(label[k], dict)
                      and label[k]["state"] == "read" and k != "hospital"]
        masked = str(rng.choice(candidates))
        l, b, r, t = fields[masked]
        image = image.copy()
        start = (int(l * w / render.A4[0]) - 3, int(h - t * h / render.A4[1]) - 3)
        end = (int(r * w / render.A4[0]) + 3, int(h - b * h / render.A4[1]) + 3)
        cv2.rectangle(image, start, end, (44, 48, 52), -1)
        label[masked] = dict(state="unreadable", raw=None, value=None)

    if level != "clean":
        desk = tuple(int(v) for v in rng.integers(72, 150, 3))
        image = cv2.warpPerspective(image, matrix, (w, h), borderValue=desk)
        image = illuminate(image, rng, level != "mild", matrix)
    quality = dict(clean=98, mild=90, moderate=72, severe=60)[level]
    ok, encoded = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise ValueError("JPEG encoding failed")
    Page.model_validate_json(generate.encode(target))
    return encoded.tobytes(), target, dict(
        level=level, seed=seed, size=[w, h], quality=quality, masked=masked,
        review_required=level != "clean", pdf_to_pixel=pdf_to_pixel.tolist(), fields=polygons)


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Conflicting output: {path}")
    else:
        path.write_bytes(data)


def gallery(samples):
    html = """<!doctype html><meta charset="utf-8"><title>ClaimCheck photo review</title>
<style>body{margin:3%;font:16px system-ui;background:#f0f2f4;color:#183144}
section{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
img{width:100%;margin-top:8px}a{color:inherit;text-decoration:none}
@media(max-width:800px){section{grid-template-columns:repeat(2,1fr)}}</style>
<h1>ClaimCheck / Photo review</h1><p>Synthetic documents. Open an image for full resolution.</p>"""
    for (family, kind, number), views in samples.items():
        html += f"<h2>{family.title()} / {kind.replace('_', ' ')} / page {number}</h2><section>"
        for record in views:
            path = record["path"]
            caption = record["level"].title()
            if record["masked"]:
                caption += " / hidden " + record["masked"].replace("_", " ")
            html += f'<a href="{path}">{caption}<img loading="lazy" alt="{caption}" src="{path}"></a>'
        html += "</section>"
    return html.encode()


def build(root, seed=generate.SEED, repeats=1):
    truth = generate.build(seed, repeats)
    printed = render.build(seed, repeats)
    parent = json.loads(printed["manifest.json"])
    if parent["parent_sha256"] != digest(truth["manifest.json"]):
        raise ValueError("Mismatched truth")
    settings = dict(version=VERSION, recipe="paper-crease", seed=seed, repeats=repeats, scale=SCALE,
                    parent=render.VERSION, parent_sha256=digest(printed["manifest.json"]),
                    packages={p: version(p) for p in ("numpy", "opencv-python-headless",
                                                       "pypdfium2", "reportlab")})
    directory = root / VERSION / digest(generate.encode(settings))
    samples, records = {}, []
    for doc in parent["records"]:
        family, split = doc["family"], doc["split"]
        if split not in ("train", "validation") or family not in generate.FAMILIES[split]:
            raise ValueError("Invalid development split")
        claim = doc["claim_id"]
        sources = {p["page_id"]: p for p in json.loads(truth[f"{split}/{claim}.json"])["pages"]}
        with pdfium.PdfDocument(printed[doc["path"]]) as pdf:
            for index, link in enumerate(doc["pages"]):
                source = sources[link["page_id"]]
                if source["file_id"] != doc["file_id"] or source["page_number"] != index + 1:
                    raise ValueError("Invalid page link")
                bitmap = pdf[index].render(scale=SCALE)
                views = []
                for level in LEVELS:
                    pid = source["page_id"]
                    key = int(generate.token(VERSION, seed, pid, level)[:12], 16)
                    jpeg, target, meta = capture(bitmap.to_numpy(), source, link["fields"], level, key)
                    stem = f"{split}/{claim}/{level}/{pid}"
                    labels = generate.encode(target)
                    record = dict(meta, claim_id=claim, family=family, split=split, page_id=pid,
                                  file_id=source["file_id"], page_number=index + 1,
                                  pdf_sha256=doc["sha256"], path=stem + ".jpg", sha256=digest(jpeg),
                                  label=stem + ".json", label_sha256=digest(labels))
                    save(directory / record["path"], jpeg)
                    save(directory / record["label"], labels)
                    records.append(record)
                    views.append(record)
                samples.setdefault((family, source["extraction"]["type"], index + 1), views)
    manifest = generate.encode(dict(settings, records=records))
    save(directory / "index.html", gallery(samples))
    save(directory / "manifest.json", manifest)
    print(directory, digest(manifest), len(records), "images", Counter(r["level"] for r in records))
    return directory


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=generate.SEED)
    parser.add_argument("--repeats", type=int, default=1)
    args = parser.parse_args()
    build(Path("data/generated"), args.seed, args.repeats)
