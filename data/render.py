"""Render only generated development claims, grouped by original source file."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import reportlab
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from data import generate

VERSION = "print-dev-v1"
FONTS = Path(reportlab.__file__).parent / "fonts"
for name in ("Vera", "VeraBd"):
    pdfmetrics.registerFont(TTFont(name, str(FONTS / (name + ".ttf"))))

INK = "#202933"
COLORS = dict(lotus="#165747", cedar="#212121", indigo="#333985", saffron="#934415")
HEADINGS = dict(bill="Inpatient invoice", prescription="Prescription",
                discharge_summary="Discharge summary", report="Laboratory report")
HEADER = [("patient_name", "Patient"), ("encounter_id", "Encounter ID")]
DETAILS = {
    "bill": [("invoice_id", "Invoice no."), ("invoice_date", "Invoice date"),
             ("service_start", "Service from"), ("service_end", "Service to")],
    "prescription": [("prescriber", "Prescriber"), ("prescribed_on", "Issued on")],
    "report": [("report_id", "Report no."), ("test_name", "Investigation"),
               ("collected_on", "Collected on"), ("reported_on", "Reported on")],
    "discharge_summary": [("admitted_on", "Admitted on"), ("discharged_on", "Discharged on")],
}
TABLES = {
    "items": [("description", "Service", 196), ("quantity", "Qty", 68),
              ("unit_price", "Rate (INR)", 120), ("amount", "Amount (INR)", 127)],
    "medicines": [("name", "Medicine", 221), ("strength", "Strength", 160),
                  ("quantity", "Qty", 130)],
}


def draw(canvas, family, source, count):
    page = source["extraction"]
    kind = page["type"]
    color = COLORS[family]
    compact = family == "cedar"
    size = 10 if compact else 11
    fields = {}

    # Coordinates in the manifest use PDF points, origin at the bottom left.
    def box(x, y, w, h, fill=None):
        canvas.setStrokeColor(color)
        canvas.setLineWidth(0.6)
        if fill:
            canvas.setFillColor(fill)
        canvas.rect(x, y, w, h, fill=int(bool(fill)), stroke=int(not fill))

    def text(x, y, value, pt=size, bold=False, ink=INK, right=False):
        font = "VeraBd" if bold else "Vera"
        if right:
            x -= pdfmetrics.stringWidth(value, font, pt)
        canvas.setFont(font, pt)
        canvas.setFillColor(ink)
        canvas.drawString(x, y, value)

    def field(path, item, x, y, width, right=False, pt=size, bold=False, ink=INK):
        state = item["state"]
        if state == "absent":
            return
        if state == "unreadable":
            w = 72
            left = x - w if right else x
            box(left, y - 3, w, pt + 5, INK)
        elif state == "read":
            raw = item["raw"]
            w = pdfmetrics.stringWidth(raw, "VeraBd" if bold else "Vera", pt)
            left = x - w if right else x
            text(x, y, raw, pt, bold, ink, right)
        else:
            raise ValueError(f"Unsupported field state: {state}")
        if w > width or y < 65 or left < 35 or left + w > 560:
            raise ValueError(f"Field overflow: {path}")
        fields[path] = [round(left, 2), y - 3, round(left + w, 2), y + pt + 2]

    title = HEADINGS[kind] + (" (continued)" if source["page_number"] > 1 else "")
    pairs = HEADER + DETAILS[kind]
    if family == "indigo":
        box(0, 744, A4[0], 98, color)
        field("hospital", page["hospital"], 42, 785, 510, pt=21, bold=True, ink="#ffffff")
        text(42, 701, title, 20, True, color)
        y = 650
        for i, (key, label) in enumerate(DETAILS[kind] + HEADER):
            x = 42 + (i % 2) * 265
            text(x, y + 19, label.upper(), 9, True, color)
            field(key, page[key], x, y, 242)
            if i % 2:
                y -= 60
    elif family == "saffron":
        box(42, 705, 5, 85, color)
        text(62, 762, title, 24, True, color)
        field("hospital", page["hospital"], 62, 720, 480, pt=15)
        y = 658
        for key, label in pairs:
            text(43, y, label, 11, True, color)
            field(key, page[key], 250, y, 300)
            box(42, y - 12, 511, 0.5, "#decbbc")
            y -= 44
    else:
        if compact:
            field("hospital", page["hospital"], 42, 782, 290, pt=14, bold=True)
            text(553, 782, title.upper(), 11, True, right=True)
            box(42, 768, 511, 1, color)
            pairs = HEADER[::-1] + DETAILS[kind][::-1]
            y = 740
        else:
            box(32, 58, 531, 748)
            field("hospital", page["hospital"], 52, 767, 490, pt=20, bold=True, ink=color)
            text(52, 733, title.upper(), 13, True, color)
            y = 680
        for i, (key, label) in enumerate(pairs):
            x = 42 + (i % 2) * 255
            if not compact:
                box(x, y - 12, 255, 36)
            text(x + 7, y, label, 9, True, color)
            field(key, page[key], x + 95, y, 155)
            if i % 2:
                y -= 24 if compact else 36

    y -= 15
    for key, columns in TABLES.items():
        if key not in page:
            continue
        if compact:
            columns = [columns[1], columns[0], *columns[2:]]
        step = 24 if compact else 35
        if family in ("lotus", "indigo"):
            box(42, y - 10, 511, 30, color)
        else:
            box(42, y - 9, 511, 1, color)
        x = 42
        for col, label, width in columns:
            right = col in ("amount", "quantity", "unit_price")
            anchor = x + width - 8 if right else x + 8
            text(anchor, y, label, 10, True,
                 "#ffffff" if family in ("lotus", "indigo") else color, right)
            for i, row in enumerate(page[key]):
                baseline = y - (i + 1) * step
                if family == "lotus":
                    box(x, baseline - 10, width, step)
                elif family == "indigo" and i % 2 == 0:
                    box(x, baseline - 10, width, step, "#eef0fa")
                field(f"{key}[{i}].{col}", row[col], anchor, baseline, width - 16, right)
            x += width
        y -= step * (len(page[key]) + 1)

    if kind == "bill":
        if source["page_number"] < count:
            text(553, y - 10, "Continued on next page", 10, True, color, True)
        else:
            for key in ("subtotal", "discount", "tax", "total"):
                total = key == "total"
                if total:
                    box(302, y + 16, 251, 1, color)
                text(310, y, key.title() + " (INR)", size, total, color)
                field(key, page[key], 545, y, 120, True, bold=total)
                y -= 25 if compact else 33
    elif kind == "discharge_summary":
        text(42, y, "Referenced reports", 12, True, color)
        for i, ref in enumerate(page["references"]):
            y -= 30
            field(f"references[{i}]", ref, 42, y, 500)

    box(42, 111, 511, 0.7, color)
    text(42, 88, "SYNTHETIC SAMPLE   /   For testing only", 9, True, color)
    text(553, 88, f"Page {source['page_number']} of {count}", 9, right=True)
    canvas.showPage()
    return dict(page_id=source["page_id"], page_number=source["page_number"], fields=fields)


def render(family, pages):
    if family not in COLORS or not pages:
        raise ValueError("Expected development pages")
    stream = BytesIO()
    canvas = Canvas(stream, pagesize=A4, invariant=1, initialFontName="Vera")
    links = []
    for n, page in enumerate(pages, 1):
        if page["page_number"] != n or page["file_id"] != pages[0]["file_id"]:
            raise ValueError("Invalid file sequence")
        links.append(draw(canvas, family, page, len(pages)))
    canvas.save()
    return stream.getvalue(), links


def build(seed=generate.SEED, repeats=1):
    truth = generate.build(seed, repeats)
    parent = truth["manifest.json"]
    records, output = [], {}
    for record in json.loads(parent)["records"]:
        claim = json.loads(truth[record["path"]])
        groups = {}
        for page in claim["pages"]:
            groups.setdefault(page["file_id"], []).append(page)
        for file_id, pages in groups.items():
            pdf, links = render(record["family"], pages)
            path = f"{record['split']}/{claim['claim_id']}/{file_id}.pdf"
            output[path] = pdf
            records.append(dict(path=path, family=record["family"], split=record["split"],
                                claim_id=claim["claim_id"], file_id=file_id, pages=links,
                                sha256=sha256(pdf).hexdigest()))
    output["font-license.txt"] = (FONTS / "bitstream-vera-license.txt").read_bytes()
    output["manifest.json"] = generate.encode(dict(
        version=VERSION, seed=seed, repeats=repeats, parent=generate.VERSION,
        parent_sha256=sha256(parent).hexdigest(), renderer=f"ReportLab {reportlab.Version}",
        fonts={name: sha256((FONTS / name).read_bytes()).hexdigest()
               for name in ("Vera.ttf", "VeraBd.ttf")},
        license="font-license.txt", transforms=[], records=records))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=generate.SEED)
    parser.add_argument("--repeats", type=int, default=1)
    args = parser.parse_args()
    files = build(args.seed, args.repeats)
    root = Path("data/generated") / VERSION / sha256(files["manifest.json"]).hexdigest()
    for name, content in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if target.read_bytes() != content:
                raise ValueError(f"Existing output differs: {target}")
        else:
            target.write_bytes(content)
    records = json.loads(files["manifest.json"])["records"]
    print(root, len(records), "PDFs,", sum(len(r["pages"]) for r in records), "pages")
