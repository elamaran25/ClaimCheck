"""Offline custodian only. Never import this module in a development generator."""
from collections import Counter, defaultdict
from io import BytesIO
import json
import random
import secrets
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED

import cv2
import numpy as np
import pypdfium2 as pdfium

from data import audit, generate, photo, render, vault
from ml import parent
from ml.contracts import Claim
from ml.scoring import scalars

VERSION = "holdout-v1"
ARCHIVE = vault.ROOT / "sealed.bin"
RECEIPT = vault.ROOT / "receipt.json"


def layout(rng, columns):
    details = {kind: rng.sample([name for name, _ in fields], len(fields))
               for kind, fields in render.DETAILS.items()}
    return dict(columns=columns, margin=rng.randrange(32, 46), step=rng.randrange(46, 53),
                accent=rng.choice(["#3B315C", "#195860", "#703245", "#253F69"]),
                order=rng.sample(["hospital", "patient_name", "encounter_id"], 3),
                details=details,
                flip=rng.choice([True, False]))


def document(pages, style):
    stream = BytesIO()
    canvas = render.Canvas(stream, pagesize=render.A4, invariant=1, initialFontName="Vera")
    margin, columns = style["margin"], style["columns"]
    width = (render.A4[0] - 2 * margin) / columns
    accent = style["accent"]

    def text(x, y, string, maximum, size, font="Vera", color="#172331"):
        if render.pdfmetrics.stringWidth(string, font, size) > maximum or y < 44:
            raise ValueError("Holdout bounds failure")
        canvas.setFillColor(color)
        canvas.setFont(font, size)
        canvas.drawString(x, y, string)

    for n, page in enumerate(pages, 1):
        e = page["extraction"]
        title = render.HEADINGS[e["type"]] + (" (continued)" if n > 1 else "")
        canvas.setFillColor(accent)
        canvas.rect(margin, 755, width * columns, 48, fill=1, stroke=0)
        text(margin + 12, 770, title, width * columns - 24, 18, "VeraBd", "#FFFFFF")
        fields = dict(scalars(e))
        order = style["order"] + style["details"][e["type"]]
        order += [key for key in fields if key not in order]
        printed = [key for key in order if fields[key]["state"] != "absent"]
        for i, key in enumerate(printed):
            row, col = divmod(i, columns)
            if style["flip"]:
                col = columns - 1 - col
            x = margin + col * width
            y = 712 - row * style["step"]
            label = key.replace("_", " ").replace(".", " ").title()
            for group in ("Items", "Medicines", "References"):
                for index in range(3):
                    label = label.replace(f"{group}[{index}]", f"{group} {index+1}")
            canvas.setStrokeColor(accent)
            canvas.line(x, y - 7, x + width - 8, y - 7)
            text(x, y + 16, label, width - 8, 9, "VeraBd", accent)
            item = fields[key]
            if item["state"] == "read":
                text(x, y, item["raw"], width - 8, 10 if columns == 2 else 9)
            else:
                canvas.setFillColor("#202020")
                canvas.rect(x, y - 2, 65, 11, fill=1, stroke=0)
        text(margin, 46, f"Synthetic sample     /     Page {n} of {len(pages)}", 420, 9)
        canvas.showPage()
    canvas.save()
    return stream.getvalue()


def entities(claim):
    for page in claim["pages"]:
        for key, field in scalars(page["extraction"]):
            if key in ("patient_name", "encounter_id", "hospital", "prescriber",
                       "invoice_id", "report_id") and field["state"] == "read":
                yield key, field["value"]


def fingerprint(content):
    image = cv2.imdecode(np.frombuffer(content, np.uint8), cv2.IMREAD_GRAYSCALE)
    return audit.fingerprint(image)


def development_index():
    parent.validation()
    index = json.loads((parent.SEAL / "manifest.json").read_bytes())
    seen, hashes = set(), {}
    for split in ("train", "validation"):
        path = parent.SEAL / (split + ".json")
        if parent.digest(path) != index["hashes"][split]:
            raise ValueError("Changed development inventory")
        for row in json.loads(path.read_bytes()):
            seen.update(entities(row["claim"]))
            for image in row["images"].values():
                digest = image["sha256"]
                if digest not in hashes:
                    content = (parent.SOURCE / image["path"]).read_bytes()
                    if photo.digest(content) != digest:
                        raise ValueError("Changed development image")
                    hashes[digest] = fingerprint(content)
    return seen, hashes


def package(seed, families, development):
    """Build in memory. Only the encrypted archive may leave the custodian process."""
    if len(set(families)) != 2 or set(families) & set(render.COLORS):
        raise ValueError("Expected independent families")
    seen, hashes = development
    rng = random.Random(seed)
    styles = {family: layout(rng, cols) for family, cols in zip(families, (2, 3))}
    records, coverage, targets = [], Counter(), {}
    stream = BytesIO()
    with ZipFile(stream, "w", ZIP_STORED) as archive:
        archive.writestr("font-license.txt", (render.FONTS / "bitstream-vera-license.txt").read_bytes())
        for family in families:
            for case in generate.CASES:
                key = generate.token(VERSION, seed, family, case)
                clean, changed, edits = generate._make_pair(key, family, case)
                for claim, ledger in [(clean, []), (changed, edits)]:
                    if claim is None:
                        continue
                    Claim.model_validate_json(generate.encode(claim))
                    if seen.intersection(entities(claim)):
                        raise ValueError("Development entity overlap")
                    files, images = defaultdict(list), {}
                    for page in claim["pages"]:
                        files[page["file_id"]].append(page)
                        coverage[page["extraction"]["type"]] += 1
                    pdfs = {}
                    for fid, pages in files.items():
                        data = document(pages, styles[family])
                        archive.writestr(fid + ".pdf", data)
                        pdfs[fid] = photo.digest(data)
                        with pdfium.PdfDocument(data) as pdf:
                            for i, page in enumerate(pages):
                                native = pdf[i].get_textpage().get_text_bounded()
                                if any(field["raw"] not in native for _, field in scalars(page["extraction"])
                                       if field["state"] == "read"):
                                    raise ValueError("Printed value missing")
                                bitmap = pdf[i].render(scale=photo.SCALE)
                                pixels = bitmap.to_numpy().copy()
                                ok, jpeg = cv2.imencode(".jpg", pixels, [cv2.IMWRITE_JPEG_QUALITY, 98])
                                if not ok:
                                    raise ValueError("Encoding failed")
                                content = jpeg.tobytes()
                                digest = photo.digest(content)
                                mark = fingerprint(content)
                                if digest in hashes or any((mark ^ h).bit_count() <= audit.LIMIT
                                                           for h in hashes.values()):
                                    raise ValueError("Development image overlap")
                                owner = (clean["claim_id"], page["extraction"])
                                if targets.setdefault(digest, owner) != owner:
                                    raise ValueError("Unexpected repeated page")
                                images[page["page_id"]] = digest
                                archive.writestr(page["page_id"] + ".jpg", content)
                    coverage.update(edit["rule"] for edit in ledger)
                    records.append(dict(family=family, claim=claim, expected=ledger, pdfs=pdfs,
                                        images=images, clean_id=clean["claim_id"]))
        manifest = dict(version=VERSION, split="test", seed=seed, templates=styles,
                        records=records, coverage=coverage, development=parent.SEAL_HASH,
                        fonts={f: parent.digest(render.FONTS / f) for f in ("Vera.ttf", "VeraBd.ttf")})
        archive.writestr("manifest.json", generate.encode(manifest))
        archive.writestr("card.txt", "Original synthetic English fixtures. Offline final evaluation only. "
                         "No external distribution. Vera notice included. Clean PDFium 2x JPEG quality 98. "
                         "Seed, layouts, claim pairs, coverage and hashes in manifest.json.")
    return stream.getvalue()


def main():
    if ARCHIVE.exists() or RECEIPT.exists():
        raise FileExistsError("Existing seal. Refusing regeneration.")
    dev = development_index()
    password = vault.ask_password(confirm=True)
    payload = package(secrets.randbits(256), generate.FAMILIES["test"], dev)
    digest = vault.write_archive(ARCHIVE, payload, password)
    receipt = dict(version=VERSION, development=parent.SEAL_HASH, sha256=digest,
                   generator=parent.digest(Path(__file__)))
    with RECEIPT.open("xb") as stream:
        stream.write(generate.encode(receipt))
    print("Sealed and verified", digest)


if __name__ == "__main__":
    main()
